"""Check a direct or pooled connection with a dedicated disposable audit login."""
import argparse
import os
import re
import sys

import psycopg
from psycopg.conninfo import conninfo_to_dict

from rage_guard.database import audit


def verify_hosted_target(dsn, project_ref, endpoint):
    """Restrict hosted checks to the operator's named disposable project."""
    if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
        raise ValueError("Invalid Supabase project reference")
    settings = conninfo_to_dict(dsn)
    if any(key in settings for key in ("service", "hostaddr", "options")):
        raise ValueError("Hosted fixture DSN contains an unsupported override")
    if settings.get("sslmode") != "verify-full" or settings.get("dbname") != "postgres":
        raise ValueError("Hosted checks require verified TLS and the postgres database")
    host = settings.get("host", "")
    if endpoint == "direct":
        expected = host == f"db.{project_ref}.supabase.co"
        expected = expected and settings.get("port", "5432") == "5432"
        expected = expected and settings.get("user") == "rg_cert_transport"
    else:
        expected = bool(re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com", host))
        expected = expected and settings.get("port") == ("6543" if endpoint == "transaction-pooler" else "5432")
        expected = expected and settings.get("user") == f"rg_cert_transport.{project_ref}"
    if not expected:
        raise ValueError("DSN does not match this fixture endpoint")


def verify(dsn, schema):
    findings = audit(dsn, [schema])
    if not any(f.rule == "RLS001" and f.location == f"{schema}.transport_fixture" for f in findings):
        raise RuntimeError("Expected fixture finding absent")
    with psycopg.connect(dsn, connect_timeout=10, prepare_threshold=None) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        if conn.execute("SHOW transaction_read_only").fetchone()[0] != "on":
            raise RuntimeError("Connection is not read only")
        if conn.execute(
            "SELECT has_table_privilege(current_user, c.oid, 'SELECT') "
            "FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = %s AND c.relname = 'transport_fixture'", (schema,)
        ).fetchone() != (False,):
            raise RuntimeError("Audit login can read fixture data")
        try:
            conn.execute("CREATE SCHEMA rage_guard_read_only_probe")
        except psycopg.errors.ReadOnlySqlTransaction:
            conn.rollback()
        else:
            conn.rollback()
            raise RuntimeError("Read-only transaction did not reject a write")
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '150ms'")
        try:
            conn.execute("SELECT pg_catalog.pg_sleep(0.6)")
        except psycopg.errors.QueryCanceled:
            conn.rollback()
        else:
            raise RuntimeError("Statement timeout did not fire")
        if conn.execute("SELECT 1").fetchone() != (1,):
            raise RuntimeError("Connection did not recover after rollback")
    if not conn.closed:
        raise RuntimeError("Client connection was not closed")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("endpoint", choices=["direct", "session-pooler", "transaction-pooler"])
    cli.add_argument("--schema", default="rage_guard_transport")
    cli.add_argument("--hosted-project-ref")
    args = cli.parse_args()
    try:
        dsn = os.environ["RAGE_GUARD_DATABASE_URL"]
        if args.hosted_project_ref:
            verify_hosted_target(dsn, args.hosted_project_ref, args.endpoint)
        verify(dsn, args.schema)
    except (KeyError, ValueError, RuntimeError, psycopg.Error):
        print(f"FAIL: {args.endpoint} audit or transport verification failed.", file=sys.stderr)
        return 2
    print(f"PASS: {args.endpoint} read-only settings, fixture detection and timeout.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
