import argparse
import os
import sys
import tempfile
from pathlib import Path
from .core import scan, report
from .database import audit

def main(argv=None):
    p = argparse.ArgumentParser(description="RAGE LABS / RAGE GUARD — PostgreSQL security auditing")
    p.add_argument("--version", action="version", version="0.1.0")
    p.add_argument("path", nargs="?", default=".")
    p.add_argument("--strict", action="store_true", help="Exit 2 when files were skipped")
    p.add_argument("--database", action="store_true", help="Audit RAGE_GUARD_DATABASE_URL; never pass credentials as arguments")
    p.add_argument("--schema", action="append", help="Database schema (repeatable); defaults to public")
    p.add_argument("--format", choices=["markdown", "json", "sarif"], default="markdown")
    p.add_argument("--output", type=Path)
    p.add_argument("--fail-on", choices=["medium","high","critical","none"], default="high")
    args = p.parse_args(argv)
    try:
        root = Path(args.path)
        if not root.is_dir():
            raise ValueError("Invalid directory")
        findings, skipped = scan(root)
        if args.database:
            findings.extend(audit(os.environ["RAGE_GUARD_DATABASE_URL"], args.schema or ["public"]))
        output = report(findings, skipped, args.format)
        if args.output:
            # Atomic replacement prevents partial reports and does not follow a destination symlink.
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.output.parent,
                                             prefix=".rage-guard-", delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(output + "\n")
            try:
                temporary.replace(args.output)
            finally:
                temporary.unlink(missing_ok=True)
        else:
            print(output)
        levels = {"medium": 1, "high": 2, "critical": 3, "none": 4}
        if args.strict and skipped:
            return 2
        return int(any(levels[f.severity] >= levels[args.fail_on] for f in findings))
    except Exception:
        # Driver/parser errors can contain credentials or source. Do not echo them.
        print("RAGE GUARD: scan incomplete. Check input SQL, file permissions, database configuration and connectivity. No clean result issued.", file=sys.stderr)
        return 2

if __name__ == "__main__":
    sys.exit(main())
