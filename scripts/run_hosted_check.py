"""Prompt locally for one disposable Supabase endpoint and run the probe."""
import argparse
from getpass import getpass
import os
from pathlib import Path
import subprocess
import sys

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument("endpoint", choices=["direct", "session-pooler", "transaction-pooler"])
cli.add_argument("project_ref")
args = cli.parse_args()
if not sys.stdin.isatty():
    cli.error("Use an interactive terminal so the connection string can be entered privately")
dsn = getpass("Disposable audit DSN (hidden): ")
env = {k: v for k, v in os.environ.items() if not k.startswith("PG")}
env["RAGE_GUARD_DATABASE_URL"] = dsn
probe = Path(__file__).with_name("verify_transport.py")
sys.exit(subprocess.run([sys.executable, probe, args.endpoint, "--hosted-project-ref", args.project_ref],
                        env=env, check=False).returncode)
