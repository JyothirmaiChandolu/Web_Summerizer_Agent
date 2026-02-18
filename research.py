import logging
from typing import Dict
from agent import get_agent_executor
from agent_tools import set_agent_config, get_agent_summaries, reset_agent_summaries
from search import serpapi_search
from scraper import scrape_website
from llm import get_summary_chain, get_reduce_chain, initialize_openai_llm
from utils import format_summary
from config import SUMMARY_CONTENT_LENGTH, FINAL_SUMMARY_LENGTH

logger = logging.getLogger(__name__)

def run_research_agent(user_query: str, num_sources: int, language: str = "en") -> Dict:
    """Run the research agent"""
    from research_logger import get_research_logger
    
    research_logger = get_research_logger()
    
    reset_agent_summaries()
    set_agent_config(language, num_sources)
    logger.info(f"🤖 Starting research for: {user_query} (Target: {num_sources} sources)")
    
    if research_logger:
        research_logger.log("")
        research_logger.log("=" * 80)
        research_logger.log("AGENT EXECUTION STARTED")
        research_logger.log("=" * 80)
    
    try:
        executor = get_agent_executor()
        result = executor.invoke({"input": user_query})
        agent_summaries = get_agent_summaries()
        
        # Count intermediate steps
        intermediate_steps = result.get("intermediate_steps", [])
        total_steps = len(intermediate_steps)
        
        if research_logger:
            research_logger.log("")
            research_logger.log(f"✅ Agent execution completed with {total_steps} intermediate steps")
            research_logger.log(f"✅ Collected {len(agent_summaries)} summaries")
        
        logger.info(f"✅ Research completed. Collected {len(agent_summaries)} summaries")
        
        output = result.get("output", "")
        
        # Clean up the output
        if "Final Answer:" in output:
            output = output.split("Final Answer:")[-1].strip()
        
        lines = output.split('\n')
        clean_lines = []
        for line in lines:
            stripped = line.strip()
            if not any(stripped.startswith(prefix) for prefix in 
                      ['Thought:', 'Action:', 'Observation:', 'Question:']):
                clean_lines.append(line)
        output = '\n'.join(clean_lines).strip()
        
        return {
            "output": output,
            "summaries_collected": len(agent_summaries),
            "intermediate_steps": intermediate_steps,
            "total_steps": total_steps
        }
        
    except Exception as e:
        logger.error(f"Agent error: {str(e)}", exc_info=True)
        
        if research_logger:
            research_logger.log(f"❌ Agent error: {str(e)}", level="ERROR")
            research_logger.log("🔧 Attempting manual fallback...", level="WARNING")
        
        logger.info("🔧 Attempting manual fallback...")
        
        try:
            return _manual_fallback_research(user_query, num_sources, language)
        except Exception as e2:
            logger.error(f"Fallback failed: {str(e2)}")
            if research_logger:
                research_logger.log(f"❌ Fallback also failed: {str(e2)}", level="ERROR")
            return {
                "output": f"Research failed: {str(e2)}",
                "summaries_collected": 0,
                "intermediate_steps": [],
                "total_steps": 0
            }

def _manual_fallback_research(user_query: str, num_sources: int, language: str) -> Dict:
    """Manual fallback when agent fails"""
    from research_logger import get_research_logger
    research_logger = get_research_logger()
    
    if research_logger:
        research_logger.log("")
        research_logger.log("=" * 80)
        research_logger.log("MANUAL FALLBACK MODE")
        research_logger.log("=" * 80)
    
    summaries = []
    results = serpapi_search(user_query, num_results=num_sources + 2, language=language)
    
    if research_logger:
        research_logger.log(f"🔍 Search returned {len(results)} results")
    
    for i, item in enumerate(results[:num_sources], 1):
        url = item['link']
        
        if research_logger:
            research_logger.log(f"📄 [{i}/{num_sources}] Scraping: {url}")
        
        content = scrape_website(url)
        if content and content != "No content found" and len(content) > 100:
            if research_logger:
                research_logger.log(f"✅ Scraped {len(content)} characters")
                research_logger.log("🤖 Generating summary...")
            
            initialize_openai_llm()
            summary_chain = get_summary_chain()
            response = summary_chain.invoke({"content": content[:SUMMARY_CONTENT_LENGTH]})
            summary = response.content if hasattr(response, 'content') else str(response)
            summaries.append(summary)
            
            logger.info(f"✅ Collected summary {len(summaries)}")
            if research_logger:
                research_logger.log(f"✅ Summary {len(summaries)} generated")
                research_logger.increment_summary()
            
            if len(summaries) >= num_sources:
                break
        else:
            if research_logger:
                research_logger.log(f"❌ Failed to scrape or insufficient content", level="WARNING")
    
    if summaries:
        if research_logger:
            research_logger.log("")
            research_logger.log("📊 Generating final combined summary...")
        
        combined = "\n\n---\n\n".join(summaries)
        reduce_chain = get_reduce_chain()
        response = reduce_chain.invoke({"chunks": combined[:FINAL_SUMMARY_LENGTH]})
        final_text = response.content if hasattr(response, 'content') else str(response)
        formatted = format_summary(final_text)
        
        if research_logger:
            research_logger.log("✅ Final summary generated in fallback mode")
        
        return {
            "output": formatted,
            "summaries_collected": len(summaries),
            "intermediate_steps": [],
            "total_steps": num_sources  # Approximate step count for fallback
        }
    
    if research_logger:
        research_logger.log("❌ No summaries collected in fallback mode", level="ERROR")
    
    return {
        "output": "Unable to complete research - no summaries collected",
        "summaries_collected": 0,
        "intermediate_steps": [],
        "total_steps": 0
    }