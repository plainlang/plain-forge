import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { describe, test } from "node:test";

// The regenerate-module scripts are Python, and so are their suites. Running
// each suite from here puts them in `npm test`, which the release gates call.
const suitesDir = path.join(path.dirname(fileURLToPath(import.meta.url)), "regenerate-module");
const suites = fs
  .readdirSync(suitesDir)
  .filter((name) => /^run_.+_tests\.py$/.test(name))
  .sort();

// The same candidates, in the same order, as Step 0 of the regenerate-module skill.
const CANDIDATES = [["python3"], ["py", "-3"], ["python"]];
const PROBE = "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)";

function findPython() {
  for (const [cmd, ...args] of CANDIDATES) {
    if (spawnSync(cmd, [...args, "-c", PROBE]).status === 0) return { cmd, args };
  }
  return null;
}

describe("regenerate-module Python suites", () => {
  const python = findPython();

  // A missing interpreter fails the run: skipping quietly would let a release
  // ship scripts nobody tested.
  test("Python 3.8 or newer is on PATH", () => {
    assert.ok(python, "none of `python3`, `py -3` and `python` is Python 3.8 or newer");
  });

  test("there is at least one suite", () => {
    assert.ok(suites.length > 0, `no run_*_tests.py in ${suitesDir}`);
  });

  for (const suite of suites) {
    test(suite, { skip: python ? false : "no Python interpreter" }, () => {
      // -B keeps this process from writing test/regenerate-module/__pycache__.
      // It does not reach the scripts the suite starts, so the suite's own
      // check that they write no bytecode still means something.
      const result = spawnSync(python.cmd, [...python.args, "-B", path.join(suitesDir, suite)], {
        encoding: "utf8",
      });
      assert.equal(result.status, 0, `${suite} failed:\n${result.stdout}${result.stderr}`);
    });
  }
});
