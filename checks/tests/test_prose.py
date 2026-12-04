"""Assert the prose check counts what a reader reads and fails past each limit.

Each limit is held at its boundary: the largest count that passes beside the
smallest that fails. The readings are held to text they would be read
wrongly: a full stop inside a code span, a link's destination, a table, a
heading, a code block, a caption and a list whose items are paragraphs of
their own.
"""

from pathlib import Path

import prose
from documents import documents
from pytest import CaptureFixture, MonkeyPatch

PINNED = "1111111111111111111111111111111111111111"
OTHER = "2222222222222222222222222222222222222222"
DESIGN = "https://github.com/m2ux/prosiform/blob/{}/artifacts/planning/v1/design.md"


def worded(count: int) -> str:
    """A sentence of that many words."""
    return " ".join(["word"] * (count - 1) + ["end."])


def test_a_sentence_at_the_limit_passes() -> None:
    assert prose.long_sentences("page.md", worded(prose.SENTENCE_WORDS)) == []


def test_a_sentence_over_the_limit_fails_and_names_its_line() -> None:
    text = "# Title\n\nA short one.\n\n" + worded(prose.SENTENCE_WORDS + 1)
    [failure] = prose.long_sentences("page.md", text)
    assert failure.startswith("page.md:5 a sentence of 41 words")


def test_a_paragraph_at_the_limit_passes() -> None:
    text = " ".join([worded(30)] * 4)
    assert prose.words(text) == prose.PARAGRAPH_WORDS
    assert prose.long_paragraphs("page.md", text) == []


def test_a_paragraph_over_the_limit_fails_while_its_sentences_pass() -> None:
    text = " ".join([worded(30)] * 4 + ["More."])
    assert prose.long_sentences("page.md", text) == []
    [failure] = prose.long_paragraphs("page.md", text)
    assert failure.startswith("page.md:1 a paragraph of 121 words")


def test_a_list_item_is_a_paragraph_of_its_own() -> None:
    text = "\n".join(f"- {worded(30)}" for _ in range(5))
    assert len(prose.paragraphs(text)) == 5
    assert prose.long_paragraphs("page.md", text) == []


def test_a_stop_inside_a_code_span_ends_no_sentence() -> None:
    text = "Run `pf -o out. guide.md` and read the folder. Then stop."
    assert len(prose.sentences(prose.paragraphs(text)[0].text)) == 2


def test_a_link_states_its_text_and_not_its_destination() -> None:
    text = '[Two words](a/long/path/of.md "and a title of six words")'
    assert prose.words(prose.paragraphs(text)[0].text) == 2


def test_headings_tables_code_and_captions_are_no_prose() -> None:
    long = worded(prose.SENTENCE_WORDS + 1)
    text = (
        f"# {long}\n\n"
        f"| Cell |\n| --- |\n| {long} |\n\n"
        f"```text\n{long}\n```\n\n"
        f"    {long}\n\n"
        f"*{long}*\n\n"
        "![a picture of many words](images/run.svg)\n"
    )
    assert prose.paragraphs(text) == []


def test_emphasis_opening_a_paragraph_is_no_caption() -> None:
    text = "*Emphasis* opens this paragraph, and *more* ends it."
    assert len(prose.paragraphs(text)) == 1


GLOSSARY = """\
# Glossary

| Term | Definition | Stated in |
| --- | --- | --- |
| **bundle** | One validated document. A run produces it. | [Bundles](bundles.md) |
| **guide** | What `pf` prints. An agent reads it. It retells no rule. | [Run](run.md) |

## Terms deliberately not used

| Avoided | Why |
| --- | --- |
| **compile** | One. Two. Three. |
"""


def test_a_definition_of_two_sentences_passes_and_one_of_three_fails() -> None:
    [failure] = prose.long_definitions("glossary.md", GLOSSARY)
    assert failure == (
        "glossary.md: guide is defined in 3 sentences, over the limit of 2"
    )


def test_a_link_in_another_cell_is_no_part_of_a_definition() -> None:
    stated = dict(prose.definitions(GLOSSARY))
    assert stated["bundle"] == "One validated document. A run produces it."


def test_a_second_design_revision_fails_and_the_pinned_one_passes() -> None:
    text = (
        f"The [design]({DESIGN.format(PINNED)}#presets) states it.\n\n"
        f"The [design]({DESIGN.format(OTHER)}) states it too.\n"
    )
    [failure] = prose.stray_revisions("page.md", text, PINNED)
    assert failure == (
        f"page.md:3 links the contract design at {OTHER}, and README.md pins {PINNED}"
    )


def test_a_design_link_in_a_code_span_names_no_revision() -> None:
    text = f"The spelling `[design]({DESIGN.format(OTHER)})` is an example."
    assert prose.stray_revisions("page.md", text, PINNED) == []


def test_design_revision_is_checked_outside_the_docs_tree(
    tmp_path: Path, monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]
) -> None:
    [fixture_index] = tree(
        tmp_path, {"fixtures/README.md": f"[Design]({DESIGN.format(OTHER)})\n"}
    )
    monkeypatch.setattr("sys.argv", ["prose.py"])
    monkeypatch.setattr(prose, "ROOT", tmp_path)
    monkeypatch.setattr(prose, "documents", lambda: [fixture_index])
    monkeypatch.setattr(prose, "unread", lambda: [])
    monkeypatch.setattr(prose, "design_reference", lambda: (PINNED, "design.md"))

    assert prose.main() == 1
    assert f"fixtures/README.md:1 links the contract design at {OTHER}" in (
        capsys.readouterr().err
    )


def tree(root: Path, pages: dict[str, str]) -> list[Path]:
    """A tree of pages written under one root, each beside its text."""
    written: list[Path] = []
    for name, text in pages.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return written


def test_a_page_the_index_reaches_through_another_is_reachable(tmp_path: Path) -> None:
    pages = tree(
        tmp_path,
        {
            "README.md": (
                "Start at [one][start].\n\n[start]: writing/one.md#the-basics\n"
            ),
            "writing/one.md": "Then [two](../running/two.md).\n",
            "running/two.md": "Back to [the index](../README.md).\n",
        },
    )
    assert prose.unreachable(tmp_path / "README.md", pages) == []


def test_a_page_no_link_reaches_is_unreachable(tmp_path: Path) -> None:
    pages = tree(
        tmp_path,
        {
            "README.md": (
                "Start at [one](one.md), not at `[two](two.md)`.\n\n[unused]: two.md\n"
            ),
            "one.md": "A page linking nothing.\n",
            "two.md": "A page linking [one](one.md).\n",
        },
    )
    assert prose.unreachable(tmp_path / "README.md", pages) == [tmp_path / "two.md"]


def test_a_page_linked_only_from_outside_the_pages_is_unreachable(
    tmp_path: Path,
) -> None:
    pages = tree(tmp_path, {"docs/README.md": "Read the [guide](../guide.md).\n"})
    pages += tree(tmp_path, {"docs/one.md": "A page.\n"})
    tree(tmp_path, {"guide.md": "The guide links [one](docs/one.md).\n"})
    assert prose.unreachable(tmp_path / "docs/README.md", pages) == [
        tmp_path / "docs/one.md"
    ]


def test_the_held_pages_are_the_docs_tree_and_the_guide() -> None:
    held = prose.held(documents())
    assert prose.GUIDE in held
    assert prose.INDEX in held
    assert all(page == prose.GUIDE or page.is_relative_to(prose.DOCS) for page in held)
