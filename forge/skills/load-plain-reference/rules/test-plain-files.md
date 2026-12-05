---
description: Syntax and authoring rules for test plain files, which hold the conformance and acceptance scenarios of one functionality
---

# Rules for test plain files

A test plain file holds the test scenarios of one functionality. Conformance scenarios test the core functionality, its expected use; acceptance scenarios catch the edge cases, the use that is not expected. Regeneration produces conformance and acceptance tests from these scenarios and from nothing else: it never invents a scenario. Scenarios are written at authoring time and are reviewed like any other spec line. Always follow these rules when creating or editing one.

## File skeleton
- A test plain file is a `.plain` file with YAML frontmatter and two sections, in this order: `***conformance tests***`, then `***acceptance tests***`
- Both sections are required; both may be empty
- The frontmatter has exactly two keys, both required:
  - `module:` the name of the module that holds the functionality (the spec plain file's name without `.plain`)
  - `func_id:` the func-id of the functionality (see `semantic-ids.md`)
- The pair `(module, func_id)` must name a functionality that exists; a pair with no match is an error
- A test plain file must not have `***definitions***`, `***implementation reqs***`, `***test reqs***`, or `***functional specs***`
- Comment lines starting with `>` are allowed, as in a spec plain file
- By convention an empty `***conformance tests***` section holds the comment `> add conformance test scenarios here`

The minimal valid file is the frontmatter and the two section markers, even on adjacent lines:

```plain
---
module: hello_world_python
func_id: display-hello-world
---

***conformance tests***
***acceptance tests***
```

## Location
- A test plain file lives under a folder that `tests-folder` in `config.yaml` names, by convention `tests` next to the `config.yaml`, at `<tests-folder>/<module>/<func_id>.plain`
- The location and the file name are convention only: the parser and regeneration read every `.plain` file under the folders that `tests-folder` in `config.yaml` names and bind each one by its frontmatter. There is no default folder; when conformance tests are enabled, `config.yaml` names `tests`
- plain-forge writes one file per functionality at `<tests-folder>/<module>/<func_id>.plain`, under the first folder `tests-folder` names. When `tests-folder` is not set, plain-forge sets it before writing: if test plain files already exist in the project, it asks the user which folder to put in `tests-folder`; otherwise it sets `tests-folder: tests`
- More than one test plain file may bind to the same functionality; their scenarios are merged, and scenario-ids must be unique across the merged set. Hand-written files may use this; plain-forge keeps one file per functionality

## Scenarios
- A scenario is a `# <scenario-id>` heading (see `semantic-ids.md`) followed by free text that says what is done and what result is expected
- A scenario body line may be prose, a `- ` bullet, or any other text, as long as it does not start with `# ` (that starts a new scenario) or with `***`
- A scenario may reference every concept visible to its module: its own definitions, its `import` modules, and the `exported_concepts` of its `requires` modules. It defines no concepts
- Scenarios are language-agnostic: they describe behavior through the observable interface (CLI, HTTP, files, UI) and never name a function, class, or file of the implementation
- A scenario tests the functionality as a black box; the generated test never imports the implementation's internals
- A scenario is a direct consequence of the functional spec: it does not contradict, narrow, or extend the behavior the spec states
- Each scenario states one concrete, checkable outcome; "works correctly" is not an outcome
- Scenario text follows `concise-specs.md`: no narration, no rationale, no step a reader would assume

## Wording
- plain-forge writes every scenario in plain English; hand-written scenarios may use any shape
- Values that matter to the check are concrete (`named "Buy milk"`, `exits with status 0`), never descriptive (`a valid name`)

## Conformance scenarios
- `***conformance tests***` holds the scenarios of the expected use of the functionality: its main path, with valid parameters, the expected caller, and the data present.
- These scenarios gate the functionality: it is done only when every conformance scenario passes
- When conformance tests are enabled for the module (its `config.yaml` has a `conformance-tests-script`), every functionality has a test plain file and should have at least one conformance scenario; an empty section is valid
- Cover the main path first, then each variant of expected use the functional spec states (another valid input shape, an optional parameter); stop when every expected behavior has one scenario
- Do not write the same scenario twice in different words; one scenario per distinct outcome

## Acceptance scenarios
- `***acceptance tests***` holds the scenarios of use that is not expected
- Acceptance scenarios are written only on the developer's explicit instruction, through a coding agent or by hand; the section may be empty
- An acceptance scenario is regenerated after the conformance tests of its functionality pass
- A scenario that needs a dependency to fail (a backend that does not respond, a database that is unavailable) is written only when `***test reqs***` let the test cause that failure, for example with a local mock of that dependency; otherwise ask the user before writing it
- The kind of use decides the section, not the number of functionalities the scenario touches (see *Scenarios across functionalities*)

## Scenarios across functionalities
- A scenario may use functionalities regenerated before the one it is bound to, for its setup or as steps of a longer path
- Such a scenario is bound to the last functionality it exercises, because the earlier ones must exist when it runs
- It goes under `***conformance tests***` when every step is expected use, and under `***acceptance tests***` when any step is not; plain-forge writes one only when the user asks for it

## Keeping test plain files in step with functional specs
- Every change to a functional spec is followed by a review of its test plain file: scenarios that no longer follow from the spec are removed or rewritten, and new behavior gets a scenario
- When a functionality is split, each new functionality gets its own test plain file; each scenario moves to the functionality it tests
- When a functionality is deleted, its test plain file is deleted
- When a functionality moves to another module, its test plain file moves to that module's folder and its `module:` key is updated
- When a func-id is renamed, `func_id:` is renamed in every test plain file bound to it and the file moves to the new conventional path

## Relation to `***test reqs***`
- `***test reqs***` of the module say how `:ConformanceTests:` and `:AcceptanceTests:` are built and run (framework, command, network policy); the scenarios say what they check
- A fact about the framework or the run command never goes into a scenario, and a scenario never goes into `***test reqs***`
