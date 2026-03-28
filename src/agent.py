"""DebateAgent — a reusable wrapper around an LLM that argues a position."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .prompts import get_system_prompt

if TYPE_CHECKING:
    from anthropic import Anthropic
    from openai import OpenAI


class DebateAgent:
    """An AI debate agent that argues either FOR or AGAINST a statement.

    The same class is used for both sides; behavior is controlled by the
    system prompt which is determined by `role`.

    Supports both OpenAI and Anthropic clients.
    """

    def __init__(
        self,
        role: str,
        statement: str,
        client: OpenAI | Anthropic,
        model: str,
        provider: str = "openai",
    ) -> None:
        """Initialize the agent.

        Args:
            role: "FOR" or "AGAINST".
            statement: The debate statement.
            client: An OpenAI or Anthropic client instance.
            model: The model name to use for completions.
            provider: "openai" or "anthropic".
        """
        if role not in ("FOR", "AGAINST"):
            raise ValueError(f"role must be 'FOR' or 'AGAINST', got '{role}'")
        if provider not in ("openai", "anthropic"):
            raise ValueError(f"provider must be 'openai' or 'anthropic', got '{provider}'")
        self.role = role
        self.system_prompt = get_system_prompt(role, statement)
        self.client = client
        self.model = model
        self.provider = provider

    def argue(self, messages: list[dict[str, str]]) -> str:
        """Generate an argument given the conversation history.

        Args:
            messages: Chat message list (role + content).
                      The system prompt is handled automatically.

        Returns:
            The agent's argument as a string.
        """
        if self.provider == "anthropic":
            return self._argue_anthropic(messages)
        return self._argue_openai(messages)

    def _argue_openai(self, messages: list[dict[str, str]]) -> str:
        """Generate via OpenAI-compatible API."""
        full_messages = [
            {"role": "system", "content": self.system_prompt},
            *messages,
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=full_messages,
            temperature=0.8,
            max_tokens=800,
        )

        return response.choices[0].message.content.strip()

    def _argue_anthropic(self, messages: list[dict[str, str]]) -> str:
        """Generate via Anthropic API."""
        response = self.client.messages.create(
            model=self.model,
            system=self.system_prompt,
            messages=messages,
            temperature=0.8,
            max_tokens=800,
        )

        return response.content[0].text.strip()
