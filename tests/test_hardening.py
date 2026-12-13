import json
import os
import subprocess
import sys
import pytest
from rage_guard.core import migrations, scan, secrets, report
from rage_guard.cli import main

@pytest.mark.parametrize("args", [["--help"], ["--version"]])
def test_cli_info(args):
    result = subprocess.run([sys.executable, "-m", "rage_guard.cli", *args], capture_output=True)
    assert result.returncode == 0

@pytest.mark.parametrize("fmt", ["markdown", "json", "sarif"])
def test_output_file(tmp_path, fmt):
    root = tmp_path / "source"
    root.mkdir()
    out = tmp_path / "report"
    assert main([str(root), "--format", fmt, "--output", str(out)]) == 0
    assert out.read_text()
    if fmt != "markdown":
        json.loads(out.read_text())

@pytest.mark.parametrize("level,expected", [("medium",1),("high",1),("critical",0),("none",0)])
def test_thresholds(tmp_path, level, expected):
    (tmp_path / "migration.sql").write_text("DROP TABLE x")
    assert main([str(tmp_path), "--fail-on", level]) == expected

def test_invalid_directory(tmp_path):
    assert main([str(tmp_path / "missing")]) == 2

def test_missing_database_environment(tmp_path, monkeypatch):
    monkeypatch.delenv("RAGE_GUARD_DATABASE_URL", raising=False)
    assert main([str(tmp_path), "--database"]) == 2

def test_skip_binary_and_large(tmp_path):
    (tmp_path / "binary").write_bytes(b"abc\x00")
    (tmp_path / "large").write_bytes(b"x" * 2_000_001)
    assert scan(tmp_path) == ([], ["binary", "large"])

def test_drop_index_is_not_data_loss():
    assert migrations("DROP INDEX old_index", "x") == []

def test_anon_is_public():
    import base64
    payload = base64.urlsafe_b64encode(b'{"role":"anon"}').decode().rstrip("=")
    assert secrets("eyJabc." + payload + ".signature", "x") == []

def test_dollar_quoted_body_not_executed():
    assert migrations("DO $$ BEGIN EXECUTE 'DROP TABLE x'; END $$", "x") == []

def test_sarif_skips_visible():
    doc = json.loads(report([], ["binary"], "sarif"))
    assert doc["runs"][0]["invocations"][0]["toolExecutionNotifications"]

