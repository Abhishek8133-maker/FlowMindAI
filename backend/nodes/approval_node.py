"""
Human approval node for workflows.
"""

from ..models import WorkflowState
from ..nodes.base_node import BaseNode


class ApprovalNode(BaseNode):
    """Node that requires human approval to continue."""

    def __init__(self, node_id: str, name: str, approval_message: str):
        """
        Initialize approval node.

        Args:
            node_id: Unique identifier
            name: Node name
            approval_message: Message to show for approval
        """
        super().__init__(node_id, name)
        self.approval_message = approval_message

    def _execute(self, state: WorkflowState) -> WorkflowState:
        """Execute approval node - waits for human input."""
        # Set approval status to pending
        state["approval_status"] = "pending"
        state["human_input"] = {
            "type": "approval",
            "message": self.approval_message,
            "node_id": self.node_id,
        }

        return state

    def should_continue(self, state: WorkflowState) -> bool:
        """Check if approval was granted."""
        approval_status = state.get("approval_status")
        return approval_status == "approved"

    def process_approval(self, state: WorkflowState, approved: bool) -> WorkflowState:
        """
        Process approval decision.

        Args:
            state: Current workflow state
            approved: Whether approval was granted

        Returns:
            Updated workflow state
        """
        state["approval_status"] = "approved" if approved else "rejected"
        state["human_input"] = {
            "type": "approval",
            "approved": approved,
            "node_id": self.node_id,
        }

        return state
