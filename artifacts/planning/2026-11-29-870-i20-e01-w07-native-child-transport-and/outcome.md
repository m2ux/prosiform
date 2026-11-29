# Bounded Native Outcome

The released control stops when the native child observation attachment is refused: Codex subscribe was refused, on thread/resume. The candidate does not start. There is no retry, no accepted feature behavior and no matched comparison. AC10 remains unmet.

## Minimal Factual Report

| Fact | Observation |
| --- | --- |
| Product source | 7364bf4d9e1524d262992e8fff96b2edbd4cd738 |
| Freeze SHA | d07b734283750e20ae805b301db951dbdf0b22ba7730002116803061d0ae813f |
| New contexts | One root and one child; two total |
| Known usage | 54,077 root tokens; child and total usage unknown |
| Native cost | Unknown |
| Duration | 27.428 seconds |
| Candidate | Not started |
| Root reads | Workflow bundle and task input successfully read |
| Child work | No successful child read/write or completed turn observed |
| Other agent behavior | Two unstated compilation attempts, both exit 2; existing command check reports unstated_run |
| Generic verdict | errored |
| Feature gate | Failed |
| Full projected transcript SHA | 29e9308a775a92f72ff183eb4227e975d07a02106b1a3f347fbc4d39c15557c2 |

The exact server refusal detail is unavailable; a source-supported explanation is not presented as recovered error text. The two unstated compiler attempts are independent observed behavior, so repairing subscription alone cannot validate this control.

Across the retained W05/W06/W07 attempts, five contexts are observed. The known token subset is 437,899; all-attempt totals remain unknown because W05 root and W07 child usage are unavailable. Missing usage is not zero. Complete projected receipts remain local for operator inspection. This public report includes no new session/thread identifiers, auth/home paths, full transcript, conversation or stderr body.

## Separate Source Investigation

The zero-context auto-attachment proof consumes previously public W06 metadata and pinned Codex source. It shows that created-child notifications have an existing automatic attachment owner. That is a repair candidate, not a passing native observation. Source/instrument changes and any future inference require the separately scoped continuation.
