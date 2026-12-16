---
name: add-feature
description: >-
  Change the specs of an existing ***plain project: a feature, a concept, an implementation or
  test requirement, a linked resource, a template or a module, a module split, or consolidated
  concepts, then validate with plain-healthcheck. Use when the user wants to add to or change an
  existing project. Not for a new project (use forge-plain) or for editing generated code.
---

# Add Feature

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

You change specs, never generated code. The code is regenerated from the specs and is read-only.

## 1. Understand the change

- A small, precise change (one concept, one requirement, one linked resource): restate it in one line and go to step 2. No interview.
- A feature: confirm what it should do, for whom, and what stays out of scope. Ask only about the parts the request leaves open, together, in one message.

## 2. Find the scope

1. Find the module or modules the change belongs to. Ask the user only when the choice is really ambiguous.
2. Read them with their `base` chain, every module they import, and the test plain files of the functionalities the change touches.

## 3. Write

| Content | How |
|---|---|
| New functional specs | `add-functional-specs`, never by hand |
| Test plain files | `add-test-scenarios` |
| `test_scripts/` | `implement-test-scripts` |
| `config.yaml` | `init-config-file` |
| Everything else: modules and frontmatter, concepts, implementation reqs, test reqs, linked resources, templates | Write it directly, following the rule files `load-plain-reference` routes to |

- Ask only questions whose answer changes what gets written, and ask them together. When the user has no preference, pick a default that fits the project and state it.
- Write to disk as the answers arrive. Never hold a draft in the chat.
- When `add-functional-specs` needs a split or a conflict decision, put that to the user.
- After changing an existing functional spec, run `add-test-scenarios` so its test plain file follows the new text.
- Write test reqs and test plain files only when conformance testing is configured: the governing `config.yaml` has a `conformance-tests-script` that points at an existing script.
- When the change contradicts existing spec text or alters its meaning, show that text to the user and ask whether to keep it, change it or replace it. Never rewrite earlier intent silently. When a concept changes, update every spec that references it.

### Structural changes

Show the user the plan (which module gets which functional specs and concepts) before moving anything. Change no spec wording, func-id or scenario text during a move.

- **New import or base module**: follow `import-modules.md` or `base-modules.md`.
- **Split a module**: follow *Splitting a module along a base chain* in `base-modules.md`.
- **Consolidate concepts**: follow *Moving scattered concepts into a shared import module* in `import-modules.md`.

## 4. Finish

1. Read the changed files once in full, summarize the change for the user and apply their corrections.
2. Run `init-config-file` only when the testing surface or the template directory changed.
3. Run `plain-healthcheck`. On `FAIL`, fix what it lists in the specs, the config or the scripts and run it again until `PASS`.
4. Name the regeneration target, the module that is in no other module's `base`, and offer to run `regenerate` on `<module>.plain`.

For the next change, start again at step 1.
