# Changelog
## 0.1.0 — prepared, not published
- Independent GPL-3.0-or-later RAGE LABS security auditing toolkit.
- PostgreSQL catalog checks for RLS and selected permission risks.
- Parsed migration hazard checks and redacted credential detection.
- CLI with threshold control, strict coverage mode and atomic report writes.
- JSON, Markdown and SARIF reports with coverage warnings.
- Read-only catalog transactions, restricted search path and timeouts.
- Linux live-database matrix evidence and proposed native macOS/Windows CI matrix.
- Documentation, security review, examples and gated publication plan.

Known limits: selected rules only; no complete authorization proof, inherited
ACL model, history secret scan or migration execution/lock simulation.
Native macOS ARM64 and Windows x64 certification passed. Hosted Supabase session and transaction poolers passed with certificate and hostname verification. Direct hosted access and the hosted Data API remain unverified. See the [release-readiness report](docs/RELEASE-READINESS.md) for evidence.

Final candidate hardening adds fail-closed directory traversal, directory symlink coverage, UTF-8 offset correction and DROP DATABASE detection. Dependency license notices now explicitly identify the GPL/LGPL stack; the earlier MIT candidate notice is preserved.

The certification candidate now escapes Markdown report paths and excludes
Windows reparse points during traversal. It includes an SPDX runtime inventory,
parser comparison, artifact integrity tooling and maintainer documentation.

- Adopt GPL-3.0-or-later for v0.1.0 and pin the approved pglast 7.25 dependency.
