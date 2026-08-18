"""Loading and schema validation for the FinGuard AI knowledge base.

Documents (fraud investigation cases and bank SOP/policy documents) are
stored as Markdown files with a YAML frontmatter block, the same format
used by static site generators -- human-editable in any text editor, diffs
cleanly in git, and trivially parseable without a database.

Metadata is split across two layers on purpose:
- **Document-level** (this module): `document_id`, `type`, `category`,
  `risk_level`, and (for cases) `outcome` -- fixed facts about the whole
  document, set once when it's written.
- **Chunk-level** (`section`, added in Phase 5's chunker): which part of
  the document a given chunk came from. A single case document has a
  `## Resolution` section and an `## Investigation Notes` section that
  should carry different `section` metadata once split into retrieval
  chunks -- that's a property of a chunk, not of the document, so it does
  not belong here.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

FRONTMATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)

REQUIRED_FIELDS_BY_TYPE = {
    "case": {"document_id", "type", "category", "risk_level", "outcome", "tags"},
    "policy": {"document_id", "type", "category", "risk_level", "tags"},
}

VALID_CASE_CATEGORIES = {
    "card_not_present",
    "account_takeover",
    "velocity_burst",
    "travel_fraud",
    "travel_false_positive",
}

VALID_RISK_LEVELS = {"low", "medium", "high", "critical"}

VALID_OUTCOMES = {
    "confirmed_fraud",
    "false_positive",
    "fraud_prevented",
    "chargeback_approved",
    "chargeback_denied",
    "under_investigation",
}


@dataclass
class KnowledgeDocument:
    document_id: str
    type: str
    category: str
    risk_level: str
    tags: list[str]
    metadata: dict
    body: str
    source_path: Path

    @property
    def outcome(self) -> str | None:
        return self.metadata.get("outcome")

    @property
    def full_text(self) -> str:
        """Text a retrieval pipeline would index: title/body only, no raw YAML."""
        return self.body.strip()


def parse_document(path: Path) -> KnowledgeDocument:
    """Parse one Markdown-with-YAML-frontmatter knowledge base document."""
    raw = path.read_text(encoding="utf-8")
    match = FRONTMATTER_PATTERN.match(raw)
    if not match:
        raise ValueError(f"{path}: missing YAML frontmatter (expected leading '---' block)")

    frontmatter_raw, body = match.groups()
    metadata = yaml.safe_load(frontmatter_raw) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"{path}: frontmatter did not parse to a mapping")

    _validate_schema(metadata, path)

    return KnowledgeDocument(
        document_id=metadata["document_id"],
        type=metadata["type"],
        category=metadata["category"],
        risk_level=metadata["risk_level"],
        tags=list(metadata.get("tags", [])),
        metadata=metadata,
        body=body,
        source_path=path,
    )


def _validate_schema(metadata: dict, path: Path) -> None:
    doc_type = metadata.get("type")
    if doc_type not in REQUIRED_FIELDS_BY_TYPE:
        raise ValueError(f"{path}: unknown document type {doc_type!r}, expected one of {set(REQUIRED_FIELDS_BY_TYPE)}")

    required = REQUIRED_FIELDS_BY_TYPE[doc_type]
    missing = required - set(metadata)
    if missing:
        raise ValueError(f"{path}: missing required frontmatter fields {sorted(missing)}")

    if metadata["risk_level"] not in VALID_RISK_LEVELS:
        raise ValueError(f"{path}: invalid risk_level {metadata['risk_level']!r}")

    if doc_type == "case":
        if metadata["category"] not in VALID_CASE_CATEGORIES:
            raise ValueError(f"{path}: invalid case category {metadata['category']!r}")
        if metadata["outcome"] not in VALID_OUTCOMES:
            raise ValueError(f"{path}: invalid outcome {metadata['outcome']!r}")


def load_all_documents(cases_dir: Path, policies_dir: Path) -> list[KnowledgeDocument]:
    """Parse every .md file under both knowledge base directories."""
    paths = sorted(cases_dir.glob("*.md")) + sorted(policies_dir.glob("*.md"))
    return [parse_document(p) for p in paths]


def validate_knowledge_base(documents: list[KnowledgeDocument]) -> dict:
    """Cross-document checks: uniqueness, minimum coverage.

    Returns a summary dict (also used by scripts/build_knowledge_base.py to
    print/persist a report); raises if a hard invariant is violated.
    """
    ids = [d.document_id for d in documents]
    duplicates = {i for i in ids if ids.count(i) > 1}
    if duplicates:
        raise ValueError(f"Duplicate document_id values found: {duplicates}")

    cases = [d for d in documents if d.type == "case"]
    policies = [d for d in documents if d.type == "policy"]

    if len(cases) < 50:
        raise ValueError(f"Expected at least 50 case documents, found {len(cases)}")
    if len(policies) < 8:
        raise ValueError(f"Expected at least 8 policy documents, found {len(policies)}")

    category_counts: dict[str, int] = {}
    outcome_counts: dict[str, int] = {}
    risk_counts: dict[str, int] = {}
    for doc in cases:
        category_counts[doc.category] = category_counts.get(doc.category, 0) + 1
        outcome_counts[doc.outcome] = outcome_counts.get(doc.outcome, 0) + 1
        risk_counts[doc.risk_level] = risk_counts.get(doc.risk_level, 0) + 1

    return {
        "n_documents": len(documents),
        "n_cases": len(cases),
        "n_policies": len(policies),
        "case_category_counts": category_counts,
        "case_outcome_counts": outcome_counts,
        "case_risk_level_counts": risk_counts,
        "policy_ids": sorted(d.document_id for d in policies),
    }
