import logging
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
import json

class ResearchLogger:
    """Manages logging for each research session with header and footer"""
    
    def __init__(self, base_log_dir: str = "logs", author: str = "AI Research Agent", 
                 project_name: str = "AI Research Agent", 
                 project_description: str = "Automated web research and summarization system"):
        self.base_log_dir = Path(base_log_dir)
        self.session_id = None
        self.log_file_path = None
        self.logger = None
        self.author = author
        self.project_name = project_name
        self.project_description = project_description
        self.stats = {
            "agent_steps": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "total_tokens": 0,
            "summaries_generated": 0,
            "search_calls": 0,
            "scrape_calls": 0,
            "failed_scrapes": 0,
            "start_time": None,
            "end_time": None,
            "duration_seconds": 0
        }
    
    def _write_header(self, query: str, num_sources: int, language: str):
        """Write header to log file"""
        now = datetime.now()
        
        header = "===============================================\n"
        header += "           AI RESEARCH SESSION LOG\n"
        header += "===============================================\n"
        header += f"Author Name        : {self.author}\n"
        header += f"Project Name       : {self.project_name}\n"
        header += f"Project Description: {self.project_description}\n"
        header += f"Log Session ID     : {self.session_id}\n"
        header += f"Date Created       : {now.strftime('%Y-%m-%d %H:%M:%S')}\n"
        header += "===============================================\n"
        header += "RESEARCH PARAMETERS:\n"
        header += "-----------------------------------------------\n"
        header += f"Query              : {query}\n"
        header += f"Number of Sources  : {num_sources}\n"
        header += f"Language           : {language}\n"
        header += "===============================================\n\n"
        
        with open(self.log_file_path, "w", encoding='utf-8') as f:
            f.write(header)
    
    def _write_footer(self, final_summary: str = "", error: Optional[str] = None):
        """Write footer to log file"""
        try:
            footer = "\n\n===============================================\n"
            footer += "        RESEARCH SESSION STATISTICS\n"
            footer += "===============================================\n"
            
            if error:
                footer += f"\nâŒ SESSION ENDED WITH ERROR:\n{error}\n\n"
            else:
                footer += "\nâœ… SESSION COMPLETED SUCCESSFULLY\n\n"
            
            footer += "EXECUTION METRICS:\n"
            footer += "-----------------------------------------------\n"
            footer += f"Total Agent Steps  : {self.stats['agent_steps']}\n"
            footer += f"Search Calls       : {self.stats['search_calls']}\n"
            footer += f"Scrape Attempts    : {self.stats['scrape_calls']}\n"
            footer += f"Failed Scrapes     : {self.stats['failed_scrapes']}\n"
            footer += f"Summaries Generated: {self.stats['summaries_generated']}\n\n"
            
            footer += "TOKEN USAGE:\n"
            footer += "-----------------------------------------------\n"
            footer += f"Input Tokens       : {self.stats['input_tokens']}\n"
            footer += f"Output Tokens      : {self.stats['output_tokens']}\n"
            footer += f"Total Tokens       : {self.stats['total_tokens']}\n\n"
            
            footer += "TIMING INFORMATION:\n"
            footer += "-----------------------------------------------\n"
            if self.stats['start_time']:
                footer += f"Start Time         : {self.stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}\n"
            if self.stats['end_time']:
                footer += f"End Time           : {self.stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}\n"
            footer += f"Duration           : {self.stats['duration_seconds']:.2f} seconds\n\n"
            
            if final_summary:
                footer += "FINAL SUMMARY:\n"
                footer += "-----------------------------------------------\n"
                footer += f"{final_summary}\n\n"
            
            footer += "===============================================\n"
            footer += f"Log File Path      : {self.log_file_path}\n"
            footer += f"Session ID         : {self.session_id}\n"
            footer += "===============================================\n"
            footer += "           RESEARCH SESSION LOG END\n"
            footer += "===============================================\n"
            
            with open(self.log_file_path, "a", encoding='utf-8') as f:
                f.write(footer)
            
            print(f"âœ… Footer written and logger closed for session: {self.session_id}")
            
        except Exception as e:
            print(f"âŒ ERROR: Failed to write footer: {e}")
    
    def start_session(self, query: str, num_sources: int, language: str) -> str:
        """Start a new research session with logging"""
        # Generate unique session ID (8 character UUID)
        self.session_id = uuid.uuid4().hex[:8]
        self.stats["start_time"] = datetime.now()
        
        # Create log directory structure: logs/year/month/day/
        now = datetime.now()
        log_dir = self.base_log_dir / str(now.year) / f"{now.month:02d}" / f"{now.day:02d}"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create log file with session ID
        self.log_file_path = log_dir / f"research_{self.session_id}.log"
        
        # Write header first
        self._write_header(query, num_sources, language)
        
        # Setup logger for this session
        self.logger = logging.getLogger(f"research_session_{self.session_id}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        self.logger.handlers.clear()
        
        # File handler - append mode since header is already written
        file_handler = logging.FileHandler(self.log_file_path, mode='a', encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # Log session start
        self.logger.info("=" * 80)
        self.logger.info("RESEARCH SESSION STARTED")
        self.logger.info("=" * 80)
        self.logger.info(f"Session ID: {self.session_id}")
        self.logger.info(f"Query: {query}")
        self.logger.info("=" * 80)
        self.logger.info("")
        
        print(f"Log Session ID  : {self.session_id}")
        print(f"Log File Path  : {self.log_file_path}")
        
        return self.session_id
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message to the session log file"""
        if self.logger:
            if level == "INFO":
                self.logger.info(message)
            elif level == "WARNING":
                self.logger.warning(message)
            elif level == "ERROR":
                self.logger.error(message)
            elif level == "DEBUG":
                self.logger.debug(message)
    
    def increment_step(self):
        """Increment agent step counter"""
        self.stats["agent_steps"] += 1
    
    def add_tokens(self, input_tokens: int, output_tokens: int):
        """Add token usage"""
        self.stats["input_tokens"] += input_tokens
        self.stats["output_tokens"] += output_tokens
        self.stats["total_tokens"] += (input_tokens + output_tokens)
    
    def increment_search(self):
        """Increment search call counter"""
        self.stats["search_calls"] += 1
    
    def increment_scrape(self, success: bool = True):
        """Increment scrape call counter"""
        self.stats["scrape_calls"] += 1
        if not success:
            self.stats["failed_scrapes"] += 1
    
    def increment_summary(self):
        """Increment summary counter"""
        self.stats["summaries_generated"] += 1
    
    def end_session(self, final_summary: str = "", error: Optional[str] = None):
        """End the research session and write footer with statistics"""
        self.stats["end_time"] = datetime.now()
        
        if self.stats["start_time"] and self.stats["end_time"]:
            duration = self.stats["end_time"] - self.stats["start_time"]
            self.stats["duration_seconds"] = duration.total_seconds()
        
        if self.logger:
            self.logger.info("")
            self.logger.info("=" * 80)
            self.logger.info("RESEARCH SESSION COMPLETED")
            self.logger.info("=" * 80)
            
            if error:
                self.logger.error(f"Session ended with error: {error}")
            
            # Close all handlers before writing footer
            for handler in self.logger.handlers[:]:
                handler.close()
                self.logger.removeHandler(handler)
        
        # Write footer to file
        self._write_footer(final_summary, error)
        
        # Save stats as JSON for easy parsing
        stats_file = self.log_file_path.with_suffix('.json')
        with open(stats_file, 'w', encoding='utf-8') as f:
            stats_dict = {
                "session_id": self.session_id,
                "start_time": self.stats["start_time"].isoformat() if self.stats["start_time"] else None,
                "end_time": self.stats["end_time"].isoformat() if self.stats["end_time"] else None,
                "duration_seconds": self.stats["duration_seconds"],
                "agent_steps": self.stats["agent_steps"],
                "search_calls": self.stats["search_calls"],
                "scrape_calls": self.stats["scrape_calls"],
                "failed_scrapes": self.stats["failed_scrapes"],
                "summaries_generated": self.stats["summaries_generated"],
                "input_tokens": self.stats["input_tokens"],
                "output_tokens": self.stats["output_tokens"],
                "total_tokens": self.stats["total_tokens"],
                "error": error
            }
            json.dump(stats_dict, f, indent=2)
    
    def get_stats(self) -> Dict:
        """Get current statistics"""
        return self.stats.copy()
    
    def get_log_path(self) -> Optional[Path]:
        """Get the path to the log file"""
        return self.log_file_path


# Global research logger instance
_current_logger: Optional[ResearchLogger] = None


def get_research_logger() -> Optional[ResearchLogger]:
    """Get the current research logger"""
    return _current_logger


def set_research_logger(logger: Optional[ResearchLogger]):
    """Set the current research logger"""
    global _current_logger
    _current_logger = logger


def create_research_logger(base_log_dir: str = "logs", 
                          author: str = "AI Research Agent",
                          project_name: str = "AI Research Agent",
                          project_description: str = "Automated web research and summarization system") -> ResearchLogger:
    """Create a new research logger with custom project details"""
    return ResearchLogger(base_log_dir, author, project_name, project_description)