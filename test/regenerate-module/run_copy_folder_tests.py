#!/usr/bin/env python3
# Tests for forge/skills/regenerate-module/scripts/copy_folder.py.
#
# Usage: python3 test/regenerate-module/run_copy_folder_tests.py   (normally via test/regenerate-module/run_tests.py)
# Exit:  0 all assertions passed, 1 something failed.
#
# The assertion helpers live in tests/harness.py: byte-exact comparisons, every
# child process run with sys.executable, no shell anywhere. Fixture trees are
# built in a temp dir, so the suite passes on every platform the skill claims
# to support.

import os
import shutil
import sys
import tempfile

import harness
from harness import assert_rc, assert_stdout, bad, ok, read

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(ROOT, "forge", "skills", "regenerate-module", "scripts", "copy_folder.py")

harness.set_script(SCRIPT)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)


def make_source(tmp):
    src = os.path.join(tmp, "src")
    write(os.path.join(src, "a.txt"), b"alpha\n")
    write(os.path.join(src, "sub", "b.txt"), b"beta\n")
    return src


def assert_file(desc, path, want):
    if not os.path.isfile(path):
        bad(desc, "missing %s" % path)
    elif read(path) != want:
        bad(desc, "want %r, got %r" % (want, read(path)))
    else:
        ok(desc)


def assert_gone(desc, path):
    if os.path.lexists(path):
        bad(desc, "still there: %s" % path)
    else:
        ok(desc)


def main():
    tmp = tempfile.mkdtemp()
    try:
        run_suite(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return harness.finish()


def run_suite(tmp):
    src = make_source(tmp)

    # 1. Fresh copy: destination (with missing parents) is created.
    fresh = os.path.join(tmp, "deep", "fresh")
    assert_stdout("fresh copy exits 0, silent", b"", src, fresh)
    assert_file("fresh copy: top-level file", os.path.join(fresh, "a.txt"), b"alpha\n")
    assert_file("fresh copy: nested file", os.path.join(fresh, "sub", "b.txt"), b"beta\n")

    # 2. Merge into an existing destination: same names overwritten, extras kept.
    merged = os.path.join(tmp, "merged")
    write(os.path.join(merged, "a.txt"), b"stale\n")
    write(os.path.join(merged, "extra.txt"), b"keep me\n")
    assert_stdout("merge copy exits 0, silent", b"", src, merged)
    assert_file("merge: same-name file overwritten", os.path.join(merged, "a.txt"), b"alpha\n")
    assert_file("merge: nested file copied", os.path.join(merged, "sub", "b.txt"), b"beta\n")
    assert_file("merge: unrelated file kept", os.path.join(merged, "extra.txt"), b"keep me\n")

    # 3. Bad sources are hard errors.
    assert_rc("missing source exits 1", 1, os.path.join(tmp, "absent"), fresh)
    assert_rc("source that is a file exits 1", 1, os.path.join(src, "a.txt"), fresh)

    # 4. Usage errors (argparse exits 2).
    assert_rc("no args exits 2", 2)
    assert_rc("one arg exits 2", 2, src)
    assert_rc("three args exit 2", 2, src, fresh, fresh)

    # 5. --mirror: what the source does not hold is deleted, the rest is overwritten.
    mirror = os.path.join(tmp, "mirror")
    write(os.path.join(mirror, "a.txt"), b"stale\n")
    write(os.path.join(mirror, "gone.txt"), b"left by an earlier copy\n")
    write(os.path.join(mirror, "gone", "deep", "c.txt"), b"left by an earlier copy\n")
    write(os.path.join(mirror, "sub", "old.txt"), b"left by an earlier copy\n")
    assert_stdout("mirror copy exits 0, silent", b"", "--mirror", src, mirror)
    assert_file("mirror: same-name file overwritten", os.path.join(mirror, "a.txt"), b"alpha\n")
    assert_file("mirror: nested file copied", os.path.join(mirror, "sub", "b.txt"), b"beta\n")
    assert_gone("mirror: stale file deleted", os.path.join(mirror, "gone.txt"))
    assert_gone("mirror: stale folder deleted", os.path.join(mirror, "gone"))
    assert_gone("mirror: stale file in a kept folder deleted", os.path.join(mirror, "sub", "old.txt"))

    # 6. --mirror: a file where the source has a folder, and a folder where it has a file.
    swapped = os.path.join(tmp, "swapped")
    write(os.path.join(swapped, "sub"), b"a file named like the source folder\n")
    write(os.path.join(swapped, "a.txt", "inner.txt"), b"a folder named like the source file\n")
    assert_stdout("mirror over swapped kinds exits 0", b"", src, swapped, "--mirror")
    assert_file("mirror: folder replaces a file", os.path.join(swapped, "sub", "b.txt"), b"beta\n")
    assert_file("mirror: file replaces a folder", os.path.join(swapped, "a.txt"), b"alpha\n")

    # 7. --mirror into a destination that does not exist yet is a plain copy.
    new = os.path.join(tmp, "deep", "new")
    assert_stdout("mirror into a missing destination exits 0", b"", "--mirror", src, new)
    assert_file("mirror: fresh copy", os.path.join(new, "sub", "b.txt"), b"beta\n")

    # 8. --mirror deletes nothing when the source is bad or the folders overlap.
    kept = os.path.join(tmp, "kept")
    write(os.path.join(kept, "mine.txt"), b"keep me\n")
    assert_rc("mirror from a missing source exits 1", 1, "--mirror",
              os.path.join(tmp, "absent"), kept)
    assert_file("mirror: a missing source deletes nothing", os.path.join(kept, "mine.txt"),
                b"keep me\n")
    assert_rc("mirror onto the source itself exits 1", 1, "--mirror", src, src)
    assert_rc("mirror into a folder of the source exits 1", 1, "--mirror", src,
              os.path.join(src, "sub"))
    assert_rc("mirror into a parent of the source exits 1", 1, "--mirror", src, tmp)
    assert_file("mirror: overlapping folders delete nothing in the source",
                os.path.join(src, "sub", "b.txt"), b"beta\n")
    assert_file("mirror: overlapping folders delete nothing in the destination",
                os.path.join(kept, "mine.txt"), b"keep me\n")

    # 9. --mirror removes a link in the destination instead of copying through it.
    outside = os.path.join(tmp, "outside")
    write(os.path.join(outside, "theirs.txt"), b"not ours\n")
    linked = os.path.join(tmp, "linked")
    os.makedirs(linked)
    try:
        os.symlink(outside, os.path.join(linked, "sub"), target_is_directory=True)
    except (OSError, NotImplementedError):
        ok("mirror: link test skipped, this platform cannot create links here")
    else:
        assert_stdout("mirror over a linked folder exits 0", b"", "--mirror", src, linked)
        assert_file("mirror: the link became a real folder", os.path.join(linked, "sub", "b.txt"),
                    b"beta\n")
        assert_gone("mirror: nothing was written through the link",
                    os.path.join(outside, "b.txt"))
        assert_file("mirror: the link's target is untouched",
                    os.path.join(outside, "theirs.txt"), b"not ours\n")


if __name__ == "__main__":
    sys.exit(main())
