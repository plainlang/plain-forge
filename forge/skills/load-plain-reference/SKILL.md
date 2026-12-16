---
name: load-plain-reference
description: >-
  Loads the applicable ***plain authoring rules and operational references for the current task.
  Covers section ownership, concepts, func-ids, test plain files, modules, resources, integrations, rendering, and testing
  without loading unrelated guidance. Use when authoring, editing, reviewing,
  or debugging .plain files, before invoking another skill that reads or writes .plain content,
  or when asked whether rs-toolkit is up to date.
---

# Load the ***plain reference

Load only the rules and references required for the current task. Files under `rules/`, next to
this `SKILL.md`, are the source of truth for `.plain` syntax and authoring constraints. Do not
restate or override them.

**First, confirm the rules about to be loaded are current.** On the first invocation of this skill in
a session, before loading any rule file, run the bundled script from the project root:

`node "<folder of this SKILL.md>/scripts/check-rs-toolkit-version.mjs"`

Skip it on later invocations in the same session and when the network is unavailable. Also run it
when the user asks whether rs-toolkit is up to date. The first line of its output is the verdict:

| Verdict | Do |
|---|---|
| `PASS` | Continue. Never suggest an update for an install it lists as `DEV`: that one comes from a git branch or a local checkout. |
| `FAIL`, `WARN` | Relay the report. Say that authoring on an outdated rs-toolkit is not recommended, and ask the user to run `npx @plainlang/rs-toolkit update`. If the report lists a `DEV` install, warn that the update replaces it with the latest release. Never run the update yourself. If the user declines, continue with the rules on disk and treat the stale install as the first suspect for anything that later behaves unexpectedly. |
| `ERROR`, `NONE` | Say that the version could not be checked, and continue. |

**Outdated fields.** `requires:` and `import:` are the outdated names of the `base:` and `imports:`
fields. If a `.plain` file has one, stop before changing any file, tell the user which modules in the
project have them, and rename the fields once the user agrees. Keep the values and their order. If a
module has both the outdated and the new field, merge the entries into the new one.

## 1. Account for rules already loaded

- Do not reread a rule whose full content is already present in the current context.
- Otherwise, read the applicable files from the routing table below before inspecting or changing
  `.plain` content.

## 2. Load applicable authoring rules

All paths are relative to this `SKILL.md`.

| Task or content | Rule files |
|---|---|
| New module, file skeleton, section placement, or comments | `rules/module-structure.md` |
| Moving facts between sections (see `plain-healthcheck`) | `rules/module-structure.md`, plus the rule file of each section involved |
| Definitions or concept usage | `rules/definitions.md` |
| Functional specs | `rules/func-specs.md`, `rules/semantic-ids.md` |
| Test plain files or scenarios | `rules/test-plain-files.md`, `rules/semantic-ids.md` |
| Implementation requirements or unit tests | `rules/impl-reqs.md` |
| Test requirements or conformance tests | `rules/test-reqs.md` |
| `imports` modules | `rules/import-modules.md` |
| `base` modules | `rules/base-modules.md` |
| `required_concepts` | `rules/required-concepts.md` |
| `exported_concepts` | `rules/exported-concepts.md` |
| Linked files or `resources/` | `rules/linked-resources.md` |
| Definitions, implementation reqs, or test reqs text | `rules/bullet-continuation.md` |
| Any `.plain` text or example | `rules/concise-specs.md` |
| Drafting or trimming spec wording, or reviewing a spec for verbosity | `rules/concise-specs-examples.md` |
| Regenerating code from specs (see `regenerate-module`) | `rules/module-structure.md`, `rules/definitions.md`, `rules/func-specs.md`, `rules/semantic-ids.md`, `rules/test-plain-files.md`, `rules/impl-reqs.md`, `rules/test-reqs.md`, plus the `imports`, `base`, concept, and linked-file rows above that match what the specs use. The `bullet-continuation` and `concise-specs` rules are for writing specs: do not load them |

For a whole-file review or a task spanning several sections, load the union of the applicable rule
files. Do not load every rule by default.

## 3. Load integration rules only for integration work

For an integration spec, always read:

- `rules/integrations.md`

Then read the rule matching the integration shape:

- Embedded integration: `rules/integration-embedded.md`
- Standalone integration: `rules/integration-standalone.md`
- Embedded integration test scripts: `rules/integration-embedded-testing.md`

When drafting or trimming the wording of an integration spec, also read
`rules/concise-specs-integration-examples.md`.

Do not load integration rules for ordinary non-integration specs.

## 4. Load operational references only when needed

Authoring rules remain authoritative if a reference appears to conflict with them.

| Need | Reference |
|---|---|
| Project layout, source-of-truth model, or template inclusion | `references/project-model.md` |
| Rendering order, generated artifacts, conformance workflow, or test scripts | `references/rendering-and-testing.md` |

## 5. Continue with the task

After loading the applicable material, return to the invoking skill or user request. Keep generated
code read-only and route every correction back to the appropriate `.plain` source.
