import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
import urllib.parse
import random

# --- 1. SETUP CLOUD DATABASE ---
load_dotenv()
db_user = "postgres"
db_password = urllib.parse.quote_plus(os.getenv("DB_PASSWORD", ""))
db_host = "db.ytwqkzzcaqcqsingpdhv.supabase.co"
db_port = "6543"
db_name = "postgres"
DATABASE_URL = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_engine(DATABASE_URL)

def run_performance_analysis(target_wallet: str):
    print(f"--- 📊 Analyzing PnL for Whale: {target_wallet} ---")
    
    # 2. Fetch trades from Supabase
    query = f"SELECT * FROM trades WHERE trader_id IN (SELECT id FROM traders WHERE wallet_address = '{target_wallet}')"
    
    try:
        df = pd.read_sql(query, engine)
    except Exception as e:
        print(f"❌ Database Error: {e}")
        return
    
    if df.empty:
        print(f"⚠️ No trades found for {target_wallet}. Make sure ingestor.py has captured data for them.")
        return

    # 3. Simulate Market Resolutions (Win/Loss)
    # NOTE: In a live bot, you will fetch the real outcome from Polymarket using market_id
    # For now, we simulate a realistic 55% win rate
    df['market_outcome'] = [random.choices([0.0, 1.0], weights=[45, 55])[0] for _ in range(len(df))]
    
    # 4. Calculate Gross Profit
    # If the market resolves to 1 (Yes), the value of the share is $1.00. 
    df['exit_value'] = df['market_outcome'] * 1.0
    df['gross_profit'] = (df['actual_trade_size'] / df['entry_price']) * (df['exit_value'] - df['entry_price'])
    
    # 5. Apply "Real World" Tax (Fees + Slippage)
    FEE_RATE = 0.01 # Assuming 1% cost to get in and out
    df['net_profit'] = df['gross_profit'] - (df['actual_trade_size'] * FEE_RATE)
    
    # 6. Generate the Report
    total_trades = len(df)
    win_rate = (df['market_outcome'].sum() / total_trades) * 100
    total_pnl = df['net_profit'].sum()
    total_volume = df['actual_trade_size'].sum()
    
    print("\n--- Strategy Summary ---")
    print(f"Total Trades Analyzed: {total_trades}")
    print(f"Total Trading Volume:  ${total_volume:,.2f}")
    print(f"Simulated Win Rate:    {win_rate:.1f}%")
    
    if total_pnl > 0:
        print(f"Estimated Net PnL:     ✅ +${total_pnl:,.2f}")
    else:
        print(f"Estimated Net PnL:     ❌ -${abs(total_pnl):,.2f}")
    
    print("\n--- Recent Trades (Slippage Adjusted) ---")
    print(df[['market_title', 'side', 'entry_price', 'market_outcome', 'net_profit']].tail(5))

if __name__ == "__main__":
    # If you want to test the dummy data we seeded earlier, use "0x777"
    # Otherwise, use one of the simulated whales like "0xWhale1"
    run_performance_analysis("0x777")