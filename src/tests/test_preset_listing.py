"""The JSON projection of selectable preset declarations."""

import json
from pathlib import Path

from test_cli import invoke, written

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
        "---\nprosiform:\n  default:\n    imports:\n"
        "      - {from: absent.yaml, presets: [strict]}\n---\n# Worker\n",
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
        "  Review: {imports: [{from: settings.yaml, presets: [option]}]}\n"
        "  Recorded: {imports: [{from: settings.yaml, presets: [trial]}]}\n"
        "  Check: {imports: [{from: local.yaml, presets: [ordinary]}]}\n"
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
