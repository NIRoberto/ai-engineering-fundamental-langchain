# Research Agent

A small Streamlit research assistant. It searches the web with Tavily and asks Gemini to answer from the returned sources.

## Setup

1. Create `research/.env` with your API keys (keep this file private):

   ```env
   GOOGLE_API_KEY=your_google_ai_studio_key
   TAVILY_API_KEY=your_tavily_key
   # Optional; defaults to gemini-3.5-flash-lite
   GEMINI_MODEL=gemini-3.5-flash-lite
   ```

2. Install dependencies in the project virtual environment:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the frontend from the project root:

   ```bash
   streamlit run research/app.py
   ```

The notebook and frontend share the research workflow in `research/agent.py`.
