---
name: regenerate-module
description: >-
  rs-toolkit regeneration engine behind the `regenerate` skill. Regenerates
  working, tested code from a .plain module, its base modules and the modules
  it imports, in dependency order, writing implementation code to
  plain_module/code/, conformance tests to plain_module/tests/, and the target
  module's output to the build-dest folder from config.yaml (dist/ by
  default). Never pick this skill for a user request to regenerate, render,
  build, or implement a spec: those go to `regenerate`.
  Use when the `regenerate` skill invokes it.
user-invocable: false
---

# Skill instructions

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

When starting each step or substep, report with a message "Starting Step <Step_ID>: <Description>".

Do every step yourself. Never hand any step to a subagent, Agent/Task tool or workflow. Module count or spec size are not exceptions.

## Step 0: Python interpreter

`<skill_folder>` is the absolute path of the directory holding this `SKILL.md`. Resolve it now and reuse it everywhere in this skill where `<skill_folder>` is used:
  * On Claude Code it is `${CLAUDE_SKILL_DIR}`; on other agents derive it from the location this skill was loaded from.
  * Never reach a file inside this skill by a relative path.

`<python>` is required Python 3.8 or newer. Resolve it now and reuse it everywhere in this skill where `<python>` is used. Try these candidates one at a time, in this order, and stop at the first one whose output contains a `python:` line - its interpreter is `<python>`. Do not run the remaining candidates once one has succeeded, and do not run them in parallel:
1. `python3 -c "import sys; sys.version_info >= (3, 8) and print('python: %d.%d.%d' % sys.version_info[:3])"`
2. `py -3 -c "import sys; sys.version_info >= (3, 8) and print('python: %d.%d.%d' % sys.version_info[:3])"`
3. `python -c "import sys; sys.version_info >= (3, 8) and print('python: %d.%d.%d' % sys.version_info[:3])"`

Report the Python tool and version you settled on. If none of the three prints a `python:` line, Python 3.8 or newer is a missing dependency: abort the regeneration and report it.

## Step 1: Introduction, inputs and outputs

Your mission is to implement software code as defined by .plain specifications (specs).
To understand the specs language, invoke the `load-plain-reference` skill for the task "regenerating code from specs" and read the rule files it routes you to. Those rules are the only description of the language: never guess at syntax they do not cover.
Where a rule or reference names a location for generated output (`plain_modules/`), the locations in this skill apply instead.
When a requirement names a test script (for example one under `test_scripts/`), run that script as written: pass `plain_module/code` as its build folder and, if it takes one, `plain_module/tests` as its conformance tests folder.

Input arguments are:
* <TargetModule> which is the filename of the module spec to regenerate from.

Inputs artifacts are:
* specs of <TargetModule>, its base modules and the modules it imports, including referenced files inside the specs.
* the test plain files of those modules, holding the test scenarios of every :plainFunctionality:. They live in `<tests-folder>`: the `tests-folder` value of the `config.yaml` in the folder of <TargetModule>, resolved against that folder when relative. It names exactly one folder. Without that file or key it is the `tests` folder in the folder of <TargetModule>. Every module in the :RegenerationPlan: reads its test plain files from there, regardless of where its own spec lives.

Generated artifacts are:
* :RegenerationPlan: is a table listing all the modules for regeneration and current regeneration state. :RegenerationPlan: lives in `./.rs-toolkit/regeneration-plan.md`.
* :plainImplementationCode: lives under `./plain_module/code`. Every module is regenerated into this same folder, each building on top of the previously regenerated ones.
* :ConformanceTests: and :AcceptanceTests: live under `./plain_module/tests`.
* Internal working files (dependencies, per-module requirements) live under `./.rs-toolkit`.
* The final copy of :plainImplementationCode: lives in `<build-dest>`: the `build-dest` value of the `config.yaml` in the folder of <TargetModule>, resolved against that folder when relative. Without that file or key it is `./dist`. If `<build-dest>` already holds anything other than the output of an earlier regeneration, stop and ask the user, because the final copy deletes it.

