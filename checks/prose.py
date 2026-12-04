#!/usr/bin/env python3
"""Assert the documentation keeps its countable writing limits.

The pages held are every document under `docs/` and the invocation guide,
`invocation.md`, found as `documents.documents` finds them, so a page added
later is held by being committed. A page present and untracked, which
`documents.unread` defines, is named as unread and fails nothing.

Each limit is stated by the function that applies it: `long_sentences`,
`long_paragraphs`, `long_definitions`, `stray_revisions` and `unreachable`.
`paragraphs` states what counts as prose, and `sentences` and `words` how a
paragraph is counted.

Naming pages on the command line holds those pages to the sentence and
paragraph limits alone, tracked or not, which is for reading one page while
writing it.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from documents import ROOT, documents, rows, strip_literal, unread
from markdown_it import MarkdownIt
from markdown_it.token import Token
from vocabulary import DESIGN_LINK, design_reference

DOCS = ROOT / "docs"
INDEX = DOCS / "README.md"
GLOSSARY = DOCS / "glossary.md"
GUIDE = ROOT / "invocation.md"
README = ROOT / "README.md"

SENTENCE_WORDS = 40
PARAGRAPH_WORDS = 120
DEFINITION_SENTENCES = 2
DEFINITION = "Definition"
TERM = "Term"

READER = MarkdownIt("commonmark").enable("table")
WORD = re.compile(r"\S*\w\S*")
SENTENCE_END = re.compile(r"(?<=[.?!])[\"')\]”’]*\s+")
STOP = re.compile(r"[.?!]")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
SPOKEN = frozenset({"text", "text_special", "code_inline"})
BREAKS = frozenset({"softbreak", "hardbreak"})
QUOTED = 8


@dataclass(frozen=True)
class Paragraph:
    """One paragraph of prose: the line it opens on and the words it states."""

    line: int
    text: str


def marked(inline: Token) -> list[Token]:
    """The inline tokens of one run, the empty text the parser leaves set aside."""
    return [
        child
        for child in inline.children or []
        if child.type != "text" or child.content
    ]


def is_caption(inline: Token) -> bool:
    """Whether one emphasis run spans the whole paragraph, as a caption's does."""
    children = marked(inline)
    if len(children) < 2 or children[0].type != "em_open":
        return False
    depth = 0
    for index, child in enumerate(children):
        if child.type == "em_open":
            depth += 1
        elif child.type == "em_close":
            depth -= 1
            if depth == 0:
                return index == len(children) - 1
    return False


def is_picture(inline: Token) -> bool:
    """Whether the paragraph holds images and nothing else."""
    children = marked(inline)
    return bool(children) and all(
        child.type == "image" or child.type in BREAKS for child in children
    )


def spoken(inline: Token) -> str:
    """One inline run as the words a reader reads.

    A link states its text and not its destination, and an image states
    nothing. A code span states its code as words, and a full stop, question
    mark or exclamation mark inside it ends no sentence.
    """
    parts: list[str] = []
    for child in inline.children or []:
        if child.type == "code_inline":
            parts.append(STOP.sub("·", child.content))
        elif child.type in SPOKEN:
            parts.append(child.content)
        elif child.type in BREAKS:
            parts.append(" ")
    return "".join(parts)


def paragraphs(text: str) -> list[Paragraph]:
    """Each paragraph of prose a page carries.

    A paragraph is one the Markdown parser finds, so a list item's paragraph
    is a paragraph of its own. A heading, a table cell and a code block,
    fenced or indented, are no paragraph. A caption and a paragraph of images
    alone are no prose.
    """
    tokens = READER.parse(text)
    found: list[Paragraph] = []
    for opener, inline in zip(tokens, tokens[1:], strict=False):
        if opener.type != "paragraph_open" or inline.type != "inline":
            continue
        if is_caption(inline) or is_picture(inline):
            continue
        line = inline.map[0] + 1 if inline.map else 0
        found.append(Paragraph(line, spoken(inline)))
    return found


def words(text: str) -> int:
    """The words of a text: each run without whitespace that holds a letter or digit."""
    return len(WORD.findall(text))


def sentences(text: str) -> list[str]:
    """The sentences of a paragraph.

    A sentence ends at a full stop, question mark or exclamation mark that
    whitespace follows, closing quotes and brackets between them aside.
    """
    return [part for part in SENTENCE_END.split(" ".join(text.split())) if words(part)]


def opening(text: str) -> str:
    """The first words of a text, enough to find it on its page."""
    found = text.split()
    return " ".join(found[:QUOTED]) + (" …" if len(found) > QUOTED else "")


def long_sentences(name: str, text: str) -> list[str]:
    """Each sentence of prose holding more than `SENTENCE_WORDS` words."""
    return [
        f"{name}:{paragraph.line} a sentence of {words(sentence)} words, over the "
        f"limit of {SENTENCE_WORDS}: {opening(sentence)}"
        for paragraph in paragraphs(text)
        for sentence in sentences(paragraph.text)
        if words(sentence) > SENTENCE_WORDS
    ]


