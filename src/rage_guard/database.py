"""Catalog-only audit in a bounded, read-only transaction."""
from .core import Finding
import psycopg

QUERY = """
SELECT n.nspname, c.relname, c.relrowsecurity, c.relforcerowsecurity,
 EXISTS (SELECT 1 FROM pg_policy p WHERE p.polrelid=c.oid) AS policies
FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
WHERE n.nspname = ANY(%s) AND c.relkind IN ('r','p')
"""
def audit(dsn, schemas):
    findings = []
    def add(rule, severity, obj, message, fix):
        findings.append(Finding(rule, severity, obj, 1, message, fix))
    with psycopg.connect(dsn, connect_timeout=10, options="-c default_transaction_read_only=on -c statement_timeout=10000 -c search_path=pg_catalog -c lock_timeout=2000") as conn:
        with conn.cursor() as cur:
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute("SELECT nspname FROM pg_namespace WHERE nspname=ANY(%s)", (schemas,))
            present = {row[0] for row in cur}
            if not schemas or set(schemas) - present:
                raise ValueError("Requested schema does not exist")
            cur.execute(QUERY, (schemas,))
            for schema, table, enabled, forced, policies in cur:
                obj = f"{schema}.{table}"
                if not enabled:
                    add("RLS001", "high", obj, "RLS disabled in audited schema.", "Enable RLS and define least-privilege policies.")
                elif not policies:
                    add("RLS002", "medium", obj, "RLS enabled without policies; ordinary roles are denied.", "Confirm deny-all is intentional.")
                if enabled and not forced:
                    add("RLS003", "medium", obj, "Table owner bypasses RLS.", "Use FORCE ROW LEVEL SECURITY when owner access must be constrained.")
            cur.execute("SELECT schemaname, tablename FROM pg_policies WHERE schemaname = ANY(%s) AND permissive='PERMISSIVE' AND (qual IN ('true','(true)') OR with_check IN ('true','(true)'))", (schemas,))
            for schema, table in cur:
                add("RLS004", "high", f"{schema}.{table}", "Unconditional permissive policy.", "Review command and role scope; constrain rows where required.")
            cur.execute("SELECT rolname FROM pg_roles WHERE rolcanlogin AND (rolsuper OR rolbypassrls)")
            for (role,) in cur:
                add("PERM001", "high", role, "Login role can bypass RLS.", "Keep privileged roles out of application connections.")
            cur.execute("""SELECT n.nspname, c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace,
              LATERAL aclexplode(COALESCE(c.relacl, acldefault('r',c.relowner))) a
              WHERE n.nspname=ANY(%s) AND c.relkind IN ('r','p') AND a.grantee=0
              AND a.privilege_type IN ('INSERT','UPDATE','DELETE','TRUNCATE')""", (schemas,))
            for schema, table in cur:
                add("PERM002", "high", f"{schema}.{table}", "PUBLIC has write privileges.", "Revoke PUBLIC writes and grant only to intended roles.")
            cur.execute("""SELECT n.nspname,p.proname FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace
                WHERE n.nspname=ANY(%s) AND p.prosecdef AND NOT EXISTS
                (SELECT 1 FROM unnest(p.proconfig) v WHERE v LIKE 'search_path=%%')""", (schemas,))
            for schema, name in cur:
                add("PERM003", "high", f"{schema}.{name}", "SECURITY DEFINER function has mutable search_path.", "Set a trusted search_path and review EXECUTE grants.")
    return sorted(set(findings), key=lambda f: (f.rule, f.location))