def test_live_least_privilege_and_supabase_patterns(tmp_path):
    dsn = os.getenv("RAGE_GUARD_TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("Requires disposable PostgreSQL")
    import psycopg
    from psycopg.conninfo import make_conninfo
    from rage_guard.database import audit
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute("CREATE ROLE rage_guard_reader LOGIN")
        conn.execute("CREATE SCHEMA rg_fixture")
        conn.execute("CREATE TABLE rg_fixture.protected(id uuid)")
        conn.execute("ALTER TABLE rg_fixture.protected ENABLE ROW LEVEL SECURITY")
        conn.execute("ALTER TABLE rg_fixture.protected FORCE ROW LEVEL SECURITY")
        conn.execute("CREATE POLICY tenant ON rg_fixture.protected USING (id = nullif(current_setting('request.jwt.claim.sub',true),'')::uuid)")
        conn.execute("CREATE TABLE rg_fixture.open(id int)")
        conn.execute("ALTER TABLE rg_fixture.open ENABLE ROW LEVEL SECURITY")
        conn.execute("CREATE POLICY open_policy ON rg_fixture.open USING (true)")
        conn.execute("CREATE FUNCTION rg_fixture.definer() RETURNS int LANGUAGE sql SECURITY DEFINER AS 'SELECT 1'")
    try:
        reader = make_conninfo(dsn, user="rage_guard_reader", password="")
        findings = audit(reader, ["rg_fixture"])
        assert {"RLS003", "RLS004", "PERM003"} <= {f.rule for f in findings}
        assert not [f for f in findings if f.location == "rg_fixture.protected"]
        with pytest.raises(ValueError):
            audit(reader, ["rg_fixture'; DROP SCHEMA rg_fixture CASCADE; --"])
        with psycopg.connect(reader, options="-c default_transaction_read_only=on") as conn:
            assert conn.execute("SHOW transaction_read_only").fetchone()[0] == "on"
            with pytest.raises(psycopg.errors.ReadOnlySqlTransaction):
                conn.execute("CREATE TABLE public.should_not_exist(id int)")
        with psycopg.connect(reader) as conn:
            assert not conn.execute("SELECT has_table_privilege(current_user,c.oid,'SELECT') FROM pg_class c JOIN pg_namespace n ON c.relnamespace=n.oid WHERE n.nspname='rg_fixture' AND c.relname='protected'").fetchone()[0]
        # Exercise the actual CLI database path.
        env = dict(os.environ, RAGE_GUARD_DATABASE_URL=reader)
        result = subprocess.run([sys.executable, "-m", "rage_guard.cli", str(tmp_path), "--database", "--schema", "rg_fixture", "--format", "json"], env=env, capture_output=True)
        assert result.returncode == 1, result.stderr
        assert json.loads(result.stdout)["findings"]
    finally:
        with psycopg.connect(dsn, autocommit=True) as conn:
            conn.execute("DROP SCHEMA rg_fixture CASCADE")
            conn.execute("DROP ROLE rage_guard_reader")

def test_strict_skips(tmp_path):
    (tmp_path / "binary").write_bytes(b"\x00")
    assert main([str(tmp_path), "--strict"]) == 2

def test_atomic_report_does_not_overwrite_symlink_target(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    target = tmp_path / "target"
    target.write_text("preserve")
    link = tmp_path / "report"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("Symlink creation unavailable on this platform")
    assert main([str(source), "--output", str(link)]) == 0
    assert target.read_text() == "preserve"
    assert not link.is_symlink()

@pytest.mark.parametrize("text,rule", [
    ("postgresql://" + "user:synthetic@localhost/db", "SEC003"),
    ("-----BEGIN " + "PRIVATE KEY-----", "SEC002"),
    ("ghp_" + "a" * 36, "SEC004"),
])
def test_secret_formats(text, rule):
    findings = secrets(text, "fixture")
    assert findings[0].rule == rule
    for fmt in ["json", "markdown", "sarif"]:
        assert text not in report(findings, [], fmt)

def test_output_error(tmp_path):
    assert main([str(tmp_path), "--output", str(tmp_path / "missing" / "out")]) == 2

def test_invalid_option():
    result = subprocess.run([sys.executable, "-m", "rage_guard.cli", "--format", "invalid"], capture_output=True)
    assert result.returncode == 2

def test_drop_database():
    assert migrations("DROP DATABASE old_database", "x")[0].rule == "MIG001"

def test_utf8_statement_line():
    sql = "SELECT 'éééé';\nDROP TABLE x;\nSELECT 1;"
    assert migrations(sql, "x")[0].line == 2  # first SQL token follows the newline

def test_directory_symlink_not_followed(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret").write_text("sb_secret_" + "x" * 30)
    root = tmp_path / "source"
    root.mkdir()
    try:
        (root / "link").symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Native runner must enable symlink privileges")
    assert scan(root) == ([], ["link"])

def test_traversal_error_fails_closed(tmp_path, monkeypatch):
    import rage_guard.core as core
    def broken_walk(*args, **kwargs):
        kwargs["onerror"](PermissionError("sensitive path"))
        return []
    monkeypatch.setattr(core.os, "walk", broken_walk)
    assert main([str(tmp_path)]) == 2

def test_report_location_renders_as_literal_text():
    from rage_guard.core import Finding
    path = "folder/[review](https://example.invalid)/<tag>\nsource.sql"
    finding = Finding("TEST", "high", path, 1, "Finding.", "Review.")
    rendered = report([finding], [], "markdown")
    assert "[review]" not in rendered
    assert "https://" not in rendered
    assert "<tag>" not in rendered
    assert "&#91;review&#93;" in rendered
    assert "&#92;nsource.sql" in rendered
    assert json.loads(report([finding], [], "json"))["findings"][0]["location"] == path


def test_windows_reparse_point_classification(monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace
    import stat
    from rage_guard.core import _is_indirect

    monkeypatch.setattr(Path, "lstat", lambda _: SimpleNamespace(
        st_mode=stat.S_IFDIR,
        st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
    ))
    assert _is_indirect(Path("synthetic-junction"))


@pytest.mark.parametrize("prefix", ["العربية", "café", "中文", "😀", "العربية café 中文 😀"])
@pytest.mark.parametrize("ending", ["\n", "\r\n", "\r"])
def test_migration_locations_normalize_byte_offsets(prefix, ending):
    sql = f"SELECT '{prefix}';{ending}/* {prefix} /* nested */ */{ending}DROP TABLE x;"
    assert [(f.rule, f.line) for f in migrations(sql, "x")] == [("MIG001", 3)]


def test_migration_locations_follow_first_sql_token_with_mixed_endings():
    sql = "-- تعليق 😀\r\n/* café\n 中文 */\rALTER TABLE x\n DROP COLUMN a;\r\n-- second\rDROP TABLE x;"
    assert [(f.rule, f.line) for f in migrations(sql, "x")] == [
        ("MIG004", 4), ("MIG001", 7)
    ]
