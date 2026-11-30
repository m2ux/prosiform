# Import Contract Coverage

Each point of the accepted [import specimen set](specimens/imports/README.md) and each import decision of this plan, mapped to the clause of [Preset imports](../2026-10-17-prosiform-v1/design.md#preset-imports) in the design contract that states it. The frozen baseline is pf 0.39.0, tagged `contract/v0.39.0` and `python/v0.39.0` at `a2c8d8482bd5fffc1c94e1a56831341d555ddc42`. The specimen set was written against pf 0.36.0, whose `subst` was a list; the [frozen controls](../2026-11-30-869-i20-e04-w00-pure-import-contract-and/controls/) restate it in the nested `subst: {scope, pairs}` form 0.39.0 reads, and [Departures From The Specimen Set](#departures-from-the-specimen-set) lists each difference. The [import matrix](import-matrix.md) names the fixture case carrying each outcome.

## Supported Fields

A preset an import names, the *target*, holds settings alone. The preset holding the `imports` entry, the *receiving preset*, keeps every role.

| Field | In a target | In a receiving preset | Clause |
| --- | --- | --- | --- |
| `levels` | Admitted; flattened into the receiving preset | Its own, flattened with what it imports | A pure target; Imports flatten into the receiving preset |
| `subst.pairs` | Admitted; each pair keeps its declaring document | Its own, flattened with what it imports | A pure target; Lexical origins |
| `subst.scope` | Impure: scope belongs to the receiver | Decides the scope of its own and its imported pairs | The receiver owns scope |
| `imports` | Admitted, recursively | The list it names | One identity, one resolution |
| `group` | Impure | Its layout role | A pure target |
| `choice` | Impure | Its alternative role | A pure target; Reach follows the receiver |
| `stub` | Impure | Its trial role | A pure target; The receiver owns scope |
| `brief` | Impure | Its brief role | A pure target |
| `level` | Impure | Its stage's level | A pure target |

## Target Selection

| Feature | Outcome | Clause |
| --- | --- | --- |
| `path` | Resolved from the declaring document's directory through the bounded, rooted, no-follow access every source takes; never redirected by a `subst` pair | An import names one preset |
| `preset` | One complete name, trimmed and compared without case, as a title tag's token is; never a list, comma set or pattern | An import names one preset |
| A name two declarations match, as `strict` and `Strict` | `E_INVALID_CONVERSION_METADATA`, each declaration as `related`; ordinary tag selection is unchanged | An import names one preset |
| A `default` the target declares | Can be named, and is held to purity as any preset is | An import names one preset |
| A `default` the target does not declare | `E_TARGET_NOT_FOUND`; no implicit default is synthesized | An import names one preset; Failures |
| What is selected | The named preset alone: no body, heading, other preset or `default` beneath it | The target's settings alone |
| Selection accounting | The named preset counts as selected and raises no `W_PRESET_UNUSED` | The target's settings alone |
| Budgets | The target counts toward `files`, `file-bytes` and `input-bytes` of each bundle whose presets read it | The target's settings alone |
| Source consistency | Captured, hashed and rechecked before publication; a change refuses the run with `E_SOURCE_CHANGED` | The target's settings alone |
| Ledger | A target read for its presets alone is a `sources` row with `use: "metadata"`; one a bundle also carries, the receiving document among them, has `use: "content"` | The target's settings alone; What the ledger records |

## Conflict Pairs

Every pair of declarations that can give one level or one key a value. *Flattened* is one receiving preset with its imports resolved.

| Pair | Equal values | Different values | Clause |
| --- | --- | --- | --- |
| Two imports of one receiving preset, one level | One value, both origins | `E_INVALID_USAGE`, exit 2, both origins | Equal values coalesce, unequal ones refuse |
| Two imports of one receiving preset, one key | One value, both origins | `E_INVALID_USAGE`, exit 2, both origins | Equal values coalesce, unequal ones refuse |
| An import and the receiving preset's own level or pair | One value, both origins | `E_INVALID_USAGE`, exit 2: the receiving preset does not override | Equal values coalesce, unequal ones refuse |
| A nested import and a direct one, at any depth | One value, both origins | `E_INVALID_USAGE`, exit 2 | Imports flatten into the receiving preset |
| One declaration reached along two chains | One origin, never a conflict | Not possible: one declaration | One identity, one resolution |
| One preset's own `pairs` naming a key twice | `E_INVALID_USAGE`, as today | `E_INVALID_USAGE`, as today | Selected presets union |
| Two spellings resolving to one key and one substitute | One value: comparison is by resolved identity | Different resolved substitutes refuse | Equal values coalesce, unequal ones refuse |
| An exact-section key and a whole-document key | Two keys; lookup takes the exact key first | Two keys; no conflict | The substitution mapping |
| A selected preset and `default`, each flattened | Selected layers over `default`, as today | Selected holds; no refusal | Equal values coalesce, unequal ones refuse; `default` always applies |
| Two selected presets of one tag list, each flattened | Same-layer union, both origins | `E_INVALID_USAGE`, exit 2, as today | Selected presets union |
| Two including references selecting presets that map one key apart | Union | `E_INVALID_USAGE`, exit 2, as today | One document under several selections |
| An imported writer-local pair and an entry run or stub pair | Distinct layers | Trial, then run configuration, then writer-local, as today | The substitution mapping; The receiver owns scope |
| Imported `levels` on a preset the entry does not put in force | Flattened; no published model | `E_INVALID_USAGE`, exit 2: flattening refuses before reach is weighed | Reach follows the receiver |

## Origins

| Setting | Origin written | Through an import | Clause |
| --- | --- | --- | --- |
| An imported pair's key | Resolved from the directory of the document declaring the pair | `declared` and `preset` name that declaration | Lexical origins |
| An imported pair's substitute | Resolved from the key document's directory | As for the key | Lexical origins |
| An imported level | The model as its declaration writes it | `declared` and `preset` name that declaration | Lexical origins |
| The importing presets | Each preset importing the declaration on a chain from the receiving preset | `imports`: `document` and `preset` | Lexical origins; Origins under Build ledger |
| Further equal declarations | Listed under `also` | Each with its own `imports` | Equal values coalesce, unequal ones refuse; Origins under Build ledger |

## Scope And Reach

| Receiving preset | Imported pairs serve at | Imported levels | Clause |
| --- | --- | --- | --- |
| `default` or an ordinary preset, no `scope` | `document`: the links the selected document or copy writes | Inert unless the entry puts the preset in force | The receiver owns scope; Reach follows the receiver |
| A selected named entry preset stating `scope: run` | `run`: the captured map, every bundle of the run | The run's level map | The receiver owns scope |
| A trial stub stating `scope: run` | `run`, trial layer, as `stand-in` pairs | The run's level map | The receiver owns scope |
| A trial stub stating no `scope` | Refused: `E_INVALID_CONVERSION_METADATA`, as any stub declaring substitution settings without run scope | Not reached | The receiver owns scope |
| A run-scoped preset activated off the entry, fresh or cached | Refused: `E_INVALID_USAGE`, exit 2; a stub `E_STUB_OFF_ENTRY`, exit 1 | Not reached | The receiver owns scope |
| A document-scoped preset off the entry | `document`, selected anywhere as any ordinary preset | Inert | The receiver owns scope |
| An alternative | Its own scope, counting toward its relevance | As the alternative's own | Reach follows the receiver |
| A dispatched target's presets | That bundle's links | Inert: the map is the entry's | Reach follows the receiver |
| A composed copy's or brief's presets | That copy's links | Inert | Reach follows the receiver |
| A deferred target's presets, plain deferral | Unresolved in this run; the later run resolves them | Unresolved | Reach follows the receiver |
| A deferred target's presets, deferral carrying `?` or `?group` | Resolved as metadata where request validation reads them, every import refusal applying | Flattened and validated, a conflict refusing; no model published in this run | Reach follows the receiver |

## Diagnostic Codes

No code is added but `E_IMPORT_CYCLE`, as the [scrutiny ruling](decisions.md#scrutiny-rulings-2026-11-27) set. Each failure publishes nothing.

| Defect | Code | Exit | Location | Related |
| --- | --- | --- | --- | --- |
| Malformed `imports` list or entry | `E_INVALID_CONVERSION_METADATA` | 1 | The entry | — |
| `preset` matching two declarations | `E_INVALID_CONVERSION_METADATA` | 1 | The entry | Each declaration |
| Absolute or drive `path` | `E_SOURCE_OUTSIDE_ROOT` | 1 | The entry | — |
| `path` naming no document, or one declaring no `prosiform` | `E_TARGET_NOT_FOUND` | 1 | The entry | — |
| `preset` the target does not declare, an undeclared `default` among them | `E_TARGET_NOT_FOUND` | 1 | The entry; the message lists the declared presets | — |
| Target reached through a symbolic link | `E_SOURCE_SYMLINK` | 1 | The entry | — |
| Target that cannot be read | `E_SOURCE_ACCESS` | 1 | The entry | — |
| Impure target | `E_INVALID_CONVERSION_METADATA` | 1 | The entry | The impure field |
| Import chain returning to an identity on it | `E_IMPORT_CYCLE` | 1 | The import the returned-to identity declares; `chain` names each document and preset from it | Each later import, the closing one last |
| Unequal values in one flattened preset | `E_INVALID_USAGE` | 2 | The first declaration in path and declaration order | The other |
| Target changed before publication | `E_SOURCE_CHANGED` | 1 | As for any source | — |
| Budget crossed by a target | `E_RESOURCE_LIMIT` | 1 | As for any source | — |
| Document-scoped imported pair no importer in the run names | `W_SUBST_UNUSED`, once | 0 | None; names its declaring document and preset | — |
| Run-scoped or stub imported pair no reference of the set used | `W_SUBST_UNUSED`, once | 0 | None; names its declaring document and preset | — |

## What Imports Never Carry

- **No body.** A target contributes no heading, paragraph, link or rule; no bundle carries its bytes.
- **No generic inheritance.** A preset name conveys nothing to an equally named preset of another document. A linked, composed or dispatched document holds none of its referrer's imports. There is no implicit default, wildcard or base preset.
- **No role.** Brief, capability declaration, layout, alternative and stub are the receiving preset's alone.
- **No scope.** An import neither widens its receiver's scope nor activates a run map off the entry.
- **No context channel.** Imports add no layer, precedence, ambient map or generated configuration file.

## Departures From The Specimen Set

| Specimen | Contract | Why |
| --- | --- | --- |
| `subst` written as a list | `subst: {pairs: [...]}` | pf 0.39.0 reads the nested form alone |
| `group`, `choice`, `stub`, `brief` and `level` make a target impure | So does a `subst` stating `scope` | The receiver owns scope, as the scoped-substitution design states |
| A receiving preset's scope unstated | Document scope, or the run scope its own `subst` states | Scope landed after the specimens were accepted |
| Ledger `build.version` `0.36.0` | The version the build reports | The specimen ledger stays the frozen record |
| An equal local and imported pair: `diagnostics-proposed.txt` names `worker.md` first, `shared/settings.md` under `also` | `shared/settings.md` first, `worker.md` under `also` | **Origins** under Build ledger orders equal declarations by path, then declaration order |
| `E_IMPORT_CYCLE` in `refusals/diagnostics.txt`: location `cycle-a.md:9:9`, related `cycle-b.md:5:9` | The same coordinates, stated as a rule: the returned-to identity's import as location, each later import as related | It matches `E_DISPATCH_CYCLE`'s placement |
| Imported pairs warn as unused where no importer names the key | That rule for document-scoped receivers; run-scoped and stub receivers warn where no reference of the set used the pair | A run pair serves documents that never import it |

## Frozen Controls

[controls/results.txt](../2026-11-30-869-i20-e04-w00-pure-import-contract-and/controls/results.txt) records each command, exit status, standard error and bundle hash under pf 0.39.0; [review.md](../2026-11-30-869-i20-e04-w00-pure-import-contract-and/review.md) states what they show.
