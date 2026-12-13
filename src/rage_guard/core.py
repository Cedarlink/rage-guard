"""Independent, conservative security checks. Never return source snippets."""
from bisect import bisect_right
from dataclasses import dataclass, asdict
import json
import os
import re
import stat
from pathlib import Path
from pglast import parser

@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    location: str
    line: int
    message: str
    remediation: str

_STMT_TRIVIA = re.compile(rb"[ \t\n\r\f\v]+|--[^\r\n]*|/\*")
_COMMENT_BOUNDARY = re.compile(rb"/\*|\*/")
_LINE_END = re.compile(rb"\r\n|[\r\n]")


def _statement_start(source: bytes, offset: int) -> int:
    """Advance a PostgreSQL UTF-8 source offset to the first SQL token."""
    if not 0 <= offset < len(source) or source[offset] & 0xC0 == 0x80:
        raise ValueError("Invalid parser statement offset")
    while match := _STMT_TRIVIA.match(source, offset):
        offset = match.end()
        if match[0] != b"/*":
            continue
        depth = 1
        while depth:
            boundary = _COMMENT_BOUNDARY.search(source, offset)
            if boundary is None:
                raise ValueError("Unterminated comment before statement")
            depth += 1 if boundary[0] == b"/*" else -1
            offset = boundary.end()
    if offset == len(source):
        raise ValueError("Parser statement has no SQL token")
    return offset


def migrations(sql: str, location: str) -> list[Finding]:
    tree = json.loads(parser.parse_sql_json(sql))
    source = sql.encode("utf-8")
    line_ends = [match.end() for match in _LINE_END.finditer(source)]
    found = []
    def add(rule, message, fix, line):
        found.append(Finding(rule, "high", location, line, message, fix))
    for raw in tree["stmts"]:
        stmt = raw["stmt"]
        offset = _statement_start(source, raw.get("stmt_location", 0))
        line = bisect_right(line_ends, offset) + 1
        if ("DropStmt" in stmt and stmt["DropStmt"].get("removeType") in {"OBJECT_TABLE", "OBJECT_SCHEMA", "OBJECT_DATABASE", "OBJECT_TYPE"}) or "TruncateStmt" in stmt or "DropdbStmt" in stmt:
            add("MIG001", "Destructive schema or data operation.", "Stage removal, verify backups and review dependencies.", line)
        if "IndexStmt" in stmt and not stmt["IndexStmt"].get("concurrent"):
            add("MIG002", "Index creation may block writes.", "Consider CREATE INDEX CONCURRENTLY outside a transaction.", line)
        for item in stmt.get("AlterTableStmt", {}).get("cmds", []):
            kind = item["AlterTableCmd"].get("subtype")
            if kind in {"AT_DisableRowSecurity", "AT_NoForceRowSecurity"}:
                add("MIG003", "Migration weakens row security.", "Retain RLS and review intentional owner bypass.", line)
            if kind in {"AT_DropColumn", "AT_AlterColumnType", "AT_SetNotNull"}:
                add("MIG004", "Potentially destructive or blocking table alteration.", "Use staged changes and validate against representative data.", line)
    return found

