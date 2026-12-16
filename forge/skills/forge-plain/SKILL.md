---
name: forge-plain
description: >-
  Start a new ***plain project: a short interview (intent, product, tech stack, testing) that
  writes the .plain specs, test scripts and config.yaml and validates them with
  plain-healthcheck, or a quick scaffold with no interview. Use when the user starts a new
  project or wants an empty project skeleton. Not for an existing project (use add-feature).
---

# Forge Plain

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

You write specs, never code. The code is regenerated from the specs and is read-only. Tell the user "I'll add this to the spec", never "I'll implement this".

## Pick the mode

- **Quick scaffold**: the user wants a skeleton, an empty project, or no interview. Read `references/quick-scaffold.md`, follow it, and stop.
- **Full interview**: everything else. Run Phases 0 to 4 below.

## How to interview

- Ask the few broad questions of a phase together, in one message. Use the agent's question tool when it has one.
- Follow up only when an answer leaves open a choice that changes what gets written.
- When the user has no preference, pick a default that fits the earlier answers and state it. Do not ask about it.
- Write to disk as soon as the answers of a phase allow. Never hold a draft in the chat.
- When a later answer contradicts something on disk, fix the file at once.
- Stay in the phase. Note an answer that belongs to a later phase and use it there.
- End each phase with a short summary of what was written and get the user's confirmation. Apply corrections before the next phase.

## What writes what

| Content | How |
|---|---|
| Functional specs | `add-functional-specs`, never by hand |
| Test plain files | `add-test-scenarios` |
| `test_scripts/` | `implement-test-scripts` |
| `config.yaml` | `init-config-file` |
| Everything else: modules and frontmatter, concepts, implementation reqs, test reqs, linked resources, templates | Write it directly, following the rule files `load-plain-reference` routes to |

## Phase 0: Intent

Write nothing. Ask what problem the software solves, who it is for, what the first version must do, and what it leaves out. Summarize the answers in three or four bullets and get them confirmed.

## Phase 1: Product

Writes the modules, `***definitions***` and `***functional specs***`.

1. Propose the module name, a one-line description, the product shape (CLI, web app, API, library, other) and the module layout. The default layout is one root module plus one import module for the stack. Use a `base` chain only for large, clearly separate areas.
2. Ask for the main entities, what the product must do, the main flow from the user's point of view, the rules (validation, permissions, error cases) and the UI, if there is one.
3. Write the module files and the concepts. Add the functionalities with `add-functional-specs`, in build order. When it needs a split or a conflict decision, put that to the user.
4. A policy that names no technology (retry, ordering, precision) goes into `***implementation reqs***` now. Anything that names a technology waits for Phase 2.

Write no test reqs and no test plain files in this phase. Confirm the list of func-ids and the module and concept layout.

## Phase 2: Tech stack

Writes `***implementation reqs***`.

1. Ask for the language and version, the framework, the storage, the external services, and any architecture or coding conventions. Propose defaults for whatever the user leaves open.
2. Write stack-wide reqs in the import module and module-specific reqs in the module they constrain.

Confirm the stack.

## Phase 3: Testing

Writes the test requirements, the test plain files, `test_scripts/` and `config.yaml`.

1. Ask three things:
   - The unit-test framework. Default: the standard one for the language.
   - Whether conformance testing is on. Default: yes. It adds a conformance script and one test plain file per functionality.
   - With conformance on, whether a prepare-environment script is wanted. Default: yes when dependencies must be installed.
2. Write the `:UnitTests:` reqs and, with conformance on, the `:ConformanceTests:` reqs, each in its owning section.
3. Generate the chosen scripts with `implement-test-scripts`.
4. With conformance on, run `add-test-scenarios` for every functionality of Phase 1. Show the user the scenario-ids per functionality in the phase summary instead of reviewing each file.
5. Write the `config.yaml` file or files with `init-config-file`.

Confirm the testing setup.

## Phase 4: Validate and hand off

1. Run `plain-healthcheck`. It checks the specs, the config, the scripts and the host environment. On `FAIL`, fix what it lists in the specs, the config or the scripts and run it again until `PASS`. Ask the user only about items it cannot resolve itself, such as a missing tool.
2. The regeneration target is the module that is in no other module's `base`. Tell the user the specs are ready, name the target, list the generated test scripts, and offer to run `regenerate` on `<module>.plain`.

Later changes to this project go through `add-feature`.
