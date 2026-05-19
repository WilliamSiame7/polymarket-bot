import requests
import os

def send_telegram_alert(message):
    token = "YOUR_BOT_TOKEN_HERE"
    chat_id = "YOUR_CHAT_ID_HERE"
    url = f"https://api.telegram.org/bot{token}/sendMessage?chat_id={chat_id}&text={message}"
    requests.get(url)

# Example usage:
# send_telegram_alert("🚨 Whale 0x777 just entered a Long position on SpaceX!")