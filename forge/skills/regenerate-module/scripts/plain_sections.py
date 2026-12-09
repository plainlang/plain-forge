#!/usr/bin/env python3
# Extract one section from .plain specs and print the bodies to stdout.
#
# Usage: plain_sections.py [--include-filename] [--output <path>] <section> <spec.plain> [spec.plain ...]
#
# Sections (case-insensitive, `-` and `_` interchangeable):
#   definitions          defs        :plainDefinitions:
#   implementation-reqs  impl-reqs   impl    :plainImplementationReqs:
#   test-reqs                                :plainTestReqs:
#   functional-specs     func-specs  specs   :plainFunctionality:
#   conformance-tests    conf-tests          :ConformanceTests:
#   acceptance-tests     acc-tests           :AcceptanceTests:
#   all                  all-sections everything   - every section, in file order
#
# The first four sections live in a spec plain file and the two test sections in a test plain
# file; `all` prints whichever of them the given file holds. Every section is top level - a
# marker that is indented is not a section.
#
# The ***section*** marker itself is never printed, except for `all`, which keeps every
# section's own marker so the sections stay distinguishable. `>` comment lines are always
# dropped. With --include-filename each body is preceded by a "## <path>" heading.
#
# Lines inside a fenced code block are kept as plain text, so a marker, heading or `>` line
# there has no effect. A fence opens on a line that starts with three or more backticks or
# tildes. It closes on the next line holding only at least as many of the same character. A
# fence still open at the end of a file is a warning, and that file is read with no fences.
# So is a fence that opens again with an info string, such as ```json, before it closes.
#
# --output <path> (or --output=<path>) writes the result to <path> instead of stdout, creating
# missing parent folders, so callers never need shell redirection. Windows PowerShell 5.1
# writes UTF-16LE for `>` and `>>`, which corrupts files that later steps read back, so
# redirecting here rather than in the calling shell keeps the output UTF-8/LF on every
# platform. Warnings stay on stderr.
#
# Portability: the standard library only, Python 3.8+, no shell and no awk - so the same
# command line works from sh, PowerShell and cmd alike. Everything is written as bytes to
# keep the output UTF-8 with LF endings even on a Windows console, whose text streams would
# otherwise re-encode to cp1252 and translate \n to \r\n.
#
# Exit: 0 ok (a missing section only warns on stderr), 1 unreadable file or unwritable
#       --output path, 2 usage error / unknown section.

import os
import re
import sys

# Deliberately no f-strings anywhere in this file: it has to stay parseable by Python 2 so
# that a probe landing on an old `python` reaches this guard and gets a clear message instead
# of a SyntaxError traceback.
if sys.version_info < (3, 8):
    sys.stderr.write(
        "plain_sections.py: error: Python 3.8 or newer is required, found %s\n"
        % ".".join(str(part) for part in sys.version_info[:3])
    )
    sys.exit(1)

PROG = os.path.basename(sys.argv[0])

USAGE = """usage: %(prog)s [--include-filename] [--output <path>] <section> <spec.plain> [spec.plain ...]

sections (case-insensitive, - and _ interchangeable):
  definitions          defs       :plainDefinitions:
  implementation-reqs  impl-reqs  impl    :plainImplementationReqs:
  test-reqs                               :plainTestReqs:
  functional-specs     func-specs specs   :plainFunctionality:
  conformance-tests    conf-tests         :ConformanceTests:
  acceptance-tests     acc-tests          :AcceptanceTests:
  all                  all-sections everything
"""

# Every alias, normalized, mapped to the canonical section name the parser matches on.
SECTIONS = {
    "definitions": "definitions",
    "defs": "definitions",
    "plaindefinitions": "definitions",
    "implementation reqs": "implementation reqs",
    "impl reqs": "implementation reqs",
    "impl": "implementation reqs",
    "plainimplementationreqs": "implementation reqs",
    "test reqs": "test reqs",
    "plaintestreqs": "test reqs",
    "functional specs": "functional specs",
    "func specs": "functional specs",
    "specs": "functional specs",
    "plainfunctionality": "functional specs",
    "conformance tests": "conformance tests",
    "conf tests": "conformance tests",
    "conformancetests": "conformance tests",
    "acceptance tests": "acceptance tests",
    "acc tests": "acceptance tests",
    "acceptancetests": "acceptance tests",
    "all": "all",
    "all sections": "all",
    "everything": "all",
}

COMMENT_RE = re.compile(r"^[ \t]*>")
BLANK_RE = re.compile(r"^[ \t]*$")
MARKER_RE = re.compile(r"^[ \t]*\*\*\*(.*)\*\*\*[ \t]*$")
FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")

# Files whose unclosed fence was already warned about, so each is named once per run.
unclosed_warned = set()


def byte_sink(stream):
    """The binary writer under a text stream - or the stream itself when it already is one."""
    return getattr(stream, "buffer", stream)


def write_text(sink, text):
    """Write text as UTF-8 bytes, bypassing any encoding and newline translation on the way."""
    try:
        sink.write(text.encode("utf-8", "surrogateescape"))
    except TypeError:  # a text-only stream substituted by a caller
        sink.write(text)
    sink.flush()


def error(message):
    write_text(byte_sink(sys.stderr), "%s: error: %s\n" % (PROG, message))


def warning(message):
    write_text(byte_sink(sys.stderr), "%s: warning: %s\n" % (PROG, message))


def usage():
    write_text(byte_sink(sys.stderr), USAGE % {"prog": PROG})
    sys.exit(2)


