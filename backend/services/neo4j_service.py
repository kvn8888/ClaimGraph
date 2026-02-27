"""Neo4j — trust graph storage and queries.

Uses elementId(n) instead of deprecated id(n) for Neo4j 5+.
Schema: Article → Claim → Evidence → Source, Claims → Entities.
"""
import os
from neo4j import AsyncGraphDatabase

_driver = None


def _get_driver():
    global _driver
    if _driver is None:
        uri = os.getenv("NEO4J_URI")
        if not uri:
            return None
        _driver = AsyncGraphDatabase.driver(
            uri,
            auth=(
                os.getenv("NEO4J_USERNAME", "neo4j"),
                os.getenv("NEO4J_PASSWORD", ""),
            ),
        )
    return _driver


def close_driver():
    global _driver
    if _driver:
        import asyncio
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(_driver.close())
        except RuntimeError:
            asyncio.run(_driver.close())
        _driver = None


async def seed_schema():
    """Create indexes and constraints for the graph schema."""
    driver = _get_driver()
    if not driver:
        return
    async with driver.session() as session:
        await session.run("CREATE CONSTRAINT IF NOT EXISTS FOR (a:Article) REQUIRE a.url IS UNIQUE")
        await session.run("CREATE INDEX IF NOT EXISTS FOR (c:Claim) ON (c.id)")
        await session.run("CREATE INDEX IF NOT EXISTS FOR (e:Evidence) ON (e.id)")
        await session.run("CREATE INDEX IF NOT EXISTS FOR (s:Source) ON (s.name)")
        await session.run("CREATE INDEX IF NOT EXISTS FOR (ent:Entity) ON (ent.name)")


async def create_article(url: str, title: str) -> dict | None:
    driver = _get_driver()
    if not driver:
        return None
    async with driver.session() as session:
        result = await session.run(
            """MERGE (a:Article {url: $url})
               SET a.title = $title, a.fetchedAt = datetime(),
                   a.trustScore = 0, a.totalClaims = 0,
                   a.verifiedCount = 0, a.contradictedCount = 0,
                   a.unverifiedCount = 0
               RETURN elementId(a) AS id, a.url AS url, a.title AS title""",
            url=url, title=title,
        )
        record = await result.single()
        return dict(record) if record else None


async def add_claim(article_url: str, claim: dict) -> dict | None:
    driver = _get_driver()
    if not driver:
        return None
    async with driver.session() as session:
        result = await session.run(
            """MATCH (a:Article {url: $articleUrl})
               CREATE (c:Claim {
                 id: $id, text: $text, claimType: $claimType,
                 status: 'pending', confidence: 0,
                 extractedBy: $extractedBy, fromImage: $fromImage,
                 position: $position
               })
               CREATE (a)-[:CONTAINS_CLAIM]->(c)
               SET a.totalClaims = a.totalClaims + 1
               RETURN elementId(c) AS neoId, c.id AS id""",
            articleUrl=article_url,
            id=claim["id"],
            text=claim["text"],
            claimType=claim.get("claimType", "general"),
            extractedBy=claim.get("extractedBy", "openai"),
            fromImage=claim.get("fromImage", False),
            position=claim.get("position", 0),
        )
        record = await result.single()

        # Add entities
        for entity in claim.get("entities", []):
            await session.run(
                """MATCH (c:Claim {id: $claimId})
                   MERGE (e:Entity {name: $name, type: $type})
                   MERGE (c)-[:MENTIONS]->(e)""",
                claimId=claim["id"],
                name=entity.get("name", ""),
                type=entity.get("type", "unknown"),
            )

        return dict(record) if record else None


