"""
Conditional routing node for workflows.
"""

from typing import Callable

from ..models import WorkflowState
from ..nodes.base_node import BaseNode


class ConditionalNode(BaseNode):
    """Node that routes to different paths based on condition."""

    def __init__(
        self, node_id: str, name: str, condition_func: Callable[[WorkflowState], str]
    ):
        """
        Initialize conditional node.

        Args:
            node_id: Unique identifier
            name: Node name
            condition_func: Function that returns next node ID based on state
        """
        super().__init__(node_id, name)
        self.condition_func = condition_func

    def _execute(self, state: WorkflowState) -> WorkflowState:
        """Execute conditional routing."""
        # Evaluate condition
        next_node = self.condition_func(state)

        # Store routing decision in state
        state["data"] = state.get("data", {})
        state["data"][f"{self.node_id}_route"] = next_node

        return state

    def get_next_node(self, state: WorkflowState) -> str:
        """
        Get the next node based on condition.

        Args:
            state: Current workflow state

        Returns:
            Next node ID
        """
        return self.condition_func(state)
