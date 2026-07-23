"""token set CLI command — save a Perplexity session token locally."""

from __future__ import annotations

import sys

from rich.console import Console
from rich.prompt import Prompt
from typer import Exit

from perplexity_webui_scraper.cli.commands._token_store import save_token


def _fingerprint(token: str) -> str:
    """Return a non-reversible summary: length, first 8, last 6 chars."""
    length = len(token)
    prefix = token[:8] if length >= 8 else token
    suffix = token[-6:] if length >= 6 else token
    return f"len={length} prefix={prefix!r} suffix={suffix!r}"


def _read_token(explicit: str | None) -> str:
    """Resolve token from argv, stdin (non-tty), or interactive prompt."""
    if explicit is not None:
        return explicit.strip()

    if not sys.stdin.isatty():
        return sys.stdin.read().strip()

    console = Console()
    entered = Prompt.ask("Paste your session token", console=console, password=True)
    return entered.strip() if entered else ""


def run(token: str | None = None) -> None:
    """Save a session token and print a fingerprint (never the full token)."""
    console = Console()
    resolved = _read_token(token)

    if not resolved:
        console.print("[red]⛔ Token cannot be empty.[/red]")
        raise Exit(code=1)

    save_token(resolved)
    console.print(f"[green]✔ Token saved[/green] ({_fingerprint(resolved)})")
