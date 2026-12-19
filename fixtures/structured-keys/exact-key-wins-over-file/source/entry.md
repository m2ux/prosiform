---
prosiform:
  default:
    data: {files: [policy/old%20policy.json, trial.json, exceptions.yaml]}
    subst:
      pairs:
        - {"policy/old%20policy.json": "../trial.json"}
        - {"policy/old%20policy.json#/review/rating~1cap": "../exceptions.yaml#/limit"}
        - {"policy/old%20policy.json#/review/labels": "../exceptions.yaml"}
---

# Review

Compare the [cap](policy/old%20policy.json#%2Freview%2Frating%7E1cap), [labels](policy/old%20policy.json#/review/labels) and [enabled flag](policy/old%20policy.json#/review/enabled).
