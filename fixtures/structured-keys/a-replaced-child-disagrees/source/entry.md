---
prosiform:
  default:
    data: {files: [policy.json, replacement.yaml]}
    subst:
      pairs:
        - {"policy.json#/review/enabled": "replacement.yaml#/active"}
---

# Review

Read whether the procedure has been [reviewed](policy.json#/reviewed).

Read the [review policy](policy.json#/review).

[↳ Enabled flag](policy.json#/review/enabled).
