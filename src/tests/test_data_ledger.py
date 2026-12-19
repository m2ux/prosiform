"""Project structured occurrences and read both closed ledger versions."""

import json
from hashlib import sha256
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

from prosiform import cli
from prosiform.ledger import LEDGER_FILE, Illegible, read

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures"
SCHEMA = json.loads((FIXTURES / "ledger.schema.json").read_text())
PLAIN = "---\nprosiform: {}\n---\n"


def publish(
    root: Path, destination: str, monkeypatch: pytest.MonkeyPatch
) -> tuple[dict[str, Any], str, list[dict[str, Any]]]:
    """Check and publish the same build, then compare its exact ledger bytes."""
    monkeypatch.chdir(root)
    arguments = ["-d", "json", "--ledger", destination]
    checked, check_errors = StringIO(), StringIO()
    assert cli.main(["-c", *arguments], checked, check_errors) == cli.SUCCESS, (
        check_errors.getvalue()
    )
    assert not list(root.glob("*.bundles"))
    errors = StringIO()
    assert cli.main(arguments, StringIO(), errors) == cli.SUCCESS, errors.getvalue()
    [published] = root.glob(f"*.bundles/{LEDGER_FILE}")
    written = checked.getvalue()
    assert written.encode() == published.read_bytes()
    assert errors.getvalue() == check_errors.getvalue()
    result = read(written)
    Draft202012Validator(SCHEMA).validate(result)
    return (
        result,
        written,
        [json.loads(line) for line in errors.getvalue().splitlines()],
    )


def test_unused_data_declaration_keeps_schema_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [absent.yaml]}}\n---\n"
        "# Entry\n\nNo structured reference.\n"
    )
    recorded, _, errors = publish(tmp_path, "entry.md", monkeypatch)
    assert recorded["schema"] == 1
    assert [one["path"] for one in recorded["sources"]] == ["entry.md"]
    assert "data" not in recorded["bundles"][0]
    assert not errors


def test_child_only_selection_sets_the_run_version_and_source_use(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(PLAIN + "# Entry\n\n[⇉ Child](child.md).\n")
    (tmp_path / "child.md").write_text(
        "---\nprosiform:\n  default: {use: [{policy.yaml: [rules]}]}\n---\n"
        "# Child\n\n[File list](policy.yaml#/rules/data/files).\n"
    )
    raw = b"rules: {data: {files: [policy.yaml]}}\n"
    (tmp_path / "policy.yaml").write_bytes(raw)

    recorded, _, _ = publish(tmp_path, "entry.md", monkeypatch)
    assert recorded["schema"] == 2
    entry, child = recorded["bundles"]
    assert "data" not in entry
    [selection] = child["data"]
    assert selection["writer"] == "child.md"
    assert (
        selection["requested"]
        == selection["effective"]
        == {
            "path": "policy.yaml",
            "pointer": ["rules", "data", "files"],
        }
    )
    assert all(row["source"] != "policy.yaml" for row in child["content"])
    assert [row for row in recorded["sources"] if row["path"] == "policy.yaml"] == [
        {"path": "policy.yaml", "sha256": sha256(raw).hexdigest(), "use": "content"}
    ]


def test_decoded_keys_and_copy_callers_keep_each_occurrence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(
        PLAIN + "# Review\n\n[↳ First](writer.md#step) and [↳ Again](writer.md#step).\n"
    )
    (tmp_path / "writer.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n---\n"
        "# Writer\n\n## Step\n\n"
        "[Empty](policy.json#//no) and [↳ Slash](policy.json#/~1).\n"
    )
    (tmp_path / "policy.json").write_text('{"":{"no":null},"/":false}')

    recorded, written, _ = publish(tmp_path, "entry.md", monkeypatch)
    rows = recorded["bundles"][0]["data"]
    plain = [row for row in rows if row["placement"]["kind"] == "reusable"]
    inline = [row for row in rows if row["placement"]["kind"] == "inline"]
    assert len(plain) == len(inline) == 2
    assert all(row["requested"]["pointer"] == ["", "no"] for row in plain)
    assert all(row["effective"]["pointer"] == ["/"] for row in inline)
    assert all(row["writer"] == "writer.md" and row["line"] == 9 for row in rows)
    assert [(row["column"], row["placement"]["callers"]) for row in plain] == [
        (1, [{"source": "entry.md", "line": 6, "cell": 0, "position": index}])
        for index in (0, 1)
    ]
    assert [row["placement"]["callers"][0]["position"] for row in inline] == [0, 1]
    assert all(
        row["placement"]["callers"][1]
        == {"source": "writer.md", "line": 9, "cell": 0, "position": 1}
        for row in inline
    )
    assert 'pointer: ["", "no"]' in written
    assert 'pointer: ["/"]' in written


@pytest.mark.parametrize("ordinary_use", [False, True])
def test_ledger_collects_the_origins_that_actually_served_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, ordinary_use: bool
) -> None:
    (tmp_path / "entry.md").write_text(
        PLAIN + "# Entry\n\n"
        '[Overview](writer.md#other) and [↳ Selected](writer.md#content "profile").\n'
    )
    overview = "[Cap](logical.json#/cap)." if ordinary_use else "Read the overview."
    (tmp_path / "writer.md").write_text(
        "---\nprosiform:\n"
        "  default:\n    data: {files: [logical.json, actual.json]}\n"
        '    subst: {pairs: [{"logical.json#/cap": "actual.json#/cap"}]}\n'
        '  profile: {subst: {pairs: [{"logical.json#/cap": "actual.json#/cap"}]}}\n'
        "---\n# Writer\n\n"
        f"## Other\n\n{overview}\n\n"
        "## Content\n\nUse [cap](logical.json#/cap).\n"
    )
    (tmp_path / "actual.json").write_text('{"cap":true}')

    recorded, _, _ = publish(tmp_path, "entry.md", monkeypatch)
    [bundle] = recorded["bundles"]
    [summary] = bundle["substitutions"]
    presets = [summary["preset"], *(row["preset"] for row in summary.get("also", []))]
    observed = [
        row["substitution"]["declarations"][0]["preset"] for row in bundle["data"]
    ]
    expected = ["default", "profile"] if ordinary_use else ["profile"]
    assert presets == expected
    assert sorted(observed) == expected


