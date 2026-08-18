import pytest

from backend.app.rag.case_generator import CATEGORY_COUNTS, generate_case_files
from backend.app.rag.knowledge_base import parse_document


@pytest.fixture
def generated_cases(tmp_path):
    paths = generate_case_files(tmp_path, seed=7)
    return paths


def test_generates_expected_total_count(generated_cases):
    assert len(generated_cases) == sum(CATEGORY_COUNTS.values())
    assert len(generated_cases) >= 50


def test_all_generated_files_parse_successfully(generated_cases):
    for path in generated_cases:
        doc = parse_document(path)
        assert doc.document_id
        assert doc.type == "case"


def test_document_ids_are_unique(generated_cases):
    docs = [parse_document(p) for p in generated_cases]
    ids = [d.document_id for d in docs]
    assert len(ids) == len(set(ids))


def test_category_counts_match_spec(generated_cases):
    docs = [parse_document(p) for p in generated_cases]
    counts = {}
    for d in docs:
        counts[d.category] = counts.get(d.category, 0) + 1
    assert counts == CATEGORY_COUNTS


def test_deterministic_with_same_seed(tmp_path):
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    paths1 = generate_case_files(out1, seed=99)
    paths2 = generate_case_files(out2, seed=99)

    contents1 = [p.read_text(encoding="utf-8") for p in sorted(paths1)]
    contents2 = [p.read_text(encoding="utf-8") for p in sorted(paths2)]
    assert contents1 == contents2


def test_different_seeds_produce_different_narratives(tmp_path):
    out1 = tmp_path / "run1"
    out2 = tmp_path / "run2"
    paths1 = sorted(generate_case_files(out1, seed=1))
    paths2 = sorted(generate_case_files(out2, seed=2))

    contents1 = [p.read_text(encoding="utf-8") for p in paths1]
    contents2 = [p.read_text(encoding="utf-8") for p in paths2]
    assert contents1 != contents2


def test_no_placeholder_text_in_generated_cases(generated_cases):
    for path in generated_cases:
        text = path.read_text(encoding="utf-8")
        assert "TODO" not in text
        assert "{{" not in text and "}}" not in text


def test_generated_case_has_all_expected_sections(generated_cases):
    text = generated_cases[0].read_text(encoding="utf-8")
    for heading in ["## Summary", "## Transaction Details", "## Investigation Notes", "## Resolution", "## Outcome"]:
        assert heading in text


def test_outcome_field_matches_frontmatter_and_body(generated_cases):
    for path in generated_cases[:10]:
        doc = parse_document(path)
        assert doc.outcome.replace("_", " ").title() in doc.body
