# Quick start

From a reviewed candidate checkout, create a Python 3.11–3.13 environment and
install locally.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install .
rage-guard examples --strict --format json
```

On Windows, use `.venv\Scripts\python.exe -m pip install .` and invoke
`.venv\Scripts\rage-guard.exe`. Native Windows and macOS certification is
pending. See the readiness report for the verified platform matrix.

Scan a migration directory first. For a catalog audit, ask the database owner
for a dedicated login and verified TLS connection configuration. Load the
connection through your secret manager into `RAGE_GUARD_DATABASE_URL`.

```sh
rage-guard ./supabase/migrations --database --schema public --strict --format sarif --output ./rage-guard.sarif
```

Keep the output outside the scanned directory. Exit 1 identifies findings
at or above the threshold and exit 2 indicates incomplete coverage or an
error. Review findings in context before changing policies.
