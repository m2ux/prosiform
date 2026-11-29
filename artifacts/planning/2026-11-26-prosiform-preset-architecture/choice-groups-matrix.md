# Choice Group And Named Selector Matrix

Status: admitted hand-written expectations after [specimen scrutiny](specimens/named-selectors/README.md). These rows are implementation obligations for E01, not test passes. The [contract](choice-groups-contract.md) owns the rules. Existing source/bundle bytes under frozen controls are preserved.

## Actual Controls

| Case | Source and evidence | Actual outcome |
| --- | --- | --- |
| B01 | [valid-two-bindings](specimens/valid-two-bindings/), frozen 0.36.0 | alpha plus ordinary small: exit 0; both routes selected. |
| B02 | [missing-component](specimens/missing-component/), frozen 0.36.0 | small alone: E_ALTERNATIVE_UNRESOLVED, exit 2. |
| B03 | [missing-test-axis](specimens/missing-test-axis/), frozen 0.36.0 | alpha alone: exit 0; test remains the alias. |
| B04 | [conflicting-components](specimens/conflicting-components/), frozen 0.36.0 | alpha and beta: E_ALTERNATIVE_UNRESOLVED, exit 2. |
| B05 | [conflicting-tests](specimens/conflicting-tests/), frozen 0.36.0 | small and large: E_INVALID_USAGE, exit 2. |
| B06 | [retained proposed-form diagnostics](specimens/choice-groups/proposed/diagnostics-0.36.0.txt), 0.36.0 | A choice mapping is metadata failure; four plain-string choices remain one exclusive set. |
| B07 | [named workflow](specimens/named-selectors/proposed/workflow.md), installed 0.37.0 check | E_INVALID_CONVERSION_METADATA, exit 1 at choice 4:13; no output published. |

Before the independent document review, all 44 source/bundle hash entries in [baseline.json](specimens/baseline.json) were verified in W00. The controls keep historical output naming. E01 retains current public filename identity: matched declaration spelling, sorted by Unicode code point and individually percent-encoded names joined by +. Group identifiers and raw diagnostic token order add no filename input.

## Public Two-Axis Selection

C rows use [choice-groups/proposed/direct.md](specimens/choice-groups/proposed/direct.md), which has component alpha/beta and test small/large, without the worker's dispatch-only level. N rows use [named workflow](specimens/named-selectors/proposed/workflow.md), whose harness codex/claude and profile fixture/production are synthetic axes. The entry defers that document; `#harness-only`, `#profile-only` and `#notes` select written partial-content cases. All expected bindings select just the matching route on each axis, with no unselected alternative source.

| Case | Entry title and picks | Expected result |
| --- | --- | --- |
| C01–C04 | alpha, small; alpha, large; beta, small; beta, large | Four distinct valid component/test pairs; each group has one member. |
| N01–N04 | codex, fixture; codex, production; claude, fixture; claude, production | Four valid pairs in [bindings.json](specimens/named-selectors/expected/bindings.json). |
| N05 | ?harness, ?profile; picks codex and fixture | Same effective selection as N01. |
| N06 | ?profile, ?harness; picks fixture and codex | Same bytes and output identity as N05. |
| N07 | ?; picks claude and production | Both unresolved relevant groups requested; same effective selection as N04. |
| N08 | codex, ?profile; pick production | Harness fixed; production answers only profile. |
| N09 | fixture, ?harness; pick claude | Profile fixed; claude answers only harness. |
| N10 | codex, ?; pick fixture | Bare request excludes fixed harness; same effective selection as N01. |
| N11 | ?HARNESS, ?profile, ?harness; picks CODEX and fixture | Complete case-insensitive matching; repeated request is one group. |
| N12 | ? plus ?profile; picks codex and fixture | Requests union by group; one pick each. |
| N13 | `#harness-only`, title codex | Profile irrelevant and requires no member. |
| N14 | `#profile-only`, title ?profile; pick fixture | Harness irrelevant and not requested. |
| N15 | `#notes`, no title | Both groups irrelevant; default alone bundles. |
| N16 | `#notes`, title codex | Explicit preset still selected; no profile choice required. |
| N17 | Extra ordinary additive preset selected beside a complete pair | Its local settings union; it supplies no exclusive choice. |
| N18 | Optional entry stub beside a complete pair | Existing run-wide stand-in scope and precedence; no stub supplies a missing local group member. |
| N19 | Plain-string choices alpha/beta, title ?; pick alpha | One unnamed local group under the same resolver. |
| N20 | Plain-string unnamed group plus named test group; ? with one pick each | Same independent count; no invented identifier for unnamed group. |
| N21 | Layout-only named group layout-axis with compact/expanded alternatives that differ only in their layout pair; entry title ?layout-axis with pick compact | Relevant for included document content, even with no routed links; compact controls layout. |
| N22 | The same layout-only group on a composed section writing no routed link | Layout places no copy; no group required; an explicit ?layout-axis request is irrelevant and refused. |
| N23 | Included section with no routed links and no alternative selected from that layout-only group | E_ALTERNATIVE_UNRESOLVED, exit 2; pick compact or expanded because layout changes its placement. |

