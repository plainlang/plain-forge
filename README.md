# rs-toolkit

rs-toolkit (regenerative software toolkit) brings regenerative software to your AI coding agent.

In regenerative software the specs are the source of truth. The code is regenerated from them and never edited by hand. rs-toolkit gives your agent two core abilities:

- **Capture**: turn existing code into [***plain](https://plainlang.org) specs.
- **Regenerate**: turn the specs into working, tested code.

It also helps you write new specs and keep them healthy. It works with Claude Code, Codex, GitHub Copilot, ForgeCode, OpenCode and any agent that reads a standard skills directory.

## What rs-toolkit does

rs-toolkit is a set of skills that your agent runs. Start with the path that fits your project.

### Brownfield: make existing code regenerative

1. `capture` reads a part of your codebase (a component, a layer or the whole app) and writes the specs and test scenarios for it.
2. `regenerate` rebuilds the code from those specs. The goal is a drop-in replacement for the original.

From then on you change the specs and regenerate. The next two sections apply to a captured project too.

### Greenfield: set up a new project

- `forge-plain` interviews you one question at a time about the product, the tech stack and the testing. It writes complete specs, the test scripts and `config.yaml`.
- `init-plain-project` is the quick option. It scaffolds an empty project with no interview, and you add features one by one with `add-feature`.

### Validate and maintain the specs

- `add-feature` adds one feature to an existing project.
- `plain-healthcheck` checks that the project is ready to regenerate. It returns `PASS` or `FAIL` with a list of fixes.
- `debug-specs` traces a bug in the generated code back to the spec that caused it and fixes the spec.

### Regenerate the project from the specs

`regenerate` builds the code and the tests from a `.plain` module. It uses the built-in regeneration engine.

## Installation

```bash
npx @plainlang/rs-toolkit install
```

`install` asks for an agent and a scope. You can also pass both as flags:

```bash
npx @plainlang/rs-toolkit install --agent claude --scope project
```

| `--agent` | Project dir | Global dir |
|-----------|-------------|------------|
| `claude` | `.claude/` | `~/.claude/` |
| `codex` | `.agents/` | `~/.agents/` |
| `copilot` | `.agents/` | `~/.agents/` |
| `forgecode` | `.forge/` | `~/forge/` |
| `opencode` | `.opencode/` | `~/.config/opencode/` |
| `universal` | `.agents/` | `~/.agents/` |

| `--scope` | Installs into |
|-----------|---------------|
| `project` | the current folder, for this project only |
| `global` | your home directory, for every project |

`install` writes these into the agent directory:

```
<agent-dir>/
  skills/                    # every rs-toolkit skill
  rules/rs-toolkit.md        # a short pointer to the load-plain-reference skill
  .rs-toolkit/manifest.json  # the list of files rs-toolkit wrote
```

`install` refuses to run when rs-toolkit is already in the target directory. Use `update` instead.

`install` also installs [`plain-parser`](https://pypi.org/project/plain-parser/), the tool `plain-healthcheck` uses to validate `.plain` files. It uses [uv](https://docs.astral.sh/uv/) and installs uv first if it is missing. plain-parser lands in `~/.local/bin`. If that folder is not on your `PATH`, `install` prints the line to add. rs-toolkit needs plain-parser 0.4.0 or newer, and `install` and `update` upgrade an older one. Pass `--skip-plain-parser` to skip this step.

### How the rules get applied per agent

The rules for writing `.plain` files ship inside the `load-plain-reference` skill. It loads only the rules the current task needs. `rules/rs-toolkit.md` tells the agent to invoke that skill when it works on `.plain` files.

| Agent | How the pointer is picked up |
|-------|------------------------------|
| Claude Code | Loaded automatically from `.claude/rules/` when Claude reads or edits a `.plain` file. |
| OpenCode | rs-toolkit adds a rules glob to the `instructions` array in `opencode.json` (`./opencode.json` or `~/.config/opencode/opencode.json`). |
| ForgeCode | rs-toolkit adds a marked pointer block to `AGENTS.md` (`./AGENTS.md` or `~/forge/AGENTS.md`). |
| Codex, GitHub Copilot, universal | Nothing extra. The agent finds the `load-plain-reference` skill on its own. |

rs-toolkit merges into an existing `opencode.json` or `AGENTS.md` and leaves the rest of the file intact. `uninstall` removes only its own glob or block.

### Update

```bash
npx @plainlang/rs-toolkit@latest update
```

`update` finds every rs-toolkit install in the current folder and in your home directory and refreshes each one. An install that is already up to date is left alone.

`update` also removes files that rs-toolkit no longer ships. It asks before it deletes each one. Pass `--yes` to skip the questions. Without a terminal and without `--yes`, nothing is deleted. It only ever removes files listed in the manifest, so your own skills and third-party skills are never touched.

An old install without a manifest is refreshed without removing anything, and gets a manifest for later updates.

### Uninstall

```bash
npx @plainlang/rs-toolkit uninstall
```

`uninstall` deletes exactly the files in the manifest, the rules wiring and any directory left empty. By default it removes every agent's install in the current folder. Narrow it with `--agent <name>`, or use `--scope global` for your home directory:

```bash
npx @plainlang/rs-toolkit uninstall --agent claude --scope global
```

An install without a manifest is not removed, because rs-toolkit cannot tell which files are its own. Run `update` first, then `uninstall`.

### Migrating from plain-forge

rs-toolkit was previously named `plain-forge`. To migrate an old install, run:

```bash
npx @plainlang/rs-toolkit@latest update
```

`update` refreshes the install, removes the files that no longer ship and moves the manifest from `.plain-forge/` to `.rs-toolkit/`.

## Usage

### Prerequisites

1. Open your project folder in your AI coding agent.
2. Check that the rs-toolkit skills are available in the session.
3. For `plain-healthcheck`: plain-parser 0.4.0 or newer. `install` sets it up. To install it yourself, run `uv tool install plain-parser`.
4. For `regenerate`: Python 3.8 or newer.

### Capture an existing project

1. Invoke `capture` and name what to capture: a component, a layer or the whole app.
2. Confirm the capture plan. It shows the modules rs-toolkit is going to write.
3. rs-toolkit writes the specs and the test scenarios.
4. [Regenerate](#regenerate) the code.

### Start a new project

1. Invoke `forge-plain`.
2. Answer the questions. rs-toolkit writes the `.plain` files as you go.
3. [Regenerate](#regenerate) the code.

For a lighter start, invoke `init-plain-project` and then add features one by one.

### Add a feature

1. Invoke `add-feature`, or describe the feature to your agent.
2. Answer the questions. rs-toolkit updates the specs and runs `plain-healthcheck`.
3. [Regenerate](#regenerate) the code.

### Regenerate

```
/regenerate <module>.plain
```

Pass the top module, the one that no other module uses as its `base`. `forge-plain` names it when it finishes.

`regenerate` runs the built-in regeneration engine. It is open source and runs inside your agent. It regenerates the module and every module it depends on, in dependency order, and writes:

- the code and the unit tests to `plain_module/code/`
- the conformance tests to `plain_module/tests/`
- the final output to `dist/`
- its working files to `.rs-toolkit/`

The regeneration engine is updated together with rs-toolkit. If [codeplain](https://codeplain.ai) is installed too, `regenerate` asks which engine to use.

### Debug

1. Invoke `debug-specs` and describe the bug or the failing test.
2. rs-toolkit traces the problem back to the spec that caused it and fixes the spec.
3. [Regenerate](#regenerate) the code.

> **Important:** Never edit the generated code or tests. The next regeneration overwrites them. Fix the spec and regenerate.

## Available skills

### Core workflow

| Skill | Description |
|-------|-------------|
| `capture` | Turn existing code into specs |
| `regenerate` | Regenerate code from a `.plain` module |
| `forge-plain` | Guided interview that writes the specs of a new project |
| `init-plain-project` | Scaffold an empty project, no interview |
| `add-feature` | Add one feature to an existing project |
| `debug-specs` | Trace a bug back to the specs and fix them |

### Spec authoring

| Skill | Description |
|-------|-------------|
| `add-functional-spec` | Add one functional spec |
| `add-functional-specs` | Add several functional specs in one pass |
| `add-implementation-requirement` | Add an implementation requirement |
| `add-test-requirement` | Add a test requirement |
| `add-concept` | Define a concept |
| `add-test-scenarios` | Write the test scenarios of a functionality |
| `add-resource` | Link an external file (schema, API spec) to a spec |
| `add-template` | Create or include a reusable Liquid template |

### Modules

| Skill | Description |
|-------|-------------|
| `create-import-module` | Create a shared module of definitions and requirements |
| `create-module-with-base` | Create a module that builds on another module |
| `refactor-module` | Split a large module into smaller ones |
| `consolidate-concepts` | Move scattered concepts into one shared module |

### Validation and quality

| Skill | Description |
|-------|-------------|
| `plain-healthcheck` | Check that the project is ready to regenerate |
| `analyze-func-specs` | Find conflicts in a batch of specs |
| `analyze-2-func-specs` | Legacy: check two specs for a conflict |
| `analyze-if-func-spec-too-complex` | Check a spec against the 200-line limit |
| `break-down-func-spec` | Split a spec that is too complex |
| `resolve-spec-conflict` | Resolve a conflict between two specs |
| `resolve-section-ownership` | Move each fact to the section that owns it |

### Setup and environment

| Skill | Description |
|-------|-------------|
| `init-config-file` | Write the project's `config.yaml` |
| `check-plain-env` | Check the machine for the tools the project needs |
| `check-rs-toolkit-version` | Check that rs-toolkit is up to date |
| `implement-unit-testing-script` | Generate the unit-test script for a language |
| `implement-conformance-testing-script` | Generate the conformance-test script for a language |
| `implement-prepare-environment-script` | Generate the one-time setup script for a language |

### Internal

| Skill | Description |
|-------|-------------|
| `load-plain-reference` | Load the authoring rules the current task needs |
| `regenerate-module` | The built-in regeneration engine. Always run it through `regenerate` |

## Repository structure

`forge/` is the single source of truth. The CLI copies it into the agent directory as it is. There is no build step.

```
forge/
  skills/                    # all skills, including the regeneration engine (regenerate-module)
  rules/                     # rs-toolkit.md, the pointer to load-plain-reference

bin/
  cli.mjs                    # the CLI: install, update, uninstall
  python-tools.mjs           # installs or upgrades uv and plain-parser
  download-uv.mjs            # downloads uv on hosts without curl or wget

scripts/
  deploy.sh                  # publishes a release to npm from a workstation

test/
  cli.test.mjs               # tests for the CLI
  python-tools.test.mjs      # tests for the uv and plain-parser step
  regenerate-module.test.mjs # runs the Python suites below from npm test
  regenerate-module/         # Python tests for the regeneration engine's scripts
```

Run the tests with `npm test`. Releases are described in [RELEASING.md](RELEASING.md).
