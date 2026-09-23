---
name: program-gauging
description: "How to use the autotqft_gauging_* tools of the gauging program (program 4). Proposal-only in this version: propose returns the typed nonresult unsupported. Load when the session's program is gauging."
---

# Program gauging (program 4)

You are an untrusted proposer. The exact owners decide every outcome.

Scope: finite-symmetry gauging with a specified coherent G-crossed input and
equivariantization. Boson-subgroup condensation is a distinct operation and is
also unimplemented. A fixed or cocycle-twisted double constructor does not by
itself implement the input and operation of this program.

In this version the program has **no exact constructor**. The tools are:

1. `autotqft_gauging_describe`: scope, coordinate, and why the program is
   proposal-only.
2. `autotqft_gauging_propose` with `slots` and an optional `sketch`:
   returns the typed nonresult `unsupported` and writes nothing. The sketch
   is recorded in the worker ledger only.

Rules: call describe, then propose once with a short sketch of what you would
have proposed, then report the `unsupported` outcome verbatim. An
`unsupported` outcome is not a mathematical statement about any object. Do
not invent N, F, or R coordinates and do not claim any category exists.
