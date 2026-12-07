"""Render a document's selectable presets as JSON."""

import json

from prosiform.choice_groups import available
from prosiform.limits import OUTPUT_BYTES, Limits
from prosiform.metadata import Conversion


def render(conversion: Conversion, limits: Limits) -> str:
    """Return the complete UTF-8 listing bounded by the output budget."""
    listing = available(tuple((one, one.choice_group) for one in conversion.presets))
    output = json.dumps(listing, ensure_ascii=False) + "\n"
    limits.hold(OUTPUT_BYTES, len(output.encode()))
    return output
