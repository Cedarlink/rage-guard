# Maintainer handbook

Verify who owns the repository, package, and private disclosure inbox before
launch. Name real maintainers with their consent. Keep access limited to
maintainers who need it and back up recovery methods under owner control.

Review incoming issues for reproducibility and remove requests for secrets.
Ask for synthetic cases. Match proposed detections to a documented threat and
include a safe counterexample. Review rule coverage and remediation text
alongside tests. Prefer an explicit limitation over an unsupported guarantee.

Review dependency updates for license changes, advisory status and native
wheel availability. Run the exact database and platform matrix after changes
to packaging, the driver or the parser. Record test skips and artifact hashes.
For security reports, confirm receipt privately, limit access, agree on a
disclosure plan and coordinate release timing with the reporter where possible.

Publish only from the approved revision using short-lived OIDC from a dedicated
release job. Verify the built wheel and source archive, SBOM and attestations
before upload. Disclose known issues promptly and correct them in a new release.
