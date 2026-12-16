---
description: Rules for creating and using import modules in .plain files
---

# Rules for import modules

When creating or editing a `.plain` file that uses `imports` or is intended to be imported by other modules, always follow these rules:

## What an import module is
- An import module contains **only** `***definitions***`, `***implementation reqs***`, and/or `***test reqs***`
- It must **not** contain `***functional specs***`
- It must **not** use `base` in its frontmatter
- It may optionally list other import modules in its own `imports` for layered reuse
- Every concept it references is defined in it, comes from its own `imports`, is predefined, or is listed in its `required_concepts` (see `required-concepts.md`)

## File location
- Import modules live in the template directory: `template/` by default, or the `template-dir` of `config.yaml`
- An import path is relative to that directory, so it carries no `template/` prefix

## What imports does
- `imports` pulls in `***definitions***`, `***implementation reqs***`, and `***test reqs***` from the target module
- It does **not** pull in `***functional specs***`
- Import paths omit the `.plain` extension

## Concept visibility
- All concepts defined in the imported module become available in the importing module — including concepts the imported module itself imports (layered imports are transitive)
- Check for concept name collisions between imports and local definitions before adding — a collision is rejected as a syntax error ("Concepts were defined multiple times")

## Format

```plain
---
imports:
  - airplain
description: Module that imports shared definitions and reqs
---
```

A module can import multiple modules:

```plain
---
imports:
  - airplain
  - shared_utils
---
```

## Combining imports with base
- A module can use both `imports` and `base` together
- `imports` brings in shared definitions and reqs
- `base` attaches the module to the build chain — accumulated generated code and previous functional specs
- An import module itself must **not** use `base`

## Moving scattered concepts into a shared import module

Do this when several modules define the same concept, or a base chain shares definitions through long `exported_concepts` lists. Only definitions and frontmatter change: no functional spec, requirement, or test plain file is touched.

1. Inventory every concept of the affected modules: where it is defined, which modules reference it, and which concepts its definition references.
2. Move a concept only when more than one module references it. A concept that one module uses stays in that module.
3. Confirm the target import module (new or existing) and the list of concepts with the user.
4. Move each definition verbatim, sub-bullets included. Order the target so every concept follows the concepts it references.
5. Remove the definition from its source module and add the target to that module's `imports`.
6. Drop a concept from `exported_concepts` only when every downstream module that references it now imports the target.
7. When a moved concept references a concept of another import module, the target imports that module, never the reverse: `imports` must not form a cycle.
