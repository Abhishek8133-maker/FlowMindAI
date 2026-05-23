"""
Chainlit UI for LangGraph Workflow Orchestration Agent.
Chainlit is perfect for agent applications and supports markdown with Mermaid diagrams.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import chainlit as cl

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path.parent))

from backend.workflows.approval_workflow import ApprovalWorkflow  # noqa: E402
from backend.workflows.base_workflow import BaseWorkflow  # noqa: E402
from backend.workflows.conditional_workflow import ConditionalWorkflow  # noqa: E402
from backend.workflows.iterative_workflow import IterativeWorkflow  # noqa: E402
from backend.workflows.parallel_workflow import ParallelWorkflow  # noqa: E402


class WorkflowManager:
    """Manages workflow execution and state."""

    def __init__(self):
        self.workflows: Dict[str, BaseWorkflow] = {}
        self.current_executions: Dict[str, Dict[str, Any]] = {}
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

    def get_workflow_list(self) -> List[str]:
        """Get list of available workflows."""
        return list(self.workflows.keys())

    def get_workflow_graph(self, workflow_name: str) -> str:
        """Get workflow graph visualization in Mermaid format."""
        if workflow_name not in self.workflows:
            return "Workflow not found"

        try:
            workflow = self.workflows[workflow_name]
            return workflow.get_graph_visualization()
        except Exception as e:
            return f"Error generating graph: {str(e)}"

    def execute_workflow(
        self, workflow_name: str, input_data: str, thread_id: str = "default"
    ) -> Dict[str, Any]:
        """Execute a workflow."""
        if workflow_name not in self.workflows:
            return {"success": False, "error": "Workflow not found"}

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

            return {
                "success": True,
                "status": "Completed" if not result.get("errors") else "Failed",
                "result": result,
                "errors": result.get("errors", []),
            }

        except Exception as e:
            return {"success": False, "error": str(e)}


# Global workflow manager
workflow_manager = WorkflowManager()


@cl.on_chat_start
async def start():
    """Initialize the chat session."""
    await cl.Message(
        content="""
# LangGraph Workflow Orchestration Agent

Welcome! I can help you execute and monitor agent workflows built with LangGraph.

## Available Workflows

I have the following workflows ready to use:

1. **Approval Workflow** - Requires human approval at review stage
2. **Parallel Workflow** - Executes multiple agents simultaneously
3. **Iterative Workflow** - Refines output until quality threshold is met
4. **Conditional Workflow** - Routes to different paths based on analysis

## How to Use

- Type `workflows` to see all available workflows
- Type `graph <workflow_name>` to see a workflow's graph
- Type `execute <workflow_name> <input>` to run a workflow
- Type `help` for more information

Let's get started!
        """
    ).send()


@cl.on_message
async def main(message: cl.Message):
    """Handle user messages."""
    content = message.content.strip().lower()

    # List workflows
    if content == "workflows" or content == "list":
        workflows = workflow_manager.get_workflow_list()
        if not workflows:
            await cl.Message(
                content="**No workflows available.**\n\nPlease set GEMINI_API_KEY in your .env file to initialize workflows."
            ).send()
            return

        workflow_list = "\n".join([f"- **{w}**" for w in workflows])
        await cl.Message(
            content=f"## Available Workflows\n\n{workflow_list}\n\nUse `graph <workflow_name>` to see a workflow's structure, or `execute <workflow_name> <input>` to run one."
        ).send()
        return

    # Show workflow graph
    if content.startswith("graph "):
        workflow_name = content.replace("graph ", "").strip()
        graph = workflow_manager.get_workflow_graph(workflow_name)

        if graph == "Workflow not found":
            await cl.Message(
                content=f"Workflow '{workflow_name}' not found. Use `workflows` to see available workflows."
            ).send()
            return

        # Format as Mermaid code block
        mermaid_content = f"```mermaid\n{graph}\n```"
        await cl.Message(
            content=f"## Workflow Graph: {workflow_name}\n\n{mermaid_content}"
        ).send()
        return

    # Execute workflow
    if content.startswith("execute "):
        parts = content.replace("execute ", "").strip().split(" ", 1)
        if len(parts) < 1:
            await cl.Message(
                content='Usage: `execute <workflow_name> <input_data>`\n\nExample: `execute approval {"content": "Review this document"}`'
            ).send()
            return

        workflow_name = parts[0]
        input_data = parts[1] if len(parts) > 1 else "{}"

        # Show that we're executing
        msg = cl.Message(content=f"Executing **{workflow_name}** workflow...")
        await msg.send()

        # Execute
        result = workflow_manager.execute_workflow(workflow_name, input_data)

        if not result["success"]:
            await cl.Message(
                content=f"**Error:** {result.get('error', 'Unknown error')}"
            ).send()
            return

        # Format result
        status = result["status"]
        output = result["result"]

        result_text = f"""
## Execution Result: {status}

**Workflow:** {workflow_name}

**Output:**
```json
{json.dumps(output, indent=2, default=str)}
```
        """

        if result.get("errors"):
            result_text += f"\n**Errors:**\n{json.dumps(result['errors'], indent=2)}"

        await cl.Message(content=result_text).send()
        return

    # Help command
    if content == "help":
        help_text = """
## Commands

- `workflows` or `list` - Show all available workflows
- `graph <workflow_name>` - Display workflow graph (Mermaid diagram)
- `execute <workflow_name> <input>` - Execute a workflow
- `help` - Show this help message

## Examples

```
workflows
graph approval
execute approval {"content": "Review this document"}
execute parallel {"task": "Analyze AI, ML, and NLP"}
```

## Workflow Types

- **Approval**: Requires human approval at review stage
- **Parallel**: Multiple agents work simultaneously
- **Iterative**: Refines output until quality is met
- **Conditional**: Routes based on analysis
        """
        await cl.Message(content=help_text).send()
        return

    # Default response
    await cl.Message(
        content="""
I didn't understand that command. Here are the available commands:

- `workflows` - List all workflows
- `graph <workflow_name>` - Show workflow graph
- `execute <workflow_name> <input>` - Execute a workflow
- `help` - Show help

Type `help` for more information.
        """
    ).send()


@cl.action_callback("execute_workflow")
async def on_action(action):
    """Handle action callbacks."""
    workflow_name = action.value.get("workflow")
    input_data = action.value.get("input", "{}")

    msg = cl.Message(content=f"Executing **{workflow_name}** workflow...")
    await msg.send()

    result = workflow_manager.execute_workflow(workflow_name, input_data)

    if result["success"]:
        await cl.Message(
            content=f"**Status:** {result['status']}\n\n**Result:**\n```json\n{json.dumps(result['result'], indent=2, default=str)}\n```"
        ).send()
    else:
        await cl.Message(
            content=f"**Error:** {result.get('error', 'Unknown error')}"
        ).send()
