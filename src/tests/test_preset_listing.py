"""The JSON projection of selectable preset declarations."""

import json
from io import BytesIO, StringIO, TextIOWrapper
from pathlib import Path

import pytest
from test_cli import invoke, written
from test_derived_output import invoke as command

from prosiform.cli import main
from prosiform.diagnostics import Location
from prosiform.limits import in_force
from prosiform.listing import render
from prosiform.metadata import Conversion, Membership, Preset, Subst

HERE = Location("worker.md", 1, 1)


def test_the_listing_carries_selectable_names_and_authored_descriptions() -> None:
    settings = Conversion(
        declared=True,
        presets=(
            Preset("default", brief="#contract", level="judgement"),
            Preset(
                "Alpha",
                choice="The component is alpha.",
                choice_group="Component",
                substs=(Subst("component.md", "alpha.md", HERE),),
            ),
            Preset("Small", choice="The test is small.", choice_group="test"),
            Preset("Beta", choice="The component is beta.", choice_group="component"),
            Preset("Large", choice="The test is large.", choice_group="test"),
            Preset(
                "grouped",
                membership=Membership("grouped", "Checks", 2, HERE, HERE),
                levels=(("retrieval", "reader"), ("judgement", "judge")),
            ),
            Preset("empty"),
            Preset(
                "recorded",
                stub="Reads recorded data.",
                subst_scope="run",
                substs=(Subst("service.md", "recorded.md", HERE),),
            ),
        ),
    )
    assert json.loads(render(settings, in_force({}))) == {
        "groups": [
            {
                "name": "component",
                "alternatives": [
                    {"name": "Alpha", "choice": "The component is alpha."},
                    {"name": "Beta", "choice": "The component is beta."},
                ],
            },
            {
                "name": "test",
                "alternatives": [
                    {"name": "Small", "choice": "The test is small."},
                    {"name": "Large", "choice": "The test is large."},
                ],
            },
        ],
        "presets": ["grouped", "empty"],
        "stubs": [{"name": "recorded", "stub": "Reads recorded data."}],
    }


def test_a_listing_refuses_an_import_as_a_run_does(tmp_path: Path) -> None:
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n  default:\n    use:\n"
        "      - {absent.yaml: [strict]}\n---\n# Worker\n",
    )
    run = invoke("-d", "json", "--presets", "worker.md", cwd=tmp_path)
    assert run.status == 1
    assert run.stdout == ""
    [refusal] = run.diagnostics()
    assert refusal["code"] == "E_TARGET_NOT_FOUND"
    assert refusal["location"] == {"file": "worker.md", "line": 5, "column": 9}


def test_listing_uses_effective_roles_and_counts_distinct_yaml_bytes(
    tmp_path: Path,
) -> None:
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n"
        "  Review: {use: [{settings.yaml: [option]}]}\n"
        "  Recorded: {use: [{settings.yaml: [trial]}]}\n"
        "  Check: {use: [{local.yaml: [ordinary]}]}\n"
        "---\n# Worker\n",
    )
    settings = (
        "option: {choice: {group: Phase, states: Review it.}}\n"
        "trial: {stub: Reads recorded data.}\n"
    )
    local = "ordinary: {}\n"
    written(tmp_path, "settings.yaml", settings)
    written(tmp_path, "local.yaml", local)
    size = len((settings + local).encode("utf-8"))
    listed = invoke(
        "--presets", "worker.md", "--budget", f"input-bytes={size}", cwd=tmp_path
    )
    assert listed.status == 0, listed.stderr
    assert json.loads(listed.stdout) == {
        "groups": [
            {
                "name": "phase",
                "alternatives": [{"name": "Review", "choice": "Review it."}],
            }
        ],
        "presets": ["Check"],
        "stubs": [{"name": "Recorded", "stub": "Reads recorded data."}],
    }
    crossed = invoke(
        "-d",
        "json",
        "--presets",
        "worker.md",
        "--budget",
        f"input-bytes={size - 1}",
        cwd=tmp_path,
    )
    assert crossed.status == 1
    assert crossed.stdout == ""
    [diagnostic] = crossed.diagnostics()
    assert diagnostic["code"] == "E_RESOURCE_LIMIT"
    assert diagnostic["source"] == "local.yaml"


def test_nested_wildcard_data_origins_fit_their_exact_listing_budget() -> None:
    root = Path(__file__).resolve().parents[2] / (
        "fixtures/structured-keys/imported-file-origins-exhaust-the-step-budget/source"
    )
    listed = invoke("--presets", "entry.md", "--budget", "import-steps=14", cwd=root)
    assert listed.status == 0, listed.stderr
    assert json.loads(listed.stdout) == {"presets": ["review"]}


