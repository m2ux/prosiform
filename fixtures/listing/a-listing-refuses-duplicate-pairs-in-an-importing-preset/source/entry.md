---
prosiform:
  default:
    imports: [{from: settings.yaml, presets: [common]}]
    subst:
      pairs:
        - rules.md: strict-rules.md
        - ./rules.md: strict-rules.md
---
# Entry