def test_ledger_receipts_preserve_layer_scope_and_import_origin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  trial:\n"
        "    stub: Select trial policy.\n"
        "    data: {scope: run, files: [logical.json, trial.yaml, exception.yaml]}\n"
        "    subst: {scope: run, pairs: [{logical.json: trial.yaml}]}\n"
        "---\n# Entry\n\n[⇉ Child](child.md).\n"
    )
    (tmp_path / "child.md").write_text(
        "---\nprosiform:\n  default: {use: [{settings.yaml: [strict]}]}\n---\n"
        "# Child\n\n[Cap](logical.json#/cap) and [Count](logical.json#/count).\n"
    )
    (tmp_path / "settings.yaml").write_text(
        'strict:\n  subst: {pairs: [{"logical.json#/cap": "exception.yaml#/limit"}]}\n'
    )
    (tmp_path / "exception.yaml").write_text("limit: 4\n")
    (tmp_path / "trial.yaml").write_text("count: 8\n")

    result, _, diagnostics = publish(tmp_path, '[Run](entry.md "trial")', monkeypatch)
    assert {row["code"] for row in diagnostics} == {"W_SUBST_USED"}
    assert "logical.json" not in {row["path"] for row in result["sources"]}
    first, second = result["bundles"][1]["data"]
    assert first["requested"] == {"path": "logical.json", "pointer": ["cap"]}
    assert first["effective"] == {"path": "exception.yaml", "pointer": ["limit"]}
    exact, wide = first["substitution"], second["substitution"]
    assert (exact["owner"], exact["layer"], exact["scope"]) == (
        "child.md",
        "document",
        "document",
    )
    assert exact["key"] == first["requested"]
    assert exact["substitute"] == first["effective"]
    [origin] = exact["declarations"]
    assert (origin["declared"], origin["preset"], origin["line"]) == (
        "settings.yaml",
        "strict",
        2,
    )
    assert origin["imports"] == [{"document": "child.md", "preset": "default"}]
    assert (wide["owner"], wide["layer"], wide["scope"]) == ("entry.md", "trial", "run")
    assert wide["key"] == {"path": "logical.json"}
    assert wide["substitute"] == {"path": "trial.yaml"}
    assert second["effective"] == {"path": "trial.yaml", "pointer": ["count"]}
    assert [
        (row["declared"], row["preset"], row["line"]) for row in wide["declarations"]
    ] == [("entry.md", "trial", 6)]


@pytest.mark.parametrize(
    "change",
    ["legacy-tag", "no-data", "unknown", "extra", "empty-keys", "typed-key", "scope"],
)
def test_schema_and_reader_reject_mixed_and_open_data_shapes(change: str) -> None:
    fixture = FIXTURES / "structured-keys/a-substitution-records-both-paths"
    candidate = read((fixture / "expected/ledger.yaml").read_text())
    data = candidate["bundles"][0]["data"]
    if change == "legacy-tag":
        candidate["schema"] = 1
    elif change == "no-data":
        candidate["bundles"][0].pop("data")
    elif change == "unknown":
        candidate["schema"] = 3
    elif change == "extra":
        data[0]["placement"]["extra"] = True
    elif change == "empty-keys":
        data[0]["requested"]["pointer"] = []
    elif change == "typed-key":
        data[0]["effective"]["pointer"] = [1]
    else:
        data[0]["substitution"]["scope"] = "run"
    assert not Draft202012Validator(SCHEMA).is_valid(candidate)
    out = StringIO()
    YAML(typ="safe").dump(candidate, out)
    with pytest.raises(Illegible):
        read(out.getvalue())


