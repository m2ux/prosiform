# Preparation Observations

No native inference context starts during preparation.

- The outer restricted shell refused bubblewrap namespaces. Repeating the same local sandbox invocation with host permissions succeeded; this is an execution-environment observation.
- The first deterministic compile used a remote output folder. Compilation succeeded; the path assertion failed because the faithful deferred target was ../../../source/profiles/fixture.md, rather than ../profiles/fixture.md. Its actual output remains at matrix/codex-fixture/entry-codex+fixture.bundles/. The final matrix compiles beside each source tree so source and bundle links remain navigable.
- The first adapter preflight used a Python interpreter without the frozen Prosiform import root and failed before starting Codex. The method now names the frozen source root.
- A configuration-only readback confirmed max_depth zero, but its surrounding check guessed an unspecified concurrency default as six. The actual value was null. The final check compares the observed null and zero depth; its positive readback is preflight.json.

- The first scorer calibration correctly reached projection validation, where an overly broad forbidden-word guard matched the safe instructionSources key. The final projection uses an exact forbidden key check and restricts published tool arguments/results to declared paths and typed synthetic content. All six calibration cases then passed.
