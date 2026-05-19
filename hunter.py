import requests
import json

def get_top_markets():
    print("🔍 Hunting for High-Volume Polymarket Events...")
    # The Gamma API is Polymarket's public data endpoint
    url = "https://gamma-api.polymarket.com/events?limit=10&active=true&closed=false"
    
    try:
        response = requests.get(url)
        if response.status_code != 200:
            print("❌ Failed to fetch markets from Gamma API.")
            return

        events = response.json()
        
        # Sort events by volume
        events.sort(key=lambda x: float(x.get('volume', 0)), reverse=True)

        print("\n--- 🐋 TOP WHALE HABITATS (Highest Volume Markets) ---")
        for i, event in enumerate(events[:5], 1):
            title = event.get('title', 'Unknown Market')
            volume = float(event.get('volume', 0))
            url_slug = event.get('slug', '')
            
            print(f"{i}. {title}")
            print(f"   Volume: ${volume:,.2f}")
            print(f"   Link:   https://polymarket.com/event/{url_slug}\n")
            
        print("💡 NEXT STEP:")
        print("Click the links above, go to the 'Top Holders' tab on the Polymarket UI,")
        print("and copy the wallet addresses of the top profitable accounts into your database.")

    except Exception as e:
        print(f"⚠️ Error: {e}")

if __name__ == "__main__":
    get_top_markets()