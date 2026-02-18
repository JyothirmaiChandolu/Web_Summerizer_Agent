import requests
import logging
from typing import List, Dict
from config import SERPAPI_KEY, SEARCH_TIMEOUT

logger = logging.getLogger(__name__)

def serpapi_search(query: str, num_results: int = 5, language: str = "en") -> List[Dict]:
    """Search using SerpAPI"""
    url = "https://serpapi.com/search.json"
    params = {
        "engine": "google",
        "q": query,
        "num": num_results,
        "hl": language,
        "api_key": SERPAPI_KEY
    }
    try:
        response = requests.get(url, params=params, timeout=SEARCH_TIMEOUT)
        data = response.json()
        results = []
        for item in data.get("organic_results", [])[:num_results]:
            results.append({
                "title": item.get("title", ""),
                "link": item.get("link", ""),
                "snippet": item.get("snippet", "")
            })
        return results
    except Exception as e:
        logger.error(f"Search error: {e}")
        return []