### Available tools and paths

`<python>` is the interpreter resolved in Step 0 - always run them with it, and never through a shell of your own, so the same command line works on macOS, Linux and Windows alike.

`scripts/plain_sections.py` extracts one section out of any number of specs and prints it to stdout:
  `<python> "<skill_folder>/scripts/plain_sections.py" [--include-filename] [--output <path>] <section> <spec.plain> [<spec.plain> ...]`
  * `<section>` is one of `defs`, `impl-reqs`, `test-reqs`, `func-specs`, `conf-tests`, `acc-tests`, `all`.
  * `--output <path>` writes the result to `<path>`.
  * Always gather sections with this script - never transcribe or summarize them by hand.

`scripts/test_scenarios.py` prints the test scenarios of one module to stdout, grouped by func-id in regeneration order:
  `<python> "<skill_folder>/scripts/test_scenarios.py" --tests-folder "<tests-folder>" <module.plain>`
  * It binds every test plain file under `<tests-folder>` to its :plainFunctionality: by the file's `module:` and `func_id:` frontmatter.
  * Its output is the complete list of :ConformanceTests: and :AcceptanceTests: for the module.
  * Always gather scenarios with this script - never transcribe or summarize them by hand.

## Step 2: Prepare the :RegenerationPlan:

Find and read the frontmatter of <TargetModule> and of every module reached through its `base:` and `imports:` fields, following them through each module in turn. Each value is one module name or a list of names.

Check every one of these modules, not only <TargetModule>, for the outdated fields `requires:` and `import:`. If any module has one, stop before writing the :RegenerationPlan:. For each such module and field, report the same text plain-parser gives:
* when the module has only the outdated field: ``Plain syntax error: Module '<name>' uses `<old>:`, an outdated format. Rename it to `<new>:`.``
* when it also has the new field: ``Plain syntax error: Module '<name>' declares both `<old>:` and `<new>:`. Merge the entries into `<new>:` and remove the outdated `<old>:` key.``

Here `requires` is renamed to `base` and `import` to `imports`. Then offer to rename the fields, and run regenerate again once they are renamed.

Ensure there are no loops in the dependency graph of modules. If there are, abandon the work and describe the error (loop).

Prepare the optimal order for regenerating <TargetModule> and all its base modules based on the dependency graph.

Prepare a :RegenerationPlan: : List all the modules to be regenerated in the planned regeneration order in the example format from `<skill_folder>/references/regeneration-plan.md` and write it to :RegenerationPlan: file (overwrite if already exists).

### Step 2.1: Linked images

Open every image linked from the specs or test plain files of these modules. If you cannot see what one shows, stop the regeneration and report the link, its module and the reason. Never guess what an image shows.


## Step 3: Verifying the environment

If any dependency is missing - DO NOT INSTALL ANYTHING, but do:
* immediately abort the regeneration
* report with message listing missing dependencies.

### Step 3.1: Dependencies

Report with a message "Step 3.1: Dependencies".

Gather all :plainImplementationReqs: and :plainTestReqs: from all specs of the modules to be regenerated:
* `<python> "<skill_folder>/scripts/plain_sections.py" --include-filename impl-reqs <all specs to regenerate from>`
* `<python> "<skill_folder>/scripts/plain_sections.py" --include-filename test-reqs <all specs to regenerate from>`

Write a list of all the required dependencies for implementation and for tests into `.rs-toolkit/dependencies.md` file. Verify all the dependencies are present and update the list.

Report with a message showing the `.rs-toolkit/dependencies.md`.


## Step 4: Regeneration

Regenerate every module yourself - never delegate any module to a subagent, Agent/Task tool or workflow.

Before regenerating the first module, create the folders `plain_module/code`, `plain_module/tests` and `.rs-toolkit` (skip any that already exist).

Load the :RegenerationPlan: and for every module follow precisely the steps:

### Step 4.1: Specs, reqs, test scenarios
Report with a message "Step 4.1: Loading specs, collecting reqs and test scenarios for: <module> + <base-and-imported-modules>".

