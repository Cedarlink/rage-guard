# Reproducing verification
Run only against a disposable database. These tests create/drop schemas and
roles. Never use customer databases.

Linux/macOS with Docker:
```sh
docker run -d --name rage-guard-test -e POSTGRES_HOST_AUTH_METHOD=trust -p 127.0.0.1:55432:5432 postgres:17
# Wait for pg_isready to succeed before running tests.
docker exec rage-guard-test pg_isready -U postgres
RAGE_GUARD_TEST_DATABASE_URL=postgresql://postgres@127.0.0.1:55432/postgres .venv/bin/python -m pytest -q
docker rm -fv rage-guard-test
```

Trust authentication is restricted to this temporary loopback instance;
never use this configuration for a shared or remotely accessible database.
PowerShell: set $env:RAGE_GUARD_TEST_DATABASE_URL to the disposable connection
string and use .venv\Scripts\python -m pytest.

The platform CI runs unit/CLI tests on Linux, Windows and macOS. Live database
CI runs Python 3.11–3.13 with PostgreSQL 15–17 on Linux. A configured matrix
is not a recorded passing result. Inspect the readiness report for what ran.

Security/build tools:
```sh
python -m pip install --upgrade pip
python -m pip install pip-audit bandit twine build detect-secrets
pip-audit
bandit -r src
python -m build
twine check dist/*
```

Keep scanner reports outside the source tree. Treat entropy findings as review
signals and redact values. Audit dependencies again immediately before release.

## Real Supabase probe
Against a disposable Supabase database initialized with the official roles and
auth.uid(), set RAGE_GUARD_TEST_DATABASE_URL and run:
```sh
python scripts/verify_supabase.py
```
This creates/drops rg_supabase_specific and rg_supabase_reader. It checks real
auth.uid() JWT interpretation, authenticated row isolation and low-privilege
catalog auditing. Do not use shared or production databases.

The recorded test used supabase/postgres:15.8.1.085 with official initialization
migrations. Docker VFS copy amplification exceeded this workspace's capacity;
a digest-verified flattened/exported root filesystem was run under PRoot 5.4.0.
The database listened only on loopback and was shut down after verification.
See verification/supabase.json for manifest digest and exact interpreter runs.
