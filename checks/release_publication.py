"""Publish verified stable or candidate packages to GitHub."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from debian_package import debian_version
from documents import BLOCK_READER
from releases import candidate_version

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


def checked_run(
    repository: str,
    commit: str,
    tag: str = "",
    *,
    maintenance_branch: str | None = None,
    receipt_url: str | None = None,
) -> str:
    """Require passing Checks on the exact push to main or release dispatch."""
    candidate = candidate_version(tag) is not None
    branch = maintenance_branch or "main"
    if candidate:
        branch = f"release/{tag.removeprefix('python/')}"
    dispatch = candidate or maintenance_branch is not None
    event = "workflow_dispatch" if dispatch else "push"
    query = urlencode({"event": event, "branch": branch, "head_sha": commit})
    runs = [
        entry
        for entry in records(
            f"repos/{repository}/actions/workflows/checks.yml/runs?{query}",
            ".workflow_runs[]",
        )
        if entry["head_sha"] == commit
        and entry["head_branch"] == branch
        and entry["event"] == event
    ]
    latest = max(
        runs,
        key=lambda entry: (entry["run_number"], entry["run_attempt"]),
        default=None,
    )
    if (
        latest is None
        or latest["status"] != "completed"
        or latest["conclusion"] != "success"
    ):
        raise Refused(f"the latest Checks run for {branch} at {commit} has not passed")
    if dispatch:
        require_dispatch_corpus(repository, commit, latest)
        if receipt_url is not None and receipt_url != latest["html_url"]:
            receipts = [run for run in runs if run["html_url"] == receipt_url]
            if len(receipts) != 1:
                raise Refused("the Checks receipt does not name its dispatch")
            require_dispatch_corpus(repository, commit, receipts[0])
    return str(latest["html_url"])


def require_dispatch_corpus(repository: str, commit: str, run: Record) -> None:
    """Confirm the selected dispatch attempt actually ran the corpus-bearing check."""
    jobs = records(
        f"repos/{repository}/actions/runs/{run['id']}/attempts/{run['run_attempt']}/jobs",
        ".jobs[]",
    )
    if (
        run["status"] != "completed"
        or run["conclusion"] != "success"
        or not any(
            job["name"] == "Checks"
            and job["head_sha"] == commit
            and job["status"] == "completed"
            and job["conclusion"] == "success"
            and any(
                step["name"] == "Run the checks"
                and step["status"] == "completed"
                and step["conclusion"] == "success"
                for step in job["steps"]
            )
            for job in jobs
        )
    ):
        raise Refused("Checks receipt is missing a successful Run the checks step")


def version(tag: str) -> Version | None:
    """The numeric version of a stable Python tag, when it names one."""
    match = STABLE_TAG.fullmatch(tag)
    if match is None:
        return None
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch)


def previous_tag(
    tag: str, releases: list[Record], tags: list[str], *, same_line: bool = False
) -> str | None:
    """Prefer a lower published stable release, limited to the line when selected."""
    candidate = candidate_version(tag)
    current = version(
        tag if candidate is None else f"python/v{candidate.partition('rc')[0]}"
    )
    if current is None:
        raise Refused(f"{tag} is not a Python release tag")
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
                if (number := version(name)) is not None
                and number < current
                and (not same_line or number[:2] == current[:2])
            ),
            default=None,
        )
        if baseline is not None:
            return baseline[1]
    return None


def merged_release_pr(repository: str, tag: str, commit: str) -> Record:
    """Find the canonical release PR merged at the tagged commit into its line."""
    number = version(tag)
    if number is None:
        raise Refused(f"{tag} is not a stable Python release tag")
    head = f"release/{tag.removeprefix('python/')}"
    owner = repository.partition("/")[0]
    query = urlencode({"state": "closed", "head": f"{owner}:{head}", "per_page": 100})
    matches = [
        pull
        for pull in records(f"repos/{repository}/pulls?{query}")
        if pull["merged_at"]
        and pull["base"]["ref"] in ("main", f"maintenance/v{number[0]}.{number[1]}")
        and pull["head"]["ref"] == head
        and (pull["head"]["repo"] or {}).get("full_name") == repository
        and pull["merge_commit_sha"] == commit
    ]
    if len(matches) != 1:
        raise Refused(f"expected one release PR for {tag} merged at {commit}")
    return matches[0]


def maintenance_baseline(
    repository: str, tag: str, commit: str, releases: list[Record]
) -> str:
    """Require an older stable line and its comparison tag's first-parent corpus."""
    current = version(tag)
    if current is None or not any(
        number[:2] > current[:2]
        for other in releases
        if not other["draft"]
        and not other["prerelease"]
        and (number := version(other["tag_name"])) is not None
    ):
        raise Refused("maintenance publication requires a newer published stable line")
    inherited = git("tag", "--merged", commit, "--list", "python/*").splitlines()
    if any(
        number[:2] > current[:2]
        for name in inherited
        if (number := version(name)) is not None
    ):
        raise Refused("the tagged merge inherits a newer stable line")
    baseline = previous_tag(
        tag, releases, git("tag", "--list", "python/*").splitlines(), same_line=True
    )
    if baseline is None:
        raise Refused(f"{tag} has no lower stable tag on its maintenance line")
    baseline_commit = git("rev-parse", f"refs/tags/{baseline}^{{commit}}")
    verify_refs(repository, baseline, "", baseline_commit)
    if (
        baseline_commit
        not in git("rev-list", "--first-parent", commit).splitlines()[1:]
    ):
        raise Refused(
            f"{baseline} is absent from the tagged merge's first-parent history"
        )
    fixtures = git("rev-parse", f"{commit}:fixtures")
    if fixtures != git("rev-parse", f"{baseline_commit}:fixtures"):
        raise Refused(f"the tagged merge must preserve the fixtures tree of {baseline}")
    return baseline


