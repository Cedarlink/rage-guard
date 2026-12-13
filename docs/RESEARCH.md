# Research and scope decisions
Reviewed 2026-12-04, before implementation; public documentation only.

| Tool | Existing strength | RAGE GUARD decision |
| --- | --- | --- |
| [Supabase Advisors](https://supabase.com/docs/guides/observability/advisors) | Extensive RLS, exposed objects and definer-function checks; CLI support exists | Complement rather than claim novel RLS detection |
| [Squawk](https://squawkhq.com/docs/) | PostgreSQL migration linting and CI workflow | Offer a small security-focused subset; recommend Squawk for depth |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | General-purpose source and history secret scanning | Focus on Supabase credential semantics and redacted unified reports |

The practical integration gap is a small local workflow combining these
categories with one exit policy and JSON/Markdown/SARIF reporting, without
a hosted account. This is a product hypothesis, not a claim that no other
tool combines them. Detection breadth is deliberately narrower than the
specialists. No proprietary code, existing private repository contents,
credentials, adoption statistics or contributor identities were used.

## Phase 2 review (2026-12-05)
[Splinter](https://github.com/supabase/splinter) is itself open source, and
[rek](https://github.com/rexadbapp/rek) already provides a CLI around it.
Therefore neither open-source catalog checks nor a CLI is a differentiator.
[Supabase grants lint](https://github.com/guptaaman678/supabase-grants-lint)
also examines migrations for grant issues. Gitleaks supplies history scanning,
configurable rules and redaction; Squawk supplies deeper migration analysis.

The demonstrated distinction in this implementation is the combined local
workflow: catalog checks, parsed migration checks and Supabase credential
classification share one threshold and report model. Explicit coverage
warnings, strict skipped-file failure, and no source snippets are practical
design choices, not exclusive inventions. No comparative precision/recall
benchmark or superiority claim is made. All source was written independently;
research used public documentation, not copied implementations.
