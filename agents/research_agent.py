from pyee import EventEmitter
from agents.base_agent import AIAgent
from tools.apify_tool import ApifyResearcher
from tools.vector_store import VectorStore
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class ResearchAgent(EventEmitter):
    def __init__(self, model: str = None):
        super().__init__()
        self.researcher = ApifyResearcher()
        self.vector_store = VectorStore()
        # Modular AIAgent with tool support
        self.agent = AIAgent(
            model=model,
            system_prompt="""Extract key trading signals, sentiment, and news facts from research tools.
            Use the 'search_web' tool to find latest news.
            Return a structured summary of the findings."""
        )
        # Register tools in AIAgent schema
        self._register_tools()
        
        # Propagate events from inner agent to outer agent
        self.agent.on("error", lambda e: self.emit("error", e))
        self.agent.on("thinking:start", lambda: self.emit("thinking:start"))
        self.agent.on("thinking:end", lambda: self.emit("thinking:end"))
        self.agent.on("tool:call", lambda n, a: self.emit("tool:call", n, a))
        self.agent.on("item:update", lambda c: self.emit("item:update", c))

    def _register_tools(self):
        """
        Register search and RAG tools as functions following the OpenRouter Skill schema.
        """
        # Register Search tool
        search_schema = {
            "name": "search_web",
            "description": "Scrape news and social sentiment about an event.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The event to search for."}
                },
                "required": ["query"]
            }
        }
        self.agent.add_tool(search_schema, self.execute_search)

    def execute_search(self, query: str):
        """
        Execute the tool via researcher and vector store logic.
        """
        logger.info(f"Research Tool: searching {query}")
        raw_data = self.researcher.scrape_event_data(query)
        
        # Process and index in vector store
        docs = []
        if isinstance(raw_data, list):
            for item in raw_data:
                text = f"{item.get('title', '')}: {item.get('snippet', '')}"
                docs.append({"text": text, "url": item.get('url', ''), "query": query})
        
        if docs:
            self.vector_store.add_documents(docs)
            return {"status": "success", "results_stored": len(docs), "message": f"Scraped {len(docs)} documents."}
        return {"status": "failure", "message": "No data found."}

    def run_deep_research(self, topic: str):
        """
        Execute research using context-aware agent loop.
        """
        return self.agent.send_message(f"Run deep research on: {topic}")

    def query_local_context(self, query: str, top_k: int = 5):
        """
        Retrieve locally stored RAG context.
        """
        return self.vector_store.query_documents(query, top_k)
