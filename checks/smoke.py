#!/usr/bin/env python3
"""Assert the build installs and its entry point resolves without a checkout.

A caller in this workspace is an agent running a shell whose working
directory is wherever its own work sits. It resolves a tool by name
through `PATH`, and it carries no knowledge of where this repository is
checked out. An entry point is therefore a command that is named on an
installed environment's path, that depends on nothing about the directory
it was started in, and that reads nothing out of the repository that built
it.

Every other run of the build in these checks goes through
`uv run --project src`, which names the checkout. That run proves
the behaviour and says nothing about the packaging, so a wheel that
installed no command, or one that shipped without the glossary, would pass
the whole gate. This check installs a wheel into a throwaway environment and invokes
the command by name from somewhere else entirely. It builds the wheel when none
is supplied.

The invoked process inherits nothing. Its `PATH` holds the installed
environment's executable directory and no other, its working directory is
a temporary one, and the sources it bundles from are a tree written
beside that directory. An entry point the packaging never declared fails
at the lookup, because there is no command to find; one that reads the
repository fails at the bundle, because the repository is on neither the
path nor the search.

The steps depend on each other in order, so the run stops at the first one
that fails and names it. The environment is created on the Python version
`src/.python-version` names, so the version an installation is
proved against is the version the build declares rather than a second
declaration here.

The three properties are named here, under the names the repository's
installation section gives them, and the run's closing summary states them.
A report listing what no run observes reads this declaration, so the
properties an installation is held to and the properties one is said to
lack are the same words in both places.
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT = ROOT / "src"
PYTHON_VERSION = PROJECT / ".python-version"

COMMAND = "pf"
PROFILE = "prosiform-markdown"

OBSERVED = (
    "named on the path",
    "independent of the working directory",
    "independent of this repository",
)

GLOSSARY = "prosiform/docs/glossary.md"
SITE_PACKAGES = "lib/python*/site-packages"
BIN = "bin"

ENTRY = "guide.md"
SOURCE = (
    "---\nprosiform: {}\n---\n"
    + "# Guide\n\nThe installed command bundles this document.\n"
)
BUNDLE = (
    "# \u00a7 Instructions\n\n"
    "Run `pf` with no arguments, then follow the guidance it prints. "
    "Follow the Guide section next.\n\n"
    "# Guide\n\nThe installed command bundles this document.\n"
)


class Failed(Exception):
    """One step of the smoke run that did not do what installation requires."""


def uv(*arguments: str) -> subprocess.CompletedProcess[str]:
    """One `uv` invocation, its failure reported as the step that failed."""
    try:
        result = subprocess.run(
            ["uv", *arguments], capture_output=True, text=True, check=False
        )
    except FileNotFoundError as missing:
        raise Failed(
            "uv is not on the path, and the smoke run builds and installs the "
            "wheel through it"
        ) from missing
    if result.returncode != 0:
        raise Failed(
            f"uv {' '.join(arguments)} exited {result.returncode}\n"
            f"{result.stderr.strip()}"
        )
    return result


def build(workspace: Path) -> Path:
    """The wheel the project builds, written outside the repository."""
    into = workspace / "dist"
    uv("build", "--wheel", "--project", str(PROJECT), "--out-dir", str(into))
    built = sorted(into.glob("*.whl"))
    if len(built) != 1:
        raise Failed(
            f"the build wrote {len(built)} wheel(s) to {into}, and the "
            f"installation takes exactly one"
        )
    return built[0]


def install(workspace: Path, wheel: Path) -> Path:
    """An environment on the declared Python version, carrying the built wheel."""
    environment = workspace / "environment"
    uv("venv", "--python", PYTHON_VERSION.read_text().strip(), str(environment))
    uv("pip", "install", "--python", str(environment / BIN / "python"), str(wheel))
    return environment


def resolve(environment: Path) -> Path:
    """The command's path, looked up in the installed environment and nowhere else."""
    found = shutil.which(COMMAND, path=str(environment / BIN))
    if found is None:
        raise Failed(
            f"the installed environment names no {COMMAND} command, so a caller "
            f"has nothing to resolve by name"
        )
    if shutil.which("prosiform", path=str(environment / BIN)) is not None:
        raise Failed("the installed environment exposes the retired prosiform command")
    where = Path(found).resolve()
    if where.is_relative_to(ROOT):
        raise Failed(
            f"the command resolved to {where}, which is inside the repository, so "
            f"the run observes a checkout rather than an installation"
        )
    return where


def invoke(
    environment: Path, cwd: Path, *arguments: str
) -> subprocess.CompletedProcess[str]:
    """The command, by name, from a directory and an environment of its own.

    The child inherits no variable of this process: its path holds the
    installed environment's executable directory alone, so the name
    resolves there or not at all.
    """
    return subprocess.run(
        [COMMAND, *arguments],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        env={"PATH": str(environment / BIN), "HOME": str(cwd)},
    )


