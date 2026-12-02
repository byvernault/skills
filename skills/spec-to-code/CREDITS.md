# Credits

The orchestration comes from [Matt Pocock](https://github.com/mattpocock)'s [`implement-spec`](https://github.com/mattpocock/skills) — tickets as a **task graph** rather than a list of steps, the **frontier** of grabbable tickets, implementer and merger subagents, context pointers instead of duplicated briefs — kept nearly intact. What is added here is the worktree numbering and the start check before the review. The ticket definition, from his `to-tickets`, now lives in `spec-writer` and is credited there.

`spec-to-code` does not depend on `implement-spec`: it isn't part of this repo, and a hard dependency would break standalone installs. This file is the attribution a dependency would otherwise have carried.
