"""POST /rag/query -- the grounded investigation copilot (Phase 6 logic,
Phase 7 retrieval), with every query/answer/citation logged to the DB."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api import deps
from backend.app.api.schemas import CopilotQueryIn, CopilotQueryOut
from backend.app.db import repositories as repo
from backend.app.db.session import get_db
from backend.app.rag.copilot import InvestigationCopilot

router = APIRouter(tags=["copilot"])


@router.post("/rag/query", response_model=CopilotQueryOut)
def query_copilot(payload: CopilotQueryIn, db: Session = Depends(get_db)) -> CopilotQueryOut:
    try:
        llm_client = deps.get_llm_client()
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e

    retriever = deps.get_hybrid_retriever()
    copilot = InvestigationCopilot(
        retrieve_fn=lambda q, k: retriever.retrieve(q, top_k=k),
        llm_client=llm_client,
        top_k=payload.top_k,
    )
    result = copilot.answer(payload.query)

    repo.log_rag_query(
        db,
        query=result.query,
        answer=result.answer,
        abstained=result.abstained,
        cited_documents=result.citation_check.cited_ids,
        ungrounded_documents=result.citation_check.ungrounded_ids,
        investigation_id=payload.investigation_id,
    )
    db.commit()

    return CopilotQueryOut(
        query=result.query,
        answer=result.answer,
        abstained=result.abstained,
        retrieved_documents=[h["metadata"]["document_id"] for h in result.retrieved_chunks],
        cited_documents=result.citation_check.cited_ids,
        ungrounded_documents=result.citation_check.ungrounded_ids,
    )
