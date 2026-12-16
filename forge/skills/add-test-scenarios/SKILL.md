---
name: add-test-scenarios
description: >-
  Write or update the test plain file of one functionality: conformance
  scenarios for its expected use and, on request, acceptance scenarios for
  unexpected use. Use after a functional spec is added or changed, when a
  functionality has no conformance scenario, or when the user asks for a test
  scenario.
---

# Add Test Scenarios

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

`test-plain-files.md` owns the file skeleton, the location, what a scenario may say and which section it belongs to. `semantic-ids.md` owns scenario-ids. This skill holds the procedure.

It writes one test plain file per functionality. The regeneration engine generates one test per scenario and never invents one, so these scenarios are the only tests the functionality gets.

## When conformance tests are off

Conformance tests are enabled for a module when its governing `config.yaml` has a `conformance-tests-script` entry that points at an existing script. When they are not, write a test plain file only if the user asks for one, and say that conformance tests are off for the module.

## Workflow

1. **Identify the functionality.** Take the module and func-id from the caller or the user. If the user points at a spec by its text, find its `# <func-id>` heading.
2. **Read the context.** The functional spec, the definitions the module sees, its `***test reqs***`, and the functional specs before this one, because a scenario may rely on behavior they established.
3. **Locate or create the file.** Resolve `tests-folder` as *Location* in `test-plain-files.md` says, setting it in `config.yaml` first when it is missing. Read every `.plain` file under it whose frontmatter binds to `(module, func_id)`, so scenario-ids stay unique across them. If none exists, create it at the conventional path with the frontmatter and both sections. When the user wants the file without scenarios, go to step 8.
4. **List the outcomes the spec states.** Walk the statement line and every detail under it: the main path, and each variant, boundary, validation and error case it names. Sort each into expected use (conformance) or unexpected use (acceptance). Never add an outcome the spec does not state. If a needed outcome is missing, ask the user one question and put the answer into the functional spec first; a new functionality goes through `add-functional-specs`.
5. **Draft the scenarios.** One conformance scenario per expected-use outcome. Acceptance scenarios only when the user asks for them, or when the calling skill says the user's request covers them; never on your own. Each scenario is:
   - a `# <scenario-id>` heading, a short slug unique for this functionality;
   - one statement line that names the action and the expected result, with concrete values;
   - when that line is not enough, `- ` bullets in order: the state before the action, the one action under test, each observable result, one fact per bullet.

   `given:` / `when:` / `then:` lists are used only when the user asks for them; keep one shape per project. A scenario that spans several functionalities is written only when the user asks for it.
6. **Check what the test can cause.** An acceptance scenario that needs a dependency to fail is subject to the rule in `test-plain-files.md`. When `***test reqs***` do not let the test cause that failure, ask the user one question: add such a test req, or leave the scenario out.
7. **Run the review pass** of `concise-specs.md` over every scenario.
8. **Write the file and read it again.** Confirm the frontmatter, the section order, and that no body line starts with `# ` or `***`. A `***conformance tests***` section without scenarios holds only the comment `> add conformance test scenarios here`.
9. **Show the result.** When the user invoked this skill, show the scenarios and apply their corrections. A calling skill does its own review.

## Updating existing scenarios

`test-plain-files.md` says what happens to a test plain file when its functionality is changed, split, renamed, moved or deleted. On top of that:

- Compare every scenario with the new spec text. Remove or rewrite one that no longer follows from it, and add one for every new outcome.
- Keep the scenario-id of a scenario whose meaning is unchanged: the generated test carries it.
- After a split, write scenarios for the outcomes that ended up with none.
- Before deleting a file that holds hand-written scenarios, confirm with the user.

## Format

```plain
---
module: task-manager
func_id: add-task
---

***conformance tests***

# add-valid-task
Adding a :Task: named "Buy milk" to an empty :TaskList: shows one :Task: named "Buy milk".

***acceptance tests***

# reject-short-name
Adding a :Task: named "Go" to an empty :TaskList: is rejected.
- :App: shows the error "Name must be at least 3 characters".
- :TaskList: stays empty.
```
