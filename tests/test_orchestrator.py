"""Tests for the debate orchestrator and supporting modules."""

from unittest.mock import MagicMock, patch

import pytest

from src.agent import DebateAgent
from src.display import Display
from src.history import ConversationHistory
from src.orchestrator import DebateOrchestrator, DEFAULT_TOTAL_ROUNDS


# ── ConversationHistory tests ─────────────────────────────────────────


class TestConversationHistory:
    def test_empty_history_returns_opening_prompt(self):
        history = ConversationHistory("Test statement")
        messages = history.to_messages("FOR")
        assert len(messages) == 1
        assert messages[0]["role"] == "user"
        assert "Test statement" in messages[0]["content"]

    def test_add_turns_and_perspective(self):
        history = ConversationHistory("Test statement")
        history.add(1, "FOR", "Argument for")
        history.add(2, "AGAINST", "Argument against")

        # From FOR's perspective: own messages are 'assistant', opponent's are 'user'
        msgs_for = history.to_messages("FOR")
        assert msgs_for[0] == {"role": "assistant", "content": "Argument for"}
        assert msgs_for[1] == {"role": "user", "content": "Argument against"}
        # Last message is the "next argument" prompt
        assert msgs_for[2]["role"] == "user"

        # From AGAINST's perspective: roles are reversed
        msgs_against = history.to_messages("AGAINST")
        assert msgs_against[0] == {"role": "user", "content": "Argument for"}
        assert msgs_against[1] == {"role": "assistant", "content": "Argument against"}

    def test_summary_contains_all_turns(self):
        history = ConversationHistory("Test statement")
        history.add(1, "FOR", "Point A")
        history.add(2, "AGAINST", "Point B")
        summary = history.summary()
        assert "Point A" in summary
        assert "Point B" in summary
        assert "FOR" in summary
        assert "AGAINST" in summary


# ── DebateAgent tests ─────────────────────────────────────────────────


class TestDebateAgent:
    def test_invalid_role_raises(self):
        with pytest.raises(ValueError, match="role must be"):
            DebateAgent(role="NEUTRAL", statement="test", client=MagicMock(), model="gpt-4o")

    def test_argue_calls_api(self):
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = "Test argument"
        mock_client.chat.completions.create.return_value = mock_response

        agent = DebateAgent(role="FOR", statement="test", client=mock_client, model="gpt-4o")
        result = agent.argue([{"role": "user", "content": "Opening"}])

        assert result == "Test argument"
        mock_client.chat.completions.create.assert_called_once()
        call_args = mock_client.chat.completions.create.call_args
        # System prompt should be first message
        assert call_args.kwargs["messages"][0]["role"] == "system"


# ── DebateOrchestrator tests ──────────────────────────────────────────


class TestDebateOrchestrator:
    def _make_mock_agent(self, role: str, prefix: str) -> DebateAgent:
        """Create a mock agent that returns predictable arguments."""
        mock_client = MagicMock()
        agent = DebateAgent(role=role, statement="test", client=mock_client, model="gpt-4o")

        call_count = 0

        def fake_argue(messages):
            nonlocal call_count
            call_count += 1
            return f"{prefix} argument #{call_count}"

        agent.argue = fake_argue  # type: ignore[assignment]
        return agent

    def test_runs_correct_number_of_rounds(self):
        agent_for = self._make_mock_agent("FOR", "FOR")
        agent_against = self._make_mock_agent("AGAINST", "AGAINST")

        # Suppress display output
        display = Display(console=MagicMock())

        orchestrator = DebateOrchestrator(
            statement="Test statement",
            agent_for=agent_for,
            agent_against=agent_against,
            display=display,
        )

        history = orchestrator.run()
        assert len(history.turns) == DEFAULT_TOTAL_ROUNDS

    def test_alternates_for_and_against(self):
        agent_for = self._make_mock_agent("FOR", "FOR")
        agent_against = self._make_mock_agent("AGAINST", "AGAINST")
        display = Display(console=MagicMock())

        orchestrator = DebateOrchestrator(
            statement="Test",
            agent_for=agent_for,
            agent_against=agent_against,
            display=display,
        )

        history = orchestrator.run()
        roles = [t.role for t in history.turns]
        assert roles == ["FOR", "AGAINST", "FOR", "AGAINST", "FOR", "AGAINST"]

    def test_history_content_is_recorded(self):
        agent_for = self._make_mock_agent("FOR", "PRO")
        agent_against = self._make_mock_agent("AGAINST", "CON")
        display = Display(console=MagicMock())

        orchestrator = DebateOrchestrator(
            statement="Test",
            agent_for=agent_for,
            agent_against=agent_against,
            display=display,
        )

        history = orchestrator.run()
        assert history.turns[0].content == "PRO argument #1"
        assert history.turns[1].content == "CON argument #1"
        assert history.turns[2].content == "PRO argument #2"
