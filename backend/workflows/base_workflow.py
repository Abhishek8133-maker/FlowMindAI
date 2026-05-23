"""
Base workflow class using LangGraph.
"""

from typing import Any, Dict, Optional

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph

from ..models import WorkflowState
from ..nodes.base_node import BaseNode


class BaseWorkflow:
    """Base class for LangGraph workflows."""

    def __init__(self, workflow_name: str):
        """
        Initialize base workflow.

        Args:
            workflow_name: Name of the workflow
        """
        self.workflow_name = workflow_name
        self.graph = StateGraph(WorkflowState)
        self.nodes: Dict[str, BaseNode] = {}
        self.checkpointer = MemorySaver()
        self.compiled_graph = None

    def add_node(self, node: BaseNode):
        """
        Add a node to the workflow.

        Args:
            node: Node to add
        """
        self.nodes[node.node_id] = node
        self.graph.add_node(node.node_id, node.execute)

    def add_edge(self, from_node: str, to_node: str):
        """
        Add an edge between nodes.

        Args:
            from_node: Source node ID
            to_node: Target node ID
        """
        self.graph.add_edge(from_node, to_node)

    def add_conditional_edges(
        self, source: str, condition_func: callable, path_map: Dict[str, str]
    ):
        """
        Add conditional edges from a node.

        Args:
            source: Source node ID
            condition_func: Function that returns path key
            path_map: Mapping of path keys to node IDs
        """
        self.graph.add_conditional_edges(source, condition_func, path_map)

    def set_entry_point(self, node_id: str):
        """
        Set the entry point of the workflow.

        Args:
            node_id: Entry node ID
        """
        self.graph.set_entry_point(node_id)

    def compile(self):
        """Compile the workflow graph."""
        self.compiled_graph = self.graph.compile(checkpointer=self.checkpointer)
        return self.compiled_graph

    def run(
        self, initial_state: Dict[str, Any], config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run the workflow.

        Args:
            initial_state: Initial workflow state
            config: Optional configuration

        Returns:
            Final workflow state
        """
        if not self.compiled_graph:
            self.compile()

        # Convert initial state to WorkflowState
        workflow_state: WorkflowState = {
            "messages": initial_state.get("messages", []),
            "data": initial_state.get("data", {}),
            "metadata": initial_state.get("metadata", {}),
            "current_step": "",
            "completed_steps": [],
            "errors": [],
            "human_input": None,
            "approval_status": None,
            "iteration_count": 0,
        }

        config = config or {}
        config.setdefault("configurable", {})
        config["configurable"]["thread_id"] = config.get("thread_id", "default")

        # Run workflow
        result = self.compiled_graph.invoke(workflow_state, config)

        return result

    def get_graph_visualization(self) -> str:
        """
        Get a visualization of the workflow graph.

        Returns:
            Graph visualization as string (Mermaid format)
        """
        if not self.compiled_graph:
            self.compile()

        try:
            # Try to get Mermaid representation
            return self.compiled_graph.get_graph().draw_mermaid()
        except Exception:
            # Fallback to simple text representation
            return str(self.compiled_graph.get_graph())
