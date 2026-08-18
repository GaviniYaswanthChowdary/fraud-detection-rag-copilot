"""CLI: generate the synthetic case documents, then validate the full
knowledge base (generated cases + hand-written policies) against the
schema in backend/app/rag/knowledge_base.py.

Usage
-----
    python scripts/build_knowledge_base.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging, get_logger
from backend.app.rag.case_generator import generate_case_files
from backend.app.rag.knowledge_base import load_all_documents, validate_knowledge_base

logger = get_logger(__name__)


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)

    cases_dir = settings.kb_cases_dir
    policies_dir = settings.kb_policies_dir

    logger.info("Generating synthetic case documents -> %s", cases_dir)
    written = generate_case_files(cases_dir, seed=settings.random_seed)
    logger.info("Wrote %d case documents", len(written))

    logger.info("Loading and validating full knowledge base")
    documents = load_all_documents(cases_dir, policies_dir)
    summary = validate_knowledge_base(documents)

    print("\nKnowledge base summary")
    print("-" * 40)
    print(f"  total documents : {summary['n_documents']}")
    print(f"  cases           : {summary['n_cases']}")
    print(f"  policies        : {summary['n_policies']}")

    print("\n  case category counts:")
    for category, count in sorted(summary["case_category_counts"].items()):
        print(f"    {category:<24s} {count}")

    print("\n  case outcome counts:")
    for outcome, count in sorted(summary["case_outcome_counts"].items()):
        print(f"    {outcome:<24s} {count}")

    print("\n  case risk level counts:")
    for risk, count in sorted(summary["case_risk_level_counts"].items()):
        print(f"    {risk:<24s} {count}")

    print("\n  policies:")
    for policy_id in summary["policy_ids"]:
        print(f"    {policy_id}")

    index_path = settings.kb_index_path
    index = {
        "documents": [
            {
                "document_id": d.document_id,
                "type": d.type,
                "category": d.category,
                "risk_level": d.risk_level,
                "outcome": d.outcome,
                "tags": d.tags,
                "source_path": str(d.source_path.relative_to(settings.data_dir.parent)),
            }
            for d in documents
        ],
        "summary": summary,
    }
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)
    logger.info("Wrote knowledge base index -> %s", index_path)


if __name__ == "__main__":
    main()
