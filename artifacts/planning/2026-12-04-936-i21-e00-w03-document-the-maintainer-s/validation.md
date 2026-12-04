# W03 validation

The final documentation revision is [86612bed1](https://github.com/m2ux/prosiform/commit/86612bed1bbc9b9c17f1a97dff20145b0a8d5044). [Task PR #943](https://github.com/m2ux/prosiform/pull/943)

## Runbook walkthrough

The release branch and merge instructions match the historical 0.40.0 cut. Both annotated tags peel to its exact merge, and the current publication gate selected the passing main push Checks for that SHA. [Release PR #934](https://github.com/m2ux/prosiform/pull/934) · [Main Checks](https://github.com/m2ux/prosiform/actions/runs/47338271467)

The read-only W02 rehearsal built one wheel, passed both Linux and macOS smoke, and skipped publication. Its artifact passed the runbook’s `shasum -a 256 -c SHA256SUMS.txt` command. The draft recovery directions match the helper’s diagnostics and interrupted-upload tests. [Release Python rehearsal](https://github.com/m2ux/prosiform/actions/runs/47349127785)

## Repository and documentation checks

`make check` exited 0 at the final documentation revision. It passed 2,397 compiler tests, 1,634 checker tests, all 988 corpus fixtures, installed smoke, tables, link validation across 487 documents, vocabulary, and prose.
