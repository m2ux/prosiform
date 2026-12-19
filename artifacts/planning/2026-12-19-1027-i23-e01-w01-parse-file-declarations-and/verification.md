# Structured declaration verification

Revision 219da8507120eee4218879b68a9515965f2ff47d.

## T1. Declarations

The metadata suite passed all 233 cases. The declaration cases verified canonical paths, the physical source of each authored spelling, default document scope, named run scope, and parsing without opening declared files.

## T2. Located refusals

The same suite observed invalid shapes, malformed and ineligible paths, both sites of a repeated file, and run scope declared on the default preset.

## T3. Source checks

Ruff lint, Ruff format and strict mypy passed for metadata and its test module.

## Delivery

Full local make check on 219da8507120eee4218879b68a9515965f2ff47d passed 2,514 product tests, 1,689 harness tests, and the 1,004-fixture corpus. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/50460890544) passed on 091062736d9bc386e0dd56ccfdb4e32276726e27 after the CI repair entered the base. [PR #1033](https://github.com/m2ux/prosiform/pull/1033) merged as 000b5f737e49ba03406254fdf80d7a67c395d388.
