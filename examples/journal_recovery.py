"""Reconstruct a local review's state from a JSONL journal after restart."""
from pathlib import Path
from tempfile import TemporaryDirectory

from aos_community.run_registry import AgentRunRegistry, FileRunJournal, RunStatus
from aos_community.authority_router import AuthorityRouter


def run_example():
    with TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "run-journal.jsonl")
        original = AgentRunRegistry(FileRunJournal(path))
        run = original.create_run("example", "REVIEW", "review-42",
                                  "controller", "local-example")
        original.transition(run.run_id, RunStatus.STARTING)
        original.transition(run.run_id, RunStatus.RUNNING)
        original.transition(run.run_id, RunStatus.WAITING_HUMAN)

        restarted = AgentRunRegistry(FileRunJournal(path))
        reconstructed = restarted.get_run(run.run_id)
        assert reconstructed is not None
        assert reconstructed.status is RunStatus.WAITING_HUMAN
        decision = AuthorityRouter().route_decision(
            "release-42", "production_deploy", "Release",
            "A separate human decision is required.")
        return {"reconstructed_state": reconstructed.status.value,
                "human_required": reconstructed.human_input_required,
                "release_requires_human": not decision.can_autonomously_resolve}


if __name__ == "__main__":
    import json
    print(json.dumps(run_example(), indent=2))
