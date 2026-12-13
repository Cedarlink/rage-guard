# Security review and threat model

Inputs: local source trees, SQL files, database catalogs, schema arguments,
environment-provided connection configuration. Outputs: stdout or a locally
selected report. Network access: configured database only during normal use.
Dependency installation and vulnerability checks contact package services.

## Controls and review conclusions
- SQL identifiers supplied by users are never interpolated. Schema arrays
  are bound parameters. Catalog names resolve under pg_catalog search_path.
- Connection configuration forces a read-only default, a 10-second statement
  timeout and a 2-second lock timeout. The transaction explicitly sets READ
  ONLY. Auditing executes catalog SELECTs, not user migration SQL or functions.
- A login with CONNECT and normal catalog visibility can audit; no table
  SELECT, owner, superuser, BYPASSRLS or pg_read_all_data grant is required.
  Altered catalog privileges may cause an incomplete scan (exit 2).
- Matched values and parser/driver errors are not emitted. Reports still
  contain file and object names. Keep reports private when names are sensitive.
- Output is atomically replaced using a private temporary file; destination
  symlinks are replaced rather than followed.
- Source file reads are bounded at 2 MB. Symlinks, nonregular files and binary
  inputs are skipped. --strict makes skipped files fail with exit 2.
- Untrusted dynamic SQL bodies are not executed or recursively analyzed.
- CI uses disposable databases, minimal GitHub permissions and no publishing
  secrets. Fork pull requests must never receive production database secrets.

## Residual risks
This is a static/categorical auditor, not an authorization proof. No full ACL
inheritance graph, policy implication solver or exhaustive secret detector.
The local tree must remain stable while scanning: concurrent path replacement
can race filesystem checks; this is not a sandbox for attacker-controlled
filesystems. Database DSNs are trusted operator configuration (libpq supports
connection options and local credential files). Use verified TLS for remote
servers. No database secrets are present in examples; local integration tests
use loopback-only disposable instances. Read-only mode is defense in depth,
not a substitute for least-privilege credentials.

All parsing dependencies execute native code. Follow upstream advisories.
Dependency audit results are point-in-time checks, not evidence that no
unknown vulnerabilities exist. Native platform and hosted integration results
must be documented honestly before general availability.

Final review added fail-closed directory traversal, pruning excluded directories, normalized report paths, byte-correct UTF-8 SQL offsets, and DROP DATABASE detection. See THIRD_PARTY_NOTICES.md for dependency licensing.
