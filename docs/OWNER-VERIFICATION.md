# Owner verification for v0.1.0

## Apple Silicon with local Codex

Download the candidate archive and its SHA-256 file into the same directory.
In Terminal or local Codex, work from that directory:

```sh
shasum -a 256 -c rage-guard-v0.1.0-gpl-candidate.tar.gz.sha256
tar -xzf rage-guard-v0.1.0-gpl-candidate.tar.gz
cd rage-guard
./scripts/certify-macos.sh
```

Use native ARM64 Python.org installers or an existing ARM64 package manager if
an interpreter is missing. The script rejects an x64 interpreter or a Rosetta
shell. Return the evidence JSON and any failure output. It uses disposable
Python environments, tests native symlinks, builds both distributions, verifies
their contents and installs the wheel in a separate environment. It excludes
only the two database fixture tests unless you explicitly provide a fresh
disposable local test DSN and pass `--live-disposable`. Repeat that live mode
with each PostgreSQL major for native database certification. The command
requires package download access. No paid service is needed.

## Windows x64

Run the same harness from a native PowerShell session. Use full executable
paths from `py -0p` or an existing Python manager. Allow native symlink
creation. The harness also creates a real NTFS junction inside its scratch
folder and verifies that its target stays outside the scan.

```powershell
py -3.12 scripts/certify_native.py --platform windows-x64 `
  --python 'C:\path\to\Python311\python.exe' `
  --python 'C:\path\to\Python312\python.exe' `
  --python 'C:\path\to\Python313\python.exe' `
  --output ..\rage-guard-windows-evidence.json
```

After an authorized GitHub setup, use the manual Windows workflow only if the
owner confirms the run is included and paid usage is disabled. Use the local
command if included usage or symlink permissions on the runner cannot be
confirmed. This task did not dispatch a run.

## Hosted Supabase Free

1. In the dashboard, verify an unused Free project slot across organizations
   where you are an owner or administrator. Supabase documents two Free
   projects. Confirm the creation screen says Free and $0. If there is no free
   slot, stop. Leave existing projects alone. [Supabase pricing](https://supabase.com/pricing) · [Billing details](https://supabase.com/docs/guides/platform/org-based-billing)
2. Create a dedicated project named `rage-guard-verification` only after the
   Free check. Save its project reference and CA certificate locally. In the
   new project's SQL Editor, run
   `examples/supabase-certification-fixture.sql`. Confirm the two tenant
   checks complete without a fixture exception. Those checks exercise actual
   `auth.uid()` and RLS using synthetic JWT claims within a rolled-back
   transaction. They do not exercise HTTP token issuance.
3. Set a generated password for the fixture role `rg_cert_transport` using an
   interactive psql connection to this **new project only**. Copy the direct owner endpoint for this project. If IPv6 is unavailable, use its
   dashboard-provided shared session pooler owner endpoint for password setup.
   Verify TLS in either case. Run
   `\password rg_cert_transport` so psql prompts privately. Do not use a
   password in a SQL Editor query, command line, committed file or screenshot.
4. Open the project's **Connect** dialog. Use the direct host on port 5432
   with username `rg_cert_transport`. Direct hosts use IPv6 by default. Check
   with `dig +short AAAA db.<PROJECT_REF>.supabase.co` and
   `nc -6 -z -w 5 db.<PROJECT_REF>.supabase.co 5432`. If your network cannot
   reach it, direct verification stays pending until you have an existing
   IPv6-capable network. Do not purchase IPv4 or use a dedicated paid pooler.
   Copy the shared pooler host shown in the dashboard with username
   `rg_cert_transport.<PROJECT_REF>`. Use 5432 for session mode and 6543 for
   transaction mode. [Connection methods](https://supabase.com/docs/guides/database/connecting-to-postgres)
5. Install the reviewed candidate in a local venv. For each route, privately
   enter its audit DSN at the prompt, with `sslmode=verify-full` and the CA
   path via `sslrootcert`. Use URI-encoded credentials or a libpq key/value
   DSN. The exact DSN stays in the local process environment. Copy only the
   route label, exit status and sanitized probe output into evidence.

```sh
python scripts/run_hosted_check.py direct PROJECT_REF
python scripts/run_hosted_check.py session-pooler PROJECT_REF
python scripts/run_hosted_check.py transaction-pooler PROJECT_REF
```

The probe uses the application audit, checks table access and read-only
write rejection, forces a short timeout, checks rollback recovery and closes
the client connection. An unsupported startup option or TLS failure counts
as a failed route. Keep all protections enabled. After verification, the
owner can delete the disposable project through its dashboard, or revoke
the role password and remove the two fixture objects in that project only.
