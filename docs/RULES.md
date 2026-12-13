# Rule reference
| ID | Trigger | Severity |
| --- | --- | --- |
| RLS001 | RLS disabled | high |
| RLS002 | RLS enabled without policies | medium |
| RLS003 | Owner bypass without FORCE | medium |
| RLS004 | Literal TRUE permissive policy | high |
| PERM001 | Login superuser or BYPASSRLS | high |
| PERM002 | PUBLIC table write grant | high |
| PERM003 | Definer function without configured search_path | high |
| MIG001 | DROP TABLE/SCHEMA/DATABASE/TYPE or TRUNCATE | high |
| MIG002 | Non-concurrent index creation | high |
| MIG003 | Disable RLS or remove FORCE | high |
| MIG004 | Drop column, change type or set NOT NULL | high |
| SEC001 | Supabase secret key | critical |
| SEC002 | Private key header | critical |
| SEC003 | PostgreSQL password URI | critical |
| SEC004 | GitHub token | critical |
| SEC005 | Legacy service-role JWT | critical |

Every finding includes remediation. Findings are review signals, not proof
of exploitation. See OPERATIONS.md for scope and false-positive context.
