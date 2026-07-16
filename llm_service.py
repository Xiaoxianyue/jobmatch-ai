"""Minimal service layer for OpenAI LLM calls."""

import os

from llm_client import get_llm_client


def generate_test_response(message: str) -> str:
    """Send a message to the configured model and return its text response."""
    client = get_llm_client()
    model = os.getenv("LLM_MODEL", "deepseek-chat")

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": message,
                }
            ],
        )
    except Exception as exc:
        raise RuntimeError(
            f"Deepseek API call failed: {exc}"
        ) from exc

    content = response.choices[0].message.content
    if content is None:
        raise RuntimeError("The API response did not contain any text.")

    return content
