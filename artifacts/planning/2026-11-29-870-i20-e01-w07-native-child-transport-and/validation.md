# Source Validation

Product: 7364bf4d9e1524d262992e8fff96b2edbd4cd738. Compiler modules match integrated E01 741b4b3bfa07093342494a9effc0949c0d99bc16 exactly. Native inference has not started.

| Check | Result |
| --- | --- |
| Full make check with explicit candidate PROSIFORM_BUILD | Passed: 2,192 source tests, 1,395 harness tests, 822 corpus fixtures and all repository gates |
| Complete evaluation harness | Passed: 894 tests |
| Native V2 adapter protocol counterfactuals | Passed: 50 tests |
| W08 added real CLI / counterfactual cases | Passed: 17 cases, including 14 actual CLI cases |
| Independent feature-gate calibration | Passed: 51 named checks and 33 missing-fact checks; zero native contexts |
| Credential-free config readback | V2 and inherited dynamic tools enabled; depth one/concurrency one; zero native contexts |
| Historical safe W06 replay | One creation, two threads, 383,822 known tokens; unavailable target; not fresh acceptance |
| Source/bundle/compiler equivalence | Exact W06 source and bundle manifests and compiler module hashes; both selected child bundles are 602 bytes with SHA 575b940c8a52626eb2f349d4f024273685ef8c4d61f3e05abbad7bb9da588b96 |
| Native release | Held for independent source review and a new coordinator release; attempt marker absent |

## Retained Preparation Failures

- The first full evaluation run found 36 existing scorer/caller failures against repeatable entry picks (838 passed). W08 resolves that declared joined group; the final complete suite passes.
- Initial bubblewrap runs could not create namespaces in the outer sandbox. Host-authorized bubblewrap runs retained its inner filesystem boundary.
- An incomplete temporary dependency cache caused 13 wheel-build setup errors after 2,179 source tests passed. The normal locked build cache was prepared; the final source suite passes all 2,192.
- A full host check passed source/harness tests and then correctly refused an unset PROSIFORM_BUILD. The final full check names the candidate executable explicitly.
- An unnecessary credential-copy configuration probe was rejected before execution. An empty isolated home supplied the needed readback without credentials or inference.
- Historical byte-count prose said 601; measured W06 and W07 selected bundles both contain 602 bytes and retain the same SHA. No bundle bytes changed.

Native source review and actual bounded results remain distinct evidence. W05/W06 failed allocations remain retained, and their three historical contexts are counted separately. All-attempt usage and native cost remain unknown because the refused root's usage is unavailable.
