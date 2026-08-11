import pytest
import asyncio
from orchestrator.engine import SDLCOrchestrator, SDLCNode
from orchestrator.models import ExecutionContext, NodeRiskLevel, StageStatus

@pytest.mark.asyncio
async def test_orchestrator_full_lifecycle_with_human_gate():
    ctx = ExecutionContext(project_name="URL Shortener Greenfield")
    engine = SDLCOrchestrator(ctx)

    async def stage_requirements(c: ExecutionContext):
        return {"parsed_spec": {"endpoints": ["/shorten", "/{code}"]}}

    async def stage_security_gate(c: ExecutionContext):
        return {"code_artifacts": {"main.py": "def safe_function(): pass"}}

    async def stage_deploy(c: ExecutionContext):
        return {"deployed_version": "v1.0.0"}

    # Register Nodes
    engine.add_node(SDLCNode("req", "Requirements", stage_requirements))
    engine.add_node(SDLCNode("sec", "Security Check", stage_security_gate, dependencies=["req"]))
    engine.add_node(SDLCNode(
        "deploy", "Deploy", stage_deploy,
        dependencies=["sec"],
        risk_level=NodeRiskLevel.HIGH,
        requires_human_approval=True
    ))

    # Background runner
    exec_task = asyncio.create_task(engine.execute_graph())

    # Wait for approval request state
    await asyncio.sleep(0.05)
    assert engine.nodes["deploy"].status == StageStatus.WAITING_APPROVAL

    # Provide Human-In-The-Loop Approval
    engine.provide_human_approval("deploy", True)
    completed_ctx = await exec_task

    assert engine.nodes["deploy"].status == StageStatus.COMPLETED
    assert completed_ctx.node_outputs["deploy"]["deployed_version"] == "v1.0.0"
    assert len(completed_ctx.audit_trail) >= 4