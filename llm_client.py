"""Shared OpenAI client configuration for future LLM integrations."""

import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

LLM_API_KEY = os.getenv("LLM_API_KEY")

# Keep imports safe in environments where no API key has been configured yet.
client: OpenAI | None = (
    OpenAI(
        api_key=LLM_API_KEY,
        base_url="https://api.deepseek.com",
    )
    if LLM_API_KEY
    else None
)


def get_llm_client() -> OpenAI: # 封装函数，不用每次调用client的时候都要判断
    """Return the configured client or explain how to configure it."""
    if client is None:
        raise RuntimeError(
            "LLM_API_KEY is not configured. Copy .env.example to .env "
            "and replace the placeholder with your DeepSeek API key."
        )

    return client
