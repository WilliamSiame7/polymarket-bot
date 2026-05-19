import time
import logging
import requests
from web3 import Web3, HTTPProvider
from web3.middleware import ExtraDataToPOAMiddleware 

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PolygonWhaleScanner")

FASTAPI_URL = "http://127.0.0.1:8000/api/trades/ingest"
POLYMARKET_CONTRACT = "0x4bFb41d5B3570DeFd03C39a9A4D8dE6Bd8B8982E".lower()

TARGET_WHALES = [
    "0x913a13781290abcdef1234567890abcdef123456",
    "0x33Baa3DbdcBBb085D83DBfE7C67c29352e04e46f"  
]

# THE UPGRADE: A clip of free public nodes to rotate through
RPC_ENDPOINTS = [
    "https://polygon.drpc.org",
    "https://polygon.meowrpc.com",
    "https://polygon-rpc.com",
    "https://rpc-mainnet.maticvigil.com",
    "https://1rpc.io/matic"
]

def get_web3_connection(rpc_index):
    """Creates a fresh connection to a specific RPC node."""
    url = RPC_ENDPOINTS[rpc_index]
    logger.info(f"🔄 Attempting connection to: {url}...")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
        'Content-Type': 'application/json'
    }
    
    w3 = Web3(HTTPProvider(url, request_kwargs={'headers': headers}))
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    return w3

def scan_polygon_blocks():
    current_rpc_index = 0
    w3 = get_web3_connection(current_rpc_index)
    
    try:
        last_block = w3.eth.block_number
        logger.info(f"✅ Connected! Starting scan from Block #{last_block}")
    except Exception as e:
        logger.error(f"❌ Initial connection failed. Starting rotation...")
        last_block = None

    target_wallets = [w.lower() for w in TARGET_WHALES]

    while True:
        try:
            # If we don't have a last_block (due to rotation swap), grab it
            if not last_block:
                last_block = w3.eth.block_number

            current_block = w3.eth.block_number
            
            if current_block > last_block:
                logger.info(f"🔍 Successfully parsed Block #{current_block}...")
                
                block = w3.eth.get_block(current_block, full_transactions=True)
                
                for tx in block.transactions:
                    sender = tx['from'].lower()
                    receiver = tx['to'].lower() if tx['to'] else ""
                    
                    if sender in target_wallets and receiver == POLYMARKET_CONTRACT:
                        logger.info(f"🚨 ON-CHAIN WHALE ACTIVITY DETECTED: {sender[:6]}...{sender[-4:]}")
                        
                        payload = {
                            "wallet_address": sender,
                            "market_id": "live-on-chain-execution",
                            "market_title": "Whale Contract Execution Detected",
                            "side": "YES",  
                            "entry_price": 0.50, 
                            "actual_trade_size": 1000.0 
                        }
                        
                        try:
                            response = requests.post(FASTAPI_URL, json=payload, timeout=5)
                            if response.status_code == 201:
                                logger.info("✅ Live block data routed to Quant Core.")
                        except Exception as e:
                            logger.error(f"Failed to reach FastAPI Core: {e}")
                            
                last_block = current_block
                
            time.sleep(2.5) # Slightly slower pacing to respect free tiers
            
        except Exception as e:
            error_msg = str(e).lower()
            # If the error is a rate limit, dead node, or connection drop, rotate to the next RPC
            if "limit" in error_msg or "429" in error_msg or "32001" in error_msg or "max retries" in error_msg or "failed to resolve" in error_msg:
                logger.warning(f"⚠️ Node exhausted or dead. Rotating RPC...")
                current_rpc_index = (current_rpc_index + 1) % len(RPC_ENDPOINTS)
                w3 = get_web3_connection(current_rpc_index)
                last_block = None # Force it to re-sync the block number on the next loop
                time.sleep(3)
            else:
                logger.error(f"Error scanning block: {e}")
                time.sleep(5)

if __name__ == "__main__":
    try:
        scan_polygon_blocks()
    except KeyboardInterrupt:
        logger.info("Live block scanner terminated.")