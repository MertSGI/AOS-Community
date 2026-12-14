"""Two controller processes can coordinate a local task through SQLite.

The two backend instances below share one temporary local database, without
network access, agents, repository checkout, or external service credentials.
"""
from pathlib import Path
from tempfile import TemporaryDirectory

from aos_community.coordination import ClaimDisposition, WorkerIdentity
from aos_community.coordination_sqlite import SQLiteCoordinationBackend


def run_example():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "leases.db"
        controller_a = SQLiteCoordinationBackend(path)
        controller_b = SQLiteCoordinationBackend(path)
        worker_a = WorkerIdentity("worker-a", "session-a", ["python"])
        worker_b = WorkerIdentity("worker-b", "session-b", ["python"])
        controller_a.register_worker(worker_a)
        controller_b.register_worker(worker_b)

        first = controller_a.try_claim("review-42", worker_a, 30)
        competing = controller_b.try_claim("review-42", worker_b, 30)
        assert first.disposition is ClaimDisposition.ACQUIRED
        assert competing.disposition is ClaimDisposition.HELD_BY_OTHER
        epoch = first.lease
        assert epoch is not None
        assert controller_a.release("review-42", worker_a.worker_id,
                                    worker_a.session_id, epoch.lease_id,
                                    epoch.generation)
        second = controller_b.try_claim("review-42", worker_b, 30)
        assert second.disposition is ClaimDisposition.ACQUIRED
        assert second.lease is not None
        assert second.lease.generation > epoch.generation
        assert not controller_a.release("review-42", worker_a.worker_id,
                                        worker_a.session_id, epoch.lease_id,
                                        epoch.generation)
        return {"first": first.disposition.value,
                "competing": competing.disposition.value,
                "handoff": second.disposition.value,
                "stale_release_blocked": True}


if __name__ == "__main__":
    import json
    print(json.dumps(run_example(), indent=2))
