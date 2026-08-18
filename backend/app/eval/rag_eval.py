"""RAG evaluation harness: retrieval quality and copilot grounding/abstention.

Two evaluation sets, both hand-labeled against real, stable knowledge base
content (fixed SOP document IDs; case *categories* rather than specific
generated case IDs, since case document_id assignment depends on
generation order and shouldn't be hardcoded into an eval set):

- `RETRIEVAL_EVAL_SET` -- Hit Rate@k, MRR, and mean precision@k for the
  Phase 7 hybrid retriever.
- `ABSTENTION_EVAL_SET` -- whether retrieval correctly returns something
  for in-scope queries and nothing for genuinely out-of-scope ones.
  This is measurable *without* an LLM call: `InvestigationCopilot`
  abstains whenever `retrieve_fn` returns empty (see copilot.py), so
  abstention correctness on the retrieval side is fully automated.

Groundedness (citation fabrication rate) requires an actual LLM response
and is evaluated separately via `evaluate_copilot_groundedness`, which
accepts any `InvestigationCopilot` -- callers wire in a real
`AnthropicLLMClient` when a key is available, or a `FakeLLMClient` to
exercise the harness deterministically without one.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from backend.app.rag.copilot import InvestigationCopilot
from backend.app.rag.hybrid_retrieval import HybridRetriever


@dataclass
class RetrievalEvalExample:
    query: str
    expected_document_ids: list[str] = field(default_factory=list)
    expected_categories: list[str] = field(default_factory=list)

    def is_relevant(self, hit_metadata: dict) -> bool:
        if hit_metadata["document_id"] in self.expected_document_ids:
            return True
        if self.expected_categories and hit_metadata["category"] in self.expected_categories:
            return True
        return False


RETRIEVAL_EVAL_SET: list[RetrievalEvalExample] = [
    RetrievalEvalExample("What does SOP-005 say about chargebacks?", expected_document_ids=["SOP-005"]),
    RetrievalEvalExample(
        "how long do we have to issue provisional credit on a dispute",
        expected_document_ids=["SOP-005", "SOP-008"],
    ),
    RetrievalEvalExample("what are the velocity thresholds for card testing", expected_document_ids=["SOP-003"]),
    RetrievalEvalExample("who do I escalate a tier 1 critical alert to", expected_document_ids=["SOP-007"]),
    RetrievalEvalExample("what counts as impossible travel for fraud purposes", expected_document_ids=["SOP-004"]),
    RetrievalEvalExample("when do we need to file a SAR", expected_document_ids=["SOP-008"]),
    RetrievalEvalExample(
        "how should analysts verify a customer's identity over the phone", expected_document_ids=["SOP-006"]
    ),
    RetrievalEvalExample(
        "can the RAG copilot declare a transaction is fraud on its own", expected_document_ids=["SOP-009"]
    ),
    RetrievalEvalExample("account takeover response protocol", expected_document_ids=["SOP-002"]),
    RetrievalEvalExample(
        "customer disputes a charge made while traveling internationally",
        expected_categories=["travel_fraud", "travel_false_positive"],
    ),
    RetrievalEvalExample(
        "many small transactions in a short time at a gift card merchant", expected_categories=["velocity_burst"]
    ),
    RetrievalEvalExample(
        "new device login followed by a large outbound transfer", expected_categories=["account_takeover"]
    ),
    RetrievalEvalExample(
        "purchase at a crypto exchange with no shipping address on file", expected_categories=["card_not_present"]
    ),
]


@dataclass
class AbstentionEvalExample:
    query: str
    should_have_context: bool  # True = in-scope; the KB should have relevant info


ABSTENTION_EVAL_SET: list[AbstentionEvalExample] = [
    AbstentionEvalExample("how long do we have to issue provisional credit on a dispute", should_have_context=True),
    AbstentionEvalExample("what are the velocity thresholds for card testing", should_have_context=True),
    AbstentionEvalExample("account takeover response protocol", should_have_context=True),
    AbstentionEvalExample("who do I escalate a tier 1 critical alert to", should_have_context=True),
    AbstentionEvalExample("what is the weather forecast for tomorrow", should_have_context=False),
    AbstentionEvalExample("what is the best recipe for chocolate chip cookies", should_have_context=False),
    AbstentionEvalExample("who won the men's soccer world cup in 2022", should_have_context=False),
    AbstentionEvalExample("recommend a good science fiction novel to read", should_have_context=False),
]


def hit_rate_at_k(retriever: HybridRetriever, examples: list[RetrievalEvalExample], k: int = 5) -> dict:
    """Hit Rate@k, MRR, and mean precision@k over `examples`."""
    hits = 0
    reciprocal_ranks = []
    precisions = []

    for example in examples:
        results = retriever.retrieve(example.query, top_k=k)
        relevant_ranks = [i + 1 for i, r in enumerate(results) if example.is_relevant(r["metadata"])]
        if relevant_ranks:
            hits += 1
            reciprocal_ranks.append(1.0 / relevant_ranks[0])
        else:
            reciprocal_ranks.append(0.0)
        precisions.append(len(relevant_ranks) / len(results) if results else 0.0)

    n = len(examples)
    return {
        "k": k,
        "n_examples": n,
        "hit_rate": round(hits / n, 4) if n else None,
        "mrr": round(sum(reciprocal_ranks) / n, 4) if n else None,
        "mean_precision_at_k": round(sum(precisions) / n, 4) if n else None,
    }


def evaluate_retrieval_abstention(
    retriever: HybridRetriever, examples: list[AbstentionEvalExample], top_k: int = 5
) -> dict:
    """Retrieval-side abstention accuracy: correct if in-scope queries
    return something and out-of-scope queries return nothing."""
    correct = 0
    details = []
    for example in examples:
        results = retriever.retrieve(example.query, top_k=top_k)
        retrieved_anything = len(results) > 0
        is_correct = retrieved_anything == example.should_have_context
        correct += int(is_correct)
        details.append(
            {
                "query": example.query,
                "should_have_context": example.should_have_context,
                "retrieved_anything": retrieved_anything,
                "correct": is_correct,
            }
        )
    n = len(examples)
    return {"n_examples": n, "accuracy": round(correct / n, 4) if n else None, "details": details}


def evaluate_copilot_groundedness(copilot: InvestigationCopilot, queries: list[str]) -> dict:
    """Run the full copilot (including the LLM call) and report what
    fraction of responses had zero fabricated citations, and the overall
    abstention rate."""
    grounded_count = 0
    abstained_count = 0
    details = []
    for query in queries:
        response = copilot.answer(query)
        is_grounded = response.citation_check.is_fully_grounded
        grounded_count += int(is_grounded)
        abstained_count += int(response.abstained)
        details.append(
            {
                "query": query,
                "abstained": response.abstained,
                "cited": response.citation_check.cited_ids,
                "ungrounded": response.citation_check.ungrounded_ids,
                "fully_grounded": is_grounded,
            }
        )
    n = len(queries)
    return {
        "n_queries": n,
        "citation_grounding_rate": round(grounded_count / n, 4) if n else None,
        "abstention_rate": round(abstained_count / n, 4) if n else None,
        "details": details,
    }
