"""Pydantic models for ClaimGraph."""
from __future__ import annotations
from pydantic import BaseModel
from typing import Optional


class ArticleInput(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None


class ClaimOut(BaseModel):
    id: str
    text: str
    claimType: str
    status: str  # pending, verified, contradicted, unverified
    confidence: float = 0.0
    verdict: Optional[str] = None
    extractedBy: str = "openai"
    fromImage: bool = False
    position: int = 0


class EvidenceOut(BaseModel):
    id: str
    snippet: str
    url: str
    sourceName: str
    sourceType: str  # government, academic, news, company, community
    foundBy: str  # yutori, tavily
    relevanceScore: float = 0.0
    supports: bool = True


class VerificationResult(BaseModel):
    status: str
    confidence: float
    verdict: str
    primarySource: Optional[dict] = None
    nuance: Optional[str] = None
    evidence: list[EvidenceOut] = []


class ArticleOut(BaseModel):
    articleId: str
    title: str
    url: Optional[str] = None
    trustScore: float = 0.0
    totalClaims: int = 0
    claims: list[ClaimOut] = []
