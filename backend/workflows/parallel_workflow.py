"""
Parallel processing workflow example.
"""

from langgraph.graph import END

from ..agents.base_agent import BaseAgent
from ..nodes.llm_node import LLMNode
from ..workflows.base_workflow import BaseWorkflow


class ParallelWorkflow(BaseWorkflow):
    """Workflow that executes multiple agents in parallel."""

    def __init__(self):
        super().__init__("parallel_workflow")
        self._build_workflow()

    def _build_workflow(self):
        """Build the parallel workflow graph."""
        # Create agents
        agent_a = BaseAgent(model_name="gpt-4", temperature=0.7)
        agent_b = BaseAgent(model_name="gpt-4", temperature=0.7)
        agent_c = BaseAgent(model_name="gpt-4", temperature=0.7)
        synthesizer = BaseAgent(model_name="gpt-4", temperature=0.7)

        # Create nodes
        split_node = LLMNode(
            node_id="split",
            name="Split Task",
            agent=agent_a,
            prompt_template="Split the following task into parts: {data}",
        )

        process_a = LLMNode(
            node_id="process_a",
            name="Process A",
            agent=agent_a,
            prompt_template="Process part A: {data}",
        )

        process_b = LLMNode(
            node_id="process_b",
            name="Process B",
            agent=agent_b,
            prompt_template="Process part B: {data}",
        )

        process_c = LLMNode(
            node_id="process_c",
            name="Process C",
            agent=agent_c,
            prompt_template="Process part C: {data}",
        )

        merge_node = LLMNode(
            node_id="merge",
            name="Merge Results",
            agent=synthesizer,
            prompt_template="Merge and synthesize the following results: {data}",
        )

        # Add nodes
        self.add_node(split_node)
        self.add_node(process_a)
        self.add_node(process_b)
        self.add_node(process_c)
        self.add_node(merge_node)

        # Add edges - parallel execution
        self.add_edge("split", "process_a")
        self.add_edge("split", "process_b")
        self.add_edge("split", "process_c")

        # All parallel nodes feed into merge
        self.add_edge("process_a", "merge")
        self.add_edge("process_b", "merge")
        self.add_edge("process_c", "merge")

        self.add_edge("merge", END)

        # Set entry point
        self.set_entry_point("split")
