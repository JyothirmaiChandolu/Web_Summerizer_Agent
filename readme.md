# AI Research Agent

A sophisticated autonomous web research system that leverages AI agents to perform comprehensive research, web scraping, and intelligent summarization. This project combines LangChain's agent framework with OpenAI's language models to create a powerful research assistant that can autonomously gather, analyze, and synthesize information from multiple web sources.

## 🎯 Project Overview

The AI Research Agent is an end-to-end automated research platform that takes a user query and performs:
1. **Intelligent Web Search** - Finds relevant sources using SerpAPI
2. **Autonomous Web Scraping** - Extracts content from multiple websites
3. **Individual Summarization** - Creates concise summaries of each source
4. **Synthesis** - Combines all summaries into a comprehensive final report

The system uses a ReAct (Reasoning + Acting) agent pattern, allowing it to make decisions about which sources to scrape and when it has gathered sufficient information.

## 🏗️ Architecture

### Core Components

#### 1. **Backend (FastAPI)**
- **Purpose**: REST API server handling all research operations
- **Why FastAPI**: 
  - High performance async capabilities
  - Automatic API documentation with OpenAPI/Swagger
  - Built-in request/response validation with Pydantic
  - Modern Python async/await support
  - Excellent for real-time agent operations

#### 2. **AI Agent System (LangChain)**
- **Purpose**: Orchestrates the research workflow autonomously
- **Why LangChain**:
  - Provides proven agent patterns (ReAct framework)
  - Tool integration system for custom functions
  - Memory and state management
  - Chain of thought reasoning
  - Built-in error handling and parsing
- **Agent Type**: ReAct (Reasoning and Acting)
  - Thinks through problems step-by-step
  - Takes actions based on reasoning
  - Observes results and adjusts strategy

#### 3. **Language Model (OpenAI GPT-3.5-turbo)**
- **Purpose**: Powers both agent reasoning and text summarization
- **Why GPT-3.5-turbo**:
  - Excellent reasoning capabilities for agent decisions
  - Strong summarization performance
  - Fast inference time
  - Cost-effective for production use
  - Reliable API with high uptime

#### 4. **Web Search (SerpAPI)**
- **Purpose**: Performs Google searches programmatically
- **Why SerpAPI**:
  - Official Google Search API wrapper
  - Structured JSON responses
  - No need for web scraping search results
  - Rate limiting and quota management
  - Multi-language support
  - Reliable and maintained infrastructure

#### 5. **Web Scraping (BeautifulSoup4)**
- **Purpose**: Extracts text content from websites
- **Why BeautifulSoup4**:
  - Industry standard for HTML parsing
  - Easy to use and well-documented
  - Robust handling of malformed HTML
  - Flexible selector system
  - Lightweight and fast

#### 6. **Frontend (Vanilla HTML/CSS/JavaScript)**
- **Purpose**: User interface for interaction
- **Why Vanilla JS**:
  - No build step required
  - Fast loading times
  - Simple deployment
  - Easy to understand and modify
  - Modern CSS features for styling

## 🔧 Technology Stack

### Backend Technologies

| Technology | Version | Purpose |
|-----------|---------|---------|
| Python | 3.9+ | Core programming language |
| FastAPI | Latest | Web framework and API server |
| LangChain | Latest | Agent framework and LLM orchestration |
| LangChain-OpenAI | Latest | OpenAI integration for LangChain |
| OpenAI | Latest | GPT-3.5-turbo API client |
| Requests | Latest | HTTP client for web scraping |
| BeautifulSoup4 | Latest | HTML parsing and content extraction |
| Python-dotenv | Latest | Environment variable management |
| Uvicorn | Latest | ASGI server for FastAPI |
| Pydantic | Latest | Data validation and settings |

### Frontend Technologies

| Technology | Purpose |
|-----------|---------|
| HTML5 | Structure and semantic markup |
| CSS3 | Modern styling with gradients, animations |
| JavaScript (ES6+) | Dynamic interactions and API calls |
| Font Awesome 6.4.0 | Icon library |
| Fetch API | HTTP requests to backend |

## 🧠 How It Works

### The Agent Workflow

1. **User Input**
   - User enters a research query (e.g., "Latest AI breakthroughs 2024")
   - System receives query with optional parameters (number of sources, language)

2. **Agent Initialization**
   - ReAct agent loads with three custom tools:
     - `search_web`: Performs Google searches
     - `scrape_and_summarize`: Scrapes and summarizes individual URLs
     - `generate_final_summary`: Combines all summaries

3. **Reasoning Phase**
   - Agent thinks: "I need to search for information"
   - Decides to use `search_web` tool with the query

4. **Search Action**
   - SerpAPI queries Google with the search term
   - Returns top N URLs with titles and snippets
   - Agent receives list of potential sources

