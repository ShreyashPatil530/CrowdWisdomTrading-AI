from pyee import EventEmitter
from agents.base_agent import AIAgent
from typing import List, Dict, Any
import json
import re

class ChatAgent(EventEmitter):
    def __init__(self, model: str = None):
        super().__init__()
        self.agent = AIAgent(
            system_prompt="""
            Recommend the best trader to copy for the user's query about a prediction market event.
            Use the provided context and trader stats.
            Return a JSON object:
            {
                "top_traders": [...],
                "best_trader": "...",
                "reason": "..."
            }
            Only return the JSON.
            """
        )
        
        # Propagate events
        self.agent.on("error", lambda e: self.emit("error", e))
        self.agent.on("thinking:start", lambda: self.emit("thinking:start"))
        self.agent.on("thinking:end", lambda: self.emit("thinking:end"))
        self.agent.on("item:update", lambda c: self.emit("item:update", c))

    def recommend_trader(self, query: str, traders: List[Dict[str, Any]], context: List[Dict[str, Any]]):
        """
        Input: query, trader data, context
        Output: JSON recommendation
        """
        prompt = f"""
        User Query: {query}
        
        Available Traders:
        {json.dumps(traders, indent=2)}
        
        RAG Context (News/Sentiment):
        {json.dumps(context, indent=2)}
        
        Recommend the best trader to copy for this specific query.
        """
        
        try:
            response = self.agent.chat(prompt)
            # Find the JSON block
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            return {"error": "Invalid JSON response", "raw": response}
        except Exception as e:
            return {"error": str(e)}
