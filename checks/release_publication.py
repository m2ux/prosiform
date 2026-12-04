"""Publish the checked packages and checksum manifest as a stable GitHub Release."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from documents import BLOCK_READER

STABLE_TAG = re.compile(r"python/v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
CHECKSUMS = "SHA256SUMS.txt"
NOTES_MARKER = "<!-- release-notes-sha256: "
type Record = dict[str, Any]
type Version = tuple[int, int, int]


class Refused(Exception):
    """The evidence does not support adding or publishing a release."""


def gh(*arguments: str, data: Record | None = None) -> str:
    """Run GitHub CLI, supplying structured API input through standard input."""
    return subprocess.run(
        ["gh", *arguments],
        input=json.dumps(data) if data is not None else None,
        capture_output=True,
        check=True,
        text=True,
    ).stdout


def api(endpoint: str, *, method: str = "GET", data: Record | None = None) -> Record:
    """Request one GitHub API object."""
    arguments = ["api", "--method", method, endpoint]
    if data is not None:
        arguments.extend(("--input", "-"))
    result: Record = json.loads(gh(*arguments, data=data))
    return result


def records(endpoint: str, items: str = ".[]") -> list[Record]:
    """Read every page of a GitHub list as one object per line."""
    output = gh("api", "--paginate", endpoint, "--jq", items)
    return [json.loads(line) for line in output.splitlines()]


def git(*arguments: str) -> str:
    """Read Git evidence from the release checkout."""
    return subprocess.run(
        ["git", *arguments], capture_output=True, check=True, text=True
    ).stdout.strip()


def checked_run(repository: str, commit: str) -> str:
    """Require the latest Checks run for the exact push to main to have passed."""
    query = urlencode({"event": "push", "branch": "main", "head_sha": commit})
    runs = records(
        f"repos/{repository}/actions/workflows/checks.yml/runs?{query}",
        ".workflow_runs[]",
    )
    run = max(
        (
            entry
            for entry in runs
            if entry["head_sha"] == commit
            and entry["head_branch"] == "main"
            and entry["event"] == "push"
        ),
        key=lambda entry: (entry["run_number"], entry["run_attempt"]),
        default=None,
    )
    if run is None or run["status"] != "completed" or run["conclusion"] != "success":
        raise Refused(f"the latest Checks run for main at {commit} has not passed")
    return str(run["html_url"])


def version(tag: str) -> Version | None:
    """The numeric version of a stable Python tag, when it names one."""
    match = STABLE_TAG.fullmatch(tag)
    if match is None:
        return None
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch)


def previous_tag(tag: str, releases: list[Record], tags: list[str]) -> str | None:
    """Prefer a lower published stable release and fall back to a lower Git tag."""
    current = version(tag)
    if current is None:
        raise Refused(f"{tag} is not a stable Python tag")
    published = [
        release["tag_name"]
        for release in releases
        if not release["draft"] and not release["prerelease"]
    ]
    for candidates in (published, tags):
        baseline = max(
            (
                (number, name)
                for name in candidates
                if (number := version(name)) is not None and number < current
            ),
            default=None,
        )
        if baseline is not None:
            return baseline[1]
    return None


def merged_release_pr(repository: str, tag: str, commit: str) -> Record:
    """Find the release PR merged into main at the tagged commit."""
    matches = [
        pull
        for pull in records(f"repos/{repository}/commits/{commit}/pulls?per_page=100")
        if pull["merged_at"]
        and pull["base"]["ref"] == "main"
        and pull["head"]["ref"] == f"release/{tag.removeprefix('python/')}"
        and pull["merge_commit_sha"] == commit
    ]
    if len(matches) != 1:
        raise Refused(f"expected one release PR for {tag} merged at {commit}")
    return matches[0]


def release_binding(repository: str, contract: str, commit: str) -> tuple[str, str]:
    """The source and contract links recorded in the release body."""
    url = f"https://github.com/{repository}"
    return (
        f"Source: [`{commit[:12]}`]({url}/commit/{commit})",
        f"Contract: [`{contract}`]({url}/tree/{contract})",
    )


def curated_notes(body: str) -> str:
    """Read the original lines under the PR's top-level Release notes heading."""
    text = body.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    start = None
    end = len(lines)
    tokens = BLOCK_READER.parse(text)
    for index, heading in enumerate(tokens):
        if (
            heading.type != "heading_open"
            or heading.level != 0
            or heading.tag not in ("h1", "h2")
            or heading.map is None
        ):
            continue
        if start is not None:
            end = heading.map[0]
            break
        if heading.tag == "h2" and tokens[index + 1].content == "Release notes":
            start = heading.map[1]
    if start is not None:
        notes = "\n".join(lines[start:end]).strip("\n")
        if notes.strip():
            return notes
    raise Refused("the merged release PR needs a non-empty '## Release notes' section")