Run the command with helper script, where <specs> are the module's spec followed by the specs of its imported and base modules:
`<python> "<skill_folder>/scripts/plain_sections.py" --include-filename all <specs>`
The output of this command is all the specs needed to regenerate this module. Each spec's content follows a `## <path>` heading naming its file. Regenerate only the :plainFunctionality: under the heading of <module>'s own spec: the content under the other headings is context, and the functionalities there are already regenerated.

Run command to collect all the test scenarios of the <module>:
`<python> "<skill_folder>/scripts/test_scenarios.py" --tests-folder "<tests-folder>" <module.plain>`
* If the script exits 1, abort the regeneration and report its message.
* Repeat every warning of the script to the user.

Write the lists of requirements using the helper script, where <specs> are module's spec plus the specs of its imported modules:
* impl. reqs: `<python> "<skill_folder>/scripts/plain_sections.py" impl-reqs <specs> --output .rs-toolkit/<module>/impl-reqs.md`
* test reqs: `<python> "<skill_folder>/scripts/plain_sections.py" test-reqs <specs> --output .rs-toolkit/<module>/test-reqs.md`
Both lists hold the requirements verbatim - never paraphrase, reorder or drop any of them.

### Step 4.2: Implement code and tests
Report with a message "Step 4.2: Implementation of <module>".

All the implementation code must be put in the self-contained `plain_module/code` folder. Nothing outside of `plain_module` and `.rs-toolkit` folders can be touched during this step.

Implement all :plainFunctionality: of <module> specs while respecting all the requirements written in `.rs-toolkit/<module>/impl-reqs.md`.

Implement :UnitTests:.

Implement :ConformanceTests: and :AcceptanceTests: from the test scenarios of Step 4.1, respecting the test requirements in `.rs-toolkit/<module>/test-reqs.md`:
* Write exactly one test per test scenario from Step 4.1 into the `plain_module/tests` folder, with the scenario-id in the test name.
* Write the :AcceptanceTests: of a :plainFunctionality: after its :ConformanceTests: pass.
* Write no test for a :plainFunctionality: marked `> no test plain file` or `> no test scenarios`.

### Step 4.3: Tests verification
Report with a message "Step 4.3: Tests verification of <module>".

If any tests are failing, go back to the implementation step (4.2), debug it and fix implementation code:
* Run and verify all :ConformanceTests: and :AcceptanceTests: are passing.
* Run and verify all :UnitTests: are passing.

### Step 4.4: Reqs verification
Report with a message "Step 4.4: Reqs verification of <module>".

Read the list `.rs-toolkit/<module>/impl-reqs.md` and for every item:
* Review if the implementation respects it.
* Add checkbox with checked/unchecked status to the item.

Read the list `.rs-toolkit/<module>/test-reqs.md` and for every item:
* Review if the :ConformanceTests: and :AcceptanceTests: respect it.
* Add checkbox with checked/unchecked status to the item.

IMPORTANT: if any requirement list item is not passing, go back to the implementation (step 4.2), debug and fix it in the code.


When all 4.x steps are done, continue with regenerating the next module until no more modules are left.

## Step 5: Finalize and report

When all modules are regenerated do:
- remove installed dependency artifacts (e.g. `node_modules/`, `.venv/`, `__pycache__/`, vendored packages) in `plain_module/code`, but keep the dependency manifests and lock files so dependencies can be reinstalled later.
- make the `<build-dest>` folder an exact copy of the `plain_module/code` folder. `--mirror` deletes from `<build-dest>` whatever `plain_module/code` does not hold, so nothing from an earlier regeneration is left behind:
  `<python> "<skill_folder>/scripts/copy_folder.py" --mirror plain_module/code "<build-dest>"`
- prepare a short report on the :plainImplementationCode: and :ConformanceTests:, naming every :plainFunctionality: that was regenerated without :ConformanceTests:
- present commands to run tests (unit and/or conformance tests)
- present the command to run the regenerated <TargetModule>
