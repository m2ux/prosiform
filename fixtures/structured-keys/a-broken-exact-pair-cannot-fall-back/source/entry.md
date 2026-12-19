---
prosiform:
  default:
    data: {files: [policy.json, trial.json, exceptions.yaml]}
    subst:
      pairs:
        - {policy.json: trial.json}
        - {"policy.json#/review/cap": "exceptions.yaml#/cap"}
---

# Review

Read the [cap](policy.json#/review/cap).
