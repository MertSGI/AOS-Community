import pytest

from aos_community.authority_router import AuthorityRouter
from aos_community.context_pack import build_context_pack
from aos_community.evidence_aggregator import EvidenceAggregator, EvidenceType
from aos_community.run_registry import AgentRunRegistry, FileRunJournal, RunStatus
from aos_community.scope_guard import validate_scope
from aos_community.task_dag import TaskDAG
from aos_community.__main__ import demo


@pytest.mark.parametrize("path", ["docs/../secrets.txt", "/docs/a", "C:/docs/a", "docs//a", "docs/./a", "docs/private/key", "docs\\..\\config"])
def test_ambiguous_and_forbidden_paths_rejected(path):
    assert not validate_scope([path], {"paths": ["docs"], "forbidden_paths": ["docs/private"]}).is_valid


def test_scope_boundary():
    scope = {"paths": ["docs/"], "forbidden_paths": ["docs/private"]}
    assert validate_scope(["docs/guide.md"], scope).is_valid
    assert not validate_scope(["docs-old/guide.md"], scope).is_valid
    assert not validate_scope(["docs/guide.md"], {"paths": "docs"}).is_valid


def test_unknown_decision_requires_human_review():
    assert not AuthorityRouter().route_decision("d", "unknown", "", "").can_autonomously_resolve


def test_wrong_project_cannot_attach_run_or_evidence():
    registry = AgentRunRegistry()
    foreign = registry.create_run("foreign", "REVIEW", "a", "c", "local")
    dag = TaskDAG("local", registry)
    dag.add_node("node", "REVIEW", "a")
    with pytest.raises(ValueError):
        dag.associate_run("node", foreign.run_id)
    with pytest.raises(ValueError):
        EvidenceAggregator(registry).record_evidence(foreign.run_id, "REVIEW", "local", EvidenceType.OBSERVATION, "p", "title")


def test_metadata_does_not_replace_identity():
    registry = AgentRunRegistry()
    run = registry.create_run("demo", "REVIEW", "a", "c", "local", run_id="id")
    with pytest.raises(ValueError):
        registry.create_run("demo", "REVIEW", "a", "c", "local", run_id="id")
    with pytest.raises(ValueError):
        registry.update_run_metadata(run.run_id, {"project_id": "other"})
    assert run.project_id == "demo"


def test_human_hold_status_cleared_with_replay(tmp_path):
    path = tmp_path / "runs.jsonl"
    registry = AgentRunRegistry(FileRunJournal(str(path)))
    run = registry.create_run("demo", "REVIEW", "a", "c", "local")
    registry.transition(run.run_id, RunStatus.STARTING)
    registry.transition(run.run_id, RunStatus.RUNNING)
    registry.transition(run.run_id, RunStatus.WAITING_HUMAN)
    assert run.human_input_required
    registry.transition(run.run_id, RunStatus.RUNNING)
    assert not run.human_input_required
    restarted = AgentRunRegistry(FileRunJournal(str(path))).get_run(run.run_id)
    assert restarted.status == RunStatus.RUNNING and not restarted.human_input_required


def test_waiting_run_is_not_eligible_for_duplicate_submission():
    registry = AgentRunRegistry()
    dag = TaskDAG("demo", registry)
    dag.add_node("n", "REVIEW", "a")
    run = registry.create_run("demo", "REVIEW", "a", "c", "local")
    dag.associate_run("n", run.run_id)
    assert not dag.is_eligible_to_run("n")
    registry.transition(run.run_id, RunStatus.STARTING)
    registry.transition(run.run_id, RunStatus.RUNNING)
    registry.transition(run.run_id, RunStatus.WAITING_HUMAN)
    assert not dag.is_eligible_to_run("n")


def test_context_rejects_non_hex_identifiers():
    with pytest.raises(ValueError):
        build_context_pack(objective_id="o", authority_id="a", source_sha="z"*40, workspace_fingerprint="b"*64, checkpoint_id="c")
    pack = build_context_pack(objective_id="o", authority_id="a", source_sha="a"*40, workspace_fingerprint="b"*64, checkpoint_id="c")
    assert len(pack["context_fingerprint"]) == 64


def test_demo_requires_human_release():
    result = demo()
    assert result["example_only"] is True
    assert result["scope"]["is_valid"]
    assert result["progress"] == 50.0
    assert result["release"]["human_required"] is True
