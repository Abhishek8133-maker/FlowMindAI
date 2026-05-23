"""
Base node class for workflow nodes.
"""

from ..models import WorkflowState


class BaseNode:
    """Base class for all workflow nodes."""

    def __init__(self, node_id: str, name: str):
        """
        Initialize the base node.

        Args:
            node_id: Unique identifier for the node
            name: Human-readable name
        """
        self.node_id = node_id
        self.name = name
        self.node_type = self.__class__.__name__

    def execute(self, state: WorkflowState) -> WorkflowState:
        """
        Execute the node logic.

        Args:
            state: Current workflow state

        Returns:
            Updated workflow state
        """
        # Update state to track current step
        state["current_step"] = self.node_id
        state["completed_steps"] = state.get("completed_steps", [])

        try:
            # Execute node-specific logic
            result = self._execute(state)

            # Mark step as completed
            if self.node_id not in state["completed_steps"]:
                state["completed_steps"].append(self.node_id)

            return result

        except Exception as e:
            # Handle errors
            state["errors"] = state.get("errors", [])
            state["errors"].append(f"{self.node_id}: {str(e)}")
            raise

    def _execute(self, state: WorkflowState) -> WorkflowState:
        """
        Node-specific execution logic.
        Subclasses must implement this.

        Args:
            state: Current workflow state

        Returns:
            Updated workflow state
        """
        raise NotImplementedError("Subclasses must implement _execute method")

    def should_continue(self, state: WorkflowState) -> bool:
        """
        Determine if workflow should continue after this node.

        Args:
            state: Current workflow state

        Returns:
            True if workflow should continue
        """
        return True
