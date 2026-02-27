"""Fastino GLiNER 2 API — structured claim extraction and classification.

API endpoint: POST https://api.fastino.ai/gliner-2
API key: from https://labs.fastino.ai
Tasks: extract_entities, classify_text, extract_json
"""
import os
import httpx

FASTINO_API_URL = "https://api.fastino.ai/gliner-2"


def _headers():
    return {
        "Authorization": f"Bearer {os.environ.get('FASTINO_API_KEY', '')}",
        "Content-Type": "application/json",
    }


async def extract_claims(article_text: str) -> dict:
    """
    Extract structured claim entities from article text using GLiNER.
    Returns entities tagged by type: statistical_claim, attributed_quote, etc.
    """
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            FASTINO_API_URL,
            headers=_headers(),
            json={
                "task": "extract_entities",
                "text": article_text,
                "schema": [
                    "statistical_claim",
                    "attributed_quote",
                    "date_reference",
                    "person_name",
                    "organization",
                    "numeric_value",
                    "location",
                    "source_attribution",
                    "event_claim",
                    "causal_claim",
                ],
            },
        )
        resp.raise_for_status()
        return resp.json()


async def classify_verifiability(claim_text: str) -> dict:
    """Classify whether a claim is verifiable and what type it is."""
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            FASTINO_API_URL,
            headers=_headers(),
            json={
                "task": "classify_text",
                "text": claim_text,
                "schema": [
                    "verifiable_statistic",
                    "verifiable_event",
                    "verifiable_quote",
                    "verifiable_attribution",
                    "opinion_or_subjective",
                    "prediction_or_future",
                    "not_a_claim",
                ],
            },
        )
        resp.raise_for_status()
        return resp.json()


async def classify_evidence(claim_text: str, evidence_text: str) -> dict:
    """Classify whether evidence supports or contradicts a claim."""
    combined = f"CLAIM: {claim_text}\nEVIDENCE: {evidence_text}"
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(
            FASTINO_API_URL,
            headers=_headers(),
            json={
                "task": "classify_text",
                "text": combined,
                "schema": [
                    "evidence_supports_claim",
                    "evidence_contradicts_claim",
                    "evidence_partially_supports",
                    "evidence_is_irrelevant",
                    "claim_is_unverifiable",
                ],
            },
        )
        resp.raise_for_status()
        return resp.json()
