# I23 structured selection acceptance

E04 W02 verified the installed candidate against the [native acceptance protocol](replay.md). The candidate bundled the pinned Work Package route and schema enum, produced a verifiable ledger and preserved the last good output in each failure control. The pinned authoring runner accepted the ordinary ledger and refused the structured ledger on its schema gate.

## Candidate

| Evidence | Value |
| --- | --- |
| E04 candidate | [4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2](https://github.com/m2ux/prosiform/commit/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2) on i23/e04/main |
| Integration target at review | [54965d2cd4f915e2e15d9b2974550e31e27f3fc0](https://github.com/m2ux/prosiform/commit/54965d2cd4f915e2e15d9b2974550e31e27f3fc0) on i23/main |
| Reviewed tree | 37f600ae74a1f4de9e34682d6626edcfbcf7a3dc, identical to the [W01 PR](https://github.com/m2ux/prosiform/pull/1046) head tree |
| Wheel | prosiform-0.47.0-py3-none-any.whl |
| Wheel SHA-256 | 87a837228236b790e6d786cd13cfefd08a8aec7719d5c75cd7cae4fdd572693a |
| Installed executable | /tmp/prosiform-i23-e04-w02-venv/bin/pf |
| Version report | pf 0.47.0 (prosiform-markdown) |
| Toolchain | uv 0.13.4, CPython 3.13.16 |

The candidate wheel uses the source-declared version. Release numbering follows the prior-corpus result below.

## Pinned Work Package replay

| Staged source | SHA-256 |
| --- | --- |
| [workflow.yaml](https://github.com/m2ux/workflow-server/blob/fcce61e41dab4c9be7a29308351fe0d85eb6ba00/corpus/work-package/workflow.yaml) | c73e679d349e8cdfebead777bb68a6109fb86548b78bf3f6b92375cc2d53559f |
| [workflow.schema.json](https://github.com/m2ux/workflow-server/blob/2899b127185ba254d8f93350f35452bdfca18991/schemas/workflow.schema.json) | 277064be1dbb34decbb3da8c3c390dd2d60a4d4516ce3bf696c2773a0f324244 |
| entry.md from the [replay](replay.md#inputs) | 5d6cf117579f451c972d01dab44fffe935597370f7c25ceea8324f01204c68bb |

The run used the raw pinned inputs. The expected mapping and list were held outside the entry and compared to parsed fenced JSON. The bundle emitted exactly two literals.

~~~json
{"needs-comprehension":"codebase-comprehension","needs-plan-revision":"plan-prepare","needs-further-discussion":"assumptions-review","review-mode":"lean-coding-audit","assumptions-approved":["contract-tests","implement"]}
~~~

~~~json
["string","number","boolean","array","object"]
~~~

The five route entries appear beneath their inline caller. The two enum links share one literal destination. The ledger records all three occurrences separately on source lines 9, 10 and 11. Each records the authored and effective file and pointer, and the source table matches the three staged byte digests.

Both the normal and check-mode runs returned 0 without a portability or unused-pair warning. Check-mode stdout matched the published schema 2 ledger byte for byte. Verification returned 0. Changing an unselected schema key, the selected enum or the published bundle each made verification return 1 and name the altered path. Verification returned 0 after the original bytes were restored.

## Failure and substitution controls

Each mutation returned the stated status in normal and check mode. The names and bytes of the existing bundle, ledger and ledger digest remained identical.

| Mutation | Exit and diagnostic | Reported location |
| --- | --- | --- |
| Remove the enum | 1, E_TARGET_NOT_FOUND with the written schema pointer | entry.md:9:1 |
| Misspell the declared schema filename | 1, E_TARGET_NOT_FOUND with the misspelled reference | entry.md:9:1 |
| Leave the schema outside selected declarations | 2, E_INVALID_USAGE with the written schema pointer | entry.md:9:1 |
| Add a link to absent.md | 1, E_TARGET_NOT_FOUND | entry.md:13:1 |
| Add a link to the absent section of entry.md | 1, E_TARGET_NOT_FOUND | entry.md:13:1 |
| Remove the enum with each link in its own paragraph | 1, E_TARGET_NOT_FOUND with the written schema pointer | entry.md:11:1 |

In the pinned entry, the three adjacent links share one paragraph. The failure diagnostic gives its opening coordinate and the exact failing reference. The separate-paragraph control places the reported coordinate on the enum link's own physical line. The successful schema 2 ledger retains each occurrence's coordinate independently.

| Control | Observed result |
| --- | --- |
| Data preset-only target | The review preset resolved the missing key and the absent declared file to the number 7. The ledger captured the entry and exceptions.yaml and recorded the written policy pointer and effective exception pointer. Both modes agreed. Without the preset, both returned 1 at the link and preserved the prior output. |
| Broken exact override | With the original cap and the file swap available, removing the exception key returned 1 in both modes and identified the written and effective references. The previous output survived both runs. |
| Markdown file swap | The selected preset resolved absent current.md through review.md#checks. Both modes succeeded and their ledgers matched. Without the preset, both returned 1 at the authored link. |
| Markdown exact fragment | The selected preset resolved rules.md#missing through review.md#checks. Both modes succeeded and their ledgers matched. Without the preset, both returned 1 at the authored link. |
| Run-scoped child choice | The open choice returned 5 with I_CHOICE_REQUIRED. The review pick supplied the child's missing source through the run-scoped file swap, rendered the number 4 and verified the bundle. The original pick returned 1 at the child link in both modes. |
| Independent policy specimen | The exact cap override supplied 7, the file swap supplied the shared list ["trial"] and the inline boolean true, and the bare policy link stayed as written. The ledger identified both applied pairs and all three contributions. Both modes emitted byte-identical ledgers and reported W_RESOURCE_PORTABILITY for the bare link. Neither mode reported W_SUBST_UNUSED. |
| Resources | An existing non-declaring Markdown file and its fragment, an image, a bare data link and a remote address all kept their literal destinations in a schema 1 run. The bundle verified and the ledger recorded only the entry as a captured source. |

## Corpus comparison

Both corpus runs used the executable named under [Candidate](#candidate). The current make check returned 0. It passed 2,712 product tests, 1,758 harness tests and all 1,054 current corpus fixtures. The link check resolved every reference across 508 documents.

The [unmodified contract/v0.47.0 corpus](https://github.com/m2ux/prosiform/tree/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures) reported 999 passes and five failures out of 1,004 fixtures. Its make command returned 2. Each difference is accounted for below.

| Prior fixture | Candidate behavior |
| --- | --- |
| [a-dispatched-bundle-probes-a-target-along-its-own-walk](https://github.com/m2ux/prosiform/blob/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures/dispatch/a-dispatched-bundle-probes-a-target-along-its-own-walk/manifest.toml) | The child's effective walk through the absent nodir component reports E_TARGET_NOT_FOUND, returns 1 and writes neither bundle. The current corpus covers separate valid walks and the refusal of the missing component. |
| [a-link-naming-no-document-is-text](https://github.com/m2ux/prosiform/blob/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures/inclusion/a-link-naming-no-document-is-text/manifest.toml) | The missing Markdown file is a checked local target. It reports E_TARGET_NOT_FOUND, returns 1 and writes no bundle. |
| [a-definition-spelled-across-two-lines](https://github.com/m2ux/prosiform/blob/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures/reference/a-definition-spelled-across-two-lines/manifest.toml) | The two-line definition resolves to a missing relative Markdown file. It reports E_TARGET_NOT_FOUND, returns 1 and writes no bundle. The current positive case supplies the non-declaring relative file. |
| [a-ledger-this-build-cannot-read-is-refused](https://github.com/m2ux/prosiform/blob/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures/ledger/a-ledger-this-build-cannot-read-is-refused/manifest.toml) | The malformed ledger returns 1 with E_LEDGER_MISMATCH. Schema 2 is recognized and the diagnostic identifies the absent structured data contributions. The current corpus tests unsupported schema numbers and invalid schema 2 evidence. |
| [the-sibling-once-closure-reaches-it](https://github.com/m2ux/prosiform/blob/f3df36b63e9fa07f889291181790d5b1b5e2c481/fixtures/validation-scope/the-sibling-once-closure-reaches-it/manifest.toml) | The missing section reports E_TARGET_NOT_FOUND with exit 1. The recorded chain gives the intermediate guide.md#appendix between guide.md#procedure and guide.md#reading-list, as [6ee0dfd0e](https://github.com/m2ux/prosiform/commit/6ee0dfd0e) records in the current fixture. |

The [versioning policy](https://github.com/m2ux/prosiform/blob/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2/docs/maintaining/versioning.md#what-the-numbers-mean) treats a prior-corpus failure as a compatibility change. While the contract is below 1.0.0, that change advances the minor version component.

## Authoring runner compatibility

At verification, the live Prosiform Skills main branch resolved to [acbfc0dc11f21f310bb74e72526e8399229b7499](https://github.com/m2ux/prosiform-skills/commit/acbfc0dc11f21f310bb74e72526e8399229b7499). Its [verify_ledger reader](https://github.com/m2ux/prosiform-skills/blob/acbfc0dc11f21f310bb74e72526e8399229b7499/skills/prosiform-authoring/scripts/trial_run.py#L39-L75) accepted the candidate's genuine schema 1 ledger from the model-declaring shim. It rejected edits to either the original shim or the published bundle and identified the altered file. The same reader rejected the genuine schema 2 ledger with Unsupported compiler ledger schema. Prosiform verified both ledgers successfully. The schema 2 reader requirement for structured trials belongs to the [Work Package migration initiative](https://github.com/m2ux/prosiform-skills/issues/12).

The installed candidate wheel generated both ledgers below. Check-mode ledger bytes matched both publications.

| Publication | Schema | Ledger SHA-256 | Bundle SHA-256 |
| --- | --- | --- | --- |
| Ordinary model-declaring shim | 1 | dc03ebe69f7aa37f0c5748ae968b38a46f02597aeabc9f2685d7312cbc357514 | d8432ac094e8af55b7cbb56188cf04eea6fbcf061ec4f314ac6a688496d40512 |
| Pinned routing entry | 2 | c9c4c6625410ff51f3746079c2973f90aa709bc61ccd581bbbfa90ba6f0f0b89 | 6c9c0a617aa6176b94ecdd495b706355a67e431c25c86ad2d7de5f33e3497617 |

<details>
<summary>Ordinary ledger</summary>

~~~yaml
schema: 1
build:
  tool: "pf"
  version: "0.47.0"
  profile: "prosiform-markdown"
invocation:
  entry: "guide.md"
  picks: []
  budgets:
    files: 256
    file-bytes: 1048576
    input-bytes: 16777216
    output-bytes: 262144
    targets: 4096
    links: 32768
    import-steps: 65536
    nesting: 64
    depth: 8
levels:
  - name: "judgement"
    model: "opus"
    declared: "guide.md"
    preset: "default"
sources:
  - path: "guide.md"
    sha256: "241e5bd573ff914e9eee01faba70e0d80622731240f533e21014bc4c9d812287"
    use: "content"
bundles:
  - file: "guide.bundle.md"
    sha256: "d8432ac094e8af55b7cbb56188cf04eea6fbcf061ec4f314ac6a688496d40512"
    role: "entry"
    document: "guide.md"
    selected: []
    content:
      - source: "guide.md"
        lines: [7, 9]
        presets: ["default"]
~~~

</details>

<details>
<summary>Structured selection ledger</summary>

~~~yaml
schema: 2
build:
  tool: "pf"
  version: "0.47.0"
  profile: "prosiform-markdown"
invocation:
  entry: "entry.md"
  picks: []
  budgets:
    files: 256
    file-bytes: 1048576
    input-bytes: 16777216
    output-bytes: 262144
    targets: 4096
    links: 32768
    import-steps: 65536
    nesting: 64
    depth: 8
sources:
  - path: "entry.md"
    sha256: "5d6cf117579f451c972d01dab44fffe935597370f7c25ceea8324f01204c68bb"
    use: "content"
  - path: "workflow.yaml"
    sha256: "c73e679d349e8cdfebead777bb68a6109fb86548b78bf3f6b92375cc2d53559f"
    use: "content"
  - path: "workflow.schema.json"
    sha256: "277064be1dbb34decbb3da8c3c390dd2d60a4d4516ce3bf696c2773a0f324244"
    use: "content"
bundles:
  - file: "entry.bundle.md"
    sha256: "6c9c0a617aa6176b94ecdd495b706355a67e431c25c86ad2d7de5f33e3497617"
    role: "entry"
    document: "entry.md"
    selected: []
    content:
      - source: "entry.md"
        lines: [7, 11]
        presets: ["default"]
    data:
      - writer: "entry.md"
        line: 9
        column: 1
        reference: "workflow.yaml#/graph/assumptions-review"
        requested:
          path: "workflow.yaml"
          pointer: ["graph", "assumptions-review"]
        effective:
          path: "workflow.yaml"
          pointer: ["graph", "assumptions-review"]
        placement:
          kind: "inline"
          callers:
            - source: "entry.md"
              line: 9
              cell: 0
              position: 0
      - writer: "entry.md"
        line: 10
        column: 1
        reference: "workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum"
        requested:
          path: "workflow.schema.json"
          pointer: ["definitions", "workflow", "properties", "variables", "items", "properties", "type", "enum"]
        effective:
          path: "workflow.schema.json"
          pointer: ["definitions", "workflow", "properties", "variables", "items", "properties", "type", "enum"]
        placement:
          kind: "reusable"
          callers: []
      - writer: "entry.md"
        line: 11
        column: 1
        reference: "workflow.schema.json#/definitions/workflow/properties/variables/items/properties/type/enum"
        requested:
          path: "workflow.schema.json"
          pointer: ["definitions", "workflow", "properties", "variables", "items", "properties", "type", "enum"]
        effective:
          path: "workflow.schema.json"
          pointer: ["definitions", "workflow", "properties", "variables", "items", "properties", "type", "enum"]
        placement:
          kind: "reusable"
          callers: []
~~~

</details>

## Reproduce the verification

In a worktree of the [exact E04 candidate](https://github.com/m2ux/prosiform/commit/4bd5f371f5a6cf973c8211a8b6f2e2ef446669c2), build and install the wheel into a clean path. These commands use an already populated offline uv cache.

~~~sh
uv build --offline --wheel --out-dir /tmp/prosiform-i23-e04-w02-dist src
sha256sum /tmp/prosiform-i23-e04-w02-dist/prosiform-0.47.0-py3-none-any.whl
uv venv --offline /tmp/prosiform-i23-e04-w02-venv
uv pip install --offline --link-mode copy --python /tmp/prosiform-i23-e04-w02-venv/bin/python /tmp/prosiform-i23-e04-w02-dist/prosiform-0.47.0-py3-none-any.whl
export PATH=/tmp/prosiform-i23-e04-w02-venv/bin:$PATH
pf -v
~~~

Use the raw source links in the [input table](#pinned-work-package-replay) and write entry.md as shown in the [protocol](replay.md#inputs). Keep the expected route and enum outside the entry. Run from the directory holding those source files.

~~~sh
sha256sum entry.md workflow.yaml workflow.schema.json
pf --ledger -o out entry.md
pf -c --ledger -o out entry.md > check-ledger.yaml
cmp check-ledger.yaml out/entry.bundles/ledger.yaml
pf --verify out/entry.bundles
sha256sum out/entry.bundles/ledger.yaml out/entry.bundles/entry.bundle.md
~~~

For each publication control make a disposable copy of the staged inputs and the good output. Compare its complete output tree before and after each failing invocation. Use -d json to examine the code, written reference and location. The [protocol](replay.md) supplies the edits, commands and fixtures for the policy and placeholder controls.

For the ordinary runner control, save the following guide.md in a separate directory and run pf --ledger -o out guide.md. Verify the bundle with pf --verify out/guide.bundles.

~~~markdown
---
prosiform:
  default:
    levels:
      judgement: opus
---
# Guide

Read the guide.
~~~

The runner compatibility call used verify_ledger from the pinned authoring runner with the staged source directory, bundle directory, case mapping below and the compiler version from pf -v. Repeat it after an edit to guide.md and after a separate edit to guide.bundle.md, restoring the bytes between calls. For the structured control use entry.md and entry.bundle.md in the equivalent case mapping and pass the verified routing bundle set.

~~~json
{"shim":"guide.md","contexts":[{"bundle":"guide.bundle.md","model":"opus"}],"presets":[]}
~~~

Run the repository checks in the E04 checkout, then run the prior corpus from a clean worktree of contract/v0.47.0. Both commands bind the same candidate executable.

~~~sh
PROSIFORM_BUILD=/tmp/prosiform-i23-e04-w02-venv/bin/pf PROSIFORM_CORPUS_WORKERS=8 make check
PROSIFORM_BUILD=/tmp/prosiform-i23-e04-w02-venv/bin/pf PROSIFORM_CORPUS_WORKERS=8 make corpus
~~~

## Integration handoff

[E04 review #1047](https://github.com/m2ux/prosiform/pull/1047) carries the reviewed candidate into i23/main. Verification of the final initiative merge remains pending. Record the final merge SHA and successful Checks, compare the verified build and corpus inputs, and repeat the installed replay if those inputs differ. [P10](https://github.com/m2ux/prosiform/issues/1024) and the [migration decision](https://github.com/m2ux/prosiform-skills/issues/13) need the merged compiler evidence before movement. The pinned runner blocks structured trials. This record covers compiler behavior and ledger compatibility. Native workflow execution was outside the verification.
