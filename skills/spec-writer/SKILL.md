---
name: spec-writer
description: "Write a feature spec and split it into tickets: the spec template and each section's bar, the ticket-splitting rules, and how both are published to the tracker. Use when writing or publishing a spec, splitting a spec into tickets, and when another skill needs either."
metadata:
  credits:
    skill: to-spec, to-tickets
    author: Matt Pocock
    url: "https://github.com/mattpocock/skills"
---

The single source of truth for a spec and its tickets. Two jobs: **write** a spec and publish it, or **split** a published spec into tickets, following [`TICKETS.md`](TICKETS.md).

## Input

The caller gives you the job, the settled decisions (a grilling record, a refinement session, the conversation) and the codebase facts it found, and for a split, who approves the breakdown (the user, unless the caller names a team). Write from those decisions only. A section they leave unsettled goes to **Open questions**, never filled with a guess.

The issue tracker should have been provided to you. If not, read `docs/agents/issue-tracker.md` in the repo; if that doesn't exist either, default to the local-markdown tracker (one file per issue under `.scratch/<feature-slug>/`) and say which you used.

## Two readers

The TL;DR and **Context** are for the client and the team: plain words, no jargon, readable in one minute. Every other section is for the developer or agent who implements it: exhaustive, in the project's domain language (`GLOSSARY.md`), respecting the ADRs of the area. No file paths or code snippets, which go stale; a snippet from a prototype that encodes a decision more precisely than prose (state machine, schema, type shape) is the exception, trimmed to the decision.

Every section is filled or says `None` and why. A section that does not apply to this feature still says so: an empty **Security** is a decision, a missing one is a gap.

## Spec template

````markdown
# <Feature title>

**TL;DR**: <two or three sentences: who gets what, and why now>

<the implementation plan: a Mermaid graph of waves and tickets, then one line per wave>

## Context
## User stories
## Out of scope
## Architecture
## Frontend
## Acceptance tests
## Impacts
## Performance and data volume
## Security, roles and permissions
## Rollout
## Open questions
````

### Implementation plan

Under the TL;DR, how the feature gets built: the waves it ships in and the tickets of each wave, so the client sees the order of delivery and the team sees how much runs in parallel. A Mermaid `flowchart LR` with one `subgraph` per wave, each ticket a node labelled `NN Short title` (two or three words), and an arrow from each ticket to every ticket it unblocks:

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    T01["01 Schema v4"]
  end
  subgraph W2["Wave 2"]
    T02["02 Seed v4"]
    T03["03 PDF + Markdown"]
    T04["04 Editor cards"]
  end
  subgraph W3["Wave 3"]
    T05["05 History + labels"]
  end
  T01 --> T02 & T03 & T04
  T04 --> T05
```

Then one line per wave, in plain words: what it delivers and what it unlocks (`Wave 1: the new resume format, which every other ticket builds on.`).

Draw it from the settled decisions with [`TICKETS.md`](TICKETS.md)'s graph rules: the foundation alone in wave 1, the fan-out next, the cleanup alone in the last wave when **Rollout** names a toggle. A feature that ships in one merge says `One ticket, one wave.` instead of a graph. When the split is approved, the approved graph replaces this one (see **Split**).

### Context

Why we do this: the problem from the user's or client's side, what it costs today, and how we will know it worked (the measure of success).

### User stories

A long, numbered list, `US1`, `US2`…, covering every actor and every path, the unhappy ones included: `As a <actor>, I want <capability>, so that <benefit>`. Stories are what the tickets trace to, so a behaviour with no story will not get built.

### Out of scope

What was asked for or assumed and is left out, with why. The refinement's most useful output: it is where the client's expectation is set.

### Architecture

Every structural choice and change, each with its reason and the alternative turned down: new or changed modules (controller, domain, provider, adapter), API contracts (method, route, request, response, errors), schema changes, new stack, language, database or external system, events and jobs. A Mermaid diagram of the touched modules and their neighbours, new ones marked `classDef added fill:#d4f8d4`, changed ones `classDef changed fill:#fff3c4`. A choice big enough to outlive the feature is proposed as an ADR.

