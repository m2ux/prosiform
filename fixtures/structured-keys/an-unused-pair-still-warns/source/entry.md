---
prosiform:
  default:
    data: {files: [policy.json, unused.json]}
    subst:
      pairs:
        - {"policy.json#/asked": "policy.json#/served"}
        - {"policy.json#/served": "policy.json#/chained"}
        - {unused.json: policy.json}
        - {"policy.json#/outside": "unused.json#/placeholder"}
---

# Review

## Selected

Read the [requested value](policy.json#/asked) and keep the [bare resource](unused.json).

## Other

Read the [other value](policy.json#/outside).
