# Compatibility matrix

The Linux certification runs used pglast 7.25 and psycopg/psycopg-binary 3.3.9.
Older verification remains in [matrix.json](../verification/matrix.json).
Current raw Linux results are in [matrix-certification.json](../verification/matrix-certification.json).
Each cell executes the test suite in that operating system and Python environment.

| Client platform and Python | PostgreSQL 15 | PostgreSQL 16 | PostgreSQL 17 |
| --- | --- | --- | --- |
| Linux x64 / 3.11.18 | 15.20: 42 passed, 0 skipped | 16.16: 42 passed, 0 skipped | 17.12: 42 passed, 0 skipped |
| Linux x64 / 3.12.14 | 15.20: 42 passed, 0 skipped | 16.16: 42 passed, 0 skipped | 17.12: 42 passed, 0 skipped |
| Linux x64 / 3.13.5 | 15.20: 42 passed, 0 skipped | 16.16: 42 passed, 0 skipped | 17.12: 42 passed, 0 skipped |
| macOS ARM64 / 3.11.14 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |
| macOS ARM64 / 3.12.16 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |
| macOS ARM64 / 3.13.9 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |
| Windows x64 / 3.11.9 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |
| Windows x64 / 3.12.10 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |
| Windows x64 / 3.13.17 | 15.20: 58 passed, 0 skipped | 16.16: 58 passed, 0 skipped | 17.12: 58 passed, 0 skipped |

The macOS runs used pglast 7.25 and psycopg/psycopg-binary 3.3.10.
All three offline runs passed 56 tests, with the two database tests exercised
in each live cell. See the [offline evidence](../verification/rage-guard-macos-evidence.json)
and the live evidence for [15.20](../verification/rage-guard-macos-postgresql-15.20-evidence.json),
[16.16](../verification/rage-guard-macos-postgresql-16.16-evidence.json) and
[17.12](../verification/rage-guard-macos-postgresql-17.12-evidence.json).

Windows Server 2025 x64 passed all nine live cells and the real NTFS
junction safety check in every cell. Three Python 3.11 cells passed in the
initial run. A PostgreSQL fixture DLL-loading failure stopped the six
Python 3.12 and 3.13 jobs before testing. Those six passed after the
fixture launcher was separated from the Python interpreter under test.
Application and test sources were identical across both runs.
[Windows verification evidence](../verification/windows-certification.json)

The local Supabase engine ran on Linux x64 under PRoot with PostgreSQL 15.8.
Python 3.11.18, 3.12.14 and 3.13.5 each passed 42 tests and the revised standalone probe.
The direct local transport probe passed on Python 3.12.14.
Hosted Supabase session and transaction poolers passed on PostgreSQL 17.12 with `sslmode=verify-full`. Direct hosted access remains unverified because the test network had no IPv6 route to the project.
See [hosted pooler evidence](../verification/hosted-supabase-poolers.json), [local Supabase evidence](../verification/supabase-certification.json) and
[external verification](EXTERNAL-VERIFICATION.md).
