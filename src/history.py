"""ConversationHistory — manages the debate transcript and message formatting."""

from dataclasses import dataclass, field


@dataclass
class Turn:
    """A single turn in the debate."""
    round_num: int
    role: str  # "FOR" or "AGAINST"
    content: str


class ConversationHistory:
    """Stores and formats the full debate history.

    Each turn records the round number, which agent spoke, and what they said.
    The history can be converted to OpenAI-style messages from either agent's
    perspective so that its own past responses appear as 'assistant' messages
    and the opponent's as 'user' messages.
    """

    def __init__(self, statement: str) -> None:
        self.statement = statement
        self.turns: list[Turn] = []

    def add(self, round_num: int, role: str, content: str) -> None:
        """Append a new turn to the history."""
        self.turns.append(Turn(round_num=round_num, role=role, content=content))

    def to_messages(self, perspective: str) -> list[dict[str, str]]:
        """Convert the history to OpenAI chat messages from a given agent's POV.

        Args:
            perspective: "FOR" or "AGAINST" — the agent that will receive these messages.

        Returns:
            A list of {"role": ..., "content": ...} dicts where:
            - The agent's own past arguments are "assistant" messages.
            - The opponent's arguments are "user" messages.
        """
        messages: list[dict[str, str]] = []

        if not self.turns:
            # First turn: just provide the statement as the user message.
            messages.append({
                "role": "user",
                "content": f'The debate statement is: "{self.statement}"\n\n'
                           f"Please present your opening argument.",
            })
            return messages

        for turn in self.turns:
            if turn.role == perspective:
                messages.append({"role": "assistant", "content": turn.content})
            else:
                messages.append({"role": "user", "content": turn.content})

        # Add a prompt for the next argument.
        messages.append({
            "role": "user",
            "content": "Now present your next argument. "
                       "Address the opponent's latest points and strengthen your case.",
        })

        return messages

    def summary(self) -> str:
        """Return a plain-text summary of the full debate."""
        lines = [f'Debate: "{self.statement}"', "=" * 60, ""]
        for turn in self.turns:
            label = "🟢 FOR" if turn.role == "FOR" else "🔴 AGAINST"
            lines.append(f"--- Round {turn.round_num} | {label} ---")
            lines.append(turn.content)
            lines.append("")
        return "\n".join(lines)
