"""Main entry point — CLI for the self-debate agents system."""

import os
import sys

from dotenv import load_dotenv
from rich.console import Console
from rich.prompt import Prompt

from .agent import DebateAgent
from .display import Display
from .orchestrator import DebateOrchestrator


def _build_client(console: Console) -> tuple:
    """Detect provider, validate config, and return (client, model, provider).

    Provider is auto-detected from which API key is set, or can be
    explicitly set via the PROVIDER env var.
    """
    provider = os.getenv("PROVIDER", "").lower()
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")

    # Auto-detect provider if not set explicitly.
    if not provider:
        if anthropic_key:
            provider = "anthropic"
        elif openai_key:
            provider = "openai"
        else:
            console.print(
                "[bold red]Error:[/bold red] No API key found. "
                "Set OPENAI_API_KEY or ANTHROPIC_API_KEY in your .env file."
            )
            sys.exit(1)

    if provider == "anthropic":
        if not anthropic_key:
            console.print(
                "[bold red]Error:[/bold red] ANTHROPIC_API_KEY not set. "
                "Add it to your .env file."
            )
            sys.exit(1)
        from anthropic import Anthropic
        model = os.getenv("MODEL_NAME", "claude-sonnet-4-20250514")
        client = Anthropic(api_key=anthropic_key)
        return client, model, provider
    else:
        if not openai_key:
            console.print(
                "[bold red]Error:[/bold red] OPENAI_API_KEY not set. "
                "Add it to your .env file."
            )
            sys.exit(1)
        from openai import OpenAI
        base_url = os.getenv("OPENAI_BASE_URL")
        model = os.getenv("MODEL_NAME", "gpt-4o")
        client = OpenAI(api_key=openai_key, base_url=base_url)
        return client, model, provider


def main() -> None:
    """Run the debate CLI."""
    load_dotenv()
    console = Console()

    # ── Client setup ──────────────────────────────────────────────────
    client, model, provider = _build_client(console)
    total_rounds = int(os.getenv("TOTAL_ROUNDS", "6"))

    # ── Get debate statement ──────────────────────────────────────────
    console.print()
    console.print("[bold bright_cyan]═══  Self-Debate Agents  ═══[/bold bright_cyan]", justify="center")
    console.print("[dim]Enter a statement and watch two AI agents debate it.[/dim]", justify="center")
    console.print(f"[dim]Provider: {provider}  •  Model: {model}  •  Rounds: {total_rounds}[/dim]", justify="center")
    console.print()

    statement = Prompt.ask("[bold]Enter your debate statement[/bold]")
    if not statement.strip():
        console.print("[bold red]Error:[/bold red] Statement cannot be empty.")
        sys.exit(1)

    # ── Create agents and orchestrator ────────────────────────────────
    agent_for = DebateAgent(
        role="FOR", statement=statement, client=client, model=model, provider=provider,
    )
    agent_against = DebateAgent(
        role="AGAINST", statement=statement, client=client, model=model, provider=provider,
    )

    display = Display(console=console)
    orchestrator = DebateOrchestrator(
        statement=statement,
        agent_for=agent_for,
        agent_against=agent_against,
        display=display,
        total_rounds=total_rounds,
    )

    # ── Run the debate ────────────────────────────────────────────────
    orchestrator.run()


if __name__ == "__main__":
    main()
