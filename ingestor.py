import requests
import time
import random

SERVER_URL = "http://127.0.0.1:8000/api/trades/ingest"

def simulate_whale_trade():
    markets = [
        {"id": "111", "title": "Will interest rates drop in June?"},
        {"id": "222", "title": "Will SpaceX launch Starship this month?"},
        {"id": "333", "title": "Who will win the NBA Finals?"}
    ]
    market = random.choice(markets)
    
    payload = {
        "wallet_address": "0xWhale" + str(random.randint(1, 5)), # Simulating 5 different whales
        "market_id": market["id"],
        "market_title": market["title"],
        "side": random.choice(["Yes", "No"]),
        "entry_price": round(random.uniform(0.10, 0.90), 2),
        "actual_trade_size": round(random.uniform(1000, 50000), 2)
    }
    
    try:
        response = requests.post(SERVER_URL, json=payload)
        if response.status_code == 201:
            print(f"✅ Ingested: {payload['wallet_address']} -> {payload['market_title']}")
        else:
            print(f"❌ Failed: {response.text}")
    except Exception as e:
        print(f"⚠️ Server not reachable: {e}")

if __name__ == "__main__":
    print("🚀 Ingestion Bot Started. Feeding data to server...")
    while True:
        simulate_whale_trade()
        time.sleep(8)