def check_publication(repository: str, commit: str, tag: str) -> str:
    """Check the tagged release's PR, maintenance baseline and exact Checks run."""
    branch = None
    if tag and candidate_version(tag) is None:
        target = merged_release_pr(repository, tag, commit)["base"]["ref"]
        if target != "main":
            branch = target
            releases = records(f"repos/{repository}/releases?per_page=100")
            maintenance_baseline(repository, tag, commit, releases)
    return checked_run(repository, commit, tag, maintenance_branch=branch)


def release_binding(repository: str, contract: str, commit: str) -> tuple[str, str]:
    """Bind the release to its source and tagged contract or candidate fixtures."""
    url = f"https://github.com/{repository}"
    return (
        f"Source: [`{commit[:12]}`]({url}/commit/{commit})",
        f"Contract: [`{contract}`]({url}/tree/{contract})"
        if contract
        else f"Candidate corpus: [fixtures]({url}/tree/{commit}/fixtures)",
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
    """Name both package formats for a validated Python tag."""
    number = candidate_version(tag) or tag.removeprefix("python/v")
    return (
        f"prosiform-{number}-py3-none-any.whl",
        f"prosiform_{debian_version(number)}_all.deb",
    )


def candidate_notes(tag: str) -> str:
    """Read the release notes from the candidate's verified annotated tag."""
    record = git(
        "for-each-ref",
        "--format=%00%(contents)%00%(contents:signature)",
        f"refs/tags/{tag}",
    )
    body, _, signature = record.removeprefix("\0").partition("\0")
    notes = body.rstrip().removesuffix(signature).strip("\n")
    if not notes.strip():
        raise Refused("the annotated candidate tag needs release notes")
    return notes


def comparison(repository: str, baseline: str, tag: str) -> str:
    """Link the release's change range to its comparison tag."""
    return (
        f"Changes since [`{baseline}`]"
        f"(https://github.com/{repository}/compare/{baseline}...{tag})"
    )


def maintenance_corpus(repository: str, commit: str) -> str:
    """Link the affected fixture corpus at the exact maintenance merge."""
    return f"Maintenance corpus: [fixtures](https://github.com/{repository}/tree/{commit}/fixtures)"


def release_notes(
    repository: str,
    pull: Record | None,
    checks_url: str,
    tag: str,
    contract: str,
    commit: str,
    baseline: str | None,
    *,
    maintenance: bool,
) -> str:
    """Put the release links and install instructions before the authored Markdown."""
    validation = f"[Checks]({checks_url})"
    if pull is None:
        notes = candidate_notes(tag)
    else:
        notes = curated_notes(pull.get("body") or "")
        validation = f"[release PR]({pull['html_url']}) and {validation}"
    repository_url = f"https://github.com/{repository}"
    wheel, deb = package_names(tag)
    guide = f"{repository_url}/blob/{commit}/docs/getting-started.md#install"
    result = [
        *release_binding(repository, contract, commit),
        f"Validation: {validation}",
    ]
    if maintenance:
        result.append(maintenance_corpus(repository, commit))
    if baseline:
        result.append(comparison(repository, baseline, tag))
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


def draft_notes(release: Record, tag: str, binding: tuple[str, ...]) -> str:
    """Read the generated snapshot from a draft bound to the selected release."""
    notes: str = release["body"] or ""
    body, _, _ = notes.rpartition(NOTES_MARKER)
    if (
        not release["draft"]
        or release["prerelease"] != (candidate_version(tag) is not None)
        or release["tag_name"] != tag
        or not set(binding).issubset(body.splitlines())
        or notes != freeze_notes(body)
    ):
        raise Refused("the existing draft differs from the validated release")
    return notes


def dispatch_receipt(notes: str, pull: Record | None) -> str:
    """Read the dispatch receipt bound to the preamble and any release PR."""
    line = notes.splitlines()[2:3]
    validation = "Validation: "
    if pull is not None:
        validation += f"[release PR]({pull['html_url']}) and "
    match = (
        re.fullmatch(re.escape(validation) + r"\[Checks\]\(([^)]+)\)", line[0])
        if line
        else None
    )
    if match is None:
        raise Refused("the release notes are missing the Checks receipt")
    return match[1]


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
    """Require the remote release tags to retain their validated annotated objects."""
    for ref in (tag, contract) if contract else (tag,):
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
    binding: tuple[str, ...],
    expected: dict[str, str],
) -> str:
    """Read back the published release's identity, source, contract and assets."""
    if (
        release["draft"]
        or release["prerelease"] != (candidate_version(tag) is not None)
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
    candidate = candidate_version(tag) is not None
    current = version(tag)
    if not candidate and current is None:
        raise Refused(f"{tag} is not a Python release tag")
    if candidate == bool(contract):
        raise Refused(
            "stable publication requires a contract tag and candidates carry none"
        )
    expected = local_assets(folder, tag)
    verify_refs(repository, tag, contract, commit)
    endpoint = f"repos/{repository}/releases"
    releases = records(f"{endpoint}?per_page=100")
    matches = [release for release in releases if release["tag_name"] == tag]
    if len(matches) > 1 or any(
        release["prerelease"] != candidate for release in matches
    ):
        raise Refused(f"{tag} does not identify a unique release of the expected kind")
    pull = None if candidate else merged_release_pr(repository, tag, commit)
    branch = pull["base"]["ref"] if pull is not None else None
    maintenance = branch is not None and branch != "main"
    maintenance_branch = branch if maintenance else None
    dispatch = candidate or maintenance
    baseline = (
        maintenance_baseline(repository, tag, commit, releases) if maintenance else None
    )
    binding: tuple[str, ...] = release_binding(repository, contract, commit)
    if baseline is not None:
        binding = (
            *binding,
            maintenance_corpus(repository, commit),
            comparison(repository, baseline, tag),
        )
    release = matches[0] if matches else None
    if release is not None and not release["draft"]:
        if dispatch:
            checked_run(
                repository,
                commit,
                tag,
                maintenance_branch=maintenance_branch,
                receipt_url=dispatch_receipt(release["body"] or "", pull),
            )
        return verify_published(endpoint, release, tag, binding, expected)

    if release is None:
        if baseline is None:
            baseline = previous_tag(
                tag, releases, git("tag", "--list", "python/*").splitlines()
            )
        if dispatch:
            checked_run(
                repository,
                commit,
                tag,
                maintenance_branch=maintenance_branch,
                receipt_url=checks_url,
            )
        notes = freeze_notes(
            release_notes(
                repository,
                pull,
                checks_url,
                tag,
                contract,
                commit,
                baseline,
                maintenance=maintenance,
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
                **({"prerelease": True} if candidate else {}),
                **({"make_latest": "false"} if dispatch else {}),
            },
        )
        if release["body"] != notes:
            raise Refused("the saved draft differs from the generated release notes")
    notes = draft_notes(release, tag, binding)
    receipt = dispatch_receipt(notes, pull) if dispatch else None
    if receipt is not None:
        checked_run(
            repository,
            commit,
            tag,
            maintenance_branch=maintenance_branch,
            receipt_url=receipt,
        )
    for name in missing_assets(endpoint, release, expected):
        gh("release", "upload", tag, str(folder / name), "--repo", repository)
    if missing_assets(endpoint, release, expected):
        raise Refused("the draft is missing an expected asset")
    verify_refs(repository, tag, contract, commit)
    releases = records(f"{endpoint}?per_page=100")
    if not any(
        draft["id"] == release["id"]
        and draft["tag_name"] == tag
        and draft["draft"]
        and draft["prerelease"] == candidate
        for draft in releases
    ):
        raise Refused("the release draft changed identity before promotion")
    if (
        maintenance
        and maintenance_baseline(repository, tag, commit, releases) != baseline
    ):
        raise Refused("the maintenance baseline changed before promotion")
    latest = (
        not maintenance
        and current is not None
        and not any(
            number > current
            for other in releases
            if not other["draft"]
            and not other["prerelease"]
            and (number := version(other["tag_name"]))
        )
    )
    identity = f"{endpoint}/{release['id']}"
    checked_run(
        repository,
        commit,
        tag,
        maintenance_branch=maintenance_branch,
        receipt_url=receipt,
    )
    api(
        identity,
        method="PATCH",
        data={
            "draft": False,
            "body": notes,
            "make_latest": str(latest).lower(),
            **({"prerelease": True} if candidate else {}),
        },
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
    parser.add_argument("--contract", default="")
    parser.add_argument("--checks-url")
    parser.add_argument("--assets", type=Path)
    options = parser.parse_args()
    try:
        if options.step == "check":
            print(
                check_publication(options.repository, options.commit, options.tag or "")
            )
        elif all((options.tag, options.checks_url, options.assets)):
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
            parser.error("publish requires --tag, --checks-url and --assets")
    except subprocess.CalledProcessError as error:
        print(error.stderr.strip(), file=sys.stderr)
        return 1
    except (OSError, Refused) as error:
        print(f"release publication: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
