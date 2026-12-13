# Contributing
Use Python 3.11+ and install .[dev] in a virtual environment. Run pytest and
python -m build. Add positive and negative cases for new rules. Use synthetic
credentials only; assert that values cannot appear in reports or errors.
Explain false positives, severity, remediation and coverage limits.
Keep database tests isolated in disposable databases. Never run integration
tests against production. Contributions must be provided under GPL-3.0-or-later. Only submit material you have the right to license. Be respectful;
review technical claims with reproducible evidence. Report vulnerabilities
privately as described in SECURITY.md.

## Review checklist
- Run unit and disposable live-database tests; never point fixture tests at a
  shared or production database (they create and drop test objects).
- Explain threat model, expected false positives and missed cases.
- Add regression tests for parser edge cases and secret redaction.
- Update rule catalog, operations guide and CHANGELOG when behavior changes.
- Do not include customer data, internal infrastructure names or real tokens.
- Public pull requests must exclude undisclosed vulnerability details.

Windows: create the environment with python -m venv .venv and invoke
.venv\Scripts\python -m pip install ".[dev]", then
.venv\Scripts\python -m pytest. Linux/macOS use .venv/bin/python.
Database tests require RAGE_GUARD_TEST_DATABASE_URL for a disposable instance.

See the [code of conduct](CODE_OF_CONDUCT.md) and [maintainer handbook](docs/MAINTAINER-HANDBOOK.md).
For release-related changes, document the exact platform, interpreter, parser
and database versions exercised. Keep prior evidence when it describes a
different revision. Report the new run independently.
