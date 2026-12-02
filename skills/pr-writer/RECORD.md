# The change record

One file per branch that holds what the diff cannot show: the decisions an agent took alone, each review round, each Sonar fix. The skills that do the work append to it, and `pr-writer` reads it for the description and for [`mr-stats.py`](mr-stats.py).

## Where

`~/.claude/changes/<repo>/<branch>.md`, outside the repository so it never lands in a commit and outlives the conversation and the worktree. `<repo>` is the main checkout's folder name, the same from every worktree:

```sh
basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
```

Create it on the first append, with the header `# <repo> · <branch>` and the three sections below. Append only: a later line never rewrites an earlier one.

## Format

One line per entry, `key=value` fields with no spaces in the value, so `mr-stats.py` can count them. Free text goes last.

```markdown
## Decisions
- A1 `src/order/OrderService.kt:48` cancel refunds through the existing PaymentPort; the spec said "refund", not how; alternative: a new RefundService

## Reviews
- R1 2026-12-02 commit=3f2a9c1 reviewers=3 agreement=0 quality=2 bugs=1 rejected=2
  - bugs `src/order/OrderService.kt:61` refund sent before the order is saved
  - quality `src/order/OrderController.kt:20` page size read from the client, unbounded
- R2 2026-12-02 commit=8b1d0e4 reviewers=2 rerun=quality,bugs fixed=3 fix-lines=+41/-12 quality=0 bugs=0

## Sonar
- S1 2026-12-02 rule=kotlin:S1192 count=3 fix=extracted the status strings to constants
```

### Decisions (`A`)

Written by `implement-ticket`, and by `spec-to-code` from what its implementers report. One line per choice the agent made that changes behaviour, an interface or the data, and that neither the spec, the ticket, the grilling record nor the user settled: a seam, a data shape, a default value, a library, a scope cut, a deviation from the spec. `file:line`, the decision, why, the alternative not taken. A choice the user was asked about is not one: it belongs in the grilling record.

### Reviews (`R`)

Written by `review-change`, one line per round. `reviewers` counts the subagents that ran, `agreement`/`quality`/`bugs` the findings kept after validation, `rejected` those dropped. Under the line, one indented line per kept finding, so a later session can re-review against them. A re-review adds `rerun=<axes>`, `fixed=` (earlier findings it confirmed fixed) and `fix-lines=` (`git diff --shortstat` of the fix, as `+added/-removed`).

### Sonar (`S`)

Written by `sonar-fix`, one line per rule it fixed: `rule=`, `count=` issues fixed, `fix=` what was done.
