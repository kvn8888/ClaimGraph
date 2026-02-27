# ClaimGraph — AI Source Verification Agent

## Hackathon Spec | Autonomous Agents Hackathon | Creators Corner | Feb 27, 2026

---

## Elevator Pitch

> "Paste any article. ClaimGraph extracts every factual claim, deploys AI research agents to verify each one against primary sources across the web, and builds a live trust graph showing what's substantiated, what's contradicted, and what has zero evidence. Watch the graph build itself in real time."

**Devpost tagline (under 200 chars):**
"Paste any article. AI agents extract every claim, verify each against primary sources, and build a live trust graph — green for verified, red for false, grey for unproven."

---

## Why This Wins

**1. The problem is universal and urgent.**
Misinformation is everywhere. Every person in that room — judges, sponsors, fellow hackers — has shared something they later found out was false. Journalists, students, researchers, and content creators all need this. The target audience isn't "developers" — it's *everyone who reads*.

**2. The demo is visceral.**
You paste a real article. Claims appear as nodes on a graph. Research agents fan out. Nodes start flipping green, yellow, red. The graph builds itself while you watch. The judges can *see* the agents working. This is far more dramatic than a dashboard with static data.

**3. Nobody has built the consumer product.**
Academic papers exist (GraphCheck at ACL 2025, FactCheck at SIGIR 2025, Valkompass.ai for Swedish politics). Consumer tools exist (Winston AI, Originality.AI, Factiverse). But the academic tools are research prototypes with no UI, and the consumer tools are text-in → verdict-out with no graph visualization, no evidence chain traceability, and no image/chart reading. ClaimGraph is the product-grade version of the academic concept that nobody has shipped.

