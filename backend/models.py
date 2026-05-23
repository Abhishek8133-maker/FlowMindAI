"""
Data models for the LangGraph Workflow Orchestration Agent.
"""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, TypedDict

from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field


class WorkflowStatus(str, Enum):
    """Status of a workflow execution."""

    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class NodeStatus(str, Enum):
    """Status of a workflow node."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class WorkflowState(TypedDict):
    """State that flows through the LangGraph workflow."""

    messages: List[BaseMessage]
    data: Dict[str, Any]
    metadata: Dict[str, Any]
    current_step: str
    completed_steps: List[str]
    errors: List[str]
    human_input: Optional[Dict[str, Any]]
    approval_status: Optional[str]
    iteration_count: int


class WorkflowExecution(BaseModel):
    """Represents a workflow execution instance."""

    id: str
    workflow_name: str
    status: WorkflowStatus = WorkflowStatus.PENDING
    state: Dict[str, Any] = Field(default_factory=dict)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    checkpoint_id: Optional[str] = None
    node_history: List[Dict[str, Any]] = Field(default_factory=list)


class WorkflowNode(BaseModel):
    """Represents a node in a workflow."""

    id: str
    name: str
    node_type: str
    status: NodeStatus = NodeStatus.PENDING
    input_data: Dict[str, Any] = Field(default_factory=dict)
    output_data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time: Optional[float] = None


class WorkflowDefinition(BaseModel):
    """Definition of a workflow."""

    name: str
    description: str
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    entry_point: str
    exit_points: List[str]
    created_at: datetime = Field(default_factory=datetime.now)


class Checkpoint(BaseModel):
    """Workflow checkpoint for recovery."""

    id: str
    workflow_id: str
    state: Dict[str, Any]
    node_id: str
    created_at: datetime = Field(default_factory=datetime.now)
