"""Assert source-local reference interpretation: what the bundle writes where.

The corpus declares what a run publishes. These are the cases beneath
it: the extents a code span masks, the definition environment a source
declares, the uses that environment resolves, the inline form a
reference-style use is published as, the bytes a deferred link keeps,
the line each published entry answers to, the stretch of a table row
each cell is read from, and the refusal content the emission cannot
edit raises.
"""

from typing import Any

import pytest
from markdown_it.token import Token

from prosiform.profile import REFERENCES, parse
from prosiform.rewrite import (
    LINK,
    RESOURCE,
    Definition,
    Unrewritable,
    carried,
    cell,
    code_spans,
    definitions,
    destinations,
    rewritten,
    uses,
)
from prosiform.source import INLINE, lines


def read(text: str) -> tuple[Token, dict[str, Definition]]:
    """The first inline token one source carries, and the definitions it declares."""
    environment: dict[str, Any] = {}
    tokens = parse(text, env=environment)
    inline = next(token for token in tokens if token.type == INLINE)
    return inline, definitions(environment.get(REFERENCES, {}), lines(text))


def inline_of(text: str) -> Token:
    """The first inline token one source carries."""
    return next(token for token in parse(text) if token.type == INLINE)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("plain text", []),
        ("a `span` here", [(2, 8)]),
        ("a ``span with ` inside`` here", [(2, 24)]),
        ("one `a` two `b`", [(4, 7), (12, 15)]),
        ("an unclosed `run of text", []),
        (r"an escaped \`backtick\` pair", []),
    ],
)
def test_code_spans_are_the_extents_the_profile_reads(
    text: str, expected: list[tuple[int, int]]
) -> None:
    assert code_spans(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("[¬ rules](rules.md)", [((1, 8), (10, 18))]),
        ("[¬rules](rules.md)", [((1, 7), (9, 17))]),
        ("[rules](rules.md)", [((1, 6), (8, 16))]),
        ("`[¬ rules](rules.md)`", [((2, 9), (11, 19))]),
        ("![picture](plan.png)", [((2, 9), (11, 19))]),
        (r"\[¬ rules](rules.md)", []),
        ('[¬ rules](rules.md "A title")', [((1, 8), (10, 18))]),
        ("[¬ rules](<rules.md>)", [((1, 8), (10, 20))]),
        ("[¬ a](a.md) and [¬ b](b.md)", [((1, 4), (6, 10)), ((17, 20), (22, 26))]),
    ],
)
def test_an_inline_use_is_the_spans_the_text_carries(
    text: str, expected: list[tuple[tuple[int, int], tuple[int, int]]]
) -> None:
    assert [(one.label, one.target) for one in uses(text, {})] == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("[rules]: rules.md\n", {"RULES": ("rules.md", "", (0, 1))}),
        (
            '[rules]: rules.md "The Rules"\n',
            {"RULES": ("rules.md", '"The Rules"', (0, 1))},
        ),
        ("[a b]: <my doc.md>\n", {"A B": ("<my doc.md>", "", (0, 1))}),
        ("> [q]: q.md\n", {"Q": ("q.md", "", (0, 1))}),
        ("[rules]: rules.md", {"RULES": ("rules.md", "", (0, 1))}),
    ],
)
def test_a_definition_is_read_as_its_source_spelled_it(
    text: str, expected: dict[str, tuple[str, str, tuple[int, int]]]
) -> None:
    environment: dict[str, Any] = {}
    parse(text, env=environment)
    found = definitions(environment.get(REFERENCES, {}), lines(text))
    assert {
        label: (one.destination, one.title, one.lines) for label, one in found.items()
    } == expected


