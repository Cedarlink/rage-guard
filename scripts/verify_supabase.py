"""Run only against a fresh disposable Supabase database. Creates and drops fixtures."""

import os

import psycopg
from psycopg.conninfo import make_conninfo

from rage_guard.database import audit


def main():
    dsn = os.environ["RAGE_GUARD_TEST_DATABASE_URL"]
    with psycopg.connect(dsn) as conn:
        names = conn.execute("""
            SELECT to_regprocedure('auth.uid()'), to_regrole('anon'),
                   to_regrole('authenticated'), to_regrole('service_role')
        """).fetchone()
        if not all(names):
            raise RuntimeError("Official Supabase auth function or roles are missing")
        conn.execute("CREATE SCHEMA rg_supabase_specific")
        conn.execute("CREATE TABLE rg_supabase_specific.documents(owner_id uuid)")
        conn.execute("ALTER TABLE rg_supabase_specific.documents ENABLE ROW LEVEL SECURITY")
        conn.execute("ALTER TABLE rg_supabase_specific.documents FORCE ROW LEVEL SECURITY")
        conn.execute("""
            CREATE POLICY tenant ON rg_supabase_specific.documents
            TO authenticated USING (owner_id = auth.uid())
        """)
        conn.execute("CREATE ROLE rg_supabase_reader LOGIN")

    try:
        reader = make_conninfo(dsn, user="rg_supabase_reader")
        findings = audit(reader, ["rg_supabase_specific"])
        if any(f.location == "rg_supabase_specific.documents" for f in findings):
            raise RuntimeError("Unexpected finding on the tenant policy")
        with psycopg.connect(dsn) as conn:
            tenant = "11111111-1111-4111-8111-111111111111"
            other_tenant = "22222222-2222-4222-8222-222222222222"
            conn.execute("SELECT set_config('request.jwt.claim.sub', %s, true)", (tenant,))
            if str(conn.execute("SELECT auth.uid()").fetchone()[0]) != tenant:
                raise RuntimeError("Supabase auth.uid() did not match the fixture subject")
            conn.execute("GRANT USAGE ON SCHEMA rg_supabase_specific TO authenticated")
            conn.execute("GRANT SELECT ON rg_supabase_specific.documents TO authenticated")
            conn.execute(
                "INSERT INTO rg_supabase_specific.documents VALUES (%s), (%s)",
                (tenant, other_tenant),
            )
            conn.execute("SET LOCAL ROLE authenticated")
            visible = conn.execute("SELECT owner_id FROM rg_supabase_specific.documents").fetchall()
            if [str(row[0]) for row in visible] != [tenant]:
                raise RuntimeError("Authenticated tenant did not see exactly its own row")
    finally:
        with psycopg.connect(dsn) as conn:
            conn.execute("DROP SCHEMA rg_supabase_specific CASCADE")
            conn.execute("DROP ROLE rg_supabase_reader")
    print("PASS: Supabase auth.uid(), authenticated tenant isolation and least-privilege audit")


if __name__ == "__main__":
    main()
