# RAGE GUARD v0.1.0 release certification

**NO-GO for public release.** RAGE LABS · Decode. Dominate. Deliver.

The candidate targets `Cedarlink/rage-guard` under GPL-3.0-or-later. The macOS ARM64 certification is complete. Native Windows x64 runs, hosted Supabase checks, and the
owner confirmation of distribution rights remain open. The owner must also verify account
permissions and disclosure setup and authorize publication. No external
publication, tag, repository creation, production access or application
submission occurred. No additional expenditure was incurred.

## Evidence

| Gate | Result |
| --- | --- |
| Native Linux and PostgreSQL | Original nine successful cells retained in [matrix.json](../verification/matrix.json). All nine historical certification cells passed 42 tests. After changing only location normalization in the runtime, 22 targeted cases passed on each of Python 3.11–3.13 and the Linux native harness passed 56 offline tests. The historical live database results remain unchanged. [Current matrix](COMPATIBILITY.md) |
| Local Supabase | Official Supabase PostgreSQL 15.8.1.085 filesystem and migrations under PRoot. All three Python versions passed 42 tests each and ran the revised standalone probe successfully. The local direct transport probe passed. [Evidence](../verification/supabase-certification.json) |
| Hosted Supabase | Direct, session pooler and transaction pooler remain pending. The manual workflow and fixture procedure target an isolated project with a dedicated audit login. [Procedure](HOSTED-SUPABASE.md) |
| Native macOS ARM64 and Windows x64 | All three macOS offline cells passed 56 tests each. All nine macOS PostgreSQL cells passed 58 tests each. The Windows x64 workflow is prepared for all nine cells and awaits authorized execution. [Current matrix](COMPATIBILITY.md) |
| Licensing | Owner selected GPL-3.0-or-later and pglast 7.25. Release metadata and notices reflect the decision. Confirm rights and corresponding-source delivery before conveying release artifacts publicly. [Licensing](LICENSING.md) |
| Security | Source and configuration review, database/CLI regression tests, static scan, credential review and dependency audit. The Markdown path and Windows reparse point fixes have regression coverage. [Report](SECURITY-VERIFICATION.md) · [Evidence](../verification/security-certification.json) |
| SBOM and integrity | Installed Linux runtime SPDX inventory, source manifest, verified package contents, checksums, and unsigned local build evidence. Twine checks and clean installs from wheel and sdist passed, including offline JSON, Markdown and SARIF CLI smoke tests. Authenticated provenance requires authorized repository setup. [Runtime SBOM](../verification/runtime-release.spdx.json) · [Development SBOM](../verification/development-release.spdx.json) |
| Public project readiness | Documentation, contribution and disclosure policies, community templates, pinned CI, dependency updates and launch plan prepared. Public GitHub/PyPI lookups returned 404. Owner-level name acceptance, permissions and private reporting remain unverified. [Publication plan](PUBLICATION.md) |
| Codex for Open Source | Both official pages were reviewed. Defer application until the project is public and actual maintenance and ecosystem relevance can be documented. [Assessment](CODEX-OSS-READINESS.md) |

The local Supabase run used an isolated loopback database. The official image
filesystem was reconstructed from verified layers to avoid Docker VFS storage
overhead. PRoot shares the host kernel. The local run covers engine catalogs,
official auth context, tenant isolation, least privilege and direct transport.
It leaves hosted TLS, Supavisor, HTTP services, Storage and Realtime unverified.

The source and fixture names in reports can be sensitive. Findings still
require application-specific review. Rules do not model inherited ACLs,
arbitrary SQL, every secret format or application authorization semantics.

## Before release

1. Complete Windows x64 and hosted Supabase checks with documented versions, outcomes and skips.
2. Confirm distribution rights and corresponding-source delivery using the selected GPL distribution model.
3. Confirm the owner controls the GitHub/PyPI targets and can enable private
   disclosure. Obtain explicit approval before any public action.
4. Build from the approved revision, compare artifacts and attach release
   attestation. Keep the preflight results with the release. [Launch plan](OPEN-SOURCE-LAUNCH.md)

The targeted blocker evaluation records the parser decision, free-project preflight, native handoff, and what remains externally gated. [Final blocker evidence](FINAL-BLOCKERS.md)

The historical owner preflight records an earlier authenticated lookup. Current repository visibility, permissions and included Actions usage require a fresh Cedarlink check. [Historical owner preflight](../verification/owner-release-preflight.json)
