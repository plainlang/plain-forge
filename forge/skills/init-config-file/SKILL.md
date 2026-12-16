---
name: init-config-file
description: >-
  Write or update the config.yaml of a ***plain project: test script paths,
  tests folder, template directory and build folders, one file per part of the
  project. Use when a project has no config.yaml, when a test script, the tests
  folder or the template directory was added or changed, or when the user asks
  to rebuild the config.
---

# Init Config File

The only writer of `config.yaml`. The regeneration engines and `plain-parser` read that file to find the test scripts, the test plain files, the import modules and the output folders.

This skill records what the project already has. It writes no test script (`implement-test-scripts` does) and never guesses a value: a key nobody decided is left out, and the reader uses its default.

## Valid keys

Only these keys are valid. They use dashes. An existing file may spell `template_dir`: read it, and write `template-dir`.

A relative path resolves against the folder of the config file. An absolute path or a `~` path is used as it is.

| Key | Value | Include when |
|---|---|---|
| `unittests-script` | path | the part has a unit-test script |
| `conformance-tests-script` | path | the part has a conformance-test script |
| `tests-folder` | path or list of paths | the part has, or is about to get, test plain files. Mandatory with `conformance-tests-script`: `plain-parser check` refuses the config without it. No default exists; use `tests`. |
| `prepare-environment-script` | path | the part has a prepare-environment script and `conformance-tests-script` is set |
| `test-script-timeout` | seconds, default `120` | the user changed it |
| `template-dir` | path | the part has import modules or a template folder, usually `template` |
| `build-folder` | folder name, default `plain_modules` | the user chose another name. Never the value of `build-dest`. |
| `build-dest` | folder name, default `dist` | always. Write `dist` unless the user chose another folder. |

Never write a secret or a per-run option into `config.yaml`. API keys and tokens belong in environment variables.

## One config per part

A part is a set of modules with its own language and its own test scripts.

- One stack: one `config.yaml`, in the folder of the top modules.
- Several stacks, for example a Python backend and a React frontend: one `config.yaml` per part, next to that part's top module (`backend/config.yaml`, `frontend/config.yaml`). A config names only the scripts of its own stack.

With more than one part, tell the user the planned files before writing.

## Steps

1. **Inventory.** Find the top modules: the `.plain` modules that are in no other module's `base`. Assign each to a part. For each part list its scripts under `test_scripts/`, its template folder and the folder of its test plain files. Read an existing `config.yaml`; keep a key that is not in the table only when the user approves.
2. **Assemble** the keys of each part from the table.
   - A prepare-environment script without a conformance-test script is an error. Stop and ask the user whether to add the conformance script with `implement-test-scripts` or to drop the prepare script.
   - A part with no script yet still gets a config. When `capture` or a new project calls this skill first, write `tests-folder: tests`, `template-dir: template` and `build-dest: dist`, and add the script keys once the scripts exist.
3. **Write** one key per line, in the order of the table, with no comments. Running the skill again on an unchanged project gives the same bytes.
4. **Check** that every script path resolves to a file and that `build-folder` differs from `build-dest`.
5. **Report** the files written. When another skill called this one, return to it. Otherwise invoke `plain-healthcheck`, which decides whether the project is ready to regenerate.

## Example

One Python part with conformance tests and a prepare script:

```yaml
unittests-script: test_scripts/run_unittests_python.sh
conformance-tests-script: test_scripts/run_conformance_tests_python.sh
tests-folder: tests
prepare-environment-script: test_scripts/prepare_environment_python.sh
template-dir: template
build-dest: dist
```

In a project with several parts, a shared template folder is one level up: `template-dir: ../template`.
