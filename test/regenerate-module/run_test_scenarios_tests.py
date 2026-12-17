#!/usr/bin/env python3
# Tests for forge/skills/regenerate-module/scripts/test_scenarios.py.
#
# Usage: python3 test/regenerate-module/run_test_scenarios_tests.py   (normally via test/regenerate-module/run_tests.py)
# Exit:  0 all assertions passed, 1 something failed.
#
# The assertion helpers live in tests/harness.py: byte-exact comparisons, every
# child process run with sys.executable, no shell anywhere.
#
# Most cases build a throwaway module in a temporary folder, because what is under test is
# how the script pairs a module spec with the test plain files next to it - a shape that a
# fixed fixture tree can only show once.

import os
import shutil
import sys
import tempfile

import harness
from harness import assert_rc, assert_stdout, bad, ok, read, run

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "forge", "skills", "regenerate-module", "scripts", "test_scenarios.py")
FIXTURES = os.path.join(HERE, "fixtures")
EXPECTED = os.path.join(HERE, "expected")

SAMPLE = os.path.join(FIXTURES, "sample.plain")
OLD_SYNTAX = os.path.join(FIXTURES, "old-syntax.plain")
EMPTY = os.path.join(FIXTURES, "no-sections.plain")

harness.set_script(SCRIPT)

SPEC = """---
description: A module built for one assertion.
---

***functional specs***

# alpha
The first functionality.

# beta
The second functionality.
"""


def write(path, text, newline="\n"):
    folder = os.path.dirname(path)
    if folder and not os.path.isdir(folder):
        os.makedirs(folder)
    with open(path, "wb") as handle:
        handle.write(text.replace("\n", newline).encode("utf-8"))
    return path


def module(tmp, name, spec=SPEC):
    """A fresh folder holding `name`.plain, returned as the path of that spec."""
    folder = os.path.join(tmp, name)
    return write(os.path.join(folder, name + ".plain"), spec)


def test_file(spec, module_name, func_id, body, name=None, newline="\n"):
    """A test plain file under the spec's tests/ folder, at the conventional path."""
    folder = os.path.dirname(spec)
    leaf = (name or func_id) + ".plain"
    return write(os.path.join(folder, "tests", module_name, leaf), body, newline)


