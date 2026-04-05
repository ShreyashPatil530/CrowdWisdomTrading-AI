from pyee import EventEmitter
from agents.base_agent import AIAgent
from typing import List, Dict

class CategorizationAgent(EventEmitter):
    def __init__(self, model: str = None):
        super().__init__()
        self.agent = AIAgent(
            system_prompt="""Categorize prediction market queries and traders into niches.
            Return a JSON object with a list of categories.
            Example: {"categories": ["Politics", "Crypto"], "confidence": 0.95}
            Common niches: NBA, Politics, Weather, Crypto, General.
            Do NOT include any text before or after the JSON."""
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
            return {"categories": ["General"], "confidence": 0.5}
        except Exception as e:
            return {"categories": ["General"], "error": str(e)}

# Simple usage
if __name__ == "__main__":
    cat_agent = CategorizationAgent()
    # print(cat_agent.categorize_trader(["NBA: Warriors win", "NBA: Nets lose"]))
