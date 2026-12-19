# Structured reader verification

Revision 6ad276f76dbc6529041a4c5f1618a895036b81cd.

## T1. Typed values

The focused structured-reader suite passed all 56 cases. Exact numeric tokens survived strict JSON round trips. YAML and JSON agreed on booleans, Unicode strings, string keys, nulls and ordered collections.

## T2. Located refusals

The same suite observed duplicate key locations, unsupported YAML constructs, invalid JSON and Unicode, byte and nesting bounds, and rejection of oversized exponent notation.

## T3. Source checks

Ruff lint, Ruff format and strict mypy passed for the reader and its test module.

## T4. Architecture inventory

The harness detected that the new module needed an architecture inventory entry. Revision bb67239e6a31dac282131f3a3e42bfee8c142364 lists the reader. All 32 authoring tests and the prose check passed on that change.
