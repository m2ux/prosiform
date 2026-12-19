# Structured declaration verification

Revision 219da8507120eee4218879b68a9515965f2ff47d.

## T1. Declarations

The metadata suite passed all 233 cases. The declaration cases verified canonical paths, the physical source of each authored spelling, default document scope, named run scope, and parsing without opening declared files.

## T2. Located refusals

The same suite observed invalid shapes, malformed and ineligible paths, both sites of a repeated file, and run scope declared on the default preset.

## T3. Source checks

Ruff lint, Ruff format and strict mypy passed for metadata and its test module.
