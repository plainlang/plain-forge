---
name: plain-healthcheck
description: >-
  Verification gate for a ***plain project: checks `config.yaml` and test scripts, runs
  `plain-parser check`, checks what the parser cannot judge, and probes the machine for the tools
  the project needs. Returns `PASS` or `FAIL` with a fix list. Use when specs, config or test
  scripts were finalized, before regenerating, or when asked if the project or machine is ready.
---

# Plain Healthcheck

**Load the rules first.** Before you read, edit, or write any `.plain` file, invoke the `load-plain-reference` skill and read the rule files it routes you to. Skip this only if `load-plain-reference` already ran in this conversation. For a whole-project check that is the union of the rule files named in Step 4.

This is a detect, fix, re-run loop. In every step collect every failure, never stop at the first. A pass from an earlier run does not count: specs, configs and scripts drift.

It never runs a test script, regenerates code, installs a tool, or creates a script or config on its own.

## Step 1: Inventory

1. List every `.plain` file and read its frontmatter (`base`, `imports`).
2. **Top modules**: every module that is in no other module's `base`. A multi-part project (backend and frontend) has one per part.
3. List every `config.yaml` and every script under `test_scripts/`.
4. Pair each top module with its governing config: the `config.yaml` in the module's own directory, else the one at the repo root. A top module with no governing config is a failure.
5. List every test plain file: each `.plain` file with `module:` and `func_id:` frontmatter. One that lies outside every folder its config names in `tests-folder` is a failure, because nothing reads it.

Print a one-line summary: top modules with their configs, script count, test plain file count.

## Step 2: Check every `config.yaml`

