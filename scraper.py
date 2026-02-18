import requests
import logging
from bs4 import BeautifulSoup
from typing import Optional
from config import SCRAPE_TIMEOUT, MAX_CONTENT_LENGTH

logger = logging.getLogger(__name__)

def scrape_website(url: str) -> Optional[str]:
    """Scrape website content"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=SCRAPE_TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        # Remove unnecessary elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        # Extract paragraphs
        paragraphs = soup.find_all("p")
        text_content = "\n".join(
            p.get_text(strip=True) for p in paragraphs 
            if len(p.get_text(strip=True)) > 50
        )
        return text_content[:MAX_CONTENT_LENGTH] if text_content else "No content found"
    except Exception as e:
        logger.error(f"Error scraping {url}: {str(e)}")
        return None