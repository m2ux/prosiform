# Debian package build validation

The builder packaged the exact published `prosiform-0.40.1-py3-none-any.whl` and its hash-checked pure Python runtime libraries. The archive `prosiform_0.40.1-1_all.deb` has SHA-256 `ec56f9faeaeb57bfca7ce98a06f59e3601c20e360301fd6db203f43787a55ebd`. Two builds at the same source timestamp produced identical archives. [Builder PR #949](https://github.com/m2ux/prosiform/pull/949)

## Clean apt installation and corpus

| Distribution | System Python | Installed version | Guide example | Contract corpus | Removal |
| --- | --- | --- | --- | --- | --- |
| Debian 13 | 3.13.5 | `pf 0.40.1 (prosiform-markdown)` | Exact bundle bytes | 988 passed | Launcher and private libraries removed |
| Ubuntu 26.04 | 3.14.4 | `pf 0.40.1 (prosiform-markdown)` | Exact bundle bytes | 988 passed | Launcher and private libraries removed |

The package installs with apt on clean systems. The example runs outside the checkout before adding the JSON Schema library needed by the corpus harness.

## Builder checks

Seven focused tests passed. They verify wheel identity and interpreter floor, architecture-independent inputs, package staging, failure cleanup and preservation of an existing output. Lint, formatting, type checks and `git diff --check` passed.
