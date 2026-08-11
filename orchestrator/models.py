from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class StageStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


class NodeRiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AuditRecord(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    node_id: str
    timestamp: datetime = Field(default_factory=utc_now)
    action: str
    status: StageStatus
    inputs: Dict[str, Any] = Field(default_factory=dict)
    outputs: Dict[str, Any] = Field(default_factory=dict)
    decision_rationale: str
    lineage_parent_ids: List[str] = Field(default_factory=list)


class PolicyEvaluationResult(BaseModel):
    passed: bool
    policy_name: str
    violations: List[str] = Field(default_factory=list)
    remediation_suggestion: Optional[str] = None


class ExecutionContext(BaseModel):
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    project_name: str
    shared_data: Dict[str, Any] = Field(default_factory=dict)
    node_outputs: Dict[str, Dict[str, Any]] = Field(default_factory=dict)
    audit_trail: List[AuditRecord] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(
        default_factory=lambda: {
            "retry_count": 0,
            "rollback_count": 0,
            "stage_latencies": {},
            "start_time": datetime.now(timezone.utc).isoformat(),
        }
    )