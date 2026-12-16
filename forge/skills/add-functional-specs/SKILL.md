---
name: add-functional-specs
description: >-
  The only way to add functional specs to a ***plain spec file, one or many;
  hand-authoring them is forbidden. Checks each spec against the 200-LOC limit
  and for conflicts, inserts it, then runs add-test-scenarios. Also splits a
  spec that is too complex and resolves conflicting specs. Use when a
  functional spec is added, split, or in conflict.
---

# Add Functional Specs

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

`func-specs.md`, `semantic-ids.md` and `concise-specs.md` own the shape, voice, func-ids, ordering, complexity limit and wording of a functional spec. This skill holds only the procedure that makes every new spec pass the two checks before it lands in the file.

One spec or a batch, the steps are the same. Every entry under `***functional specs***` goes through them.

## Workflow

1. **Find the target `.plain` file.** Ask the user when it is ambiguous.
2. **Read the context.** The whole file, plus every module reached through `base` and `imports`: definitions, implementation reqs and all functional specs.
3. **Draft every spec, in the order they will appear.** Nothing is inserted yet.
   - Pick each func-id first; it must be unique in the module and in the batch.
   - A concept a draft uses must exist in `***definitions***` before the spec does. Add a missing one per `definitions.md`.
   - Run the review pass of `concise-specs.md` over every draft.
4. **Take the drafts one at a time, in order:**
   1. Run the **complexity check**. If the draft is too complex, split it per `references/break-down.md`, put the replacements in its place in the list, and restart this step on the first replacement.
   2. Run the **conflict check** on one set: the draft, every existing functional spec in the file and its base chain, and every spec of this batch already inserted. Resolve each conflicting pair per `references/conflicts.md`, then check the touched specs again until no pair conflicts.
   3. Insert the draft as a `# <func-id>` heading and its body, one blank line after the previous functionality. Append at the end. Insert higher only when an existing spec has to come after it.
5. **Read the file again.** Confirm placement, order and syntax.
6. **Write the test scenarios.** When conformance tests are enabled for the module, invoke `add-test-scenarios` once per inserted functionality, in order. Skip this when the calling skill runs `add-test-scenarios` itself.

## Complexity check

Estimate the code the draft implies, on top of what the earlier specs already built. The limit and the first-spec bootstrap cost are defined in `func-specs.md`.

Signals. One alone decides nothing; several together mean too complex:

- It describes more than one independently testable behavior (create, edit, delete and archive in one spec).
- It introduces new constructs (data structures, UI components, endpoints): 0 to 1 is fine, 2 to 3 is borderline, 4 or more is too complex.
- It has several conditional paths, modes or special cases.
- It bundles the core behavior with a cross-cutting concern: retries, pagination, caching, logging, error handling.
- It describes a whole screen: several interactive elements, layout and state transitions.
- It needs multi-step transformations, joins or aggregations across entities.
- It implies a technical component (engine, parser, scheduler, layout algorithm, state machine, sync mechanism). The component's code counts, not just the glue that calls it.
- It is the first spec of a root module with no `base`: add the bootstrap cost.

Then estimate the changed lines: new files, functions, data model changes, UI components, unit tests, error paths, imports and boilerplate, plus any implied component. An estimate above about 150 lines is too complex; the rest is headroom for boilerplate.

The outcome is one of two: the draft fits, or it is split. Never write a LOC estimate into the spec.

## Conflict check

Check the whole set in one pass. Never ask for one check per pair.

1. Order the set chronologically. Name each spec by its func-id, `<module>:<func-id>` when the set spans modules.
2. Compare every pair that shares a concept or a subject. Skip the rest.
3. A pair conflicts when a single implementation cannot satisfy both, or when the regeneration engine could reasonably read it that way:

| Kind | Example |
|---|---|
| Direct contradiction | sorted by name ascending, and sorted by creation date descending, for the same response |
| State or data | `:TaskList:` is initially empty, and `:TaskList:` holds a default `:Task:` on first load |
| Silent override | credentials are validated with an API key, and later with OAuth 2.0 |
| Scope ambiguity | "all `:Resource:` items are returned", and "only active `:Resource:` items are returned" |
| Incompatible constraints | two fixed values for the same concept in the same situation |

A later spec that refines an earlier one under a stated condition (`:BatchSize:` is 100; `:BatchSize:` is 50 for a `:Resource:` with attachments) does not conflict.

## Other entry points

- **Split an existing spec.** When the user asks, or when a regeneration engine reports a functional spec as too complex, follow `references/break-down.md`.
- **Resolve a conflict between existing specs.** When the user reports one, or when the conformance tests of a functionality that passed start failing after a later one is regenerated, follow `references/conflicts.md`.
- **Check existing specs.** Run the conflict check over the whole `***functional specs***` section and its base chain, and report the conflicting pairs by func-id.
- **Reword an existing spec.** Its func-id stays. Run both checks on the new text, then invoke `add-test-scenarios` for it.

## Pitfalls

- Inserting a spec before both checks pass. A bad spec in the file distorts every later conflict check.
- Running all complexity checks first and all conflict checks last. Interleave them per spec.
- Skipping a check because the batch is small or large. Each spec gets both, every time.
- Fixing a conflict by wording alone when the two requirements truly contradict. Ask the user which behavior wins.
