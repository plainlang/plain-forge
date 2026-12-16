---
description: Worked BAD to GOOD examples of concise .plain specs
---

# Worked examples of concise `.plain` specs

`concise-specs.md` is the rule; this file is the example bank behind it. Each entry shows a padded version and the rewrite that carries the same information.

In each pair the GOOD block says everything the BAD block said, and usually pins down an interface detail the BAD block left open. Conciseness makes room for that detail; it is never a licence to drop it. The last section, *Do not over-cut*, shows the failure in the other direction.

The BAD blocks intentionally demonstrate the mistakes they name, including invalid syntax. Copy only from GOOD blocks.

## Padding around one fact

BAD:

```plain
***functional specs***

# create-task
In order to provide users with a robust and seamless experience, :TaskService: exposes a comprehensive endpoint for the creation of new :Task: items.

# persist-task
The endpoint accepts a request and, provided that the incoming payload is valid and well-formed, proceeds to persist the :Task: appropriately.

# reject-invalid-payload
If the payload is not valid, an appropriate error is returned to the caller so that the user is informed of the problem.
```

GOOD:

```plain
***functional specs***

# create-task
A :User: can create a :Task: via `POST /tasks`.
- The request body is a :Task: without `id`.
- The response is `201` with the created :Task:.
- A request without a name returns `400`.
```

The rationale, the ornate words and the universal defaults (valid input is saved, invalid input is reported) are gone, and three specs that told one operation in parts became one. The rewrite names the method, the path, the request shape and both status codes, none of which the padded version pinned down.

## Stating the obvious

BAD:

```plain
***functional specs***

# list-orders
:OrderApi: returns a list of :Order: items over HTTP.
- The list contains :Order: items.
- If there are no :Order: items, the list is empty.
- Each :Order: has an `id`, which is unique.
- The caller receives the response after the request is sent.
```

GOOD:

```plain
***functional specs***

# list-orders
:OrderApi: returns the :Order: items of the authenticated :User: via `GET /orders`, newest first.
- The response is `200` with a JSON array, empty when the :User: has no :Order: items.
```

Apply the deletion test line by line: *if this line were missing, would anything be built differently?* "The list contains :Order: items" fails it. "Newest first" passes it. A detail line earns its place by removing an ambiguity; one that says the statement line again in more words is filler.

## Restating a concept's own name

BAD:

```plain
***definitions***

- :InvoiceNumber: is the invoice number of an :Invoice:. It is used to identify invoices.
```

GOOD:

```plain
***definitions***

- :InvoiceNumber: identifies an :Invoice: within a :BillingPeriod: and has the form `INV-<year>-<6 digits>`.
```

A definition that only expands the token into a sentence carries no information. State the scope of uniqueness and the format instead.

## Uncheckable words and hedges

BAD:

```plain
***implementation reqs***

- :Implementation: handles large files efficiently and gracefully, following modern best practices.

- :UnitTests: provide comprehensive coverage of all important functionality.

***test reqs***

- :ConformanceTests: should ideally use pytest, or another suitable framework if that is more appropriate.

- :ConformanceTests: may optionally mock external HTTP calls where possible.
```

GOOD:

```plain
***implementation reqs***

- :FileDownloader: streams a file larger than 10 MB to disk instead of holding it in memory.

- :UnitTests: of :FileDownloader: serve fixture files from a local HTTP server, never a live host.

***test reqs***

- :ConformanceTests: are implemented with pytest.

- :ConformanceTests: mock every external HTTP call.
```

No test can tell a build that is `efficient` or `modern` from one that is not: name the checkable threshold or delete the word. A hedge hands the regeneration engine a decision the spec was supposed to make.

Two more things changed. The subject is the component the requirement constrains, not `:Implementation:`, the whole codebase. And "comprehensive coverage" has no checkable version, so it is cut and replaced by a fact nobody could derive: where the bytes come from when the tests run.

## Synonym drift

BAD:

