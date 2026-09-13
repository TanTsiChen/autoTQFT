# Matched-size ED qualification and F cost audit

This dated report records the numerical-methods increment on
`research/numerical-scaling`, developed from accepted `7684c233` with the
[local-space delivery](local-space-ed-qualification-2026-09-10.md).
The full-chain owner has since received that prerequisite at `52582ffa` and
closed its qualification at `d84298ae`. This increment is applied separately
to an isolated copy of that receiving source; the active full-chain worktree
is preserved. The source patch SHA-256 is
`6d2077720a6ce8d543c4199ae9dddb192867e3dd6dd08b966535ad316e4101f3`.

The selected proposition is reliable conditional gap assessment across a
specified finite size family, with useful adaptive recovery and complete
negative-control accounting. It is not a universal missed-state probability,
a physical GSD selection, or a thermodynamic result for the retained F model.
The current order of subsequent work belongs to the [roadmap](../ROADMAP.md).

## Numerical method and assumptions

The new live `finite_size` owner consumes reopened per-prefix gap evidence.
Its caller declares the comparable geometry, length coordinate, inverse-power
corrections and a remainder bound. For each retained constant `q`, it bounds
`a0` in `gap_q(L) = a0 + sum a_p/L^p + r(L)`, with `a0 >= 0` and
`|r(L)| <= B/L^s`. The current method admits at most two fitted correction
powers and requires more observations than coefficients, with four observations
by default. It enumerates every potential vertex of the bounded coefficient
polytope using rational arithmetic. The explicit total vertex allocation
refuses an incomplete enumeration instead of accepting a sampled subset.

Every requested model and range remains visible, including the full range,
excluded small sizes, failed fits and missing spectral coverage. A positive
conditional result requires all requested fits and ranges to pass. The envelope
covers their compatible limit intervals. Retained floating spectral estimates
keep their original assurance: exact fitting arithmetic does not certify them.
One-sided terminal gap evidence is retained as unavailable for this two-sided
fitter. A compatible zero limit does not establish gaplessness.

Finite data cannot establish an asymptotic model or its remainder. In particular,
a finite positive plateau permits both positive and closing unobserved tails.
`selected_q` and `bulk_gap` therefore remain null. Fixed-q series do not track a
size-dependent manifold automatically, and no gap ratio selects a physical GSD.
The shared consumer still owns physical geometry selection and study invocation.
Its dense size-series route does not yet carry unified `gap_assessment` records;
such points remain unresolved pending a qualified receiving adapter.

