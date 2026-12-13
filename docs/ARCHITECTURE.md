# Architecture

The CLI scans a source directory and optionally opens one PostgreSQL
connection using an operator-supplied environment variable. It combines
findings from independent checks and emits Markdown, JSON or SARIF. Severity
controls the CI exit status. Strict mode treats skipped inputs as an
incomplete scan.

| Component | Responsibility | Boundary |
| --- | --- | --- |
| Source traversal | Prune excluded paths, bound reads and track skipped inputs | Scan a stable checkout. Reports may identify files. |
| Migration checks | Parse PostgreSQL SQL into an AST and check selected schema operations | The tool performs no migration execution. |
| Secret checks | Match supported formats and report rule and location | No provider validation or value in the finding body. |
| Catalog audit | Read security metadata in a read-only transaction | Requires trusted connection settings and a least-privilege audit login. |
| Reports | Serialize findings and replace a selected output file atomically | Keep reports private if names are sensitive. |

Normal offline use requires no server or network. Hosted database connections
use the configured driver and network path. The scanner has no telemetry.
See [security review](SECURITY-REVIEW.md) for residual risks and rule limits.
