"""A runnable, local-only example for an open-source maintainer workflow."""
import argparse
import json
from dataclasses import asdict

from .authority_router import AuthorityRouter
from .coordination import InMemoryCoordinationBackend, WorkerIdentity, ClaimDisposition
from .evidence_aggregator import EvidenceAggregator, EvidenceType
from .run_registry import AgentRunRegistry, RunStatus
from .scope_guard import validate_scope
from .task_dag import TaskDAG


def demo():
    # All sample identities and task data are fictional. No repository is modified.
    registry = AgentRunRegistry()
    evidence = EvidenceAggregator(registry)
    dag = TaskDAG("example-project", registry)
    dag.add_node("review", "REVIEW", "example-approval")
    dag.add_node("release", "RELEASE", "example-release-approval", dependencies=["review"])
    backend = InMemoryCoordinationBackend()
    worker = WorkerIdentity("worker-1", "session-1", ["python"])
    backend.register_worker(worker)
    result = backend.try_claim("review", worker, ttl_seconds=30)
    if result.disposition != ClaimDisposition.ACQUIRED:
        raise RuntimeError("demo could not acquire coordination lease")
    lease = result.lease
    run = registry.create_run("example-project", "REVIEW", "example-approval", "example-controller", "local-demo")
    dag.associate_run("review", run.run_id)
    registry.transition(run.run_id, RunStatus.STARTING)
    registry.transition(run.run_id, RunStatus.RUNNING)
    scope = validate_scope(["docs/guide.md"], {"paths": ["docs"], "forbidden_paths": ["docs/private"]})
    evidence.record_evidence(run.run_id, "REVIEW", "example-project", EvidenceType.OBSERVATION,
                             "demo", "Checked a fictional changed-path list", payload=scope.to_dict())
    if not scope.is_valid:
        raise RuntimeError("demo path check failed")
    if not backend.release("review", worker.worker_id, worker.session_id, lease.lease_id, lease.generation):
        raise RuntimeError("demo lease release failed")
    registry.transition(run.run_id, RunStatus.COMPLETED)
    decision = AuthorityRouter().route_decision("example-release", "production_deploy", "Release", "Human decision required")
    return {
        "example_only": True,
        "scope": scope.to_dict(),
        "progress": dag.compute_progress(),
        "eligible_for_review": [node.node_id for node in dag.get_eligible_nodes()],
        "release": {"category": decision.category.value, "human_required": not decision.can_autonomously_resolve},
        "summary": asdict(evidence.generate_project_summary("example-project")),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["demo"])
    parser.parse_args()
    print(json.dumps(demo(), indent=2))


if __name__ == "__main__":
    main()
