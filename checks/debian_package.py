"""Build the Debian release asset from a reviewed wheel and its runtime lock."""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from email.parser import BytesParser
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parent.parent
RELEASE_VERSION = re.compile(
    r"((?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2})(?:rc(0|[1-9][0-9]*))?"
)
PYTHON_FLOOR = "3.13"
LIBRARY = Path("usr/lib/prosiform")
LAUNCHER = f"""#!/usr/bin/python3 -IB
import sys

sys.path.insert(0, "/{LIBRARY}")
from prosiform.cli import main

raise SystemExit(main())
"""


class Refused(Exception):
    """The inputs do not describe an architecture-independent release package."""


def debian_version(python_version: str) -> str:
    """Map a release wheel version to an apt version that sorts candidates first."""
    match = RELEASE_VERSION.fullmatch(python_version)
    if match is None:
        raise Refused(
            f"the Debian package requires a release version: {python_version}"
        )
    base, candidate = match.groups()
    suffix = "" if candidate is None else f"~rc.{candidate}"
    return f"{base}{suffix}-1"


def wheel_version(wheel: Path, project: Path) -> str:
    """Bind the wheel to the declared release version and the supported Python floor."""
    declared = tomllib.loads((project / "pyproject.toml").read_text())["project"]
    version: str = declared["version"]
    python_requirement = f">={PYTHON_FLOOR}"
    if declared.get("requires-python") != python_requirement:
        raise Refused(
            f"the Debian package requires a Python floor of {python_requirement}"
        )
    if wheel.name != f"prosiform-{version}-py3-none-any.whl":
        raise Refused(
            f"{wheel.name} does not name the Prosiform {version} release wheel"
        )
    metadata_path = f"prosiform-{version}.dist-info/METADATA"
    try:
        with ZipFile(wheel) as archive:
            if archive.namelist().count(metadata_path) != 1:
                raise Refused(f"{wheel.name} must carry exactly one {metadata_path}")
            metadata = BytesParser().parsebytes(archive.read(metadata_path))
    except BadZipFile as error:
        raise Refused(f"{wheel.name} is not a readable wheel") from error
    if metadata.get_all("Name") != ["prosiform"] or metadata.get_all("Version") != [
        version
    ]:
        raise Refused(f"{wheel.name} metadata does not name Prosiform {version}")
    if metadata.get_all("Requires-Python") != [python_requirement]:
        raise Refused(
            f"{wheel.name} must declare Requires-Python: {python_requirement}"
        )
    return version


def run(*arguments: str) -> str:
    """Run one packaging command and return its output."""
    return subprocess.run(arguments, check=True, capture_output=True, text=True).stdout


def install_payload(project: Path, wheel: Path, package: Path) -> None:
    """Stage the wheel and locked pure Python dependencies in the private directory."""
    library = package / LIBRARY
    # Prosiform uses ruamel.yaml's pure Python implementation on both distributions.
    requirements = run(
        "uv",
        "export",
        "--project",
        str(project),
        "--frozen",
        "--no-dev",
        "--no-emit-project",
        "--no-emit-package",
        "ruamel-yaml-clib",
    )
    lock = package.parent / "runtime-requirements.txt"
    lock.write_text(requirements)
    install = (
        "uv",
        "pip",
        "install",
        "--target",
        str(library),
        "--python-version",
        PYTHON_FLOOR,
        "--only-binary",
        ":all:",
        "--no-deps",
        "--link-mode",
        "copy",
    )
    run(*install, "--require-hashes", "-r", str(lock))
    run(*install, str(wheel))
    if (library / "bin").exists():
        shutil.rmtree(library / "bin")
    (library / ".lock").unlink(missing_ok=True)
    for distribution in library.glob("*.dist-info"):
        metadata = BytesParser().parsebytes((distribution / "WHEEL").read_bytes())
        tags = metadata.get_all("Tag", [])
        if (
            metadata["Root-Is-Purelib"] != "true"
            or not tags
            or not all(tag.endswith("-none-any") for tag in tags)
        ):
            raise Refused(f"{distribution.name} requires a platform-specific build")
        for name in ("RECORD", "direct_url.json", "uv_cache.json"):
            (distribution / name).unlink(missing_ok=True)


def package_files(package: Path, version: str, license_file: Path) -> None:
    """Write the control file, system Python launcher and package copyright."""
    control = package / "DEBIAN/control"
    control.parent.mkdir()
    control.write_text(
        "Package: prosiform\n"
        f"Version: {version}\n"
        "Architecture: all\n"
        "Maintainer: Prosiform maintainers <m2ux@users.noreply.github.com>\n"
        f"Depends: python3 (>= {PYTHON_FLOOR})\n"
        "Section: utils\n"
        "Priority: optional\n"
        "Homepage: https://github.com/m2ux/prosiform\n"
        "Description: Context assembler for agent skills written as linked Markdown\n"
        " Prosiform bundles linked Markdown source files using the pf command.\n"
    )
    launcher = package / "usr/bin/pf"
    launcher.parent.mkdir(parents=True)
    launcher.write_text(LAUNCHER)
    launcher.chmod(0o755)
    copyright_file = package / "usr/share/doc/prosiform/copyright"
    copyright_file.parent.mkdir(parents=True)
    shutil.copyfile(license_file, copyright_file)


def build(wheel: Path, output_dir: Path, root: Path = ROOT) -> Path:
    """Build a complete archive and publish it at a previously unused path."""
    project = root / "src"
    version = debian_version(wheel_version(wheel, project))
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / f"prosiform_{version}_all.deb"
    if destination.exists(follow_symlinks=False):
        raise Refused(f"release asset already exists: {destination}")
    with tempfile.TemporaryDirectory(prefix=".prosiform-deb-", dir=output_dir) as tmp:
        workspace = Path(tmp)
        package = workspace / "package"
        archive = workspace / destination.name
        install_payload(project, wheel.resolve(), package)
        package_files(package, version, root / "LICENSE")
        run("dpkg-deb", "--root-owner-group", "--build", str(package), str(archive))
        destination.hardlink_to(archive)
    return destination


def main() -> int:
    """Build a package from the supplied release wheel and report its path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    options = parser.parse_args()
    try:
        print(build(options.wheel, options.output_dir))
    except subprocess.CalledProcessError as error:
        print(
            f"Debian package: {error.cmd[0]} failed\n{error.stderr.strip()}",
            file=sys.stderr,
        )
        return 1
    except (OSError, Refused) as error:
        print(f"Debian package: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
