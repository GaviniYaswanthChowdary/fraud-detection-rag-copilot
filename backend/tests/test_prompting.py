from backend.app.rag.prompting import ABSTENTION_PHRASE, SYSTEM_PROMPT, build_user_prompt


def test_system_prompt_encodes_sop_009_requirements():
    assert "citation" in SYSTEM_PROMPT.lower()
    assert ABSTENTION_PHRASE in SYSTEM_PROMPT
    assert "never assert" in SYSTEM_PROMPT.lower() or "must never" in SYSTEM_PROMPT.lower()


def test_build_user_prompt_includes_query():
    prompt = build_user_prompt("what is the SLA for tier 1 alerts", [])
    assert "what is the SLA for tier 1 alerts" in prompt


def test_build_user_prompt_with_no_chunks_notes_empty_context():
    prompt = build_user_prompt("some question", [])
    assert "No relevant documents" in prompt


def test_build_user_prompt_includes_document_id_tags_and_text():
    chunks = [
        {"chunk_id": "SOP-001::chunk_0", "text": "Purpose: this is the purpose section.", "metadata": {"document_id": "SOP-001"}, "distance": 0.1},
        {"chunk_id": "CASE-2026-0001::chunk_2", "text": "Resolution: card blocked.", "metadata": {"document_id": "CASE-2026-0001"}, "distance": 0.2},
    ]
    prompt = build_user_prompt("query", chunks)
    assert "[SOP-001]" in prompt
    assert "Purpose: this is the purpose section." in prompt
    assert "[CASE-2026-0001]" in prompt
    assert "Resolution: card blocked." in prompt