1. It is valid YAML. A config without `unittests-script` is a failure when a unit-test script exists under `test_scripts/`, otherwise a **warning**.
2. Every `*-script` field (`unittests-script`, `conformance-tests-script`, `prepare-environment-script`) names a file that exists. A relative path resolves against the config file's directory; there is no other fallback.
3. All scripts of one config use one extension (`.sh` or `.ps1`) and one language stack. A project with two stacks has one config per part.
4. On Unix every script is executable.
5. `prepare-environment-script` is set only together with `conformance-tests-script`. If it stands alone, ask the user whether to add the conformance script or remove the field.
6. `conformance-tests-script` is set only together with `tests-folder` (a string or a list, resolved against the config file's directory), and every folder named there exists. There is no default folder: `plain-parser check` refuses a config without it. Offer `tests-folder: tests`.
7. A script under `test_scripts/` that no config references is a **warning**.

Auto-fixes you may apply without asking:

- `chmod +x` on a script that lacks the executable bit.
- A stale script path, when exactly one script of the same kind and language exists under another name.

Everything else goes to the user first. A missing or wrong script is fixed with `implement-test-scripts`, a missing or wrong config with `init-config-file`, and only after the user approves.

## Step 3: Parse every top module

[`plain-parser`](https://pypi.org/project/plain-parser/) parses a module with its whole `base` chain and everything it imports, so one run per top module covers the project.

1. **Find it.** Run `plain-parser --help`. If the command is not found, look in `~/.local/bin/plain-parser` (`%USERPROFILE%\.local\bin\plain-parser.exe` on Windows) and in the directory `uv tool dir --bin` prints. If it is there, use that full path and tell the user to add the directory to `PATH`. If it is nowhere, report `FAIL` with the install command (`uv tool install plain-parser` or `pipx install plain-parser`, Python 3.11 or newer). Never replace the parser by reading the files yourself.
2. **Check the version.** `plain-parser --version` must print `plain-parser 0.3.0` or later; a pre- or post-release such as `0.3.0rc1` counts. Releases before 0.3.0 reject `--version` with a usage error and exit `2`. An older or missing version cannot read the current syntax (`base:` and `imports:`): record the failure `plain-parser <version> does not read the current ***plain syntax; rs-toolkit needs 0.3.0 or newer: run uv tool upgrade plain-parser (or npx @plainlang/rs-toolkit update) and run plain-healthcheck again`, skip the rest of this step, and continue with Step 4. Never rewrite specs into an older syntax.
3. **Run it** once per top module, from that module's own directory:

   ```bash
   cd <top-module-dir> && plain-parser check <top>.plain
   ```

   Add `--config-name <name>` when the governing config is not named `config.yaml`. The parser reads the config next to the `.plain` file or in the working directory and exits `2` when it finds one in both, which running from the module's directory avoids.
4. **Read the result.** Exit `0` prints `<file>: OK`. Exit `1` prints `Error: ...` on stderr: record it verbatim against the top module. Exit `2` is a usage or config error: record it against the config.

The parser does not always report every error in one run. After each fix run it again until it prints `OK`.

It checks frontmatter, the `imports` / `base` graph (entries exist, no cycles, one fixed `base` order, no outdated `requires:` or `import:`), section headings, func-ids, concepts (defined, exported, required), that linked resources and templates resolve, and the form of test plain files (binding, both sections, unique scenario-ids, one file per functionality when `conformance-tests-script` is set). Do not repeat those checks by hand.

## Step 4: Check what the parser cannot judge

Check every module and test plain file against the rule file named in each row. The rule file is the criterion; nothing here restates it.

| Check | Rule file | A finding is |
|---|---|---|
| Every fact sits in the section that owns it | `module-structure.md` (*Section ownership*) and the rule file of each section | a failure; fix per `references/section-ownership.md` |
| List items and continuations | `bullet-continuation.md` | a failure |
| Each functionality is a `# <func-id>` heading and a body | `func-specs.md`, `semantic-ids.md` | a failure |
| Linked resources, and URLs or folder paths in spec text | `linked-resources.md` | a failure |
| A scenario sits in the wrong section of its test plain file | `test-plain-files.md` | a failure; fix with `add-test-scenarios` |
| A test plain file holds no scenario at all | `test-plain-files.md` | a **warning** that names `add-test-scenarios` |

A functional spec's size and conflicts are checked when `add-functional-specs` adds it. Run its complexity and conflict checks again only for a spec that was edited by hand since.

## Step 5: Probe the host environment

Skip this step when it already ran in this conversation and no implementation req, test req, test script or config changed since.

1. Detect the OS: `uname -s`, or `$OS` on Windows.
2. Derive the required tools from what the project says: `***implementation reqs***`, `***test reqs***`, every script under `test_scripts/`, every `config.yaml`, and `resources/`. The scripts are the executable contract: every binary a script invokes is required, even when no spec names it. Look for:
   - language toolchains and their package managers;
   - external services (database, broker, container runtime);
   - system binaries that the specs or a wrapper library rely on (`ffmpeg`, a browser for end-to-end tests);
   - drivers and accelerators the specs name;
   - a shell that matches the script extension, and `git`.
3. Do not probe anything a package manager installs: libraries, frameworks and test runners arrive when the test scripts run.
4. Probe each tool with its version command and read the real output. For a service, probe the CLI first, then whether the service answers. For an environment variable or credential, check only that it is set and never print its value.
5. Classify each result:
   - **failure**: missing, or below a version the project requires. Name the spec line or script that needs it and give the install command of this OS's own package manager.
   - **warning**: a version that differs from the one the specs name, or a service that is installed but not running.

Never install anything and never start a service. If the user accepts a missing tool, list it as a warning. `plain-parser` is already covered by Step 3.

## Fixing

1. Fix the source only: `.plain` files, `config.yaml`, `test_scripts/`. Never edit generated code (`plain_modules/` for codeplain, `plain_module/` for the rs-toolkit regeneration engine).
2. Use the skill that owns the fix:
   - a new, too complex or conflicting functional spec, or a fact that moves into `***functional specs***`: `add-functional-specs`;
   - a missing, misplaced or outdated scenario: `add-test-scenarios`;
   - a misplaced fact: `references/section-ownership.md`;
   - anything else in a `.plain` file: edit it directly, following the rule file that owns the construct.
3. Run the failed checks again. Repeat until they pass.
4. Stop and ask the user, with the offending snippet and one concrete question, when the fix is theirs to decide: renaming outdated fields, choosing between two contradicting specs, a concept whose meaning is unclear, a script or config to create. Never invent behavior.

## Step 6: Report

Put the verdict on the first line.

- **`PASS`**: `plain-parser check` printed `OK` for every top module and no failure is left. Follow with what was checked (configs, modules, test plain files, scripts, tools probed), then every warning.
- **`FAIL`**: a numbered list of every unresolved problem, each with the file it applies to, the concrete issue, and the decision or command the user needs.
