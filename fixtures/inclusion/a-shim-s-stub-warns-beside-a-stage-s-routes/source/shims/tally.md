---
prosiform:
  default:
    levels:
      retrieval: haiku
      judgement: opus
  recorded:
    stub: The source's material is answered from a recording.
    subst:
      scope: run
      pairs:
        - ../rules/source.md: ../stand-ins/source.md
---
# Tally, Alone

Run Tally as the unit under test, on the model its level maps to.

1. Hand [⇉ Tally](../stages/tally.md "strict, ?") the inputs you were given, and answer with its answer.
