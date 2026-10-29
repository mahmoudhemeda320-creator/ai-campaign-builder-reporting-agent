import pytest

from claude_client import ClaudeConfigurationError, generate_claude_text


def test_claude_requires_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(ClaudeConfigurationError, match="ANTHROPIC_API_KEY"):
        generate_claude_text("test prompt", api_key=None)
