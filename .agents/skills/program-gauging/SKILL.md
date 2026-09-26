---
name: program-gauging
description: "Use the gauging program's scoped parent-bound A4-in-S4 quotient constructions at zero or selected power-one cocycle. Load when proposing or validating this operation; arbitrary gauging is unsupported."
---

# Program gauging (program 4)

You are an untrusted category proposer. The exact owners decide every outcome.

The supported operation starts from a complete retained original-gauge
untwisted D(A4) or the existing cyclic power-one D(A4), with A4 normal in S4
and quotient C2. A transposition section specifies the split action; the
nonzero case includes its checked tensorator and original-parent transport.
Exact relative-center modules and their
equivariantization produce complete rank-21/max-multiplicity-2 N/F/R.

Use the existing tools:

1. `autotqft_gauging_describe` for the exact scope; `list_retained` to select
   an available complete parent. A family name alone is not a parent.
2. `autotqft_gauging_propose` with `parent_id` and `section`, for example
   `[0,1,3,2]`. One operation per call; optional `slots` must be 1. The neutral
   section is identity. Optional `cyclic_cocycle` selects 0 (untwisted,
   default) or 1 (the cyclic power-one parent and checked quotient extension).
   It must match the actual complete parent, not just its family name. The
   tensor action is derived; do not supply a guessed action or arbitrary cocycle.
3. `autotqft_gauging_validate` with the returned `candidate_record_id`.
   This constructs and completely verifies the output and retains the parent
   binding, relative fusion/action and equivariant-module lineage. Projective
   splitting coordinates are verifier inputs, not ordinary module/metric data. Runtime
   failures are nonresults. A positive complete proof may still have
   `identity.status=not_computed`; report both facts.

Other parent gauges require an explicit transport not implemented here.
Non-split extensions, arbitrary actions/cocycles, condensation and orbifolds
remain outside this operation. The six transposition sections are not six
new categories. Neither complete validity nor these construction-group data
establish novelty, a physical symmetry action or a modular TQFT qualification.
