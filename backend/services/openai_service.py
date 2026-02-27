"""OpenAI — claim decomposition and verification synthesis."""
import os
import json
from openai import AsyncOpenAI

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    return _client


CLAIM_DECOMPOSITION_PROMPT = """You are a professional fact-checker analyzing an article for verifiable claims.

Given the following article text and the entities already extracted by GLiNER:

## Article
{article_text}

## GLiNER Extracted Entities
{gliner_entities_json}

Break this article down into individual, atomic, verifiable factual claims.

Rules:
- Each claim must be self-contained (understandable without the article)
- Each claim must be verifiable against external sources
- Skip opinions, predictions, and subjective statements
- Include the claim's approximate position (paragraph number) in the article
- Group related claims that share entities
- For each claim, note what TYPE of source would verify it

Return ONLY valid JSON:
{{
  "claims": [
    {{
      "id": "claim-001",
      "text": "GDP grew 3.2% in Q3 2025",
      "claimType": "statistic",
      "entities": [{{"name": "GDP", "type": "metric"}}, {{"name": "Q3 2025", "type": "date"}}],
      "verificationSource": "government_data",
      "position": 2
    }}
  ]
}}"""


VERIFICATION_SYNTHESIS_PROMPT = """You are a fact-checker evaluating evidence for a specific claim.

## Claim
"{claim_text}"

## Evidence from Tavily (quick search)
{tavily_results_json}

## Evidence from Yutori Research (deep investigation)
{yutori_results_json}

Based on ALL available evidence, determine:

1. VERDICT: Is the claim VERIFIED, CONTRADICTED, or UNVERIFIABLE?
2. CONFIDENCE: 0.0 to 1.0
3. VERDICT EXPLANATION: One sentence
4. PRIMARY SOURCE: The single most authoritative source
5. NUANCE: Any important context the claim leaves out (optional)

Return ONLY valid JSON:
{{
  "status": "verified",
  "confidence": 0.92,
  "verdict": "Confirmed by BLS official data",
  "primarySource": {{
    "name": "Bureau of Economic Analysis",
    "url": "https://www.bea.gov/...",
    "type": "government"
  }},
  "nuance": null,
  "evidence": [
    {{
      "snippet": "Real GDP increased at an annual rate of 3.17 percent",
      "url": "https://...",
      "sourceName": "Bureau of Economic Analysis",
      "sourceType": "government",
      "supports": true
    }}
  ]
}}"""


async def decompose_claims(article_text: str, gliner_entities: dict | None = None) -> dict:
    """Use OpenAI to break article into atomic verifiable claims."""
    client = _get_client()
    entities_json = json.dumps(gliner_entities or {}, indent=2)

    prompt = CLAIM_DECOMPOSITION_PROMPT.format(
        article_text=article_text[:8000],  # Limit to avoid token overflow
        gliner_entities_json=entities_json,
    )

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.1,
    )

    return json.loads(response.choices[0].message.content)


async def synthesize_verdict(claim_text: str, tavily_results: dict | None = None,
                              yutori_results: dict | None = None) -> dict:
    """Synthesize a final verdict from all gathered evidence."""
    client = _get_client()

    prompt = VERIFICATION_SYNTHESIS_PROMPT.format(
        claim_text=claim_text,
        tavily_results_json=json.dumps(tavily_results or {}, indent=2)[:4000],
        yutori_results_json=json.dumps(yutori_results or {}, indent=2)[:4000],
    )

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        temperature=0.1,
    )

    return json.loads(response.choices[0].message.content)
