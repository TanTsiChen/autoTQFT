---
name: program-gauging
description: "Use the gauging program's scoped parent-bound untwisted A4-in-S4 quotient construction. Load when proposing or validating this operation; arbitrary gauging is unsupported."
---

# Program gauging (program 4)

You are an untrusted proposer. The exact owners decide every outcome.

The supported operation starts from a complete retained original-gauge
untwisted D(A4), with A4 normal in S4 and quotient C2. A transposition section
specifies the split action. Exact relative-center modules and their
equivariantization produce complete rank-21/max-multiplicity-2 N/F/R.

Use the existing tools:

1. `autotqft_gauging_describe` for the exact scope; `list_retained` to select
   an available complete parent. A family name alone is not a parent.
2. `autotqft_gauging_propose` with `parent_id` and `section`, for example
   `[0,1,3,2]`. One operation per call; optional `slots` must be 1. The neutral
   section is identity and the action is derived by conjugation. Do not supply
   a separate guessed action, cocycle or external data.
3. `autotqft_gauging_validate` with the returned `candidate_record_id`.
   This constructs and completely verifies the output and retains the parent
   binding, relative fusion/action and equivariant-module lineage. Runtime
   failures are nonresults. A positive complete proof may still have
   `identity.status=not_computed`; report both facts.

Other parent gauges require an explicit transport not implemented here.
Non-split extensions, arbitrary actions/cocycles, condensation and orbifolds
remain outside this operation. The six transposition sections are not six
new categories. Neither complete validity nor these construction-group data
establish novelty, a physical symmetry action or a modular TQFT qualification.