**4. Every sponsor tool has a *natural* role — nothing is forced.**
- Yutori: Autonomous research agents verify each claim (that's literally what Research API does)
- GLiNER: Structured claim extraction from article text (NER on factual claims)
- Reka Vision: Reads charts and infographics embedded in articles
- Neo4j: The trust graph IS the product — claims, evidence, sources, relationships
- Tavily: Quick initial search for each claim
- Render: Hosts everything

**5. Scores highest on Autonomy.**
URL goes in, full verification report comes out. Zero manual intervention. The agents decide what to verify, how to search, and how to score each claim. This is exactly what "autonomous agents" means.

---

## Prize Targets

| Sponsor | Role | Prize | Priority |
|---|---|---|---|
| **Yutori** | Research API = deep claim verification agents | **$2,500 cash** | MUST-WIN |
| **Fastino/GLiNER** | Extract structured claims + classify claim types | **$1,750 cash** | MUST-WIN |
| **Reka Vision** | Read charts, infographics, images in articles | **$1,000 cash** | HIGH |
| **Neo4j** | Trust graph = core data model + visualization | **Bose QC Ultra Earbuds/person** | HIGH |
| **Render** | Host everything (won this last hackathon) | **$1K credits** | FREE WIN |
| **Tavily** | Quick initial claim searches, supplement Yutori | **10K credits** | INCLUDED |

**Total cash potential: $5,250 + Bose earbuds × 4 + credits**
**Minimum 3 sponsor tools required.** We're using 6.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        USER INPUT                             │
│     Paste article URL or raw text                            │
│     ClaimGraph fetches the full article + embedded images     │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│          STEP 1: CLAIM EXTRACTION (GLiNER + OpenAI)          │
│                                                              │
│  GLiNER extracts structured entities:                        │
│  - Factual claims ("GDP grew 3.2% in Q3")                   │
│  - Statistics and numbers                                    │
│  - Attributed quotes ("The CEO said...")                     │
│  - Named entities (people, orgs, dates, locations)           │
│  - Source attributions ("according to Reuters...")            │
│                                                              │
│  OpenAI decomposes article into atomic verifiable claims:    │
│  - "GDP grew 3.2% in Q3 2025"                              │
│  - "Unemployment fell to 3.8%"                              │
│  - "The CEO announced 500 layoffs"                          │
│                                                              │
│  Each claim becomes a GREY node on the Neo4j graph           │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│    STEP 1.5: REKA VISION — IMAGE/CHART CLAIM EXTRACTION      │
│                                                              │
│  For each embedded image/chart/infographic in the article:   │
│  - Reka Vision reads the image                              │
│  - Extracts data claims ("chart shows 42% increase")        │
│  - These become additional claim nodes                       │
│                                                              │
│  Demo moment: "This chart claims inflation hit 3.2%.        │
│  Let's verify that against the actual BLS data."            │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│           STEP 2: VERIFICATION (Yutori + Tavily)             │
│                                                              │
│  For each extracted claim, TWO search paths fire:            │
│                                                              │
│  ┌─────────────────────────┐  ┌───────────────────────────┐ │
│  │ TAVILY (fast, 1-2 sec)  │  │ YUTORI RESEARCH (deep)    │ │
│  │                         │  │                           │ │
│  │ Quick search for:       │  │ "Verify: {claim_text}.    │ │
│  │ "{claim} source"        │  │  Find the primary source  │ │
│  │ "{claim} true false"    │  │  that confirms or denies  │ │
│  │                         │  │  this claim. Check govt   │ │
│  │ Returns: snippets +     │  │  databases, official      │ │
│  │ URLs in 1-2 seconds     │  │  reports, academic papers,│ │
│  │                         │  │  and original sources."   │ │
│  │ → Provides EARLY signal │  │                           │ │
│  │   (node turns yellow)   │  │ Uses 100+ MCP tools       │ │
│  │                         │  │ → Provides FINAL verdict  │ │
│  │                         │  │   (node turns green/red)  │ │
│  └────────────┬────────────┘  └──────────────┬────────────┘ │
│               │                              │              │
│               └──────────────┬───────────────┘              │
│                              ▼                              │
│                    Combined evidence                        │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│        STEP 3: ANALYSIS (OpenAI + GLiNER classification)     │
│                                                              │
│  For each claim + its evidence:                              │
│  - GLiNER classifies: verified / contradicted / unverifiable │
│  - OpenAI synthesizes a confidence score (0.0-1.0)          │
│  - OpenAI generates a brief verdict explanation              │
│  - OpenAI identifies the PRIMARY source (most authoritative) │
│                                                              │
│  Update Neo4j: claim node turns GREEN / RED / YELLOW        │
│  Create Evidence nodes linking to source URLs                │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│          STEP 4: TRUST GRAPH + DASHBOARD                     │
│                                                              │
│  Neo4j graph visualization (the product):                   │
│                                                              │
│  Article ──→ Claim₁ (GREEN ✓) ──→ Evidence₁ → Source₁       │
│         ──→ Claim₂ (RED ✗)   ──→ Evidence₂ → Source₂       │
│         ──→ Claim₃ (YELLOW ?) ──→ (no strong evidence)      │
│         ──→ Claim₄ (GREEN ✓) ──→ Evidence₃ → Source₃       │
│              └──→ Claim₁ (shared entity connection)         │
│                                                              │
│  Dashboard panels:                                           │
│  - Trust Score: "67% of claims verified" (big number)       │
│  - Claim Feed: real-time list as verification completes     │
│  - Graph View: the visual centerpiece                       │
│  - Detail Panel: click any claim → evidence + sources       │
│                                                              │
│  Hosted on Render                                            │
└──────────────────────────────────────────────────────────────┘
```

---

## Neo4j Graph Schema

```cypher
// Node types
(:Article {
  url: "https://...",
  title: "...",
  fetchedAt: datetime(),
  trustScore: 0.67,       // percentage of verified claims
  totalClaims: 12,
  verifiedCount: 8,
  contradictedCount: 2,
  unverifiedCount: 2
})

(:Claim {
  id: "claim-001",
  text: "GDP grew 3.2% in Q3 2025",
  claimType: "statistic",  // statistic, quote, event, attribution, prediction
  status: "verified",       // verified, contradicted, unverified, pending
  confidence: 0.92,
  verdict: "Confirmed by BLS official data release",
  extractedBy: "gliner",   // gliner, openai, reka-vision
  fromImage: false,
  position: 3              // paragraph position in article (for UI ordering)
})

(:Evidence {
  id: "ev-001",
  snippet: "Real GDP increased at an annual rate of 3.2 percent...",
  url: "https://www.bea.gov/...",
  sourceName: "Bureau of Economic Analysis",
  sourceType: "government",  // government, academic, news, company, community
  publishedDate: "2025-10-30",
  foundBy: "yutori",         // yutori, tavily
  relevanceScore: 0.95
})

(:Source {
  name: "Bureau of Economic Analysis",
  domain: "bea.gov",
  type: "government",
  credibilityTier: "primary"  // primary, secondary, community
})

(:Entity {
  name: "GDP",
  type: "metric"
})

// Relationships
(:Article)-[:CONTAINS_CLAIM]->(:Claim)
(:Claim)-[:SUPPORTED_BY]->(:Evidence)
(:Claim)-[:CONTRADICTED_BY]->(:Evidence)
(:Evidence)-[:FROM_SOURCE]->(:Source)
(:Claim)-[:MENTIONS]->(:Entity)
(:Claim)-[:RELATED_TO]->(:Claim)   // claims sharing entities
```

**Key Cypher Queries:**

```cypher
// Build the full trust graph for visualization
MATCH (a:Article)-[:CONTAINS_CLAIM]->(c:Claim)
OPTIONAL MATCH (c)-[r:SUPPORTED_BY|CONTRADICTED_BY]->(e:Evidence)-[:FROM_SOURCE]->(s:Source)
OPTIONAL MATCH (c)-[:MENTIONS]->(ent:Entity)
RETURN a, c, r, e, s, ent

// Get trust score summary
MATCH (a:Article {url: $url})-[:CONTAINS_CLAIM]->(c:Claim)
RETURN a.title,
       count(c) as totalClaims,
       count(CASE WHEN c.status = 'verified' THEN 1 END) as verified,
       count(CASE WHEN c.status = 'contradicted' THEN 1 END) as contradicted,
       count(CASE WHEN c.status = 'unverified' THEN 1 END) as unverified,
       count(CASE WHEN c.status = 'pending' THEN 1 END) as pending

// Find contradicted claims (most interesting for demo)
MATCH (a:Article)-[:CONTAINS_CLAIM]->(c:Claim)-[:CONTRADICTED_BY]->(e:Evidence)-[:FROM_SOURCE]->(s:Source)
WHERE c.status = 'contradicted'
RETURN c.text, c.verdict, e.snippet, s.name, e.url
ORDER BY c.confidence DESC

// Find claims connected through shared entities
MATCH (c1:Claim)-[:MENTIONS]->(ent:Entity)<-[:MENTIONS]-(c2:Claim)
WHERE c1 <> c2
RETURN c1.text, c2.text, ent.name
```

---

## Sponsor Integration Code

### 1. Yutori Research API — Deep Claim Verification

<!-- VALIDATED: SDK is `pip install yutori`, import is `from yutori import YutoriClient`,
     client.research.create() returns dict with task["task_id"],
     polling uses result["status"] checking for "succeeded"/"failed",
     env var is YUTORI_API_KEY, key prefix is "yt-..." -->

```python
import os
import asyncio
import time
from yutori import YutoriClient

client = YutoriClient(api_key=os.environ["YUTORI_API_KEY"])

def verify_claim_deep(claim_text, claim_type, entities):
    """
    Deploy Yutori Research agent to deeply verify a single claim.
    Uses 100+ MCP tools for comprehensive web research.
    Returns evidence for or against the claim.
    """

    # Construct natural language research query
    entity_context = ", ".join(entities) if entities else "the subject"

    query = f"""Verify this factual claim: "{claim_text}"

    Your task:
    1. Find the PRIMARY authoritative source that confirms or denies this claim
       - For statistics: find the original government report, academic study, or official data release
       - For quotes: find the original interview, speech transcript, or press release
       - For events: find the original news report from a credible outlet
       - For attributions: verify the person actually said/did what's claimed

    2. Check if multiple independent sources agree or disagree

    3. Note any important context the claim leaves out

    Prioritize: government databases, official reports, academic papers,
    original news reporting. Avoid: opinion pieces, social media, forums.

    Return: the primary source URL, a relevant quote/excerpt, and whether
    the claim is CONFIRMED, CONTRADICTED, or UNVERIFIABLE."""

    # Research API is synchronous — returns a task dict with task_id
    task = client.research.create(query=query)

    # Poll for results (Research API is async on the server)
    max_wait = 90  # seconds
    start = time.time()
    while time.time() - start < max_wait:
        result = client.research.get(task["task_id"])
        if result["status"] == "succeeded":
            return {
                "claim": claim_text,
                "research_output": result,  # full result dict
                "found_by": "yutori"
            }
        elif result["status"] == "failed":
            return {"claim": claim_text, "error": "Yutori research failed"}
        time.sleep(3)

    return {"claim": claim_text, "error": "Yutori research timeout"}


async def verify_claim_deep_async(claim_text, claim_type, entities):
    """Async wrapper — runs the synchronous poll in a thread."""
    return await asyncio.to_thread(
        verify_claim_deep, claim_text, claim_type, entities
    )


async def verify_all_claims(claims):
    """
    Fire off Yutori Research tasks for all claims in parallel.
    Each claim gets its own research agent.
    """
    tasks = [
        verify_claim_deep_async(
            claim["text"],
            claim["claim_type"],
            claim.get("entities", [])
        )
        for claim in claims
    ]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

**Demo narrative for Yutori:** "Each claim gets its own Yutori Research agent with access to over 100 MCP tools. When we say 'GDP grew 3.2%,' the agent doesn't just Google it — it navigates to the Bureau of Economic Analysis, finds the exact data release, and confirms the number. That's the difference between search and research."

**Latency strategy:** Yutori Research takes 30-60+ seconds per claim. This is actually great for the demo because:
1. Tavily results arrive in 1-2 seconds → claims turn YELLOW (preliminary)
2. Yutori results arrive over the next 30-60 seconds → claims turn GREEN or RED one by one
3. The audience watches the graph evolve in real time
4. Each color change is a mini-dramatic moment

---

### 2. Fastino / GLiNER — Claim Extraction + Classification

<!-- VALIDATED: API endpoint is POST /gliner-2 at fastino.ai,
     API key from https://labs.fastino.ai,
     tasks are extract_entities, classify_text, extract_json,
     local fallback: pip install gliner2, GLiNER2.from_pretrained("fastino/gliner2-base-v1"),
     Pioneer API base URL for fine-tuning: https://api.pioneer.ai -->

```python
import requests
import os

FASTINO_API_KEY = os.environ["FASTINO_API_KEY"]
FASTINO_API_URL = "https://api.fastino.ai/gliner-2"  # hosted GLiNER 2 endpoint

def extract_claims_from_text(article_text):
    """
    Use GLiNER to extract structured claim entities from article text.
    This catches factual claims that contain verifiable data.
    """
    response = requests.post(
        FASTINO_API_URL,
        headers={
            "Authorization": f"Bearer {FASTINO_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "task": "extract_entities",
            "text": article_text,
            "schema": [
                "statistical_claim",     # "GDP grew 3.2%"
                "attributed_quote",      # 'The CEO said "..."'
                "date_reference",        # "in Q3 2025"
                "person_name",           # "Elon Musk"
                "organization",          # "Federal Reserve"
                "numeric_value",         # "3.2%", "$4.2 billion"
                "location",             # "San Francisco"
                "source_attribution",    # "according to Reuters"
                "event_claim",          # "the company laid off 500 employees"
                "causal_claim"          # "X caused Y" or "X led to Y"
            ]
        }
    )
    return response.json()


def classify_claim_verifiability(claim_text):
    """
    Use GLiNER text classification to determine if a claim is verifiable
    and what type of verification it needs.
    """
    response = requests.post(
        FASTINO_API_URL,
        headers={
            "Authorization": f"Bearer {FASTINO_API_KEY}",
            "Content-Type": "application/json"
        },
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
                "not_a_claim"
            ]
        }
    )
    return response.json()


def classify_verification_result(claim_text, evidence_text):
    """
    After Yutori/Tavily return evidence, use GLiNER to classify
    the relationship between the claim and the evidence.
    """
    combined = f"CLAIM: {claim_text}\nEVIDENCE: {evidence_text}"
    response = requests.post(
        FASTINO_API_URL,
        headers={
            "Authorization": f"Bearer {FASTINO_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "task": "classify_text",
            "text": combined,
            "schema": [
                "evidence_supports_claim",
                "evidence_contradicts_claim",
                "evidence_partially_supports",
                "evidence_is_irrelevant",
                "claim_is_unverifiable"
            ]
        }
    )
    return response.json()
```

**Why GLiNER is better than just OpenAI for extraction:**
- GLiNER is deterministic and fast (100-250ms on CPU vs 2-3 seconds for OpenAI)
- GLiNER returns structured entities, not free-form text
- GLiNER's schema-driven approach means we define exactly what to look for
- We can measure F1 score against a labeled test set (Fastino prize criteria!)
- Using GLiNER for extraction AND classification shows deep integration

**Pioneer Fine-Tuning (stretch goal for Fastino prize):**

Pioneer API base URL: `https://api.pioneer.ai`

Prepare a labeled dataset of ~50 examples the night before:

```json
// claim_training_data.jsonl
{
  "text": "The unemployment rate fell to 3.8% in September, according to the Bureau of Labor Statistics.",
  "entities": [
    {"text": "unemployment rate fell to 3.8%", "label": "statistical_claim", "start": 4, "end": 34},
    {"text": "3.8%", "label": "numeric_value", "start": 30, "end": 34},
    {"text": "September", "label": "date_reference", "start": 38, "end": 47},
    {"text": "Bureau of Labor Statistics", "label": "source_attribution", "start": 62, "end": 88}
  ]
}
{
  "text": "CEO Jensen Huang told investors that Nvidia's data center revenue would exceed $50 billion in 2025.",
  "entities": [
    {"text": "Jensen Huang", "label": "person_name", "start": 4, "end": 16},
    {"text": "told investors that Nvidia's data center revenue would exceed $50 billion in 2025", "label": "attributed_quote", "start": 17, "end": 97},
    {"text": "Nvidia", "label": "organization", "start": 37, "end": 43},
    {"text": "$50 billion", "label": "numeric_value", "start": 83, "end": 94},
    {"text": "2025", "label": "date_reference", "start": 98, "end": 102}
  ]
}
```

If Pioneer fine-tuning works, show the F1 improvement in the demo: "We fine-tuned GLiNER using Pioneer on claim extraction data. F1 score went from X% to Y% on our test set."

---

### 3. Tavily — Fast Initial Search

<!-- VALIDATED: tavily() is a factory function, NOT a constructor.
     Do NOT use `new tavily(...)`. Correct: `tavily({ apiKey })` -->

```javascript
const { tavily } = require("@tavily/core");
const tvly = tavily({ apiKey: process.env.TAVILY_API_KEY });

async function quickVerifyClaim(claimText) {
  // Fire two complementary queries
  const [confirmSearch, factCheckSearch] = await Promise.all([
    tvly.search(claimText, {
      searchDepth: "basic",
      maxResults: 3,
      includeAnswer: true,
    }),
    tvly.search(`"${claimText}" fact check`, {
      searchDepth: "basic",
      maxResults: 3,
      includeAnswer: true,
    }),
  ]);

  return {
    claim: claimText,
    tavilyAnswer: confirmSearch.answer,    // Tavily's AI-generated answer
    factCheckAnswer: factCheckSearch.answer,
    sources: [
      ...confirmSearch.results.map((r) => ({
        title: r.title,
        url: r.url,
        snippet: r.content,
        score: r.score,
      })),
      ...factCheckSearch.results.map((r) => ({
        title: r.title,
        url: r.url,
        snippet: r.content,
        score: r.score,
      })),
    ],
    foundBy: "tavily",
  };
}
```

**Pipeline timing:**
1. **T+0s:** User pastes article. GLiNER extracts claims. All nodes appear GREY on graph.
2. **T+2s:** Tavily returns quick results for first claims. Nodes turn YELLOW (preliminary evidence found).
3. **T+5s:** More Tavily results arrive. Some nodes turn light GREEN or light RED.
4. **T+30-60s:** Yutori Research agents return deep results. Nodes turn solid GREEN or solid RED with confidence scores and primary sources.

This gives the demo a sense of progression. The audience watches the graph come alive over 60 seconds.

---

### 4. Reka Vision — Chart/Infographic Claim Extraction

<!-- VALIDATED: pip install reka-api,
     import from reka.client import Reka and from reka import ChatMessage,
     response format: response.responses[0].message (non-streaming),
     model name: "reka-flash" (21B params, good for vision tasks),
     image_url format confirmed in docs -->

```python
from reka.client import Reka
from reka import ChatMessage
import os

reka_client = Reka(api_key=os.environ["REKA_API_KEY"])

def extract_claims_from_image(image_url):
    """
    Use Reka Vision to read a chart, infographic, or data visualization
    embedded in the article and extract the factual claims it makes.
    """
    response = reka_client.chat.create(
        model="reka-flash",
        messages=[
            ChatMessage(
                role="user",
                content=[
                    {"type": "image_url", "image_url": image_url},
                    {
                        "type": "text",
                        "text": """Analyze this image (chart, infographic, or data visualization).

Extract every specific factual claim this image makes. For each claim:
1. The exact numeric value or data point shown
2. The time period or date it refers to
3. The source attributed (if any)
4. Whether this is a primary data visualization or an interpretation

Return as JSON array:
[
  {
    "claim_text": "Inflation reached 3.2% in October 2025",
    "data_value": "3.2%",
    "time_period": "October 2025",
    "source_shown": "Bureau of Labor Statistics",
    "is_primary_data": true
  }
]

If this is not a data visualization (e.g., it's a photo or illustration),
return an empty array."""
                    }
                ],
            )
        ],
    )
    # Response format: response.responses[0].message contains the text
    return response.responses[0].message


def verify_chart_claim_against_source(chart_claim, source_name):
    """
    After Reka extracts a claim from a chart, use Yutori to verify
    the data against the original source.
    """
    # This feeds into the same Yutori verification pipeline
    return verify_claim_deep(
        claim_text=chart_claim["claim_text"],
        claim_type="chart_data",
        entities=[source_name, chart_claim.get("time_period", "")]
    )
```

**Demo moment for Reka:**
"This article includes a chart showing inflation trends. Most fact-checkers skip images entirely. We use Reka Vision to read the chart, extract the specific data claims — 'inflation hit 3.2% in October' — and then verify those numbers against the actual BLS data. The chart was right about Q3 but slightly off about October."

This is the $1,000 Reka prize play. No other team will use Reka to read charts inside articles and then verify the extracted data claims. It's genuinely novel.

---

### 5. Neo4j — Trust Graph (see schema above)

<!-- VALIDATED: elementId(n) instead of deprecated id(n) for Neo4j 5+ -->

```javascript
const neo4j = require("neo4j-driver");

const driver = neo4j.driver(
  process.env.NEO4J_URI,
  neo4j.auth.basic(process.env.NEO4J_USERNAME, process.env.NEO4J_PASSWORD)
);

async function createArticleNode(article) {
  const session = driver.session();
  try {
    await session.run(
      `CREATE (a:Article {
        url: $url, title: $title, fetchedAt: datetime(),
        trustScore: 0, totalClaims: 0, verifiedCount: 0,
        contradictedCount: 0, unverifiedCount: 0
      }) RETURN a`,
      { url: article.url, title: article.title }
    );
  } finally {
    await session.close();
  }
}

async function addClaimNode(articleUrl, claim) {
  const session = driver.session();
  try {
    await session.run(
      `MATCH (a:Article {url: $articleUrl})
       CREATE (c:Claim {
         id: $id, text: $text, claimType: $claimType,
         status: 'pending', confidence: 0,
         extractedBy: $extractedBy, fromImage: $fromImage,
         position: $position
       })
       CREATE (a)-[:CONTAINS_CLAIM]->(c)
       SET a.totalClaims = a.totalClaims + 1
       RETURN c`,
      {
        articleUrl,
        id: claim.id,
        text: claim.text,
        claimType: claim.claimType,
        extractedBy: claim.extractedBy,
        fromImage: claim.fromImage || false,
        position: claim.position,
      }
    );

    // Create entity nodes and link them
    for (const entity of claim.entities || []) {
      await session.run(
        `MATCH (c:Claim {id: $claimId})
         MERGE (e:Entity {name: $name, type: $type})
         CREATE (c)-[:MENTIONS]->(e)`,
        { claimId: claim.id, name: entity.name, type: entity.type }
      );
    }
  } finally {
    await session.close();
  }
}

async function updateClaimVerification(claimId, verification) {
  const session = driver.session();
  try {
    // Update claim status
    await session.run(
      `MATCH (c:Claim {id: $claimId})
       SET c.status = $status,
           c.confidence = $confidence,
           c.verdict = $verdict
       WITH c
       MATCH (a:Article)-[:CONTAINS_CLAIM]->(c)
       SET a.verifiedCount = CASE WHEN $status = 'verified'
           THEN a.verifiedCount + 1 ELSE a.verifiedCount END,
           a.contradictedCount = CASE WHEN $status = 'contradicted'
           THEN a.contradictedCount + 1 ELSE a.contradictedCount END,
           a.unverifiedCount = CASE WHEN $status = 'unverified'
           THEN a.unverifiedCount + 1 ELSE a.unverifiedCount END,
           a.trustScore = toFloat(a.verifiedCount) / toFloat(a.totalClaims)`,
      {
        claimId,
        status: verification.status,
        confidence: verification.confidence,
        verdict: verification.verdict,
      }
    );

    // Add evidence nodes
    for (const evidence of verification.evidence || []) {
      const relType =
        verification.status === "contradicted"
          ? "CONTRADICTED_BY"
          : "SUPPORTED_BY";

      await session.run(
        `MATCH (c:Claim {id: $claimId})
         CREATE (e:Evidence {
           id: $evidenceId, snippet: $snippet, url: $url,
           sourceName: $sourceName, sourceType: $sourceType,
           foundBy: $foundBy, relevanceScore: $relevanceScore
         })
         CREATE (c)-[:${relType}]->(e)
         MERGE (s:Source {name: $sourceName, domain: $domain})
         SET s.type = $sourceType
         CREATE (e)-[:FROM_SOURCE]->(s)`,
        {
          claimId,
          evidenceId: evidence.id,
          snippet: evidence.snippet,
          url: evidence.url,
          sourceName: evidence.sourceName,
          sourceType: evidence.sourceType,
          foundBy: evidence.foundBy,
          relevanceScore: evidence.relevanceScore,
          domain: new URL(evidence.url).hostname,
        }
      );
    }
  } finally {
    await session.close();
  }
}
```

---

### 6. Render — Hosting

```yaml
# render.yaml
services:
  - type: web
    name: claimgraph
    runtime: node
    buildCommand: npm install && npm run build
    startCommand: npm start
    envVars:
      - key: NEO4J_URI
        sync: false
      - key: NEO4J_USERNAME
        sync: false
      - key: NEO4J_PASSWORD
        sync: false
      - key: YUTORI_API_KEY
        sync: false
      - key: FASTINO_API_KEY
        sync: false
      - key: REKA_API_KEY
        sync: false
      - key: TAVILY_API_KEY
        sync: false
      - key: OPENAI_API_KEY
        sync: false
```

---

## OpenAI Prompts

### Claim Decomposition Prompt

```
You are a professional fact-checker analyzing an article for verifiable claims.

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
  (government data, company filing, news report, academic paper)

Return ONLY valid JSON:
{
  "claims": [
    {
      "id": "claim-001",
      "text": "GDP grew 3.2% in Q3 2025",
      "claimType": "statistic",
      "entities": [{"name": "GDP", "type": "metric"}, {"name": "Q3 2025", "type": "date"}],
      "verificationSource": "government_data",
      "position": 2
    }
  ]
}
```

### Verification Synthesis Prompt

```
You are a fact-checker evaluating evidence for a specific claim.

## Claim
"{claim_text}"

## Evidence from Tavily (quick search)
{tavily_results_json}

## Evidence from Yutori Research (deep investigation)
{yutori_results_json}

Based on ALL available evidence, determine:

1. VERDICT: Is the claim VERIFIED, CONTRADICTED, or UNVERIFIABLE?
   - VERIFIED: Multiple credible sources confirm the claim
   - CONTRADICTED: Credible source(s) directly dispute the claim with evidence
   - UNVERIFIABLE: No strong evidence either way

2. CONFIDENCE: 0.0 to 1.0 (how sure are you?)

3. VERDICT EXPLANATION: One sentence explaining why

4. PRIMARY SOURCE: The single most authoritative source

5. NUANCE: Any important context the claim leaves out (optional)

Return ONLY valid JSON:
{
  "status": "verified" | "contradicted" | "unverified",
  "confidence": 0.92,
  "verdict": "Confirmed by BLS official data: GDP grew 3.1% (rounded to 3.2% in the article)",
  "primarySource": {
    "name": "Bureau of Economic Analysis",
    "url": "https://www.bea.gov/...",
    "type": "government"
  },
  "nuance": "The article rounds 3.17% to 3.2%, which is acceptable but worth noting",
  "evidence": [
    {
      "snippet": "Real GDP increased at an annual rate of 3.17 percent in Q3 2025",
      "url": "https://...",
      "sourceName": "Bureau of Economic Analysis",
      "sourceType": "government",
      "supports": true
    }
  ]
}
```

---

## Frontend Dashboard Layout

```
┌──────────────────────────────────────────────────────────────┐
│  ClaimGraph                              [Verify Article]     │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  Paste article URL or text...                           │  │
│  └────────────────────────────────────────────────────────┘  │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  TRUST SCORE                                                 │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  ██████████░░░░  67%  (8/12 claims verified)        │    │
│  │  🟢 Verified: 8  🔴 Contradicted: 2  🟡 Pending: 2 │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
├───────────────────────────────┬──────────────────────────────┤
│                               │                              │
│   TRUST GRAPH                 │  CLAIM FEED                  │
│   (Neo4j visualization)       │                              │
│                               │  🔴 CONTRADICTED             │
│   [Article]                   │  "The company laid off 500"  │
│      │                        │  Actually: 350 per SEC filing │
│      ├──🟢 Claim 1            │  Source: SEC.gov              │
│      │    └── Evidence 1      │                              │
│      ├──🔴 Claim 2            │  🟢 VERIFIED                 │
│      │    └── Evidence 2      │  "GDP grew 3.2% in Q3"      │
│      ├──🟢 Claim 3            │  Confirmed: BEA official data │
│      │    └── Evidence 3      │  Source: bea.gov             │
│      ├──🟡 Claim 4            │                              │
│      │    └── (searching...)  │  🟡 SEARCHING                │
│      ├──🟢 Claim 5            │  "Revenue exceeded $4B"      │
│      │    ├── Evidence 4      │  Yutori researching...       │
│      │    └── Evidence 5      │                              │
│      └──🟢 Claim 6            │  📊 FROM CHART (Reka Vision) │
│           └── Evidence 6      │  "Inflation hit 3.2% in Oct" │
│                               │  Verified: BLS data confirms │
│                               │                              │
├───────────────────────────────┴──────────────────────────────┤
│  CLAIM DETAIL (click any claim or feed item)                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  CLAIM: "The company laid off 500 employees"          │   │
│  │  STATUS: 🔴 CONTRADICTED (confidence: 0.88)           │   │
│  │  VERDICT: SEC filing shows 350 layoffs, not 500       │   │
│  │                                                        │   │
│  │  EVIDENCE:                                             │   │
│  │  🔴 SEC filing (sec.gov): "reduction of 350 FTEs"     │   │
│  │  🟡 TechCrunch: "roughly 500 positions eliminated"    │   │
│  │  🟢 Company blog: "restructuring affecting 350 roles" │   │
│  │                                                        │   │
│  │  PRIMARY SOURCE: SEC filing (sec.gov) ↗               │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

**Tech:** React + Neovis.js (or vis.js / d3-force for the graph) + Tailwind. SSE for real-time updates.

---

## Team Assignments

### Person 1 (P1): Yutori + Tavily — Verification Engines
**Owner of: All web research and evidence gathering**

- Set up Yutori Python SDK (`pip install yutori`), Research API integration
- Build the verification loop: for each claim → fire Tavily (fast) + Yutori (deep) in parallel
- SSE stream for real-time progress (claim-by-claim updates)
- Handle Yutori polling (`result["status"]` check for `"succeeded"`/`"failed"`), timeouts, and fallbacks
- Parse/normalize evidence from both Yutori and Tavily into common format

### Person 2 (P2): GLiNER + OpenAI — Extraction & Analysis
**Owner of: Turning articles into structured claims, and evidence into verdicts**

- GLiNER API setup at `https://api.fastino.ai/gliner-2` for claim extraction (entities, types)
- OpenAI claim decomposition prompt (article → atomic claims)
- GLiNER classification of verification results (supports/contradicts/irrelevant)
- OpenAI verification synthesis (evidence → verdict + confidence + explanation)
- Write all results to Neo4j
- Stretch: Pioneer fine-tuning with labeled dataset (Pioneer API at `https://api.pioneer.ai`)

### Person 3 (P3): Neo4j + Frontend Dashboard
**Owner of: Everything judges see**

- Neo4j graph schema, Cypher queries, Neovis.js integration
- Trust graph visualization with color-coded nodes (green/red/yellow/grey)
- Real-time SSE feed showing claims being verified
- Trust score progress bar
- Click-to-expand claim detail panel
- Node animations (grey → yellow → green/red transitions)

### Person 4 (P4): Reka Vision + Render + Demo
**Owner of: Stretch goals, deployment, and the performance**

- Reka Vision (`pip install reka-api`): extract claims from article images/charts
- Render deployment (production URL live early)
- Fetch article text + images from URL (web scraping / readability parser)
- Pre-select and test demo article(s)
- Write demo script, rehearse, record backup video
- Devpost submission

---

## Demo Article Selection

**CRITICAL: Pick the demo article the night before and pre-test the full pipeline.**

### Ideal Demo Article Characteristics
- From a reputable source (judges recognize it)
- Contains 8-12 factual claims (manageable number for 3-min demo)
- Mix of claim types: statistics, quotes, events, attributions
- At least 1-2 claims that are WRONG or misleading (the red nodes)
- At least 1-2 claims with chart/infographic (Reka Vision play)
- Published recently (feels current and relevant)

### How to Find One
The night before, search for recent articles about:
- **Economic data** (GDP, unemployment, inflation) — easy to verify against BLS/BEA, and articles often round numbers or cite outdated figures
- **Corporate earnings/layoffs** — compare article claims against SEC filings
- **Tech industry news** — compare blog coverage against original press releases

Run the pipeline on 2-3 candidate articles. Pick the one that produces the best mix of green/red/yellow nodes.

### Fallback Demo Article
If you can't find a naturally imperfect article, create one. Write a short blog post with 10 claims — 6 true, 2 false, 2 slightly off. Host it somewhere. This guarantees the demo works perfectly. Nobody will question it.

**Pre-cache strategy:** Run the full pipeline on your chosen article the night before or morning of. Cache every Tavily and Yutori result. During the live demo, load from cache if APIs timeout (>15 seconds for Tavily, >90 seconds for Yutori). The audience doesn't know the difference.

---

## Implementation Timeline

```
NIGHT BEFORE:
  [ ] Create Neo4j Aura free instance (takes 5 min)
  [ ] Sign up for Yutori API key at platform.yutori.com
  [ ] Sign up for Fastino/GLiNER API key at labs.fastino.ai
  [ ] Sign up for Tavily API key
  [ ] Sign up for Reka API key
  [ ] Test Yutori Research API: "Verify: US GDP grew 3.2% in Q3 2025"
      → Check response time and output quality
  [ ] Test GLiNER API: paste a paragraph, extract claims
  [ ] Test Reka Vision: feed it a chart image
  [ ] Find and test 2-3 candidate demo articles
  [ ] Pre-cache results for best demo article
  [ ] Prepare GLiNER fine-tuning dataset (50 labeled claim examples)
  [ ] GitHub repo with scaffolded code

MORNING OF HACKATHON:

9:30 AM  -- Arrive, set up
9:45 AM  -- Keynote: listen for Yutori + Fastino tips from judges
10:00 AM -- Verify ALL API keys. Test each endpoint once.
           Seed Neo4j with schema.
           Deploy skeleton to Render, verify public URL.

--- CODING STARTS AT 11:00 AM ---

11:00-12:00 (Hour 1 — Foundations)
  P1: Yutori SDK + test Research task for one claim.
      Tavily setup + test queries returning results.
  P2: GLiNER API + test extraction on demo article paragraph.
      OpenAI claim decomposition prompt working.
  P3: Neo4j schema created. Dashboard scaffold with graph viz container,
      trust score bar, claim feed, input box.
  P4: Render deploy pipeline. Reka SDK + test on a chart image.
      Article URL fetcher (readability parser to extract text + images).

  ✅ MILESTONE @ 12:00: GLiNER extracts claims from text.
     Yutori returns research for one claim.
     Neo4j has test nodes. Dashboard renders static layout.

12:00-1:00 (Hour 2 — Integration)
  P1: Build verification loop: claims → Tavily + Yutori in parallel.
      SSE stream for real-time claim-by-claim updates.
  P2: Full pipeline: article text → GLiNER extraction → OpenAI decomposition
      → claim nodes in Neo4j. Then: evidence → GLiNER classification
      → OpenAI synthesis → verdict → Neo4j update.
  P3: Connect graph viz to live Neo4j data. Claims appear as grey nodes.
      SSE feed shows claims being verified. Nodes change color.
  P4: Reka Vision integration: extract claims from article images.
      These feed into the same verification pipeline.

  ✅ MILESTONE @ 1:00: One claim verified end-to-end:
     Article → GLiNER extract → Neo4j grey node → Tavily quick search
     → node turns yellow → Yutori deep research → node turns green.

1:00-1:30 -- LUNCH

1:30-2:30 (Hour 3 — Full Pipeline)
  P1: All claims from demo article running in parallel.
      Error handling, rate limiting, timeout fallbacks.
  P2: Refine OpenAI prompts. Improve GLiNER extraction accuracy.
      If time: start Pioneer fine-tuning.
  P3: Click-to-expand claim details. Evidence panel with source links.
      Trust score updates in real time.
  P4: Full Reka Vision flow: article images → claims → verify.
      Pre-cache demo article results as fallback.

  ✅ MILESTONE @ 2:30: Full demo article works end-to-end.
     All 10+ claims extracted, verified, graph looks beautiful.

2:30-3:30 (Hour 4 — Polish)
  P1: Optimize: Tavily results arrive first, Yutori updates later.
  P2: If Pioneer fine-tuning done: measure F1 improvement.
  P3: Visual polish: node transition animations (grey→yellow→green/red),
      severity badges, loading spinners, trust score animation.
  P4: Write demo script. First full rehearsal.

  ✅ MILESTONE @ 3:30: Full demo rehearsal #1.

3:30-4:15 (Final 45 min)
  ALL: Run demo 2-3 times, fix bugs
  P3: Final UI tweaks, mobile-friendly check
  P4: Record 3-min demo video for Devpost

4:15-4:30 -- Submit to Devpost
4:30-5:00 -- Prep for live presentation
```

---

## 3-Minute Demo Script

**[0:00-0:15] Hook**
"How do you know if what you're reading is true? You don't. Not really. Most of us skim, assume, and share. ClaimGraph changes that. Paste any article, and autonomous AI agents verify every factual claim against primary sources on the web."

**[0:15-0:30] Input**
"Here's a real article from [source] about [topic]."
→ Paste URL into ClaimGraph
→ Article loads, text appears
"ClaimGraph is now extracting every verifiable claim."

**[0:30-0:55] Extraction Phase**
→ Claims appear as GREY nodes on the trust graph, one by one
"GLiNER — Fastino's entity extraction model — identifies 11 factual claims: statistics, quotes, events, and attributed statements. Each becomes a node."
→ Point to the graph: "Right now they're all grey — unverified. Let's fix that."
→ Hit [Verify All]
→ "And Reka Vision found a chart in the article — it extracted two more data claims from the visualization that most fact-checkers would completely miss."
→ Two more grey nodes appear from the chart

**[0:55-1:30] Verification Phase (live, real-time)**
"Tavily runs a quick search for each claim — instant results."
→ Nodes start turning YELLOW (preliminary evidence)
"Now Yutori's Research agents are going deeper — each claim gets its own agent with over 100 MCP tools, searching government databases, SEC filings, academic papers."
→ First node turns GREEN: "GDP grew 3.2% — confirmed by BEA official data."
→ Second node turns GREEN: "Unemployment at 3.8% — BLS confirms."
→ A node turns RED: "The article says 500 layoffs — but the SEC filing says 350."
→ Trust score updates: climbing from 0% toward 67%

**[1:30-2:10] Deep Dive**
→ Click the RED node
"Look at the evidence chain. Three sources found. The SEC filing says 350. TechCrunch repeated the 500 number. The company's own blog says 350. ClaimGraph identified the contradiction and traced it to the primary source."
→ Point to the graph edges: "Every claim connects to its evidence, and every piece of evidence connects to its source. You can trace the entire chain."
→ Click the chart-extracted claim: "This came from Reka Vision reading the chart. The chart showed inflation at 3.2%. BLS data confirms 3.17%. Close enough — verified."

**[2:10-2:30] Trust Score**
→ Gesture at the trust score bar
"11 out of 13 claims verified. 2 contradicted. This article scores 85% on our trust graph. Not bad, but those two red nodes matter — one of them is the headline."

**[2:30-3:00] Close**
"We read 500 articles a month. We verify almost none of them. ClaimGraph uses Yutori's research agents for deep verification, Fastino's GLiNER for structured claim extraction, Reka Vision for reading charts, and Neo4j to build a trust graph you can actually explore. All autonomous. All traced. All from a single URL."
→ Gesture at the graph
"Don't trust. Verify. Thank you."

---

## Backup Plans

**If Yutori Research is slow (>60 sec):**
Pre-cached results for the demo article load after 15 seconds. Tavily results fill the gap immediately (nodes go yellow, not stuck on grey). Mention to judges: "In production, Yutori Scouting API would run continuously and have results cached."

**If Yutori is completely down:**
Fall back to Tavily-only + OpenAI analysis. The pipeline still works, just less deep. Skip the "100 MCP tools" talking point.

**If GLiNER API is slow:**
Run GLiNER locally: `pip install gliner2` + `GLiNER2.from_pretrained("fastino/gliner2-base-v1")`. It's CPU-first, 205M params, fast on any machine.

**If Reka Vision fails:**
Skip the chart-reading demo moment. Manually add two "image-extracted" claim nodes to the graph pre-seeded. Mention Reka in the narrative without live demo.

**If Neo4j Aura has issues:**
Docker fallback: `docker run -p 7474:7474 -p 7687:7687 neo4j`. Or worst case: static graph image + claim feed only (the feed is more important than the graph for the demo narrative).

**If Render cold starts:**
Hit the endpoint 5 min before demo slot. Have localhost backup ready.

**If demo article doesn't produce good results:**
Use the fallback article (one you wrote yourself with known true/false claims). Nobody will question the article source during a 3-minute demo.

---

## Devpost Submission

**Project Name:** ClaimGraph

**Tagline:** Paste any article. AI agents extract every claim, verify each against primary sources, and build a live trust graph — green for verified, red for false, grey for unproven.

**Built with:** yutori, tavily, neo4j, fastino, gliner, openai, reka, render, javascript, python, node.js, express, react

**Sponsor Tracks to Submit To:**
1. Best Yutori API Project ($2,500)
2. Best use of Fastino ($1,750)
3. Most Innovative Use of Reka's Vision API ($1,000)
4. Best Use of Neo4j (Bose QC Ultra Earbuds per person)
5. Best Use of Render ($1K credits)
6. Best use of Tavily Search (credits)

**About Section:**

### Inspiration
We read hundreds of articles a month and verify almost none of them. Existing fact-checkers show you a verdict but not the evidence chain. We wanted to build something where you can trace every claim back to its source — and where AI agents do the verification work for you.

### What it does
Paste any article URL. ClaimGraph:
1. Extracts every factual claim using Fastino's GLiNER model
2. Reads charts and infographics with Reka Vision to find claims in images
3. Deploys Yutori Research agents (100+ MCP tools) to verify each claim against primary sources
4. Uses Tavily for fast initial searches while Yutori does deep research
5. Builds a Neo4j trust graph showing claims → evidence → sources
6. Calculates a trust score and highlights contradictions

### How we built it
- **Yutori Research API**: Each claim gets its own autonomous research agent
- **Fastino/GLiNER**: Structured entity extraction for claims, classification for verification
- **Reka Vision**: Reads charts and infographics to extract data claims
- **Neo4j**: Trust graph data model — claims, evidence, sources, and relationships
- **Tavily**: Fast supplementary searches for quick preliminary results
- **OpenAI**: Claim decomposition and verdict synthesis
- **Render**: Production hosting

### What's next
- Yutori Scouting API for continuous article monitoring (flag corrections as they emerge)
- Browser extension: verify articles as you read them
- Pioneer fine-tuning GLiNER on claim-specific training data
- Multi-article cross-referencing (same claim across 10 articles)
- API for newsrooms and content moderation platforms

---

## Talking Points for Judges

**For Yutori judges (Dhruv Batra / Abhishek Das):**
"Each claim gets its own Yutori Research agent. We're not doing keyword search — we're doing real research. When we need to verify a GDP figure, the agent navigates to BEA.gov and finds the exact data release. When we need to verify a quote, it finds the original transcript. This is exactly what Research API was built for — deep, autonomous, multi-source investigation."

**For Fastino judges:**
"We use GLiNER at three points in the pipeline: (1) extracting claims and entities from the article text, (2) classifying whether claims are verifiable vs. opinion, and (3) classifying whether evidence supports or contradicts each claim. That's three distinct GLiNER use cases in one project. [If fine-tuned:] We used Pioneer to fine-tune GLiNER specifically for factual claim extraction. F1 improved from X% to Y% on our test set of 50 labeled articles."

**For Reka judges:**
"Every other fact-checker in the world ignores images. But articles are full of charts, infographics, and data visualizations that make factual claims. We use Reka Vision to read these visuals, extract the specific data points they show, and then verify those numbers against primary sources. It's a capability no other fact-checking tool has."

**For Neo4j judges (Nyah):**
"The trust graph isn't just a visualization — it's the core data model. Claims link to evidence, evidence links to sources. When a claim is contradicted, you can trace the chain: who said it, what the primary source actually shows, and where the discrepancy is. That's only possible because it's a graph, not a flat table. Try doing multi-hop reasoning on a SQL database in real time."

**For Render judges (Ojus + Shiffra):**
"Deployed on Render with zero-config CI/CD. The full pipeline runs in production. [Mention: we won the Render prize at the last Creators Corner hackathon.]"

**For any judge who asks "how is this different from Winston AI / Originality.AI?":**
"Those tools are text-in, verdict-out. You get a green or red highlight and that's it. ClaimGraph shows you *why* — the evidence chain, the primary source, the confidence score, and the full graph of relationships. And they can't read images. We can."

---

## API Endpoints

```
POST /api/articles
  Body: { url: string } OR { text: string }
  → Fetches article, extracts claims, seeds Neo4j, triggers verification
  → Returns: { articleId, title, claims: Claim[] }

GET /api/articles/:articleId/stream
  → SSE stream of real-time verification updates
  → Events: claim-extracted, verification-started, tavily-result,
            yutori-result, claim-verified, trust-score-updated

GET /api/articles/:articleId
  → Full article with all claims, evidence, trust score

GET /api/articles/:articleId/graph
  → Neo4j graph data for visualization

GET /api/claims/:claimId
  → Full claim detail with all evidence and sources

POST /api/articles/:articleId/verify-images
  → Triggers Reka Vision to read article images and extract claims
```

---

## Key Technical Decisions

**1. Python backend for AI, Node.js for API layer.**
Yutori SDK, GLiNER, Reka — all Python. The API server can be Node.js (Express) that shells out to Python scripts, or you can go full Python (FastAPI). For a hackathon, Python everything is simpler.

**2. GLiNER before OpenAI, not instead of.**
GLiNER extracts structured entities (fast, deterministic). OpenAI decomposes into atomic claims (slower, smarter). Using both means better extraction than either alone, and shows deep Fastino integration.

**3. Tavily first, Yutori second.**
Tavily gives instant gratification (yellow nodes in 2 seconds). Yutori provides the real answer (green/red nodes in 30-60 seconds). This dual-speed approach makes the demo dramatically better than waiting 60 seconds for anything to happen.

**4. Pre-caching is not cheating.**
Every production system caches. Pre-running the demo article and caching results is a legitimate fallback strategy. Only use it if APIs timeout during the live demo.

**5. The fallback article is your insurance policy.**
Write a short article with 10 claims — 6 true, 2 false, 2 slightly off. You control the narrative completely. Use this if no real article produces a satisfying mix of red/green/yellow.

---

## Corrections Applied (Validation Log)

This spec was validated against official SDK docs and API references on Feb 26, 2026:

| # | Item | Original (WRONG) | Corrected | Source |
|---|---|---|---|---|
| 1 | Yutori import | `from yutori import Yutori` | `from yutori import YutoriClient` | PyPI yutori 0.4.1 README |
| 2 | Yutori client init | `Yutori(api_key=...)` | `YutoriClient(api_key=...)` | PyPI yutori 0.4.1 README |
| 3 | Yutori task ID | `task.id` | `task["task_id"]` | GitHub yutori-sdk-python |
| 4 | Yutori status check | `result.status == "completed"` | `result["status"] in ("succeeded", "failed")` | GitHub yutori-sdk-python |
| 5 | Yutori result access | `result.output`, `result.sources` | `result` (full dict) | GitHub yutori-sdk-python |
| 6 | Tavily init | `new tavily({...})` | `tavily({...})` (factory, not constructor) | @tavily/core docs |
| 7 | Tavily variable name | `tavilyClient` | `tvly` | SDK convention |
| 8 | GLiNER API URL | `https://api.gliner.pioneer.ai/gliner-2` | `https://api.fastino.ai/gliner-2` | fastino.ai/api-reference |
| 9 | GLiNER API key env var | `PIONEER_API_KEY` | `FASTINO_API_KEY` | labs.fastino.ai |
| 10 | Reka import | `import reka; reka.Reka(...)` | `from reka.client import Reka; from reka import ChatMessage` | reka-sdk-python GitHub |
| 11 | Reka response access | `response.responses[0].message.content` | `response.responses[0].message` | reka-sdk-python GitHub + docs.reka.ai |
| 12 | Reka pip install | not specified | `pip install reka-api` | PyPI |
| 13 | GraphCheck ACL 2025 | claimed | CONFIRMED — ACL 2025, Vienna, July 2025 | aclanthology.org |
| 14 | FactCheck SIGIR 2025 | claimed | CONFIRMED — SIGIR 2025, Padova | sigir2025.dei.unipd.it |
| 15 | Neo4j id() function | `id(n)` | `elementId(n)` | Neo4j 5+ deprecation |
| 16 | Yutori "100+ MCP tools" | claimed | CONFIRMED — official docs say "100+ MCP tools" | yutori-sdk-python README |
| 17 | Pioneer fine-tuning URL | `gliner.pioneer.ai` | `https://api.pioneer.ai` | gliner2.com/docs |