def long_paragraphs(name: str, text: str) -> list[str]:
    """Each paragraph of prose holding more than `PARAGRAPH_WORDS` words."""
    return [
        f"{name}:{paragraph.line} a paragraph of {words(paragraph.text)} words, over "
        f"the limit of {PARAGRAPH_WORDS}: {opening(paragraph.text)}"
        for paragraph in paragraphs(text)
        if words(paragraph.text) > PARAGRAPH_WORDS
    ]


def definitions(text: str) -> list[tuple[str, str]]:
    """Each term a glossary defines beside its definition as a reader reads it.

    A definition is the `Definition` cell of a table row, so a link the row
    carries in another cell is no part of it.
    """
    found: list[tuple[str, str]] = []
    for record in rows(text, DEFINITION):
        inline = READER.parseInline(record.get(DEFINITION, ""))
        stated = spoken(inline[0]) if inline else ""
        found.append((record.get(TERM, "").replace("*", ""), stated))
    return found


def long_definitions(name: str, text: str) -> list[str]:
    """Each glossary definition holding more than `DEFINITION_SENTENCES` sentences."""
    return [
        f"{name}: {term} is defined in {len(sentences(stated))} sentences, over the "
        f"limit of {DEFINITION_SENTENCES}"
        for term, stated in definitions(text)
        if len(sentences(stated)) > DEFINITION_SENTENCES
    ]


def stray_revisions(name: str, text: str, pinned: str) -> list[str]:
    """Each link to the contract design naming a revision other than the pinned one.

    The pinned revision is the one the README's design link names, which
    `vocabulary.design_reference` reads, so every page links the design the
    vocabulary check reads.
    """
    return [
        f"{name}:{number} links the contract design at {match.group(1)}, and "
        f"README.md pins {pinned}"
        for number, line in enumerate(strip_literal(text).splitlines(), 1)
        for match in DESIGN_LINK.finditer(line)
        if match.group(1) != pinned
    ]


def linked(page: Path, pages: set[Path]) -> set[Path]:
    """The pages named by rendered Markdown links with relative paths."""
    found: set[Path] = set()
    targets = (
        str(child.attrGet("href") or "")
        for token in READER.parse(page.read_text(encoding="utf-8"))
        for child in token.children or ()
        if child.type == "link_open"
    )
    for reference in targets:
        path = reference.partition("#")[0].partition("?")[0]
        if not path or SCHEME.match(path):
            continue
        target = (page.parent / unquote(path)).resolve()
        if target in pages:
            found.add(target)
    return found


def unreachable(index: Path, pages: list[Path]) -> list[Path]:
    """Each page no chain of links from the index reaches.

    A chain runs through the pages given and through no other document, so a
    page linked only from outside them is unreachable.
    """
    known = {page.resolve() for page in pages}
    reached = {index.resolve()}
    waiting = [index.resolve()]
    while waiting:
        for target in linked(waiting.pop(), known) - reached:
            reached.add(target)
            waiting.append(target)
    return sorted(known - reached)


def held() -> list[Path]:
    """Every page the limits hold: each document under `docs/`, and the guide."""
    return [path for path in documents() if path.is_relative_to(DOCS) or path == GUIDE]


def shown(path: Path) -> str:
    """A path as a failure names it: from the repository root where it sits under it."""
    resolved = path.resolve()
    return (
        resolved.relative_to(ROOT).as_posix()
        if resolved.is_relative_to(ROOT)
        else str(path)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "pages",
        nargs="*",
        type=Path,
        help="hold these pages to the sentence and paragraph limits alone",
    )
    arguments = parser.parse_args()
    named = [page.resolve() for page in arguments.pages]
    pages = named or held()

    failures: list[str] = []
    counted = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")
        counted += len(paragraphs(text))
        failures += long_sentences(shown(page), text)
        failures += long_paragraphs(shown(page), text)

    skipped: list[Path] = []
    if not named:
        failures += long_definitions(
            shown(GLOSSARY), GLOSSARY.read_text(encoding="utf-8")
        )
        pinned = design_reference()[0]
        for page in [*pages, README]:
            failures += stray_revisions(
                shown(page), page.read_text(encoding="utf-8"), pinned
            )
        under_docs = [page for page in pages if page.is_relative_to(DOCS)]
        failures += [
            f"{shown(page)} — no chain of links from {shown(INDEX)} reaches it"
            for page in unreachable(INDEX, under_docs)
        ]
        skipped = [
            path for path in unread() if path.is_relative_to(DOCS) or path == GUIDE
        ]
        for path in skipped:
            print(f"unread {shown(path)} — present and untracked")

    for failure in failures:
        print(f"FAIL {failure}", file=sys.stderr)
    if failures:
        print(f"\nprose check: {len(failures)} fault(s)", file=sys.stderr)
        return 1
    print(
        f"prose check: {counted} paragraph(s) of prose across {len(pages)} page(s), "
        f"no sentence over {SENTENCE_WORDS} words and no paragraph over "
        f"{PARAGRAPH_WORDS}"
        + (
            ""
            if named
            else f"; every glossary definition holds at most {DEFINITION_SENTENCES} "
            f"sentences, every link to the contract design names one revision, and "
            f"every page under docs/ is reachable from {shown(INDEX)}"
        )
        + (f"; {len(skipped)} untracked page(s) unread" if skipped else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
