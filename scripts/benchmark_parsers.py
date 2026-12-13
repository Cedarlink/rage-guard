"""Compare parser grammar and PostgreSQL AST rule outcomes using synthetic SQL."""
import argparse
import json
import subprocess
import time
from unittest.mock import patch

from pglast import parser
from rage_guard.core import migrations

CASES = [
    ("table drop", "DROP TABLE x", "MIG001"),
    ("database drop", "DROP DATABASE x", "MIG001"),
    ("truncate", "TRUNCATE TABLE x", "MIG001"),
    ("index", "CREATE INDEX ix ON x(id)", "MIG002"),
    ("concurrent index", "CREATE INDEX CONCURRENTLY ix ON x(id)", ""),
    ("disable RLS", "ALTER TABLE x DISABLE ROW LEVEL SECURITY", "MIG003"),
    ("remove FORCE", "ALTER TABLE x NO FORCE ROW LEVEL SECURITY", "MIG003"),
    ("drop column", "ALTER TABLE x DROP COLUMN c", "MIG004"),
    ("change type", "ALTER TABLE x ALTER COLUMN c TYPE text", "MIG004"),
    ("set not null", "ALTER TABLE x ALTER COLUMN c SET NOT NULL", "MIG004"),
    ("policy", "CREATE POLICY p ON x TO authenticated USING (auth.uid() = id)", ""),
    ("dollar quote", "DO $$ BEGIN PERFORM 'DROP TABLE x'; END $$;", ""),
    ("comment and UTF-8", "/* café */ SELECT 'DROP TABLE x';\nDROP TABLE x;", "MIG001"),
    ("quoted identifier", 'ALTER TABLE "DROP TABLE" ENABLE ROW LEVEL SECURITY', ""),
    ("nested comment", "/* outer /* DROP TABLE x */ inner */ SELECT 1", ""),
    ("invalid syntax", "SELECT FROM WHERE;", None),
    ("broken quote", "SELECT 'unterminated", None),
]


def rules(sql, ast):
    if ast is None:
        return None
    with patch("rage_guard.core.parser.parse_sql_json", return_value=json.dumps(ast)):
        return ",".join(f.rule for f in migrations(sql, "synthetic.sql"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("node_module", help="Path to installed pgsql-parser module directory")
    cli.add_argument("--existing-tests", action="store_true",
                     help="Run the existing migration regression tests with the test adapter")
    args = cli.parse_args()
    import sqlglot
    import sqlparse
    from importlib.metadata import version

    batch = [sql for _, sql, _ in CASES]
    code = """
const fs = require('node:fs');
const parser = require(process.argv[1]);
const batch = JSON.parse(fs.readFileSync(0, 'utf8'));
(async () => {
  const out = [];
  for (const sql of batch) {
    try { out.push(await parser.parse(sql)); } catch { out.push(null); }
  }
  process.stdout.write(JSON.stringify(out));
})();
"""
    start = time.perf_counter()
    result = subprocess.run(
        ["node", "-e", code, args.node_module],
        input=json.dumps(batch), text=True, capture_output=True, check=True,
    )
    elapsed = round(1000 * (time.perf_counter() - start), 2)
    rows = []
    for (name, sql, expected), ast in zip(CASES, json.loads(result.stdout), strict=True):
        try:
            baseline = ",".join(f.rule for f in migrations(sql, "synthetic.sql"))
        except parser.ParseError:
            baseline = None
        try:
            sqlglot_types = [type(node).__name__ for node in sqlglot.parse(sql, read="postgres")]
        except (sqlglot.errors.ParseError, sqlglot.errors.TokenError):
            sqlglot_types = []
        rows.append({"case": name, "expected": expected, "pglast": baseline,
                     "pgsql_parser": rules(sql, ast), "sqlglot_node_types": sqlglot_types,
                     "sqlparse_statements": len(sqlparse.parse(sql))})
    from pathlib import Path
    npm = json.loads((Path(args.node_module) / "package.json").read_text())
    regression = None
    if args.existing_tests:
        from contextlib import redirect_stdout
        from io import StringIO
        import pytest

        def node_parse(sql):
            result = subprocess.run(
                ["node", "-e", code, args.node_module],
                input=json.dumps([sql]), capture_output=True, text=True, timeout=10, check=True,
            )
            ast, = json.loads(result.stdout)
            if ast is None:
                raise parser.ParseError("Synthetic parser rejected SQL", 0)
            return json.dumps(ast)

        selection = (
            "test_migrations or test_sql_literals_and_comments or test_invalid_sql_fails_closed "
            "or test_drop_index_is_not_data_loss or test_dollar_quoted_body_not_executed "
            "or test_drop_database or test_utf8_statement_line or test_migration_locations"
        )
        output = StringIO()
        with patch.object(parser, "parse_sql_json", node_parse), redirect_stdout(output):
            status = pytest.main(["-q", "-k", selection])
        regression = {"exit_code": int(status), "output": output.getvalue()}
    print(json.dumps({"versions": {**{name: version(name) for name in ("pglast", "sqlglot", "sqlparse")},
                                   "pgsql-parser": npm["version"]},
                      "node_batch_wall_ms_including_startup": elapsed, "cases": rows,
                      "existing_migration_tests_via_node_adapter": regression}, indent=2))
    if regression and regression["exit_code"]:
        raise SystemExit("Node adapter regression tests failed")
    if any(row["pglast"] != row["expected"] for row in rows):
        raise SystemExit("Baseline fixture mismatch")


if __name__ == "__main__":
    main()
