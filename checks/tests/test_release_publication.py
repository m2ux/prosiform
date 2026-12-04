"""Hold stable publication to its CI evidence and the verified package bytes."""

from pathlib import Path
from typing import Any

import pytest
import release_publication as release
from documents import BLOCK_READER
from ruamel.yaml import YAML

REPO = "example/prosiform"
TAG = "python/v0.40.1"
CONTRACT = "contract/v0.40.1"
COMMIT = "a" * 40
CHECKS = "https://github.com/example/prosiform/actions/runs/1"
WHEEL = "prosiform-0.40.1-py3-none-any.whl"
DEB = "prosiform_0.40.1-1_all.deb"
UPLOADS = [release.CHECKSUMS, WHEEL, DEB]
URL = "https://github.com/example/prosiform/releases/tag/python/v0.40.1"
ENDPOINT = f"repos/{REPO}/releases"


def test_workflow_writes_only_after_package_smokes_and_tag_gate() -> None:
    root = Path(__file__).resolve().parents[2]
    workflow = YAML(typ="safe").load(root / ".github/workflows/release.yml")
    assert workflow["on"]["push"] == {"tags": ["python/**"]}
    assert {"pull_request", "workflow_dispatch"} <= workflow["on"].keys()
    assert workflow["permissions"] == {"contents": "read"}
    build = workflow["jobs"]["build"]
    smoke = workflow["jobs"]["smoke"]
    debian_smoke = workflow["jobs"]["debian-smoke"]
    publish = workflow["jobs"]["publish"]
    gate = next(step for step in build["steps"] if step.get("id") == "gate")
    assert "--publish-tag" in gate["run"]
    assert "checks/release_publication.py check" in gate["run"]
    assert gate["if"] == publish["if"]
    assert publish["if"] == "github.event_name == 'push' && github.ref_type == 'tag'"
    assert publish["needs"] == ["build", "smoke", "debian-smoke"]
    assert build["permissions"] == {"actions": "read", "contents": "read"}
    assert "permissions" not in smoke
    assert "permissions" not in debian_smoke
    assert publish["permissions"] == {"actions": "read", "contents": "write"}
    assert publish["concurrency"] == {"group": "python-release-publish", "queue": "max"}
    assert set(smoke["strategy"]["matrix"]["os"]) == {"ubuntu-latest", "macos-15-intel"}
    assert set(debian_smoke["strategy"]["matrix"]["image"]) == {
        "debian:13",
        "ubuntu:26.04",
    }
    packages = next(
        step["run"] for step in build["steps"] if step.get("id") == "packages"
    )
    assert "SOURCE_DATE_EPOCH" in packages
    assert "checks/debian_package.py" in packages
    assert 'sha256sum "$wheel" "$deb" > SHA256SUMS.txt' in packages
    uploaded = next(
        step["with"]["name"]
        for step in build["steps"]
        if step.get("uses", "").startswith("actions/upload-artifact@")
    )
    for job in (smoke, debian_smoke, publish):
        assert any(
            step.get("uses", "").startswith("actions/download-artifact@")
            and step["with"]["name"] == uploaded
            for step in job["steps"]
        )
    assert any(
        "checks/smoke.py --wheel" in step.get("run", "") for step in smoke["steps"]
    )


def check_run(**overrides: Any) -> release.Record:
    """One exact-SHA main-push run with overridable API fields."""
    return {
        "head_sha": COMMIT,
        "head_branch": "main",
        "event": "push",
        "status": "completed",
        "conclusion": "success",
        "run_number": 10,
        "run_attempt": 1,
        "html_url": CHECKS,
        **overrides,
    }


@pytest.mark.parametrize(
    "newest",
    [
        check_run(run_attempt=2, conclusion="failure"),
        check_run(run_number=11, status="queued"),
    ],
)
def test_latest_exact_check_must_pass(
    monkeypatch: pytest.MonkeyPatch, newest: release.Record
) -> None:
    monkeypatch.setattr(release, "records", lambda *_: [newest, check_run()])
    with pytest.raises(release.Refused, match="latest Checks run"):
        release.checked_run(REPO, COMMIT)


