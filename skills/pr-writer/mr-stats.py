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
        ["git", "-c", "core.quotePath=false", *args],
        check=True, capture_output=True, text=True,
    ).stdout


def size_label(lines):
    for limit, label in SIZES:
        if lines < limit:
            return label
    return "XL"


def name_status(rng):
    """Map each path the change leaves behind to its status letter (A, M, R, D…)."""
    fields = git("diff", "--name-status", "-z", "-M", rng).split("\0")
    status, i = {}, 0
    while i < len(fields) - 1:
        letter = fields[i][0]
        if letter in "RC":
            status[fields[i + 2]] = letter
            i += 3
        else:
            status[fields[i + 1]] = letter
            i += 2
    return status


def line_counts(rng):
    """Yield (path, added + removed) per text file; a rename is reported under its new path."""
    fields = git("diff", "--numstat", "-z", "-M", rng).split("\0")
    i = 0
    while i < len(fields) - 1:
        added, removed, path = fields[i].split("\t", 2)
        i += 1
        if not path:
            path = fields[i + 1]
            i += 2
        if added != "-":
            yield path, int(added) + int(removed)


def pattern_counts(rng):
    """Count test cases and endpoint declarations on added and removed lines, per kind.

    One diff with rename detection, so a moved file whose content did not change
    adds nothing.
    """
    counts = {"test_cases": [0, 0], "endpoints": [0, 0]}
    kind = old_path = None
    in_header = False
    diff = git("diff", "-U0", "-M", "--src-prefix=a/", "--dst-prefix=b/", rng)
    for line in diff.splitlines():
        if line.startswith("diff --git"):
            kind = old_path = None
            in_header = True
        elif line.startswith("@@"):
            in_header = False
        elif in_header and line.startswith("--- "):
            old_path = line[6:].rstrip("\t") if line.startswith("--- a/") else None
        elif in_header and line.startswith("+++ "):
            path = line[6:].rstrip("\t") if line.startswith("+++ b/") else old_path
            if path is None or NOT_REVIEWED.search(path):
                kind = None
            else:
                kind = "test_cases" if TEST_FILE.search(path) else "endpoints"
        elif kind and line[:1] in "+-":
            pattern = TEST_CASE.match if kind == "test_cases" else ENDPOINT.search
            if pattern(line[1:]):
                counts[kind][0 if line[0] == "+" else 1] += 1
    return counts


def diff_stats(base):
    rng = f"{base}...HEAD"
    status = {p: s for p, s in name_status(rng).items() if not NOT_REVIEWED.search(p)}

    changed = excluded = 0
    touched = set()
    for path, lines in line_counts(rng):
        if lines:
            touched.add(path)
        if NOT_REVIEWED.search(path):
            excluded += lines
        else:
            changed += lines

    tests = [p for p in status if TEST_FILE.search(p)]
    counts = pattern_counts(rng)

    return {
        "size": size_label(changed),
        "lines": changed,
        "lines_not_reviewed": excluded,
        "files": len(status),
        "files_new": sum(1 for s in status.values() if s == "A"),
        "test_cases_added": counts["test_cases"][0],
        "test_cases_removed": counts["test_cases"][1],
        "test_files_new": sum(1 for p in tests if status[p] == "A"),
        "test_files_edited": sum(1 for p in tests if status[p] in "MR" and p in touched),
        "endpoints_added": counts["endpoints"][0],
        "endpoints_removed": counts["endpoints"][1],
    }


FIELD = re.compile(r"(\w[\w-]*)=(\S+)")


def record_stats(path):
    reviews = {"rounds": 0, "agents": 0, "findings": 0, "fixed": 0,
               "fix_lines": 0}
    sonar = {"fixed": 0, "rules": []}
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
            fix = re.search(r"\bfix=(.*)$", rest)
            sonar["fixed"] += count
            sonar["rules"].append(
                {"rule": rule, "count": count, "fix": fix[1].strip() if fix else ""}
            )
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
        tests += f" / −{d['test_cases_removed']}"
    tests += f", {d['test_files_new']} new / {d['test_files_edited']} edited files"
    endpoints = f"+{d['endpoints_added']}"
    if d["endpoints_removed"]:
        endpoints += f" / −{d['endpoints_removed']}"
    review = (
        f"{reviews['rounds']} rounds, {reviews['agents']} agents, "
        f"{reviews['findings']} found, {reviews['fixed']} fixed "
        f"({reviews['fix_lines']} lines)"
        if reviews["rounds"] else "none recorded"
    )
    sonar_cell = f"{sonar['fixed']} fixed" if sonar["fixed"] else "none"

    print("## Stats")
    print()
    print("| Size | New files | Tests | Endpoints | Review | Sonar | Agent decisions |")
    print("|---|---|---|---|---|---|---|")
    print(f"| {size} | {d['files_new']} | {tests} | {endpoints} | {review} | "
          f"{sonar_cell} | {decisions} |")
    for r in sonar["rules"]:
        print(f"- Sonar `{r['rule']}` ×{r['count']}: {r['fix'] or 'no fix recorded'}")
    if d["lines_not_reviewed"]:
        print()
        print(f"Size and new files exclude {d['lines_not_reviewed']} lines of lockfiles, "
              "build output, snapshots and generated code.")
    print()
    payload = {**d, "review": reviews, "sonar": sonar, "agent_decisions": decisions}
    print(f"<!-- mr-stats {json.dumps(payload, separators=(',', ':'))} -->")
    return 0


if __name__ == "__main__":
    sys.exit(main())
