import pandas as pd
from sqlalchemy import create_engine
import os

engine = create_engine(os.getenv("DATABASE_URL"))

def get_whale_leaderboard():
    query = """
    SELECT t.wallet_address, count(tr.id) as trade_count, avg(tr.entry_price) as avg_entry
    FROM traders t
    JOIN trades tr ON t.id = tr.trader_id
    GROUP BY t.wallet_address
    ORDER BY trade_count DESC
    """
    df = pd.read_sql(query, engine)
    print("--- Whale Leaderboard ---")
    print(df.head(10))
    return df

if __name__ == "__main__":
    get_whale_leaderboard()