import os
import requests
from typing import List, Dict


# ─── Tavily Search ────────────────────────────────────────────────────────────

def tavily_search(query: str, max_results: int = 6) -> List[Dict]:
    """
    Search the web using Tavily API.
    Returns list of {title, url, content, score}
    """
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        raise ValueError("TAVILY_API_KEY not set.")

    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "advanced",
        "max_results": max_results,
        "include_answer": True,
        "include_raw_content": False,
    }

    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json=payload,
            timeout=20,
        )
        resp.raise_for_status()
        data = resp.json()

        results = []
        # Include Tavily's direct answer if available
        if data.get("answer"):
            results.append({
                "title": "Tavily Direct Answer",
                "url": "",
                "content": data["answer"],
                "score": 1.0,
                "is_direct_answer": True,
            })

        for r in data.get("results", []):
            results.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", "")[:1500],  # trim to save tokens
                "score": r.get("score", 0),
                "is_direct_answer": False,
            })

        return results

    except Exception as e:
        return [{"title": "Search Error", "url": "", "content": str(e), "score": 0, "is_direct_answer": False}]


def duckduckgo_fallback(query: str, max_results: int = 5) -> List[Dict]:
    """Fallback search using DuckDuckGo (no API key needed)."""
    try:
        from duckduckgo_search import DDGS
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("href", ""),
                    "content": r.get("body", "")[:1500],
                    "score": 0.5,
                    "is_direct_answer": False,
                })
        return results
    except Exception as e:
        return [{"title": "Search unavailable", "url": "", "content": str(e), "score": 0, "is_direct_answer": False}]


def search(query: str, max_results: int = 6) -> List[Dict]:
    """Smart search: try Tavily first, fall back to DuckDuckGo."""
    if os.getenv("TAVILY_API_KEY"):
        return tavily_search(query, max_results)
    return duckduckgo_fallback(query, max_results)


# ─── Simple scraper ───────────────────────────────────────────────────────────

def scrape_url(url: str, max_chars: int = 3000) -> str:
    """Fetch and extract readable text from a URL."""
    if not url:
        return ""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (compatible; ResearchBot/1.0)"}
        resp = requests.get(url, headers=headers, timeout=10)
        resp.raise_for_status()

        # Simple text extraction without heavy deps
        import re
        html = resp.text
        # Remove scripts, styles
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
        html = re.sub(r'<style[^>]*>.*?</style>', '', html, flags=re.DOTALL)
        # Remove tags
        text = re.sub(r'<[^>]+>', ' ', html)
        # Collapse whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:max_chars]
    except Exception as e:
        return f"[Could not scrape: {e}]"
