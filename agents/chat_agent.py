from pyee import EventEmitter
from agents.base_agent import AIAgent
from typing import List, Dict, Any
import json
import re

class ChatAgent(EventEmitter):
    def __init__(self, model: str = None):
        super().__init__()
        self.agent = AIAgent(
            system_prompt="""You are a Prediction Market Consultant.
            Determine if the user wants a TRADER RECOMMENDATION or a CONCEPTUAL COMPARISON.
            
            - RECOMMENDATION: Pick the best trader from the provided list based on query/niche/ROI/Acc.
            - COMPARISON: Explain the differences (e.g. ROI vs Accuracy) and provide an expert opinion.
            
            IMPORTANT: Your entire response MUST be a single JSON object.
            Format:
            {
                "best_trader": "Name (or 'Comparison')",
                "reason": "Brief reasoning",
                "explanation": "Detailed professional analysis (mandatory for comparisons)",
                "top_traders": [...]
            }
            Do NOT include any text before or after the JSON."""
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
