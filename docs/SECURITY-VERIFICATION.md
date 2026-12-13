# Security verification

Use the exact candidate hashes and retain sanitized evidence alongside the
version. The source audit covers read-only catalog queries, privilege checks,
filesystem discovery, report output and credential handling.

| Boundary | Evidence and remaining limits |
| --- | --- |
| Database scope | Existing integration fixtures exercise bound schema parameters and audit a login without table access. Queries read catalogs. Database configuration must be supplied by a trusted operator. |
| Input and failure | Malformed SQL, missing settings, missing schemas, unreadable directories and skipped-file failure have regression coverage. Neither source SQL nor driver exception messages are emitted in CLI errors. |
| Report content | Markdown locations now escape formatting and control characters. JSON locations remain structured strings and SARIF locations are URI encoded. Filenames and database object names can still carry sensitive information. |
| Filesystem | Direct file/directory links and Windows reparse points are excluded. Windows classifier has a simulated metadata unit test. Native junction handling still needs native verification. The scanner assumes a stable checkout. |
| Credential detection | The synthetic test suite covers supported formats, false positives around public Supabase keys, and value redaction. No network validation of matches is attempted. |
| Supply chain | CI pins actions, disables credential persistence and grants read-only contents access. Package inventories and hashes refer to locally observed artifacts. Verify actual workflow runs and signed attestation after authorized repository setup. |

Re-run with `python -m pytest -q -ra`, `pip-audit`, `bandit -r src scripts`
and an independent secret scanner. Review warnings for helper scripts separately
from the runtime. Use the hosted test plan to verify TLS and pooler endpoints
with disposable credentials.