def package_names(tag: str) -> tuple[str, str]:
    """Name the wheel and Debian package for a validated stable Python tag."""
    number = tag.removeprefix("python/v")
    return f"prosiform-{number}-py3-none-any.whl", f"prosiform_{number}-1_all.deb"


def release_notes(
    repository: str,
    pull: Record,
    checks_url: str,
    tag: str,
    contract: str,
    commit: str,
    baseline: str | None,
) -> str:
    """Put the release links and install instructions before the authored Markdown."""
    notes = curated_notes(pull.get("body") or "")
    repository_url = f"https://github.com/{repository}"
    wheel, deb = package_names(tag)
    guide = f"{repository_url}/blob/{commit}/docs/getting-started.md#install"
    result = [
        *release_binding(repository, contract, commit),
        f"Validation: [release PR]({pull['html_url']}) and [Checks]({checks_url})",
    ]
    if baseline:
        result.append(
            f"Changes since [`{baseline}`]({repository_url}/compare/{baseline}...{tag})"
        )
    result.extend(
        (
            "",
            "## Install",
            "",
            f"- Python wheel: `{wheel}`.",
            f"- Debian 13 and Ubuntu 26.04 package: `{deb}`.",
            "",
            f"Download the package you want and `{CHECKSUMS}` from this release.",
            f"Follow [Getting Started]({guide}) to verify the selected download",
            "and install it with pip or apt.",
            "",
            "## Release notes",
            "",
            notes,
        )
    )
    return "\n".join(result) + "\n"


def freeze_notes(body: str) -> str:
    """Append an integrity marker to the notes saved in a new draft."""
    digest = hashlib.sha256(body.encode()).hexdigest()
    return f"{body}{NOTES_MARKER}{digest} -->\n"


def draft_notes(release: Record, tag: str, binding: tuple[str, str]) -> str:
    """Read the generated snapshot from a draft bound to the selected release."""
    notes: str = release["body"] or ""
    body, _, _ = notes.rpartition(NOTES_MARKER)
    if (
        not release["draft"]
        or release["prerelease"]
        or release["tag_name"] != tag
        or not set(binding).issubset(body.splitlines())
        or notes != freeze_notes(body)
    ):
        raise Refused("the existing draft differs from the validated release")
    return notes


def asset_digest(path: Path) -> str:
    """The SHA-256 digest of a local asset in GitHub's digest format."""
    with path.open("rb") as file:
        return "sha256:" + hashlib.file_digest(file, "sha256").hexdigest()


def local_assets(folder: Path, tag: str) -> dict[str, str]:
    """Read the exact tested package set and verify both package digests."""
    packages = package_names(tag)
    names = (*packages, CHECKSUMS)
    files = list(folder.iterdir())
    if {path.name for path in files} != set(names) or any(
        not path.is_file(follow_symlinks=False) for path in files
    ):
        raise Refused(f"expected exactly {', '.join(names)} as files in {folder}")
    digests = {name: asset_digest(folder / name) for name in packages}
    expected = "".join(
        f"{digest.removeprefix('sha256:')}  {name}\n"
        for name, digest in digests.items()
    )
    if (folder / CHECKSUMS).read_bytes() != expected.encode():
        raise Refused("the checksum file does not match the tested packages")
    digests[CHECKSUMS] = asset_digest(folder / CHECKSUMS)
    return digests


def verify_refs(repository: str, tag: str, contract: str, commit: str) -> None:
    """Require both remote tags to retain their validated annotated objects."""
    for ref in (tag, contract):
        local = git("rev-parse", f"refs/tags/{ref}")
        if git("rev-parse", f"refs/tags/{ref}^{{commit}}") != commit:
            raise Refused(f"{ref} does not name the checked commit {commit}")
        remote = api(f"repos/{repository}/git/ref/tags/{ref}")["object"]
        if remote["type"] != "tag" or remote["sha"] != local:
            raise Refused(f"the remote annotated tag {ref} differs from the checkout")


