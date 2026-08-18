"""LLM client abstraction for the investigation copilot.

An interface (not a direct `anthropic.Anthropic()` call scattered through
`copilot.py`) exists for one concrete reason: `copilot.py`'s grounding and
abstention logic (Phase 6's actual subject) needs to be unit-testable
without a live API key or network access. `FakeLLMClient` returns scripted
responses so citation parsing and abstention behavior can be verified
deterministically; `AnthropicLLMClient` is the real implementation used at
runtime once `ANTHROPIC_API_KEY` is set.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

DEFAULT_MODEL = "claude-opus-5"
DEFAULT_MAX_TOKENS = 2048


class LLMClient(ABC):
    @abstractmethod
    def generate(self, system: str, user: str) -> str: ...


class AnthropicLLMClient(LLMClient):
    """Real Claude client. Requires ANTHROPIC_API_KEY (or another credential
    source the SDK resolves automatically) to be configured at call time."""

    def __init__(self, model: str = DEFAULT_MODEL, max_tokens: int = DEFAULT_MAX_TOKENS, api_key: str | None = None):
        import anthropic

        self.model = model
        self.max_tokens = max_tokens
        self._client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
        self._anthropic = anthropic

    def generate(self, system: str, user: str) -> str:
        try:
            response = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
        except self._anthropic.RateLimitError as e:
            raise RuntimeError(f"Claude API rate limited: {e}") from e
        except self._anthropic.APIStatusError as e:
            raise RuntimeError(f"Claude API error ({e.status_code}): {e.message}") from e
        except self._anthropic.APIConnectionError as e:
            raise RuntimeError(f"Claude API connection error: {e}") from e

        if response.stop_reason == "refusal":
            category = response.stop_details.category if response.stop_details else None
            raise RuntimeError(f"Claude declined to respond (category={category})")

        text_blocks = [block.text for block in response.content if block.type == "text"]
        return "".join(text_blocks)


class FakeLLMClient(LLMClient):
    """Test double: returns a scripted response (or sequence of responses)
    regardless of the prompt, so copilot logic can be tested without a
    network call."""

    def __init__(self, response: str | list[str]):
        self._responses = [response] if isinstance(response, str) else list(response)
        self._call_count = 0
        self.last_system: str | None = None
        self.last_user: str | None = None

    def generate(self, system: str, user: str) -> str:
        self.last_system = system
        self.last_user = user
        response = self._responses[min(self._call_count, len(self._responses) - 1)]
        self._call_count += 1
        return response
