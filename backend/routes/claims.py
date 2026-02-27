"""Claim detail routes."""
from fastapi import APIRouter

router = APIRouter()


@router.get("/claims/{claim_id}")
async def get_claim(claim_id: str):
    """Get full claim detail with evidence and sources."""
    from services.neo4j_service import _get_driver

    driver = _get_driver()
    if not driver:
        return {"claimId": claim_id, "error": "Neo4j not configured"}

    async with driver.session() as session:
        result = await session.run(
            """MATCH (c:Claim {id: $claimId})
               OPTIONAL MATCH (c)-[r:SUPPORTED_BY|CONTRADICTED_BY]->(e:Evidence)
                         -[:FROM_SOURCE]->(s:Source)
               OPTIONAL MATCH (c)-[:MENTIONS]->(ent:Entity)
               RETURN c {.id, .text, .claimType, .status, .confidence,
                         .verdict, .extractedBy, .fromImage, .position} AS claim,
                      collect(DISTINCT e {.id, .snippet, .url, .sourceName,
                                          .sourceType, .foundBy,
                                          .relevanceScore,
                                          relationship: type(r)}) AS evidence,
                      collect(DISTINCT s {.name, .domain, .type}) AS sources,
                      collect(DISTINCT ent {.name, .type}) AS entities""",
            claimId=claim_id,
        )
        record = await result.single()
        if not record:
            return {"error": "Claim not found"}
        return dict(record)