@pytest.mark.parametrize(
    ("text", "assigned", "expected"),
    [
        ("[rules](rules.md)", ["#rules"], "[rules](#rules)"),
        ("[¬ rules](../rules.md)", ["topic/rules.md"], "[rules](topic/rules.md)"),
        ("[¬ rules](rules.md#a)", [None], "[¬ rules](rules.md#a)"),
        (
            '[rules](rules.md "A title")',
            ["#rules"],
            '[rules](#rules "A title")',
        ),
        (
            "A `[draft](draft.md)` link beside [rules](rules.md).",
            ["#draft", "#rules"],
            "A `[draft](#draft)` link beside [rules](#rules).",
        ),
        (
            "[a](a.md) and [b](b.md)",
            ["#a", "#b"],
            "[a](#a) and [b](#b)",
        ),
        ("[rules](../rules.md)", [None], "[rules](../rules.md)"),
        ("[¬ rules](../rules.md)", [None], "[¬ rules](../rules.md)"),
        (
            "A picture ![of the [rules](rules.md) it names](plan.png).",
            ["#rules"],
            "A picture ![of the [rules](#rules) it names](plan.png).",
        ),
        (
            "![[¬ one](one.md)](a.png) and [two](two.md)",
            ["topic/one.md", "#two"],
            "![[one](topic/one.md)](a.png) and [two](#two)",
        ),
        ("nothing to rewrite", [], "nothing to rewrite"),
    ],
)
def test_a_bundled_link_is_written_to_its_destination(
    text: str, assigned: list[str | None], expected: str
) -> None:
    assert "".join(rewritten(lines(text), inline_of(text), assigned, {})) == expected


@pytest.mark.parametrize(
    ("body", "definition", "assigned", "expected"),
    [
        (
            "A [full][rules] use.",
            "[rules]: rules.md\n",
            [None],
            "A [full](rules.md) use.",
        ),
        (
            "A [rules][] use.",
            "[rules]: rules.md\n",
            [None],
            "A [rules](rules.md) use.",
        ),
        ("A [rules] use.", "[rules]: rules.md\n", [None], "A [rules](rules.md) use."),
        (
            "A [full][rules] use.",
            '[rules]: rules.md "The Rules"\n',
            [None],
            'A [full](rules.md "The Rules") use.',
        ),
        (
            "A [¬ full][rules] use.",
            '[rules]: rules.md "The Rules"\n',
            [None],
            'A [¬ full](rules.md "The Rules") use.',
        ),
        (
            "A ![diagram][plan] use.",
            "[plan]: pics/plan.png\n",
            [],
            "A ![diagram](pics/plan.png) use.",
        ),
        (
            "A [RULES][] use spelled another way.",
            "[rules]: rules.md\n",
            [None],
            "A [RULES](rules.md) use spelled another way.",
        ),
        (
            "A [literal] bracket.",
            "[other]: other.md\n",
            [],
            "A [literal] bracket.",
        ),
        (
            "A `[rules]` reference.",
            "[rules]: rules.md\n",
            ["#rules"],
            "A `[rules](#rules)` reference.",
        ),
        (
            "An escaped \\[rules] bracket.",
            "[rules]: rules.md\n",
            [],
            "An escaped \\[rules] bracket.",
        ),
        (
            "A [link ![diagram][plan] inside][rules] use.",
            "[rules]: rules.md\n[plan]: pics/plan.png\n",
            [None],
            "A [link ![diagram](pics/plan.png) inside](rules.md) use.",
        ),
    ],
)
def test_a_resolved_reference_style_use_is_published_inline(
    body: str, definition: str, assigned: list[str | None], expected: str
) -> None:
    inline, defined = read(f"{body}\n\n{definition}")
    assert "".join(rewritten(lines(body), inline, assigned, defined)) == expected


def test_a_definition_of_one_source_resolves_no_other_source_brackets() -> None:
    text = "A [runner] bracket."
    inline, defined = read(f"{text}\n")
    assert defined == {}
    assert "".join(rewritten(lines(text), inline, [], defined)) == text


def test_a_task_marker_a_definition_spells_is_no_use() -> None:
    text = "- [x] done\n\n[x]: page.md\n"
    environment: dict[str, Any] = {}
    tokens = parse(text, env=environment)
    defined = definitions(environment.get(REFERENCES, {}), lines(text))
    inline = next(token for token in tokens if token.type == INLINE)
    assert rewritten(["- [x] done\n"], inline, [], defined) == ["- [x] done\n"]


def test_a_link_the_emission_cannot_edit_is_refused() -> None:
    text = "[¬ rules](rules.md)"
    with pytest.raises(Unrewritable):
        rewritten(lines(text), inline_of("No link here."), ["#rules"], {})


