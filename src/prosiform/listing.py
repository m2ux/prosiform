"""Render a document's decoded preset declarations as a human-readable listing."""

from collections.abc import Iterator, Sequence

from prosiform.choice_groups import collect
from prosiform.closure import inside
from prosiform.limits import OUTPUT_BYTES, Limits, in_force
from prosiform.metadata import DEFAULT, Conversion, Origin, Preset


def own(origins: tuple[Origin, ...]) -> bool:
    """Whether the receiving preset states a setting itself.

    A setting recorded with no origin is the preset's own.
    """
    return not origins or any(not origin.imports for origin in origins)


def details(preset: Preset) -> list[str]:
    """The settings one preset declares, in metadata-field order, then its imports.

    Each import is listed by its target's path and preset, in declaration
    order, then each level and pair the preset holds through its imports
    alone, with the document and preset declaring it.
    """
    origins = dict(enumerate(preset.level_origins))
    levels = [
        (level, model, origins.get(at, ()))
        for at, (level, model) in enumerate(preset.levels)
    ]
    pairs = [pair for pair in preset.substs if own(pair.origins)]
    lines = []
    if preset.membership is not None:
        member = preset.membership
        lines.append(f"group  {member.group} -> {member.depth}")
    if preset.subst_location is not None or pairs:
        lines.append(f"subst  {preset.subst_scope}")
    lines.extend(f"{pair.original} -> {pair.substitute}" for pair in pairs)
    if preset.brief is not None:
        lines.append(f"brief  {preset.brief}")
    if preset.level is not None:
        lines.append(f"level  {preset.level}")
    lines.extend(
        f"levels  {level} -> {model}" for level, model, held in levels if own(held)
    )
    lines.extend(
        f"import  {inside(entry.location.file, entry.path).path} {entry.preset}"
        for entry in preset.imports
    )
    lines.extend(
        f"levels  {level} -> {model}  {held[0].document} {held[0].preset}"
        for level, model, held in levels
        if not own(held)
    )
    imported = [pair for pair in preset.substs if not own(pair.origins)]
    if imported and not (preset.subst_location is not None or pairs):
        lines.append(f"subst  {preset.subst_scope}")
    lines.extend(
        f"{pair.original} -> {pair.substitute}  "
        f"{pair.origins[0].document} {pair.origins[0].preset}"
        for pair in imported
    )
    return lines


def rows(presets: Sequence[Preset]) -> Iterator[tuple[str, int, str]]:
    """Names and settings as line prefixes, padding counts and suffixes."""
    width = max(len(preset.name) for preset in presets)
    for preset in presets:
        values = details(preset)
        statement = preset.choice if preset.choice is not None else preset.stub
        if statement is not None:
            values.insert(0, statement)
        first, *rest = values or [""]
        yield f"  {preset.name}", width - len(preset.name) + 2 if first else 0, first
        for value in rest:
            yield "", width + 4, value


def render(document: str, conversion: Conversion, limits: Limits | None = None) -> str:
    """List default, local groups, ordinary presets and stubs by declared role.

    `choice_groups.collect` owns group identity and declaration order.
    `limits.Limits.hold` bounds complete UTF-8 output before padding is
    allocated. No selection or source resolution is performed; each
    preset is listed as its imports flattened it.
    """
    limits = in_force({}) if limits is None else limits
    lines: list[str] = []
    counted = 0

    def line(prefix: str, padding: int = 0, suffix: str = "") -> None:
        nonlocal counted
        counted += len(prefix.encode()) + padding + len(suffix.encode()) + 1
        limits.hold(OUTPUT_BYTES, counted)
        lines.append(prefix + " " * padding + suffix)

    def section(heading: str, presets: Sequence[Preset]) -> None:
        line("")
        line(heading)
        for prefix, padding, suffix in rows(presets):
            line(prefix, padding, suffix)

    line(document)
    line("")
    line(DEFAULT)
    for setting in details(conversion.default):
        line("  ", suffix=setting)
    for group in collect((one, one.choice_group) for one in conversion.presets):
        name = "alternatives" if group.name is None else group.name
        section(
            f"{name}  one in force wherever the bundled content depends on it",
            group.alternatives,
        )
    ordinary = tuple(
        one
        for one in conversion.presets
        if one.name != DEFAULT and one.choice is None and one.stub is None
    )
    if ordinary:
        section("presets  each selected by name, any number together", ordinary)
    stubs = tuple(one for one in conversion.presets if one.stub is not None)
    if stubs:
        section("stubs  selected by the run's entry title", stubs)
    return "\n".join(lines) + "\n"
