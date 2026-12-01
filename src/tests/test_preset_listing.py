"""The human-readable layout of decoded declaration listings."""

from pathlib import Path

import pytest
from test_cli import invoke, written
from test_import_capture import tree

from prosiform.diagnostics import Location
from prosiform.listing import render
from prosiform.metadata import Conversion, Membership, Preset, Subst

HERE = Location("worker.md", 1, 1)


def test_listing_layout_keeps_each_role_and_its_declared_setting_lines() -> None:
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
    assert render("worker.md", settings) == (
        "worker.md\n\ndefault\n  brief  #contract\n  level  judgement\n\n"
        "component  one in force wherever the bundled content depends on it\n"
        "  Alpha  The component is alpha.\n"
        "         subst  document\n"
        "         component.md -> alpha.md\n"
        "  Beta   The component is beta.\n\n"
        "test  one in force wherever the bundled content depends on it\n"
        "  Small  The test is small.\n"
        "  Large  The test is large.\n\n"
        "presets  each selected by name, any number together\n"
        "  grouped  group  Checks -> 2\n"
        "           levels  retrieval -> reader\n"
        "           levels  judgement -> judge\n"
        "  empty\n\n"
        "stubs  selected by the run's entry title\n"
        "  recorded  Reads recorded data.\n"
        "            subst  run\n"
        "            service.md -> recorded.md\n"
    )


def test_the_unnamed_group_has_a_role_heading_and_no_invented_identifier() -> None:
    settings = Conversion(
        declared=True,
        presets=(Preset("A", choice="The work is A."),),
    )
    assert render("worker.md", settings) == (
        "worker.md\n\ndefault\n\n"
        "alternatives  one in force wherever the bundled content depends on it\n"
        "  A  The work is A.\n"
    )


def test_an_implicit_default_has_no_empty_role_sections() -> None:
    assert render("empty.md", Conversion(declared=True)) == "empty.md\n\ndefault\n"


def test_a_listing_names_each_import_and_the_settings_held_through_it(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n  default:\n    level: judgement\n"
        "    subst: {pairs: [{subject.md: shared/rules.md}]}\n"
        "    imports:\n"
        "      - {path: shared/settings.md, preset: strict}\n"
        "      - {path: shared/settings.md, preset: models}\n---\n# Worker\n",
    )
    before = sorted(path.name for path in tmp_path.iterdir())
    run = invoke("--presets", "worker.md", cwd=tmp_path)
    assert run.status == 0, run.stderr
    assert run.stderr == ""
    assert run.stdout == (
        "worker.md\n\ndefault\n"
        "  subst  document\n"
        "  subject.md -> shared/rules.md\n"
        "  level  judgement\n"
        "  import  shared/settings.md strict\n"
        "  import  shared/settings.md models\n"
        "  levels  judgement -> gpt-6.1-sol  shared/settings.md models\n"
        "  rules.md -> strict-rules.md  shared/settings.md strict\n"
    )
    assert sorted(path.name for path in tmp_path.iterdir()) == before


def test_a_listing_refuses_an_import_as_a_run_does(tmp_path: Path) -> None:
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n  default:\n    imports:\n"
        "      - {path: absent.md, preset: strict}\n---\n# Worker\n",
    )
    run = invoke("-d", "json", "--presets", "worker.md", cwd=tmp_path)
    assert run.status == 1
    assert run.stdout == ""
    [refusal] = run.diagnostics()
    assert refusal["code"] == "E_TARGET_NOT_FOUND"
    assert refusal["location"] == {"file": "worker.md", "line": 5, "column": 9}


def test_a_setting_stated_alike_locally_and_through_an_import_lists_each_declaration(
    tmp_path: Path,
) -> None:
    tree(tmp_path, "proposed")
    written(
        tmp_path,
        "worker.md",
        "---\nprosiform:\n  default:\n"
        "    subst: {pairs: [{shared/rules.md: strict-rules.md}]}\n"
        "    imports: [{path: shared/settings.md, preset: strict}]\n---\n# Worker\n",
    )
    run = invoke("--presets", "worker.md", cwd=tmp_path)
    assert run.status == 0, run.stderr
    assert run.stdout == (
        "worker.md\n\ndefault\n"
        "  subst  document\n"
        "  shared/rules.md -> strict-rules.md\n"
        "  import  shared/settings.md strict\n"
        "  rules.md -> strict-rules.md  shared/settings.md strict\n"
    )


@pytest.mark.parametrize("budget", ["file-bytes", "input-bytes"])
def test_a_listing_reads_each_import_target_by_its_frontmatter_alone(
    tmp_path: Path, budget: str
) -> None:
    """A budget below the target's whole size lists the importer as it lists
    the target: neither listing reads a body or counts one."""
    written(
        tmp_path,
        "settings.md",
        "---\nprosiform:\n  p:\n    subst: {pairs: [{rules.md: strict.md}]}\n---\n"
        "# Settings\n\n" + "x" * 500 + "\n",
    )
    written(
        tmp_path,
        "entry.md",
        "---\nprosiform:\n  default:\n"
        "    imports: [{path: settings.md, preset: p}]\n---\n# Entry\n",
    )
    limit = f"{budget}={(tmp_path / 'settings.md').stat().st_size - 1}"
    target = invoke("--budget", limit, "--presets", "settings.md", cwd=tmp_path)
    assert target.status == 0, target.stderr
    listed = invoke("--budget", limit, "--presets", "entry.md", cwd=tmp_path)
    assert listed.status == 0, listed.stderr
    assert listed.stdout == (
        "entry.md\n\ndefault\n"
        "  import  settings.md p\n"
        "  subst  document\n"
        "  rules.md -> strict.md  settings.md p\n"
    )
