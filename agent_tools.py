import logging
from typing import List
from search import serpapi_search
from scraper import scrape_website
from llm import get_summary_chain, get_reduce_chain, initialize_openai_llm
from utils import format_summary
from config import SUMMARY_CONTENT_LENGTH, FINAL_SUMMARY_LENGTH

logger = logging.getLogger(__name__)

# Global state for agent
agent_summaries: List[str] = []
current_language: str = "en"
target_sources: int = 4

def set_agent_config(language: str, num_sources: int):
    """Set agent configuration"""
    global current_language, target_sources, agent_summaries
    current_language = language
    target_sources = num_sources
    agent_summaries = []

def get_agent_summaries() -> List[str]:
    """Get collected agent summaries"""
    return agent_summaries

def reset_agent_summaries():
    """Reset agent summaries"""
    global agent_summaries
    agent_summaries = []

def search_web_tool(query: str) -> str:
    """Tool for web search - Returns URLs using SerpAPI"""
    global current_language, target_sources
    
    # Log to research logger
    from research_logger import get_research_logger
    research_logger = get_research_logger()
    if research_logger:
        research_logger.log(f"🔍 Searching web for: {query} (language: {current_language})")
        research_logger.increment_search()
        research_logger.increment_step()
    logger.info(f"🔍 Agent searching for: {query} (language: {current_language})")
    search_count = max(target_sources + 3, 8)
    results = serpapi_search(query, num_results=search_count, language=current_language)
    if results:
        urls = [r['link'] for r in results]
        logger.info(f"Found {len(urls)} URLs")
        if research_logger:
            research_logger.log(f"Found {len(urls)} URLs from search")
            for i, url in enumerate(urls, 1):
                research_logger.log(f"  {i}. {url}")
        url_list = "\n".join(f"{i+1}. {url}" for i, url in enumerate(urls))
        return f"Found {len(urls)} URLs:\n{url_list}\n\nNow scrape EXACTLY {target_sources} of these URLs using scrape_and_summarize tool."
    if research_logger:
        research_logger.log("No search results found", level="WARNING")
    return "No results found"

def scrape_and_summarize_tool(url: str) -> str:
    """Tool for scraping and summarizing a URL"""
    global agent_summaries, target_sources
    from research_logger import get_research_logger
    research_logger = get_research_logger()
    if research_logger:
        research_logger.increment_step()
    url = url.strip().strip('"').strip("'")
    if not url.startswith(('http://', 'https://')):
        if research_logger:
            research_logger.log(f"Invalid URL format: {url}", level="ERROR")
        return f"Invalid URL format: {url}"
    logger.info(f"📄 Agent scraping: {url}")
    if research_logger:
        research_logger.log(f"📄 Attempting to scrape: {url}")
        research_logger.increment_scrape(success=False)  
    content = scrape_website(url)
    if not content or content == "No content found":
        logger.warning(f"Failed to scrape: {url}")
        if research_logger:
            research_logger.log(f"Failed to scrape: {url}", level="WARNING")
        return f"Failed to scrape {url}. Try another URL. Still need {target_sources - len(agent_summaries)} more summaries."
    try:
        if research_logger:
            research_logger.log(f"Successfully scraped {len(content)} characters from {url}")
            research_logger.log("Generating summary with LLM...")
        initialize_openai_llm()
        summary_chain = get_summary_chain()
        response = summary_chain.invoke({"content": content[:SUMMARY_CONTENT_LENGTH]})
        summary = response.content if hasattr(response, 'content') else str(response)
        agent_summaries.append(summary)
        logger.info(f"Summary #{len(agent_summaries)} collected!")
        if research_logger:
            research_logger.log(f"Summary #{len(agent_summaries)} generated successfully")
            research_logger.log(f"Summary preview: {summary[:200]}...")
            research_logger.increment_summary()
            research_logger.stats["failed_scrapes"] -= 1
        remaining = target_sources - len(agent_summaries)
        if len(agent_summaries) >= target_sources:
            return f"SUCCESS! Summary #{len(agent_summaries)} added.\n\nTarget reached! You have collected {len(agent_summaries)} out of {target_sources} required summaries. Use generate_final_summary now."
        else:
            return f"SUCCESS! Summary #{len(agent_summaries)} added.\n\nProgress: {len(agent_summaries)}/{target_sources} summaries collected. Continue scraping {remaining} more URLs."
    except Exception as e:
        logger.error(f"Summarization error: {e}")
        if research_logger:
            research_logger.log(f"Summarization error: {str(e)}", level="ERROR")
        return f"Failed to summarize {url}. Error: {str(e)}"

def generate_final_summary_tool(input_text: str) -> str:
    """Tool for generating final summary"""
    global agent_summaries, target_sources
    from research_logger import get_research_logger
    research_logger = get_research_logger()
    if research_logger:
        research_logger.increment_step()
        research_logger.log(f"Generating final summary from {len(agent_summaries)} collected summaries")
    logger.info(f"Creating final summary from {len(agent_summaries)} sources...")
    if not agent_summaries:
        if research_logger:
            research_logger.log("No summaries available for final summary", level="ERROR")
        return "No summaries collected yet. Please scrape some URLs first."
    
    if len(agent_summaries) < target_sources:
        msg = f"Only {len(agent_summaries)}/{target_sources} summaries collected. Please scrape {target_sources - len(agent_summaries)} more URLs before generating final summary."
        if research_logger:
            research_logger.log(msg, level="WARNING")
        return msg
    combined = "\n\n---\n\n".join(agent_summaries)
    try:
        if research_logger:
            research_logger.log("🤖 Invoking LLM for final summary reduction...")
        initialize_openai_llm()
        reduce_chain = get_reduce_chain()
        response = reduce_chain.invoke({"chunks": combined[:FINAL_SUMMARY_LENGTH]})
        final_text = response.content if hasattr(response, 'content') else str(response)
        formatted_summary = format_summary(final_text)
        logger.info("Final summary generated!")
        if research_logger:
            research_logger.log("Final summary generated successfully")
            research_logger.log(f"Final summary length: {len(formatted_summary)} characters")
        return f"""FINAL COMPREHENSIVE SUMMARY from {len(agent_summaries)} sources:

{formatted_summary}
[RESEARCH COMPLETE - Return this as your Final Answer]"""
    
    except Exception as e:
        logger.error(f"Final summary error: {e}")
        if research_logger:
            research_logger.log(f"Final summary error: {str(e)}", level="ERROR")
        return f"Error generating final summary: {str(e)}"