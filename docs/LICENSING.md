# RAGE GUARD distribution licensing

RAGE LABS selected GPL-3.0-or-later for RAGE GUARD v0.1.0 and retained pglast
7.25 as its in-process PostgreSQL parser. The installed parser uses
PostgreSQL 17.7 grammar. The supported server range remains PostgreSQL 15–17.
The project keeps its Python-only installation and bundles no dependency
wheels. The previous candidate's MIT notice is preserved. This decision
applies only to RAGE GUARD.

## Rights and dependency review

The release tree was developed in this workspace, and its local Git repository
has no prior commit history. Its source, tests, docs, workflows and branding
were reviewed as project material. No proprietary code or third-party assets
requiring separate permission were identified. Those observations do not
establish copyright title. Before conveying the release to others, the owner
must confirm RAGE LABS has the rights needed for the included project material
and approve the corresponding-source delivery method. Keep records for any
future externally supplied contribution.

Pglast's GPL-3.0-or-later grant aligns with the chosen distribution license.
The PostgreSQL, BSD and PSF terms and Psycopg's LGPL provisions still apply to
their components. See [third-party notices](../THIRD_PARTY_NOTICES.md).
Native libraries distributed inside third-party binary wheels vary by platform.
The Linux SBOM accounts for the observed wheels and preserves unknown license
fields. This candidate conveys no dependency wheels or container. Review
component terms, corresponding sources and any relinking obligations before
adding a bundled installer or offline mirror.

## Complete corresponding source

When making the RAGE GUARD wheel available for download, make the matching
source available through equivalent access at no added charge alongside it.
Use the same release entry to provide exact, immutable links to the matching
source archive and package source distribution. For PyPI, upload the matching
sdist with the wheel and link the exact GitHub release source archive.
Complete corresponding source is the preferred form for modification plus
the applicable build, installation and control scripts and incorporated
sources required by GPLv3. Supply the archive from the exact packaged source,
including `pyproject.toml`, package sources, license texts, build/verification
scripts and the matching source manifest. Attach SHA-256 checksums.

For covered third-party components conveyed as part of a combined release,
document how recipients get the exact applicable corresponding sources.
For the selected pglast build, retain the verified upstream source artifact
from [pglast 7.25 on PyPI](https://pypi.org/project/pglast/7.25/#files), SHA-256
`6db237d2b0619b6bfe17ba4d2d6edb7c71538017f84c50a0f28289964c3e19c2`.
It includes the libpg_query and parser sources. Record dependency artifacts
from the actual resolution and provide their source locations and any
required notices when conveying them. If relying on an alternate server for
covered corresponding source, ensure equivalent access and clear directions
next to the binary, and verify continued availability. If a bundle is
conveyed, upstream links alone are insufficient when they omit required
material. Preserve license notices and recipients' GPL/LGPL rights and
include any applicable installation information.

To rebuild the RAGE GUARD distributions from the supplied tree:

```sh
python -m pip install '.[dev]'
python -m build
python scripts/release_integrity.py
```

The maintainer must test source links and checksums before releasing binaries.
See [GPLv3 sections 5 and 6](https://www.gnu.org/licenses/gpl-3.0.en.html).
