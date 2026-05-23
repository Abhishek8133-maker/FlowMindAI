"""
Gradio UI for LangGraph Workflow Orchestration Agent.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import gradio as gr

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path.parent))

from backend.workflows.approval_workflow import ApprovalWorkflow  # noqa: E402
from backend.workflows.base_workflow import BaseWorkflow  # noqa: E402
from backend.workflows.conditional_workflow import ConditionalWorkflow  # noqa: E402
from backend.workflows.iterative_workflow import IterativeWorkflow  # noqa: E402
from backend.workflows.parallel_workflow import ParallelWorkflow  # noqa: E402


class WorkflowUI:
    """Gradio UI for workflow orchestration."""

    def __init__(self):
        self.workflows: Dict[str, BaseWorkflow] = {}
        self.current_execution: Dict[str, Any] = {}
        self._initialize_workflows()

    def _initialize_workflows(self):
        """Initialize available workflows."""
        try:
            self.workflows["approval"] = ApprovalWorkflow()
            self.workflows["approval"].compile()

            self.workflows["parallel"] = ParallelWorkflow()
            self.workflows["parallel"].compile()

            self.workflows["iterative"] = IterativeWorkflow()
            self.workflows["iterative"].compile()

            self.workflows["conditional"] = ConditionalWorkflow()
            self.workflows["conditional"].compile()
        except Exception as e:
            print(f"Warning: Could not initialize workflows: {e}")
            print("Make sure you have set GEMINI_API_KEY in your .env file")
            # Don't raise - let the UI start so user can see the error message

    def get_workflow_list(self) -> List[str]:
        """Get list of available workflows."""
        return list(self.workflows.keys())

    def get_workflow_graph(self, workflow_name: str) -> str:
        """Get workflow graph visualization."""
        if workflow_name not in self.workflows:
            return "Workflow not found"

        try:
            workflow = self.workflows[workflow_name]
            return workflow.get_graph_visualization()
        except Exception as e:
            return f"Error generating graph: {str(e)}"

    def execute_workflow(
        self, workflow_name: str, input_data: str, thread_id: str = "default"
    ) -> tuple[str, str]:
        """
        Execute a workflow.

        Returns:
            Tuple of (status, output_json)
        """
        if workflow_name not in self.workflows:
            return "Error: Workflow not found", "{}"

        try:
            workflow = self.workflows[workflow_name]

            # Parse input data
            try:
                data = json.loads(input_data) if input_data else {}
            except Exception:
                data = {"content": input_data} if input_data else {}

            # Prepare initial state
            initial_state = {
                "messages": [],
                "data": data,
                "metadata": {"workflow": workflow_name},
            }

            # Execute workflow
            config = {"thread_id": thread_id, "configurable": {"thread_id": thread_id}}

            result = workflow.run(initial_state, config)

            # Format output
            status = "Completed" if not result.get("errors") else "Failed"
            output = json.dumps(result, indent=2, default=str)

            return status, output

        except Exception as e:
            return f"Error: {str(e)}", "{}"

    def handle_approval(
        self, workflow_name: str, thread_id: str, approved: bool
    ) -> str:
        """Handle approval decision."""
        # This would need to update the workflow state
        # For now, return a message
        status = "approved" if approved else "rejected"
        return f"Approval {status}. Workflow will continue accordingly."


def create_ui():
    """Create the Gradio interface."""
    ui = WorkflowUI()

    # Try to use theme if available, otherwise use default
    # Check if theme parameter is supported by inspecting the signature
    import inspect

    try:
        blocks_signature = inspect.signature(gr.Blocks.__init__)
        if "theme" in blocks_signature.parameters:
            app = gr.Blocks(
                title="LangGraph Workflow Orchestration", theme=gr.themes.Soft()
            )
        else:
            app = gr.Blocks(title="LangGraph Workflow Orchestration")
    except Exception:
        # Fallback if inspection fails
        app = gr.Blocks(title="LangGraph Workflow Orchestration")

    with app:
        gr.Markdown("# LangGraph Workflow Orchestration Agent")
        gr.Markdown("Execute and monitor agent workflows built with LangGraph")

        with gr.Tabs():
            # Workflow Execution Tab
            with gr.Tab("Execute Workflow"):
                with gr.Row():
                    with gr.Column(scale=1):
                        workflow_choices = ui.get_workflow_list()
                        workflow_select = gr.Dropdown(
                            choices=workflow_choices,
                            label="Select Workflow",
                            value=workflow_choices[0] if workflow_choices else None,
                        )

                        if not workflow_choices:
                            gr.Markdown(
                                "**Warning:** No workflows available. Please set GEMINI_API_KEY in your .env file."
                            )

                        input_data = gr.Textbox(
                            label="Input Data (JSON or text)",
                            placeholder='{"content": "Your input here"}',
                            lines=5,
                        )

                        thread_id = gr.Textbox(
                            label="Thread ID (optional)",
                            value="default",
                            placeholder="default",
                        )

                        execute_btn = gr.Button("Execute Workflow", variant="primary")

                    with gr.Column(scale=1):
                        status_output = gr.Textbox(label="Status", interactive=False)

                        output_display = gr.Textbox(
                            label="Workflow Output", interactive=False, lines=15
                        )

                def safe_execute(workflow_name, input_data, thread_id):
                    """Execute workflow with error handling."""
                    if not workflow_name or workflow_name not in ui.workflows:
                        error_msg = "Error: No workflow selected or workflows not initialized. Check that GEMINI_API_KEY is set in your .env file."
                        return error_msg, "{}"
                    status, output = ui.execute_workflow(
                        workflow_name, input_data, thread_id
                    )
                    return status, output

                execute_btn.click(
                    fn=safe_execute,
                    inputs=[workflow_select, input_data, thread_id],
                    outputs=[status_output, output_display],
                )

            # Workflow Visualization Tab
            with gr.Tab("Workflow Graph"):
                workflow_select_viz = gr.Dropdown(
                    choices=ui.get_workflow_list(),
                    label="Select Workflow",
                    value=ui.get_workflow_list()[0] if ui.get_workflow_list() else None,
                )

                graph_display = gr.Textbox(
                    label="Workflow Graph (Mermaid format)", interactive=False, lines=20
                )

                refresh_btn = gr.Button("Refresh Graph")

                def load_graph(workflow_name):
                    """Load graph for selected workflow."""
                    if not workflow_name:
                        return "No workflow selected"
                    return ui.get_workflow_graph(workflow_name)

                refresh_btn.click(
                    fn=load_graph, inputs=[workflow_select_viz], outputs=[graph_display]
                )

                workflow_select_viz.change(
                    fn=load_graph, inputs=[workflow_select_viz], outputs=[graph_display]
                )

            # Monitoring Tab
            with gr.Tab("Execution Monitor"):
                gr.Markdown("### Workflow Execution History")
                _ = gr.Textbox(label="Execution Log", lines=10, interactive=False)

                gr.Markdown("### Real-time Status")
                _ = gr.Textbox(label="Current Status", interactive=False)

            # Approval Handler Tab
            with gr.Tab("Handle Approvals"):
                gr.Markdown("### Pending Approvals")

                approval_workflow = gr.Dropdown(
                    choices=ui.get_workflow_list(),
                    label="Workflow",
                    value="approval" if "approval" in ui.get_workflow_list() else None,
                )

                approval_thread = gr.Textbox(
                    label="Thread ID", placeholder="Enter thread ID"
                )

                approval_decision = gr.Radio(
                    choices=["Approve", "Reject"], label="Decision", value="Approve"
                )

                submit_approval_btn = gr.Button("Submit Decision", variant="primary")

                approval_result = gr.Textbox(label="Result", interactive=False)

                submit_approval_btn.click(
                    fn=ui.handle_approval,
                    inputs=[approval_workflow, approval_thread, approval_decision],
                    outputs=[approval_result],
                )

        # Load initial graph - will be set when tab is accessed

    return app


if __name__ == "__main__":
    app = create_ui()
    app.launch(server_name="0.0.0.0", server_port=7860, share=False)
