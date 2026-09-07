---
name: program-stacking
description: How to use the autotqft_stacking_* tools to propose Deligne products of two retained verified scalar braided categories, materialize the exact product presentation, and request validation. Load when the session's program is stacking or free-exploration.
---

# Program stacking

You are an untrusted proposer. The exact owners decide every outcome.

1. `autotqft_stacking_describe`: what the program does and its theorem dependency.
2. `autotqft_stacking_list_retained`: autoTQFT's own retained verified roots
   with result id, constructor route, rank, identity class, and whether all
   coordinates are rational. Only rational roots can be stacked.
3. `autotqft_stacking_propose` with `slots` and optional `pairs`: each pair
   is `[left_result_id, right_result_id]`; omit `pairs` for deterministic
   enumeration of unordered pairs in identity order.
4. `autotqft_stacking_materialize`: builds the complete product presentation
   (rank = product of ranks) without verifying it.
5. `autotqft_stacking_validate`: runs the exact verifier, identity, and
   retention on one candidate; budgeted per run.

A stacked product is a known construction, never novelty. Prefer pairs with
distinct identity classes if you want distinct product identities. Deterministic
enumeration lists pairs in identity order, so the first pair is the smallest
retained root with itself.

Known limit: the exact identity kernel does not finish for rank-16 products
in this version. A `validate` result with `verification_proved: true`,
`stage_reached: identity`, and outcome `unresolved` means the exact verifier
proved the product and the identity stage stopped under its declared wall
budget; report it exactly that way. It is neither a rejection nor a retained
root.
