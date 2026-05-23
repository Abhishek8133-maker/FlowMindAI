"""
Approval workflow example using LangGraph.
"""

from langgraph.graph import END

from ..agents.base_agent import BaseAgent
from ..nodes.approval_node import ApprovalNode
from ..nodes.llm_node import LLMNode
from ..workflows.base_workflow import BaseWorkflow


class ApprovalWorkflow(BaseWorkflow):
    """Workflow that requires human approval at a review stage."""

    def __init__(self):
        super().__init__("approval_workflow")
        self._build_workflow()

    def _build_workflow(self):
        """Build the approval workflow graph."""
        # Create agents
        preparer_agent = BaseAgent(model_name="gpt-4", temperature=0.7)
        executor_agent = BaseAgent(model_name="gpt-4", temperature=0.7)

        # Create nodes
        prepare_node = LLMNode(
            node_id="prepare",
            name="Prepare Content",
            agent=preparer_agent,
            prompt_template="Prepare the following content for review: {data}",
        )

        approval_node = ApprovalNode(
            node_id="approval",
            name="Human Approval",
            approval_message="Please review and approve the prepared content",
        )

        execute_node = LLMNode(
            node_id="execute",
            name="Execute",
            agent=executor_agent,
            prompt_template="Execute the approved content: {data}",
        )

        notify_node = LLMNode(
            node_id="notify",
            name="Notify",
            agent=executor_agent,
            prompt_template="Create a notification message: {data}",
        )

        # Add nodes
        self.add_node(prepare_node)
        self.add_node(approval_node)
        self.add_node(execute_node)
        self.add_node(notify_node)

        # Add edges
        self.add_edge("prepare", "approval")

        # Conditional edge from approval
        def route_after_approval(state):
            approval_status = state.get("approval_status")
            if approval_status == "approved":
                return "execute"
            else:
                return "notify"

        self.add_conditional_edges(
            "approval", route_after_approval, {"execute": "execute", "notify": "notify"}
        )

        self.add_edge("execute", "notify")
        self.add_edge("notify", END)

        # Set entry point
        self.set_entry_point("prepare")
