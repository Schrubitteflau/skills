#!/usr/bin/env python3
"""Red check for /ship: each test a diff adds must fail on the code before the diff.

Usage, from the ticket's worktree:
    redcheck.py [--base REV] -- <targeted test command, without its files>
    e.g. redcheck.py -- pnpm exec vitest run

The diff is the working tree, untracked files included, against REV (default HEAD: a ticket is uncommitted until
its merge). Its test files (and the test helpers and fixtures it changes) are copied into a temporary worktree at
REV, whose dependency folders are linked from this worktree, and the command runs there on the runnable ones.

Vitest, bun test and pytest give one result per test (JUnit); any other runner gives one per file. A test that
passes there and did not exist at REV proves nothing. The last line is the verdict: REDCHECK OK, REDCHECK FAIL
(one "- passes before the diff: ..." line each above it) or REDCHECK ERROR (the run could not be read). The full
log stays in the file the output names.
"""

import argparse
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

# Paths a diff's tests live in: test folders, and test files by name.
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|specs?|e2e)/|\.(test|spec)\.[cm]?[jt]sx?$|(^|/)test_[^/]+\.py$|_test\.py$")
# The ones a runner takes as test files.
RUNNABLE = re.compile(r"\.(test|spec)\.[cm]?[jt]sx?$|(^|/)test_[^/]+\.py$|_test\.py$")
# Git-ignored dependency folders, linked rather than installed again.
DEPENDENCY_DIRS = {"node_modules", ".venv"}


def git(*args, cwd=None, check=True):
    return subprocess.run(["git", *args], cwd=cwd, check=check, capture_output=True, text=True).stdout


def junit_flags(command, out):
    """The flags that make this runner write JUnit to `out`, or None when it cannot without a plugin."""
    words = command
    if any(w.endswith("vitest") for w in words):
        return ["--reporter=junit", f"--outputFile={out}"]
    if "bun" in words and "test" in words:
        return ["--reporter=junit", f"--reporter-outfile={out}"]
    if any(w.endswith("pytest") for w in words):
        return [f"--junitxml={out}"]
    return None


def testcases(path):
    """(name, passed) for each test case of a JUnit file."""
    for case in ET.parse(path).iter("testcase"):
        failed = any(child.tag in ("failure", "error", "skipped") for child in case)
        yield f'{case.get("classname", "")} > {case.get("name", "")}', not failed


def run(command, files, cwd, log, junit=None):
    flags = junit_flags(command, junit) if junit else []
    with open(log, "a") as out:
        out.write(f"\n$ {shlex.join(command + flags + files)}\n")
        out.flush()
        return subprocess.run(command + flags + files, cwd=cwd, stdout=out, stderr=subprocess.STDOUT).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base", default="HEAD", help="the code before the diff (default HEAD)")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- then the targeted test command")
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("give the targeted test command after --")

    root = git("rev-parse", "--show-toplevel").strip()
    base = git("rev-parse", "--verify", f"{args.base}^{{commit}}", cwd=root).strip()
    changed = git("diff", "--name-only", "--diff-filter=AMR", base, cwd=root).split("\n")
    changed += git("ls-files", "--others", "--exclude-standard", cwd=root).split("\n")
    tests = sorted({f for f in changed if f and TEST_PATH.search(f) and os.path.isfile(os.path.join(root, f))})
    runnable = [f for f in tests if RUNNABLE.search(f)]
    if not runnable:
        print("The diff adds or changes no test file.")
        print("REDCHECK OK")
        return

    log = tempfile.NamedTemporaryFile(prefix="redcheck-", suffix=".log", delete=False).name
    work = tempfile.mkdtemp(prefix="redcheck-")
    tree = os.path.join(work, "base")
    links = []
    try:
        git("worktree", "add", "--detach", "--quiet", tree, base, cwd=root)
        for current, dirs, _ in os.walk(root):
            for d in [d for d in dirs if d in DEPENDENCY_DIRS or d == ".git"]:
                dirs.remove(d)
                if d == ".git":
                    continue
                rel = os.path.relpath(os.path.join(current, d), root)
                target = os.path.join(tree, rel)
                if os.path.isdir(os.path.dirname(target)) and not os.path.lexists(target):
                    os.symlink(os.path.join(root, rel), target)
                    links.append(target)
        for f in tests:
            os.makedirs(os.path.dirname(os.path.join(tree, f)) or tree, exist_ok=True)
            shutil.copy2(os.path.join(root, f), os.path.join(tree, f))

        passing = []
        junit = os.path.join(work, "after.xml")
        if junit_flags(command, junit) is not None:
            run(command, runnable, tree, log, junit)
            if not os.path.exists(junit):
                print(f"The run wrote no result; its log: {log}")
                print("REDCHECK ERROR")
                return
            results = list(testcases(junit))
            passed = [name for name, ok in results if ok]
            print(f"{len(results)} tests of the diff run on the code before it: {len(results) - len(passed)} fail.")
            # Tests that already existed at the base: run the base's own versions of the modified files.
            before = set()
            modified = [f for f in runnable
                        if subprocess.run(["git", "cat-file", "-e", f"{base}:{f}"], cwd=root, capture_output=True).returncode == 0]
            if passed and modified:
                for f in modified:
                    with open(os.path.join(tree, f), "w") as out:
                        out.write(git("show", f"{base}:{f}", cwd=root))
                junit_before = os.path.join(work, "before.xml")
                run(command, modified, tree, log, junit_before)
                if os.path.exists(junit_before):
                    before = {name for name, _ in testcases(junit_before)}
            passing = [name for name in passed if name not in before]
        else:
            for f in runnable:
                if run(command, [f], tree, log) == 0:
                    passing.append(f"{f} (whole file: this runner gives no result per test)")

        for name in passing:
            print(f"- passes before the diff: {name}")
        print(f"Log: {log}")
        print("REDCHECK FAIL" if passing else "REDCHECK OK")
    finally:
        for link in links:
            os.unlink(link)
        git("worktree", "remove", "--force", tree, cwd=root, check=False)
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
