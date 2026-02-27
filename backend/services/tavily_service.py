"""Tavily — fast initial claim search (1-2 second results).

SDK: pip install tavily-python
Client: TavilyClient (Python SDK)
Provides quick preliminary evidence while Yutori does deep research.
"""
import os
from tavily import TavilyClient

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("TAVILY_API_KEY")
        if not api_key:
            return None
        _client = TavilyClient(api_key=api_key)
    return _client


async def quick_verify_claim(claim_text: str) -> dict:
    """
    Run two complementary Tavily searches for a claim.
    Returns combined sources and Tavily's AI answer.
    """
    import asyncio
    client = _get_client()
    if client is None:
        return {"claim": claim_text, "error": "TAVILY_API_KEY not set", "found_by": "tavily"}

    def _search_confirm():
        return client.search(
            claim_text,
            search_depth="basic",
            max_results=3,
            include_answer=True,
        )

    def _search_factcheck():
        return client.search(
            f'"{claim_text}" fact check',
            search_depth="basic",
            max_results=3,
            include_answer=True,
        )

    confirm, factcheck = await asyncio.gather(
        asyncio.to_thread(_search_confirm),
        asyncio.to_thread(_search_factcheck),
    )

    sources = []
    for r in confirm.get("results", []):
        sources.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", ""),
            "score": r.get("score", 0),
        })
    for r in factcheck.get("results", []):
        sources.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "snippet": r.get("content", ""),
            "score": r.get("score", 0),
        })

    return {
        "claim": claim_text,
        "tavilyAnswer": confirm.get("answer"),
        "factCheckAnswer": factcheck.get("answer"),
        "sources": sources,
        "found_by": "tavily",
    }
