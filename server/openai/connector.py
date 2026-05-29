from __future__ import annotations

import os
from typing import Any

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared for runtime
    def load_dotenv(*_: Any, **__: Any) -> bool:
        return False

try:
    from openai import AsyncOpenAI
except ImportError:  # pragma: no cover - dependency is declared for runtime
    AsyncOpenAI = None  # type: ignore[assignment]


DEFAULT_MODEL = "gpt-4o-mini"
_client: Any | None = None


def _env(primary: str, legacy: str | None = None, default: str | None = None) -> str | None:
    return os.getenv(primary) or (os.getenv(legacy) if legacy else None) or default


def load_settings() -> dict[str, str | None]:
    load_dotenv()
    return {
        "api_key": _env("OPENAI_API_KEY", "api_key"),
        "base_url": _env("OPENAI_BASE_URL", "base_url"),
        "model": _env("OPENAI_MODEL", "model", DEFAULT_MODEL),
    }


def get_model() -> str:
    settings = load_settings()
    return str(settings["model"] or DEFAULT_MODEL)


def get_async_client() -> Any:
    global _client

    if AsyncOpenAI is None:
        raise RuntimeError(
            "openai is not installed. Install the conda environment before starting the agent."
        )

    if _client is None:
        settings = load_settings()
        api_key = settings["api_key"]
        base_url = settings["base_url"]

        if not api_key:
            raise RuntimeError(
                "Missing OPENAI_API_KEY. Copy .env.example to .env and fill in your key."
            )

        kwargs: dict[str, str] = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url

        _client = AsyncOpenAI(**kwargs)

    return _client


async def chat_completion_content(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    temperature: float = 0,
    timeout: float = 60,
) -> str:
    response = await get_async_client().chat.completions.create(
        model=model or get_model(),
        messages=messages,
        temperature=temperature,
        timeout=timeout,
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("LLM returned empty content")

    return content


async def test_loaded() -> str:
    return await chat_completion_content(
        [{"role": "user", "content": "Reply with one short hello."}],
        temperature=0,
    )