async def update_claim_status(claim_id: str, status: str, confidence: float,
                               verdict: str) -> None:
    driver = _get_driver()
    if not driver:
        return
    async with driver.session() as session:
        await session.run(
            """MATCH (c:Claim {id: $claimId})
               SET c.status = $status, c.confidence = $confidence, c.verdict = $verdict
               WITH c
               MATCH (a:Article)-[:CONTAINS_CLAIM]->(c)
               SET a.verifiedCount = CASE WHEN $status = 'verified'
                   THEN a.verifiedCount + 1 ELSE a.verifiedCount END,
                   a.contradictedCount = CASE WHEN $status = 'contradicted'
                   THEN a.contradictedCount + 1 ELSE a.contradictedCount END,
                   a.unverifiedCount = CASE WHEN $status = 'unverified'
                   THEN a.unverifiedCount + 1 ELSE a.unverifiedCount END,
                   a.trustScore = toFloat(a.verifiedCount) / toFloat(a.totalClaims)""",
            claimId=claim_id, status=status, confidence=confidence, verdict=verdict,
        )


async def add_evidence(claim_id: str, evidence: dict, supports: bool) -> None:
    driver = _get_driver()
    if not driver:
        return
    rel_type = "SUPPORTED_BY" if supports else "CONTRADICTED_BY"
    async with driver.session() as session:
        await session.run(
            f"""MATCH (c:Claim {{id: $claimId}})
                CREATE (e:Evidence {{
                  id: $evidenceId, snippet: $snippet, url: $url,
                  sourceName: $sourceName, sourceType: $sourceType,
                  foundBy: $foundBy, relevanceScore: $relevanceScore
                }})
                CREATE (c)-[:{rel_type}]->(e)
                MERGE (s:Source {{name: $sourceName}})
                SET s.type = $sourceType, s.domain = $domain
                MERGE (e)-[:FROM_SOURCE]->(s)""",
            claimId=claim_id,
            evidenceId=evidence.get("id", ""),
            snippet=evidence.get("snippet", "")[:500],
            url=evidence.get("url", ""),
            sourceName=evidence.get("sourceName", "Unknown"),
            sourceType=evidence.get("sourceType", "unknown"),
            foundBy=evidence.get("foundBy", "unknown"),
            relevanceScore=evidence.get("relevanceScore", 0.0),
            domain=evidence.get("domain", ""),
        )


async def get_article_graph(article_url: str) -> list[dict]:
    """Fetch the full trust graph for an article."""
    driver = _get_driver()
    if not driver:
        return []
    async with driver.session() as session:
        result = await session.run(
            """MATCH (a:Article {url: $url})-[:CONTAINS_CLAIM]->(c:Claim)
               OPTIONAL MATCH (c)-[r:SUPPORTED_BY|CONTRADICTED_BY]->(e:Evidence)
                         -[:FROM_SOURCE]->(s:Source)
               OPTIONAL MATCH (c)-[:MENTIONS]->(ent:Entity)
               RETURN a {.url, .title, .trustScore, .totalClaims,
                         .verifiedCount, .contradictedCount, .unverifiedCount} AS article,
                      collect(DISTINCT c {.id, .text, .status, .confidence, .claimType,
                                          .verdict, .extractedBy, .fromImage, .position}) AS claims,
                      collect(DISTINCT e {.id, .snippet, .url, .sourceName, .sourceType,
                                          .foundBy}) AS evidence,
                      collect(DISTINCT s {.name, .domain, .type}) AS sources,
                      collect(DISTINCT ent {.name, .type}) AS entities""",
            url=article_url,
        )
        records = [dict(r) async for r in result]
        return records


async def get_trust_summary(article_url: str) -> dict | None:
    """Get trust score summary for an article."""
    driver = _get_driver()
    if not driver:
        return None
    async with driver.session() as session:
        result = await session.run(
            """MATCH (a:Article {url: $url})
               RETURN a.title AS title, a.trustScore AS trustScore,
                      a.totalClaims AS total, a.verifiedCount AS verified,
                      a.contradictedCount AS contradicted,
                      a.unverifiedCount AS unverified""",
            url=article_url,
        )
        record = await result.single()
        return dict(record) if record else None