5. **Scraping Phase**
   - Agent reasons: "I should scrape these URLs"
   - Iteratively uses `scrape_and_summarize` on multiple URLs
   - For each URL:
     - Fetches the webpage
     - Extracts paragraph text
     - Sends content to GPT-3.5 for summarization
     - Stores summary in memory

6. **Decision Point**
   - Agent tracks summaries collected (target: 4+)
   - Decides when enough information is gathered
   - May skip failed URLs and try alternatives

7. **Synthesis Phase**
   - Agent uses `generate_final_summary` tool
   - Combines all individual summaries
   - GPT-3.5 creates comprehensive final summary
   - Removes redundancies and highlights key points

8. **Completion**
   - Returns formatted summary to user
   - Displays source cards with individual summaries
   - Provides download and copy options

### Map-Reduce Summarization Pattern

The project uses a Map-Reduce approach for summarization:

**Map Phase**: Each source is independently summarized
```
Source 1 → Scrape → Summarize → Summary 1
Source 2 → Scrape → Summarize → Summary 2
Source 3 → Scrape → Summarize → Summary 3
Source N → Scrape → Summarize → Summary N
```

**Reduce Phase**: All summaries are combined into one
```
[Summary 1, Summary 2, Summary 3, ..., Summary N] → Combine → Final Summary
```

This approach:
- Handles large amounts of content efficiently
- Maintains focus on key points from each source
- Reduces token usage by summarizing incrementally
- Prevents context window overflow

## 📊 Agent Tools Explained

### Tool 1: `search_web`
```python
def search_web_tool(query: str) -> str
```
- **Input**: Search query string
- **Process**: Calls SerpAPI with query
- **Output**: List of URLs with metadata
- **Agent Use**: "I need to find relevant sources"

### Tool 2: `scrape_and_summarize`
```python
def scrape_and_summarize_tool(url: str) -> str
```
- **Input**: Single URL from search results
- **Process**: 
  1. Scrapes webpage content
  2. Cleans and extracts text
  3. Sends to LLM for summarization
  4. Stores summary
- **Output**: Success message with summary count
- **Agent Use**: "I need to analyze this specific source"

### Tool 3: `generate_final_summary`
```python
def generate_final_summary_tool(input_text: str) -> str
```
- **Input**: "generate" command
- **Process**:
  1. Retrieves all stored summaries
  2. Combines them into single text
  3. Sends to LLM for synthesis
  4. Formats output
- **Output**: Comprehensive final summary
- **Agent Use**: "I have enough information, time to synthesize"

## 🎨 Frontend Features

### Modern UI/UX Design
- **Dark Theme**: Reduces eye strain for reading
- **Gradient Accents**: Cyan to purple for modern aesthetic
- **Glassmorphism**: Backdrop blur effects for depth
- **Animations**: Smooth transitions and loading indicators
- **Responsive**: Works on desktop, tablet, and mobile

### Interactive Timeline
Visual progress indicator showing 5 stages:
1. **Searching** - Finding relevant sources
2. **Scraping** - Extracting content
3. **Summarizing** - Creating individual summaries
4. **Combining** - Synthesizing final summary
5. **Complete** - Research finished

### Source Cards
Each analyzed source displays:
- Title and URL
- Content snippet preview
- Processing status (pending/completed)
- View summary button
- Open source link button

### Summary Features
- Copy to clipboard
- Download as formatted text report
- Bullet-pointed format
- Expandable modal views

## 🔄 API Endpoints

### `POST /api/research`
Main research endpoint that executes the agent.

**Request Body**:
```json
{
  "query": "Latest AI breakthroughs 2024",
  "num_sources": 4,
  "language": "en"
}
```

**Response**:
```json
{
  "stage": "completed",
  "message": "Research completed successfully",
  "sources": [
    {
      "title": "Source Title",
      "link": "https://example.com",
      "snippet": "Preview text...",
      "status": "completed",
      "summary": "Detailed summary..."
    }
  ],
  "final_summary": "Comprehensive summary..."
}
```

### `POST /api/download`
Generates formatted research report.

**Request Body**:
```json
{
  "query": "Research query",
  "summary": "Summary text"
}
```

**Response**: Text file download

### `GET /api/health`
Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "llm_loaded": true,
  "agent_loaded": true,
  "openai_key_present": true
}
```

## 🚀 Setup and Installation

### Prerequisites
- Python 3.9 or higher
- OpenAI API key
- SerpAPI key

### Installation Steps

1. **Clone or download the project files**

2. **Create virtual environment**:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install fastapi uvicorn openai langchain langchain-openai langchain-community
pip install requests beautifulsoup4 lxml python-dotenv
```

4. **Configure environment variables**:
Create a `.env` file in the project root:
```
API_KEY=your_openai_api_key_here
SERP_API=your_serpapi_key_here
```

5. **Run the application**:
```bash
python app.py
```

6. **Access the interface**:
Open browser to `http://localhost:8001`

## 📁 Project Structure

