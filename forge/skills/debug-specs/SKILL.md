---
name: debug-specs
description: >-
  Trace a bug in the regenerated application back to the ***plain specs and fix
  only the .plain files. Generated code is evidence and is never edited. Use
  when the user reports unexpected behavior, a crash, a visual glitch, wrong
  logic, or a failing unit or conformance test in generated code.
---

# Debug Specs

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

Generated code is read-only evidence. Every fix goes into a `.plain` file, so it survives the next regeneration. Never edit generated code, even when the fix there is obvious.

## Where generated code lives

| Regeneration engine | Implementation and unit tests | Conformance and acceptance tests |
|---|---|---|
| rs-toolkit regeneration engine | `plain_module/code/` | `plain_module/tests/` |
| codeplain | `plain_modules/<module>/code/` | `plain_modules/<module>/tests/<func-id>/` |

Use the layout that exists on disk. The name of every conformance and acceptance test carries the scenario-id it implements.

## Step 1: Understand the report

1. Get the module and the observation: a bug description, a screenshot, an error message, or a failing test.
2. Restate the expected and the actual behavior. Ask the user when either is unclear.
3. Read the module's spec, its base chain, every module it imports directly or indirectly, and its test plain files.

## Step 2: Read the generated code

Pick the entry point that fits the report:

- **The user named a spec:** read the code that implements it.
- **A test fails:** read the test, find its scenario by the scenario-id, and check whether the test expects what the spec states.
- **The bug appeared after a spec was added:** start from that spec and the specs that touch the same concepts.
- **Otherwise:** follow the execution path of the observed behavior from the entry point.

Note every place where the code differs from what the spec states or intends.

## Step 3: Diagnose

Name one root cause before changing anything.

| Root cause | Sign | Fix |
|---|---|---|
| Ambiguous spec | The spec is right in intent, and the code is another valid reading of it | Add the missing detail to the spec |
| Missing spec | No spec covers the behavior | Add it with `add-functional-specs` |
| Incorrect spec | The spec states the wrong behavior and the code follows it | Rewrite that part of the spec |
| Conflicting specs | Two specs that touch the same concepts contradict each other | Resolve the conflict with `add-functional-specs` |
| Incorrect scenario | Spec and code agree, but a scenario expects an outcome the spec does not state, or misses one it states | Fix the scenario with `add-test-scenarios` |
| Missing implementation req | The spec is right, but the regeneration engine had no guidance on HOW: a library, a pattern, a platform detail | Add or change the req in `***implementation reqs***` |

When more than one cause is plausible, present the options and the proposed fix, and let the user choose before you edit.

## Step 4: Fix the specs

- Change only what the bug requires. Look for the cause, not the symptom: a misplaced button can come from a missing layout spec or from a conflict.
- Keep functional specs observable and language-agnostic. Pixel values, widget names and other platform detail belong in `***implementation reqs***`.
- After editing an existing functional spec, run the complexity check and the conflict check of `add-functional-specs` on it, against every spec that touches the same concepts.
- After changing a functional spec, invoke `add-test-scenarios` for it so its scenarios still follow from the spec.

## Step 5: Report

Re-read every changed `.plain` file, then tell the user:

- the bug that was observed
- what the generated code did
- which spec caused it, and the root cause
- what changed in the specs
- what to expect after regeneration

Close with `plain-healthcheck`. The fix takes effect when the module is regenerated with `regenerate`.
