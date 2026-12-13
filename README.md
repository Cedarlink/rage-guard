<p align="center"><img src="branding/banner.svg" alt="RAGE LABS — RAGE GUARD" width="800"></p>

# Decode. Dominate. Deliver.

RAGE GUARD combines PostgreSQL catalog auditing, SQL migration checks and
redacted secret detection in a local CLI. Built independently by RAGE LABS.
RAGE GUARD v0.1.0 is licensed GPL-3.0-or-later. Dependencies have separate licenses, including GPL/LGPL; see [third-party notices](THIRD_PARTY_NOTICES.md). Release candidate: 0.1.0; not yet published.

## Start locally
Requires Python 3.11–3.13. From this checkout:

```sh
python -m venv .venv
. .venv/bin/activate
pip install '.[dev]'
rage-guard ./supabase --format json --output report.json
pytest
```

Audit a database by setting `RAGE_GUARD_DATABASE_URL` through your secret
manager, then run:

```sh
rage-guard ./supabase --database --schema public --format markdown
```

Use a dedicated audit login and TLS (`sslmode=verify-full` plus your CA).
No migrations are executed. Catalog queries run in a read-only transaction
with connection and statement timeouts. No telemetry or upload.

Exit codes: **0** no findings at threshold; **1** findings at threshold;
**2** incomplete scan/error. Default threshold: high. Use
`--fail-on medium|high|critical|none`. Errors always fail.
Reports support JSON, Markdown and SARIF 2.1.0.

## What it checks
- RLS disabled, deny-all configuration, owner bypass, unconditional policies.
- Privileged login roles, PUBLIC table writes, mutable definer search paths.
- Supabase secret keys and legacy service-role JWTs, private keys, GitHub
  tokens and password-bearing PostgreSQL URIs; values are never reported.
- Destructive SQL, blocking indexes, weakening RLS and risky ALTER TABLE,
  using the PostgreSQL parser through pglast.

See [operations and limitations](docs/OPERATIONS.md),
[research](docs/RESEARCH.md), [rule catalog](docs/RULES.md),
[contributing](CONTRIBUTING.md), and [security](SECURITY.md).

## GitHub Actions
After approval and publication, pin the repository to a reviewed commit:

```yaml
- uses: actions/checkout@v4
- uses: actions/setup-python@v5
  with:
    python-version: '3.12'
- run: pip install .
- run: rage-guard ./supabase --format sarif --output rage-guard.sarif
- uses: actions/upload-artifact@v4
  if: always()
  with:
    name: rage-guard-report
    path: rage-guard.sarif
```

This example assumes RAGE GUARD is installed from a reviewed local checkout;
application repositories should install a reviewed release or commit once
published. Optional GitHub code-scanning upload requires security-events:
write and github/codeql-action/upload-sarif. Never expose database secrets
to untrusted pull requests. The included CI audits disposable PostgreSQL,
tests Python versions and builds distribution artifacts without publishing.

Use `--strict` to fail when files are skipped. See [security review](docs/SECURITY-REVIEW.md) and [publication plan](docs/PUBLICATION.md).

Verified platform coverage and outstanding release gates are recorded in [RELEASE-READINESS](docs/RELEASE-READINESS.md). Native Windows/macOS support is not yet verified.

See the [quick start](docs/QUICKSTART.md), [architecture](docs/ARCHITECTURE.md),
and [maintainer handbook](docs/MAINTAINER-HANDBOOK.md). The
[demonstration report](examples/demo-report.json) uses fictional identifiers.

Corresponding source and distribution terms are documented in [LICENSING.md](docs/LICENSING.md).