## Requests And Refusals

Unless a row says source, it is a command-line link entry to the named workflow. Each refusal publishes nothing. N17–N23 and declaration/brief/scope rows are precisely stated source mutations for the product corpus; they are not written additional files or claimed executable fixtures.

| Case | Input or mutation | Expected diagnostic and remedy |
| --- | --- | --- |
| R01 | codex with no profile choice | E_ALTERNATIVE_UNRESOLVED, exit 2; list fixture/production and select one profile. |
| R02 | fixture with no harness choice | Same code/exit; list codex/claude and select one harness. |
| R03 | No title, whole document | Same code/exit; report both missing groups with one remedy each. |
| R04 | codex, claude, fixture | Same code/exit; select exactly one harness. |
| R05 | codex, fixture, production | Same code/exit; select exactly one profile. |
| R06 | ?harness, ?profile; pick codex only | Same code/exit; add one profile pick. |
| R07 | ?harness with no pick or profile selection | Same code/exit; report both harness needing its pick and profile needing an explicit choice, in group declaration order; named request supplies no bare request. |
| R08 | ?missing or ?har | E_INVALID_USAGE, exit 2; name a declared complete relevant group. |
| R09 | ?profile on `#harness-only` | E_INVALID_USAGE, exit 2; remove irrelevant profile request or select content it affects. |
| R10 | codex, ?harness, ?profile | E_INVALID_USAGE, exit 2; remove the contradictory harness request or its fixed alternative. |
| R11 | codex, fixture, ? | E_INVALID_USAGE, exit 2; remove bare request with nothing left open. |
| R12 | ? harness; ??harness; selector containing a control or operator mark | E_INVALID_USAGE, exit 2; correct each malformed token to one complete group request. |
| R13 | ?harness, ?profile; picks codex and claude | E_INVALID_USAGE, exit 2; one pick per group and a profile pick. |
| R14 | Same requests; picks codex twice | E_INVALID_USAGE, exit 2; discard duplicate and supply profile. |
| R15 | codex, ?profile; pick claude or codex | E_INVALID_USAGE, exit 2; harness is fixed; pick fixture or production. |
| R16 | ?profile on `#profile-only`; pick codex | E_INVALID_USAGE, exit 2; pick a member of requested profile only. |
| R17 | ?harness, ?profile; pick missing, an ordinary preset, or a stub | E_INVALID_USAGE, exit 2; give a declared alternative of an open group. |
| R18 | One --pick value `codex, fixture` | E_INVALID_USAGE, exit 2; use one occurrence per complete alternative. |
| R19 | --pick beside plain path or fixed title | E_INVALID_USAGE, exit 2; supply a requesting entry and one pick per open group. |
| R20 | Any R08–R12 defect in a permitted deferred source link | E_UNSUPPORTED_CONSTRUCT, exit 1; same group-specific correction at the source link. |
| R21 | Selector on ordinary link, immediate composition, or ⫽ member | E_UNSUPPORTED_CONSTRUCT, exit 1; use a permitted deferral or picking dispatch. |
| R22 | choice mapping missing group/states, extra field, wrong type, empty/multiline states | E_INVALID_CONVERSION_METADATA, exit 1; state exactly valid group and states or plain string. |
| R23 | Group blank, multiline, control-containing, or containing ? comma or operator mark | Same code/exit; write a valid local identifier. |
| R24 | choice in default; choice with stub; preset named ?, ?harness or whitespace-surrounded ?harness; a choice-bearing preset key containing a comma, including codex, ?harness | Same code/exit; put choice in a named non-stub preset with a nonreserved name. |
| R24a | Choice-bearing keys Codex and whitespace-surrounded CODEX, in one group or different groups | E_INVALID_CONVERSION_METADATA, exit 1; rename one to a distinct normalized alternative name. Ordinary preset-name grammar retains its admitted rules. |
| R25 | Group declarations Harness and whitespace-surrounded harness | One normalized local group; selecting two members fails cardinality. |
| R26 | Distinct test profile and test-profile groups | Complete names remain distinct; ?test-profile requests only the latter. |
| R26a | Declared group harness/profile, harness#x, harness:profile or a name containing a backslash; complete selector with that suffix | Valid literal name match, with no path lookup; the same undeclared complete name is an unknown-group refusal. |
| R27 | Two valid groups map one local key to different targets | E_INVALID_USAGE, exit 2; agree on one substitute per key. |
| R28 | Two valid groups state different layout pairs | E_INVALID_USAGE, exit 2; agree on one layout pair. |
| R29 | Fixed-group request plus invalid and missing picks in one entry | First selector defect in lexical order of trimmed Unicode-case-folded raw token, malformed tokens included, E_INVALID_USAGE; pick/cardinality phases are suppressed. |
| R30 | Valid requests, an invalid pick and missing picks | First invalid pick in command-line order, E_INVALID_USAGE; missing-group report waits until picks are valid. |
| R31 | Same-group multiplicity also creates a routing/layout conflict | Group cardinality runs before selected-preset union checks: E_ALTERNATIVE_UNRESOLVED. Valid independent group selections with incompatible settings retain E_INVALID_USAGE under R27/R28. |

