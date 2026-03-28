"""Display — terminal formatting with Rich."""

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.rule import Rule


class Display:
    """Handles all terminal output formatting using the Rich library."""

    ROLE_STYLES = {
        "FOR":     {"color": "green",  "emoji": "🟢", "title": "Agent FOR"},
        "AGAINST": {"color": "red",    "emoji": "🔴", "title": "Agent AGAINST"},
    }

    def __init__(self, console: Console | None = None) -> None:
        self.console = console or Console()

    def show_debate_start(self, statement: str) -> None:
        """Display the debate opening banner."""
        self.console.print()
        self.console.print(
            Panel(
                f"[bold white]{statement}[/bold white]",
                title="⚡ DEBATE TOPIC ⚡",
                border_style="bright_cyan",
                padding=(1, 4),
            )
        )
        self.console.print(
            "[dim]Agent FOR argues in favor  •  Agent AGAINST argues against  •  6 rounds total[/dim]",
            justify="center",
        )
        self.console.print()

    def show_round_header(self, round_num: int, role: str) -> None:
        """Display a header for the current round."""
        style = self.ROLE_STYLES[role]
        label = f"{style['emoji']}  Round {round_num} / 6 — {style['title']}"
        self.console.print()
        self.console.print(Rule(label, style=style["color"]))
        self.console.print()

    def show_argument(self, text: str, role: str) -> None:
        """Display an agent's argument in a formatted panel."""
        style = self.ROLE_STYLES[role]
        self.console.print(
            Panel(
                Markdown(text),
                border_style=style["color"],
                title=style["title"],
                subtitle=f"{style['emoji']}",
                padding=(1, 2),
            )
        )

    def show_debate_end(self) -> None:
        """Display the debate closing banner."""
        self.console.print()
        self.console.print(
            Rule("🏁  DEBATE COMPLETE  🏁", style="bright_cyan")
        )
        self.console.print()
