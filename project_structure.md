# Modular AI Research Agent - Project Structure

## 📁 Directory Structure

```
project_root/
├── main.py                 # Main FastAPI application
├── config.py              # Configuration and environment variables
├── models.py              # Pydantic models
├── llm.py                 # LLM initialization and chains
├── search.py              # Web search functions
├── scraper.py             # Web scraping functions
├── agent_tools.py         # Agent tool functions
├── agent.py               # Agent initialization and execution
├── research.py            # Research orchestration
├── utils.py               # Utility functions
├── .env                   # Environment variables (create this)
├── requirements.txt       # Python dependencies
├── index.html            # Frontend HTML
└── static/               # Static files directory
```
    
## 📦 Module Responsibilities

### `config.py`
- Environment variables loading
- API keys configuration
- Global constants and settings
- Directory paths setup

### `models.py`
- Pydantic model definitions
- Request/Response schemas
- Data validation structures

### `llm.py`
- OpenAI LLM initialization
- Summary chain setup
- Reduce chain setup
- Chain getter functions

### `search.py`
- SerpAPI integration
- Web search functionality
- Search result processing

### `scraper.py`
- Website content extraction
- HTML parsing with BeautifulSoup
- Content cleaning and formatting

### `agent_tools.py`
- Agent tool implementations
- Tool state management
- Search, scrape, and summarize tools
- Final summary generation

### `agent.py`
- LangChain agent initialization
- Agent executor setup
- Tool registration
- Agent prompt template

### `research.py`
- Research workflow orchestration
- Agent execution wrapper
- Manual fallback logic
- Result processing

### `utils.py`
- Summary formatting functions
- Report generation
- Text processing utilities

### `main.py`
- FastAPI application setup
- API endpoints
- Middleware configuration
- Request handling

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
pip install fastapi uvicorn python-dotenv requests beautifulsoup4 \
            langchain langchain-openai pydantic
```

### 2. Create `.env` File

```env
API_KEY=your_openai_api_key_here
SERP_API=your_serpapi_key_here
```

### 3. Run the Application

```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

## 🔧 Requirements.txt

Create a `requirements.txt` file:

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
requests==2.31.0
beautifulsoup4==4.12.2
langchain==0.1.0
langchain-openai==0.0.2
pydantic==2.5.0
```

## 📝 Import Flow

```
main.py
  ├── config.py (constants, settings)
  ├── models.py (request/response schemas)
  ├── llm.py (LLM initialization)
  │     └── config.py
  ├── agent.py (agent setup)
  │     ├── llm.py
  │     ├── agent_tools.py
  │     └── config.py
  ├── research.py (research orchestration)
  │     ├── agent.py
  │     ├── agent_tools.py
  │     ├── search.py
  │     ├── scraper.py
  │     ├── llm.py
  │     └── utils.py
  ├── search.py (web search)
  │     └── config.py
  ├── scraper.py (web scraping)
  │     └── config.py
  ├── agent_tools.py (tool functions)
  │     ├── search.py
  │     ├── scraper.py
  │     ├── llm.py
  │     ├── utils.py
  │     └── config.py
  └── utils.py (utilities)
```

## 🎯 Benefits of This Structure

1. **Separation of Concerns**: Each module has a single responsibility
2. **Easy Testing**: Individual modules can be tested in isolation
3. **Maintainability**: Changes to one module don't affect others
4. **Reusability**: Modules can be imported and used elsewhere
5. **Scalability**: Easy to add new features without cluttering
6. **Readability**: Clear organization makes code easier to understand

## 🔄 How to Extend

### Adding a New Tool

1. Add the tool function in `agent_tools.py`
2. Register it in `agent.py` in the `initialize_agent()` function
3. Update the agent prompt if needed

### Adding a New Endpoint

1. Add the endpoint function in `main.py`
2. Import necessary functions from other modules
3. Define request/response models in `models.py` if needed

### Adding Configuration

1. Add the setting in `config.py`
2. Update `.env` file if it's an environment variable
3. Import and use in relevant modules

## 🐛 Debugging Tips

- Each module has its own logger
- Check logs for module-specific errors
- Test modules individually before integration
- Use the `/api/health` endpoint to check system status

## 📊 API Endpoints

- `GET /` - Serve frontend
- `POST /api/research` - Perform research
- `POST /api/download` - Download report
- `GET /api/health` - Health check

## 🔐 Security Notes

- Never commit `.env` file
- Add `.env` to `.gitignore`
- Rotate API keys regularly
- Use environment variables for all secrets