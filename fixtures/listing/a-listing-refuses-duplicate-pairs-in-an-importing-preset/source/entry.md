---
prosiform:
  default:
    imports: [{path: settings.yaml, preset: common}]
    subst:
      pairs:
        - rules.md: strict-rules.md
        - ./rules.md: strict-rules.md
---
# Entry
