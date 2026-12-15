---
name: regenerate
description: >-
  Trigger when asked to regenerate, regen or render a spec, module, or ***plain module.
  Do not call `regenerate-module` directly, always go through `regenerate` skill.
---

# Regenerate

Regenerates the code from a `.plain` file with any available regeneration engine.
The regeneration target is the ***plain spec file, or the module that is in no other module's `base`.

The rs-toolkit regeneration engine is always available. codeplain is available only when it is installed. When both are available, never pick one automatically: always ask the user, unless the user already named one.
In every message to the user, call the engine that ships with rs-toolkit "rs-toolkit regeneration engine".
Never save the regeneration engine preference in memory - unless the user explicitly asks you to save it.

In every message to the user, say "regenerate" (and "regenerating", "regenerated", "regeneration engine"), never "render" (and "rendering", "rendered", "renderer"). This also applies to everything this skill starts, including the engine's own progress messages. Skill and command names such as `regenerate-module` stay as they are.

## Known regeneration engines

### rs-toolkit regeneration engine
- **Detect:** none. It ships with this skill and is always available. Do not check for it.
- **Invoke:** the `regenerate-module` skill, with `<module>.plain` as its argument. It is hidden from
  the user's slash commands, so invoke it yourself.
- **Output:** code in `plain_module/code/`, tests in `plain_module/tests/`, final copy in `dist/`,
  working files in `.rs-toolkit/`.

### codeplain
- **Detect:** `codeplain` is on `PATH`.
- **Invoke:** `codeplain <module>.plain --headless`, in the background, from the directory of the
  module's `config.yaml`.
- **Output:** code in `plain_modules/<module>/code/`, tests in
  `plain_modules/<module>/tests/<func-id>/`, final copy in `dist/`. Paths `plain_modules/` and
  `dist/` can be customized in `config.yaml` as `build-folder` and `build-dest` keys.

## Instructions for regenerating

1. Detect if codeplain is available.
2. Regeneration engine selection:
   - If the user named the rs-toolkit regeneration engine (for example "rs-toolkit" or "built-in"), continue with it.
   - If the user named codeplain and it is available, continue with codeplain.
   - If the user named codeplain and it is not available, report that and ask before using the rs-toolkit regeneration engine.
   - If the user named no regeneration engine and codeplain is available, ask the user whether to use the rs-toolkit regeneration engine or codeplain, and then continue with the chosen regeneration engine.
   - If the user named no regeneration engine and codeplain is not available, continue with the rs-toolkit regeneration engine without asking the user.
3. Invoke it on the regeneration target.
4. Report success or failure, and where the output is.
