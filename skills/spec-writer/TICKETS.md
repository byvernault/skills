# Splitting a spec into tickets

A ticket is a **tracer bullet**: a narrow but complete path through every layer it needs (schema, API, UI, tests), never a horizontal slice of one layer. Cut it as small as it goes while staying demoable: one behaviour, usually one user story or a few of its scenarios, testable from the backend and from the frontend, and done in one fresh context window. Prefactoring comes first: make the change easy, then make the easy change.

## The graph

Each ticket declares its **blocking edges**, the tickets that must finish before it starts. The tickets form a task graph whose **frontier**, the tickets ready to start, should be as wide as the team, so developers work in parallel from day one.

When the spec's **Rollout** names a feature toggle, the foundation, toggle and cleanup rules below apply. When it says `None`, the graph is the tracer bullets alone.

- **Foundation first.** Ticket `01` holds what every other ticket would otherwise fight over, and nothing else: the feature toggle, the additive migrations, the shared domain types, the API contracts as stubs, the routes of new pages as empty shells behind the toggle. Keep it thin: it blocks everything, so every day it takes is a day nobody else starts.
- **Then fan out.** Every other ticket is blocked by `01` and by as few others as possible. Two tickets that would edit the same hot spot (one service, one shared component, one migration file) are sequenced or merged, not left to conflict.
- **Split a story across backend and frontend** only when it buys parallelism and the contract is fixed in `01`. Then each half stays testable alone: the backend through API tests, the frontend against a mock of the contract, and the story's end-to-end scenario goes to whichever half lands last.
- **Cleanup last.** The final ticket is blocked by every other one. It removes the toggle and the code path it hid, runs the destructive half of the migrations (drop the old column or table), and deletes the stubs and mocks the split needed. It starts once the feature is on for good, a decision the spec's **Rollout** section names an owner for.

## The toggle

Every ticket ships behind the feature toggle, off by default, so it can merge to the default branch on its own, or to an integration branch, and production behaves as before until the toggle is turned on. Each ticket says how to turn the toggle on to QA it. A migration cannot hide behind a toggle, so while the toggle lives every migration is additive and every old reader keeps working: expand now, contract in the cleanup ticket. The cleanup ticket is the exception: it removes the toggle, so it ships without one and is checked with the toggle gone.

## Wide refactors

A mechanical change whose blast radius fans across the codebase (rename a column, retype a shared symbol) can't land green as a vertical slice. Sequence it as expand–contract instead: one ticket adds the new form beside the old, then one ticket per batch of call sites (per package, per directory) each blocked by the expand, then a ticket deletes the old form once no caller remains, blocked by every batch. When even a batch can't stay green alone, let the batches share an integration branch and block a final integrate-and-verify ticket; green is promised only there.

## The breakdown, for approval

Before publishing anything, present the breakdown and iterate until the approvers the caller named, the user by default, approve it:

| # | Title | TL;DR | Stories | Blocked by | Lane |
|---|---|---|---|---|---|

Then the graph, drawn as `SKILL.md`'s **Implementation plan** says: one `subgraph` per wave (`01`, then everything it unblocks, then the next wave, cleanup last), so the width of each wave, the parallel work, shows at a glance. Start from the plan already in the spec's TL;DR and say what the breakdown changes in it. Every user story is covered by at least one ticket. Ask whether the granularity, the edges and the lanes are right.

## The ticket body

Two readers, in this order: a human who skims, then the developer or agent who builds it. Use the spec's domain vocabulary. Avoid file paths and code snippets: they go stale fast (a prototype snippet that encodes a decision is the exception).

```markdown
**TL;DR**: <one or two sentences a product owner understands: what the user can do once this is merged>

## What to build
The end-to-end behaviour this ticket makes work, from the user's perspective, then what it touches: the module, the contract, the page, the migration, each named in the spec's words.

## Scenarios
The Gherkin scenarios of the spec this ticket makes pass, copied with their `@US` tags, plus any narrower scenario the ticket needs.

## Tests
- Backend: <the API or domain tests, at the seam the spec names>
- Frontend: <the component or end-to-end tests>

## Toggle
`<toggle-name>`: how to turn it on to QA this ticket, and what stays unchanged with it off. Omit when the spec has no toggle. For the cleanup ticket: that rollout is complete and the toggle is removed.

## Acceptance criteria
- [ ] Each scenario above passes
- [ ] With the toggle off, behaviour is unchanged (when the spec has one; for the cleanup ticket instead: the rollout is complete, and with the toggle removed the feature works as it did with it on)
- [ ] <criterion specific to this ticket>

## Blocked by
Each blocking ticket, or "None (can start immediately)". Omit when the tracker's edges are native.

## Parent
The spec's issue. Omit for local files.
```

## Publishing

Publish blockers first, in dependency order, so each ticket's edges can name real identifiers. Use the tracker's native blocking relationship where it has one, and make each ticket a child of the spec (sub-issue, Epic link, child work item). Apply the `ready-for-agent` label, created first as `SKILL.md`'s **Label** says: the tickets are agent-grabbable by construction.

A ticket whose slice spans two repositories, each with its own tracker project (an API and its front end), stays one slice but gets one issue in each: same title, each linking the other, with a blocking edge when one half waits on the other. Both bodies name the same branch, so the two worktrees share one branch name. The graph keeps one node for the slice, labelled with both project-qualified references (`api#42 + front#17 Schema v4`), since issue numbers are per project.

Then replace the implementation plan in the spec's TL;DR with the approved graph and its wave lines, each node labelled with the ticket's real identifier where the tracker gives one (`#42 Schema v4`, and both references for a slice across two repositories), so the spec shows how it is built as it really is. That block is the only edit to the spec's issue: never close it or change anything else in it.

**Local markdown**: one file per ticket under `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order, never one combined file, with `# <NN>: <Ticket title>` and `**Status:** ready-for-agent` above the body.

Give back the list of tickets with their links, and the first frontier: the tickets that can start now.
