"""Unit tests for Task DAG (R4)."""

import pytest
from aos_community.run_registry import AgentRunRegistry, RunStatus
from aos_community.task_dag import TaskDAG, NodeGateType


def test_dag_dependency_and_eligibility():
    registry = AgentRunRegistry()
    dag = TaskDAG("demo-project", registry)

    node_ui = dag.add_node("DEMO_UI", "UI_DEV", "AUTH-1")
    node_backend = dag.add_node("DEMO_BACKEND", "BACKEND_DEV", "AUTH-2")
    node_rev = dag.add_node(
        "FINAL_DEMO_REVIEW",
        "REVIEW",
        "AUTH-3",
        dependencies=["DEMO_UI", "DEMO_BACKEND"],
        gate_type=NodeGateType.HUMAN_APPROVAL,
    )

    # Initially, DEMO_UI and DEMO_BACKEND are eligible
    eligible = [n.node_id for n in dag.get_eligible_nodes()]
    assert set(eligible) == {"DEMO_UI", "DEMO_BACKEND"}
    assert dag.compute_progress() == 0.0

    # Start and complete UI work
    run_ui = registry.create_run("demo-project", "UI_DEV", "AUTH-1", "ctrl", "antigravity")
    registry.transition(run_ui.run_id, RunStatus.STARTING)
    registry.transition(run_ui.run_id, RunStatus.RUNNING)
    registry.transition(run_ui.run_id, RunStatus.COMPLETED)
    dag.associate_run("DEMO_UI", run_ui.run_id)

    # FINAL_DEMO_REVIEW is STILL NOT eligible because backend work is not completed
    assert not dag.is_eligible_to_run("FINAL_DEMO_REVIEW")
    assert dag.compute_progress() == 33.33

    # Complete backend work
    run_backend = registry.create_run("demo-project", "BACKEND_DEV", "AUTH-2", "ctrl", "antigravity")
    registry.transition(run_backend.run_id, RunStatus.STARTING)
    registry.transition(run_backend.run_id, RunStatus.RUNNING)
    registry.transition(run_backend.run_id, RunStatus.COMPLETED)
    dag.associate_run("DEMO_BACKEND", run_backend.run_id)

    # Now FINAL_DEMO_REVIEW is eligible!
    assert dag.is_eligible_to_run("FINAL_DEMO_REVIEW")
    assert dag.compute_progress() == 66.67
