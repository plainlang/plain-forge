---
name: capture
description: >-
  Use when asked to capture a component, a layer of functionalities or a whole app
  into ***plain specs.
---

# Before Capture

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

## Where specs and regenerated code lives

Specs go where the governing `config.yaml` puts them (e.g. `memento/config.yaml` or `plain/config.yaml`). If no `config.yaml` exists, propose the `memento/` folder to the user and ask for confirmation. Use `init-config-file` skill to write initial `config.yaml`.

- Spec modules sit in the directory of that `config.yaml`.
- Import modules go under its `template-dir`.
- Test plain files go under its `tests-folder`.
- Linked resources go in `resources/` next to the spec modules.
- Data files the code ships or tests use (assets, templates, bundled data) are copied into `resources/` byte-for-byte.

# Step 1: Define capture target

User must define **capture target**. Capture target can be a code component or the whole application. 

Capture target must be a part of the codebase in the current project. If the target is an external library, abort capture and report back to the user.

A capture target can have multiple interfaces, e.g.: one or many cli commands, libraries, desktop applications, web applications, etc. Analyze capture target and if it has multiple interfaces, ask the user to which to capture.


# Step 2: Document the interfaces

Analyze every chosen interface of capture target and note every observable effect, for example:
* web/desktop app: UI with all messages, buttons, forms
* CLI app: commands, arguments, messages, exit codes
* code component: public API with signatures, types, constants

For each interface outcome, record exactly how it is observed: return value, UI message, exception or error message, exit code and side effects. Include failure paths and partial failures. Skip internal implementation details.

Document all interfaces and their observable outcomes in `.rs-toolkit/interfaces.md`.

# Step 3: Prepare capture plan

Analyze complete source code of **capture target** and identify the main code components.

Map code components to `.plain` specs:
* a shared import module for the tech stack (implementation and test reqs)
* one spec can include one or more code components, depending on the size and logical fit
* specs are ordered by dependency along a base chain (there should be no dependency cycles)
* the **top-level spec** last, representing the capture target as a whole

Visualize this **capture plan** to the user as a composition diagram and ask for confirmation. Write it down in `.rs-toolkit/capture-plan.md`.

# Step 4: Specify internal modules

Write the shared stack module, then every spec in the **capture plan** except the top-level spec, in order. For each:
* Analyze the source code and tests of the code components this spec represents.
* List every functionality of those code components, including the unhappy failure paths that code and tests reveal.
* Add the functionalities with `add-functional-specs`. Never write a functional spec by hand.
* Write the test scenarios of every functionality with `add-test-scenarios`. The capture request counts as the user's request for scenarios, including acceptance scenarios for the failure paths. Scenarios check only the contract, never internal helpers, so they hold for the original code too.

# Step 5: Specify top-level spec

Read `.rs-toolkit/interfaces.md` and extract and catalog repetitive observations or examples into `resources/*` files that shall be linked to from .plain specs.

Write the **top-level spec**: specify all of the interfaces' functionalities of the **capture target**, building on existing internal modules through `base` and linking to any resource files as necessary. Behavior a base module already owns is referred to by its func-id, never restated. The goal is the code generated from the **top-level spec** can be a drop-in replacement for the **capture target**. Add its functionalities and their test scenarios with the same skills as in Step 4, with scenarios for every functionality and every high-level test case.

Links to resources should be direct and without intermediary resource files. Never copy or generate test oracles: hashes, checksums, snapshots or other recorded expected outputs, whether from the project's test suites or from running the original code. Expected results belong in scenarios as explicit values. If the expected output is a shipped data file, the scenario refers to that file.

# Step 6: Improve the specs

Apply the review pass in `concise-specs.md` to every `.plain` file. Because capture writes all modules at once, also run these cross-file passes:
1. **Repetition sweep.** For each functionality, search every other module and test plain file for its key values and phrases. Keep the rule in its owner; replace other copies with a reference.
2. **Fixture sweep.** Collect scenario inputs described in more than one test plain file and make each a concept defined once.
3. **Example sweep.** Delete functional-spec examples that a conformance scenario already covers.

Also:
* Remove unnecessary implementation details.
* Keep the **top-level spec** interfaces detailed.

# Step 7: Check the specs against the original

1. **Test coverage map.** List every original test case with the spec or test scenario that covers it. Close each gap, or mark it as left out with a reason.
2. **Test scenarios hold for the original.** Every expected result must be true of the original **when read literally**: write the assertion a renderer would produce from the scenario text and run it against the original. If it fails, the wording is ambiguous; fix it.
3. **Specs are self-contained.** Every file or folder the specs name exists inside the spec tree.

Finish with `plain-healthcheck` skill. Report what was captured, the coverage map, and any behavior left out.