def missing_assets(
    endpoint: str, release: Record, expected: dict[str, str]
) -> list[str]:
    """Return missing draft assets after rejecting extra or divergent remote assets."""
    uploaded: set[str] = set()
    for asset in records(f"{endpoint}/{release['id']}/assets?per_page=100"):
        name = asset["name"]
        if name in expected and asset["state"] == "starter" and release["draft"]:
            raise Refused(
                f"draft upload left a starter asset {name}. Remove it before rerunning."
            )
        if (
            name not in expected
            or name in uploaded
            or asset["state"] != "uploaded"
            or asset.get("digest") != expected[name]
        ):
            raise Refused(
                f"the release contains an unexpected or mismatched asset {name}"
            )
        uploaded.add(name)
    return sorted(expected.keys() - uploaded)


def verify_published(
    endpoint: str,
    release: Record,
    tag: str,
    binding: tuple[str, str],
    expected: dict[str, str],
) -> str:
    """Read back the published release's identity, source, contract and assets."""
    if (
        release["draft"]
        or release["prerelease"]
        or release["tag_name"] != tag
        or not set(binding).issubset((release["body"] or "").splitlines())
        or missing_assets(endpoint, release, expected)
    ):
        raise Refused("the published release differs from the verified release")
    return str(release["html_url"])


def publish(
    repository: str,
    tag: str,
    contract: str,
    commit: str,
    checks_url: str,
    folder: Path,
) -> str:
    """Complete the matching draft or verify an already-published release."""
    current = version(tag)
    if current is None:
        raise Refused(f"{tag} is not a stable Python tag")
    expected = local_assets(folder, tag)
    verify_refs(repository, tag, contract, commit)
    endpoint = f"repos/{repository}/releases"
    releases = records(f"{endpoint}?per_page=100")
    matches = [release for release in releases if release["tag_name"] == tag]
    if len(matches) > 1 or any(release["prerelease"] for release in matches):
        raise Refused(f"{tag} does not identify a unique stable release")
    binding = release_binding(repository, contract, commit)
    release = matches[0] if matches else None
    if release is not None and not release["draft"]:
        return verify_published(endpoint, release, tag, binding, expected)

    if release is None:
        baseline = previous_tag(
            tag, releases, git("tag", "--list", "python/*").splitlines()
        )
        pull = merged_release_pr(repository, tag, commit)
        notes = freeze_notes(
            release_notes(
                repository,
                pull,
                checks_url,
                tag,
                contract,
                commit,
                baseline,
            )
        )
        release = api(
            endpoint,
            method="POST",
            data={
                "tag_name": tag,
                "target_commitish": commit,
                "name": tag,
                "body": notes,
                "draft": True,
            },
        )
        if release["body"] != notes:
            raise Refused("the saved draft differs from the generated release notes")
    notes = draft_notes(release, tag, binding)
    for name in missing_assets(endpoint, release, expected):
        gh("release", "upload", tag, str(folder / name), "--repo", repository)
    if missing_assets(endpoint, release, expected):
        raise Refused("the draft is missing an expected asset")
    verify_refs(repository, tag, contract, commit)
    releases = records(f"{endpoint}?per_page=100")
    if not any(
        candidate["id"] == release["id"]
        and candidate["tag_name"] == tag
        and candidate["draft"]
        and not candidate["prerelease"]
        for candidate in releases
    ):
        raise Refused("the release draft changed identity before promotion")
    later = any(
        number > current
        for candidate in releases
        if not candidate["draft"]
        and not candidate["prerelease"]
        and (number := version(candidate["tag_name"]))
    )
    identity = f"{endpoint}/{release['id']}"
    checked_run(repository, commit)
    api(
        identity,
        method="PATCH",
        data={"draft": False, "body": notes, "make_latest": str(not later).lower()},
    )
    verify_refs(repository, tag, contract, commit)
    saved = api(identity)
    if saved["body"] != notes:
        raise Refused("the published notes differ from the verified draft")
    return verify_published(endpoint, saved, tag, binding, expected)


def main() -> int:
    """Run the selected release step and return a failing status on refused evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("check", "publish"))
    parser.add_argument("--repository", required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--tag")
    parser.add_argument("--contract")
    parser.add_argument("--checks-url")
    parser.add_argument("--assets", type=Path)
    options = parser.parse_args()
    try:
        if options.step == "check":
            print(checked_run(options.repository, options.commit))
        elif all((options.tag, options.contract, options.checks_url, options.assets)):
            print(
                publish(
                    options.repository,
                    options.tag,
                    options.contract,
                    options.commit,
                    options.checks_url,
                    options.assets,
                )
            )
        else:
            parser.error(
                "publish requires --tag, --contract, --checks-url and --assets"
            )
    except subprocess.CalledProcessError as error:
        print(error.stderr.strip(), file=sys.stderr)
        return 1
    except (OSError, Refused) as error:
        print(f"release publication: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