def test_default_cannot_receive_run_data_from_an_import(tmp_path: Path) -> None:
    written(
        tmp_path,
        "entry.md",
        "---\nprosiform:\n  default: {use: [{settings.yaml: [remote]}]}\n---\n",
    )
    written(
        tmp_path,
        "settings.yaml",
        "remote: {data: {files: [policy.json], scope: run}}\n",
    )
    listed = invoke("-d", "json", "--presets", "entry.md", cwd=tmp_path)
    assert listed.status == 1
    assert listed.stdout == ""
    [diagnostic] = listed.diagnostics()
    assert diagnostic["code"] == "E_INVALID_CONVERSION_METADATA"
    assert "prosiform.default.data.scope" in diagnostic["message"]
    assert diagnostic["location"] == {"file": "entry.md", "line": 3, "column": 3}
    assert diagnostic["related"][0]["file"] == "settings.yaml"


@pytest.mark.parametrize("name", ["fast", "Fast", " fast ", "-fast", "default"])
def test_explanation_selects_one_exact_key_before_default_layering(
    tmp_path: Path, name: str
) -> None:
    written(
        tmp_path,
        "work.md",
        "---\nprosiform:\n"
        "  default: {brief: '#intro'}\n"
        "  fast: {level: retrieval}\n"
        "  Fast: {level: judgement}\n"
        "  ' fast ': {choice: Quick.}\n"
        "  -fast: {stub: Uses a recording.}\n"
        "  missing: {use: [{absent.yaml: [base]}]}\n"
        "---\n# Work\n[Absent](absent.md)\n",
    )
    run = command(tmp_path, f"--explain-preset={name}", "./work.md")
    assert run.status == 0, run.stderr
    result = json.loads(run.stdout)
    assert result["document"] == "work.md"
    assert result["preset"] == name
    assert result["matches"] == []
    [field] = result["fields"]
    assert (
        field["value"]
        == {
            "fast": "retrieval",
            "Fast": "judgement",
            " fast ": {"group": None, "states": "Quick."},
            "-fast": "Uses a recording.",
            "default": "#intro",
        }[name]
    )
    assert field["origins"][0]["preset"] == name
    assert list(tmp_path.iterdir()) == [tmp_path / "work.md"]


def test_explanation_projects_effective_values_and_coalesced_origins(
    tmp_path: Path,
) -> None:
    written(
        tmp_path,
        "work.md",
        "---\nprosiform:\n  review:\n"
        "    levels: {retrieval: reader, judgement: judge}\n"
        "    use: [{config/shared.yaml: [review]}]\n"
        "    level: judgement\n"
        "---\n",
    )
    written(
        tmp_path,
        "config/shared.yaml",
        "review:\n"
        "  level: judgement\n"
        "  levels: {judgement: judge, audit: auditor}\n"
        "  group: {Checks: 2}\n"
        "  choice: {group: Phase, states: Review it.}\n"
        "  subst: {pairs: [{'docs/a.md#old': 'b.md#new'}]}\n",
    )
    run = command(tmp_path, "--explain-preset", "review", "work.md")
    assert run.status == 0, run.stderr
    fields = json.loads(run.stdout)["fields"]
    assert [(row["field"], row.get("key"), row["value"]) for row in fields] == [
        ("group", None, {"name": "Checks", "depth": 2}),
        ("subst.scope", None, "document"),
        (
            "subst.pairs",
            None,
            {"key": "config/docs/a.md#old", "substitute": "config/docs/b.md#new"},
        ),
        ("choice", None, {"group": "phase", "states": "Review it."}),
        ("level", None, "judgement"),
        ("levels", "retrieval", "reader"),
        ("levels", "judgement", "judge"),
        ("levels", "audit", "auditor"),
    ]
    assert fields[1]["origins"] == []
    assert fields[2]["origins"] == [
        {"file": "config/shared.yaml", "preset": "review", "line": 6, "column": 19}
    ]
    for row in (fields[4], fields[6]):
        assert [origin["file"] for origin in row["origins"]] == [
            "config/shared.yaml",
            "work.md",
        ]


def test_explanation_visits_each_reached_selector_once(tmp_path: Path) -> None:
    written(
        tmp_path,
        "work.md",
        "---\nprosiform:\n  review: {use: [{policy.yaml: ['view-*', extra]}]}\n---\n",
    )
    written(
        tmp_path,
        "policy.yaml",
        "view-b: {use: [{policy.yaml: [common]}]}\n"
        "view-a: {use: [{policy.yaml: [common]}]}\n"
        "common: {use: [{policy.yaml: [leaf]}]}\n"
        "leaf: {subst: {scope: run, pairs: []}}\n"
        "extra: {}\n",
    )
    run = command(tmp_path, "--explain-preset", "review", "work.md")
    assert run.status == 0, run.stderr
    result = json.loads(run.stdout)
    assert [
        (row["declared"]["preset"], row["presets"]) for row in result["matches"]
    ] == [
        ("review", ["view-b", "view-a"]),
        ("view-b", ["common"]),
        ("common", ["leaf"]),
        ("view-a", ["common"]),
        ("review", ["extra"]),
    ]
    [scope] = result["fields"]
    assert scope["field"] == "subst.scope" and scope["value"] == "run"
    assert scope["origins"][0]["preset"] == "leaf"


