#!/usr/bin/env python3
"""Print the `## Stats` section of a merge request body.

    python3 mr-stats.py --base <commit> [--record <path>]

Counts come from `git diff <base>...HEAD` in the current directory, plus the
review and Sonar lines of the change record (RECORD.md) when one is given.
The last line is an HTML comment holding the same numbers as JSON, so the
merge requests of a project can be scraped and compared later.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

SIZES = [(100, "XS"), (500, "S"), (1000, "M"), (5000, "L")]

# Lines a human does not review: lockfiles, build output, snapshots, generated code.
NOT_REVIEWED = re.compile(
    r"(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|uv\.lock|"
    r"Cargo\.lock|go\.sum|composer\.lock|Gemfile\.lock|gradle\.lockfile)$"
    r"|(^|/)(dist|build|target|node_modules|generated|__snapshots__)/"
    r"|\.min\.(js|css)$|\.snap$"
)

TEST_FILE = re.compile(
    r"(^|/)(tests?|__tests__|spec|e2e)/"
    r"|\.(spec|test|e2e-spec)\.[jt]sx?$"
    r"|(^|/)test_[^/]+\.py$|_test\.(py|go)$"
    r"|(Test|Tests|IT|Spec)\.(java|kt|scala|groovy)$"
)

TEST_CASE = re.compile(
    r"^\s*(@(Test|ParameterizedTest|RepeatedTest|TestFactory)\b"
    r"|(it|test)(\.(each|only|skip)\b[^(]*)?\s*\("
    r"|(async\s+)?def\s+test_"
    r"|func\s+Test[A-Z_]"
    r"|fun\s+`)"
)

ENDPOINT = re.compile(
    r"@(Get|Post|Put|Delete|Patch)Mapping\b"
    r"|@RequestMapping\b.*\bmethod\s*="
    r"|@(Get|Post|Put|Delete|Patch|All)\("
    r"|\b(app|router|server|api|bp|blueprint)\.(get|post|put|delete|patch|route)\(\s*['\"/]"
    r"|^\s*(get|post|put|delete|patch)\s*\(\s*\"/"
)


def git(*args):
    return subprocess.run(
        ["git", *args], check=True, capture_output=True, text=True
    ).stdout


def size_label(lines):
    for limit, label in SIZES:
        if lines < limit:
            return label
    return "XL"


def diff_stats(base):
    rng = f"{base}...HEAD"
    status = {}
    for line in git("diff", "--name-status", "-M", rng).splitlines():
        parts = line.split("\t")
        status[parts[-1]] = parts[0][0]

    changed, excluded = 0, 0
    for line in git("diff", "--numstat", "-M", rng).splitlines():
        added, removed, path = line.split("\t", 2)
        if added == "-":
            continue
        lines = int(added) + int(removed)
        if NOT_REVIEWED.search(path):
            excluded += lines
        else:
            changed += lines

    source = [p for p in status if not TEST_FILE.search(p)]
    tests = [p for p in status if TEST_FILE.search(p)]

    cases_added = cases_removed = 0
    for path in tests:
        for line in git("diff", "-U0", rng, "--", path).splitlines():
            if line.startswith(("+++", "---")):
                continue
            if line[:1] == "+" and TEST_CASE.match(line[1:]):
                cases_added += 1
            elif line[:1] == "-" and TEST_CASE.match(line[1:]):
                cases_removed += 1

    endpoints_added = endpoints_removed = 0
    if source:
        for line in git("diff", "-U0", rng, "--", *source).splitlines():
            if line.startswith(("+++", "---")):
                continue
            if line[:1] == "+" and ENDPOINT.search(line[1:]):
                endpoints_added += 1
            elif line[:1] == "-" and ENDPOINT.search(line[1:]):
                endpoints_removed += 1

    return {
        "size": size_label(changed),
        "lines": changed,
        "lines_not_reviewed": excluded,
        "files": len(status),
        "files_new": sum(1 for s in status.values() if s == "A"),
        "test_cases_added": max(cases_added - cases_removed, 0),
        "test_cases_removed": max(cases_removed - cases_added, 0),
        "test_files_new": sum(1 for p in tests if status[p] == "A"),
        "test_files_edited": sum(1 for p in tests if status[p] in "MR"),
        "endpoints_new": max(endpoints_added - endpoints_removed, 0),
        "endpoints_removed": max(endpoints_removed - endpoints_added, 0),
    }


FIELD = re.compile(r"(\w[\w-]*)=(\S+)")


def record_stats(path):
    reviews = {"rounds": 0, "agents": 0, "findings": 0, "fixed": 0,
               "fix_lines": 0}
    sonar = {"fixed": 0, "rules": {}}
    decisions = 0
    if not path or not path.exists():
        return reviews, sonar, decisions
    for line in path.read_text().splitlines():
        head = re.match(r"^- ([ARS])\d+\b(.*)", line)
        if not head:
            continue
        kind, rest = head.groups()
        fields = dict(FIELD.findall(rest))
        if kind == "A":
            decisions += 1
        elif kind == "R":
            reviews["rounds"] += 1
            reviews["agents"] += int(fields.get("reviewers", 0))
            reviews["findings"] += sum(
                int(fields.get(axis, 0)) for axis in ("agreement", "quality", "bugs")
            )
            reviews["fixed"] += int(fields.get("fixed", 0))
            lines = re.match(r"\+(\d+)/-(\d+)", fields.get("fix-lines", ""))
            if lines:
                reviews["fix_lines"] += int(lines[1]) + int(lines[2])
        elif kind == "S":
            count = int(fields.get("count", 0))
            rule = fields.get("rule", "?")
            sonar["fixed"] += count
            sonar["rules"][rule] = sonar["rules"].get(rule, 0) + count
    return reviews, sonar, decisions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--record", type=pathlib.Path)
    args = parser.parse_args()

    d = diff_stats(args.base)
    reviews, sonar, decisions = record_stats(args.record)

    size = f"{d['size']} ({d['lines']})"
    tests = f"+{d['test_cases_added']} cases"
    if d["test_cases_removed"]:
        tests = f"−{d['test_cases_removed']} cases"
    tests += f", {d['test_files_new']} new / {d['test_files_edited']} edited files"
    endpoints = str(d["endpoints_new"])
    if d["endpoints_removed"]:
        endpoints += f" (−{d['endpoints_removed']})"
    review = (
        f"{reviews['rounds']} rounds, {reviews['agents']} agents, "
        f"{reviews['findings']} found, {reviews['fixed']} fixed "
        f"({reviews['fix_lines']} lines)"
        if reviews["rounds"] else "none recorded"
    )
    rules = ", ".join(f"{r} ×{n}" for r, n in sonar["rules"].items())
    sonar_cell = f"{sonar['fixed']} fixed: {rules}" if sonar["fixed"] else "none"

    print("## Stats")
    print()
    print("| Size | New files | Tests | New endpoints | Review | Sonar | Agent decisions |")
    print("|---|---|---|---|---|---|---|")
    print(f"| {size} | {d['files_new']} | {tests} | {endpoints} | {review} | "
          f"{sonar_cell} | {decisions} |")
    if d["lines_not_reviewed"]:
        print()
        print(f"Size excludes {d['lines_not_reviewed']} lines of lockfiles, "
              "build output, snapshots and generated code.")
    print()
    payload = {**d, "review": reviews, "sonar": sonar, "agent_decisions": decisions}
    print(f"<!-- mr-stats {json.dumps(payload, separators=(',', ':'))} -->")
    return 0


if __name__ == "__main__":
    sys.exit(main())
