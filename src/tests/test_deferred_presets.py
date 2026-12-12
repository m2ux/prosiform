"""Published deferred selections execute with the content immediate links select."""

import re
import shlex
from pathlib import Path
from urllib.parse import quote

import pytest
from test_cli import DECLARED, FROM_BUNDLE, invoke, written

from prosiform.profile import parse
from prosiform.source import LINK_OPEN, events, inlines, regions


@pytest.mark.parametrize("composition", [False, True], ids=["plain", "composition"])
@pytest.mark.parametrize("reference_style", [False, True], ids=["inline", "reference"])
@pytest.mark.parametrize(
    ("scope", "heading", "fragment"),
    [
        ("Scope", "Instructions", "instructions"),
        ("Release Candidate Café", "Café instructions", "café-instructions"),
    ],
    ids=["unrelated-headings", "preset-words-in-headings"],
)
@pytest.mark.parametrize(
    ("title", "selected"),
    [
        (None, False),
        ("", False),
        ("unknown,default", False),
        (" Café, Release Candidate,unknown,CAFÉ ", True),
        ("\u2003release candidate,café\u2003", True),
    ],
    ids=["absent", "empty", "unmatched", "repeated-and-unknown", "unicode-space"],
)
def test_the_published_deferred_command_matches_immediate_selected_content(
    tmp_path: Path,
    composition: bool,
    reference_style: bool,
    scope: str,
    heading: str,
    fragment: str,
    title: str | None,
    selected: bool,
) -> None:
    suffix = "" if title is None else f' "{title}"'
    mark = "¬↳" if composition else "¬"
    destination = f"../library/task%20notes.md#{fragment}"
    if reference_style:
        link = f"[{mark} Read][material]\n\n[material]: {destination}{suffix}\n"
    else:
        link = f"[{mark} Read]({destination}{suffix})\n"
    source = DECLARED + f"# Guide\n\n## {scope}\n\n" + link
    written(tmp_path, "modes/guide.md", source)
    written(
        tmp_path,
        "library/task notes.md",
        "---\nprosiform:\n"
        "  Café:\n    subst: {pairs: [{live.md: cached.md}]}\n"
        "  Release Candidate:\n    subst: {pairs: [{draft.md: reviewed.md}]}\n"
        f"---\n# Material\n\n## {heading}\n\n"
        "Read [page](live.md#details) and [notes](draft.md#details).\n",
    )
    for name in ("live", "cached", "draft", "reviewed"):
        written(
            tmp_path,
            f"library/{name}.md",
            DECLARED + f"# {name.title()}\n\n## Details\n\n{name.title()} payload.\n",
        )

    deferred = invoke("-o", "out", "modes/guide.md", cwd=tmp_path)
    assert deferred.status == 0, deferred.stderr
    folder = tmp_path / "out" / "modes_guide.bundles" / "modes"
    bundle = (folder / "guide.bundle.md").read_text()
    assert "payload." not in bundle
    expected_destination = f"../{FROM_BUNDLE}library/task%20notes.md#{quote(fragment)}"
    tokens = parse(bundle)
    [published] = [
        token
        for inline in inlines(tokens, list(regions(tokens)))
        for _children, _at, token in events(inline.children or [])
        if token.type == LINK_OPEN and token.attrGet("href") == expected_destination
    ]
    assert published.attrGet("title") == (title or None)
    [written_link] = re.findall(
        r'\[[^\]]*\]\(\.\./\.\./\.\./library/task%20notes\.md#[^)\s]*(?: "[^"]*")?\)',
        bundle,
    )
    command = shlex.join(["pf", written_link])
    activated = invoke(*shlex.split(command)[1:], cwd=folder)
    assert activated.status == 0, activated.stderr

    written(
        tmp_path, "modes/guide.md", source.replace(mark, "↳" if composition else "")
    )
    immediate = invoke("modes/guide.md", cwd=tmp_path)
    assert immediate.status == 0, immediate.stderr

    def payloads(bundle: str) -> tuple[str, ...]:
        return tuple(line for line in bundle.splitlines() if line.endswith(" payload."))

    expected = (
        ("Cached payload.", "Reviewed payload.")
        if selected
        else ("Live payload.", "Draft payload.")
    )
    assert payloads(activated.bundle) == payloads(immediate.bundle) == expected
    assert (
        "-Caf%C3%A9+Release%20Candidate.bundle.md" in next(iter(activated.bundles))
    ) is selected

    default = invoke(expected_destination, cwd=folder)
    assert default.status == 0, default.stderr
    assert payloads(default.bundle) == ("Live payload.", "Draft payload.")
    assert (payloads(default.bundle) != payloads(activated.bundle)) is selected


