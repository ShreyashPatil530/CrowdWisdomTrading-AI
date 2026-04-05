import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

# Model Configuration
DEFAULT_MODEL = "meta-llama/llama-3-8b-instruct:free"

# Paths
DATA_DIR = os.path.join(os.getcwd(), "data")
TRADERS_FILE = os.path.join(DATA_DIR, "traders.json")
EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")
LEARNING_LOOP_FILE = os.path.join(DATA_DIR, "learning_loop.json")

# Create directories if they don't exist
for path in [DATA_DIR, EMBEDDINGS_DIR]:
    if not os.path.exists(path):
        os.makedirs(path)