@pytest.mark.parametrize(
    ("args", "code"),
    [
        (("FAST",), "E_TARGET_NOT_FOUND"),
        (("default",), "E_TARGET_NOT_FOUND"),
        (("missing",), "E_TARGET_NOT_FOUND"),
        (("bad",), "E_INVALID_USAGE"),
        (("conflict",), "E_INVALID_USAGE"),
        (("fast", "--budget", "files=1"), "E_RESOURCE_LIMIT"),
        (("fast", "--budget", "input-bytes=1"), "E_RESOURCE_LIMIT"),
        (("fast", "--budget", "import-steps=1"), "E_RESOURCE_LIMIT"),
    ],
)
def test_explanation_refusals_leave_stdout_empty(
    tmp_path: Path, args: tuple[str, ...], code: str
) -> None:
    written(
        tmp_path,
        "work.md",
        "---\nprosiform:\n"
        "  fast: {use: [{settings.yaml: [base]}]}\n"
        "  missing: {use: [{absent.yaml: [base]}]}\n"
        "  bad: {subst: {pairs: [{a.md: a.md}]}}\n"
        "  conflict: {level: judgement, use: [{settings.yaml: [base]}]}\n"
        "---\n",
    )
    written(tmp_path, "settings.yaml", "base: {level: retrieval}\n")
    run = command(tmp_path, "-d", "json", "--explain-preset", *args, "work.md")
    assert run.status == (2 if code == "E_INVALID_USAGE" else 1), run.stderr
    assert run.stdout == ""
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == code


@pytest.mark.parametrize(
    "args",
    [
        (),
        ("work.md#part",),
        ("[Work](work.md)",),
        ("work.md", "extra.md"),
        ("work.md", "--explain-preset", "fast"),
        ("work.md", "--presets", "work.md"),
        ("work.md", "--verify", "folder"),
        ("work.md", "--pick", "fast"),
        ("work.md", "-c"),
        ("work.md", "-o", "out"),
        ("work.md", "--ledger"),
        ("work.md", "--help"),
        ("work.md", "-v"),
        ("work.md", "-C"),
    ],
)
def test_explanation_rejects_incompatible_arguments_before_output(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    run = command(tmp_path, "-d", "json", "--explain-preset", "fast", *args)
    assert run.status == 2
    assert run.stdout == ""
    [diagnostic] = run.diagnostics()
    assert diagnostic["code"] == "E_INVALID_USAGE"


def test_explanation_bounds_the_complete_utf8_response(tmp_path: Path) -> None:
    written(tmp_path, "work.md", "---\nprosiform:\n  fast: {level: café}\n---\n")
    args = ("-d", "json", "--explain-preset", "fast", "work.md")
    whole = command(tmp_path, *args)
    assert whole.status == 0
    assert whole.stdout.endswith("}\n")
    size = len(whole.stdout.encode())
    assert command(tmp_path, *args, "--budget", f"output-bytes={size}") == whole
    refused = command(tmp_path, *args, "--budget", f"output-bytes={size - 1}")
    assert refused.status == 1 and refused.stdout == ""
    [diagnostic] = refused.diagnostics()
    assert diagnostic["code"] == "E_RESOURCE_LIMIT"


def test_explanation_checks_other_declarations_for_shape_only(tmp_path: Path) -> None:
    args = ("-d", "json", "--explain-preset", "wanted", "work.md")
    written(
        tmp_path,
        "work.md",
        "---\nprosiform:\n  default: {subst: {scope: run, pairs: []}}\n"
        "  wanted: {}\n---\n",
    )
    assert command(tmp_path, *args).status == 0
    for mode in (("--presets",), ("--explain-preset", "default")):
        refused = command(tmp_path, "-d", "json", *mode, "work.md")
        assert refused.status == 1 and refused.stdout == ""
        assert refused.diagnostics()[0]["code"] == "E_INVALID_CONVERSION_METADATA"

    written(tmp_path, "work.md", "---\nprosiform:\n  wanted: {}\n  other: []\n---\n")
    malformed = command(tmp_path, *args)
    assert malformed.status == 1 and malformed.stdout == ""
    assert malformed.diagnostics()[0]["code"] == "E_INVALID_CONVERSION_METADATA"


def test_explanation_writes_utf8_to_a_redirected_stream(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    written(tmp_path, "work.md", "---\nprosiform:\n  fast: {level: café}\n---\n")
    monkeypatch.chdir(tmp_path)
    with BytesIO() as raw, TextIOWrapper(raw, encoding="ascii", newline="\r\n") as out:
        err = StringIO()
        status = main(["--explain-preset", "fast", "work.md"], out, err)
        assert status == 0, err.getvalue()
        response = raw.getvalue().decode("utf-8")
    assert response.endswith("}\n")
    assert json.loads(response)["fields"][0]["value"] == "café"
