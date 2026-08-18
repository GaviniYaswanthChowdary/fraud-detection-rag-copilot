import pytest

from backend.app.core.config import get_settings
from backend.app.rag.case_generator import generate_case_files
from backend.app.rag.knowledge_base import (
    KnowledgeDocument,
    load_all_documents,
    parse_document,
    validate_knowledge_base,
)

VALID_CASE_MD = """---
document_id: CASE-TEST-0001
type: case
category: card_not_present
risk_level: high
outcome: confirmed_fraud
tags: [test]
---

# Test Case

## Summary

A test transaction occurred.
"""

VALID_POLICY_MD = """---
document_id: SOP-TEST
type: policy
category: investigation_procedure
risk_level: medium
tags: [test]
---

# Test Policy

## Purpose

This is a test policy document.
"""


def test_parse_valid_case_document(tmp_path):
    path = tmp_path / "case.md"
    path.write_text(VALID_CASE_MD, encoding="utf-8")
    doc = parse_document(path)

    assert isinstance(doc, KnowledgeDocument)
    assert doc.document_id == "CASE-TEST-0001"
    assert doc.type == "case"
    assert doc.category == "card_not_present"
    assert doc.outcome == "confirmed_fraud"
    assert doc.tags == ["test"]
    assert "A test transaction occurred." in doc.full_text


def test_parse_valid_policy_document(tmp_path):
    path = tmp_path / "policy.md"
    path.write_text(VALID_POLICY_MD, encoding="utf-8")
    doc = parse_document(path)

    assert doc.type == "policy"
    assert doc.outcome is None


def test_parse_rejects_missing_frontmatter(tmp_path):
    path = tmp_path / "broken.md"
    path.write_text("# No frontmatter here\n\nJust body text.", encoding="utf-8")
    with pytest.raises(ValueError, match="frontmatter"):
        parse_document(path)


def test_parse_rejects_missing_required_field(tmp_path):
    broken = VALID_CASE_MD.replace("risk_level: high\n", "")
    path = tmp_path / "broken.md"
    path.write_text(broken, encoding="utf-8")
    with pytest.raises(ValueError, match="missing required frontmatter fields"):
        parse_document(path)


def test_parse_rejects_invalid_case_category(tmp_path):
    broken = VALID_CASE_MD.replace("category: card_not_present", "category: not_a_real_category")
    path = tmp_path / "broken.md"
    path.write_text(broken, encoding="utf-8")
    with pytest.raises(ValueError, match="invalid case category"):
        parse_document(path)


def test_parse_rejects_invalid_outcome(tmp_path):
    broken = VALID_CASE_MD.replace("outcome: confirmed_fraud", "outcome: definitely_fraud_probably")
    path = tmp_path / "broken.md"
    path.write_text(broken, encoding="utf-8")
    with pytest.raises(ValueError, match="invalid outcome"):
        parse_document(path)


def test_validate_knowledge_base_rejects_duplicate_ids(tmp_path):
    d1 = tmp_path / "a.md"
    d2 = tmp_path / "b.md"
    d1.write_text(VALID_CASE_MD, encoding="utf-8")
    d2.write_text(VALID_CASE_MD, encoding="utf-8")  # same document_id

    docs = [parse_document(d1), parse_document(d2)]
    with pytest.raises(ValueError, match="Duplicate document_id"):
        validate_knowledge_base(docs)


def test_validate_knowledge_base_rejects_too_few_cases():
    case_doc = KnowledgeDocument(
        document_id="CASE-TEST-0001",
        type="case",
        category="card_not_present",
        risk_level="high",
        tags=["test"],
        metadata={"outcome": "confirmed_fraud"},
        body="body",
        source_path=None,
    )
    with pytest.raises(ValueError, match="at least 50 case documents"):
        validate_knowledge_base([case_doc])


def test_real_hand_written_policies_are_schema_valid():
    """Regression test: catches frontmatter typos in the hand-written SOP files."""
    settings = get_settings()
    policy_paths = sorted(settings.kb_policies_dir.glob("*.md"))
    assert len(policy_paths) >= 8, "expected at least 8 hand-written SOP documents"

    docs = [parse_document(p) for p in policy_paths]
    ids = [d.document_id for d in docs]
    assert len(ids) == len(set(ids)), "duplicate SOP document_id found"
    for doc in docs:
        assert doc.type == "policy"


def test_full_generated_and_real_knowledge_base_validates(tmp_path):
    """End-to-end: generate cases into a temp dir, load alongside the real
    hand-written policies, and confirm the combined KB satisfies the schema
    and minimum-coverage requirements."""
    settings = get_settings()
    generate_case_files(tmp_path, seed=settings.random_seed)

    documents = load_all_documents(tmp_path, settings.kb_policies_dir)
    summary = validate_knowledge_base(documents)

    assert summary["n_cases"] >= 50
    assert summary["n_policies"] >= 8
    assert sum(summary["case_category_counts"].values()) == summary["n_cases"]
