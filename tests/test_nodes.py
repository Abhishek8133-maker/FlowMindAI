import pytest
from backend.nodes.llm_node import LLMNode
from backend.nodes.approval_node import ApprovalNode
from backend.agents.base_agent import BaseAgent
from backend.models import WorkflowState

def test_llm_node_execution(mock_llm_response):
    # Setup
    agent = BaseAgent()
    node = LLMNode(
        node_id="test_llm",
        name="Test LLM Node",
        agent=agent,
        prompt_template="Test {data}"
    )
    
    state: WorkflowState = {
        "messages": [],
        "data": {"data": "input"},
        "metadata": {},
        "current_step": "",
        "completed_steps": [],
        "errors": [],
        "human_input": None,
        "approval_status": None,
        "iteration_count": 0
    }
    
    # Execute
    updated_state = node.execute(state)
    
    # Assert
    assert "test_llm" in updated_state["data"]
    assert updated_state["data"]["test_llm"]["result"] == "Mocked LLM Response"
    assert "test_llm" in updated_state["completed_steps"]

def test_approval_node_execution():
    # Setup
    node = ApprovalNode(
        node_id="test_approval",
        name="Test Approval",
        approval_message="Approve this?"
    )
    
    state: WorkflowState = {
        "messages": [],
        "data": {},
        "metadata": {},
        "current_step": "",
        "completed_steps": [],
        "errors": [],
        "human_input": None,
        "approval_status": None,
        "iteration_count": 0
    }
    
    # Execute
    updated_state = node.execute(state)
    
    # Assert
    assert updated_state["approval_status"] == "pending"
    assert updated_state["human_input"]["message"] == "Approve this?"
    assert "test_approval" in updated_state["completed_steps"]

from backend.nodes.conditional_node import ConditionalNode

def test_approval_node_process():
    node = ApprovalNode(
        node_id="test_approval",
        name="Test Approval",
        approval_message="Approve this?"
    )
    
    state: WorkflowState = {"approval_status": "pending"}
    
    # Test Approve
    state = node.process_approval(state, approved=True)
    assert state["approval_status"] == "approved"
    assert node.should_continue(state) is True
    
    # Test Reject
    state = node.process_approval(state, approved=False)
    assert state["approval_status"] == "rejected"
    assert node.should_continue(state) is False

def test_conditional_node_execution():
    # Setup
    def condition_func(state):
        return "path_a" if state["data"].get("input") == "a" else "path_b"
        
    node = ConditionalNode(
        node_id="test_conditional",
        name="Test Conditional",
        condition_func=condition_func
    )
    
    state: WorkflowState = {
        "messages": [],
        "data": {"input": "a"},
        "metadata": {},
        "current_step": "",
        "completed_steps": [],
        "errors": [],
        "human_input": None,
        "approval_status": None,
        "iteration_count": 0
    }
    
    # Execute
    updated_state = node.execute(state)
    
    # Assert
    assert updated_state["data"]["test_conditional_route"] == "path_a"
    assert node.get_next_node(updated_state) == "path_a"
    
    # Test path B
    state["data"]["input"] = "b"
    assert node.get_next_node(state) == "path_b"
