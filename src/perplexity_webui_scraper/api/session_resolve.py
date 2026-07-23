"""Resolve API keys to a stored Perplexity session token."""

from __future__ import annotations

import os

from fastapi import HTTPException

from perplexity_webui_scraper.cli.commands._token_store import load_token

_DEFAULT_API_KEYS = "123456"


def get_api_keys() -> set[str]:
    """Return API keys from ``API_KEYS`` env (CSV), default ``123456``."""
    raw = os.environ.get("API_KEYS", _DEFAULT_API_KEYS)
    return {part.strip() for part in raw.split(",") if part.strip()}


def resolve_session_token(bearer: str) -> str:
    """Map an API key to the stored session token, or pass through a session JWT.

    Resolution order:
    1. If *bearer* is listed in ``API_KEYS``, return the token from ``load_token()``.
    2. If *bearer* looks like a session JWT (``eyJ`` prefix), return it unchanged.
    3. Otherwise reject as an invalid gateway key.

    Raises:
        HTTPException: 401 if the API key has no stored token, or the bearer is
            neither a configured API key nor a session-like JWT.
    """
    if bearer in get_api_keys():
        token = load_token()
        if token is None:
            raise HTTPException(
                status_code=401,
                detail="No session token configured. Run `perplexity-webui-scraper token set`.",
            )
        return token
    if bearer.startswith("eyJ"):
        return bearer
    raise HTTPException(
        status_code=401,
        detail="Invalid API key. Not in API_KEYS and not a session token.",
    )
