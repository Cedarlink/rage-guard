"""Verify the candidate on the requested native architecture and Python versions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = {"macos-arm64": ("Darwin", {"arm64", "aarch64"}),
             "windows-x64": ("Windows", {"amd64", "x86_64"}),
             "linux-x64": ("Linux", {"x86_64", "amd64"})}


def run(command, *, cwd, env):
    subprocess.run(command, cwd=cwd, env=env, check=True)


def inspect(python, env):
    code = """
import json, platform, sys
print(json.dumps({"system": platform.system(), "machine": platform.machine().lower(),
                  "python": platform.python_version(), "implementation": platform.python_implementation(),
                  "minor": list(sys.version_info[:2])}))
"""
    return json.loads(subprocess.check_output([python, "-c", code], env=env, text=True))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--platform", choices=PLATFORMS, required=True)
    cli.add_argument("--python", action="append", required=True, help="Interpreter path; repeat for each version")
    cli.add_argument("--one-python", action="store_true", help="Permit a single matrix interpreter in CI")
    cli.add_argument("--live-disposable", action="store_true",
                     help="Include database tests using RAGE_GUARD_TEST_DATABASE_URL. Fresh fixture only.")
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    target, machines = PLATFORMS[args.platform]
    environment = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTHONHOME"}}
    if platform.system() != target or platform.machine().lower() not in machines:
        cli.error("Host does not match the requested native platform")
    if args.live_disposable:
        if not environment.get("RAGE_GUARD_TEST_DATABASE_URL"):
            cli.error("Disposable database URL required")
    else:
        environment.pop("RAGE_GUARD_TEST_DATABASE_URL", None)
    rows = [inspect(python, environment) for python in args.python]
    versions = {tuple(row["minor"]) for row in rows}
    expected = {(3, 11), (3, 12), (3, 13)}
    if any(row["system"] != target or row["machine"] not in machines
           or row["implementation"] != "CPython" for row in rows):
        cli.error("Every interpreter must be native CPython")
    if args.one_python:
        if len(rows) != 1 or not versions <= expected:
            cli.error("Provide a single supported interpreter")
    elif len(rows) != 3 or versions != expected:
        cli.error("Provide native Python 3.11, 3.12 and 3.13")

    results = []
    for executable, row in zip(args.python, rows, strict=True):
        with tempfile.TemporaryDirectory(prefix="rage-guard-native-") as directory:
            folder = Path(directory)
            run([executable, "-m", "venv", folder / "env"], cwd=ROOT, env=environment)
            windows = target == "Windows"
            python = folder / "env" / ("Scripts/python.exe" if windows else "bin/python")
            run([python, "-m", "pip", "install", ".[dev]"], cwd=ROOT, env=environment)
            test = [python, "-m", "pytest", "-q", "-ra", "--junitxml", folder / "pytest.xml"]
            if not args.live_disposable:
                test += ["-k", "not integration and not live"]
            run(test, cwd=ROOT, env=environment)
            from xml.etree import ElementTree
            suite = ElementTree.parse(folder / "pytest.xml").find(".//testsuite")
            if suite is None or int(suite.attrib["skipped"]) or not int(suite.attrib["tests"]):
                raise RuntimeError("Native certification requires executed tests and zero skips")
            if windows:
                # A real NTFS junction protects a fixture outside the scanned directory.
                source = folder / "junction-source"
                outside = folder / "outside"
                source.mkdir()
                outside.mkdir()
                link = source / "junction"
                (outside / "migration.sql").write_text("DROP TABLE synthetic_example;", encoding="utf-8")
                run([os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe"),
                     "/d", "/c", "mklink", "/J", link, outside], cwd=folder, env=environment)
                try:
                    command = [python, "-m", "rage_guard.cli", source, "--strict", "--format", "json"]
                    checked = subprocess.run(command, env=environment, cwd=folder, capture_output=True, text=True)
                    result = json.loads(checked.stdout)
                    if checked.returncode != 2 or result["findings"] or result["skipped"] != ["junction"]:
                        raise RuntimeError("Native Windows junction traversal safety check failed")
                finally:
                    link.rmdir()
            dist = folder / "dist"
            run([python, "-m", "build", "--outdir", dist], cwd=ROOT, env=environment)
            run([python, ROOT / "scripts/release_integrity.py", dist], cwd=ROOT, env=environment)
            wheel_environment = dict(environment, RAGE_GUARD_SMOKE_DIST=str(dist))
            run([python, ROOT / "scripts/smoke_wheel.py"], cwd=ROOT, env=wheel_environment)
            row.update(tests=int(suite.attrib["tests"]), skips=0, status="pass",
                       artifacts={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in dist.iterdir() if p.suffix in {".whl", ".gz"}})
            results.append(row)
    args.output.write_text(json.dumps({"scope": "live disposable" if args.live_disposable else "offline native",
                                       "os_release": platform.release(),
                                       "results": results}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