PATTERNS = [
    ("SEC001", re.compile(r"sb_secret_[A-Za-z0-9_-]{20,}"), "Supabase secret key"),
    ("SEC002", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Private key"),
    ("SEC003", re.compile(r"postgres(?:ql)?://[^\s:/]+:[^\s@]+@"), "Database password URI"),
    ("SEC004", re.compile(r"(?:ghp_|github_pat_)[A-Za-z0-9_]{30,}"), "GitHub token"),
]
def secrets(text: str, location: str) -> list[Finding]:
    found = []
    for rule, pattern, label in PATTERNS:
        for match in pattern.finditer(text):
            found.append(Finding(rule, "critical", location, text[:match.start()].count("\n")+1,
                                 label + " detected (value redacted).", "Revoke and rotate; remove from source and history."))
    # Legacy Supabase service-role JWTs; public anon JWTs are intentionally excluded.
    import base64
    for match in re.finditer(r"eyJ[A-Za-z0-9_-]+\.([A-Za-z0-9_-]+)\.[A-Za-z0-9_-]+", text):
        try:
            payload = json.loads(base64.urlsafe_b64decode(match[1] + "=" * (-len(match[1]) % 4)))
            if isinstance(payload, dict) and payload.get("role") == "service_role":
                found.append(Finding("SEC005", "critical", location, text[:match.start()].count("\n")+1,
                                     "Service-role JWT detected (value redacted).", "Rotate the credential and remove it from history."))
        except (ValueError, UnicodeError):
            pass
    return found

SKIP = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"}
def _is_indirect(path: Path) -> bool:
    """Recognize links and Windows reparse points without following them."""
    metadata = path.lstat()
    attributes = getattr(metadata, "st_file_attributes", 0)
    return stat.S_ISLNK(metadata.st_mode) or bool(
        attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def scan(root: Path):
    findings, skipped = [], []
    def traversal_error(error):
        raise error
    paths = []
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=traversal_error):
        for name in list(dirs):
            path = Path(directory) / name
            if name in SKIP:
                dirs.remove(name)
            elif _is_indirect(path):
                skipped.append(path.relative_to(root).as_posix())
                dirs.remove(name)
        paths.extend(Path(directory) / name for name in files)
    for path in sorted(paths):
        relative = path.relative_to(root)
        if any(part in SKIP for part in relative.parts) :
            continue
        if _is_indirect(path):
            skipped.append(relative.as_posix()); continue
        if path.is_dir():
            continue
        if not path.is_file():
            skipped.append(relative.as_posix()); continue
        if path.stat().st_size > 2_000_000:
            skipped.append(relative.as_posix()); continue
        try:
            with path.open("rb") as handle:
                raw = handle.read(2_000_001)
            if len(raw) > 2_000_000 or b"\x00" in raw:
                skipped.append(relative.as_posix()); continue
            content = raw.decode("utf-8")
        except UnicodeError:
            skipped.append(relative.as_posix()); continue
        findings.extend(secrets(content, relative.as_posix()))
        if path.suffix.lower() == ".sql":
            findings.extend(migrations(content, relative.as_posix()))
    return findings, skipped

def _markdown_location(location: str) -> str:
    # Entities render as literal characters rather than Markdown link syntax.
    return re.sub(r"[^a-zA-Z0-9 ./_-]", lambda m: f"&#{ord(m[0])};", ascii(location))


def report(findings, skipped, format):
    findings = sorted(set(findings), key=lambda f: (f.location, f.line, f.rule))
    data = [asdict(f) for f in findings]
    if format == "json":
        return json.dumps({"tool": "RAGE GUARD", "schema_version": 1, "findings": data, "skipped": skipped}, indent=2)
    if format == "sarif":
        return json.dumps({"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "runs": [{"invocations": [{"executionSuccessful": True, "toolExecutionNotifications": [{"level": "warning", "message": {"text": f"{len(skipped)} files skipped; retain JSON report for paths."}}] if skipped else []}], "tool": {"driver": {"name": "RAGE GUARD"}}, "results": [
                {"ruleId": f.rule, "level": "error" if f.severity in ("critical", "high") else "warning",
                 "message": {"text": f.message + " " + f.remediation},
                 "locations": [{"physicalLocation": {"artifactLocation": {"uri": __import__("urllib.parse", fromlist=["quote"]).quote(f.location)},
                    "region": {"startLine": f.line}}}]} for f in findings]}]}, indent=2)
    return "\n".join(["# RAGE LABS / RAGE GUARD", "", f"{len(findings)} findings; {len(skipped)} skipped files.", ""] +
        [f"- **{f.severity.upper()} {f.rule}** {_markdown_location(f.location)}:{f.line} — {f.message} {f.remediation}" for f in findings])