def succeeded(run: subprocess.CompletedProcess[str], what: str) -> None:
    """The run's success, or the status and the reason it returned instead."""
    if run.returncode != 0:
        raise Failed(f"{what} exited {run.returncode}\n{run.stderr.strip()}")


def reported(run: subprocess.CompletedProcess[str], what: str) -> str:
    """One run's standard output, the diagnostic stream carrying nothing."""
    succeeded(run, what)
    if run.stderr:
        raise Failed(f"{what} wrote to standard error\n{run.stderr.strip()}")
    return run.stdout


def version(environment: Path, elsewhere: Path, expected: str | None = None) -> str:
    """Read the installed version response and compare it with a supplied version."""
    response = reported(invoke(environment, elsewhere, "-v"), f"{COMMAND} -v").strip()
    if expected is not None and response != f"{COMMAND} {expected} ({PROFILE})":
        raise Failed(
            f"the version response {response!r} differs from version {expected}"
        )
    if PROFILE not in response:
        raise Failed(f"the version response {response!r} names no {PROFILE} profile")
    return response


def link(entry: str, title: str) -> str:
    """The Markdown link a bundle publishes to an entry under a title."""
    return f'[Entry]({entry} "{title}")'


def derived(entry: str) -> str:
    """The run folder's stem, with entry path separators written as underscores."""
    return str(Path(entry).with_suffix("")).replace(os.sep, "_")


def bundle_path(entry: str, qualifier: str = "") -> Path:
    """The file expected within the run folder, including its source directories."""
    path = Path(entry)
    parents = ("%2E%2E" if part == ".." else part for part in path.parent.parts)
    return Path(*parents, f"{path.stem}{qualifier}.bundle.md")


def run_folder(name: str) -> str:
    """The folder a run named so writes its bundles into."""
    return f"{name}.bundles"


def bundles(environment: Path, elsewhere: Path, sources: Path) -> None:
    """A reference bundled from a source tree the repository does not hold.

    The folder `-o` names holds the run's folder, named by the entry's
    derived name and the run folder suffix, and nothing else; that folder
    holds the bundle and nothing else; and both streams carry nothing, so
    the installed command's output split is the one the contract names.
    """
    entry = os.path.relpath(sources / ENTRY, elsewhere)
    folder = elsewhere.parent / "bundles"
    folder.mkdir(exist_ok=True)
    run = invoke(environment, elsewhere, "-o", str(folder), entry)
    if reported(run, f"{COMMAND} -o {folder} {entry}"):
        raise Failed("standard output carries text, and a run writes its bundle")
    named = run_folder(derived(entry))
    name = bundle_path(entry)
    run_folder_path = folder / named
    held = sorted(path.name for path in folder.iterdir())
    written = {path.relative_to(run_folder_path) for path in run_folder_path.rglob("*")}
    layout = {name, *name.parents} - {Path(".")}
    if held != [named] or written != layout:
        raise Failed(
            f"the output folder holds {held} and {sorted(written)}, "
            f"where the run writes {named}/{name}"
        )
    produced = (folder / named / name).read_text()
    shutil.rmtree(folder / named)
    if produced != BUNDLE:
        raise Failed(
            f"the bundle differs from the one the source names\n"
            f"expected {BUNDLE!r}\nproduced {produced!r}"
        )


