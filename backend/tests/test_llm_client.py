import anthropic
import httpx
import pytest

from backend.app.rag.llm_client import AnthropicLLMClient, FakeLLMClient


def test_fake_llm_client_returns_scripted_response():
    client = FakeLLMClient("hello world")
    result = client.generate("system prompt", "user prompt")
    assert result == "hello world"
    assert client.last_system == "system prompt"
    assert client.last_user == "user prompt"


def test_fake_llm_client_cycles_through_scripted_responses():
    client = FakeLLMClient(["first", "second"])
    assert client.generate("s", "u") == "first"
    assert client.generate("s", "u") == "second"
    assert client.generate("s", "u") == "second"  # stays on the last scripted response


def _fake_request() -> httpx.Request:
    return httpx.Request("POST", "https://api.anthropic.com/v1/messages")


def _fake_response(status_code: int) -> httpx.Response:
    return httpx.Response(status_code=status_code, request=_fake_request())


def test_anthropic_client_wraps_rate_limit_error(monkeypatch):
    client = AnthropicLLMClient(api_key="test-key")

    def raise_rate_limit(*args, **kwargs):
        raise anthropic.RateLimitError("rate limited", response=_fake_response(429), body=None)

    monkeypatch.setattr(client._client.messages, "create", raise_rate_limit)

    with pytest.raises(RuntimeError, match="rate limited"):
        client.generate("system", "user")


def test_anthropic_client_wraps_api_status_error(monkeypatch):
    client = AnthropicLLMClient(api_key="test-key")

    def raise_status_error(*args, **kwargs):
        raise anthropic.APIStatusError("server error", response=_fake_response(500), body=None)

    monkeypatch.setattr(client._client.messages, "create", raise_status_error)

    with pytest.raises(RuntimeError, match="Claude API error"):
        client.generate("system", "user")


def test_anthropic_client_wraps_connection_error(monkeypatch):
    client = AnthropicLLMClient(api_key="test-key")

    def raise_connection_error(*args, **kwargs):
        raise anthropic.APIConnectionError(request=_fake_request())

    monkeypatch.setattr(client._client.messages, "create", raise_connection_error)

    with pytest.raises(RuntimeError, match="connection error"):
        client.generate("system", "user")


class _FakeTextBlock:
    def __init__(self, text: str):
        self.type = "text"
        self.text = text


class _FakeMessage:
    def __init__(self, text: str, stop_reason: str = "end_turn", stop_details=None):
        self.content = [_FakeTextBlock(text)]
        self.stop_reason = stop_reason
        self.stop_details = stop_details


def test_anthropic_client_extracts_text_from_response(monkeypatch):
    client = AnthropicLLMClient(api_key="test-key")
    monkeypatch.setattr(client._client.messages, "create", lambda **kwargs: _FakeMessage("the answer [SOP-001]"))

    result = client.generate("system", "user")
    assert result == "the answer [SOP-001]"


def test_anthropic_client_raises_on_refusal(monkeypatch):
    client = AnthropicLLMClient(api_key="test-key")

    class _StopDetails:
        category = "cyber"

    monkeypatch.setattr(
        client._client.messages,
        "create",
        lambda **kwargs: _FakeMessage("", stop_reason="refusal", stop_details=_StopDetails()),
    )

    with pytest.raises(RuntimeError, match="declined"):
        client.generate("system", "user")
