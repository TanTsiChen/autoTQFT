---
name: program-orbifold
description: "How to use the autotqft_orbifold_* tools of the orbifold program (program 7). Proposal-only in this version: propose returns the typed nonresult unsupported. Load when the session's program is orbifold."
---

# Program orbifold (program 7)

You are an untrusted proposer. The exact owners decide every outcome.

Scope: an unsupported catalogue entry, not a qualified mathematical operation.
The current pointed `extension` and original-parent `gauging` inputs do not
compose through this entry. Do not infer a separate constructor or release
requirement from the name; any future operation needs a precise input/output
contract and an actual consumer.

In this version the program has **no exact constructor**. The tools are:

1. `autotqft_orbifold_describe`: scope, coordinate, and why the program is
   proposal-only.
2. `autotqft_orbifold_propose` with `slots` and an optional `sketch`:
   returns the typed nonresult `unsupported` and writes nothing. The sketch
   is recorded in the worker ledger only.

Rules: call describe, then propose once with a short sketch of what you would
have proposed, then report the `unsupported` outcome verbatim. An
`unsupported` outcome is not a mathematical statement about any object. Do
not invent N, F, or R coordinates and do not claim any category exists.