@pytest.mark.parametrize("field", ["writer", "effective", "declared-key"])
def test_reader_checks_data_relationships(field: str) -> None:
    fixture = FIXTURES / "structured-keys/a-substitution-records-both-paths"
    text = (fixture / "expected/ledger.yaml").read_text()
    if field == "writer":
        changed = text.replace('writer: "entry.md"', 'writer: "gone.md"', 1)
    elif field == "effective":
        changed = text.replace(
            'path: "trial.yaml"\n          pointer:',
            'path: "other.yaml"\n          pointer:',
            1,
        )
    else:
        changed = text.replace(
            'key:\n            path: "original.json"',
            'key:\n            path: "different.json"',
            1,
        )
    assert changed != text
    with pytest.raises(Illegible):
        read(changed)


@pytest.mark.parametrize("placement", ["copy", "brief"])
def test_repeated_opening_titles_keep_each_caller(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, placement: str
) -> None:
    links = (
        "[↳ First](writer.md#section-flag) and [↳ Again](writer.md#section-flag)."
        if placement == "copy"
        else '[⇉ First](writer.md#job-one "profile") and '
        '[⇉ Again](writer.md#job-two "profile").'
    )
    (tmp_path / "entry.md").write_text(f"{PLAIN}# Entry\n\n{links}\n")
    heading = "## Section [Flag](policy.json#/flag)"
    authored = (
        "---\nprosiform:\n  default: {data: {files: [policy.json]}}\n"
        '  profile: {brief: "#section-flag"}\n---\n'
        f"# Writer\n\n{heading}\n\nRead [the flag](policy.json#/flag).\n\n"
        "## Job One\n\nFirst work.\n\n## Job Two\n\nSecond work.\n"
    )
    (tmp_path / "writer.md").write_text(authored)
    (tmp_path / "policy.json").write_text('{"flag":true}')

    ledger, _, _ = publish(tmp_path, "entry.md", monkeypatch)
    opening_line = authored.splitlines().index(heading) + 1
    rows = ledger["bundles"][0]["data"]
    titles = [row for row in rows if row["line"] == opening_line]
    assert len(rows) == 4
    assert [row["placement"] for row in titles] == [
        {
            "kind": "reusable",
            "callers": [{"source": "entry.md", "line": 6, "cell": 0, "position": at}],
        }
        for at in (0, 1)
    ]
    output = tmp_path / "entry.bundles"
    rendered = (output / "entry.bundle.md").read_text()
    assert rendered.count("[the flag](#flag)") == 2
    assert rendered.count("\ntrue\n") == 1
    assert cli.main(["--verify", output.name], StringIO(), StringIO()) == cli.SUCCESS


@pytest.mark.parametrize("scope", ["document", "run"])
def test_equal_pairs_from_selected_presets_retain_both_origins(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scope: str
) -> None:
    pair = (
        f"    subst: {{scope: {scope}, "
        'pairs: [{"logical.json#/cap": "actual.json#/cap"}]}\n'
    )
    (tmp_path / "entry.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [logical.json, actual.json]}}\n"
        f"  alpha:\n{pair}  beta:\n{pair}---\n"
        "# Entry\n\n[Cap](logical.json#/cap).\n"
    )
    (tmp_path / "actual.json").write_text('{"cap":true}')

    ledger, _, diagnostics = publish(
        tmp_path, '[Review](entry.md "alpha,beta")', monkeypatch
    )
    assert not diagnostics
    [bundle] = ledger["bundles"]
    assert bundle["selected"] == ["alpha", "beta"]
    [summary] = bundle["substitutions"]
    assert summary["scope"] == scope
    assert summary["preset"] == "alpha"
    assert summary["also"] == [{"declared": "entry.md", "preset": "beta"}]
    [contribution] = bundle["data"]
    selected = contribution["substitution"]
    assert selected["layer"] == ("document" if scope == "document" else "configuration")
    assert [
        (one["declared"], one["preset"], one["line"])
        for one in selected["declarations"]
    ] == [
        ("entry.md", "alpha", 5),
        ("entry.md", "beta", 7),
    ]


def test_copies_distinguish_one_serving_origin_from_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "entry.md").write_text(
        PLAIN + "# Entry\n\n"
        '[↳ Alpha](writer.md#work "alpha") and [↳ Both](writer.md#work "alpha,beta").\n'
    )
    pair = '    subst: {pairs: [{"logical.json#/cap": "actual.json#/cap"}]}\n'
    (tmp_path / "writer.md").write_text(
        "---\nprosiform:\n  default: {data: {files: [logical.json, actual.json]}}\n"
        f"  alpha:\n{pair}  beta:\n{pair}---\n"
        "# Writer\n\n## Work\n\n[Cap](logical.json#/cap).\n"
    )
    (tmp_path / "actual.json").write_text('{"cap":true}')

    ledger, _, diagnostics = publish(tmp_path, "entry.md", monkeypatch)
    assert not diagnostics
    [bundle] = ledger["bundles"]
    by_caller = {
        row["placement"]["callers"][0]["position"]: [
            origin["preset"] for origin in row["substitution"]["declarations"]
        ]
        for row in bundle["data"]
    }
    assert by_caller == {0: ["alpha"], 1: ["alpha", "beta"]}
    [summary] = bundle["substitutions"]
    assert summary["preset"] == "alpha"
    assert summary["also"] == [{"declared": "writer.md", "preset": "beta"}]
