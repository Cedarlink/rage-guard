# Exact external verification still required
No native macOS or Windows runner is attached to this task. Linux execution,
wheel downloads, Wine and cross-compilation do not substitute for native runs.

Transfer the final candidate archive and SHA256SUMS to:
- macOS ARM64 host, Python 3.11, 3.12 and 3.13.
- Windows x64 host, Python 3.11, 3.12 and 3.13, with Developer Mode/symlink
  privileges enabled so filesystem security tests actually execute.

For each interpreter: create a clean environment, install .[dev], run
python -m pytest -q -k "not integration and not live", build wheel/sdist,
install the wheel in a second clean environment, run rage-guard --help,
--version, and an example scan in JSON/Markdown/SARIF including --output.
Record OS build, architecture, interpreter/dependency versions, exit codes,
test totals and skipped tests, and artifact SHA-256. No unexplained skip
counts as a passed security check. The provided platforms.yml configures
these native test runners, but has not executed on GitHub.

Use dedicated database fixtures only if adding native database-client
integration runs. Never supply production credentials. Supabase local
database-engine verification does not claim API/Auth/Storage/Realtime or
hosted TLS/pooler coverage; those require their own dedicated fixtures.

## Native live database cells

For full cross-platform certification, run all nine combinations of Python
3.11/3.12/3.13 and PostgreSQL 15/16/17 **on each** macOS ARM64 and Windows x64
host. Use disposable databases created by the verification operator. The CLI
and native dependency wheels must execute on the specified host. Record the
database server OS separately. The portable platform workflow runs the native
offline portion. GitHub Actions service containers require Linux runners, so
the native live portion needs a preprovisioned disposable database.

On macOS, for each Python and PostgreSQL version:

```sh
python --version
uname -m
python -m pip install '.[dev]'
# Load RAGE_GUARD_TEST_DATABASE_URL from the disposable fixture's secret store.
python -m pytest -q -ra
python -m build
python scripts/release_integrity.py
python scripts/smoke_wheel.py
```

On Windows PowerShell, use the same commands and replace `uname -m` with
`[System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture`.
Use separate clean virtual environments per interpreter. Enable native symlink
creation and resolve any test skips before signing off. Do not pass database
passwords as shell arguments or attach raw DSNs to runner logs.

Use [Hosted Supabase verification](HOSTED-SUPABASE.md) for the direct,
session-pooler and transaction-pooler checks. Report each separately.
