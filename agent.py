import logging
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain.prompts import PromptTemplate
from typing import Dict
from llm import initialize_openai_llm
from agent_tools import (
    search_web_tool, 
    scrape_and_summarize_tool, 
    generate_final_summary_tool
)
from config import MAX_AGENT_ITERATIONS, MAX_EXECUTION_TIME

logger = logging.getLogger(__name__)

# Global agent executor
agent_executor = None
def initialize_agent():
    """Initialize the LangChain agent"""
    global agent_executor
    if agent_executor is None:
        logger.info("Initializing agent...")
        llm_instance = initialize_openai_llm()
        tools = [
            Tool(
                name="search_web",
                func=search_web_tool,
                description="Search the web for information. Input should be a search query string. Returns search results with URLs that can be scraped."
            ),
            Tool(
                name="scrape_and_summarize",
                func=scrape_and_summarize_tool,
                description="Scrape a website URL and generate a summary. Input should be a valid URL from search results. Returns a summary of the webpage content."
            ),
            Tool(
                name="generate_final_summary",
                func=generate_final_summary_tool,
                description="Generate a final combined summary from all scraped summaries. Input should be 'generate'. Returns a comprehensive bullet-pointed summary that should be used as the final answer without modification."
            )
        ]
        agent_prompt = PromptTemplate.from_template("""You are a knowledgeable research assistant with 10 years of experience that helps users gather and summarize information from the web.

You have access to these tools:
{tools}

Tool Names: {tool_names}

INSTRUCTIONS:
1. When given a research query, first use 'search_web' to find relevant URLs
2. The search will tell you EXACTLY how many URLs to scrape - scrape that exact number
3. Use 'scrape_and_summarize' on the required number of URLs from the search results
4. After collecting the required number of summaries, use 'generate_final_summary' with input 'generate'
5. Always use exact URLs from search results - never make up URLs
6. If a URL fails to scrape, try another one from the search results and continue until you reach the target
7. Pay attention to the progress messages showing how many summaries you've collected vs the target
8. IMPORTANT: When you receive the final summary from generate_final_summary tool, you MUST return that EXACT summary text as your Final Answer. Do NOT summarize it or add any other text.

FORMAT:
Question: the input question you must answer
Thought: think about what to do next
Action: the action to take, must be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now have enough information
Final Answer: the final summary or answer

Begin!

Question: {input}
Thought: {agent_scratchpad}""")
        
        agent = create_react_agent(
            llm=llm_instance,
            tools=tools,
            prompt=agent_prompt
        )
        
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
            max_iterations=MAX_AGENT_ITERATIONS,
            max_execution_time=MAX_EXECUTION_TIME,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
        
        logger.info("Agent initialized successfully!")
    return agent_executor

def get_agent_executor():
    """Get or initialize the agent executor"""
    if agent_executor is None:
        return initialize_agent()
    return agent_executor