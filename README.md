# skills

My set of skills to develop all my projects.

## The workflow

| | Skill | What it does |
|---|---|---|
| 0 | `init-project` | Records which issue tracker holds a repo's specs and tickets, in `docs/agents/issue-tracker.md`. Once per repo. |
| 1 | `spec-griller` | Grills me about a feature until the design is settled, writes the spec, publishes it to the tracker with the `ready-for-agent` label. |
| 1′ | `refine-epic` | The same with the team in the room: a refinement session on a client's feature that settles every section of the epic spec, publishes it, and splits it into parallel tickets behind a feature toggle, foundation first and cleanup last. |
| 2 | `spec-to-code` | Takes a spec's graph of tracer-bullet tickets and implements every one of them, in parallel worktrees, onto one integration branch. |
| 2′ | `implement-ticket` | One ticket in its own worktree, test-first, left running for QA. |
| 3 | `review-change` | Reviews a change on three axes (Agreement, Quality, Bugs), one parallel reviewer each, every finding validated against the code. |
| 4 | `pr-writer` | Writes the body of the merge request. |
| 5 | `review-to-pr` | Reviews, writes the description, opens the MR rebased on its target, gets the pipeline green. |

Supporting: `spec-writer` (the spec template and the ticket-splitting rules, the one place both live), `verify` (drives the app in a browser, and owns the start check), `check-mockup` (compares a screen with its mockup), `sonar-fix` (clears a SonarQube quality gate), and the three called from inside the workflow — `grill-design` (the interview `spec-griller` and `refine-epic` run), `test-first` (the red-green loop both implement skills run), `deep-modules` (the vocabulary `test-first` reaches for when an interface's shape is in question).

The **change record** (`~/.claude/changes/<repo>/<branch>.md`, format in [`pr-writer/RECORD.md`](skills/pr-writer/RECORD.md)) carries what the diff cannot show from one skill to the next: `implement-ticket` and `spec-to-code` log the decisions they took alone, `review-change` each review round, `sonar-fix` each rule fixed. `pr-writer` turns it into the description and, with `mr-stats.py`, into a **Stats** row (size, new files, tests, endpoints, review rounds and agents, Sonar fixes) whose hidden JSON line lets the MRs of a project be compared later.

Who calls whom: `review-to-pr` → `review-change` → `pr-writer`; `spec-griller` → `grill-design` and `spec-writer`; `refine-epic` → `grill-design` and `spec-writer`; `spec-to-code` → `spec-writer`; `implement-ticket` and `spec-to-code` → `test-first`, `verify` and `review-change`; `test-first` → `deep-modules`; `verify` → `check-mockup`. A skill called by another skill must stay model-invokable, so `review-change`, `pr-writer`, `spec-writer`, `verify` and `check-mockup` carry no `disable-model-invocation`.

## What lives here, and what doesn't

Everything the workflow needs. The repo is self-contained: no skill of mine calls a skill it does not ship, so installing this repo is the whole install.

That self-sufficiency is bought with copies. Where a skill of someone else's was needed, it is copied in under a name of my own, credited, and mine to maintain from then on — `grill-design`, `test-first` and `deep-modules` are [Matt Pocock](https://github.com/mattpocock)'s `grilling`, `tdd` and `codebase-design`, word for word (`grill-design` adds one closing paragraph that saves its decisions to a file). The cost is real and worth naming: an upstream fix no longer reaches me, so each copy is a fork that will drift. The gain is that `spec-griller` cannot lose its interview, and `implement-ticket` cannot lose test-first, because someone else's directory is missing on a new machine.

Every copy says so, in two places: `metadata.credits` in the frontmatter, and a `CREDITS.md` naming what was taken and from where. Eight skills carry one today. The three copied whole are taken under the upstream MIT licence, whose copyright and permission notice travels with each of them in `LICENSE.upstream`, as that licence requires of a copy.

## Install

```sh
./scripts/install.sh
```

Links every skill into `~/.claude/skills` (Claude Code) and `~/.agents/skills` (the shared agents directory). `--dry-run` says what it would do and changes nothing; `--target <dir>` points it somewhere else.

It is idempotent, so it is the one command to run after any change to the *set* of skills. It links what is new, repoints what moved, removes the link a rename left behind, and refuses to touch a name it does not own — a real directory, or a link into someone else's skills — reporting those and exiting non-zero, because two skills answering to one name is a silent ambiguity.

Editing a skill needs no re-install: the install is symlinks, so an edit is live in every agent immediately.

### Automatically

The install wires `core.hooksPath` to [`hooks/`](hooks/README.md) on its first run, so `post-merge` and `post-checkout` re-link by themselves: a pull or a branch switch that adds, renames or removes a skill fixes this machine without being asked.

For a machine where this repo is only consumed, not edited, add it to the shell profile or to a `SessionStart` hook in `~/.claude/settings.json` instead.

## Check

```sh
python3 scripts/check-skills.py
```

Frontmatter, every relative link, and any pointer to a skill that no longer exists. Exits non-zero with the list, so it works as a pre-commit hook or a CI step.

## Licence

[MIT](LICENSE), copyright Benjamin Yvernault.

`grill-design`, `test-first` and `deep-modules` are copies of someone else's MIT-licensed work, as their `CREDITS.md` says; each keeps the upstream copyright and permission notice in its own `LICENSE.upstream`, and that notice governs it rather than the one at the root.