def test_successful_check_must_name_the_exact_main_push(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    unrelated = check_run(head_sha="b" * 40, run_number=11)
    pull_request = check_run(event="pull_request", run_number=12)
    monkeypatch.setattr(release, "records", lambda *_: [unrelated, pull_request])
    with pytest.raises(release.Refused, match="latest Checks run"):
        release.checked_run(REPO, COMMIT)
    monkeypatch.setattr(
        release, "records", lambda *_: [unrelated, pull_request, check_run()]
    )
    assert release.checked_run(REPO, COMMIT) == CHECKS


def tag_release(
    tag: str, *, draft: bool = False, prerelease: bool = False
) -> release.Record:
    """A release summary for comparison-base selection."""
    return {"tag_name": tag, "draft": draft, "prerelease": prerelease}


def test_previous_tag_uses_published_numeric_stable_versions() -> None:
    releases = [
        tag_release("python/v0.39.9"),
        tag_release("python/v0.39.10"),
        tag_release("python/v0.40.0", draft=True),
        tag_release("python/v0.40.0-alpha", prerelease=True),
        tag_release("python/v0.41.0"),
    ]
    assert release.previous_tag(TAG, releases, ["python/v0.40.0"]) == "python/v0.39.10"
    assert release.previous_tag(TAG, [], ["python/v0.39.10", "python/v0.40.0"]) == (
        "python/v0.40.0"
    )
    assert release.previous_tag(TAG, [], [TAG]) is None
    assert release.previous_tag(
        TAG, [tag_release("python/v0.41.0")], ["python/v0.40.0"]
    ) == ("python/v0.40.0")


@pytest.fixture
def package_folder(tmp_path: Path) -> Path:
    """An artifact download with two packages and a shared manifest."""
    (tmp_path / WHEEL).write_bytes(b"wheel bytes verified by the wheel smoke jobs")
    (tmp_path / DEB).write_bytes(b"Debian package bytes verified by the apt jobs")
    manifest = "".join(
        f"{release.asset_digest(tmp_path / name).removeprefix('sha256:')}  {name}\n"
        for name in (WHEEL, DEB)
    )
    (tmp_path / release.CHECKSUMS).write_text(manifest)
    return tmp_path


class GitHub:
    """The tag, release PR, draft, and assets observed through GitHub."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
        self.folder = folder
        self.release: release.Record | None = None
        self.assets: dict[str, str] = {}
        self.starter: set[str] = set()
        self.uploads: list[str] = []
        self.promotions: list[str] = []
        self.other_releases: list[release.Record] = []
        self.checks_runs = [check_run()]
        self.pull_notes = "Highlights.\n### Upgrade\nUse the new wheel."
        self.pull_reads = 0
        self.interrupt = False
        self.moved = False
        monkeypatch.setattr(release, "api", self.api)
        monkeypatch.setattr(release, "records", self.records)
        monkeypatch.setattr(release, "gh", self.upload)
        monkeypatch.setattr(release, "git", self.git)

    def git(self, command: str, *arguments: str) -> str:
        """Return Git evidence for the checkout under test."""
        if command == "tag":
            return "python/v0.40.0"
        assert command == "rev-parse"
        return COMMIT if arguments[0].endswith("^{commit}") else "b" * 40

    def records(self, endpoint: str, items: str = ".[]") -> list[release.Record]:
        """Return the current states of CI, the PR, release and assets."""
        if items == ".workflow_runs[]":
            assert endpoint == (
                f"repos/{REPO}/actions/workflows/checks.yml/runs"
                f"?event=push&branch=main&head_sha={COMMIT}"
            )
            return self.checks_runs
        if endpoint == f"{ENDPOINT}?per_page=100":
            return self.other_releases + ([self.release] if self.release else [])
        if endpoint == f"{ENDPOINT}/1/assets?per_page=100":
            return [
                {
                    "name": name,
                    "state": "starter" if name in self.starter else "uploaded",
                    "digest": digest,
                }
                for name, digest in self.assets.items()
            ]
        assert endpoint.endswith(f"/commits/{COMMIT}/pulls?per_page=100")
        self.pull_reads += 1
        return [
            {
                "merged_at": "2026-12-04T14:00:00Z",
                "base": {"ref": "main"},
                "head": {"ref": "release/v0.40.1"},
                "merge_commit_sha": COMMIT,
                "html_url": "https://github.com/example/prosiform/pull/1",
                "body": f"## Release notes\n{self.pull_notes}\n\n"
                "## Test Plan\nInternal tests.",
            }
        ]

    def api(
        self, endpoint: str, *, method: str = "GET", data: release.Record | None = None
    ) -> release.Record:
        """Model a draft that becomes public only with the verified asset set."""
        if "/git/ref/tags/" in endpoint:
            return {"object": {"type": "tag", "sha": ("c" if self.moved else "b") * 40}}
        if method == "POST":
            assert data is not None and data["draft"]
            assert endpoint == ENDPOINT and self.release is None
            self.release = {**data, "id": 1, "html_url": URL, "prerelease": False}
        if method == "PATCH":
            assert data is not None and data["draft"] is False
            assert self.release is not None and self.release["draft"]
            assert self.assets == release.local_assets(self.folder, TAG)
            self.release.update(data)
            self.promotions.append(data["make_latest"])
        assert self.release is not None
        return dict(self.release)

    def upload(self, *arguments: str) -> str:
        """Attach one draft asset or simulate an interrupted package upload."""
        command, action, tag, asset, repo_flag, repository = arguments
        assert (command, action, tag, repo_flag, repository) == (
            "release",
            "upload",
            TAG,
            "--repo",
            REPO,
        )
        path = Path(asset)
        assert path.name not in self.assets
        if self.interrupt and path.name == DEB:
            raise OSError("upload interrupted")
        self.assets[path.name] = release.asset_digest(path)
        self.uploads.append(path.name)
        return ""

    def publish(self) -> str:
        """Invoke the production publisher using the stand-in GitHub state."""
        return release.publish(REPO, TAG, CONTRACT, COMMIT, CHECKS, self.folder)


def test_publication_resumes_a_partial_draft_then_only_verifies_a_rerun(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    github.interrupt = True
    with pytest.raises(OSError, match="upload interrupted"):
        github.publish()
    assert github.release is not None and github.release["draft"]
    assert github.uploads == [release.CHECKSUMS, WHEEL]
    assert github.promotions == []

    github.interrupt = False
    github.pull_notes = "Edited highlights."
    github.other_releases.append({"id": 2, **tag_release("python/v0.39.0")})
    assert github.publish() == URL
    assert github.promotions == ["true"]
    assert "Highlights.\n### Upgrade\nUse the new wheel." in github.release["body"]
    assert github.pull_reads == 1
    assert "Internal tests" not in github.release["body"]
    assert f"/tree/{CONTRACT}" in github.release["body"]
    assert f"/compare/python/v0.40.0...{TAG}" in github.release["body"]
    assert all(f"`{name}`" in github.release["body"] for name in UPLOADS)
    assert f"/blob/{COMMIT}/docs/getting-started.md#install" in github.release["body"]
    assert CHECKS in github.release["body"]
    assert github.publish() == URL
    assert github.promotions == ["true"]
    assert github.uploads == UPLOADS


def test_release_notes_preserve_a_fenced_example(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    github.pull_notes = "Verify the installation.\n\n~~~sh\n# Check it\npf -v\n~~~"
    assert github.publish() == URL
    assert github.release is not None
    tokens = BLOCK_READER.parse(github.release["body"])
    assert any(
        token.type == "fence" and token.content == "# Check it\npf -v\n"
        for token in tokens
    )
    assert any(
        token.type == "inline" and "Changes since" in token.content for token in tokens
    )
    assert any(
        token.type == "inline" and token.content == "Install" for token in tokens
    )


def test_curated_notes_skip_a_heading_in_a_code_example() -> None:
    assert (
        release.curated_notes(
            "```md\n## Release notes\nExample placeholder.\n```\n\n"
            "## Release notes\nActual notes.\n\n## Test Plan\nInternal tests."
        )
        == "Actual notes."
    )


def test_older_release_can_publish_after_the_first_github_release(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    github.other_releases.append({"id": 2, **tag_release("python/v0.40.2")})
    assert github.publish() == URL
    assert github.release is not None
    assert f"/compare/python/v0.40.0...{TAG}" in github.release["body"]
    assert github.promotions == ["false"]


def test_promotion_refuses_a_failed_checks_rerun_after_upload(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    assert release.checked_run(REPO, COMMIT) == CHECKS

    def upload_during_a_rerun(*arguments: str) -> str:
        result = github.upload(*arguments)
        if Path(arguments[3]).name == DEB:
            github.checks_runs.append(check_run(run_attempt=2, conclusion="failure"))
        return result

    monkeypatch.setattr(release, "gh", upload_during_a_rerun)
    with pytest.raises(release.Refused, match="latest Checks run"):
        github.publish()
    assert github.release is not None and github.release["draft"]
    assert github.uploads == UPLOADS
    assert github.promotions == []

    github.checks_runs.append(check_run(run_attempt=3))
    assert github.publish() == URL
    assert github.uploads == UPLOADS
    assert github.promotions == ["true"]


def test_modified_draft_notes_are_refused_on_retry(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    github.interrupt = True
    with pytest.raises(OSError, match="upload interrupted"):
        github.publish()
    assert github.release is not None
    github.release["body"] = github.release["body"].replace("Changes since", "Changed")
    github.interrupt = False
    with pytest.raises(release.Refused, match="existing draft differs"):
        github.publish()
    assert github.uploads == [release.CHECKSUMS, WHEEL]


def test_promotion_sends_the_verified_body_and_reads_latest_again(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    verified: list[str] = []

    def edit_after_upload(*arguments: str) -> str:
        result = github.upload(*arguments)
        if Path(arguments[3]).name == DEB:
            assert github.release is not None
            verified.append(github.release["body"])
            github.release["body"] = github.release["body"].replace(
                "Changes since", "Changed"
            )
            github.other_releases.append({"id": 2, **tag_release("python/v0.41.0")})
        return result

    monkeypatch.setattr(release, "gh", edit_after_upload)
    assert github.publish() == URL
    assert github.release is not None
    assert github.release["body"] == verified[0]
    assert "Changes since" in github.release["body"]
    assert github.promotions == ["false"]


def test_promotion_requires_the_exact_body_in_readback(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)

    def altered_readback(endpoint: str, **keywords: Any) -> release.Record:
        result = github.api(endpoint, **keywords)
        if endpoint == f"{ENDPOINT}/1" and not keywords:
            result["body"] = result["body"].replace("Changes since", "Changed")
        return result

    monkeypatch.setattr(release, "api", altered_readback)
    with pytest.raises(release.Refused, match="published notes differ"):
        github.publish()


def test_publication_refuses_a_mismatched_digest_without_overwriting_assets(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    assert github.publish() == URL
    github.assets[WHEEL] = "sha256:wrong"
    with pytest.raises(release.Refused, match="mismatched asset"):
        github.publish()
    assert github.assets[WHEEL] == "sha256:wrong"
    assert github.promotions == ["true"]


def test_draft_starter_asset_gives_an_explicit_recovery(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    github.interrupt = True
    with pytest.raises(OSError, match="upload interrupted"):
        github.publish()
    github.assets[DEB] = ""
    github.starter.add(DEB)
    with pytest.raises(release.Refused, match="Remove it before rerunning"):
        github.publish()
    assert github.promotions == []


def test_published_rerun_checks_notes_binding_without_overwriting_it(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    assert github.publish() == URL
    assert github.release is not None
    github.release["body"] = "External edits."
    with pytest.raises(release.Refused, match="published release differs"):
        github.publish()
    assert github.release["body"] == "External edits."
    assert github.promotions == ["true"]


def test_publication_verifies_tag_refs_again_before_promoting(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    original_upload = github.upload

    def move_after_upload(*arguments: str) -> str:
        result = original_upload(*arguments)
        github.moved = True
        return result

    monkeypatch.setattr(release, "gh", move_after_upload)
    with pytest.raises(release.Refused, match="remote annotated tag"):
        github.publish()
    assert github.release is not None and github.release["draft"]
    assert github.promotions == []


@pytest.mark.parametrize("package", [WHEEL, DEB])
def test_changed_package_stops_before_any_github_request(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path, package: str
) -> None:
    github = GitHub(monkeypatch, package_folder)
    (package_folder / package).write_bytes(b"different from the checked package")
    with pytest.raises(release.Refused, match="checksum file"):
        github.publish()
    assert github.release is None


def test_wheel_only_manifest_does_not_validate_the_debian_package(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    manifest = package_folder / release.CHECKSUMS
    manifest.write_text(manifest.read_text().splitlines()[0] + "\n")
    with pytest.raises(release.Refused, match="checksum file"):
        github.publish()
    assert github.release is None


def test_publication_refuses_missing_or_extra_local_assets(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)
    (package_folder / "extra.deb").write_bytes(b"untested package")
    with pytest.raises(release.Refused, match="expected exactly"):
        github.publish()
    (package_folder / "extra.deb").unlink()
    (package_folder / DEB).unlink()
    with pytest.raises(release.Refused, match="expected exactly"):
        github.publish()
    assert github.release is None


def test_missing_or_extra_remote_package_blocks_draft_promotion(
    monkeypatch: pytest.MonkeyPatch, package_folder: Path
) -> None:
    github = GitHub(monkeypatch, package_folder)

    def drop_debian_upload(*arguments: str) -> str:
        if Path(arguments[3]).name == DEB:
            return ""
        return github.upload(*arguments)

    monkeypatch.setattr(release, "gh", drop_debian_upload)
    with pytest.raises(release.Refused, match="missing an expected asset"):
        github.publish()
    github.assets["extra.deb"] = "sha256:extra"
    with pytest.raises(
        release.Refused, match="unexpected or mismatched asset extra.deb"
    ):
        github.publish()
    assert github.release is not None and github.release["draft"]
    assert github.promotions == []
