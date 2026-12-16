# Resolve a conflict between two functional specs

Load this only when the conflict check of `add-functional-specs` reports a pair, when the user reports a conflict, or when the conformance tests of a functionality that passed start failing after a later one is regenerated.

## 1. Identify the pair

Name both specs by func-id. When a failing conformance test revealed the conflict, also read that test and the generated implementation. They are under `plain_modules/<module>/` for codeplain and under `plain_module/` for the rs-toolkit regeneration engine. Generated files are read-only.

## 2. Diagnose before changing anything

Ask: can a single implementation satisfy both specs?

| Answer | Cause | Fix |
|---|---|---|
| Yes, but the generated code does not | A spec is ambiguous and was read the wrong way | Add the missing detail to that spec, then regenerate |
| Yes, and the code is right | The tests check the wrong thing | Correct `***test reqs***` per `test-reqs.md`, or the scenarios through `add-test-scenarios`, then regenerate |
| No | The requirements truly contradict | Revise one or both specs, see step 3 |

## 3. Resolve

Pick the least disruptive strategy that works:

- **Disambiguate.** Add the condition that scopes each spec. This fixes most conflicts.
- **Revise the newer spec** so it fits the behavior the earlier specs established.
- **Revise the older spec** when it was under-specified and the new requirement is the better design. Everything from that spec on is regenerated, so prefer the first two.
- **Merge** two specs that describe overlapping behavior into one, within the complexity limit. Remove the redundant functionality and its test plain file, moving every scenario that still holds to the kept functionality's file.

When the two requirements truly contradict and no strategy keeps both intents, ask the user which behavior wins. Never pick one silently.

Before:

```plain
***functional specs***

# list-resources
All :Resource: items are returned.

# list-active-resources
Only active :Resource: items are returned.
```

After:

```plain
***functional specs***

# list-resources
All :Resource: items are returned when no filter is given.

# list-active-resources
When the "active" filter is given, only active :Resource: items are returned.
```

## 4. Validate

1. Run the conflict check again on the touched specs and everything that shares a concept with them, until no pair conflicts.
2. Run the complexity check on every revised spec.
3. Confirm no earlier spec now depends on a later one.
4. Run the review pass of `concise-specs.md`: added detail stays as short as it can be.
5. Invoke `add-test-scenarios` for every revised functionality that is already in the file.
