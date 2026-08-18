"""Investigation copilot: retrieve -> ground -> generate -> validate.

The retrieval step is injected as `retrieve_fn` rather than hardcoded to
Phase 5's dense-vector `search()` -- Phase 7 replaces it with hybrid
(BM25 + dense + reranked) retrieval without any change to this module's
grounding, prompting, or citation-validation logic, which is what Phase 6
is actually about.

`retrieve_fn` owns relevance-thresholding, not this module. Dense search
and hybrid+reranked search produce scores on different, incomparable
scales (cosine distance vs. an unbounded cross-encoder logit) -- rather
than hardcode one scale's notion of "relevant enough" here, each retrieval
strategy decides for itself and returns an empty list when nothing clears
its bar. The copilot's only contract with `retrieve_fn` is: empty result
means abstain.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from backend.app.rag.citations import CitationCheck, validate_citations
from backend.app.rag.llm_client import LLMClient
from backend.app.rag.prompting import ABSTENTION_PHRASE, SYSTEM_PROMPT, build_user_prompt

RetrieveFn = Callable[[str, int], list[dict]]


@dataclass
class CopilotResponse:
    query: str
    answer: str
    abstained: bool
    retrieved_chunks: list[dict]
    citation_check: CitationCheck


class InvestigationCopilot:
    def __init__(
        self,
        retrieve_fn: RetrieveFn,
        llm_client: LLMClient,
        top_k: int = 5,
    ):
        self.retrieve_fn = retrieve_fn
        self.llm_client = llm_client
        self.top_k = top_k

    def answer(self, query: str) -> CopilotResponse:
        relevant_hits = self.retrieve_fn(query, self.top_k)

        if not relevant_hits:
            return CopilotResponse(
                query=query,
                answer=ABSTENTION_PHRASE,
                abstained=True,
                retrieved_chunks=[],
                citation_check=CitationCheck(cited_ids=[], grounded_ids=[], ungrounded_ids=[]),
            )

        user_prompt = build_user_prompt(query, relevant_hits)
        raw_answer = self.llm_client.generate(SYSTEM_PROMPT, user_prompt)

        retrieved_document_ids = [h["metadata"]["document_id"] for h in relevant_hits]
        citation_check = validate_citations(raw_answer, retrieved_document_ids)

        return CopilotResponse(
            query=query,
            answer=raw_answer,
            abstained=ABSTENTION_PHRASE in raw_answer,
            retrieved_chunks=relevant_hits,
            citation_check=citation_check,
        )