def normalize_section(name):
    """Lowercase, - / _ -> space, collapse and trim whitespace, strip the colons of :Concept:."""
    name = " ".join(name.lower().replace("_", " ").replace("-", " ").split())
    if name.startswith(":"):
        name = name[1:]
    if name.endswith(":"):
        name = name[:-1]
    return name


def marker_name(line):
    """Section name of a ***marker*** line, normalized; None if the line is not a marker."""
    match = MARKER_RE.match(line)
    if match is None:
        return None
    name = re.sub(r"[ \t]+", " ", match.group(1).lower()).strip(" ")
    if name == "":  # a bare ****** is not a section marker
        return None
    return name


def read_lines(path):
    """Records exactly as awk would see them: split on \\n only, one trailing \\r stripped."""
    handle = open(path, "r", encoding="utf-8", errors="surrogateescape", newline="")
    try:
        text = handle.read()
    finally:
        handle.close()
    if text == "":
        return []
    if text.endswith("\n"):
        text = text[:-1]
    return [line[:-1] if line.endswith("\r") else line for line in text.split("\n")]


def frontmatter_end(lines):
    """Index of the first line after the YAML frontmatter; 0 when the file has none."""
    if not lines or lines[0].strip() != "---":
        return 0
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return index + 1
    return 0


def fenced(lines, start=0):
    """Per line, whether it is inside a fenced code block, the fence lines included.

    None when a fence is still open at the end of `lines`, or opens again before it closes.
    """
    inside = [False] * len(lines)
    fence = None
    for index in range(start, len(lines)):
        line = lines[index]
        if fence is None:
            match = FENCE_RE.match(line)
            if match is not None:
                fence = match.group(1)
                inside[index] = True
            continue
        match = FENCE_RE.match(line)
        if (match is not None and match.group(1)[0] == fence[0]
                and len(match.group(1)) >= len(fence)
                and line[match.end():].strip(" \t") != ""):
            return None  # an opener with an info string: the closer before it is missing
        inside[index] = True
        closing = line.strip(" \t")
        if len(closing) >= len(fence) and closing == fence[0] * len(closing):
            fence = None
    if fence is not None:
        return None
    return inside


def extract(path, want, show_path):
    """The body of `want` in `path`, newline-terminated; None when the section is absent."""
    buf = []
    pending = 0  # blank lines held back, so a trailing run never reaches the output
    in_section = False

    def flush_blanks():
        for _ in range(pending):
            buf.append("")

    lines = read_lines(path)
    inside = fenced(lines, frontmatter_end(lines))
    if inside is None:
        if path not in unclosed_warned:
            unclosed_warned.add(path)
            warning("%s: a code fence is never closed, so the file is read with no fences" % path)
        inside = [False] * len(lines)

    for line, in_fence in zip(lines, inside):
        marker = None if in_fence else marker_name(line)
        col0 = line.startswith("***")

        if marker is not None and col0:
            if want == "all":
                if buf:
                    buf.append("")  # blank line before each new section
                buf.append(line)  # keep the ***marker*** verbatim
                in_section = True
                pending = 0
            elif marker == want:
                in_section = True
                pending = 0
            elif in_section:
                in_section = False
            continue
        if not in_section:
            continue
        if not in_fence and COMMENT_RE.match(line):
            continue
        if BLANK_RE.match(line):
            if buf:
                pending += 1
            continue
        flush_blanks()
        pending = 0
        buf.append(line)

    while buf and BLANK_RE.match(buf[-1]):
        buf.pop()
    if not buf:
        return None

    head = ["## " + path, ""] if show_path else []
    return "\n".join(head + buf) + "\n"


def parse_args(argv):
    """Options are recognized wherever they appear, including after the positionals."""
    show_path = False
    out = None
    positional = []

    args = list(argv)
    while args:
        arg = args.pop(0)
        if arg == "--include-filename":
            show_path = True
        elif arg == "--output":
            if not args:
                error("--output requires a path")
                usage()
            out = args.pop(0)
        elif arg.startswith("--output="):
            out = arg[len("--output="):]
            if out == "":
                error("--output requires a path")
                usage()
        elif arg in ("-h", "--help"):
            usage()
        else:
            positional.append(arg)

    return show_path, out, positional


def main(argv):
    show_path, out, positional = parse_args(argv)

    if len(positional) < 2:
        usage()

    section_arg = positional[0]
    want = SECTIONS.get(normalize_section(section_arg))
    if want is None:
        error("unknown section: %s" % section_arg)
        usage()

    # Open once, here, so every write below lands in the file. Truncating up front makes an
    # unwritable path a clean error before any spec is read.
    if out is None:
        sink = byte_sink(sys.stdout)
        handle = None
    else:
        try:
            parent = os.path.dirname(out)
            if parent and not os.path.isdir(parent):
                os.makedirs(parent)
            handle = open(out, "wb")
        except (IOError, OSError):
            error("cannot write %s" % out)
            return 1
        sink = handle

    exit_status = 0
    printed = False
    try:
        for path in positional[1:]:
            if os.path.isdir(path) or not os.access(path, os.R_OK):
                error("cannot read %s" % path)
                exit_status = 1
                continue

            try:
                body = extract(path, want, show_path)
            except (IOError, OSError):
                error("cannot read %s" % path)
                exit_status = 1
                continue

            if body is None:
                if want == "all":
                    warning("no sections in %s" % path)
                else:
                    warning("no '%s' in %s" % (want, path))
                continue

            if printed:
                write_text(sink, "\n")
            write_text(sink, body)
            printed = True
    finally:
        if handle is not None:
            handle.close()

    return exit_status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
