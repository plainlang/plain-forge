# Conformance and prepare-environment scripts

Both keep the contract of `SKILL.md`. This file holds what they add to it.

## How the engines call them

- **codeplain** calls the conformance script once per functionality, with that functionality's folder (`plain_modules/<module>/tests/<func-id>`) as the tests folder. After each new functionality it calls it again for every earlier one. A module with N functionalities means about N calls per regeneration. A configured prepare script runs once before them.
- **The rs-toolkit regeneration engine** runs the scripts the test reqs link, with `plain_module/code` and `plain_module/tests`.

So the conformance script accepts any tests folder and never relies on its name.

## Pick the conformance variant

| The project has a prepare script | Variant | The conformance script |
|---|---|---|
| no | install-inline | copies the build, installs, runs the tests and cleans up, on every call |
| yes | activate-only | attaches to the working folder the prepare script filled, and runs the tests |

Find the prepare script in `test_scripts/`, or where `prepare-environment-script` of `config.yaml` points. When the caller did not decide whether the project gets one, ask the user. Recommend it when the install is slow or the module has many functionalities, because install-inline pays the install on every call.

A variant that does not match breaks the run. Install-inline next to a prepare script wipes what prepare built. Activate-only without a prepare script finds no environment.

## The conformance script

1. Check both arguments and the toolchain. Exit `69` when one is missing.
2. Resolve the tests folder to an absolute path before any change of directory, and use only the resolved value afterwards:
   - Bash: `case "$2" in /*) TESTS="$2" ;; *) TESTS="$(pwd)/$2" ;; esac`
   - PowerShell: `if (-not [System.IO.Path]::IsPathRooted($ConformanceTestsFolder)) { $ConformanceTestsFolder = Join-Path (Get-Location) $ConformanceTestsFolder }`
3. Get into a working folder that has the dependencies:
   - **install-inline:** steps 2 to 4 of the unit script. Copy only the build folder.
   - **activate-only:** derive the working folder exactly as the prepare script does. Check that it exists and that it holds the dependency location of the table below. When either is missing, print `prepared environment missing: run prepare_environment_<lang> first` and exit `69`. Never install instead. Then change into it and activate the environment. Register no cleanup: the prepare script owns this folder, and the next call needs it.
4. Run the test command from the working folder, pointed at the resolved tests folder. Read the tests in place. When the tool can only write next to them, as Maven does with `target/`, copy them to a second temp folder first, as `assets/run_conformance_tests_java.sh` does.
5. Exit `1` when the runner reports that it ran no test. Many runners pass an empty test set, and the engine would read that as a success.
6. Otherwise exit with the code of the test command.

Use the framework and command the `:ConformanceTests:` requirements name.

## The prepare script

It serves the conformance script only. The unit script never uses it.

1. Check the argument and the toolchain, in the version the conformance script checks. Exit `69` when one is missing.
2. Remove the working folder and create it again. Register no cleanup: the filled folder is what this script delivers.
3. Copy the content of the build folder into it and change into it.
4. Install the dependencies. For a compiled language also build, so that the conformance script does not compile again. Exit `69` on any failure: a half-prepared environment is not usable.
5. Print how long step 4 took. That number shows whether the script pays off.

It runs no test.

## What the two scripts must share

- The working folder path.
- The dependency location inside it.
- The toolchain version.
- The place of the build artifact. For Java, the build is installed into the same `.m2`.

After writing or changing either script, run `prepare_environment_<lang> <build> && run_conformance_tests_<lang> <build> <tests>`. A "prepared environment missing" error right after a successful prepare means they disagree on one of the four.

## Adding a prepare script to an install-inline project

Convert the existing conformance script to activate-only in the same change:

- Remove the block that copies the build, the install and the cleanup.
- Add the two checks of step 3.
- Keep the activation, the test run, the no-test check and the exit codes.

## Per language

The paths are relative to the working folder.

| Language | Dependencies live in | Prepare command | Activate (activate-only) | Conformance test command | Runner ran no test |
|---|---|---|---|---|---|
| Python | `.venv` (check `.venv/bin/activate`) | `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install -r requirements.txt` | `source .venv/bin/activate` | `python -m unittest discover -b -s "$TESTS"` or `pytest "$TESTS"` | `Ran 0 tests in`; pytest exits `5` |
| Node.js | `node_modules` | `npm ci` | nothing | `npx jest --rootDir "$TESTS"` | `No tests found` |
| Java | `.m2` | `mvn -Dmaven.repo.local="$PWD/.m2" install -DskipTests` | `MAVEN_LOCAL_REPO="$PWD/.m2"` | `mvn -f "$TESTS/pom.xml" -Dmaven.repo.local="$MAVEN_LOCAL_REPO" test` | fails by itself |
| Go | `.gocache` | `GOMODCACHE="$PWD/.gocache" go mod download`, then `go build ./...` | `export GOMODCACHE="$PWD/.gocache"` | `go test "$TESTS/..."` | `no test files` |
| Rust | `.cargo` | `CARGO_HOME="$PWD/.cargo" cargo build --tests` | `export CARGO_HOME="$PWD/.cargo"` | `cargo test --manifest-path "$TESTS/Cargo.toml"` | `running 0 tests` |

For install-inline, the install is the prepare command of the same row.
