> Historical parser-blocker assessment. The owner subsequently retained pglast and selected GPL-3.0-or-later. See [current licensing](LICENSING.md).

# Final blocker evidence

**NO-GO for public release.** Original source remains MIT. This candidate
retains pglast. The owner must choose a PostgreSQL 17-compatible permissive
replacement and approve its packaging strategy, or approve a GPL-compatible
distribution approach after confirming obligations for the intended combination.
Neither choice is implied by the current local package.

| Blocker | Current evidence | Remaining action | Owner | Cost |
| --- | --- | --- | --- | --- |
| Parser/distribution | Location mismatch fixed. Both ASTs use source-relative UTF-8 bytes. PostgreSQL 17 pglast RawStmt locations can begin at statement-leading trivia; the tested PostgreSQL 18 WASM parser points at the token. Neither uses JavaScript UTF-16 offsets. CRLF is one source line break and bare CR/LF each count once. All 27 selected regressions pass through the test adapter. | Choose a permissive parser with equivalent grammar and a sustainable install model, or confirm GPL-compatible distribution and required source/notices. | Yes | $0 tooling. Any optional paid advice requires separate authorization. |
| Native macOS ARM64 | Linux validated the harness and its 56 offline tests. No Apple hardware was available. | Run the three-interpreter command in OWNER-VERIFICATION.md on the Mac via local Codex. Run disposable live database cells if claiming native live support. | Yes | $0 on existing hardware. |
| Native Windows x64 | Manual workflow statically validated. It is gated on confirmed included usage. Native Windows and real junction checks are unexecuted here. | Run the same harness locally with three native interpreters, or dispatch the gated workflow only after confirming included usage and no paid usage. | Yes | $0 with existing hardware or confirmed included runners. |
| Hosted Supabase | The revised direct probe passed on disposable local PostgreSQL and rejected a loopback DSN presented as a hosted project. Prior isolated Supabase engine evidence remains intact. Free allowance is documented. Actual account slot and hosted endpoints are unverified. | Check the dashboard slot and $0 price, create only the disposable project, run both tenant checks and three endpoint probes, then clean up. Direct needs an existing IPv6 route. | Yes | $0 only with a Free slot and existing network. |
| GitHub/PyPI release access | Unauthenticated GitHub repository and PyPI simple index endpoints returned 404. | Verify the GitHub namespace/permissions and PyPI name acceptance with owner access when authorized. Enable private reporting and approve any eventual publication separately. | Yes | $0 for checks. |

The WASM alternative installs five Node packages declaring MIT. The evaluated
tree consists of pgsql-parser 18.4.10, libpg-query 18.3.0, pgsql-deparser
18.5.10, @pgsql/types 18.0.0 and @pgsql/quotes 18.2.7. The packaged WASM
uses a PostgreSQL 18 grammar. It accepts PostgreSQL 18 virtual generated
columns which the baseline rejects. Preserve this distinction for a
tool whose documented database range is PostgreSQL 15–17.

The Linux Node experiment loaded an already installed WASM file with
fetch, HTTP and socket entry points blocked. It did not attempt a connection.
On the short synthetic sample, 500 warm parses took about 20 ms with WASM and
1.2 ms with pglast. The Node first parse took about 83 ms within the process.
Python/Node process and encoding overhead are additional. Measurements are
illustrative. Selecting this implementation would introduce a Node runtime,
npm install or a shipped WASM bridge, and new integrity, licensing and native
verification requirements. The parser's exact package tree and WASM hash
are in [operational evidence](../verification/parser-operational.json).

[Location fixtures](../verification/parser-normalization.json) ·
[Exact owner commands](OWNER-VERIFICATION.md) · [License assessment](LICENSING.md)

The local wheel and source distribution passed integrity and clean install
checks. Two builds of the same checkout using the same SOURCE_DATE_EPOCH
produced identical wheel bytes. The sdist's regular file payloads matched,
while the compressed archives differed. The artifact report records both
hashes. The refreshed dependency audit checked 12 published Python packages
and found no known vulnerabilities. npm audit returned zero known issues for
the evaluation tree. The secret review identified only fixture credentials,
integrity hashes and prior verification metadata.