@pytest.mark.parametrize("stub", [True, False], ids=["stub", "padded-choice"])
def test_plain_deferral_resolves_only_roles_that_change_carriage(
    tmp_path: Path, stub: bool
) -> None:
    written(tmp_path, "guide.md", DECLARED + "# Guide\n\n[¬ Later](worker.md).\n")
    local = "Recorded" if stub else "' Recorded '"
    worker = f"---\nprosiform:\n  {local}:\n    use: [{{role.yaml: [example]}}]\n"
    body = "---\n# Worker\n\nRead the service.\n"
    written(
        tmp_path,
        "worker.md",
        worker + "  other: {use: [{absent.yaml: [other]}]}\n" + body,
    )
    role = "stub: Reads recorded data." if stub else "choice: Review the data."
    written(tmp_path, "role.yaml", f"example: {{{role}}}\n")
    run = invoke("-o", "out", '[Plan](guide.md "recorded")', cwd=tmp_path)
    assert run.status == 0, run.stderr
    folder = tmp_path / "out" / "guide.bundles"
    [link] = re.findall(
        r"\[Later\]\([^\n]+\)", (folder / "guide.bundle.md").read_text()
    )
    assert (' "recorded"' in link) is stub
    written(tmp_path, "worker.md", worker + body)
    later = invoke(link, cwd=folder)
    assert later.status == 0, later.stderr
    assert "Read the service." in later.bundle


@pytest.mark.parametrize("stub", [True, False], ids=["stub", "padded-choice"])
def test_plain_deferral_leaves_imports_unread_when_the_inline_role_sets_carriage(
    tmp_path: Path, stub: bool
) -> None:
    written(tmp_path, "guide.md", DECLARED + "# Guide\n\n[¬ Later](worker.md).\n")
    name = "Recorded" if stub else "' Recorded '"
    role = "stub: Reads recorded data." if stub else "choice: Review the data."
    written(
        tmp_path,
        "worker.md",
        f"---\nprosiform:\n  {name}:\n    {role}\n"
        "    use: [{absent.yaml: [example]}]\n"
        "---\n# Worker\n\nRead the service.\n",
    )
    run = invoke('[Plan](guide.md "recorded")', cwd=tmp_path)
    assert run.status == 0, run.stderr
    [link] = re.findall(r"\[Later\]\([^\n]+\)", run.bundle)
    assert (' "recorded"' in link) is stub


@pytest.mark.parametrize("present", [False, True], ids=["missing", "present"])
def test_plain_deferral_keeps_unrelated_yaml_unread_during_choice_discovery(
    tmp_path: Path, present: bool
) -> None:
    written(tmp_path, "guide.md", DECLARED + "# Guide\n\n[¬ Later](worker.md).\n")
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n"
        "  alternative:\n"
        "    choice: Read the alternative.\n"
        "    subst: {pairs: [{page.md: option.md}]}\n"
        "  recorded: {use: [{role.yaml: [trial]}]}\n"
        "  other: {use: [{options.yaml: [other]}]}\n"
        "---\n# Worker\n\nRead [the page](page.md).\n\n"
        'Read [more](worker.md#details "alternative").\n\n'
        "## Details\n\nRead [the page](page.md).\n",
    )
    written(tmp_path, "page.md", DECLARED + "# Page\n\nNormal.\n")
    written(tmp_path, "option.md", DECLARED + "# Option\n\nSubstitute.\n")
    written(tmp_path, "role.yaml", "trial: {stub: Reads recorded data.}\n")
    if present:
        written(tmp_path, "options.yaml", "other: {levels: {judgement: opus}}\n")

    run = invoke("--ledger", "-o", "out", '[Plan](guide.md "recorded")', cwd=tmp_path)
    assert run.status == 0, run.stderr
    folder = tmp_path / "out/guide.bundles"
    [link] = re.findall(
        r"\[Later\]\([^\n]+\)", (folder / "guide.bundle.md").read_text()
    )
    assert ' "recorded"' in link
    ledger = (folder / "ledger.yaml").read_text()
    assert "role.yaml" in ledger
    assert "options.yaml" not in ledger


def test_choice_aware_deferral_uses_a_yaml_authored_choice(tmp_path: Path) -> None:
    written(
        tmp_path,
        "guide.md",
        DECLARED + '# Guide\n\n[¬ Later](worker.md "?phase").\n',
    )
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n"
        "  Review: {use: [{role.yaml: [option]}]}\n"
        "---\n# Worker\n\nRead [the page](page.md).\n",
    )
    written(
        tmp_path,
        "role.yaml",
        "option:\n  choice: {group: Phase, states: Review it.}\n"
        "  subst: {pairs: [{page.md: review.md}]}\n",
    )
    written(tmp_path, "page.md", DECLARED + "# Page\n\nOriginal content.\n")
    written(tmp_path, "review.md", DECLARED + "# Review\n\nReview content.\n")
    run = invoke("-o", "out", "guide.md", cwd=tmp_path)
    assert run.status == 0, run.stderr
    folder = tmp_path / "out" / "guide.bundles"
    [link] = re.findall(
        r"\[Later\]\([^\n]+\)", (folder / "guide.bundle.md").read_text()
    )
    assert ' "?phase"' in link
    later = invoke("--pick", "Review", link, cwd=folder)
    assert later.status == 0, later.stderr
    assert "Review content." in later.bundle
