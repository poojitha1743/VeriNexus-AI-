"""Web search service using DuckDuckGo (ddgs), preserving existing search_claim and search_web helpers."""

from typing import Dict, List
from ddgs import DDGS


def search_claim(claim: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Search the web via DuckDuckGo and return structured result snippets."""
    results: List[Dict[str, str]] = []
    try:
        with DDGS() as ddgs:
            search_results = ddgs.text(claim, max_results=max_results)
            for item in search_results:
                results.append(
                    {
                        "title": item.get("title") or "",
                        "url": item.get("href") or "",
                        "href": item.get("href") or "",
                        "body": item.get("body") or "",
                    }
                )
    except Exception as exc:
        print("Search Error:", exc)
    return results


def search_web(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Alias preserved for existing search utility compatibility."""
    return search_claim(query, max_results=max_results)
