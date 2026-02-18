import logging
import tiktoken
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.callbacks.base import BaseCallbackHandler
from config import OPENAI_API_KEY
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

llm = None
summary_chain = None
reduce_chain = None


class TokenCounterCallback(BaseCallbackHandler):
    """Callback to track token usage using tiktoken"""
    
    def __init__(self):
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0
        # Initialize tiktoken encoder for gpt-3.5-turbo
        try:
            self.encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
            logger.info("tiktoken encoder initialized for gpt-3.5-turbo")
        except Exception as e:
            logger.warning(f"Failed to initialize tiktoken: {e}, falling back to cl100k_base")
            self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken"""
        try:
            return len(self.encoding.encode(text))
        except Exception as e:
            logger.error(f"Error counting tokens: {e}")
            return 0
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        """Track when LLM starts - count input tokens"""
        for prompt in prompts:
            tokens = self.count_tokens(prompt)
            self.input_tokens += tokens
            logger.debug(f"Input tokens for prompt: {tokens}")
    
    def on_llm_end(self, response, **kwargs) -> None:
        """Track token usage from response"""
        # First, try to get actual token usage from API response
        if hasattr(response, 'llm_output') and response.llm_output:
            token_usage = response.llm_output.get('token_usage', {})
            if token_usage:
                self.input_tokens = token_usage.get('prompt_tokens', 0)
                self.output_tokens = token_usage.get('completion_tokens', 0)
                self.total_tokens = token_usage.get('total_tokens', 0)
                
                logger.info(f"Token usage from API: input={self.input_tokens}, output={self.output_tokens}, total={self.total_tokens}")
                
                # Log to research logger if available
                from research_logger import get_research_logger
                research_logger = get_research_logger()
                if research_logger:
                    research_logger.add_tokens(
                        token_usage.get('prompt_tokens', 0),
                        token_usage.get('completion_tokens', 0)
                    )
                return
        
        # Fallback: count output tokens using tiktoken if API didn't provide them
        if hasattr(response, 'generations') and response.generations:
            for generation_list in response.generations:
                for generation in generation_list:
                    if hasattr(generation, 'text'):
                        output_tokens = self.count_tokens(generation.text)
                        self.output_tokens += output_tokens
                        logger.debug(f"Output tokens counted: {output_tokens}")
        
        self.total_tokens = self.input_tokens + self.output_tokens
        
        logger.info(f"Token usage (tiktoken): input={self.input_tokens}, output={self.output_tokens}, total={self.total_tokens}")
        
        # Log to research logger
        from research_logger import get_research_logger
        research_logger = get_research_logger()
        if research_logger:
            research_logger.add_tokens(self.input_tokens, self.output_tokens)
    
    def reset(self):
        """Reset token counters"""
        self.input_tokens = 0
        self.output_tokens = 0
        self.total_tokens = 0
    
    def get_totals(self) -> Dict[str, int]:
        """Get total token usage"""
        return {
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens
        }


# Global token counter
token_counter = TokenCounterCallback()

def initialize_openai_llm():
    """Initialize OpenAI LLM and chains"""
    global llm, summary_chain, reduce_chain, token_counter
    if llm is None:
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        logger.info("Initializing OpenAI LLM: gpt-3.5-turbo...")
        llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=OPENAI_API_KEY,
            max_tokens=1000,
            callbacks=[token_counter]
        )
        summary_prompt = PromptTemplate(
            input_variables=["content"],
            template="""You are a professional content summarizer.
Provide a clear, concise summary of the following webpage content.
Use bullet points and highlight only the key points.

Content:
{content}

Summary:"""
        )
        summary_chain = summary_prompt | llm
        reduce_prompt = PromptTemplate(
            input_variables=["chunks"],
            template="""You are given several partial summaries on the same topic.
Combine them into a single, comprehensive summary (8-10 bullet points).
Remove any overlap and keep only the most important insights.
Focus on the key breakthroughs, developments, and trends.

Summaries:
{chunks}

Final Combined Summary:"""
        )
        reduce_chain = reduce_prompt | llm
        logger.info("OpenAI LLM initialized successfully!")
    return llm


def get_summary_chain():
    """Get the summary chain instance"""
    if summary_chain is None:
        initialize_openai_llm()
    return summary_chain


def get_reduce_chain():
    """Get the reduce chain instance"""
    if reduce_chain is None:
        initialize_openai_llm()
    return reduce_chain


def get_token_counter() -> TokenCounterCallback:
    """Get the token counter"""
    return token_counter


def reset_token_counter():
    """Reset the token counter"""
    token_counter.reset()


def count_text_tokens(text: str) -> int:
    """Utility function to count tokens in any text using tiktoken"""
    return token_counter.count_tokens(text)