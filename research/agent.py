"""Shared Gemini + Tavily research assistant used by the UI and notebook."""

import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_google_genai import ChatGoogleGenerativeAI


def load_project_env() -> Path | None:
    """Load an available project .env without replacing already-set environment values."""
    here = Path(__file__).resolve().parent
    candidates = (here / ".env", here.parent / ".env")
    env_path = next((candidate for candidate in candidates if candidate.is_file()), None)
    if env_path:
        load_dotenv(env_path, override=False)
    return env_path


def run_research(question: str, *, verbose: bool = False) -> dict[str, Any]:
    """Search the web with Tavily, then ask Gemini to answer from those results."""
    question = question.strip()
    if not question:
        raise ValueError("Enter a question first.")

    load_project_env()
    missing = [name for name in ("GOOGLE_API_KEY", "TAVILY_API_KEY") if not os.getenv(name)]
    if missing:
        raise EnvironmentError(
            f"Missing {', '.join(missing)}. Add them to research/.env or your environment."
        )

    model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    if verbose:
        print(f"Research agent: searching with Tavily; answering with {model_name}.")

    search = TavilySearchResults(max_results=5)
    sources = search.invoke(question)
    if verbose:
        print(f"Tavily returned {len(sources)} result(s).")

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=os.environ["GOOGLE_API_KEY"],
        temperature=0,
    )
    response = llm.invoke(
        "Answer the user's question using the web search results below. "
        "Be clear about uncertainty, and do not invent facts or citations.\n\n"
        f"Question: {question}\n\nSearch results:\n{sources}"
    )
    answer = response.content
    if isinstance(answer, list):
        answer = "\n".join(
            part.get("text", str(part)) if isinstance(part, dict) else str(part)
            for part in answer
        )
    return {"answer": str(answer), "sources": sources, "model": model_name}
