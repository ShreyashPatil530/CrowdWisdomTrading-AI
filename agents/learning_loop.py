import json
import os
import logging
from typing import List, Dict, Any
from config import LEARNING_LOOP_FILE

logger = logging.getLogger(__name__)

class LearningLoop:
    def __init__(self, file_path: str = LEARNING_LOOP_FILE):
        self.file_path = file_path
        self.memories = self._load_memories()

    def add_prediction(self, query: str, trader: Dict[str, Any], context: List[Dict[str, Any]]):
        """
        Store a new prediction for the future to be reviewed.
        """
        prediction = {
            "query": query,
            "recommended_trader": trader,
            "context": context,
            "status": "pending",
            "outcome": None,
            "trader_weight_adjustment": 0
        }
        self.memories.append(prediction)
        self._save_memories()
        logger.info(f"Added prediction to learning loop: {query} -> {trader.get('wallet', 'Unknown')}")
        return prediction

    def resolve_predictions(self, query_id: int, outcome: str):
        """
        Input: a prediction ID and its outcome.
        Adjust the weights of the trader accordingly.
        """
        # In a real system, you'd match by IDs. 
        # For this example, let's say we find by query.
        for pred in self.memories:
            if pred.get("query") == query_id and pred.get("status") == "pending":
                pred["status"] = "resolved"
                pred["outcome"] = outcome
                # Simple weight logic
                if outcome == "success":
                    pred["trader_weight_adjustment"] = 1
                else:
                    pred["trader_weight_adjustment"] = -1
                
        self._save_memories()

    def _save_memories(self):
        with open(self.file_path, "w") as f:
            json.dump(self.memories, f, indent=4)

    def _load_memories(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, "r") as f:
                return json.load(f)
        return []

# Simple usage
if __name__ == "__main__":
    loop = LearningLoop()
    # loop.add_prediction("NBA Warriors win", {"wallet": "0xabc", "accuracy": 78}, [])
