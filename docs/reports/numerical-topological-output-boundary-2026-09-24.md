# Numerical topological-output boundary review

The numerical development target is accurate solution of a supplied
Hamiltonian and accurate applicable observables, followed by reliable
interpretation. A favorable comparison with an expected TQFT is not a
correctness test. Hu's models and qualified Hu/Xiao experience supply
benchmarks and reusable methods; model-specific parameter schedules or target
answers do not supply a general research policy.

This review keeps scientific correctness and accuracy first, then efficiency
and justified choices of geometry, size, ED state count, DMRG bond/truncation
parameters, sweeps and stopping. Parameter changes should address observed
uncertainty in the actual quantity. A state or native convergence flag alone
does not qualify all subsequent measurements. No new solver or fixed schedule
is introduced.

## Existing ownership and open design

The present route is:

```text
ED/DMRG study -> original measurements, precision and physical analysis
                                      |
one verified category -> physical interpretation -> target comparison
                                                     |
                                        original evidence + assessment
                                                     |
                                             lattice proposer
```

`numerical_program` owns experiments and measurements. `study_handoff` retains
and transports their evidence. `tqft_interpretation` derives predictions from a
specified category under additional physical premises. `comparison_program`
compares those predictions and observations conditionally. The lattice
proposer receives both the original numerical findings and the separate
assessment to decide further microscopic research. It does not inherit a
Boolean phase certificate.

A complete classification is unnecessary for comparing one verified candidate.
Numerical accuracy, the existence of a mathematically valid category, and a
Hamiltonian's physical realization of it remain different propositions.
S/T are not a complete invariant in general: [Mignard and
Schauenburg](https://arxiv.org/abs/1708.02796) give inequivalent modular
categories with identical modular data. Thus even exact agreement need not
identify a unique category; finite measurements also retain state, operation
and size uncertainty. Failure to find a match in an incomplete catalogue does
not prove that no compatible category exists.

For a target-free numerical finding, available consistency diagnostics may
motivate a specific mathematical question. A numerical matrix close to unitary
or to integer Verlinde coefficients is not itself a category-existence proof.
[Wen, section IV](https://arxiv.org/abs/1506.05768) explicitly separates the
listed necessary modular-data conditions from a sufficiency claim. This is
distinct from the nonuniqueness of categories sharing the same modular data.
The precise handoff for requesting a new category-side witness or physical
structure remains open for coordinated design. This review adds no general
classification service, validity Boolean, reverse-routing mechanism or new
extraction obligation.

## Actual public-interface probe

The fixed source is `40b45fc9` plus the retained numerical increment in
`WORK/numerical-release-qualification-a3j9m_wn`. The probe reuses the original
Hu-family honeycomb MPS measurements, a completed complex-S refinement
comparison, the original proposal, and one actual retained verified category.
It performs no new solve, raw-state load, measurement recomputation or category
classification. This is a developer integration control, not an autonomous
scientific interpretation.

Five public modular comparisons cover absent correspondence and both label
orders with forward/inverse twist hypotheses. They preserve every vacuum
branch, complete complex measured matrices, original leakage and unresolved
physical status. A comparison changes neither the observation nor its
precision. The separately retained S comparison still fails its stated
`1e-4` refinement goal, retains `thermodynamic_S: null`, and represents one
geometry rather than fabricated size scaling.

The public comparison writer and reader accept all five outputs. The public
proposer-feedback task contains the original measurement, the same S
refinement evidence and every comparison byte for byte. All 51 protected
source files remain unchanged. The successful probe takes 1.957 seconds.
Its scripted assessment deliberately makes no autonomous-decision claim.

The first probe used the wrong developer-side `Worker` constructor argument
and failed before comparison. The corrected attempt uses the existing
`comparison_task` interface; no production API or policy changed. The original
failure log remains in the work evidence.

## Evidence and remaining qualification

`WORK/numerical-topology-output-review-k5gz9l7y` retains the driver, failed and
successful logs, result and public comparison/feedback records. Original
scientific states and the category remain at their existing locations.
Source and environment are reused. Three byte-verified duplicate input-staging
directories (73,737,383 bytes) are removed after their consumers finish. All
five comparisons and the retained feedback inputs reopen after cleanup.
This control establishes that the existing
route preserves the necessary distinctions through actual public readers;
general-agent interpretation and consequential decisions still need the
ongoing complete studies. Those studies must be assessed for accurate useful
extraction and justified uncertainty, rather than theoretical agreement.
