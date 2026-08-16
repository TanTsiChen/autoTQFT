# Sealed-Artifact Benchmark Comparator

## Object separation

The benchmark layer distinguishes:

1. candidate topology, which is interpretive context;
2. a benchmark profile, which defines test inputs and purpose;
3. a sealed oracle, which defines downstream expected values, tolerances, and
   equivalences; and
4. this generic comparator contract.

## Load policy

The comparator accepts a transactionally written, mechanically validated, and
content-hashed raw artifact. It records that raw hash before loading an
explicitly selected oracle whose `load_policy` is `post_seal_only`. Solver and
optimizer processes receive neither oracle bytes nor expected fields.

## Comparison

Evaluate exactly the transformations allowed by the oracle: independent row
or column permutations, unit-modulus phase gauges, conjugation, transpose, or
other explicitly named equivalences. Report every selected transformation,
raw and reference order, scalar metrics, invariant errors, oracle hash, and raw
artifact hash in a separate `benchmark-report-v1`.

Never rescale amplitudes unless the oracle explicitly defines a scientifically
valid normalization equivalence. Never symmetrize, unitarize, project, replace,
or rewrite the raw matrix. An expected ground-space dimension or energy is a
post-seal check and never a state-selection or search-termination condition.

## Failure semantics

A mismatch is `OUTPUT_INVALID` for the selected benchmark objective. Missing
comparison capability, an unsafe denominator, or unresolved allowed branch is
`UNRESOLVED`. Neither status is proof that a phase is absent, and neither
authorizes automatic Hamiltonian or optimizer changes.
