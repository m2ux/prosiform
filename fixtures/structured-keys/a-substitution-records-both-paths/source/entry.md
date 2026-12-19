---
prosiform:
  default:
    data: {files: [original.json, another.json, trial.yaml]}
    subst:
      pairs:
        - {"original.json#/rule": "trial.yaml#/active"}
        - {"another.json#/threshold": "trial.yaml#/active"}
---

# Review

Read [the rule](original.json#/rule) and [the threshold](another.json#/threshold).
