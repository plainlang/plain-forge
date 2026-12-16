# Break down a functional spec that is too complex

Load this only when the complexity check of `add-functional-specs` fails, or when the user asks to split a spec.

## Procedure

1. **Name why it is too complex**, using the signals of the complexity check.
2. **Find the seams.** Each replacement must make sense given only the specs above it, be useful without a later spec, and fit the limit.
3. **Draft the replacements in chronological order.** Each gets its own func-id per `semantic-ids.md`. The replacement that keeps the original's main behavior may keep the original's func-id. A split is no licence to add prose: `concise-specs.md` still applies.
4. **Verify completeness.** Walk every behavior, condition and detail of the original and confirm it appears in exactly one replacement. Nothing is lost, weakened or left implicit.
5. **Check each replacement.** Run the complexity check on each, then the conflict check once on all replacements plus every existing spec in the file and its base chain.
6. **Replace in the file.** Remove the original's heading and body and put the replacements in its position. Earlier specs stay as they are. For a spec that was still a draft, replace it in the draft list instead.
7. **Bring the test plain files in step.** For a spec that was already in the file, invoke `add-test-scenarios` for each replacement: every scenario of the original moves to the replacement it tests, and the original's file is deleted when its func-id is gone.
8. **Read the file again.**

## Where to split

| Cause | Split into |
|---|---|
| Several behaviors in one spec | one spec per independently testable action |
| A new construct plus behavior on it | a setup spec, then one spec per behavior |
| Core behavior plus cross-cutting concerns | the core spec, then one spec per concern (paging, retry, caching) |
| Several modes or conditional paths | one spec per mode |
| A whole screen | the layout, then one spec per interactive element |
| An implied technical component | the component in its own earlier spec, then the original using it by reference |

Before:

```plain
***functional specs***

# fetch-ingredients
:Ingredient: data is fetched from the external API with pagination, retry on transient errors, and caching for 10 minutes.
```

After:

```plain
***functional specs***

# fetch-ingredients
:Ingredient: data is fetched from the external API.

# fetch-ingredients-paged
:Ingredient: data is fetched from the external API in pages.

# retry-ingredient-fetch
Fetching :Ingredient: data is retried on transient errors.

# cache-ingredients
Fetched :Ingredient: data is cached for 10 minutes.
```

## Extracting a technical component

Splitting sideways does not help when the weight sits in one component. Pull it out instead:

1. Define a concept for the component in `***definitions***`, per `definitions.md`.
2. Build it in its own spec, placed before the original.
3. Rewrite the original to use the component by reference. It never describes the component again.

Technology and architecture choices for the component go in `***implementation reqs***`. A component that is a self-contained subsystem, or that several modules will use, gets its own module on the base chain instead (see `base-modules.md`).

Before:

```plain
***functional specs***

# export-report-pdf
A :Report: is exported to PDF, laying out multi-page tables with repeating headers, page numbers, and charts drawn from :Report: data.
```

After:

```plain
***functional specs***

# pdf-renderer-tables
:PdfRenderer: lays out multi-page tables from structured content.
- Table headers repeat at the top of each page.
- Each page shows its page number.

# export-report-pdf
A :Report: is exported to PDF using :PdfRenderer:, embedding charts drawn from :Report: data.
```