def main():
    tmp = tempfile.mkdtemp()
    try:
        run_suite(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return harness.finish()


def run_suite(tmp):
    # 1. The fixture tree end to end: one bound file, one empty file, one functionality with
    # no file at all - and the warnings that name the last two.
    assert_stdout("fixture module, grouped by func-id",
                  read(os.path.join(EXPECTED, "scenarios.txt")), SAMPLE)
    err = run(SAMPLE)[2]
    for want in (b"sample:list-widgets has no test scenario",
                 b"sample:delete-widget has no test plain file"):
        if want in err:
            ok("warns: %s" % want.decode("utf-8"))
        else:
            bad("warns: %s" % want.decode("utf-8"), err.decode("utf-8", "replace"))
    assert_rc("a missing or empty test plain file still exits 0", 0, SAMPLE)

    # 2. Scenario bodies are copied verbatim, whatever shape they have.
    spec = module(tmp, "shapes")
    test_file(spec, "shapes", "alpha", """---
module: shapes
func_id: alpha
---

***conformance tests***

> this comment is dropped

# prose-scenario
One sentence that says what happens.

# bullet-scenario
given:
  - :App: is running
then:
  - it answers

***acceptance tests***

# rejects-nothing
Nothing is rejected.
""")
    test_file(spec, "shapes", "beta", """---
module: shapes
func_id: beta
---

***conformance tests***
***acceptance tests***
""")
    want = b"""# Test scenarios of shapes

> The complete list of tests to implement for this module. The agent
> implements these scenarios and no others; it never invents one.

## alpha

> from tests/shapes/alpha.plain

***conformance tests***

# prose-scenario
One sentence that says what happens.

# bullet-scenario
given:
  - :App: is running
then:
  - it answers

***acceptance tests***

# rejects-nothing
Nothing is rejected.

## beta

> from tests/shapes/beta.plain
> no test scenarios
"""
    assert_stdout("scenario bodies are copied verbatim", want, spec)

    # 3. CRLF test plain files yield byte-identical output.
    crlf = module(tmp, "crlf")
    test_file(crlf, "crlf", "alpha", """---
module: crlf
func_id: alpha
---

***conformance tests***

# one-scenario
It happens.

***acceptance tests***
""", newline="\r\n")
    lf = module(tmp, "lf")
    test_file(lf, "lf", "alpha", """---
module: lf
func_id: alpha
---

***conformance tests***

# one-scenario
It happens.

***acceptance tests***
""")
    if run(crlf)[1].replace(b"crlf", b"lf") == run(lf)[1]:
        ok("crlf test plain file matches the lf one")
    else:
        bad("crlf test plain file matches the lf one")

    # 4. Two files bound to one functionality merge; a repeated scenario-id is skipped.
    merged = module(tmp, "merged")
    test_file(merged, "merged", "alpha", """---
module: merged
func_id: alpha
---

***conformance tests***

# first
From the first file.

***acceptance tests***
""", name="a-first")
    test_file(merged, "merged", "alpha", """---
module: merged
func_id: alpha
---

***conformance tests***

# second
From the second file.

# first
A repeat of a scenario-id already taken.

***acceptance tests***
""", name="b-second")
    out, err = run(merged)[1:]
    if b"# first\nFrom the first file." in out and b"# second\nFrom the second file." in out:
        ok("two files bound to one functionality merge")
    else:
        bad("two files bound to one functionality merge", out.decode("utf-8", "replace"))
    if b"A repeat of a scenario-id" not in out and b"scenario-id `first` twice" in err:
        ok("a repeated scenario-id is skipped and warned about")
    else:
        bad("a repeated scenario-id is skipped and warned about")

    # 5. Files that do not belong to this module, or to no functionality of it.
    strays = module(tmp, "strays")
    test_file(strays, "strays", "alpha", """---
module: strays
func_id: alpha
---

***conformance tests***

# bound
It is bound.

***acceptance tests***
""")
    test_file(strays, "elsewhere", "alpha", """---
module: elsewhere
func_id: alpha
---

***conformance tests***

# other-module
It belongs to another module.

***acceptance tests***
""")
    write(os.path.join(os.path.dirname(strays), "tests", "notes.plain"), "no frontmatter here\n")
    out, err = run(strays)[1:]
    if b"other-module" not in out:
        ok("another module's test plain file is left out")
    else:
        bad("another module's test plain file is left out")
    if b"elsewhere" not in err:
        ok("another module's test plain file is passed over in silence")
    else:
        bad("another module's test plain file is passed over in silence")
    if b"has no `module:` and `func_id:`" in err:
        ok("a .plain file with no frontmatter warns and is skipped")
    else:
        bad("a .plain file with no frontmatter warns and is skipped", err.decode("utf-8", "replace"))
    assert_rc("a file of another module still exits 0", 0, strays)

    # 5b. A test plain file bound to no functionality stops the run: its scenarios were written
    # for something - a renamed or deleted functionality, or a typo - and would be thrown away.
    stale = module(tmp, "stale")
    test_file(stale, "stale", "gamma", """---
module: stale
func_id: gamma
---

***conformance tests***

# orphan
It names a functionality that is gone.

***acceptance tests***
""")
    assert_rc("a test plain file bound to no functionality exits 1", 1, stale)
    err = run(stale)[2]
    if b"is not a functionality of stale" in err and b"tests/stale/gamma.plain" in err:
        ok("the stale file and its func-id are named in the error")
    else:
        bad("the stale file and its func-id are named in the error",
            err.decode("utf-8", "replace"))

    # 6. The syntax the rs-toolkit regeneration engine no longer supports: a nested block, or
    # bullets with no func-id.
    assert_rc("a nested acceptance tests block exits 1", 1, OLD_SYNTAX)
    if b"nested ***acceptance tests***" in run(OLD_SYNTAX)[2]:
        ok("the nested block is named in the error")
    else:
        bad("the nested block is named in the error")
    bullets = module(tmp, "bullets", """---
description: Functional specs as bullets, the shape the rs-toolkit regeneration engine no longer supports.
---

***functional specs***

- Create a :Widget: from a name.
""")
    assert_rc("functional specs without a func-id heading exit 1", 1, bullets)
    if b"no `# <func-id>` heading" in run(bullets)[2]:
        ok("the missing heading is named in the error")
    else:
        bad("the missing heading is named in the error")

    # 7. Malformed ids. A func-id names files and regeneration steps, so it stops the run; a
    # scenario-id only labels a test, so it warns and the scenario is still regenerated.
    shouty = module(tmp, "shouty", SPEC.replace("# alpha", "# Alpha Spec"))
    assert_rc("a func-id that is not lowercase-hyphen exits 1", 1, shouty)
    loud = module(tmp, "loud")
    test_file(loud, "loud", "alpha", """---
module: loud
func_id: alpha
---

***conformance tests***

# Shouty Scenario
It is still regenerated.

***acceptance tests***
""")
    out, err = run(loud)[1:]
    if b"is not a scenario-id" in err and b"# Shouty Scenario" in out:
        ok("a malformed scenario-id warns and the scenario is kept")
    else:
        bad("a malformed scenario-id warns and the scenario is kept")

    # 7b. Inside a fenced code block a heading or a section marker is plain text, in the
    # functional specs and in a test plain file alike.
    fences = module(tmp, "fences", SPEC.replace("The first functionality.", """The first functionality. It prints:

```
# not-a-func-id
```"""))
    test_file(fences, "fences", "alpha", """---
module: fences
func_id: alpha
---

***conformance tests***

# prints-a-block
The output is:

````text
# not-a-scenario
***acceptance tests***
````

***acceptance tests***

# rejects-nothing
Nothing is rejected.
""")
    rc, out, err = run(fences)
    if (rc == 0 and b"\n# not-a-scenario\n***acceptance tests***\n````\n" in out
            and b"## not-a-func-id" not in out and b"\n# rejects-nothing\n" in out
            and b"before the first" not in err):
        ok("a heading or a marker inside a fence is plain text")
    else:
        bad("a heading or a marker inside a fence is plain text",
            "exit %d, err %r" % (rc, err))

    # 7c. A fence still open at the end warns once, and the file is read with no fences.
    open_fence = module(tmp, "open-fence")
    test_file(open_fence, "open-fence", "alpha", """---
module: open-fence
func_id: alpha
---

***conformance tests***

# shows-a-block
```
# second-scenario
Still read as a scenario.

***acceptance tests***
""")
    rc, out, err = run(open_fence)
    if rc == 0 and b"\n# second-scenario\n" in out and err.count(b"never closed") == 1:
        ok("an unclosed fence warns once and the file is read as before")
    else:
        bad("an unclosed fence warns once and the file is read as before",
            "exit %d, err %r" % (rc, err))

    # 7d. A missing closer is read like an unclosed fence when a later fence of the same kind
    # opens with an info string: one warning, and the file is read with no fences.
    missing = module(tmp, "missing-closer")
    test_file(missing, "missing-closer", "alpha", """---
module: missing-closer
func_id: alpha
---

***conformance tests***

# prints-json
The output is:

```json
{"a": 1}

# prints-other
Some text.

***acceptance tests***

# rejects-bad
Input:

```json
{"bad": true}
```
""")
    rc, out, err = run(missing)
    if (rc == 0 and b"\n# prints-other\n" in out
            and b"\n***acceptance tests***\n\n# rejects-bad\n" in out
            and err.count(b"never closed") == 1):
        ok("a missing closer before a later fence warns and the test file is read as before")
    else:
        bad("a missing closer before a later fence warns and the test file is read as before",
            "exit %d, err %r" % (rc, err))
    missing_spec = module(tmp, "missing-spec", """---
description: A closer is missing in the first functionality.
---

***functional specs***

# alpha
Prints:

```text
hello

# beta
Prints:

```text
bye
```
""")
    rc, out, err = run(missing_spec)
    if rc == 0 and b"\n## beta\n" in out and err.count(b"never closed") == 1:
        ok("a missing closer before a later fence warns and the spec is read as before")
    else:
        bad("a missing closer before a later fence warns and the spec is read as before",
            "exit %d, err %r" % (rc, err))

    # 7e. A fence indented with a tab, as in a list item, closes on a tab-indented line too.
    tabbed = module(tmp, "tabbed", SPEC.replace("The first functionality.",
                                                "- Prints:\n\t```\n\t# not-a-func-id\n\t```"))
    rc, out, err = run(tabbed)
    if rc == 0 and b"## not-a-func-id" not in out and b"never closed" not in err:
        ok("a tab-indented fence closes on a tab-indented line")
    else:
        bad("a tab-indented fence closes on a tab-indented line", "exit %d, err %r" % (rc, err))

    # 8. A module with no functional specs at all is a warning, not a failure.
    assert_rc("a spec with no functional specs exits 0", 0, EMPTY)
    if b"no functional specs" in run(EMPTY)[2]:
        ok("the empty spec warns on stderr")
    else:
        bad("the empty spec warns on stderr")

    # 9. --output writes exactly what stdout would carry, UTF-8 with LF, parents created.
    via_stdout = run(SAMPLE)[1]
    via_output = os.path.join(tmp, "out", "scenarios.md")
    assert_rc("--output creates missing parent folders", 0, "--output", via_output, SAMPLE)
    if read(via_output) == via_stdout:
        ok("--output matches stdout byte for byte")
    else:
        bad("--output matches stdout byte for byte")
    if b"\r" not in read(via_output):
        ok("--output keeps LF endings")
    else:
        bad("--output keeps LF endings")
    utf8 = module(tmp, "utf8")
    test_file(utf8, "utf8", "alpha", """---
module: utf8
func_id: alpha
---

***conformance tests***

# naive-widget
A :Widget: named "Widžet" is created - naïve.

***acceptance tests***
""")
    utf8_out = os.path.join(tmp, "utf8.md")
    assert_rc("--output=<path> exits 0", 0, "--output=" + utf8_out, utf8)
    if "Widžet".encode("utf-8") in read(utf8_out):
        ok("--output keeps non-ASCII text UTF-8")
    else:
        bad("--output keeps non-ASCII text UTF-8")
    assert_rc("--output to unwritable path exits 1", 1,
              "--output", os.path.join(via_output, "y"), SAMPLE)

    # 9b. --tests-folder: the folder config.yaml names is scanned instead of the tests/ next
    # to the module, so a base module finds its test plain files wherever its spec lives.
    base = module(tmp, "library")
    shared = os.path.join(tmp, "app", "tests")
    body = """---
module: library
func_id: %s
---

***conformance tests***

# %s
It happens.

***acceptance tests***
"""
    write(os.path.join(shared, "library", "alpha.plain"), body % ("alpha", "from-shared"))
    rc, out, err = run(base)
    if rc == 0 and b"from-shared" not in out and b"library:alpha has no test plain file" in err:
        ok("without --tests-folder only tests/ next to the module is scanned")
    else:
        bad("without --tests-folder only tests/ next to the module is scanned",
            "exit %d, err %r" % (rc, err))
    rc, out, err = run("--tests-folder", shared, base)
    if (rc == 0 and b"# from-shared" in out and b"> from ../app/tests/library/alpha.plain" in out
            and b"library:alpha has no test plain file" not in err):
        ok("--tests-folder binds a test plain file kept away from the module")
    else:
        bad("--tests-folder binds a test plain file kept away from the module",
            "exit %d, out %r, err %r" % (rc, out, err))
    test_file(base, "library", "beta", body % ("beta", "from-beside"))
    out = run("--tests-folder=" + shared, base)[1]
    if b"from-beside" not in out:
        ok("--tests-folder replaces the tests/ next to the module")
    else:
        bad("--tests-folder replaces the tests/ next to the module")
    beside = os.path.join(os.path.dirname(base), "tests")
    assert_rc("a repeated --tests-folder exits 2", 2,
              "--tests-folder", shared, "--tests-folder=" + beside, base)
    rc, out, err = run("--tests-folder", os.path.join(tmp, "nowhere"), base)
    if rc == 0 and b"nowhere does not exist" in err and b"## alpha" in out:
        ok("a missing --tests-folder warns and exits 0")
    else:
        bad("a missing --tests-folder warns and exits 0", "exit %d, err %r" % (rc, err))
    assert_rc("--tests-folder without a folder exits 2", 2, base, "--tests-folder")
    assert_rc("--tests-folder= without a folder exits 2", 2, "--tests-folder=", base)
    rc, out, err = run("--tests-folder", "--output=" + os.path.join(tmp, "never.md"), base)
    if rc == 2 and b"--tests-folder requires a folder" in err:
        ok("--tests-folder followed by another option exits 2")
    else:
        bad("--tests-folder followed by another option exits 2", "exit %d, err %r" % (rc, err))
    assert_rc("--tests-folder followed by itself exits 2", 2,
              "--tests-folder", "--tests-folder", shared, base)
    dashed = os.path.join(tmp, "-dashed")
    write(os.path.join(dashed, "alpha.plain"), body % ("alpha", "from-dashed"))
    cwd = os.getcwd()
    os.chdir(tmp)
    try:
        out = run("--tests-folder=-dashed", base)[1]
    finally:
        os.chdir(cwd)
    if b"# from-dashed" in out:
        ok("--tests-folder=<folder> takes a folder name that starts with a hyphen")
    else:
        bad("--tests-folder=<folder> takes a folder name that starts with a hyphen",
            out.decode("utf-8", "replace"))

    # 10. Unreadable inputs exit 1, usage errors exit 2.
    assert_rc("missing spec exits 1", 1, os.path.join(FIXTURES, "does-not-exist.plain"))
    assert_rc("directory argument exits 1", 1, FIXTURES)
    assert_rc("no arguments exits 2", 2)
    assert_rc("two specs exit 2", 2, SAMPLE, EMPTY)
    assert_rc("--output without a path exits 2", 2, SAMPLE, "--output")
    assert_rc("--help exits 2", 2, "--help")

    # 11. Importing plain_sections.py leaves no __pycache__ folder inside the skill: the
    # installer does not track it, and a local npm pack would ship it.
    cache = os.path.join(os.path.dirname(SCRIPT), "__pycache__")
    shutil.rmtree(cache, ignore_errors=True)
    assert_rc("a run after clearing the bytecode cache exits 0", 0, SAMPLE)
    if os.path.exists(cache):
        bad("a run writes no __pycache__ into the skill's scripts folder")
    else:
        ok("a run writes no __pycache__ into the skill's scripts folder")


if __name__ == "__main__":
    sys.exit(main())
