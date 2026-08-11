from __future__ import annotations
import asyncio
import datetime
import time
from typing import Any, Callable, Coroutine, Dict, List, Optional, Set
import structlog

from orchestrator.models import (
    ExecutionContext,
    NodeRiskLevel,
    PolicyEvaluationResult,
    StageStatus,
)
from orchestrator.audit import AuditTracker
from orchestrator.policies import PolicyEngine

logger = structlog.get_logger("sdlc.orchestrator.engine")


class SDLCNode:
    def __init__(
            self,
            node_id: str,
            name: str,
            handler: Callable[[ExecutionContext], Coroutine[Any, Any, Dict[str, Any]]],
            dependencies: Optional[List[str]] = None,
            risk_level: NodeRiskLevel = NodeRiskLevel.LOW,
            requires_human_approval: bool = False,
            max_retries: int = 3,
            rollback_handler: Optional[Callable[[ExecutionContext], Coroutine[Any, Any, None]]] = None,
    ):
        self.node_id = node_id
        self.name = name
        self.handler = handler
        self.dependencies = dependencies or []
        self.risk_level = risk_level
        self.requires_human_approval = requires_human_approval
        self.max_retries = max_retries
        self.rollback_handler = rollback_handler
        self.status = StageStatus.PENDING


class SDLCOrchestrator:
    def __init__(self, context: ExecutionContext):
        self.context = context
        self.nodes: Dict[str, SDLCNode] = {}
        self.audit = AuditTracker()
        self.approval_hooks: Dict[str, asyncio.Event] = {}
        self.approval_decisions: Dict[str, bool] = {}

    def add_node(self, node: SDLCNode) -> None:
        self.nodes[node.node_id] = node

    def provide_human_approval(self, node_id: str, approved: bool) -> None:
        self.approval_decisions[node_id] = approved
        if node_id in self.approval_hooks:
            self.approval_hooks[node_id].set()

    async def execute_graph(self) -> ExecutionContext:
        completed_nodes: Set[str] = set()
        failed_nodes: Set[str] = set()

        while len(completed_nodes) + len(failed_nodes) < len(self.nodes):
            executable = [
                node for node in self.nodes.values()
                if node.status == StageStatus.PENDING
                   and all(dep in completed_nodes for dep in node.dependencies)
            ]

            if not executable and not any(n.status == StageStatus.RUNNING for n in self.nodes.values()):
                break

            tasks = [self._execute_node(node, completed_nodes, failed_nodes) for node in executable]
            if tasks:
                await asyncio.gather(*tasks)

        if failed_nodes:
            logger.error("sdlc_pipeline_failed", failed_nodes=list(failed_nodes))
        else:
            logger.info("sdlc_pipeline_success", workflow_id=self.context.workflow_id)

        return self.context

    async def _execute_node(self, node: SDLCNode, completed: Set[str], failed: Set[str]) -> None:
        start_t = time.perf_counter()
        node.status = StageStatus.RUNNING

        # 1. Entry Gates & HITL Checkpoints
        if node.requires_human_approval:
            node.status = StageStatus.WAITING_APPROVAL
            self.audit.record_transition(
                self.context, node.node_id, "REQUEST_APPROVAL", node.status,
                {"risk_level": node.risk_level.value}, {},
                f"Node {node.node_id} has risk {node.risk_level.value}; requiring human review.",
                node.dependencies
            )
            evt = asyncio.Event()
            self.approval_hooks[node.node_id] = evt
            await evt.wait()
            if not self.approval_decisions.get(node.node_id, False):
                node.status = StageStatus.BLOCKED
                failed.add(node.node_id)
                self.audit.record_transition(
                    self.context, node.node_id, "REJECT_APPROVAL", node.status,
                    {}, {}, "Human reviewer rejected execution checkpoint.", node.dependencies
                )
                return

        # 2. Execution Loop with Bounded Retries
        attempts = 0
        success = False
        last_error = None
        outputs = {}

        while attempts < node.max_retries and not success:
            attempts += 1
            try:
                outputs = await node.handler(self.context)

                # Automated Static Policy Gates
                if "code_artifacts" in outputs:
                    policy_res = PolicyEngine.evaluate_security_policy(outputs["code_artifacts"])
                    if not policy_res.passed:
                        raise ValueError(f"Security Policy Violations: {'; '.join(policy_res.violations)}")

                self.context.node_outputs[node.node_id] = outputs
                success = True
                node.status = StageStatus.COMPLETED
                completed.add(node.node_id)
                self.audit.record_transition(
                    self.context, node.node_id, "EXECUTE_STAGE", node.status,
                    {"attempt": attempts}, outputs, f"Successfully executed stage on attempt {attempts}",
                    node.dependencies
                )
            except Exception as e:
                last_error = str(e)
                self.context.metrics["retry_count"] += 1
                logger.warn("stage_attempt_failed", node_id=node.node_id, attempt=attempts, error=str(e))
                if attempts < node.max_retries:
                    await self._dynamic_replan_remediation(node, str(e))

        # 3. Fallback & Rollback Handling
        if not success:
            node.status = StageStatus.FAILED
            failed.add(node.node_id)
            self.context.metrics["rollback_count"] += 1
            self.audit.record_transition(
                self.context, node.node_id, "STAGE_FAILURE", node.status,
                {"attempts": attempts}, {"error": last_error},
                f"Stage failed after {attempts} attempts. Executing rollback.", node.dependencies
            )
            if node.rollback_handler:
                await node.rollback_handler(self.context)

        latency = time.perf_counter() - start_t
        self.context.metrics["stage_latencies"][node.node_id] = latency

    async def _dynamic_replan_remediation(self, node: SDLCNode, error_msg: str) -> None:
        """Injects contextual remediation into shared state to recondition the next retry attempt."""
        logger.info("dynamic_replanning_triggered", node_id=node.node_id, error=error_msg)
        self.context.shared_data[f"remediation_{node.node_id}"] = {
            "failed_reason": error_msg,
            "action": "Inject strict boundary constraints and parameter validation.",
            "timestamp": datetime.datetime.utcnow().isoformat()
        }