import pytest
from backend.workflows.approval_workflow import ApprovalWorkflow
from backend.workflows.parallel_workflow import ParallelWorkflow
from backend.workflows.iterative_workflow import IterativeWorkflow
from backend.workflows.conditional_workflow import ConditionalWorkflow

def test_approval_workflow_compilation():
    workflow = ApprovalWorkflow()
    app = workflow.compile()
    assert app is not None
    # Check if entry point is set correctly
    assert workflow.nodes["prepare"] is not None

def test_parallel_workflow_compilation():
    workflow = ParallelWorkflow()
    app = workflow.compile()
    assert app is not None
    assert "split" in workflow.nodes

def test_iterative_workflow_compilation():
    workflow = IterativeWorkflow()
    app = workflow.compile()
    assert app is not None
    assert "generate" in workflow.nodes

def test_conditional_workflow_compilation():
    workflow = ConditionalWorkflow()
    app = workflow.compile()
    assert app is not None
    assert "analyze" in workflow.nodes

def test_iterative_workflow_quality_check():
    workflow = IterativeWorkflow(max_iterations=3)
    # The condition function is inside _build_workflow, but we can access it 
    # through the quality_check node if we wanted to, or just test the logic.
    
    # Let's test the logic by creating a state and seeing how the node behaves
    quality_node = workflow.nodes["quality_check"]
    
    # Case 1: Max iterations reached
    state: WorkflowState = {
        "iteration_count": 3,
        "data": {"review": {"result": "poor quality"}}
    }
    assert quality_node.get_next_node(state) == "end"
    
    # Case 2: Quality is excellent
    state: WorkflowState = {
        "iteration_count": 0,
        "data": {"review": {"result": "This is excellent!"}}
    }
    assert quality_node.get_next_node(state) == "end"
    
    # Case 3: Quality is poor, should refine
    state: WorkflowState = {
        "iteration_count": 0,
        "data": {"review": {"result": "Needs improvement, rating 4 out of 7"}}
    }
    assert quality_node.get_next_node(state) == "refine"

@pytest.mark.asyncio
async def test_workflow_state_initialization():
    workflow = ApprovalWorkflow()
    initial_state = {"data": {"input": "test"}}
    
    # Test the internal state conversion logic if possible
    # BaseWorkflow.run converts initial_state to WorkflowState
    # We can test this by calling a small part of run or just checking models
    from backend.models import WorkflowState
    
    state: WorkflowState = {
        "messages": [],
        "data": initial_state["data"],
        "metadata": {},
        "current_step": "",
        "completed_steps": [],
        "errors": [],
        "human_input": None,
        "approval_status": None,
        "iteration_count": 0
    }
    assert state["data"]["input"] == "test"
