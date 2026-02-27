"""Graph data routes for visualization."""
from fastapi import APIRouter
from services import neo4j_service

router = APIRouter()


@router.get("/graph/{article_url:path}")
async def get_graph(article_url: str):
    """Get full Neo4j trust graph data for visualization."""
    data = await neo4j_service.get_article_graph(article_url)
    return {"graph": data}


@router.get("/trust-summary/{article_url:path}")
async def get_trust_summary(article_url: str):
    """Get trust score summary."""
    summary = await neo4j_service.get_trust_summary(article_url)
    return summary or {"error": "Article not found"}
