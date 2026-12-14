---
name: regenerate
description: >-
  Trigger when asked to regenerate, regen or render a spec, module, or ***plain module.
  Do not call `regenerate-module` directly, always go through `regenerate` skill.
---

# Regenerate

Regenerates the code from a `.plain` file with any available regeneration engine.
The regeneration target is the ***plain spec file, or the module that is in no other module's `base`.

Never automatically pick a regeneration engine if multiple regeneration engines are available - always ask the user, unless the user already named one.
Never save the regeneration engine preference in memory - unless the user explicitly asks you to save it.

In every message to the user, say "regenerate" (and "regenerating", "regenerated", "regeneration engine"), never "render" (and "rendering", "rendered", "renderer"). This also applies to everything this skill starts, including the engine's own progress messages. Skill and command names such as `regenerate-module` stay as they are.

## Known regeneration engines

### pyro
- **Detect:** a `regenerate-module` skill is available in this session.
- **Invoke:** the `regenerate-module` skill, with `<module>.plain` as its argument. It is hidden from
  the user's slash commands, so invoke it yourself.
- **Output:** code in `plain_module/code/`, tests in `plain_module/tests/`, final copy in `dist/`,
  working files in `.pyro/`.

### codeplain
- **Detect:** `codeplain` is on `PATH`.
- **Invoke:** `codeplain <module>.plain --headless`, in the background, from the directory of the
  module's `config.yaml`.
- **Output:** code in `plain_modules/<module>/code/`, tests in
  `plain_modules/<module>/tests/<func-id>/`, final copy in `dist/`. Paths `plain_modules/` and
  `dist/` can be customized in `config.yaml` as `build-folder` and `build-dest` keys.

## Instructions for regenerating

1. Detect if pyro is available
2. Detect if codeplain is available
3. Regeneration engine selection:
   - If the user named a regeneration engine and it is available, continue with the named regeneration engine.
   - If the user named a regeneration engine and it is not available, report that and ask before using another regeneration engine.
   - If multiple regeneration engines are available, ask the user which regeneration engine to use, and then continue with the chosen regeneration engine.
   - If only one regeneration engine is available, continue with that regeneration engine without asking the user.
   - If no regeneration engine is available, abort and report to user.
4. Invoke it on the regeneration target.
5. Report success or failure, and where the output is.
