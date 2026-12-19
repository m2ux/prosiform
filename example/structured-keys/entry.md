---
prosiform:
  default:
    data:
      files: [policy.json]
  review:
    data:
      files: [trial.json, exceptions.yaml]
    subst:
      pairs:
        - "policy.json": "trial.json"
        - "policy.json#/review/rating_cap": "exceptions.yaml#/cap"
---
# Review policy

[Rating cap](policy.json#/review/rating_cap)
[Review labels](policy.json#/review/labels)
[Labels again](policy.json#/review/labels)
[↳ Escalation](policy.json#/review/escalation)

[Full policy](policy.json)
[Source notes](README.md#running-it)
[Getting started](https://github.com/m2ux/prosiform/blob/main/docs/getting-started.md)