```plain
***functional specs***

# upload-document
A :User: can upload a :Document:.

# store-document
The system stores the submitted file in :DocumentStore:.

# retrieve-document
The uploaded asset is retrievable by its identifier.
```

GOOD:

```plain
***functional specs***

# upload-document
A :User: can upload a :Document:.
- :DocumentStore: stores the :Document: and assigns it a :DocumentId:.
- A :User: can retrieve a :Document: by its :DocumentId:.
```

`:Document:`, "file" and "asset" read as three things. Neither a reader nor the regeneration engine can tell whether "asset" is another concept.

## Prose and tables inside a section

BAD:

```plain
***functional specs***

# apply-discounts
:PricingEngine: applies discounts.
The discount matrix is as follows:
| Tier | Volume | Discount |
|---|---|---|
| Bronze | 0-99 | 0% |
| Silver | 100-499 | 5% |
| Gold | 500+ | 12% |
```

GOOD:

```plain
***functional specs***

# apply-discounts
:PricingEngine: applies the :DiscountTier: matrix in [resources/discount-tiers.json](resources/discount-tiers.json) to an :Order: total.
- An :Order: below the lowest tier threshold gets no discount.
```

Matrices, schemas and payloads are external artifacts and are linked from `resources/` (see `linked-resources.md`).

## Split one crowded bullet across its owning sections

BAD, everything in one place:

```plain
***definitions***

- :ImageResizer: resizes images.

- :Image: is an image file uploaded by the user.

***functional specs***

# resize-image
:ImageResizer:, implemented as a Python class using Pillow with a thread pool of 4 workers, resizes an uploaded :Image: to a thumbnail, where a thumbnail is defined as a JPEG at most 256 pixels on its longest edge.
```

GOOD, each fact in the section that owns it:

```plain
***definitions***

- :ImageResizer: resizes images.

- :Image: is an image file uploaded by the user.

- :Thumbnail: is a JPEG derived from an :Image:, at most 256 pixels on its longest edge, with the aspect ratio preserved.

- :UnsupportedImageError: is raised when an :Image: is not a supported format.

***implementation reqs***

- :ImageResizer: resizes images with Pillow, on a thread pool of 4 workers.

***functional specs***

# resize-image
:ImageResizer: produces a :Thumbnail: from an :Image:.
- An :Image: already within the :Thumbnail: bounds is returned unchanged.
- An :Image: that is not a supported format raises :UnsupportedImageError:.
```

The regeneration engine reads each concept only from its owning section, so a fact in the wrong section is ignored. Split whenever a bullet answers more than one of *what is it*, *what does it do*, *how is it built* and *how is it tested* (see `module-structure.md` for section ownership). The most common case is a functional spec that states a mechanism instead of a result: a retry schedule, a cache, a token refresh. `impl-reqs.md` owns HOW; a functional spec keeps what a caller observes.

`plain-healthcheck` performs this split. It is not the same as splitting a functional spec that is too large: `add-functional-specs` does that.

## Narrated scenarios

BAD:

```plain
***conformance tests***

# create-project
The tester should first open the application and log in with a valid account, then navigate to the projects area where they will be able to see the list of projects, and then they should create a new project by filling in the form, after which they should verify that everything worked as expected and the project shows up correctly.
```

GOOD:

```plain
***conformance tests***

# create-project
A signed-in :User: with no :Project: items creates a :Project: named `Apollo` and finds it in :ProjectList:.
- :ProjectList: contains exactly one :Project:, named `Apollo`.
```

One narrated paragraph becomes one checkable sentence, and "everything worked as expected" becomes an assertion.

## Do not over-cut

BAD, the first example cut past its content:

```plain
***functional specs***

# create-task
A :User: can create a :Task:.
```

The method, the path, the request shape and both status codes are gone, and each is now a decision the regeneration engine makes on its own. The GOOD block of *Padding around one fact* is the right length: every line it keeps passes the deletion test.