## Publication And Scope

| Case | Source or request | Expected result |
| --- | --- | --- |
| P01 | ⇉ title codex, ?profile | Two profile children; both retain codex and all ordinary selected presets. |
| P02 | ⇉ title fixture, ?harness | Two harness children; both retain fixture. |
| P03 | ⇉ title codex, ? | Same children and identities as P01. |
| P04 | ⇉ title ?harness, ?profile, or bare ? | E_ALTERNATIVE_UNRESOLVED, exit 2; remedy for each open group; no Cartesian publication. |
| P05 | ⇉ title ?profile without fixed harness | E_ALTERNATIVE_UNRESOLVED, exit 2; name harness and leave only profile open. |
| P06 | ¬ or ¬↳ title ?harness, ?profile | Both requests survive publication and rebasing; later entry picks one each. |
| P07 | ¬ title codex, ?profile | Fixed codex and open profile both survive. |
| P08 | Deferring diagram tooltip ?HARNESS, ?profile | Same normalized requests as Markdown; authored request text retained. |
| P08a | Source deferral to #notes with bare ? | E_UNSUPPORTED_CONSTRUCT, exit 1 at publication; remove the exhausted request. |
| P08b | Dispatch to #harness-only with ?profile | E_UNSUPPORTED_CONSTRUCT, exit 1 before counting open groups; remove the irrelevant request. |
| P09 | Deferral carries entry stub names | Existing carry/exclusion rules apply; caller selector tokens are not carried run names and no inherited ordinary choice is introduced. |
| P10 | Two including links choose codex and claude in one document/group | Cardinality refusal in their shared carried selection. |
| P11 | Two composed copies choose different complete pairs | Independent copies resolve under their own presets. |
| P12 | Two dispatched selections choose different complete pairs | Distinct children; equivalent effective sets share one child. |
| P13 | Target links another document also declaring harness | Its outgoing title selects that document independently; local identifiers do not propagate. |
| P14 | Picking dispatch brief in default/ordinary preset, independent of profile, fixed harness retained | Valid brief and profile children; brief carries no selected profile member. |
| P15 | Brief routes a link through the open profile group | E_ALTERNATIVE_UNRESOLVED, exit 2; make brief independent of the open group. |
| P16 | Any alternative declares the brief | Same code/exit; declare brief in default or an ordinary preset. |
| P17 | Existing ordinary substitution and optional entry stub on routed paths | Existing local/run-wide scope, conflict and precedence rules hold. |
| P17a | Current caller stub redirects a target route; target is also deferred | Dispatch relevance uses the current entry map; deferral validates the published later-entry selection without the caller's stub pairs, carrying only the existing permitted names. |
| P18 | Group selection reordered, repeated or differently cased | Same effective named-preset set, content and automatic output name. |

## Verification Boundary

The W00 [delivery record](../2026-11-29-870-i20-e01-w00-named-pick-specimens-contract/README.md) holds completed check results and independent-review evidence, including all four expected bindings, declaration/selector coverage and the 44 verified frozen hash entries. This matrix defines future implementation cases; its rows are not implementation test passes. The document review is distinct from E01 W05's changed-pick observation or a native caller/child run. No private application source, data, settings, project links or feasibility result is a public requirement. Ledger/import implementation and the later scoped-substitution grammar remain outside E01 W00.