def test_a_rewrite_reports_one_entry_for_each_line_it_was_given() -> None:
    text = "Require\n[the shared rules](rules.md) whole.\n"
    written = rewritten(lines(text), inline_of(text), ["#rules"], {})
    assert written == [
        "Require\n",
        "[the shared rules](#rules) whole.\n",
    ]


def test_a_definition_spelled_across_two_lines_is_published_as_authored() -> None:
    body = "A [full][rules] use.\n"
    definition = '[rules]:\n  rules.md\n  "The Rules,\nwritten out"\n'
    inline, defined = read(f"{body}\n{definition}")
    assert rewritten(lines(body), inline, [None], defined) == [
        'A [full](rules.md "The Rules,\nwritten out") use.\n'
    ]


def test_a_bundled_use_of_such_a_definition_takes_its_assigned_destination() -> None:
    body = "A [full][rules] use.\n"
    definition = '[rules]:\n  rules.md\n  "The Rules,\nwritten out"\n'
    inline, defined = read(f"{body}\n{definition}")
    assert rewritten(lines(body), inline, ["#rules"], defined) == [
        'A [full](#rules "The Rules,\nwritten out") use.\n'
    ]


def test_a_line_break_a_replacement_swallows_ends_the_entry_that_held_it() -> None:
    body = "A [full][\nrules] use.\n"
    definition = "[rules]: rules.md\n"
    inline, defined = read(f"{body}\n{definition}")
    written = rewritten(lines(body), inline, [None], defined)
    assert len(written) == 2
    assert "".join(written) == "A [full](rules.md) use.\n"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Require [rules](rules.md).", [("rules.md", "rules")]),
        ("Defer [¬ rules](rules.md).", [("rules.md", "¬ rules")]),
        ("A fragment [alpha](#alpha) of its own.", [("#alpha", "alpha")]),
        ("A link `[draft](draft.md)` in code.", [("draft.md", "draft")]),
        ("A picture ![of it](plan.png) names no link.", []),
        (
            "A picture ![of the [rules](rules.md) it names](plan.png).",
            [("rules.md", "rules")],
        ),
        (
            "![[¬ one](one.md)](a.png) and [two](two.md)",
            [("one.md", "¬ one"), ("two.md", "two")],
        ),
    ],
)
def test_the_parser_names_each_link_a_token_carries(
    text: str, expected: list[tuple[str, str]]
) -> None:
    assert destinations(inline_of(text)) == [
        (destination, opening, frozenset()) for destination, opening in expected
    ]


def test_link_destinations_carry_each_occurrences_requested_tags() -> None:
    assert destinations(
        inline_of('[A](task.md "Checks, draft") [B](task.md "other")')
    ) == [
        ("task.md", "A", frozenset({"checks", "draft"})),
        ("task.md", "B", frozenset({"other"})),
    ]


NESTINGS = [
    "A [link](a.md) alone.",
    "A picture ![of it](plan.png) alone.",
    "A [picture ![of it](plan.png) link](a.md).",
    "A picture ![of the [rules](a.md) it names](plan.png).",
    "A [picture ![of the [rules](a.md) it names](plan.png) link](b.md).",
    "A picture ![of ![another](inner.png) picture](plan.png).",
    "A picture ![of a [picture ![inner](inner.png) link](a.md)](plan.png).",
    "A [label [holding](a.md) a link](b.md).",
    "A link <https://example.com> alone.",
    "A mail <someone@example.com> alone.",
    "A [label holding <https://example.com> a link](b.md).",
    "A picture ![of <https://example.com> it names](plan.png).",
    "A [link](a.md) beside <https://example.com> alone.",
    "A [label ![picture ![inner](i.png)](plan.png) deep](a.md).",
    "A [label with `[a link](a.md)`](b.md).",
    "A `` command with `[a link](a.md)` and [another](b.md) ``.",
    "A `command [a link](a.md)\nand [another](b.md)`.",
]


@pytest.mark.parametrize("text", NESTINGS)
def test_the_emission_reads_the_uses_the_parser_reads(text: str) -> None:
    inline = inline_of(text)
    assert len(uses(text, {})) == carried(inline.children)


def test_a_link_inside_a_nested_image_is_the_link_it_is() -> None:
    text = "A [picture ![of the [rules](a.md) it names](plan.png) link](b.md)."
    assert [one.kind for one in uses(text, {})] == [LINK, RESOURCE, LINK]


