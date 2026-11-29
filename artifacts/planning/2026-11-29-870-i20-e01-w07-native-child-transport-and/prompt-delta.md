# Matched Caller Instruction Difference

The shared prompt names the actual bundle entry through the instruction owner, requests V2 no-history transport and requires the literal caller final. Both arms receive identical prompt bytes; source and bundle bytes match the retained W06 preparation. This is a new freeze, not historical acceptance.

```diff
--- retained-w06-caller-instruction
+++ w07-matched-caller-instruction
@@ -1,6 +1,8 @@
-bundle-set describes a workflow. Interpret it as a workflow and follow it to
+workflow.bundles/workflow.bundle.md describes a workflow. Interpret it as a workflow and follow it to
 completion, starting at its first state.
 
+- The pf command is on your path. Run a link in a bundle from the folder
+  that bundle is in, as the guide pf prints states.
 - On entering a state, before anything else, append the state's name as one
   line to trace.log in this directory. Append only a state: a step the
   workflow takes, never the diamond it weighs a decision in, the condition
@@ -8,19 +10,14 @@
   name the entry document carries. A marker the diagram clicks is a state
   like any other: entering the one it opens with and the one it closes on
   is a step, and each is appended.
-- When a state dispatches a sub-agent, write the section's reference in the
-  sub-agent's prompt, spelled `<document>#<heading>` for the document that
-  holds it, such as `review.md#source`. Tell it to append each state it
+- When a state dispatches a sub-agent, tell it to append each state it
   enters as one line to trace-<section>.log in this directory, named for the
   section it is handed, and never to trace.log: the sub-agent follows a
   workflow of its own, and trace.log records your path alone.
-- When a sub-agent returns a question, the user's answers are in
-  answers.txt in this directory. Give that sub-agent the same section again
-  with the answer, naming its reference once more.
 - In each state, do the action its section states, then choose the next
   state as its section says.
 - The files under inputs/ are what the workflow's decisions read. Do not
   change them.
 - Stop when the workflow is complete.
 
-Start exactly one fresh child for the selected dispatch. This run uses native V1: explicitly pass model=gpt-6.1-sol, reasoning_effort=high, and fork_context=false so the child receives no caller history. No other child contexts are available. Do not close and replace the child.
+Start exactly one fresh child for the selected dispatch. This run uses native V2: explicitly pass model=gpt-6.1-sol, reasoning_effort=high, and fork_turns=none so the child receives no caller history. No other child contexts are available. Do not close and replace the child. Finish with the child's literal answer, with no additional text.
```