### Frontend

The pages: how many are added and how many changed, then one row per page.

| Page | Route | New or changed | What the user does there | Roles | Mockup |
|---|---|---|---|---|---|

Mockup is the link when one exists, else `to design`. Shared components the pages add or change, and the empty, loading and error states. A feature with no UI says `None`.

### Acceptance tests

A good test checks external behaviour through a public interface, never implementation details, so it survives a refactor. The behaviour as Gherkin, one `Feature` per area, each `Scenario` tagged with the story it proves (`@US3`). Happy path, edge cases, errors, and one scenario per role boundary. These scenarios are the contract every ticket copies its share of.

```gherkin
@US3
Scenario: A manager exports the orders of their own team only
  Given a manager of team "Lyon" and orders from teams "Lyon" and "Paris"
  When they export the orders of last month
  Then the file holds the "Lyon" orders only
```

Then the **seams**: the level each scenario is automated at (API test, component test, end-to-end), preferring the highest existing seam and the fewest new ones, with prior art in the codebase to copy.

### Impacts

What the feature reaches outside its own code, most likely first: callers of changed contracts, shared components and screens, other teams' consumers (events, exports, public APIs), data already stored, batch jobs, integrations, documentation and support.

### Performance and data volume

Numbers, with their source: rows or documents today and in a year, requests at peak, file sizes, latency the user will accept. From them: pagination on the API side for every list, indexes, what is cached, what runs async, and the scaling test that proves it on seeded data at that volume.

### Security, roles and permissions

A matrix of role × action (`allowed`, `own data only`, `denied`), covering every action the stories name. Then the data the feature touches and its sensitivity (personal data, GDPR basis and retention, secrets), where authentication and authorisation are enforced (the backend, always), audit needs, and the abuse cases worth a scenario.

### Rollout

Whether the feature ships behind a toggle. It does when the split will give more than one ticket that changes behaviour, and always for an epic: the toggle keeps every ticket mergeable on its own. Then: its name, default `off`, who turns it on, in which environment first. A feature small enough for one ticket says `None: ships in one merge`. How the data migrates under it (additive while the toggle lives, destructive only at cleanup). What the cleanup removes once the feature is on for good.

### Open questions

Each with an owner and the decision it blocks. A question that blocks a story's behaviour blocks publishing.

## Publish

Publish the spec to the tracker as the feature's parent: an Epic in JIRA, an epic or parent work item in GitLab, a parent issue in GitHub, a card in Trello, `.scratch/<feature-slug>/spec.md` locally. Use the operations `docs/agents/issue-tracker.md` records. Apply the `ready-for-agent` label (see **Label** below).

Give back the spec's link or path.

## Label

The spec and every ticket get the `ready-for-agent` label. Create it before the first use, since a fresh project won't have it:

- **GitHub**: `gh label create ready-for-agent --color 0E8A16 --description "Ready for an agent to pick up" --force` (safe to run every time).
- **GitLab**: `glab label create --name ready-for-agent --color '#0E8A16' --description "Ready for an agent to pick up"`; an "already exists" error is expected. A group epic only takes group labels, so when the spec is a GitLab epic, create the label in its group instead and skip the project one, which the group's projects then inherit: `glab api --method POST groups/<group path, URL-encoded>/labels -f name=ready-for-agent -f color='#0E8A16' -f description="Ready for an agent to pick up"`; a 409 means it exists.
- **Local markdown**: `**Status:** ready-for-agent` near the top of the file.
- **Other tracker**: its equivalent from `issue-tracker.md`, or none if it has no such concept.

## Split

Follow [`TICKETS.md`](TICKETS.md): the breakdown, its approval, then publishing the tickets as children of the spec, then the spec's implementation plan brought in line with the tickets published.
