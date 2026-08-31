"""
Free web search -- no API key required.
Uses the `ddgs` package (formerly `duckduckgo-search`, renamed upstream)
to hit DuckDuckGo's public results.
"""

import logging

try:
    from ddgs import DDGS
except ImportError:
    try:
        # fallback for anyone still on the old package name
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None


def web_search(query: str, max_results: int = 4) -> str:
    """Return a short combined text blob of top search results for a query."""
    if DDGS is None:
        return "[Error: duckduckgo-search is not installed. Run: pip install duckduckgo-search]"

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        if not results:
            return f"No results found for '{query}'."

        chunks = []
        for r in results:
            title = r.get("title", "")
            body = r.get("body", "")
            chunks.append(f"{title}: {body}")
        return "\n".join(chunks)
    except Exception as e:
        logging.error(f"Web search failed: {e}")
        return f"[Error while searching: {e}]"


def summarize_search(query: str, ask_llm_fn) -> str:
    """
    Search the web, then hand the raw results to the local LLM to produce
    a short spoken-friendly summary. `ask_llm_fn` is passed in (from llm.py)
    to avoid a circular import.
    """
    raw = web_search(query)
    if raw.startswith("[Error"):
        return raw

    prompt = (
        f"Based on these search results, answer the question '{query}' "
        f"in 2-3 short spoken sentences, plain language, no bullet points:\n\n{raw}"
    )
    return ask_llm_fn(prompt)
