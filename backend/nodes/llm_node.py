"""
LLM-based workflow node.
"""

from ..agents.base_agent import BaseAgent
from ..models import WorkflowState
from ..nodes.base_node import BaseNode


class LLMNode(BaseNode):
    """Node that uses LLM for processing."""

    def __init__(self, node_id: str, name: str, agent: BaseAgent, prompt_template: str):
        """
        Initialize LLM node.

        Args:
            node_id: Unique identifier
            name: Node name
            agent: Agent to use for processing
            prompt_template: Prompt template for LLM
        """
        super().__init__(node_id, name)
        self.agent = agent
        self.prompt_template = prompt_template

    def _execute(self, state: WorkflowState) -> WorkflowState:
        """Execute LLM processing."""
        # Prepare input from state
        input_data = {
            "data": state.get("data", {}),
            "metadata": state.get("metadata", {}),
            "messages": state.get("messages", []),
        }

        # Format prompt with state data
        prompt = self.prompt_template.format(**input_data)

        # Call LLM
        response = self.agent._call_llm(prompt)

        # Update state with result
        state["data"] = state.get("data", {})
        state["data"][self.node_id] = {"result": response, "prompt": prompt}

        return state
