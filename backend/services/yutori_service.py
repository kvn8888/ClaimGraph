"""Yutori Research API — deep claim verification using 100+ MCP tools.

SDK: pip install yutori
Docs: https://docs.yutori.com
Client: YutoriClient (not Yutori)
Research response: dict with task["task_id"], poll result["status"] for "succeeded"/"failed"
"""
import os
import time
import asyncio
from yutori import YutoriClient

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("YUTORI_API_KEY")
        if not api_key:
            return None
        _client = YutoriClient(api_key=api_key)
    return _client


def verify_claim_sync(claim_text: str, claim_type: str = "general",
                      entities: list[str] | None = None) -> dict:
    """
    Deploy a Yutori Research agent to verify a single claim.
    Blocking call — poll until succeeded/failed or timeout.
    """
    client = _get_client()
    if client is None:
        return {"claim": claim_text, "error": "YUTORI_API_KEY not set", "found_by": "yutori"}

    entity_context = ", ".join(entities) if entities else "the subject"

    query = f"""Verify this factual claim: "{claim_text}"

Your task:
1. Find the PRIMARY authoritative source that confirms or denies this claim.
   - For statistics: find the original government report, academic study, or official data release
   - For quotes: find the original interview, speech transcript, or press release
   - For events: find the original news report from a credible outlet

2. Check if multiple independent sources agree or disagree.

3. Note any important context the claim leaves out.

Prioritize: government databases, official reports, academic papers,
original news reporting. Avoid: opinion pieces, social media, forums.

Return: the primary source URL, a relevant quote/excerpt, and whether
the claim is CONFIRMED, CONTRADICTED, or UNVERIFIABLE."""

    task = client.research.create(query=query)

    max_wait = 90
    start = time.time()
    while time.time() - start < max_wait:
        result = client.research.get(task["task_id"])
        if result["status"] == "succeeded":
            return {
                "claim": claim_text,
                "research_output": result,
                "found_by": "yutori",
            }
        elif result["status"] == "failed":
            return {"claim": claim_text, "error": "Research task failed", "found_by": "yutori"}
        time.sleep(3)

    return {"claim": claim_text, "error": "Research timeout (90s)", "found_by": "yutori"}


async def verify_claim(claim_text: str, claim_type: str = "general",
                       entities: list[str] | None = None) -> dict:
    """Async wrapper — runs the synchronous poll in a thread pool."""
    return await asyncio.to_thread(verify_claim_sync, claim_text, claim_type, entities)


async def verify_all_claims(claims: list[dict]) -> list[dict]:
    """Fire off Yutori Research tasks for all claims concurrently."""
    tasks = [
        verify_claim(
            c["text"],
            c.get("claimType", "general"),
            [e["name"] for e in c.get("entities", [])]
        )
        for c in claims
    ]
    return await asyncio.gather(*tasks, return_exceptions=True)
