"""Verify distribution contents and emit local checksums and build evidence."""
import hashlib
import json
import platform
import sys
import tarfile
import zipfile
from email.parser import BytesParser
from pathlib import Path, PurePosixPath


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def path_parts(name):
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError("Unsafe distribution member path")
    if any(part in {".git", ".env", ".venv", "__pycache__"} for part in path.parts):
        raise ValueError("Private or generated member in distribution")
    return path.parts


def main():
    root = Path(__file__).resolve().parents[1]
    dist = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist"
    wheel, = dist.glob("*.whl")
    sdist, = dist.glob("*.tar.gz")
    with zipfile.ZipFile(wheel) as archive:
        metadata, = [name for name in archive.namelist() if name.endswith("/METADATA")]
        fields = BytesParser().parsebytes(archive.read(metadata))
        if fields["Name"] != "rage-guard" or fields["Version"] != "0.1.0":
            raise ValueError("Unexpected distribution identity")
        if fields["License-Expression"] != "GPL-3.0-or-later":
            raise ValueError("Unexpected distribution license metadata")
        for name in archive.namelist():
            parts = path_parts(name)
            if parts[0] == "rage_guard":
                if archive.read(name) != (root / "src" / name).read_bytes():
                    raise ValueError("Wheel source differs from checkout")
            elif parts[0] != metadata.split("/")[0]:
                raise ValueError("Unexpected wheel root")
        for name in ("LICENSE", "COPYRIGHT.md", "THIRD_PARTY_NOTICES.md", "LICENSES/MIT-prior-candidate.txt"):
            if archive.read(metadata.replace("METADATA", f"licenses/{name}")) != (root / name).read_bytes():
                raise ValueError("License file differs from checkout")
    with tarfile.open(sdist) as archive:
        for member in archive:
            parts = path_parts(member.name)
            if not member.isfile() and not member.isdir():
                raise ValueError("Unexpected special file in source distribution")
            if member.isfile():
                relative = Path(*parts[1:])
                source = root / relative
                if source.is_file():
                    with archive.extractfile(member) as handle:
                        if handle.read() != source.read_bytes():
                            raise ValueError(f"Source distribution differs from checkout at {relative}")
                elif relative.as_posix() not in {"PKG-INFO", "setup.cfg"} and relative.parent.as_posix() != "src/rage_guard.egg-info":
                    raise ValueError(f"Unexpected source distribution member at {relative}")
    hashes = {path.name: digest(path) for path in (wheel, sdist)}
    sources = {p.relative_to(root).as_posix(): digest(p)
               for p in sorted((root / "src" / "rage_guard").glob("*.py"))}
    (dist / "SHA256SUMS").write_text(
        "".join(f"{value}  {name}\n" for name, value in sorted(hashes.items())), encoding="ascii"
    )
    (dist / "provenance.json").write_text(json.dumps({
        "type": "local unsigned build evidence",
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "artifacts_sha256": hashes,
        "runtime_source_sha256": sources,
        "build_command": "python -m build",
    }, indent=2) + "\n", encoding="utf-8")
    print("Distribution contents verified and checksums written.")


if __name__ == "__main__":
    main()
