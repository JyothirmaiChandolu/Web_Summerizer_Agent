from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from datetime import datetime
import logging
from pathlib import Path

# Import configuration
from config import BASE_DIR, STATIC_DIR, OPENAI_API_KEY

# Import models
from models import (
    ResearchRequest, 
    DownloadRequest, 
    SourceResult, 
    ResearchResponse
)

# Import core functionality
from llm import initialize_openai_llm, reset_token_counter, get_token_counter
from agent import initialize_agent
from research import run_research_agent
from search import serpapi_search
from agent_tools import get_agent_summaries
from utils import generate_formatted_report

# Import logging system
from research_logger import create_research_logger, set_research_logger, get_research_logger

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI()

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("Starting application...")
    try:
        initialize_openai_llm()
        initialize_agent()
        logger.info("✅ Application started successfully")
    except Exception as e:
        logger.error(f"Startup error: {e}")

@app.get("/")
async def root():
    """Serve the main HTML page"""
    possible_paths = [
        BASE_DIR / "index.html",
        BASE_DIR / "static" / "index.html",
        Path("index.html"),
        Path("static/index.html")
    ]
    
    for index_path in possible_paths:
        if index_path.exists():
            logger.info(f"Serving index.html from: {index_path}")
            return FileResponse(index_path)
    
    logger.error("index.html not found in any location")
    return {
        "message": "AI Research Agent API", 
        "status": "active", 
        "error": "index.html not found"
    }

@app.post("/api/research")
async def research(request: ResearchRequest):
    """Main research endpoint with comprehensive logging"""
    research_logger = None
    
    try:
        logger.info(
            f"🔍 Research request: {request.query} "
            f"(sources: {request.num_sources}, language: {request.language})"
        )
        
        research_logger = create_research_logger()
        set_research_logger(research_logger)
        
        # Start logging session
        session_id = research_logger.start_session(
            request.query,
            request.num_sources,
            request.language
        )
        
        # Reset token counter for this session
        reset_token_counter()
        
        # Run the research agent
        agent_result = run_research_agent(
            request.query, 
            request.num_sources, 
            request.language
        )
        
        all_search_results = serpapi_search(
            request.query, 
            request.num_sources + 5,  
            request.language
        )
        
        # Get collected summaries
        agent_summaries = get_agent_summaries()
        scraped_count = len(agent_summaries)
        
        sources = []
        for i in range(request.num_sources):
            if i < len(all_search_results):
                result = all_search_results[i]
                status = "completed" if i < scraped_count else "failed"
                summary = agent_summaries[i] if i < scraped_count else None
                sources.append(SourceResult(
                    title=result["title"],
                    link=result["link"],
                    snippet=result["snippet"],
                    status=status,
                    summary=summary
                ))
            else:
                sources.append(SourceResult(
                    title=f"Source {i + 1} (Not Found)",
                    link="",
                    snippet="No search result available for this source",
                    status="failed",
                    summary=None
                ))
        
        token_counter = get_token_counter()
        token_stats = token_counter.get_totals()
        
        total_steps = agent_result.get("total_steps", 0)
        final_summary = agent_result.get("output", "No summary generated")
        research_logger.end_session(final_summary=final_summary)
        stats = research_logger.get_stats()
        log_path = research_logger.get_log_path()
        
        logger.info(
            f"✅ Research completed - Session: {session_id}\n"
            f"   Sources: {scraped_count}/{request.num_sources}\n"
            f"   Steps: {total_steps}\n"
            f"   Tokens: {stats['total_tokens']} (input: {stats['input_tokens']}, output: {stats['output_tokens']})\n"
            f"   Log: {log_path}"
        )
        
        set_research_logger(None)
        return ResearchResponse(
            stage="completed",
            message=(
                f"Research completed with {scraped_count}/{request.num_sources} sources successfully analyzed\n"
                f"Agent steps: {total_steps} | Tokens: {stats['total_tokens']} "
                f"(input: {stats['input_tokens']}, output: {stats['output_tokens']})\n"
                f"Session ID: {session_id} | Log: {log_path}"
            ),
            sources=sources,
            final_summary=final_summary
        )
        
    except Exception as e:
        logger.error(f"Research endpoint error: {e}", exc_info=True)
        if research_logger:
            research_logger.end_session(error=str(e))
            set_research_logger(None)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/download")
async def download_report(request: DownloadRequest):
    """Generate and download formatted research report"""
    try:
        logger.info(f"📥 Generating report for query: {request.query}")
        report = generate_formatted_report(request.query, request.summary)
        return Response(
            content=report,
            media_type="text/plain",
            headers={
                "Content-Disposition": f"attachment; filename=research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            }
        )
    except Exception as e:
        logger.error(f"Download error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    from llm import llm
    from agent import agent_executor
    from agent_tools import target_sources
    return {
        "status": "healthy",
        "llm_loaded": llm is not None,
        "agent_loaded": agent_executor is not None,
        "openai_key_present": bool(OPENAI_API_KEY),
        "current_target_sources": target_sources
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)