The design follows the need to examine systematic corrections and fit-range
sensitivity discussed in Sandvik's
[Computational Studies of Quantum Spin Systems](https://arxiv.org/pdf/1101.3281v1),
particularly the finite-size extrapolation discussion around pp. 40--41.
[Finite-size scaling and boundary effects in two-dimensional valence-bond-solids](https://arxiv.org/pdf/1202.3118v2)
gives a concrete warning about misleading small-system and geometry trends
in its abstract. These versioned sources were inspected on 2026-09-10.
These sources motivate the checks; the present finite controls are not a
reproduction of those two-dimensional studies. The exact interval algorithm
and its selected scope are specified in the
[numerical protocol](../design/first-round-numerical-protocol.md#conditional-extrapolation-across-comparable-sizes).

## Complete matched-size campaign

The claim-scoped `ed_size_controls` and `ed_size_qualification` keep one set
of couplings fixed across 6, 7, 8, 9 and 10 sites, with complete tensor-space
dimensions 64 through 1024. Seeds vary the physical parameters, real/complex
local basis or hopping phase, and reference ordering. No global particle-number
or parity sector is selected. Each fixture encodes its finite graph inside
one explicit cell; the declared site count supplies the scaling coordinate,
not the unit-cell shape. This does not qualify automatic geometric inference.
Ordinary solves receive only the physical
`lattice-model@v2` input and declared numerical options.

| Family | Adversarial feature |
| --- | --- |
| Uniform critical fermion chain | Lowest gap closes as the chain grows |
| Uniform massive fermion chain | Same finite-size correction with a positive limiting gap |
| Dimerized fermion chain | Boundary modes and parity-dependent low-energy bands |
| Ferromagnetic Ising ring | Exact ground-state degeneracy |
| Antiferromagnetic Ising ring | Frustration and growing ground-space dimension on odd lengths |
| Transverse-field Ising ring | Small tunneling splitting inside a larger usable band |

The independent full occupation-action oracle is compared with every compiled
Hamiltonian. Free-fermion spectra also agree with sums over all occupations of
the one-particle spectrum; classical Ising spectra have an independent diagonal
construction before basis transport. Every accepted energy, subspace, splitting
and gap claim is checked against the complete floating oracle. Required useful
recovery prevents blanket unresolved output from passing qualification.

Each physical input is tested normally and with two explicit faulty native
frames: omitted lowest state and biased boundary vectors. Fault injection is
a negative control, not an ordinary solver input. Recovered valid evidence may
pass; incorrect accepted evidence fails regardless of the intended fault.

| Final cohort | Checks | Unique physical matrices | Outcome |
| --- | ---: | ---: | --- |
| Same-input repeat, seeds 600--603 | 360 | 120 | Passed |
| Fresh validation, seeds 700--703 | 360 | 120 | Passed |
| Combined final source | 720 | 240 | Passed, no matrix overlap between cohorts |

The 720 checks include 240 ordinary, 240 omitted-lowest and 240 biased-frame
executions. All 232 required recovery cases pass. The eight ordinary odd
antiferromagnet cases at seven sites have a 14-dimensional ground space but an
explicit 12-state maximum window; they retain no accepted subspace. Their
false-acceptance checks remain active. At nine sites the 18-state band fits
inside the 32-state allocation and is recovered. Neither test supplies its
known band dimension to the solver.

For uniform open fermion chains, the independent q=1 law is
`m + 2t(1 - cos(pi/(L+1)))`. Its limiting gap is `m`, and the quadratic Taylor
remainder is bounded by `9t/(L+1)^4`. Qualification checks both `[2]` and `[1,2]`
inverse-power models, using all five sizes and then the largest four. The
ordinary critical and massive sequences give the required conditional zero-
compatible and positive results respectively. Every compatible interval,
including those from fault controls, contains the independently known limit.
All other q series remain retained without assigning them this q=1 model.
The other four physical families retain raw size evidence without an asserted
asymptotic law.

For example, validation seed 700 gives a critical envelope approximately
`[0, 0.06495]`. Its massive sibling has `m = 45537/65536` and an envelope
approximately `[0.62873, 0.75699]`. These deliberately broad intervals reflect
model/range uncertainty; they are not floating confidence intervals or physical
phase verdicts. Future validation starts from unused seeds at 800 or later;
600--603 and 700--703 are consumed qualification evidence.

## Execution, independent checks and retained failures

The first exploration executes the same complete 360-case denominator. A frozen
final source then repeats those inputs, compares all inputs/options/recovery
requirements and automatically starts disjoint validation. There are no changed
or unmatched same-input cases, no regressions and no continuing failures.
The observed median solve-cost ratio is 1.004; this is not a normalized hardware
speedup measurement. The adaptive solver itself is unchanged from the received
local-space repair; the driver only adds the physical-input qualification route.

| Retained execution | Request SHA-256 | Elapsed | Sampled peak RSS |
| --- | --- | ---: | ---: |
| Exploration | `a919c3781efed359267f82a006f393f1ab1aed0d01c8ec8ca0cdf4f4e58af86a` | 132.30 s | 519,536,640 B |
| Same-case repeat, comparison and fresh validation | `9f36a46a253eb916aa0e707445321e8072cb6a36367a23db2d3318edbbcd02a4` | 270.57 s | 523,927,552 B |
| Symbolic F cost audit | `f4e38de00e473533b4d874691131e423edda703279c8586693af0f13ea24de7d` | 0.75 s | 129,695,744 B |

All three jobs use qualified C execution with frozen source, fresh external
outputs, actual compute and passive progress windows. Representative execution
and fake-failure paths were checked before launch. Completed jobs are collected
and released; all case records, summaries, plans, scaling reports, runtime and
source bindings remain retained. Setup controls are not counted among the 720.

The 111 affected tests and 118 tests on the isolated receiving source pass.
The new fitter/family tests account for 18 of the affected tests. Thirty-two
independent SciPy linear programs check the rational fitter's extrema. Other
controls cover exact and closing laws, necessary Taylor remainders, incompatible
models, insufficient observations, rejected vertex allocations, uncertainty,
all-q preservation, existing public size-comparison semantics and unchanged
input records. The cost audit has 36 additional independent small full-matrix
versus complete-block spectrum controls.

Two failed test constructions are retained. An initial nearest-neighbor hopping
control could not distinguish missing fermionic grading; the corrected test
adds a nonadjacent hop and detects the missing Fock string. A new interface test
initially assumed that dense series already supplied unified gap records. The
corrected controls test the supported matrix-free route and explicitly retain
dense input as unresolved. Neither change alters the scientific campaigns,
physical inputs, recovery requirements or solver policy.

The low-energy solver, matrix compiler, complement probe, count/reference
kernels, numerical archive reader and first-round consumer match their received
prerequisite bytes. The preceding 2,172-case local-space qualification and
retained physical 3-by-3 evidence remain historical evidence on those unchanged
kernels; this increment does not rerun or remint them.

The isolated receiving G0/G1 gate passes in 257.15 s with a measured maximum
RSS of 2,900,115,456 B and zero swaps. All 1,176 prototype/scripts files match
between development, receiving and frozen gate sources. Documentation additions
after that run are checked separately; no scientific source changes follow it.
The conditional fitter also executes and serializes its result without site
packages, NumPy, SciPy or any iterative solver import. The receiving launch's
two absent test-module selectors are retained as setup errors; the corrected
complete 118-test invocation passes.

## Complete-path F feasibility

The cost audit expands the unchanged retained square F Hamiltonian symbolically
at the five requested shapes. Exact local products and independent GF(2) rank
checks account for the full Pauli algebra. No global matrix, state vector or
physical eigensolve is allocated. These shapes are a feasibility selection,
not a declared comparable scaling family.

| Shape | Full dimension | Complete physical Pauli blocks | Small-term reference blocks | Stored reference eigenbases and energies |
| --- | ---: | ---: | ---: | ---: |
| 2-by-4 | 65,536 | 4 × 16,384 | 512 × 128 | 134,742,016 B |
| 3-by-3 | 262,144 | 8 × 32,768 | 1,024 × 256 | 1,075,838,976 B |
| 3-by-4 / 4-by-3 | 16,777,216 | 2 × 8,388,608 | 8,192 × 2,048 | 549,890,031,616 B |
| 4-by-4 | 4,294,967,296 | 16 × 268,435,456 | 131,072 × 32,768 | 2,251,834,173,423,616 B |

The reference removes only the coefficient-`1/262144` fields from its own
acceleration/count model; all fields stay in the physical Hamiltonian. Complete
perturbation norm bounds are `1/16384`, `9/131072`, `3/32768` and `1/8192`
respectively. Further removal of the coefficient-`1/4` terms fails the current
small-perturbation selection rule. Complete reference irreducible-representation
multiplicity is one in these cases, so identical-copy reuse does not explain
away the storage. The Pauli decomposition does not rule out other mathematical
reductions or non-Pauli symmetries.

At 3-by-4/4-by-3, the existing 8/16/32-state full-vector planning proxies are
about 161/321/641 GiB before reference storage. They are conservative planning
estimates, not measured peaks. Simply increasing the reference block/sector
caps would add about 512 GiB of retained reference eigenbases. Streaming
reference calculations could reduce that component, but would not remove the
physical working-vector cost. At 4-by-4, one complex128 full vector alone is
64 GiB. No larger physical solve is claimed feasible by this audit.

A subsequent method must qualify both complete reference accounting with lower
storage and the full physical solve's working memory/time. Every pruned sector
needs a valid exclusion bound, and every physical term remains present.
Feasibility and comparable geometry selection precede a fresh blind F study;
only that study and its uncertainty can support target-aware comparison.
