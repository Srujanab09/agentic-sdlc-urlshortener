import structlog
from typing import Dict, Any, List
from orchestrator.models import AuditRecord, StageStatus, ExecutionContext

logger = structlog.get_logger("sdlc.orchestrator.audit")

class AuditTracker:
    def __init__(self):
        self._records: List[AuditRecord] = []

    def record_transition(
        self,
        context: ExecutionContext,
        node_id: str,
        action: str,
        status: StageStatus,
        inputs: Dict[str, Any],
        outputs: Dict[str, Any],
        rationale: str,
        parent_ids: List[str]
    ) -> AuditRecord:
        rec = AuditRecord(
            node_id=node_id,
            action=action,
            status=status,
            inputs=inputs,
            outputs=outputs,
            decision_rationale=rationale,
            lineage_parent_ids=parent_ids
        )
        self._records.append(rec)
        context.audit_trail.append(rec)
        logger.info(
            "sdlc_transition_recorded",
            workflow_id=context.workflow_id,
            node_id=node_id,
            status=status.value,
            rationale=rationale
        )
        return rec

    def get_lineage(self, node_id: str) -> List[AuditRecord]:
        lineage = []
        target_ids = {node_id}
        for rec in reversed(self._records):
            if rec.node_id in target_ids:
                lineage.append(rec)
                target_ids.update(rec.lineage_parent_ids)
        return list(reversed(lineage))