def publishes(environment: Path, elsewhere: Path, sources: Path) -> None:
    """Derived names, single entries, folders and validation through the CLI.

    A run naming no folder writes its folder into its working directory, a
    folder `-o` names holds the run's folder, and a folder that does not
    exist is made to hold it.
    """
    entry = os.path.relpath(sources / ENTRY, elsewhere)
    name = derived(entry)
    for reference, qualifier in (
        (entry, ""),
        (entry + "#guide", "__guide"),
    ):
        run = invoke(environment, elsewhere, reference)
        succeeded(run, reference)
        published = elsewhere / run_folder(name + qualifier)
        destination = published / bundle_path(entry, qualifier)
        if run.stdout or destination.read_text() != BUNDLE:
            raise Failed("derived output differs from the installed bundle")
        shutil.rmtree(published)
    run = invoke(environment, elsewhere, "-c", entry)
    succeeded(run, "check mode")
    if list(elsewhere.iterdir()) or run.stdout:
        raise Failed("check mode published a bundle")
    for arguments in (
        (entry, entry + "#guide"),
        (link(entry, "?"), "--pick", "checks", "--pick", "checks"),
        ("--pick", "checks"),
        (entry, "--pick", "checks"),
        (link(entry, "checks"), "--pick", "checks"),
    ):
        run = invoke(environment, elsewhere, *arguments)
        if run.returncode != 2 or run.stdout or list(elsewhere.iterdir()):
            raise Failed("the installed single-entry grammar accepts invalid usage")
    run = invoke(environment, elsewhere, link(entry, "unknown,default,,"))
    succeeded(run, "unknown preset selection")
    if run.stdout or run.stderr or not (elsewhere / run_folder(name)).is_dir():
        raise Failed("unknown presets change installed-command output")
    shutil.rmtree(elsewhere / run_folder(name))
    run = invoke(environment, elsewhere, "-o", "-", entry)
    if run.returncode != 2 or run.stdout or list(elsewhere.iterdir()):
        raise Failed("standard output named as the output folder is not refused")
    folder = elsewhere / "out"
    folder.mkdir()
    run = invoke(environment, elsewhere, "-o", "out", entry)
    succeeded(run, "-o out")
    if run.stdout or not (folder / run_folder(name) / bundle_path(entry)).is_file():
        raise Failed("the folder -o names does not hold the run's folder")
    shutil.rmtree(folder)
    run = invoke(environment, elsewhere, "-o", "missing", entry)
    succeeded(run, "-o missing")
    if run.stdout or not (elsewhere / "missing" / run_folder(name)).is_dir():
        raise Failed("the folder -o names is not made, or holds no run's folder")
    shutil.rmtree(elsewhere / "missing")


def ships_glossary(environment: Path) -> Path:
    """The glossary the installed build carries, which travels with no checkout."""
    carried = sorted(environment.glob(f"{SITE_PACKAGES}/{GLOSSARY}"))
    if not carried:
        raise Failed(
            f"the installed environment carries no {GLOSSARY}, so the vocabulary "
            f"the diagnostics use reaches only a source tree"
        )
    return carried[0]


def selects_presets(environment: Path, elsewhere: Path, sources: Path) -> None:
    """A link title selects a declared preset, which qualifies the filename."""
    target = sources / "selected.md"
    target.write_text(
        "---\nprosiform:\n  checks:\n    group: {reviews: 1}\n---\n"
        "# Selected\n\nInstalled preset selection.\n"
    )
    entry = os.path.relpath(target, elsewhere)
    run = invoke(environment, elsewhere, link(entry, " CHECKS,unknown,,checks "))
    reported(run, "installed preset selection")
    named = derived(entry) + "-checks"
    destination = elsewhere / run_folder(named) / bundle_path(entry, "-checks")
    if "# Reviews\n\n## Selected" not in destination.read_text():
        raise Failed("the installed preset selection places no Reviews group")
    shutil.rmtree(elsewhere / run_folder(named))


def smoke(
    workspace: Path, wheel: Path | None = None, expected_version: str | None = None
) -> None:
    """The installation, the entry point and the run one caller makes of it."""
    if workspace.is_relative_to(ROOT):
        raise Failed(
            f"the smoke run's workspace {workspace} is inside the repository, so "
            f"the run cannot establish anything about a caller outside it"
        )

    if wheel is None:
        wheel = build(workspace)
    elif not wheel.is_file() or wheel.suffix != ".whl":
        raise Failed(f"{wheel} is not a wheel file")
    wheel = wheel.resolve()
    print(f"ok   wheel        {wheel.name}")

    environment = install(workspace, wheel)
    print(f"ok   installed    {environment}")

    where = resolve(environment)
    print(f"ok   resolved     {COMMAND} — {where}, outside the repository")

    elsewhere = workspace / "elsewhere"
    elsewhere.mkdir()
    sources = workspace / "sources"
    sources.mkdir()
    (sources / ENTRY).write_text(SOURCE)

    selects_presets(environment, elsewhere, sources)

    print(f"ok   version      {version(environment, elsewhere, expected_version)}")

    bundles(environment, elsewhere, sources)
    publishes(environment, elsewhere, sources)
    print(f"ok   bundled      {ENTRY} from {sources}, run from {elsewhere}")

    print(f"ok   glossary     {ships_glossary(environment).name}, shipped")


def main(wheel: Path | None = None, expected_version: str | None = None) -> int:
    workspace = Path(tempfile.mkdtemp(prefix=f"{COMMAND}-smoke-")).resolve()
    try:
        smoke(workspace, wheel, expected_version)
    except Failed as failure:
        print(f"FAIL {failure}", file=sys.stderr)
        print("\nsmoke check: the installation does not stand", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(workspace, ignore_errors=True)
    print(f"\nsmoke check: the installed command is {', '.join(OBSERVED)}")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel", type=Path, help="wheel file to install")
    parser.add_argument(
        "--expected-version", help="version the installed command must report"
    )
    options = parser.parse_args()
    sys.exit(main(options.wheel, options.expected_version))
