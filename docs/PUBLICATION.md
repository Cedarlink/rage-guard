# v0.1.0 publication plan — approval required

Nothing in this plan authorizes a push or upload.

1. Complete native macOS/Windows execution and dependency license review.
   Hosted Supabase testing is required before making hosted/pooler-specific claims.
   Run all tests, dependency audit and distribution checks against the exact
   intended commit. Review source and artifact contents. Review detection limits.
2. Verify Cedarlink/rage-guard ownership, repository visibility and PyPI name
   availability through authorized accounts. Neither is assumed available.
3. Obtain explicit final owner approval for GitHub publication and PyPI upload.
4. Create/configure the repository only after approval. Enable private
   vulnerability reporting, branch protection, required CI and secret scanning.
   Pin Action dependencies to reviewed immutable commits. Configure CODEOWNERS
   with real approved maintainers; no identities are invented.
5. Push the reviewed source. Run the complete CI matrix and require success.
6. Configure PyPI trusted publishing for the approved repository, a protected
   release environment and a manually gated workflow. Do not store API tokens.
   Test on TestPyPI with separate explicit approval; it is also publication.
7. Tag v0.1.0 on the approved commit. Build wheel/sdist from that tag, create
   SHA-256 checksums, generate SBOM/provenance, and inspect with twine check.
8. Publish GitHub release with CHANGELOG and known limitations. Upload the same
   reviewed artifacts to PyPI using trusted publishing. Verify a clean install
   from PyPI, version and CLI help. Record real URLs and evidence.
9. Monitor disclosure channels and dependency advisories. If a defect appears,
   document it and ship a new version; do not silently replace artifacts.

No automated publishing workflow is included. PyPI name/ownership and GitHub
settings remain unverified until account-level preparation is authorized.

## Final preflight observations, 2026-12-05
Public GET requests to https://pypi.org/pypi/rage-guard/json and
https://api.github.com/repos/Cedarlink/rage-guard returned 404. This does not
prove ownership, name reservability or absence of a private repository.
PyPI normalizes rage_guard, rage.guard and rage-guard to the same project name.

Official references:
- https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/
- https://docs.pypi.org/trusted-publishers/adding-a-publisher/
- https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository

A pending PyPI trusted publisher does not reserve the name. Verify name
acceptance through the authorized owner's account only after approval.
GitHub private vulnerability reporting requires a public repository and
owner/admin configuration; its working state cannot be verified before
the repository exists publicly. Activation and a safe test report are
post-approval launch gates. No such report has been submitted.

The owner selected GPL-3.0-or-later for RAGE GUARD. Deliver exact matching corresponding source next to the wheel as described in LICENSING.md.

On 2026-12-13 the public repository endpoint, its private vulnerability
reporting endpoint, and PyPI's normalized simple index each returned 404.
These were unauthenticated reads. They cannot establish write permissions,
name acceptance or whether private reporting can be turned on for this target.
Confirm via the owner account during authorized setup. The release candidate
ships an unsigned local provenance record. After authorizing GitHub, attach
a GitHub build provenance attestation to the exact approved artifact digests
using a protected workflow with narrowly scoped attestations and OIDC
permissions. Keep PR jobs read-only.
