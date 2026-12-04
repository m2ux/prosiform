"""Check the Debian packager's input identity, staging and output boundary."""

import shutil
from pathlib import Path
from subprocess import CalledProcessError, run
from zipfile import ZipFile

import debian_package
import pytest

VERSION = "1.2.3"
ASSET_NAME = f"prosiform_{VERSION}-1_all.deb"


@pytest.fixture
def wheel(tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    """Provide a wheel with the identity declared by a release project."""
    project = tmp_path / "src"
    project.mkdir()
    version = getattr(request, "param", VERSION)
    (project / "pyproject.toml").write_text(
        f'[project]\nversion = "{version}"\nrequires-python = ">=3.13"\n'
    )
    (tmp_path / "LICENSE").write_text("project license\n")
    path = tmp_path / f"prosiform-{version}-py3-none-any.whl"
    with ZipFile(path, "w") as archive:
        archive.writestr(
            f"prosiform-{version}.dist-info/METADATA",
            f"Name: prosiform\nVersion: {version}\nRequires-Python: >=3.13\n",
        )
    return path


@pytest.mark.parametrize(
    ("wheel", "apt_version"),
    [(VERSION, "1.2.3-1"), ("1.2.3rc4", "1.2.3~rc.4-1")],
    indirect=["wheel"],
)
def test_asset_is_built_from_the_wheel_and_locked_pure_libraries(
    wheel: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, apt_version: str
) -> None:
    calls: list[tuple[str, ...]] = []

    def run(*arguments: str) -> str:
        calls.append(arguments)
        if arguments[:2] == ("uv", "export"):
            return "locked dependencies and hashes\n"
        if arguments[:3] == ("uv", "pip", "install"):
            library = Path(arguments[arguments.index("--target") + 1])
            distribution = library / "test.dist-info"
            distribution.mkdir(parents=True, exist_ok=True)
            (distribution / "WHEEL").write_text(
                "Root-Is-Purelib: true\nTag: py3-none-any\n"
            )
            (distribution / "direct_url.json").write_text("build-time path")
            (distribution / "LICENSE").write_text("library license")
            (library / "bin").mkdir(exist_ok=True)
            (library / "bin/pf").write_text("build-time launcher")
            return ""
        command, owner, build, stage, archive = arguments
        assert (command, owner, build) == ("dpkg-deb", "--root-owner-group", "--build")
        package = Path(stage)
        library = package / "usr/lib/prosiform"
        assert not (library / "bin").exists()
        assert not (library / "test.dist-info/direct_url.json").exists()
        assert (library / "test.dist-info/LICENSE").read_text() == "library license"
        control = (package / "DEBIAN/control").read_text().splitlines()
        assert f"Version: {apt_version}" in control
        assert "Architecture: all" in control
        assert "Depends: python3 (>= 3.13)" in control
        launcher = package / "usr/bin/pf"
        assert launcher.read_text().startswith("#!/usr/bin/python3 ")
        assert launcher.stat().st_mode & 0o111 == 0o111
        assert (package / "usr/share/doc/prosiform/copyright").read_text() == (
            "project license\n"
        )
        Path(archive).write_bytes(b"built package")
        return ""

    monkeypatch.setattr(debian_package, "run", run)
    asset = debian_package.build(wheel, tmp_path / "output", root=tmp_path)
    assert asset.name == f"prosiform_{apt_version}_all.deb"
    assert asset.read_bytes() == b"built package"
    assert calls[0][-2:] == ("--no-emit-package", "ruamel-yaml-clib")
    assert {"--only-binary", "--no-deps", "--require-hashes"}.issubset(calls[1])
    assert calls[2][-1] == str(wheel)


@pytest.mark.skipif(
    shutil.which("dpkg") is None, reason="dpkg is the Debian version comparator"
)
def test_candidate_package_sorts_before_the_final_release() -> None:
    run(
        [
            "dpkg",
            "--compare-versions",
            debian_package.debian_version("1.2.3rc4"),
            "lt",
            debian_package.debian_version("1.2.3"),
        ],
        check=True,
    )


def test_wheel_metadata_must_match_the_declared_release(
    wheel: Path, tmp_path: Path
) -> None:
    with ZipFile(wheel, "w") as archive:
        archive.writestr(
            f"prosiform-{VERSION}.dist-info/METADATA",
            "Name: prosiform\nVersion: 2.0.0\n",
        )

    with pytest.raises(debian_package.Refused, match="metadata does not name"):
        debian_package.build(wheel, tmp_path / "output", root=tmp_path)

    assert not (tmp_path / "output").exists()


def test_a_wheel_with_the_wrong_filename_is_refused(
    wheel: Path, tmp_path: Path
) -> None:
    unexpected = wheel.rename(wheel.with_name("prosiform-2.0.0-py3-none-any.whl"))

    with pytest.raises(debian_package.Refused, match="does not name the Prosiform"):
        debian_package.wheel_version(unexpected, tmp_path / "src")


def test_a_higher_python_requirement_cannot_be_packaged(
    wheel: Path, tmp_path: Path
) -> None:
    with ZipFile(wheel, "w") as archive:
        archive.writestr(
            f"prosiform-{VERSION}.dist-info/METADATA",
            f"Name: prosiform\nVersion: {VERSION}\nRequires-Python: >=3.14\n",
        )
    with pytest.raises(debian_package.Refused, match="Requires-Python"):
        debian_package.wheel_version(wheel, tmp_path / "src")

    (tmp_path / "src/pyproject.toml").write_text(
        f'[project]\nversion = "{VERSION}"\nrequires-python = ">=3.14"\n'
    )
    with pytest.raises(debian_package.Refused, match="Python floor"):
        debian_package.wheel_version(wheel, tmp_path / "src")


def test_platform_specific_dependencies_are_refused(
    wheel: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def run(*arguments: str) -> str:
        if arguments[:2] == ("uv", "export"):
            return ""
        library = Path(arguments[arguments.index("--target") + 1])
        distribution = library / "test.dist-info"
        distribution.mkdir(parents=True, exist_ok=True)
        (distribution / "WHEEL").write_text(
            "Root-Is-Purelib: false\nTag: cp313-cp313-manylinux_x86_64\n"
        )
        return ""

    monkeypatch.setattr(debian_package, "run", run)
    output = tmp_path / "output"
    with pytest.raises(debian_package.Refused, match="platform-specific"):
        debian_package.build(wheel, output, root=tmp_path)

    assert not list(output.iterdir())


def test_a_failed_build_cleans_staging_and_publishes_no_asset(
    wheel: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*arguments: str) -> str:
        raise CalledProcessError(1, arguments)

    monkeypatch.setattr(debian_package, "run", fail)
    output = tmp_path / "output"
    with pytest.raises(CalledProcessError):
        debian_package.build(wheel, output, root=tmp_path)

    assert not list(output.iterdir())


def test_an_existing_release_asset_is_preserved(wheel: Path, tmp_path: Path) -> None:
    asset = tmp_path / ASSET_NAME
    asset.write_bytes(b"existing payload")

    with pytest.raises(debian_package.Refused, match="release asset already exists"):
        debian_package.build(wheel, tmp_path, root=tmp_path)

    assert asset.read_bytes() == b"existing payload"
