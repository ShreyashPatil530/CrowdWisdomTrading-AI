import json
import os
from pyee import EventEmitter
from config import TRADERS_FILE

class PlatformAgent(EventEmitter):
    def __init__(self, platform: str):
        super().__init__()
        self.platform = platform

    def fetch_top_traders(self, top_n: int = 5):
        """
        Fetch top traders sorted by ROI and Accuracy.
        """
        if not os.path.exists(TRADERS_FILE):
            return []
            
        with open(TRADERS_FILE, "r") as f:
            all_traders = json.load(f)
            
        # Filter by platform
        platform_traders = [t for t in all_traders if t.get("platform") == self.platform]
        
        # Sort by ROI and Accuracy (weighted 50/50 for this rank)
        platform_traders.sort(key=lambda x: (x.get("roi", 0) + x.get("accuracy", 0)), reverse=True)
        
        return platform_traders[:top_n]

class PolymarketAgent(PlatformAgent):
    def __init__(self):
        super().__init__("Polymarket")

class KalshiAgent(PlatformAgent):
    def __init__(self):
        super().__init__("Kalshi")
