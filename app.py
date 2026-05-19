import os
import logging
import uuid
import urllib.parse
from fastapi import FastAPI, Depends, BackgroundTasks
from sqlalchemy import create_engine, Column, String, Float, Integer, ForeignKey
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from dotenv import load_dotenv

# Import our custom modules
from notify import send_telegram_alert
from executor import executor
from whale_score import get_top_whales

# --- SETUP ---
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PolymarketQuant")
load_dotenv()

# --- DATABASE SETUP ---
db_user = "postgres"
db_password = urllib.parse.quote_plus(os.getenv("DB_PASSWORD", ""))
db_host = "db.ytwqkzzcaqcqsingpdhv.supabase.co"
db_port = "6543"
db_name = "postgres"
DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- MODELS ---
class TraderDB(Base):
    __tablename__ = "traders"
    id = Column(String, primary_key=True)
    wallet_address = Column(String, unique=True, index=True)
    normalized_pnl = Column(Float, default=0.0)
    total_trades = Column(Integer, default=0)

class TradeDB(Base):
    __tablename__ = "trades"
    id = Column(String, primary_key=True)
    trader_id = Column(String, ForeignKey("traders.id"))
    market_id = Column(String)
    market_title = Column(String)
    side = Column(String)
    entry_price = Column(Float)
    actual_trade_size = Column(Float)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# --- FASTAPI APP ---
app = FastAPI(title="Polymarket Copy-Trading Intelligence Core")

def process_trade_logic(payload: dict):
    """Background task to analyze the trade, alert, and optionally execute."""
    wallet = payload['wallet_address']
    
    # 1. Check if this is a high-ranking whale
    top_whales = get_top_whales(limit=10)
    
    # If the database is new, we treat the first few trades as top whales for testing
    is_top_whale = wallet in top_whales or len(top_whales) == 0

    if is_top_whale:
        # 2. Send Telegram Alert
        msg = f"🚨 ALPHA ALERT: Whale {wallet[:6]}... just bought {payload['side'].upper()} on '{payload['market_title']}' at ${payload['entry_price']}"
        send_telegram_alert(msg)
        
        # 3. Trigger Executor (which is safely disabled via live_mode=False)
        executor.execute(
            target_wallet=wallet,
            market_id=payload['market_id'],
            market_title=payload['market_title'],
            side=payload['side'],
            size=payload['actual_trade_size']
        )

@app.post("/api/trades/ingest", status_code=201)
async def ingest_trader_activity(payload: dict, bg_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    # 1. Look up or create trader
    trader = db.query(TraderDB).filter_by(wallet_address=payload['wallet_address']).first()
    if not trader:
        trader = TraderDB(id=str(uuid.uuid4()), wallet_address=payload['wallet_address'])
        db.add(trader)
        db.commit()
    
    # 2. Save Trade
    new_trade = TradeDB(
        id=str(uuid.uuid4()), 
        trader_id=trader.id, 
        market_id=payload['market_id'],
        market_title=payload['market_title'],
        side=payload['side'],
        entry_price=payload['entry_price'],
        actual_trade_size=payload['actual_trade_size']
    )
    db.add(new_trade)
    db.commit()
    
    # 3. Pass to background processor for alerts and execution
    bg_tasks.add_task(process_trade_logic, payload)
    
    return {"status": "ingested"}

if __name__ == "__main__":
    import uvicorn
    # Make sure to kill any zombie processes holding port 8000 before running!
    uvicorn.run(app, host="0.0.0.0", port=8000)