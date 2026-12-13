import json
import pytest
from rage_guard.core import migrations, secrets, scan, report
from rage_guard.cli import main

@pytest.mark.parametrize("sql,rule", [
    ("DROP TABLE users", "MIG001"), ("TRUNCATE users", "MIG001"),
    ("CREATE INDEX ix ON users(id)", "MIG002"),
    ("ALTER TABLE users DISABLE ROW LEVEL SECURITY", "MIG003"),
    ("ALTER TABLE users DROP COLUMN email", "MIG004"),
])
def test_migrations(sql, rule):
    assert migrations(sql, "migration.sql")[0].rule == rule

def test_sql_literals_and_comments():
    assert migrations("-- DROP TABLE users;\nSELECT 'DROP TABLE users';", "x") == []
    assert migrations("CREATE INDEX CONCURRENTLY ix ON users(id)", "x") == []

def test_invalid_sql_fails_closed(tmp_path, capsys):
    (tmp_path / "bad.sql").write_text("invalid sql password_here")
    assert main([str(tmp_path)]) == 2
    assert "password_here" not in capsys.readouterr().err

def test_redaction():
    token = "sb_secret_" + "a" * 30
    results = secrets(token, "x")
    assert results
    for fmt in ["json", "sarif", "markdown"]:
        assert token not in report(results, [], fmt)

def test_legacy_jwt():
    import base64
    payload = base64.urlsafe_b64encode(b'{"role":"service_role"}').decode().rstrip("=")
    assert secrets("eyJabc." + payload + ".signature", "x")[0].rule == "SEC005"

def test_symlink(tmp_path):
    (tmp_path / "link").symlink_to("/etc/passwd")
    assert scan(tmp_path) == ([], ["link"])

def test_exit_and_json(tmp_path, capsys):
    (tmp_path / "change.sql").write_text("DROP TABLE x")
    assert main([str(tmp_path), "--format", "json"]) == 1
    assert json.loads(capsys.readouterr().out)["findings"]
    assert main([str(tmp_path), "--fail-on", "none"]) == 0

def test_database_integration():
    import os
    from rage_guard.database import audit
    dsn = os.getenv("RAGE_GUARD_TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("Requires disposable PostgreSQL")
    import psycopg
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("CREATE SCHEMA IF NOT EXISTS rage_guard_test")
        conn.execute("CREATE TABLE IF NOT EXISTS rage_guard_test.exposed(id int)")
        conn.execute("GRANT INSERT ON rage_guard_test.exposed TO PUBLIC")
    try:
        rules = {f.rule for f in audit(dsn, ["rage_guard_test"])}
        assert {"RLS001", "PERM002"} <= rules
    finally:
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute("DROP SCHEMA rage_guard_test CASCADE")
