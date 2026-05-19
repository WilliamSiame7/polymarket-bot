import uuid
from app import SessionLocal, TraderDB, TradeDB

db = SessionLocal()

# 1. Add a dummy trader
trader_wallet = "0x777" # The wallet you will backtest
trader = TraderDB(id=str(uuid.uuid4()), wallet_address=trader_wallet)
db.add(trader)
db.commit()

# 2. Add a dummy trade for that trader
trade = TradeDB(
    id=str(uuid.uuid4()), 
    trader_id=trader.id, 
    market_id="12345", 
    market_title="Will it rain tomorrow?", 
    side="long", 
    entry_price=0.50, 
    actual_trade_size=100.0
)
db.add(trade)
db.commit()

print(f"✅ Successfully seeded 1 trade for {trader_wallet}")
db.close()