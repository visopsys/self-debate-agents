"""DebateOrchestrator — controls the 6-round debate loop."""

from .agent import DebateAgent
from .display import Display
from .history import ConversationHistory

DEFAULT_TOTAL_ROUNDS = 6


class DebateOrchestrator:
    """Runs a structured debate between two agents.

    The debate alternates between the FOR and AGAINST agents for a fixed
    number of rounds. Each agent sees the full conversation history
    (formatted from its own perspective) before generating its argument.
    """

    def __init__(
        self,
        statement: str,
        agent_for: DebateAgent,
        agent_against: DebateAgent,
        display: Display | None = None,
        total_rounds: int = DEFAULT_TOTAL_ROUNDS,
    ) -> None:
        self.statement = statement
        self.total_rounds = total_rounds
        self.agent_for = agent_for
        self.agent_against = agent_against
        self.history = ConversationHistory(statement)
        self.display = display or Display()

    def run(self) -> ConversationHistory:
        """Execute the full debate and return the history.

        Round schedule:
            Odd rounds  (1, 3, 5) → Agent FOR
            Even rounds (2, 4, 6) → Agent AGAINST

        Returns:
            The completed ConversationHistory.
        """
        self.display.show_debate_start(self.statement)

        for round_num in range(1, self.total_rounds + 1):
            if round_num % 2 == 1:
                agent = self.agent_for
                role = "FOR"
            else:
                agent = self.agent_against
                role = "AGAINST"

            self.display.show_round_header(round_num, role)

            # Build messages from this agent's perspective.
            messages = self.history.to_messages(perspective=role)

            # Generate the argument.
            argument = agent.argue(messages)

            # Record and display.
            self.history.add(round_num, role, argument)
            self.display.show_argument(argument, role)

        self.display.show_debate_end()

        return self.history
