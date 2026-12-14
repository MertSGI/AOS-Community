"""Execute the published examples using the same interpreter as the test suite."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(filename):
    process = subprocess.run([sys.executable, str(ROOT / "examples" / filename)],
                             check=True, capture_output=True, text=True, cwd=ROOT)
    return json.loads(process.stdout)


def test_sqlite_lease_example():
    result = run("sqlite_worker_leases.py")
    assert result == {"first": "ACQUIRED", "competing": "HELD_BY_OTHER",
                      "handoff": "ACQUIRED", "stale_release_blocked": True}


def test_journal_recovery_example():
    result = run("journal_recovery.py")
    assert result == {"reconstructed_state": "WAITING_HUMAN", "human_required": True,
                      "release_requires_human": True}
