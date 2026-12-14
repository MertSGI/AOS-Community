# Runnable examples

From a checkout with Python 3.12+, install the package locally:

```sh
python -m pip install .
python examples/sqlite_worker_leases.py
python examples/journal_recovery.py
python -m aos_community demo
```

- **SQLite worker leases:** two local backend instances compete for one task; the first lease owner releases it and a new lease generation prevents a stale release.
- **Journal recovery:** a second registry reconstructs a run waiting for human review using the local journal. A simulated release request still requires human authorization.
- **Built-in demo:** links a task graph, lexical scope check, lease and evidence observation.

All data is fictional. Each file-based example uses a temporary directory that is cleaned up automatically. The examples do not contact providers, modify repositories, or authenticate users.
