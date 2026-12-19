---
prosiform:
  default:
    data: {files: [policy.json, replacement.yaml]}
    subst:
      pairs:
        - {"policy.json#/review/rating~1cap": "replacement.yaml#/limit"}
        - {"policy.json#/review/exception": "replacement.yaml#/exception"}
---

# Review

Read the [rating cap](policy.json#%2Freview%2Frating%7E1cap).

[↳ Review policy](policy.json#/review).

The [shared review policy](policy.json#/review) covers the same rules.

[↳ Exception](policy.json#/review/exception).

Read the separate [reviewed flag](policy.json#/reviewed).