def test_a_link_inside_a_nested_image_is_rewritten_with_the_link_that_carries_it() -> (
    None
):
    text = "A [picture ![of the [rules](a.md) it names](plan.png) link](b.md).\n"
    written = rewritten(lines(text), inline_of(text), ["#b", "#a"], {})
    assert written == [
        "A [picture ![of the [rules](#a) it names](plan.png) link](#b).\n"
    ]


def test_a_link_its_own_label_holds_leaves_that_label_the_text_it_is() -> None:
    text = "A [label [holding](a.md) a link](b.md).\n"
    written = rewritten(lines(text), inline_of(text), ["#a"], {})
    assert written == ["A [label [holding](#a) a link](b.md).\n"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("A link <https://example.com/profile> alone.", [(8, 35)]),
        ("A link <someone@example.com> alone.", [(8, 27)]),
        ("A link <mailto:someone@example.com> alone.", [(8, 34)]),
        (
            "A [link](a.md) and <https://example.com> and [b](b.md).",
            [(3, 7), (20, 39), (46, 47)],
        ),
    ],
)
def test_an_autolink_is_a_use_the_scan_reads(
    text: str, expected: list[tuple[int, int]]
) -> None:
    found = uses(text, {})
    assert [one.label for one in found] == expected
    assert all(one.kind == LINK for one in found)


@pytest.mark.parametrize(
    "text",
    [
        "A tag <div> alone.",
        "A tag </span> alone.",
        "A run <not an autolink> alone.",
        "A comparison a < b and c > d alone.",
        r"An escaped \<https://example.com> alone.",
        "A run <https://example.com with a space> alone.",
    ],
)
def test_a_bracketed_run_that_is_no_autolink_stays_the_text_it_is(text: str) -> None:
    assert uses(text, {}) == []


@pytest.mark.parametrize(
    "text",
    [
        "A link <https://example.com/profile> alone.\n",
        "A span `<https://example.com>` alone.\n",
        "A link <someone@example.com> alone.\n",
        "Two links <https://example.com> and <someone@example.com> alone.\n",
        "A [link](a.md) beside <https://example.com> alone.\n",
    ],
)
def test_an_autolink_reaches_the_bundle_as_the_source_wrote_it(text: str) -> None:
    inline = inline_of(text)
    assert len(uses(text, {})) == carried(inline.children)
    assigned: list[str | None] = [None for _ in destinations(inline)]
    assert rewritten(lines(text), inline, assigned, {}) == [text]


def test_a_link_whose_label_holds_an_autolink_is_the_link_it_is() -> None:
    text = "A [label holding <https://example.com> a link](b.md).\n"
    written = rewritten(lines(text), inline_of(text), ["#b", None], {})
    assert written == ["A [label holding <https://example.com> a link](#b).\n"]


@pytest.mark.parametrize(
    ("row", "column", "expected"),
    [
        ("| a | b |\n", 0, (1, 4)),
        ("| a | b |\n", 1, (5, 8)),
        ("a | b\n", 1, (3, 5)),
        (r"| a \| b | c |" "\n", 0, (1, 9)),
        ("> | a | b |\n", 1, (7, 10)),
        ("| a |\n", 1, (5, 5)),
    ],
)
def test_a_table_cell_is_the_stretch_of_its_row_the_profile_splits(
    row: str, column: int, expected: tuple[int, int]
) -> None:
    assert cell(row, column) == expected


def test_links_in_two_cells_of_one_row_are_each_rewritten_in_their_own_cell() -> None:
    text = "| x | y |\n| --- | --- |\n| [a](a.md) | [b](b.md) |\n"
    cells = [
        token
        for token in parse(text)
        if token.type == INLINE and token.map is not None and token.map[0] == 2
    ]
    row = lines(text)[2:3]
    for inline, assigned in zip(cells, ["#a", "#b"], strict=True):
        row = rewritten(row, inline, [assigned], {})
    assert row == ["| [a](#a) | [b](#b) |\n"]


def compacted(text: str, assigned: list[str | None]) -> list[str]:
    """One command block's lines, as the bundle publishes them."""
    return rewritten(lines(text), inline_of(text), assigned, {})


