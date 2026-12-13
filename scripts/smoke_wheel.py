"""Install the built wheel in a fresh venv and exercise its CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

root = Path(__file__).resolve().parents[1]
dist = Path(os.environ.get("RAGE_GUARD_SMOKE_DIST", root / "dist"))
wheel, = dist.glob("*.whl")
with tempfile.TemporaryDirectory(prefix="rage-guard-wheel-") as name:
    folder = Path(name)
    windows = os.name == "nt"
    # Match python -m venv defaults so the POSIX interpreter can find its base runtime.
    venv.EnvBuilder(with_pip=True, symlinks=not windows).create(folder / "env")
    bin_dir = folder / "env" / ("Scripts" if windows else "bin")
    python = bin_dir / ("python.exe" if windows else "python")
    cli = bin_dir / ("rage-guard.exe" if windows else "rage-guard")
    environment = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTHONHOME"}}
    subprocess.run([python, "-m", "pip", "install", wheel], cwd=folder, env=environment, check=True)
    for flag in ("--version", "--help"):
        subprocess.run([cli, flag], cwd=folder, env=environment, check=True)
    for fmt in ("json", "markdown", "sarif"):
        output = folder / f"report.{fmt}"
        subprocess.run([cli, root / "examples", "--strict", "--format", fmt, "--output", output],
                       cwd=folder, env=environment, check=True)
        text = output.read_text(encoding="utf-8")
        if not text.strip() or (fmt == "json" and json.loads(text)["findings"]):
            sys.exit("Unexpected example report")
