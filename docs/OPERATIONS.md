# Operating RAGE GUARD

Scan the smallest relevant source directory. All UTF-8 files (including
dotfiles) are examined for supported secrets; SQL files are parsed for
migration hazards. Files over 2 MB, non-UTF-8 files and symlinks are listed
as skipped in JSON/Markdown. Dependency/build/VCS directories are excluded.
Git history, archives and binary secrets are not scanned. Use Gitleaks for
broader secret coverage. Never treat an empty report as proof of security.

Database auditing defaults to public; repeat --schema for other API schemas.
Missing schemas fail the scan with exit 2.
Catalog visibility depends on your login. PERM001 is cluster-wide; other
checks are schema-scoped. Policies with literal TRUE are flagged for review,
not proof of exploitation. RLS does not constrain superusers/BYPASSRLS roles;
owners bypass unless FORCE applies. PUBLIC grants may still be constrained
by schema access and RLS. Definer search_path presence is checked, not trust
of every referenced schema.

Not covered: effective inherited membership graphs, column grants, default
privileges, storage authorization, view security, dynamic SQL inside
functions, policy implication proofs, migration execution plans and lock
duration. Pair with Supabase Advisors, Squawk and authorization integration
tests. Migration checks report risky operations even when later reversed.
No automatic remediation, credential validation or SQL execution is performed.

Findings contain object/file names, not source snippets or matched secrets.
Object names and paths can still be sensitive: restrict report access.
SARIF represents database objects as logical artifact names; source line
positions for SQL statements point to the first SQL token after whitespace and comments.
SARIF includes a skipped-file count warning; retain JSON for individual paths.
Do not write reports inside the scanned root: prior reports may be rescanned.
Unexpected errors deliberately omit raw driver/parser details to avoid leaks.

Release process: run tests against PostgreSQL 15–17, build wheel/sdist,
review artifacts and dependencies, obtain owner approval, then create the
GitHub repository/release and publish only to approved destinations.
No publishing workflow is enabled.

Reports are atomically replaced. Use --strict to fail on skipped files. Do not scan a directory concurrently modified by an untrusted process.
