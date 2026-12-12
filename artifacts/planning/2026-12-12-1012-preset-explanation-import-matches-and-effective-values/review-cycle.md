# E02 review and fixes

[PR #1012](https://github.com/m2ux/prosiform/pull/1012) targets [the E01 merge](https://github.com/m2ux/prosiform/commit/d17e68a29ad7240a3a93787f2a650db41a164a04).

## Pass 1

The review traced argument routing, exact key selection, selector traversal, field origins and the output stream on [the initial integration head](https://github.com/m2ux/prosiform/commit/316f95ec3c1bd8fa24fc4ce952cba11aba5eff92).

A preset with level café returned exit 4 when stdout used ASCII. The renderer measured UTF-8 bytes and handed the response to a text stream that applied its own encoding and newline settings. A regression test reproduced the error with an ASCII stream configured for CRLF.

Both preset commands now use the existing UTF-8 stdout writer. The regression test checks the Unicode value and trailing line feed. [Fix](https://github.com/m2ux/prosiform/commit/848e054f8461ed5dcdc53af26638dd244b0b3787)

## Pass 2

Reviewed the complete integration diff and confirmed the publishing call on a fresh GitNexus index. The explanation produced identical bytes under ASCII and UTF-16 stdout settings. Listing returned the expected JSON shape and Unicode preset name under ASCII stdout. The focused tests passed, and the review found no remaining issues.

## Validation

- AC1. The nested wildcard fixture preserved ordered selector groups, effective values and the physical origin.
- AC2. The scope, refusal, budget and listing controls passed. Explanation and discovery wrote UTF-8 JSON.
- AC3. The documented command ran from its fixture and published no bundle.

Full repository checks passed with 2,481 product tests, 1,689 harness tests and 1,004 fixtures. The candidate also passed all 1,003 fixtures from the merged E01 corpus.
