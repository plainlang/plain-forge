# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

`rs-toolkit` is an npm package (`@plainlang/rs-toolkit`) with two distinct halves:

1. **A tiny installer CLI** (`bin/cli.mjs`) — `npx @plainlang/rs-toolkit install|update|uninstall`.
2. **The actual product** under `forge/` — a library of AI-agent *skills* and *rules* that teach an agent to author and maintain `***plain` specification files. The CLI copies `forge/` verbatim into an agent directory; there is **no build step** and no generated/committed output.

So a change here is almost always one of: (a) editing the installer CLI, or (b) editing the instructional content under `forge/skills/` (the authoring rules live in `forge/skills/load-plain-reference/rules/`). These need different mindsets — see "Editing `forge/` content" below.

`rs-toolkit` mainly *authors* `.plain` specs. It also ships the rs-toolkit regeneration engine as the `regenerate-module` skill in `forge/skills/regenerate-module/`: its source lives here and is edited like any other skill (no submodule, no bundling step). Users reach it through the `regenerate` skill, which also supports the separate `codeplain` engine that this repo does not contain.

## Commands

```bash
npm test                                                   # full suite: node --test test/*.test.mjs
node --test --test-name-pattern="<regex>" test/*.test.mjs  # run a single test by name
node --test test/cli.test.mjs                              # run a single test file
npm run test:regenerate-module                             # only the Python suites for the regenerate-module scripts
```

- Test runner is **Node's built-in `node:test`** (`node:assert/strict`) — not jest/vitest, no test framework dependency. Requires Node ≥18.
- `test/cli.test.mjs` mixes unit tests (importing named exports from `bin/cli.mjs`) with black-box integration tests that `spawnSync` the real CLI into isolated temp `HOME`/cwd dirs.
- `test/regenerate-module/` holds stdlib-only Python suites (plus fixtures and expected output) for `forge/skills/regenerate-module/scripts/`. `test/regenerate-module.test.mjs` runs each suite as one Node test, so `npm test` covers them and needs Python 3.8 or newer on `PATH` (it fails without one). `npm run test:regenerate-module` runs only these suites, and `python3 test/regenerate-module/run_<name>_tests.py` runs one directly. A separate CI job runs them on Python 3.8, the oldest version the scripts support, on Ubuntu and Windows. When changing a script, update its suite.
- Releases are cut by publishing a GitHub Release tagged `vX.Y.Z`, which publishes to npm via OIDC — see [RELEASING.md](RELEASING.md). The version lives in the tag, so `package.json` on `main` carries the placeholder `0.0.0-dev`. An install from a git branch or a local checkout records it in its manifest: `update` then always refreshes that install, and the version check that `load-plain-reference` runs reports it as `DEV` instead of stale.
- **There is no working build or lint step.** `package.json` declares `build`/`clean` scripts (`tsx bin/forge-build.ts`) and `tsconfig.json` references `bin/**/*.ts` + `runtimes/**/*.ts`, but **those files do not exist** — `npm run build`/`npm run clean` error out. The TS toolchain (tsx/typescript) is vestigial; the CLI is plain `.mjs` run directly by Node. Don't try to build.

## The installer CLI (`bin/cli.mjs`)

An ESM file with **zero runtime dependencies**, plus `bin/python-tools.mjs` (see below); it exports its internals so the test suite can import them without running `main()` (guarded by `isInvokedDirectly()`, which realpath-compares `argv[1]` to `__filename` — needed because the global bin is a symlink). Key model:

- `AGENTS` maps agent name → content dir: `claude→.claude`,
  `codex|copilot|universal→.agents`, `forgecode→.forge`, and `opencode→.opencode`.
  `SCOPES`: `project` (cwd) / `global` (`$HOME`). Global ForgeCode and OpenCode paths have explicit
  exceptions in `resolveBaseDir`. `CONTENT_DIRS = [skills, rules, docs]` (missing source dirs are
  silently skipped).
