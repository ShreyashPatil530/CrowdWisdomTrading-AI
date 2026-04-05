import os
from apify_client import ApifyClient
from config import APIFY_API_TOKEN
import logging

logger = logging.getLogger(__name__)

class ApifyResearcher:
    def __init__(self):
        if not APIFY_API_TOKEN:
            logger.warning("APIFY_API_TOKEN not found in config.")
        self.client = ApifyClient(APIFY_API_TOKEN)

    def scrape_event_data(self, query: str):
        """
        Scrape news and social sentiment related to a prediction market event.
        We'll use a general scraper like 'apify/google-search-scraper' for this example.
        """
        if not APIFY_API_TOKEN:
            return "Apify Token not configured. Returning dummy data."

        try:
            # For demonstration, we'll use a basic search.
            # In production, you'd use a more specific scraper or multiple ones.
            run_input = {
                "queries": f"latest news and sentiment about {query}",
                "maxPagesPerQuery": 1,
                "resultsPerPage": 5,
                "type": "SEARCH"
            }

            # Run the Actor and wait for it to finish
            run = self.client.actor("apify/google-search-scraper").call(run_input=run_input)

            # Fetch Results from the run's dataset
            results = []
            for item in self.client.dataset(run["defaultDatasetId"]).iterate_items():
                results.append(item)

            return results
        except Exception as e:
            logger.error(f"Error during Apify scraping: {e}")
            return f"Error: {e}"

# Simple usage
if __name__ == "__main__":
    researcher = ApifyResearcher()
    # print(researcher.scrape_event_data("NBA Golden State Warriors vs Lakers"))
