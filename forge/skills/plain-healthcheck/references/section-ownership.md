# Fixing section ownership

Which section owns which kind of fact is the *Section ownership* table in `module-structure.md`. How to write a section is in that section's rule file. This file holds only the procedure for moving a misplaced fact, or for splitting a bullet that carries several kinds of fact.

It is not for a spec that is too large or for two specs that contradict each other: both go to `add-functional-specs`.

## Procedure

1. **Read the whole module**, its `base` chain and everything it imports, so an existing home for a fact is visible before you write a new one.
2. **Split each bullet into atomic facts.** A clause joined by *and*, *which*, *so that* or a comma often carries a second fact. Keep the author's words for now.
3. **Route each fact by the ownership table.** When a fact resists the table, ask whether a caller of the finished software would observe it. If yes, it is a functional spec. If it is how the result is reached, it is an implementation req.
4. **Split a mechanism from its consequence.** *"Sends the same idempotency key on every retry, so a retried write creates at most one record"* is two facts: the mechanism is an implementation req, the observable consequence a functional spec. A fact that seems to belong to two sections is always two facts.
5. **Give each moved fact a subject that exists in the built system** (see `impl-reqs.md`). Define the component in `***definitions***` when it is not defined yet.
6. **Write each fact into its owning section**, following that section's rule file. A fact that moves into `***functional specs***` goes through `add-functional-specs`, never by hand. If that skill reports a conflict, resolve it before you remove the fact from its old place, so no version of it is lost.
7. **Remove the fact from its old place.** Delete a bullet that is left stating nothing, and a section that is left empty. When a functional spec is left empty, delete it and its test plain file (see `test-plain-files.md`).
8. **Verify.** Every fact of the original text appears in exactly one section or was cut on purpose, no fact changed its meaning, the sections are in canonical order, and every concept is defined before it is used.

## Special cases

- **The owning section is missing**: create it in canonical order.
- **An observable fact sits in an import module**: an import module has no `***functional specs***` (see `import-modules.md`), so the fact belongs to the root module that imports it.
- **A moved fact turns out to be a whole functionality**: `add-functional-specs` reports it as too complex and splits it.

## Worked examples

- `concise-specs-examples.md`, *Split one crowded bullet across its owning sections*: one bullet carrying four kinds of fact.
- `concise-specs-integration-examples.md`: mechanism against result for retry policy, idempotency and auth.
