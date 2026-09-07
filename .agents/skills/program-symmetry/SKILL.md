---
name: program-symmetry
description: "How to use the autotqft_symmetry_* tools of the symmetry program (program 2). Proposal-only in this version: propose returns the typed nonresult unsupported. Load when the session's program is symmetry."
---

# Program symmetry (program 2)

You are an untrusted proposer. The exact owners decide every outcome.

Scope: root datum, global form, and level for a modular category of Lie type.

In this version the program has **no exact constructor**. The tools are:

1. `autotqft_symmetry_describe`: scope, coordinate, and why the program is
   proposal-only.
2. `autotqft_symmetry_propose` with `slots` and an optional `sketch`:
   returns the typed nonresult `unsupported` and writes nothing. The sketch
   is recorded in the worker ledger only.

Rules: call describe, then propose once with a short sketch of what you would
have proposed, then report the `unsupported` outcome verbatim. An
`unsupported` outcome is not a mathematical statement about any object. Do
not invent N, F, or R coordinates and do not claim any category exists.
