"""Article routes — submit, stream verification, get results."""
import asyncio
import json
import uuid
from fastapi import APIRouter, BackgroundTasks
from sse_starlette.sse import EventSourceResponse

from models.schemas import ArticleInput, ArticleOut
from services import (
    gliner_service,
    openai_service,
    tavily_service,
    yutori_service,
    neo4j_service,
    reka_service,
)

router = APIRouter()

# In-memory store for SSE events (hackathon simplicity)
_events: dict[str, list[dict]] = {}


@router.post("/articles", response_model=ArticleOut)
async def submit_article(body: ArticleInput, bg: BackgroundTasks):
    """Submit an article for claim extraction and verification."""
    article_id = str(uuid.uuid4())[:8]
    article_url = body.url or f"inline://{article_id}"
    article_text = body.text or ""

    # If URL provided, fetch the article text
    if body.url and not body.text:
        import httpx
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=15) as client:
                resp = await client.get(body.url)
                article_text = resp.text
                # Try readability extraction
                try:
                    from readability import Document
                    from bs4 import BeautifulSoup
                    doc = Document(article_text)
                    title = doc.title()
                    soup = BeautifulSoup(doc.summary(), "html.parser")
                    article_text = soup.get_text(separator="\n", strip=True)
                except ImportError:
                    title = f"Article {article_id}"
        except Exception:
            title = f"Article {article_id}"
    else:
        title = article_text[:80].strip() + "..." if len(article_text) > 80 else article_text.strip()

    # Initialize SSE event queue
    _events[article_id] = []

    # Step 1: Extract claims with GLiNER + OpenAI
    gliner_entities = None
    try:
        gliner_entities = await gliner_service.extract_claims(article_text[:8000])
        _events[article_id].append({
            "event": "gliner-extracted",
            "data": json.dumps({"entities": gliner_entities}),
        })
    except Exception as e:
        _events[article_id].append({
            "event": "gliner-error",
            "data": json.dumps({"error": str(e)}),
        })

    # Decompose into atomic claims via OpenAI
    claims_data = await openai_service.decompose_claims(article_text, gliner_entities)
    claims = claims_data.get("claims", [])

    # Write article + claims to Neo4j
    await neo4j_service.create_article(article_url, title)
    for claim in claims:
        claim["extractedBy"] = "gliner+openai"
        await neo4j_service.add_claim(article_url, claim)
        _events[article_id].append({
            "event": "claim-extracted",
            "data": json.dumps(claim),
        })

    # Kick off verification in background
    bg.add_task(_run_verification, article_id, article_url, claims)

    return ArticleOut(
        articleId=article_id,
        title=title,
        url=body.url,
        totalClaims=len(claims),
        claims=[
            {
                "id": c["id"],
                "text": c["text"],
                "claimType": c.get("claimType", "general"),
                "status": "pending",
                "extractedBy": "gliner+openai",
                "position": c.get("position", 0),
            }
            for c in claims
        ],
    )


async def _run_verification(article_id: str, article_url: str, claims: list[dict]):
    """Background task: verify each claim with Tavily (fast) + Yutori (deep)."""
    for claim in claims:
        claim_id = claim["id"]
        claim_text = claim["text"]

        # Phase 1: Tavily quick search (1-2 seconds)
        _events[article_id].append({
            "event": "verification-started",
            "data": json.dumps({"claimId": claim_id, "phase": "tavily"}),
        })

        tavily_result = None
        try:
            tavily_result = await tavily_service.quick_verify_claim(claim_text)
            _events[article_id].append({
                "event": "tavily-result",
                "data": json.dumps({"claimId": claim_id, "result": tavily_result}),
            })
        except Exception as e:
            _events[article_id].append({
                "event": "tavily-error",
                "data": json.dumps({"claimId": claim_id, "error": str(e)}),
            })

        # Phase 2: Yutori deep research (30-60 seconds)
        _events[article_id].append({
            "event": "verification-started",
            "data": json.dumps({"claimId": claim_id, "phase": "yutori"}),
        })

        yutori_result = None
        try:
            yutori_result = await yutori_service.verify_claim(
                claim_text,
                claim.get("claimType", "general"),
                [e["name"] for e in claim.get("entities", [])],
            )
            _events[article_id].append({
                "event": "yutori-result",
                "data": json.dumps({"claimId": claim_id, "result": yutori_result}),
            })
        except Exception as e:
            _events[article_id].append({
                "event": "yutori-error",
                "data": json.dumps({"claimId": claim_id, "error": str(e)}),
            })

        # Phase 3: Synthesize verdict with OpenAI
        try:
            verdict = await openai_service.synthesize_verdict(
                claim_text, tavily_result, yutori_result
            )

            # Update Neo4j
            await neo4j_service.update_claim_status(
                claim_id,
                verdict.get("status", "unverified"),
                verdict.get("confidence", 0.0),
                verdict.get("verdict", ""),
            )

            # Add evidence nodes
            for ev in verdict.get("evidence", []):
                ev["id"] = f"ev-{uuid.uuid4().hex[:6]}"
                ev["foundBy"] = ev.get("foundBy", "combined")
                supports = ev.get("supports", True)
                await neo4j_service.add_evidence(claim_id, ev, supports)

            _events[article_id].append({
                "event": "claim-verified",
                "data": json.dumps({"claimId": claim_id, "verdict": verdict}),
            })
        except Exception as e:
            _events[article_id].append({
                "event": "verdict-error",
                "data": json.dumps({"claimId": claim_id, "error": str(e)}),
            })

    # All done
    try:
        summary = await neo4j_service.get_trust_summary(article_url)
        _events[article_id].append({
            "event": "trust-score-updated",
            "data": json.dumps(summary or {}),
        })
    except Exception:
        pass

    _events[article_id].append({"event": "done", "data": "{}"})


@router.get("/articles/{article_id}/stream")
async def stream_verification(article_id: str):
    """SSE stream of real-time verification updates."""
    async def event_generator():
        sent = 0
        while True:
            events = _events.get(article_id, [])
            while sent < len(events):
                ev = events[sent]
                sent += 1
                yield ev
                if ev.get("event") == "done":
                    return
            await asyncio.sleep(0.3)

    return EventSourceResponse(event_generator())


@router.get("/articles/{article_id}")
async def get_article(article_id: str):
    """Get full article with all claims and evidence (placeholder)."""
    # In production, look up article_url from article_id mapping
    return {"articleId": article_id, "message": "Use /stream for real-time updates"}


@router.post("/articles/{article_id}/verify-images")
async def verify_images(article_id: str, image_urls: list[str]):
    """Trigger Reka Vision to read article images and extract claims."""
    results = []
    for url in image_urls:
        try:
            raw = reka_service.extract_claims_from_image(url)
            if raw:
                results.append({"image_url": url, "extracted": raw})
        except Exception as e:
            results.append({"image_url": url, "error": str(e)})

    return {"articleId": article_id, "imageResults": results}
