# Third-party dependency notices

RAGE GUARD v0.1.0 is maintained by RAGE LABS under GPL-3.0-or-later. Dependencies
retain their own copyrights and licenses. This wheel and source distribution
contain RAGE GUARD files. Pip resolves the dependency distributions separately.

| Dependency | Role and upstream licenses |
| --- | --- |
| [pglast 7.25](https://github.com/lelit/pglast) | GPL-3.0-or-later wrapper. Its source distribution includes libpg_query 6.2.5 under BSD-3-Clause, PostgreSQL 17.7 parser sources under PostgreSQL, and protobuf-c 1.4.0 under BSD-2-Clause. |
| [psycopg](https://github.com/psycopg/psycopg) and psycopg-binary | LGPL-3.0-only. The binary package includes platform-specific native libraries with additional obligations. |
| [typing-extensions](https://github.com/python/typing_extensions) | PSF-2.0 for the observed release. Used by Psycopg on supported Python versions below 3.13. |
| [tzdata](https://github.com/python/tzdata) | Conditional Windows dependency. Preserve the notices in the version resolved on Windows. |

Keep the upstream texts and copyright notices with any redistributions of
these components. No dependency binaries or Node/WASM evaluation packages
are vendored here. The runtime and development SPDX inventories under
`verification/` identify the observed Linux dependency set and bundled driver
library files. A binary component marked NOASSERTION requires additional
upstream evidence before distributing a bundle that contains it. For the
source delivery model, see [licensing](docs/LICENSING.md).
