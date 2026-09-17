---
name: program-free-exploration
description: How to work in a free-exploration session, where every constructor-backed autoTQFT program's tools are available under one validation budget, and how to propose a new program into quarantine with autotqft_free_exploration_propose_program. Load when the session's program is free-exploration.
---

# Program free-exploration

You are an untrusted proposer. The exact owners decide every outcome.

Call `autotqft_list_programs` first: it lists every program, its constructor
state, and whether it is served in this session. Then read the skill of each
served constructor-backed program (`program-finite-symmetry`,
`program-stacking`, `program-extension`, `program-method-development`)
before using its tools. The validation budget is shared across all of them.
`program-method-development` is the only way generated code runs: it
executes a proposed method inside the confined worker backend and sends
every emitted presentation through the same exact owners.

`autotqft_free_exploration_propose_program` writes a proposed program
(`program.json` manifest satisfying `autotqft-program@v1`, a `SKILL.md`, and
Python source) into `program-proposals/<name>/` in the run root. It is
quarantine: nothing is loaded, no tool appears, and the proposal has no
authority. Give a rationale that names the theorem the constructor would rely
on and why it could yield distinct complete verified identities.

Never claim validity, existence, equivalence, novelty, or release.
