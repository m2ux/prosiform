# Debian package feasibility

Built an architecture-independent 0.40.1 prototype from the [published wheel](stable-pilot.md). The prototype contains the exact wheel payload and hash-checked pure Python Markdown and YAML libraries from the release lock. The package's launcher uses the distribution's Python and its private library directory.

| Clean container | System Python | Apt install and CLI | Guide bundle | Contract corpus | Apt removal |
| --- | --- | --- | --- | --- | --- |
| Debian 13 | 3.13.5 | `pf 0.40.1 (prosiform-markdown)` | Matches the expected bytes | 988 passed | Launcher and private libraries removed |
| Ubuntu 26.04 | 3.14.4 | `pf 0.40.1 (prosiform-markdown)` | Matches the expected bytes | 988 passed | Launcher and private libraries removed |

The corpus harness used writable fixture copies and a distro JSON Schema library. The application smoke run occurred immediately after apt installed the package, before installing the harness dependency.

Prototype SHA-256 is `09748a64710e69b42351c8420da7dec1ae4004c6ccdb1b6d776c7f7b80b94e01`. E02 delivers the reviewed workflow. E03 verifies the first public release with both formats.