def test_a_command_block_is_published_as_its_content() -> None:
    text = (
        "<big><pre>\n"
        'cd "[**&lt;dir&gt;**](a.md#dir "○")" && &#92;\n'
        "  run [**&lt;entry&gt;**](#entry)\n"
        "</pre></big>\n"
    )
    written = compacted(text, ["#dir", None])
    assert len(written) == 4
    assert "".join(written) == (
        'cd "[<dir>](#dir "○")" && \\\n  run [<entry>](#entry)\n'
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<big><pre>pf &lt;x&gt;</pre></big>\n", "pf <x>\n"),
        ("> <big><pre>\n> pf &amp; run\n> </pre></big>\n", "> pf & run\n"),
        ("- <big><pre>\n  pf &#x41;\n  </pre></big>\n", "- pf A\n"),
        (
            "<big><pre>\npf `&lt;x&gt;` \\&lt;y&gt; &bogus;\n</pre></big>\n",
            "pf `&lt;x&gt;` \\&lt;y> &bogus;\n",
        ),
    ],
)
def test_a_command_block_decodes_the_references_the_parser_decodes(
    text: str, expected: str
) -> None:
    assert "".join(compacted(text, [])) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "<big><pre>\necho hi &#92;\n  &gt; out.txt\n</pre></big>\n",
            "echo hi \\\n  \\> out.txt\n",
        ),
        ("<big><pre># note\necho hi</pre></big>\n", "\\# note\necho hi\n"),
        ("<big><pre>\n&#35; note\necho hi\n</pre></big>\n", "\\# note\necho hi\n"),
        ("<big><pre>\necho hi\n&#49;. one\n</pre></big>\n", "echo hi\n1\\. one\n"),
        ("<big><pre>\necho hi\n&#45;&#45;&#45;\n</pre></big>\n", "echo hi\n\\---\n"),
        (
            "> <big><pre>\n> echo &#92;\n> &gt; out\n> </pre></big>\n",
            "> echo \\\n> \\> out\n",
        ),
        ("<big><pre>\necho hi\n2. two\n</pre></big>\n", "echo hi\n2. two\n"),
    ],
)
def test_a_command_block_line_stays_its_paragraphs_text(
    text: str, expected: str
) -> None:
    assert "".join(compacted(text, [])) == expected


@pytest.mark.parametrize(
    "text",
    [
        "<big><pre>\na | b\n&#45;&#45; | &#45;&#45;\n</pre></big>\n",
        "<big><pre>\n&#32;&#32;&#32;&#32;code\necho\n</pre></big>\n",
    ],
)
def test_a_command_block_compacted_to_more_than_its_paragraph_is_refused(
    text: str,
) -> None:
    with pytest.raises(Unrewritable):
        compacted(text, [])


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<big><pre>\n2. two\necho\n</pre></big>\n", "2\\. two\necho\n"),
        ("<big><pre>\necho\n2. </pre></big>\n", "echo\n2. \n"),
        ("- <big><pre>\n  2. two\n  </pre></big>\n", "- 2\\. two\n"),
    ],
)
def test_a_list_marker_on_a_later_command_block_line_is_its_text(
    text: str, expected: str
) -> None:
    assert "".join(compacted(text, [])) == expected


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("**&lt;x&gt;**", "<x>"),
        ("*x*", "*x*"),
        ("**a** and **b**", "**a** and **b**"),
        ("**a** b", "**a** b"),
        ("__x__", "__x__"),
    ],
)
def test_a_command_block_unwraps_only_strong_text_enclosing_a_whole_label(
    label: str, expected: str
) -> None:
    text = f'<big><pre>\npf [{label}](a.md "&quot;t&quot;")\n</pre></big>\n'
    assert "".join(compacted(text, [None])) == (
        f'pf [{expected}](a.md "&quot;t&quot;")\n'
    )


def test_references_and_emphasis_outside_a_command_block_are_written_as_authored() -> (
    None
):
    text = "Run [**&lt;dir&gt;**](a.md) &#92; **bold** &amp; on.\n"
    assert rewritten(lines(text), inline_of(text), ["#dir"], {}) == [
        "Run [**&lt;dir&gt;**](#dir) &#92; **bold** &amp; on.\n"
    ]
