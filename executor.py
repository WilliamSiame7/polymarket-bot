import logging

logger = logging.getLogger("ExecutionEngine")

class TradeExecutor:
    def __init__(self, live_mode=False):
        self.live_mode = live_mode

    def execute(self, market_id, side, size):
        if not self.live_mode:
            logger.info(f"🛑 DRY RUN: Would have executed {side} on {market_id} for ${size}")
            return False
        
        # This is where your live API code will go later
        logger.info(f"🚀 LIVE TRADE: Executing {side} on {market_id}")
        return True

# Use this to instantiate the executor in your app.py
# executor = TradeExecutor(live_mode=False)