import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup directories
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)

# API Keys
OPENAI_API_KEY = os.getenv("API_KEY")
SERPAPI_KEY = os.getenv("SERP_API")

# Global settings
DEFAULT_LANGUAGE = "en"
DEFAULT_NUM_SOURCES = 4
MAX_AGENT_ITERATIONS = 20
MAX_EXECUTION_TIME = 240
SEARCH_TIMEOUT = 10
SCRAPE_TIMEOUT = 10
MAX_CONTENT_LENGTH = 3000
SUMMARY_CONTENT_LENGTH = 2000
FINAL_SUMMARY_LENGTH = 8000