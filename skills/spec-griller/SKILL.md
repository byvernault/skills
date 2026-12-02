---
name: spec-griller
description: "Grill the user about a feature until the design is settled, then write the spec and publish it to the project issue tracker. Use to turn a vague feature idea into a spec someone can implement."
disable-model-invocation: true
metadata:
  credits:
    skill: to-spec
    author: Matt Pocock
    url: "https://github.com/mattpocock/skills"
---

Interview the user about the feature until nothing is left silently assumed, then write the spec and publish it. Works with an existing codebase or on a greenfield feature.

The issue tracker should have been provided to you. If not, read `docs/agents/issue-tracker.md` in the repo; if that doesn't exist either, default to the local-markdown tracker (one file per issue under `.scratch/<feature-slug>/`) and say which you used.

## Process

1. Explore the repo to understand the current state of the codebase, unless there is none to explore. Note the domain glossary vocabulary and the ADRs that bind the area you're touching: both constrain the design you're about to grill, and the spec has to speak that vocabulary.

2. Grill the user: call the Skill tool with `grill-design`, briefed with the feature and what step 1 found. Let it run until its frontier is empty — a feature the user has already decided in full is the only case for skipping it, and then say so. Facts about the codebase are yours to find, never the user's to supply.

3. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Use the highest seam possible. If new seams are needed, propose them at the highest point you can. The fewer seams across the codebase, the better - the ideal number is one.

Check with the user that these seams match their expectations.

4. Call the Skill tool with `spec-writer` to write the spec from the decisions step 2 settled and the seams step 3 agreed, and to publish it to the project issue tracker. A section that does not apply to a small feature says `None`, as `spec-writer` asks.
