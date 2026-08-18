"""GET /similar-cases -- retrieve similar precedent cases for a free-text
transaction description, via Phase 7's hybrid retriever filtered to
`type=case` (excluding SOP/policy documents)."""

from __future__ import annotations

from fastapi import APIRouter, Query

from backend.app.api import deps
from backend.app.api.schemas import SimilarCase, SimilarCasesOut

router = APIRouter(tags=["cases"])


@router.get("/similar-cases", response_model=SimilarCasesOut)
def similar_cases(
    query: str = Query(..., min_length=1),
    top_k: int = Query(default=5, ge=1, le=20),
) -> SimilarCasesOut:
    retriever = deps.get_hybrid_retriever()
    hits = retriever.retrieve(query, top_k=top_k, where={"type": "case"})

    results = [
        SimilarCase(
            document_id=h["metadata"]["document_id"],
            category=h["metadata"]["category"],
            risk_level=h["metadata"]["risk_level"],
            outcome=h["metadata"]["outcome"] or None,
            rerank_score=h["rerank_score"],
            snippet=h["text"][:280],
        )
        for h in hits
    ]
    return SimilarCasesOut(query=query, results=results)
