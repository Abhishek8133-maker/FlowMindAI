"""
Iterative refinement workflow example.
"""

from langgraph.graph import END

from ..agents.base_agent import BaseAgent
from ..models import WorkflowState
from ..nodes.conditional_node import ConditionalNode
from ..nodes.llm_node import LLMNode
from ..workflows.base_workflow import BaseWorkflow


class IterativeWorkflow(BaseWorkflow):
    """Workflow that iteratively refines output until quality threshold is met."""

    def __init__(self, max_iterations: int = 5):
        """
        Initialize iterative workflow.

        Args:
            max_iterations: Maximum number of refinement iterations
        """
        super().__init__("iterative_workflow")
        self.max_iterations = max_iterations
        self._build_workflow()

    def _build_workflow(self):
        """Build the iterative workflow graph."""
        # Create agents
        generator = BaseAgent(model_name="gpt-4", temperature=0.7)
        reviewer = BaseAgent(model_name="gpt-4", temperature=0.3)
        refiner = BaseAgent(model_name="gpt-4", temperature=0.7)

        # Create nodes
        generate_node = LLMNode(
            node_id="generate",
            name="Generate",
            agent=generator,
            prompt_template="Generate content based on: {data}",
        )

        review_node = LLMNode(
            node_id="review",
            name="Review Quality",
            agent=reviewer,
            prompt_template="Review the quality of this content and rate it 1-10: {data}",
        )

        refine_node = LLMNode(
            node_id="refine",
            name="Refine",
            agent=refiner,
            prompt_template="Refine and improve this content: {data}",
        )

        # Conditional node to check if quality is good enough
        def check_quality(state: WorkflowState) -> str:
            iteration_count = state.get("iteration_count", 0)

            # Check iteration limit
            if iteration_count >= self.max_iterations:
                return "end"

            # Check quality (simplified - in real implementation, parse review output)
            review_data = state.get("data", {}).get("review", {})
            if isinstance(review_data, dict):
                result = review_data.get("result", "")
                # Simple check - if review mentions high quality, end
                if (
                    "8" in result
                    or "9" in result
                    or "10" in result
                    or "excellent" in result.lower()
                ):
                    return "end"

            return "refine"

        quality_check = ConditionalNode(
            node_id="quality_check", name="Quality Check", condition_func=check_quality
        )

        # Add nodes
        self.add_node(generate_node)
        self.add_node(review_node)
        self.add_node(quality_check)
        self.add_node(refine_node)

        # Add edges
        self.add_edge("generate", "review")
        self.add_edge("review", "quality_check")

        # Conditional routing
        self.add_conditional_edges(
            "quality_check", check_quality, {"end": END, "refine": "refine"}
        )

        # Loop back from refine to review
        self.add_edge("refine", "review")

        # Set entry point
        self.set_entry_point("generate")

        # Track iterations in state
        def increment_iteration(state: WorkflowState) -> WorkflowState:
            state["iteration_count"] = state.get("iteration_count", 0) + 1
            return state

        # Wrap refine node to increment iteration
        original_refine = refine_node._execute

        def refine_with_iteration(state: WorkflowState) -> WorkflowState:
            state = increment_iteration(state)
            return original_refine(state)

        refine_node._execute = refine_with_iteration
