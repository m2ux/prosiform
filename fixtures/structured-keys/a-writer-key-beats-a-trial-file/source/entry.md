---
prosiform:
  default:
    data: {files: [policy.json, trial.json, exceptions.yaml]}
    subst:
      pairs:
        - {"policy.json#/review/cap": "exceptions.yaml#/writer_cap"}
        - {"policy.json#/review/priority": "exceptions.yaml#/writer_priority"}
        - {"policy.json#/review/level": "exceptions.yaml#/writer_level"}
  profile:
    subst:
      scope: run
      pairs:
        - {"policy.json#/review/priority": "exceptions.yaml#/profile_priority"}
        - {"policy.json#/review/level": "exceptions.yaml#/profile_level"}
  trial:
    stub: Reads recorded policy.
    subst:
      scope: run
      pairs:
        - {policy.json: trial.json}
        - {"policy.json#/review/priority": "trial.json#/trial_priority"}
---

# Review

Compare the [cap](policy.json#/review/cap), [priority](policy.json#/review/priority), [level](policy.json#/review/level) and [labels](policy.json#/review/labels).
