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

class QueryResponse(BaseModel):
    top_traders: List[Dict[str, Any]]
    best_trader: str
    reason: str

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
        # Step 2: Fetch traders from platforms
        poly_traders = poly_agent.fetch_top_traders(top_n=3)
        kal_traders = kal_agent.fetch_top_traders(top_n=3)
        
        # Step 3: Merge traders
        all_traders = poly_traders + kal_traders
        
        # Step 4: Categorize traders (filter relevant ones based on category)
        # For simplicity, we'll categorize all and filter by the best match to the query.
        relevant_traders = []
        for trader in all_traders:
            cat_result = cat_agent.categorize_trader(trader.get("history", []))
            trader["niche"] = cat_result.get("category", "General")
            trader["niche_confidence"] = cat_result.get("confidence", 0.5)
            # Basic matching (improve with LLM)
            if trader["niche"].lower() in query.lower() or trader["niche"] == "General":
                relevant_traders.append(trader)
        
        # If no specific niche match, use all traders
        if not relevant_traders:
            relevant_traders = all_traders

        # Step 5: Run research agent (Apify + RAG)
        # This scrapes news/sentiment and returns from vector store
        res_agent.run_deep_research(query)
        rag_context = res_agent.query_local_context(query, top_k=5)
        
        # Step 6: Pass all to chat agent for decision
        recommendation = chat_agent.recommend_trader(query, relevant_traders, rag_context)

        # Step 7: Handle recommendation and learning loop
        if "error" in recommendation:
            raise HTTPException(status_code=500, detail=recommendation["error"])

        best_trader_id = recommendation.get("best_trader", "Unknown")
        best_trader_obj = next((t for t in all_traders if t.get("wallet") == best_trader_id), all_traders[0] if all_traders else {})
        
        learning_loop.add_prediction(query, best_trader_obj, rag_context)

        return QueryResponse(
            top_traders=relevant_traders,
            best_trader=best_trader_id,
            reason=recommendation.get("reason", "Recommendation from AI Agent based on ROI and Accuracy.")
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
