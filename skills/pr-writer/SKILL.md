---
name: pr-writer
description: "Write the body of a pull or merge request: the template, each section's bar, and the visual that carries the change. Use when writing or updating a PR or MR description, and when another skill needs the body template."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

The single source of truth for the body of a pull or merge request. `review-to-pr` calls this skill for its description step; reach for it directly for any other PR body.

## Input

The caller gives you the change (a base commit, a diff, or a pull request), and may give you review findings to fold in and an output path. Write to that path when there is one, else print the body. Nothing else in the repository changes here.

Read the branch's [change record](RECORD.md) when it exists: the decisions an agent took alone, the review rounds, the Sonar fixes. Read the grilling record `~/.claude/grilling/<repo>/<branch>.md` too, for what the user settled.

## Concise

The reader is a reviewer with five minutes. One line per bullet, no preamble, no restating the diff. A section with nothing to say is one line: `None`, and why when it is not obvious. In the project's domain language (`GLOSSARY.md`). Every `file:line` points into the change.

## Template

```markdown
## Context
<two or three sentences: what and why, linked to the ticket or spec>

## Decisions taken without you
- `path/file.ts:42`: <decision>; <why>; <alternative not taken>

## What to review
- `path/file.ts:42`: <why it needs a careful look>

## Architecture
<visual, plus the screenshot of each changed page>

## Tests
- `path/test_file`: `<test name>`: <behaviour it proves>

## Blast radius
**Door:** <one-way or two-way>: <why>
- <what outside the diff this can affect, and how>

## What to QA
- [ ] <role> on <URL or screen>: <action> → <expected result>

<output of mr-stats.py: its ## Stats heading, the table, the Sonar lines, the JSON comment>
```

## Context

What the change does and why, linked to the ticket or spec. Skip the preamble.

## Decisions taken without you

Every `A` line of the change record, plus any choice of the same kind you find in the diff that the record missed: behaviour, an interface or data that neither the spec, the ticket, the grilling record nor the user settled. These are what the human on the loop approves or reverts, so none is dropped and none is softened. `None` when there were none.

## What to review

Three to six places that reward a careful look: core logic, a non-obvious decision, an edge case, a migration, a security boundary. Put mechanical changes on one line. A validated Quality finding the change keeps goes here with its `file:line`.

## Architecture

Pick the smallest view that makes the key point clear. [`VISUALS.md`](VISUALS.md) holds the menu: pseudocode, call tree, component tree, file tree, Mermaid, diff, whole block, with the shape to match each topic and where to place it.

- **Backend or structural change**: a Mermaid diagram (`flowchart`, `sequenceDiagram`, `classDiagram` or `erDiagram`) of the touched nodes and their neighbours, marked with `classDef added fill:#d4f8d4` / `classDef changed fill:#fff3c4` and a one-line legend.
- **Frontend change**: one line per changed page (route, what changed), each with a screenshot, before and after when cheap, taken with the project's own run skill, else by driving the app with `verify`. Upload it through the forge, else save it under `$TMPDIR` and leave a `<!-- screenshot: <path> -->` placeholder for the caller to attach. App won't launch: say so and keep the placeholder.

A change that is both gets both.

## Tests

Only the tests that matter: the one that fails before and passes after, a test that pins an edge case or a contract, an existing test whose expectation changed (say why it changed: that is a behaviour change). Name the behaviour each proves, not the mechanics. Run them and state `N passed`. The counts are in **Stats**; don't list the rest. No tests: `None` with the reason, or flag the gap.

## Blast radius

**Door** is how reversible the merge is. A two-way door is undone by a revert. A one-way door is not: a destructive migration, a published API, a data rewrite.

Then what the change can reach outside its own diff, most likely first. Search for:

- callers of changed signatures, endpoints, events, schemas or shared components
- data: migrations, stored formats, cache keys
- config, flags, env vars, dependencies
- for UI, other screens using the touched components, and small screens

## What to QA

A checklist the QA can run without reading the code: who signs in, where they go, what they do, what they should see. The happy path first, then the edge cases and the blast-radius items a click can reach. Give the worktree's URL when one is running. Nothing to click (a library, a refactor with no visible effect): `None` and what proves it instead.

## Stats

Run [`mr-stats.py`](mr-stats.py) from the repository and paste its whole output, heading and hidden JSON line included:

```sh
python3 <this skill's folder>/mr-stats.py --base <base> --head <head> --record ~/.claude/changes/<repo>/<branch>.md [--exclude '<regex>']
```

`<head>` is the change's own head, never whatever is checked out: the MR's source branch (fetched first) or the commit given. Given only a diff, with no commit to point at, leave **Stats** out and say why. `--exclude` keeps out of the size the generated files the default patterns miss (an OpenAPI snapshot, generated client types); record it in the project's `AGENTS.md` so every MR of the project uses the same one.

Size counts added plus removed lines, lockfiles, build output, snapshots and generated code excluded: XS under 100, S under 500, M under 1000, L under 5000, XL from 5000. Tests are test cases added and removed (`@Test`, `it(`, `test(`, `def test_`…), then test files new and edited. Endpoints are route declarations added and removed (Spring, NestJS, Express, FastAPI, Flask, Ktor). A file moved without edits adds nothing to either. Sonar lists each rule with what was done to fix it. Agent decisions reads `not recorded` when the branch has no change record: an absent record is not zero decisions. The test and endpoint figures are pattern counts: check them against the diff. When the script missed or over-counted, rerun it with `--set <field>=<n>` (`test_cases_added`, `endpoints_removed`…) so the table and the JSON carry the same corrected figure, and add a note under the table saying what was corrected and why. An XL size goes in **What to review** too, as a reason to ask for a split.
