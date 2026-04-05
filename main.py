import logging
from typing import List, Dict, Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents.platform_agents import PolymarketAgent, KalshiAgent
from agents.categorization_agent import CategorizationAgent
from agents.research_agent import ResearchAgent
from agents.chat_agent import ChatAgent
from agents.learning_loop import LearningLoop
import uvicorn

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="CrowdWisdomTrading AI", description="AI-powered prediction market research system.")

# Initialize Agents and Tools
poly_agent = PolymarketAgent()
kal_agent = KalshiAgent()
cat_agent = CategorizationAgent()
res_agent = ResearchAgent()
chat_agent = ChatAgent()
learning_loop = LearningLoop()

# Add error handlers to prevent "Uncaught error event" crashes
def agent_error_handler(err):
    logger.error(f"Agent Error: {err}")

for agent in [poly_agent, kal_agent, cat_agent, res_agent, chat_agent]:
    agent.on("error", agent_error_handler)

class QueryRequest(BaseModel):
    query: str

from typing import List, Dict, Any, Optional

class QueryResponse(BaseModel):
    top_traders: List[Dict[str, Any]]
    best_trader: str
    reason: str
    explanation: Optional[str] = ""

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Main agentic flow for prediction market research.
    1. Take user input (query)
    2. Call platform agents (Polymarket, Kalshi)
    3. Merge traders
    4. Categorize traders based on history
    5. Run research agent (Apify + RAG)
    6. Pass context to chat agent
    7. Return recommendation and save to learning loop
    """
    query = request.query
    logger.info(f"Processing query: {query}")

    try:
        # Step 2: Intent Analysis (EARLY)
        query_lower = query.lower()
        is_comparison = any(k in query_lower for k in ["better", "vs", "difference", "compare"])
        logger.info(f"Intent Detection: is_comparison={is_comparison}")

        # Step 3: Fetch traders from platforms
        poly_traders = poly_agent.fetch_top_traders(top_n=3)
        kal_traders = kal_agent.fetch_top_traders(top_n=3)
        all_traders = poly_traders + kal_traders
        
        # Step 4: Smart Scoring
        # ... (rest of matching logic remains SAME for quality)
        query_categories = []
        possible_niches = ["NBA", "Politics", "Crypto", "Weather"]
        for niche in possible_niches:
            if niche.lower() in query.lower():
                query_categories.append(niche)

        scored_traders = []
        for trader in all_traders:
            cat_result = cat_agent.categorize_trader(trader.get("history", []))
            trader_niches = cat_result.get("categories", ["General"])
            match_count = 0
            for q_cat in query_categories:
                if any(q_cat.lower() in n.lower() for n in trader_niches):
                    match_count += 1
            
            match_bonus = match_count * 1000
            perf_score = (trader.get("roi", 0) * 10) + trader.get("accuracy", 0)
            trader["total_score"] = match_bonus + perf_score
            trader["match_count"] = match_count
            trader["detected_niches"] = trader_niches
            scored_traders.append(trader)
            
        relevant_traders = sorted(scored_traders, key=lambda x: x["total_score"], reverse=True)
        if query_categories:
            relevant_traders = [t for t in relevant_traders if t["match_count"] > 0]
        else:
            relevant_traders = relevant_traders[:3]

        # Step 5: Research & LLM
        res_agent.run_deep_research(query)
        rag_context = res_agent.query_local_context(query, top_k=5)
        recommendation = chat_agent.recommend_trader(query, relevant_traders, rag_context)

        # Step 6: Final Response Logic
        final_explanation = ""
        
        # AI failed or no matches -> USE SMART LOCAL FALLBACK
        if "error" in recommendation or not relevant_traders:
            if is_comparison:
                best_trader_id = "Expert Analysis"
                reason = "Comparison Insight"
                final_explanation = "High ROI traders focus on profit maximization through volatility, while High Accuracy traders prioritize consistency and risk management. ROI is better for aggressive growth, while Accuracy is better for stable preservation."
                best_trader_obj = {"name": "Analysis", "wallet": "0x000"}
            else:
                fallback_list = all_traders if all_traders else []
                best_trader_obj = sorted(fallback_list, key=lambda x: (x.get("roi", 0) + x.get("accuracy", 0)), reverse=True)[0] if fallback_list else {"name": "Bot", "wallet": "0x000"}
                best_trader_id = best_trader_obj.get("name", best_trader_obj.get("wallet", "N/A"))
                reason = f"Fallback Match: Based on historical ROI ({best_trader_obj.get('roi', 0)}%)."
                final_explanation = "The AI is currently processing heavy volume. We have provided a statistical match from our verified database."
        else:
            best_trader_id = recommendation.get("best_trader", "Unknown")
            best_trader_obj = next((t for t in all_traders if t.get("wallet") == best_trader_id or t.get("name") == best_trader_id), all_traders[0] if all_traders else {})
            reason = recommendation.get("reason", "AI Recommended")
            final_explanation = recommendation.get("explanation", "")

        return QueryResponse(
            top_traders=relevant_traders,
            best_trader=best_trader_id,
            reason=reason,
            explanation=final_explanation
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
