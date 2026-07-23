"""FastMCP server instance and client lifecycle management."""

from __future__ import annotations

from os import environ

from fastmcp import FastMCP

from perplexity_webui_scraper import Perplexity
from perplexity_webui_scraper.cli.commands._token_store import load_token
from perplexity_webui_scraper.config.client import ClientConfig
from perplexity_webui_scraper.mcp.tools import register_all_tools


mcp: FastMCP = FastMCP(name="perplexity-webui-scraper")  # type: ignore[type-arg]

_client: Perplexity | None = None
_last_token: str | None = None


def _resolve_token() -> str:
    """Resolve session token: CLI store first, then environment variable.

    Returns:
        Non-empty session token string.

    Raises:
        RuntimeError: If neither the CLI store nor the env var has a token.
    """
    token = load_token() or environ.get("PERPLEXITY_SESSION_TOKEN", "") or ""
    if not token:
        raise RuntimeError(
            "No Perplexity session token available. "
            "Save one with `perplexity-webui-scraper token set`, "
            "or set the PERPLEXITY_SESSION_TOKEN environment variable."
        )
    return token


def _get_client() -> Perplexity:
    """Return the Perplexity client, recreating it when the token changes.

    Token resolution order:
    1. CLI store via :func:`load_token`
    2. ``PERPLEXITY_SESSION_TOKEN`` environment variable

    Returns:
        Active :class:`~perplexity_webui_scraper.Perplexity` instance.

    Raises:
        RuntimeError: If no token is available from either source.
    """
    global _client, _last_token  # noqa: PLW0603

    token = _resolve_token()

    if _client is None or token != _last_token:
        _client = Perplexity(token, config=ClientConfig())
        _last_token = token

    return _client


register_all_tools(mcp, _get_client)


def run_server() -> None:
    """Start the MCP server (blocking).  Call from ``__main__`` only."""
    mcp.run()


def main() -> None:
    """Console script entry point."""
    run_server()
