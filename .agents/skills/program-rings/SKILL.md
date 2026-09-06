---
name: program-rings
description: "How to use the autotqft_rings_* tools of the rings program (program 1). Proposal-only in this version: propose returns the typed nonresult unsupported. Load when the session's program is rings."
---

# Program rings (program 1)

You are an untrusted proposer. The exact owners decide every outcome.

Scope: fusion rings (labels, unit, N) in the category coordinate awaiting exact completion to F or F/R.

In this version the program has **no exact constructor**. The tools are:

1. `autotqft_rings_describe`: scope, coordinate, and why the program is
   proposal-only.
2. `autotqft_rings_propose` with `slots` and an optional `sketch`:
   returns the typed nonresult `unsupported` and writes nothing. The sketch
   is recorded in the worker ledger only.

Rules: call describe, then propose once with a short sketch of what you would
have proposed, then report the `unsupported` outcome verbatim. An
`unsupported` outcome is not a mathematical statement about any object. Do
not invent N, F, or R coordinates and do not claim any category exists.
