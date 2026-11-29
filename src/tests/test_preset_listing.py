"""The human-readable layout of decoded declaration listings."""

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