- **install** writes `forge/{skills,rules,docs}` into `<agentDir>/`, recording every written file in `<agentDir>/.rs-toolkit/manifest.json`. It **refuses** (exit 1) if a manifest or a "forge signature" already exists — install never overwrites in place; you use `update` for that. It then runs `ensurePlainParser()` from `bin/python-tools.mjs`, which installs plain-parser with `uv tool install` (or upgrades one older than 0.3.0 with `uv tool upgrade`), installing uv first with astral's `install.sh` (Linux/macOS) or `install.ps1` (Windows). It never throws: on failure it prints the manual commands and the install still succeeds. `--skip-plain-parser` skips it, and the integration tests always pass it. The file is temporary and goes away once plain-parser ships on npm.
- **update** auto-detects every install across both scopes × all agents, re-copies the fresh tree, and **prunes** files that were in the old manifest but no longer ship (confirmed individually unless `--yes`). Only manifest-recorded files are ever prune candidates, so the user's own/third-party files are never touched. It also runs `ensurePlainParser()`, so a plain-parser older than 0.3.0 is upgraded.
- **uninstall** deletes exactly `manifest.files` then the manifest; refuses (exit 1) on a manifest-less install rather than guessing which files are its own.
- Legacy (manifest-less) installs are recognized only when **all** of `FORGE_SIGNATURE_SKILLS` (`forge-plain`, `add-feature`, `debug-specs`, `load-plain-reference`) are present, then refreshed and given a manifest going forward.
- Installs made by `plain-forge` (the package's former name) keep their manifest in `.plain-forge/` and fence their `AGENTS.md` block with `plain-forge (managed)` markers. `readManifest` reads that manifest too, merges its files with a current manifest's and flags the result `oldBrand`. `update` then always refreshes the install, prunes from the merged file list and deletes `.plain-forge/`; `uninstall` removes it as well. `mergeAgentsMd` and `unmergeAgentsMd` recognize both marker pairs.

When changing install/update/uninstall behavior, update `test/cli.test.mjs` accordingly — it is the spec for this CLI.

## Editing `forge/` content (skills + rules)

This is the heart of the product. Everything under `forge/` is **instructional text consumed by an AI agent at author-time**, not code that executes. Two things execute: `forge/skills/regenerate-module/scripts/`, Python helpers (stdlib only, Python 3.8+) that the agent runs during regeneration, and `forge/skills/load-plain-reference/scripts/check-rs-toolkit-version.mjs`, a zero-dependency Node script that compares the installed rs-toolkit with the latest npm release (it carries its own copy of the install-path model and `compareVersions` from `bin/cli.mjs`; keep them in sync). Six consequences:

- **`forge/skills/load-plain-reference/rules/` is the sole source of truth for writing `.plain`.** Every syntax rule,
  section-ownership rule, constraint, and canonical `.plain` example belongs in the applicable rule
  file. Do not duplicate authoring guidance in skills or skill references; duplication drifts and
  creates contradictory instructions.
- **`load-plain-reference` is a router, not a language guide.** Its `SKILL.md` stays concise and maps
  the current task to only the applicable files under its `rules/` directory. It may route to focused
  operational references for project layout or rendering/testing, but those references must not
  restate `.plain` authoring rules. Integration rules load only for integration work. Agents read only
  rules not already in context. Every file in its `rules/` needs a row in the routing table — a test
  enforces this, because an unrouted rule is never loaded.
- **`forge/rules/` holds only the `rs-toolkit.md` pointer.** The installer copies it into the agent's
  always-on rules location (Claude Code loads it when a `.plain` file is read, OpenCode every session,
  ForgeCode through its `AGENTS.md` pointer block), so it stays a short pointer to `load-plain-reference`. Never put authoring
  rules there: their context cost would be paid in every session instead of only by the tasks that
  route to them.
- **Example hygiene is load-bearing.** The rules teach `.plain` syntax, and a `.plain` example written the wrong way *leaks* — agents imitate it. Bare-continuation examples may appear **only** inside blocks explicitly labeled BAD / WRONG / `Before:` / `Too complex:`. Every "good"/"after"/"acceptable"/canonical/`## Format` example must make each line a valid `- ` list item, except in `***functional specs***`, where each functionality is a `# <func-id>` heading followed by a free-text body. (`forge/skills/load-plain-reference/rules/bullet-continuation.md` is the canonical rule for the list sections, `forge/skills/load-plain-reference/rules/func-specs.md` for functional specs.)
- **The skill surface is small on purpose: 12 skills.** `capture`, `regenerate` (+ internal `regenerate-module`), `forge-plain`, `add-feature`, `debug-specs`, `plain-healthcheck`, the building blocks `add-functional-specs`, `add-test-scenarios`, `implement-test-scripts`, `init-config-file`, and the router `load-plain-reference`. Do not add a skill for something a rule file already tells the agent how to write (a concept, a requirement, a linked resource, a module): `add-feature` and `forge-plain` write those directly from the rules. Every skill description loads in every session, so keep each to about 350 characters.
- **Skills hold procedure, rules hold content.** Each `forge/skills/<name>/SKILL.md` has YAML frontmatter (`name` = dir name, `description` = a `>-` block ending in a "Use when…" trigger) and a short imperative body that names the owning rule file instead of restating it. Every skill that touches `.plain` content opens with the load-the-rules-first gate (a test enforces the exact sentence). Detail that only some runs need belongs in the skill's `references/` directory. Only `implement-test-scripts` carries an `assets/` dir of reference `.sh`/`.ps1` scripts. `regenerate-module` is internal: `user-invocable: false` hides it from slash commands and `regenerate` is its only entry point.

### The `.plain` model the content describes

A `.plain` file is a module: YAML frontmatter (`description`, `imports:`, `base:`, `exported_concepts:`, `required_concepts:`) plus up to four triple-asterisk sections. Each functional spec is a `# <func-id>` heading followed by its body (`forge/skills/load-plain-reference/rules/semantic-ids.md`). The test scenarios of a functionality live in a second file kind, the **test plain file**, by convention at `tests/<module>/<func-id>.plain` — frontmatter `module:` + `func_id:`, sections `***conformance tests***` and `***acceptance tests***` (`forge/skills/load-plain-reference/rules/test-plain-files.md`); the regeneration engine generates exactly those scenarios and never invents a test. **Where a fact lives is strict and enforced** — the regeneration engine reads each concept only from its owning section, so a misplaced fact is silently ignored:

| Section | Owns |
|---|---|
| `***definitions***` | concepts as `:CamelCaseToken:`, define-before-use, globally unique, no cycles |
| `***implementation reqs***` | HOW it's built (tech/architecture) **and everything about `:UnitTests:`** |
| `***functional specs***` | WHAT it does — observable, language-agnostic; one `# func-id` heading per functionality; each spec ≤200 changed LOC; regenerated incrementally top-to-bottom |
| `***test reqs***` | **everything about `:ConformanceTests:`** (framework, run command, mocking/network policy) |
| test plain file (`***conformance tests***`, `***acceptance tests***`) | the scenarios of one functionality; conformance scenarios describe the expected use, acceptance scenarios the use that is not expected (invalid parameters, wrong or missing authentication, missing data); when conformance tests are enabled every functionality has one, and it should hold at least one conformance scenario |

Other constraints the rules enforce (see `forge/skills/load-plain-reference/rules/`): functional specs are mandatorily routed through `add-functional-specs` (never hand-authored), which checks each one against the 200-LOC limit and for conflicts, and splits or resolves it (`references/break-down.md`, `references/conflicts.md`); external artifacts (JSON Schema, OpenAPI, payloads) are **linked** as single local text files under `resources/`, never transcribed and never folders/URLs/binaries; generated output under `plain_modules/<module>/code/` (implementation + unit tests) and `plain_modules/<module>/tests/` (conformance tests) is read-only — fixes go back into the spec, then the code is regenerated.

### The skill lifecycle (orchestration)

`forge-plain` is the top-level orchestrator for a new project: a short intent step followed by four gated phases, each a few broad questions asked together with stated defaults: (1) definitions + functional specs, (2) implementation reqs / tech stack, (3) testing (unit→impl reqs, conformance→test reqs, a test plain file with conformance scenarios per functionality via `add-test-scenarios`, `test_scripts/` via `implement-test-scripts`, `config.yaml` via `init-config-file`), (4) validate via `plain-healthcheck` (config and script checks, `plain-parser check` on every top module, the rule checks the parser can't do, a probe of the host for the tools the project needs) then hand off the regeneration target. Each phase **writes to disk as it goes** and ends with the user's confirmation. Its quick scaffold mode (`references/quick-scaffold.md`) writes an empty project with no interview. `add-feature` is the same loop scoped to one change on an existing project, including structural changes (new module, module split, consolidated concepts). Every agent reaches the authoring rules through `load-plain-reference`; the installed `rules/` dir carries only the pointer to it.

## Memory / persistent context

- Generated artifacts and project scratch (`plain_modules/`, `test_scripts/`, `*.yaml`, env files) are gitignored. The codeplain engine writes everything it generates under `plain_modules/<module>/`: `code/` for implementation and unit tests, `tests/` for conformance tests (one folder per functional spec). The rs-toolkit regeneration engine (`regenerate-module`) uses a different layout: `plain_module/code/` and `plain_module/tests/` shared by all modules, a final copy in `dist/`, and working files in `.rs-toolkit/`. The rules and the other skills describe only the codeplain layout.
