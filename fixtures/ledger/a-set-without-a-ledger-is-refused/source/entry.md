---
prosiform:
  default:
    levels:
      judgement: gpt-6.1-sol
  recorded:
    stub: Reads the recorded review.
    subst:
      scope: run
      pairs:
        - review.md: recorded-review.md
---
# Run Check

Run [⇉ Check Component](worker.md "?, small"), then hand on [¬ Review](review.md).
