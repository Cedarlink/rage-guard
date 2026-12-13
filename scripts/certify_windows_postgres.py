"""Run one native Windows certification cell against an isolated PostgreSQL fixture."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import urlopen

ARCHIVES = {
    "15.20": "d98c5e3d41f7102c213108abb4113db1ef85d7a47f6c1857cba3bf538ce93115",
    "16.16": "77dd8768251d210428309a57c5619be138fbb9c8b59f8ba2358e9e13394fd94a",
    "17.12": "7abb702ed3b9b82fe2807e48938f53638ee61f91f9f79454895c28b9205b956a",
}
REGISTRY = "https://registry.npmjs.org/@embedded-postgres/windows-x64/-"


def unpack_postgres(version, folder):
    package_version = f"{version}.0-beta.19"
    archive = folder / "postgresql.tar.gz"
    with urlopen(f"{REGISTRY}/windows-x64-{package_version}.tgz", timeout=60) as response:
        with archive.open("wb") as out:
            shutil.copyfileobj(response, out)
    with archive.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != ARCHIVES[version]:
            raise ValueError("PostgreSQL fixture archive checksum mismatch")
    with tarfile.open(archive) as package:
        for member in package:
            if member.name.startswith("package/native/"):
                package.extract(member, folder, filter="data")
    return folder / "package" / "native" / "bin"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--postgres", required=True, choices=ARCHIVES)
    parser.add_argument("--python", type=Path, default=Path(sys.executable),
                        help="Python interpreter under test")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if platform.system() != "Windows" or platform.machine().lower() not in {"amd64", "x86_64"}:
        parser.error("A native Windows x64 Python interpreter is required")

    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("PG", "RAGE_GUARD_"))
           and key not in {"PYTHONHOME", "PYTHONPATH"}}
    harness = Path(__file__).with_name("certify_native.py").resolve()
    with tempfile.TemporaryDirectory(prefix="rage-guard-pg-") as scratch:
        folder = Path(scratch)
        bin_dir = unpack_postgres(args.postgres, folder)
        # Keep PostgreSQL libraries ahead of other runner libraries for fixture processes.
        pg_env = dict(env, PATH=os.pathsep.join((str(bin_dir), env["PATH"])))
        server = subprocess.check_output([bin_dir / "postgres.exe", "--version"], env=pg_env, text=True).strip()
        if not re.fullmatch(rf"postgres \(PostgreSQL\) {re.escape(args.postgres)}(?:\s.*)?", server):
            raise RuntimeError("Unexpected PostgreSQL fixture version")
        print(server, flush=True)
        data = folder / "data"
        ctl = [bin_dir / "pg_ctl.exe", "-D", data]
        subprocess.run([bin_dir / "initdb.exe", "-D", data, "--username=postgres",
                        "--auth=trust", "--no-locale", "--encoding=UTF8"], env=pg_env, check=True)
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]

        log = folder / "postgresql.log"
        try:
            subprocess.run([*ctl, "-l", log, "-o", f"-h 127.0.0.1 -p {port}", "-w", "start"],
                           env=pg_env, check=True)
            # pg_ctl waits for this temporary cluster before the harness connects.
            evidence = folder / "cell.json"
            dsn = f"host=127.0.0.1 port={port} dbname=postgres user=postgres connect_timeout=5"
            subprocess.run(
                [sys.executable, harness, "--platform", "windows-x64", "--python", args.python.resolve(),
                 "--one-python", "--live-disposable", "--output", evidence],
                env=dict(env, RAGE_GUARD_TEST_DATABASE_URL=dsn), check=True,
            )
        finally:
            if (data / "postmaster.pid").exists():
                subprocess.run([*ctl, "-m", "fast", "-w", "stop"], env=pg_env, check=True)

        result = json.loads(evidence.read_text(encoding="utf-8"))
        result["postgresql"] = {
            "version": args.postgres,
            "server_os": f"{platform.system()} {platform.release()}",
            "machine": platform.machine().lower(),
            "fixture": "disposable loopback",
            "fixture_python": platform.python_version(),
            "binary_archive_sha256": ARCHIVES[args.postgres],
        }
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
