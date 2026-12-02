# Credits

Two parts of this skill come from [Matt Pocock](https://github.com/mattpocock)'s [skills](https://github.com/mattpocock/skills):

- The spec template grew out of `to-spec`'s (Problem Statement, Solution, User Stories, Implementation Decisions, Testing Decisions, Out of Scope, Further Notes): the long list of user stories, the out-of-scope section, the seams and prior art for the tests, and the rule against file paths are his. The TL;DR, the frontend pages, the Gherkin scenarios, the impacts, the performance and data volume, the security matrix and the rollout section are mine, from refining features with a client.
- The ticket definition in [`TICKETS.md`](TICKETS.md) — the tracer-bullet rules, the expand–contract sequence for wide refactors, and both ticket templates — is `to-tickets`, condensed but close to its wording. The feature toggle, the foundation and cleanup tickets, the parallel lanes and the two-reader ticket body are mine.

`spec-writer` does not depend on either skill: they aren't part of this repo, and a hard dependency would break standalone installs. This file is the attribution a dependency would otherwise have carried.