```
project/
│
├── app.py                          # FastAPI backend server
├── index.html                      # Frontend interface
├── summarizer_openAI.ipynb        # Jupyter notebook (development/testing)
├── .env                            # Environment variables (not in repo)
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `API_KEY` | OpenAI API key for GPT-3.5-turbo | Yes |
| `SERP_API` | SerpAPI key for Google searches | Yes |

## 🛠️ Configuration Options

### Agent Parameters
- `max_iterations`: Maximum reasoning loops (default: 15)
- `max_execution_time`: Timeout in seconds (default: 180)
- `temperature`: LLM creativity (default: 0.7)

### Research Parameters
- `num_sources`: Number of sources to analyze (2-10)
- `language`: Search language code (en, es, fr, de, etc.)

### Scraping Parameters
- `timeout`: HTTP request timeout (default: 10s)
- `max_content_length`: Character limit per source (default: 3000)

## 🎯 Use Cases

1. **Academic Research**: Gather recent papers and findings on a topic
2. **Market Research**: Analyze trends and competitor information
3. **News Aggregation**: Compile latest developments on breaking news
4. **Technical Documentation**: Find implementation guides and best practices
5. **Competitive Analysis**: Research competitor products and strategies

## ⚡ Performance Considerations

### Speed Optimization
- **Async Operations**: FastAPI handles requests concurrently
- **Content Limiting**: Only first 3000 chars per source
- **Smart Caching**: LLM initialization happens once
- **Parallel Scraping**: Could be enhanced with asyncio

### Token Management
- Individual summaries: ~200-300 tokens each
- Final summary: ~500-800 tokens
- Total per research: ~2000-4000 tokens
- Cost: ~$0.01-0.03 per research query

### Error Handling
- **Scraping Failures**: Agent tries alternative URLs
- **API Rate Limits**: Implements timeout and retry logic
- **Invalid URLs**: Validation before scraping
- **Fallback Mode**: Manual research if agent fails

## 🔒 Security Considerations

- API keys stored in environment variables
- No user authentication (add for production)
- CORS enabled for all origins (restrict in production)
- Input validation via Pydantic models
- No file system access from frontend

## 🚧 Limitations

1. **Language Model Hallucinations**: GPT-3.5 may occasionally include inaccurate info
2. **Search Result Quality**: Depends on SerpAPI and Google ranking
3. **Scraping Restrictions**: Some sites block automated scraping
4. **Token Limits**: Very long articles are truncated
5. **Rate Limits**: API quotas may limit usage
6. **No Authentication**: Anyone with access can use the system

## 🔮 Future Enhancements

### Planned Features
- [ ] User authentication and usage tracking
- [ ] Research history and saved queries
- [ ] Multiple LLM support (Anthropic Claude, local models)
- [ ] PDF and document upload support
- [ ] Citation tracking and source verification
- [ ] Export to various formats (PDF, DOCX, Markdown)
- [ ] Real-time streaming of results
- [ ] Advanced filtering and ranking
- [ ] Multi-agent collaboration
- [ ] Knowledge base integration

### Technical Improvements
- [ ] Async web scraping for parallel processing
- [ ] Redis caching for repeated queries
- [ ] PostgreSQL for research history
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Monitoring and observability
- [ ] A/B testing for prompts
- [ ] Fine-tuned models for specific domains

## 📚 Key Concepts

### ReAct Agent Pattern
The ReAct framework alternates between:
- **Reasoning**: Thinking about what to do next
- **Acting**: Using a tool to take action
- **Observing**: Seeing the result of the action

This creates an iterative problem-solving loop.

### Chain of Thought
The agent's internal monologue:
```
Thought: I need to find sources about AI breakthroughs
Action: search_web
Action Input: "AI breakthroughs 2024"
Observation: Found 5 URLs...
Thought: I should scrape these URLs
Action: scrape_and_summarize
Action Input: "https://example.com/article1"
Observation: Summary collected...
```

### Prompt Engineering
The system uses carefully crafted prompts:
- **Agent Instructions**: Guide the agent's behavior
- **Summary Prompt**: Extract key points from content
- **Reduce Prompt**: Combine summaries coherently

## 🤝 Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational and research purposes. Ensure compliance with:
- OpenAI's usage policies
- SerpAPI's terms of service
- Robots.txt of scraped websites
- Copyright laws for content usage

## 🙏 Acknowledgments

- **LangChain**: For the excellent agent framework
- **OpenAI**: For GPT-3.5-turbo language model
- **SerpAPI**: For reliable search API
- **FastAPI**: For modern Python web framework
- **BeautifulSoup**: For HTML parsing capabilities

## 📞 Support

For issues, questions, or suggestions:
- Check the API health endpoint: `/api/health`
- Review logs for error messages
- Ensure API keys are valid and have quota
- Verify network connectivity

---

**Built with ❤️ using AI and modern web technologies**