"""Small, explicit wrapper for Claude Messages API calls.

Only call this module after the user explicitly requests an AI feature.
Do not log API keys or raw provider exception bodies.
"""
import os
import anthropic


class ClaudeConfigurationError(RuntimeError):
    """Safe, user-displayable configuration or API error."""


def generate_claude_text(
    prompt: str,
    api_key: str | None = None,
    system_prompt: str | None = None,
    model: str | None = None,
) -> str:
    key = api_key or os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise ClaudeConfigurationError(
            "Claude is not configured. Add ANTHROPIC_API_KEY under Streamlit app Settings → Secrets."
        )

    selected_model = model or os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
    client = anthropic.Anthropic(api_key=key, timeout=60.0)
    try:
        response = client.messages.create(
            model=selected_model,
            max_tokens=3500,
            system=system_prompt or "You are a careful performance marketing assistant. Do not invent data.",
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.APIError as exc:
        raise ClaudeConfigurationError(
            "Claude API request failed. Check that the API key is valid, API billing is enabled, the model is available to your account, and usage limits have not been reached."
        ) from exc

    text_blocks = [block.text for block in response.content if getattr(block, "type", None) == "text"]
    answer = "\n".join(text_blocks).strip()
    if not answer:
        raise ClaudeConfigurationError("Claude returned no text. Try again or check the selected model.")
    return answer
