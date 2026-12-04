#!/usr/bin/env python3
"""Assert the release tags naming the commit under test state what its build reports.

The versioning policy, `docs/maintaining/versioning.md`, defines stable and
candidate tags. This check holds the tags naming the repository's HEAD to
the build, as `check` states, and exits nonzero on any fault.

A commit carrying no release tag passes, so the check constrains a release
and leaves every other commit alone; a checkout that fetched no tags reads
none. The build is the one `PROSIFORM_BUILD` names, read through the
invocation check's `reported`, so a build tag with no build configured fails
rather than passing unread.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

from documents import ROOT
from invocation import VERSION, Unreadable, reported
from runner import BuildNotConfigured

BUILD_TAG = "python"
CONTRACT_TAG = "contract"

RELEASE = re.compile(rf"^({BUILD_TAG}|{CONTRACT_TAG})/(.*)$")
NUMBER = re.compile(r"^v([0-9]+)\.([0-9]+)\.([0-9]+)$")
CANDIDATE = re.compile(
    r"python/v((?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2})-rc\.(0|[1-9][0-9]*)"
)
REPORTED = re.compile(r"(\S+)\s+\([^()\s]+\)\s*$")

Number = tuple[str, str, str]


def candidate_version(tag: str) -> str | None:
    """Return the Python package version the canonical candidate tag names."""
    match = CANDIDATE.fullmatch(tag)
    return None if match is None else f"{match[1]}rc{match[2]}"


def tags_at_head(repository: Path) -> list[str]:
    """Every tag `git tag --points-at HEAD` lists for the repository.

    An annotated tag is listed by the commit it names.
    """
    result = subprocess.run(
        ["git", "tag", "--points-at", "HEAD"],
        cwd=repository,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line for line in result.stdout.splitlines() if line]


def reported_version() -> str:
    """The version the build under test reports: the word before its profile."""
    line = reported(VERSION).strip()
    found = REPORTED.search(line)
    if not found:
        raise Unreadable(
            f"the build reported {line!r} for {VERSION}, which names no version "
            "beside a profile"
        )
    return found.group(1)


def publication_faults(
    repository: Path, publish_tag: str, tags: dict[str, list[tuple[str, Number]]]
) -> list[str]:
    """Require an annotated candidate alone or the annotated stable pair."""
    failures: list[str] = []
    candidate = candidate_version(publish_tag) is not None
    if candidate and tags[CONTRACT_TAG]:
        failures.append("candidate publication requires no contract/ tag naming HEAD")
    for kind in (BUILD_TAG,) if candidate else (BUILD_TAG, CONTRACT_TAG):
        if len(tags[kind]) != 1:
            failures.append(f"publication requires exactly one {kind}/ tag naming HEAD")
            continue
        tag, _ = tags[kind][0]
        if kind == BUILD_TAG and tag != publish_tag:
            failures.append(
                f"publication selects {publish_tag}, and HEAD carries {tag}"
            )
        object_type = subprocess.run(
            ["git", "cat-file", "-t", f"refs/tags/{tag}"],
            cwd=repository,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        if object_type != "tag":
            failures.append(f"{tag}: publication requires an annotated tag")
    return failures


def check(
    repository: Path, publish_tag: str | None = None
) -> tuple[list[str], list[str]]:
    """What holds and what fails among the release tags naming HEAD.

    - **A release tag.** A tag under `python/` or `contract/`; a tag under
      any other prefix is passed over. A stable tag names `vX.Y.Z`, and a
      Python candidate tag names `vX.Y.Z-rc.N`.
    - **A build tag.** Its version is the version the build under test
      reports, because a build tag asserts what the build reports.
    - **A contract tag beside a build tag.** Its major and minor are the
      build tag's, since a build's major and minor are the contract revision
      it implements. A contract tag alone is a revision tagged in its own
      right and is compared with nothing.

    A selected publication tag also requires `publication_faults` to pass.
    The build runs only when a build tag names HEAD. Raises
    `BuildNotConfigured` or `Unreadable` when it does and the build's version
    cannot be read.
    """
    passed: list[str] = []
    failures: list[str] = []
    numbers: dict[str, list[tuple[str, Number]]] = {BUILD_TAG: [], CONTRACT_TAG: []}
    for tag in tags_at_head(repository):
        release = RELEASE.match(tag)
        if not release:
            continue
        candidate = candidate_version(tag)
        if candidate is not None:
            major, minor, patch = candidate.partition("rc")[0].split(".")
            numbers[BUILD_TAG].append((tag, (major, minor, patch)))
            continue
        spelled = NUMBER.match(release.group(2))
        if not spelled:
            failures.append(f"{tag}: a release tag names its version as vX.Y.Z")
            continue
        major, minor, patch = spelled.groups()
        numbers[release.group(1)].append((tag, (major, minor, patch)))

    if publish_tag is not None:
        failures.extend(publication_faults(repository, publish_tag, numbers))
        if failures:
            return passed, failures

    if not numbers[BUILD_TAG]:
        for contract, _ in numbers[CONTRACT_TAG]:
            passed.append(f"ok   {contract} — a contract revision tagged alone")
        return passed, failures

    version = reported_version()
    for tag, number in numbers[BUILD_TAG]:
        tagged = candidate_version(tag) or ".".join(number)
        if tagged == version:
            passed.append(f"ok   {tag} — the build reports {version}")
        else:
            failures.append(f"{tag}: the build reports {version}, not {tagged}")
        for contract, revision in numbers[CONTRACT_TAG]:
            if revision[:2] == number[:2]:
                passed.append(f"ok   {tag} — implements {contract}")
            else:
                failures.append(
                    f"{tag}: implements contract revision {'.'.join(number[:2])}, "
                    f"and {contract} beside it names {'.'.join(revision[:2])}"
                )
    return passed, failures


def main(publish_tag: str | None = None) -> int:
    try:
        passed, failures = check(ROOT, publish_tag)
    except (BuildNotConfigured, Unreadable) as unread:
        print(f"releases check: {unread}", file=sys.stderr)
        return 1

    for line in passed:
        print(line)
    for failure in failures:
        print(f"FAIL {failure}", file=sys.stderr)
    if failures:
        print(
            f"\nreleases check: {len(failures)} release tag fault(s)", file=sys.stderr
        )
        return 1
    if not passed:
        print("releases check: no release tag names HEAD")
        return 0
    print(
        f"\nreleases check: {len(passed)} statement(s) of the release tags "
        "naming HEAD, each held to the build"
    )
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish-tag", help="Python tag selected for publication")
    sys.exit(main(parser.parse_args().publish_tag))
