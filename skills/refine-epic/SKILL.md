---
name: refine-epic
description: "Run a refinement session with the team on a client's feature: grill the room until every section of the spec is settled, publish the epic spec, then split it into parallel, toggled tickets."
disable-model-invocation: true
---

Run the refinement of one feature with the team in the room: the product owner or client, developers back and front, QA, whoever owns security and operations. One person types; the agent asks the room. The output is a published epic spec and the tickets it splits into, each mergeable on its own behind a feature toggle.

`spec-griller` is the same interview with one person and a lighter outcome. Reach for this skill when the feature is an epic a team will share.

## 1. Prepare

Before the first question, read everything the room should not have to tell you:

- the client's input: the brief, the ticket, the mockups, the documents the user points at;
- the codebase the feature lands in: the modules and pages it will touch, the domain glossary and the ADRs of the area, how roles and permissions are modelled, how feature toggles are done today (a library, a config flag, none yet), the test seams and their prior art;
- the volumes, when you can read them: row counts, request rates, file sizes, from the database or the monitoring the project has.

Run this as parallel exploration subagents when the codebase is large. Open with a five-line summary to the room: the feature as you understood it, what exists already, and the sections you will walk through.

Done when every fact the spec sections below need is either found or listed as a question for the room.

## 2. Grill the room

Call the Skill tool with `grill-design`, briefed with the feature, what step 1 found, and these rules for a room:

- **The spec's sections are the trunk of the design tree**: read the template in `spec-writer` first, and visit every one of its sections. Rollout always gets a feature toggle here: an epic merges ticket by ticket.
- **Address each open question to a role**: the product owner settles behaviour and scope, the developers the architecture, QA the scenarios, security and ops their own sections. Prefix it, `[PO]`, `[Dev]`, `[QA]`, `[Sec]`, so the person typing knows who answers.
- **The grilling record** goes to `~/.claude/grilling/<repo>/<feature-slug>.md`, `<feature-slug>` being one to three words naming the feature, since no ticket or branch exists yet. **Record who settled each decision** next to it. A decision the client must confirm and nobody in the room can, goes to **Open questions** with an owner, and the session moves on without it.
- **Volumes and permissions are numbers and matrices**, not adjectives: push for the row count, the peak, the role × action table.

Done when `grill-design`'s frontier is empty, every section of the template has been visited, and the room confirms the settled decisions.

## 3. Write and publish the spec

Call the Skill tool with `spec-writer` to write the spec from the grilling record and step 1's facts, and to publish it as the feature's epic. The spec's **Context** links the grilling record, so each ticket's review finds the decisions behind it. Show the TL;DR, the page table and the role matrix to the room before publishing: these are what the client will read.

Done when the spec is published and you hold its link.

## 4. Split into tickets

Call the Skill tool with `spec-writer` to split the spec into tickets, naming the room as the approvers of the breakdown: the developers judge the size and the edges, QA that each ticket is testable alone, the product owner that the order delivers value early.

Done when the room has approved the breakdown and the tickets are published.

## 5. Close the session

Report to the room, in this order: the epic's link; the tickets as `#`, title, TL;DR, blocked by; the first frontier, the tickets that can start today and how many developers they can keep busy; the open questions with their owners and the tickets each blocks. Then the next step: `implement-ticket` for one ticket, `spec-to-code` for the whole epic.
