"""Create a runtime SPDX 2.3 inventory from installed distribution metadata."""
import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, distribution


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--development", action="store_true", help="Include installed dev extra and build backend")
    args = cli.parse_args()
    packages = []
    edges = []
    versions = []
    available = set()
    required = ("rage-guard", "pglast", "psycopg", "psycopg-binary")
    conditional = ()
    if sys.version_info < (3, 13):
        conditional += ("typing-extensions",)
    if sys.platform == "win32":
        conditional += ("tzdata",)
    names = required + conditional
    dev_edges = []
    if args.development:
        from packaging.requirements import Requirement
        from packaging.utils import canonicalize_name

        queue = ["pytest", "build", "setuptools"]
        development = set()
        dev_edges = [("rage-guard", name) for name in queue]
        while queue:
            name = queue.pop()
            if name in development or name in names:
                continue
            development.add(name)
            for item in distribution(name).requires or ():
                requirement = Requirement(item)
                if requirement.marker and not requirement.marker.evaluate({"extra": ""}):
                    continue
                target = canonicalize_name(requirement.name)
                dev_edges.append((name, target))
                queue.append(target)
        names += tuple(sorted(development))
    for name in names:
        try:
            dist = distribution(name)
        except PackageNotFoundError:
            raise RuntimeError(f"Install the runtime dependency {name} before inventorying it") from None
        available.add(name)
        versions.append(f"{name}=={dist.version}")
        spdx_id = f"SPDXRef-{name}"
        packages.append({
            "name": name, "SPDXID": spdx_id, "versionInfo": dist.version,
            "downloadLocation": "NOASSERTION" if name == "rage-guard" else f"https://pypi.org/project/{name}/{dist.version}/",
            "filesAnalyzed": False, "licenseConcluded": "NOASSERTION",
            "licenseDeclared": dist.metadata.get("License-Expression") or (
                "MIT" if dist.metadata.get("License") == "MIT" else "NOASSERTION"
            ),
            "copyrightText": "NOASSERTION",
            "externalRefs": [{"referenceCategory": "PACKAGE-MANAGER", "referenceType": "purl",
                              "referenceLocator": f"pkg:pypi/{name}@{dist.version}"}],
        })

    def relationship(source, relationship_type, target):
        edges.append({"spdxElementId": source, "relationshipType": relationship_type,
                      "relatedSpdxElement": target})

    relationship("SPDXRef-DOCUMENT", "DESCRIBES", "SPDXRef-rage-guard")
    for source, target in [("rage-guard", "pglast"), ("rage-guard", "psycopg"),
                           ("psycopg", "psycopg-binary")]:
        relationship(f"SPDXRef-{source}", "DEPENDS_ON", f"SPDXRef-{target}")
    for source, target in dev_edges:
        if target == "setuptools":
            relationship("SPDXRef-setuptools", "BUILD_DEPENDENCY_OF", f"SPDXRef-{source}")
        else:
            relationship(f"SPDXRef-{source}", "DEPENDS_ON", f"SPDXRef-{target}")
    for dep in ("typing-extensions", "tzdata"):
        if dep in available:
            relationship("SPDXRef-psycopg", "DEPENDS_ON", f"SPDXRef-{dep}")

    known_parser = distribution("pglast").version == "7.25"
    packages.append({
        "name": "libpg_query", "SPDXID": "SPDXRef-libpg-query",
        **({"versionInfo": "6.2.5"} if known_parser else {}),
        "downloadLocation": "https://github.com/pganalyze/libpg_query",
        "filesAnalyzed": False, "licenseConcluded": "NOASSERTION",
        "licenseDeclared": "BSD-3-Clause", "copyrightText": "NOASSERTION",
        "comment": "Compiled into pglast. For pglast 7.25, libpg_query version comes from the upstream sdist Makefile.",
    })
    relationship("SPDXRef-pglast", "CONTAINS", "SPDXRef-libpg-query")
    from pglast.parser import get_postgresql_version
    postgres_version = ".".join(map(str, get_postgresql_version()))
    packages.append({
        "name": "PostgreSQL parser sources", "SPDXID": "SPDXRef-postgresql-parser",
        "versionInfo": postgres_version, "downloadLocation": "https://www.postgresql.org/ftp/source/",
        "filesAnalyzed": False, "licenseConcluded": "NOASSERTION",
        "licenseDeclared": "PostgreSQL", "copyrightText": "NOASSERTION",
        "comment": "Grammar version reported by the installed pglast parser, not a PostgreSQL server package.",
    })
    relationship("SPDXRef-libpg-query", "CONTAINS", "SPDXRef-postgresql-parser")
    if known_parser:
        packages.append({
            "name": "protobuf-c", "SPDXID": "SPDXRef-protobuf-c", "versionInfo": "1.4.0",
            "downloadLocation": "https://github.com/protobuf-c/protobuf-c/tree/v1.4.0",
            "filesAnalyzed": False, "licenseConcluded": "NOASSERTION",
            "licenseDeclared": "BSD-2-Clause", "copyrightText": "NOASSERTION",
            "comment": "Version declared in the pglast 7.25 sdist's vendored header.",
        })
        relationship("SPDXRef-libpg-query", "CONTAINS", "SPDXRef-protobuf-c")

    # Record the actual bundled library files, including those absent from
    # the wheel's own component SBOM. SONAME is not an upstream version.
    driver = distribution("psycopg-binary")
    for file in sorted(driver.files or []):
        if not file.parent.name.endswith(".libs"):
            continue
        path = driver.locate_file(file)
        if not path.is_file():
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        spdx_id = "SPDXRef-native-" + digest[:24]
        packages.append({
            "name": file.name, "SPDXID": spdx_id, "downloadLocation": "NOASSERTION",
            "filesAnalyzed": False, "licenseConcluded": "NOASSERTION",
            "licenseDeclared": "NOASSERTION", "copyrightText": "NOASSERTION",
            "checksums": [{"algorithm": "SHA256", "checksumValue": digest}],
            "comment": "Binary from the installed wheel. Exact upstream version and license need upstream evidence.",
        })
        relationship("SPDXRef-psycopg-binary", "CONTAINS", spdx_id)
    scope = "development" if args.development else "runtime"
    identity = f"{scope}-{platform.system()}-{platform.machine()}-cp{platform.python_version()}"
    date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    doc = {
        "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT",
        "name": f"RAGE GUARD 0.1.0 ({identity})",
        "documentNamespace": "https://github.com/Cedarlink/rage-guard/sbom/"
        + hashlib.sha256((identity + date + str(versions)).encode()).hexdigest(),
        "creationInfo": {"created": date, "creators": ["Tool: rage-guard-generate-sbom"]},
        "packages": packages, "relationships": edges,
        "comment": "Installed dependency snapshot. CI tooling and unknown component identities are outside scope. The development snapshot also includes the dev extra and build backend.",
    }
    print(json.dumps(doc, indent=2))


if __name__ == "__main__":
    main()
