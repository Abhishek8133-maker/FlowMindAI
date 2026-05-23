"""
Conditional branching workflow example.
"""

from langgraph.graph import END

from ..agents.base_agent import BaseAgent
from ..models import WorkflowState
from ..nodes.conditional_node import ConditionalNode
from ..nodes.llm_node import LLMNode
from ..workflows.base_workflow import BaseWorkflow


class ConditionalWorkflow(BaseWorkflow):
    """Workflow with conditional branching based on analysis."""

    def __init__(self):
        super().__init__("conditional_workflow")
        self._build_workflow()

    def _build_workflow(self):
        """Build the conditional workflow graph."""
        # Create agents
        analyzer = BaseAgent(model_name="gpt-4", temperature=0.3)
        processor_a = BaseAgent(model_name="gpt-4", temperature=0.7)
        processor_b = BaseAgent(model_name="gpt-4", temperature=0.7)
        processor_c = BaseAgent(model_name="gpt-4", temperature=0.7)
        merger = BaseAgent(model_name="gpt-4", temperature=0.7)

        # Create nodes
        analyze_node = LLMNode(
            node_id="analyze",
            name="Analyze Input",
            agent=analyzer,
            prompt_template="Analyze this input and determine the type (A, B, or C): {data}",
        )

        # Conditional routing based on analysis
        def route_by_type(state: WorkflowState) -> str:
            analysis_data = state.get("data", {}).get("analyze", {})
            result = (
                analysis_data.get("result", "").lower()
                if isinstance(analysis_data, dict)
                else ""
            )

            # Simple routing logic
            if "type a" in result or "category a" in result:
                return "process_a"
            elif "type b" in result or "category b" in result:
                return "process_b"
            elif "type c" in result or "category c" in result:
                return "process_c"
            else:
                # Default to process_a
                return "process_a"

        route_node = ConditionalNode(
            node_id="route", name="Route by Type", condition_func=route_by_type
        )

        process_a = LLMNode(
            node_id="process_a",
            name="Process Type A",
            agent=processor_a,
            prompt_template="Process as Type A: {data}",
        )

        process_b = LLMNode(
            node_id="process_b",
            name="Process Type B",
            agent=processor_b,
            prompt_template="Process as Type B: {data}",
        )

        process_c = LLMNode(
            node_id="process_c",
            name="Process Type C",
            agent=processor_c,
            prompt_template="Process as Type C: {data}",
        )

        merge_node = LLMNode(
            node_id="merge",
            name="Merge Results",
            agent=merger,
            prompt_template="Finalize the processed result: {data}",
        )

        # Add nodes
        self.add_node(analyze_node)
        self.add_node(route_node)
        self.add_node(process_a)
        self.add_node(process_b)
        self.add_node(process_c)
        self.add_node(merge_node)

        # Add edges
        self.add_edge("analyze", "route")

        # Conditional routing
        self.add_conditional_edges(
            "route",
            route_by_type,
            {
                "process_a": "process_a",
                "process_b": "process_b",
                "process_c": "process_c",
            },
        )

        # All paths merge
        self.add_edge("process_a", "merge")
        self.add_edge("process_b", "merge")
        self.add_edge("process_c", "merge")

        self.add_edge("merge", END)

        # Set entry point
        self.set_entry_point("analyze")
