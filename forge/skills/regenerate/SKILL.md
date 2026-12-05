---
name: regenerate
description: >-
  Trigger when asked to regenerate or regen code from a spec, module, or ***plain module, or to render one.
  Do not call `regenerate-module` directly, always go through `regenerate` skill.
---

# Regenerate

Regenerates the code from the ***plain specs in a `.plain` file with any available regeneration tool.
The regeneration target is the ***plain spec file, or the module no other module `requires`.

Never automatically pick a regeneration tool if multiple tools are available - always ask the user, unless the user already named one.
Never save the tool preference in memory - unless the user explicitly asks you to save it.

## Known regeneration tools

### pyro (agent skill)
- **Detect:** a `regenerate-module` or `pyro:regenerate-module` skill is available in this session.
- **Invoke:** `/regenerate-module <module>.plain` or `/pyro:regenerate-module <module>.plain`.
- **Output:** code in `plain_module/code/`, tests in `plain_module/tests/`, final copy in `dist/`,
  working files in `.pyro/`.

### codeplain (regeneration engine)
- **Detect:** `codeplain` is on `PATH`.
- **Invoke:** `codeplain <module>.plain --headless`, in the background, from the directory of the
  module's `config.yaml`.
- **Output:** code in `plain_modules/<module>/code/`, tests in
  `plain_modules/<module>/tests/<func-id>/`, final copy in `dist/`. Paths `plain_modules/` and
  `dist/` can be customized in `config.yaml` as `build-folder` and `build-dest` keys.

## Instructions for regeneration

1. Detect if pyro is available
2. Detect if codeplain is available
3. Tool selection:
   - If the user named a tool and it is available, continue with the named tool.
   - If the user named a tool and it is not available, report that and ask before using another tool.
   - If multiple tools are available, ask the user which tool to use, and then continue with the chosen tool.
   - If only one tool is available, continue with that tool without asking the user.
   - If no tool is available, abort regeneration and report to user.
4. Invoke it on the regeneration target.
5. Report success or failure, and where the output is.
