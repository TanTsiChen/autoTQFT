---
name: program-stacking
description: How to use the autotqft_stacking_* tools to propose Deligne products of two retained verified scalar braided categories, request complete exact product construction and validation. Load when the session's program is stacking or free-exploration.
---

# Program stacking

You are an untrusted proposer. The exact owners decide every outcome.

1. `autotqft_stacking_describe`: what the program does and its theorem dependency.
2. `autotqft_stacking_list_retained`: autoTQFT's own retained verified roots
   with result id, constructor route, rank, identity class, and whether all
   coordinates are rational. Both rational and exact algebraic coordinates
   can be stacked; this flag describes cost, not eligibility or validity.
3. `autotqft_stacking_propose` with `slots` and optional `pairs`: each pair
   is `[left_result_id, right_result_id]`; omit `pairs` for deterministic
   enumeration of unordered pairs in identity order.
4. `autotqft_stacking_validate`: runs the exact verifier, identity, and
   retention on one candidate; budgeted per run.

A stacked product uses a known construction; its novelty is not established.
Distinct factor choices do not guarantee distinct product identities. Deterministic
enumeration lists pairs in identity order, so the first pair is the smallest
retained root with itself.

Qualified complete examples include rank-four double-semion and rank-six
semion times Ising, including full verification and exact identity. Nested
product labels remain injective. This is not qualification of arbitrary ranks.

The selected rank-16 pointed product has also reached a retained identity,
after exact kernel optimizations; the earlier short-budget run was unresolved
(see `docs/reports/dsh-phase-exit-2026-09-07.md`, section 4). Do not infer a
uniform rank limit or reuse its timing as an ETA. A `validate` result with `verification_proved: true`,
`stage_reached: identity`, and outcome `unresolved` means the exact verifier
proved the product and the identity stage stopped under its declared wall
budget; report it exactly that way. It is neither a rejection nor a retained
root.

Call validate directly after propose; it owns complete construction as well as
verification, identity and retention. The redundant unverified materialize
verb is retired. A returned complete_verification_root names independently
reopenable whole verification evidence, even if identity later fails; it is
not a retained category identity, automatic resume or a database update.
