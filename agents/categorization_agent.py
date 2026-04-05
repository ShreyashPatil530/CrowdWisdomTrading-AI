from pyee import EventEmitter
from agents.base_agent import AIAgent
from typing import List, Dict

class CategorizationAgent(EventEmitter):
    def __init__(self, model: str = None):
        super().__init__()
        self.agent = AIAgent(
            system_prompt="""Categorize prediction market traders into niches based on their trade history.
Categories: NBA, Politics, Weather, Crypto.
Return a simple JSON like: {"category": "nba", "confidence": 0.8}
Only return the JSON."""
        )
        
        # Propagate events
        self.agent.on("error", lambda e: self.emit("error", e))
        self.agent.on("item:update", lambda c: self.emit("item:update", c))

    def categorize_trader(self, history: List[str]):
        """
        Input: trader history
        Output: category label
        """
        prompt = f"Categorize this trader history: {', '.join(history)}"
        try:
            response = self.agent.chat(prompt)
            # Find the JSON block in the response
            import json
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            return {"category": "General", "confidence": 0.5}
        except Exception as e:
            return {"category": "General", "error": str(e)}

# Simple usage
if __name__ == "__main__":
    cat_agent = CategorizationAgent()
    # print(cat_agent.categorize_trader(["NBA: Warriors win", "NBA: Nets lose"]))
