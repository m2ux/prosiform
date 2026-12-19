"""Render a document's selectable presets or one effective preset as JSON."""

import json
from collections.abc import Iterator

from prosiform.choice_groups import available
from prosiform.closure import Reference, identity, subst_identity, subst_reference
from prosiform.imports import Match
from prosiform.limits import OUTPUT_BYTES, Limits
from prosiform.metadata import (
    BRIEF,
    CHOICE,
    DATA_FILES,
    DATA_SCOPE,
    GROUP,
    LEVEL,
    LEVELS,
    STUB,
    SUBST_SCOPE,
    Conversion,
    Origin,
    Preset,
    Subst,
)


def render(conversion: Conversion, limits: Limits) -> str:
    """Return the complete UTF-8 listing bounded by the output budget."""
    listing = available(tuple((one, one.choice_group) for one in conversion.presets))
    output = json.dumps(listing, ensure_ascii=False) + "\n"
    limits.hold(OUTPUT_BYTES, len(output.encode()))
    return output


def fields(preset: Preset) -> Iterator[dict[str, object]]:
    """Effective values in preset field order with their declaration origins."""
    if group := preset.membership:
        yield {
            "field": GROUP,
            "value": {"name": group.group, "depth": group.depth},
            "origins": preset.origins(GROUP),
        }
    if preset.substs or preset.origins(SUBST_SCOPE):
        yield {
            "field": SUBST_SCOPE,
            "value": preset.subst_scope,
            "origins": preset.origins(SUBST_SCOPE),
        }
    for pair in preset.substs:
        yield {"field": "subst.pairs", "value": pair, "origins": pair.origins}
    if data := preset.data:
        yield {"field": DATA_SCOPE, "value": data.scope, "origins": data.scope_origins}
        for item in data.files:
            yield {"field": DATA_FILES, "value": item.path, "origins": item.origins}
    if preset.choice is not None:
        yield {
            "field": CHOICE,
            "value": {"group": preset.choice_group, "states": preset.choice},
            "origins": preset.origins(CHOICE),
        }
    for name, value in (
        (STUB, preset.stub),
        (BRIEF, preset.brief),
        (LEVEL, preset.level),
    ):
        if value is not None:
            yield {"field": name, "value": value, "origins": preset.origins(name)}
    for (key, model), origins in zip(preset.levels, preset.level_origins, strict=True):
        yield {"field": LEVELS, "key": key, "value": model, "origins": origins}


def project(value: object) -> dict[str, object]:
    """Project a match, declaration or pair as the encoder reaches it."""
    if isinstance(value, Match):
        selector = value.selector
        return {
            "declared": {"file": value.document, "preset": value.preset},
            "selector": {
                "text": selector.preset,
                "line": selector.location.line,
                "column": selector.location.column,
            },
            "target": value.target,
            "presets": [one.name for one in value.presets],
        }
    if isinstance(value, Origin):
        return {
            "file": value.document,
            "preset": value.preset,
            "line": value.location.line,
            "column": value.location.column,
        }
    if isinstance(value, Subst):
        return {
            "key": identity(Reference(value.original, *subst_identity(value))),
            "substitute": identity(subst_reference(value)),
        }
    raise TypeError(f"unexpected preset value {type(value)}")


def explain(document: str, preset: Preset, matches: list[Match], limits: Limits) -> str:
    """Bound the response during encoding, including repeated names and final LF."""
    result = {
        "document": document,
        "preset": preset.name,
        "matches": matches,
        "fields": list(fields(preset)),
    }
    encoder = json.JSONEncoder(ensure_ascii=False, default=project)
    size = 1
    chunks = []
    for chunk in encoder.iterencode(result):
        size += len(chunk.encode())
        limits.hold(OUTPUT_BYTES, size)
        chunks.append(chunk)
    return "".join(chunks) + "\n"
