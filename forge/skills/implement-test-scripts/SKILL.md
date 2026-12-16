---
name: implement-test-scripts
description: >-
  Generate the test scripts of a ***plain project under test_scripts/: the
  unit-test runner, the conformance-test runner and the optional
  prepare-environment script, for any language, in Bash or PowerShell. Use when
  a project needs a test script for a new language or stack, or an existing
  test script must change.
---

# Implement Test Scripts

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation.

Writes one or more of these scripts. The caller or the user says which kinds; if nobody did, ask.

| Kind | File in `test_scripts/` | Arguments | What it does |
|---|---|---|---|
| unit | `run_unittests_<lang>` | `<build_folder>` | runs the unit tests that sit in the build folder |
| conformance | `run_conformance_tests_<lang>` | `<build_folder> <conformance_tests_folder>` | runs the tests of the second folder against the build |
| prepare | `prepare_environment_<lang>` | `<build_folder>` | optional: installs once what the conformance script then reuses |

`<lang>` is a short id of the language or stack (`python`, `java`, `node`, `golang`). The extension is `.sh` or `.ps1`.

For a conformance or prepare script, read `references/conformance.md` before writing. The unit script is always self-contained: it installs its own dependencies and never uses what a prepare script built.

## 1. Decide

- **Shell.** `.sh` on macOS, Linux and WSL, `.ps1` on native Windows. Write both when the project is used on both. Never write one script that serves both shells.
- **Language, test framework, dependency manifest.** Take them from the `:UnitTests:` and `:ConformanceTests:` requirements of the specs. Ask only when they do not say.
- **Sibling scripts.** Read the scripts already in `test_scripts/`, so that the new one uses the same toolchain version and the same paths.

## 2. The contract of every script

The regeneration engine runs these scripts and acts on the exit code. The user runs them by hand too.

- **Arguments are paths, absolute or relative.** Never join a raw argument to another path: an absolute argument then gives a doubled path such as `/project//abs/build`.
- **Working folder.** `<temp>/<lang>_<basename of the build folder>`:
  - Bash: `/tmp/<lang>_$(basename "$1")`
  - PowerShell: `Join-Path ([System.IO.Path]::GetTempPath()) "<lang>_$(Split-Path $BuildFolder -Leaf)"`
- **The arguments are read-only.** The build folder is the engine's generated output, and anything written into it corrupts the next regeneration. Copy its content into the working folder, change into the working folder, and write only there: dependencies, caches, build output, test reports. When a tool writes next to its input by default, pass it an output folder inside the working folder.
- **Dependencies stay in the working folder**, never in a global cache (`~/.m2`, `~/.cargo`, the system `pip`). Give the same flag or variable to the install command and to the test command, or the test command falls back to the global cache.
- **Exit codes**, the same in `.sh` and `.ps1`:
  - `0`: the tests passed.
  - `69`: the script could not do its job: a missing toolchain, and in a conformance or prepare script also a missing argument, a working folder it cannot enter, or an environment it cannot create. It marks a failure that no change of the generated code can fix.
  - `1` and `2`, unit script only: a missing argument, and a working folder it cannot enter.
  - any other code: the code of the test command, or of the dependency install that failed. The engine reads it as a failure of the generated code.
- **Cleanup.** Register the removal of the working folder before the first write (`trap 'rm -rf "$WORKING_FOLDER"' EXIT` in Bash, `finally` in PowerShell), so a failed run also removes it. `references/conformance.md` names the two scripts that must not clean up.
- **Output.** Print the toolchain version and its path, the resolved folders, every command before it runs, and a last line with the test command and its exit code. Never hide the output of the install or of the tests: it is all the engine and the user have to diagnose a failure.

## 3. The unit script

1. Check the toolchain, with the version when the specs require one, and exit `69` when it is missing. Check the argument and exit `1` when it is missing.
2. Create the working folder empty and register its cleanup.
3. Copy the content of the build folder into it and change into it. Exit `2` when that fails.
4. Install the dependencies into the working folder. When the install fails, exit with its code and do not run the tests.
5. Run the test command and exit with its code.

Use the test framework and command the `:UnitTests:` requirements name. These are the usual choices:

| Language | Dependencies live in | Install | Unit test command |
|---|---|---|---|
| Python | `.venv` | `python3 -m venv .venv`, then `.venv/bin/pip install -r requirements.txt` | `.venv/bin/python -m pytest` |
| Node.js | `node_modules` | `npm ci` | `npm test` |
| Java | `.m2` | none, the test command resolves them | `mvn -Dmaven.repo.local="$PWD/.m2" test` |
| Go | `.gocache` | `GOMODCACHE="$PWD/.gocache" go mod download` | `GOMODCACHE="$PWD/.gocache" go test ./...` |
| Rust | `.cargo` | `CARGO_HOME="$PWD/.cargo" cargo fetch` | `CARGO_HOME="$PWD/.cargo" cargo test` |
| Flutter | `.pub-cache` | `PUB_CACHE="$PWD/.pub-cache" flutter pub get` | `PUB_CACHE="$PWD/.pub-cache" flutter test` |

## 4. Reference scripts

`assets/` holds working scripts. Read the closest one before writing and translate it to the target language and shell.

| Kind | Assets |
|---|---|
| unit | `run_unittests_java.sh`, `run_unittests_python.sh`, `run_unittests_python.ps1`, `run_unittests_golang.ps1`, `run_unittests_flutter.ps1`, `run_unittests_react.ps1` |
| conformance | `run_conformance_tests_java.sh`, `run_conformance_tests_python.sh`, `run_conformance_tests_python.ps1`, `run_conformance_tests_golang.ps1`, `run_conformance_tests_cypress.ps1` |
| prepare | `prepare_environment_java.sh`, `prepare_environment_python.sh` |

Where an asset differs from the contract above, the contract wins.

## 5. Finish

1. Save the script to `test_scripts/` and `chmod +x` a `.sh`. A `.ps1` needs no such step; when the execution policy blocks it, tell the user about `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and leave it out of the script.
2. Invoke `init-config-file`, so that `config.yaml` names the script.
3. Link the script from the specs, once. `rules/impl-reqs.md` shows the link of a unit script, `rules/test-reqs.md` the links of a conformance and a prepare script, and `rules/linked-resources.md` what a link may point at.
4. Run the script with no argument and confirm it exits with the setup-error code of its kind. When generated code already exists, also run it against that code: `plain_modules/<module>/code` from codeplain, `plain_module/code` from the rs-toolkit regeneration engine.

## Pitfalls

- A path built from a raw argument. The usual symptom is "folder does not exist" or `Start directory is not importable` on a path that holds the project root twice.
- A dependency folder, cache or test report written into the build folder or the tests folder.
- A test run that follows a failed install. Its errors look like test failures.
- A conformance script whose variant does not match the project, or a prepare script that cleans up. See `references/conformance.md`.
