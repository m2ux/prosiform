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

## Delivery

Full local make check on bb67239e6a31dac282131f3a3e42bfee8c142364 passed 2,537 product tests, 1,689 harness tests, and the 1,004-fixture corpus. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50460889668) passed on 35d9fc5aad823a54a85baad98ee74333259e8c90 after the CI repair entered the base. [PR #1032](https://github.com/m2ux/prosiform/pull/1032) merged as 024234773e89ba02f0e8ff82de8c83de75fefa06.
