# RAGE GUARD v0.1.0 release certification

**Prepared for a pooler-certified release, pending owner approval.**

The candidate is on the private `Cedarlink/rage-guard` repository under
GPL-3.0-or-later. The owner confirmed distribution rights for the included
project materials, subject to applicable third-party license obligations, and
approved making exact matching corresponding source available alongside any
future binary distribution. Public release requires separate authorization.
Hosted Supabase certification covers the session and transaction poolers. Direct hosted Supabase access remains unverified because the test network cannot reach the project's IPv6 endpoint.

## Evidence

| Gate | Result |
| --- | --- |
| Native Linux and PostgreSQL | Original nine successful cells retained in [matrix.json](../verification/matrix.json). All nine historical certification cells passed 42 tests. After changing only location normalization in the runtime, 22 targeted cases passed on each of Python 3.11–3.13 and the Linux native harness passed 56 offline tests. The historical live database results remain unchanged. [Current matrix](COMPATIBILITY.md) |
| Local Supabase | Official Supabase PostgreSQL 15.8.1.085 filesystem and migrations under PRoot. All three Python versions passed 42 tests each and ran the revised standalone probe successfully. The local direct transport probe passed. [Evidence](../verification/supabase-certification.json) |
| Hosted Supabase | The session and transaction poolers passed certificate and hostname verification, the application audit, least-privilege and read-only checks, statement timeout, and rollback recovery on PostgreSQL 17.12. Both synthetic tenant identities saw only their own row and the missing-claim check returned zero rows. The fixture was removed. The direct route remains blocked by missing IPv6 connectivity. [Hosted pooler evidence](../verification/hosted-supabase-poolers.json) [Procedure](HOSTED-SUPABASE.md) |
| Native macOS ARM64 and Windows x64 | All three macOS offline cells passed 56 tests each. All nine macOS PostgreSQL cells and all nine Windows PostgreSQL cells passed 58 tests each with zero skips. The real NTFS junction test passed in all nine Windows cells. [Windows evidence](../verification/windows-certification.json) [Current matrix](COMPATIBILITY.md) |
| Licensing | The owner confirmed distribution rights and approved matching corresponding source alongside future binary distributions. The selected GPL-3.0-or-later license, pglast 7.25, and third-party obligations are recorded in the release metadata and notices. [Licensing](LICENSING.md) |
| Security | Source and configuration review, database/CLI regression tests, static scan, credential review and dependency audit. The Markdown path and Windows reparse point fixes have regression coverage. [Report](SECURITY-VERIFICATION.md) · [Evidence](../verification/security-certification.json) |
| SBOM and integrity | Installed Linux runtime SPDX inventory, source manifest, verified package contents, checksums, and unsigned local build evidence. Twine checks and clean installs from wheel and sdist passed, including offline JSON, Markdown and SARIF CLI smoke tests. Authenticated provenance requires authorized repository setup. [Runtime SBOM](../verification/runtime-release.spdx.json) · [Development SBOM](../verification/development-release.spdx.json) |
| Public project readiness | Cedarlink's authenticated account has write and admin access. The authorized initial commit was pushed to private `main`. Public visibility changes, private disclosure setup for a public repository, and PyPI name acceptance remain pending. [Publication plan](PUBLICATION.md) |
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

1. Obtain owner approval for the pooler-certified scope and for making the GitHub repository public.
2. After visibility approval, enable private vulnerability reporting.
3. Before publishing binaries, approve the artifact release, verify that exact matching corresponding source is available alongside the binaries, and attach authenticated build provenance. PyPI publication requires its own approval and trusted publishing setup. [Launch plan](OPEN-SOURCE-LAUNCH.md)

The targeted blocker evaluation records the parser decision, free-project preflight, native handoff, and what remains externally gated. [Final blocker evidence](FINAL-BLOCKERS.md)

The approved initial push preserved commit
`2cff711c8bf5d896e7efc66ef1f97e3323a1237f`. The account's Actions spending
budget was $0 with additional usage blocked. The Linux workflow stayed off
during the push. After Actions was restored, Dependabot opened update pull
requests and triggered six Linux workflow runs. All six were canceled, and
the Linux workflow was restored after the Dependabot jobs finished.

The Windows fixture correction is commit
`9d1296e8d510704b440801a0117818ee248ef417`. The source archive for this
revision was compared byte for byte with the committed files. Its wheel,
source distribution and SPDX runtime inventory were rebuilt locally.
Distribution integrity, Twine validation and the clean wheel smoke test
passed. The original build and certification evidence were retained.

The [initial Windows run](https://github.com/Cedarlink/rage-guard/actions/runs/49169295665)
passed the three Python 3.11 cells. The six Python 3.12 and 3.13 cells stopped
during PostgreSQL fixture initialization with Windows status
`STATUS_DLL_NOT_FOUND` (`0xC0000135`). The [targeted rerun](https://github.com/Cedarlink/rage-guard/actions/runs/49170134205)
passed all six after the fixture launcher and tested interpreter were
separated. All nine successful artifact archives matched GitHub's recorded
SHA-256 digest. Every successful job log records NTFS junction creation,
distribution integrity checks and shutdown of the disposable database.
