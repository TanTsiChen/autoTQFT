# Local-space ED qualification

This numerical increment extends the
[adaptive reliability cycle](adaptive-ed-reliability-loop-2026-09-10.md)
through the existing physical compiler to non-qubit local representations and
graded fermion models. It repairs two premature-closure behaviors exposed by
those controls. The underlying finite Hilbert space, requested accuracy and
physical terms are preserved. The work key is
`numerical-local-domains-rz38qhrl`.

## Complete local controls

The additional generator is claim-scoped development code. Its exact physical
documents use the public `lattice-model@v2` boundary. An independent reference
applies spin ladder, clock and Fock occupation rules directly to every basis
state, including reversed factor orders, instead of calling the lattice
interpreter or matrix-free compiler. Complete diagonalization supplies the
spectral/subspace oracle. No oracle vector, gap or multiplicity enters an
ordinary solve; only explicitly named faulty-native controls receive
deliberately wrong oracle-derived outputs.

| Family | Tested site counts | Complete dimensions |
| --- | --- | --- |
| Spin-1 exchange and single-ion anisotropy | 4, 5, 6 | 81, 243, 729 |
| Chiral three-state clock | 4, 5, 6 | 81, 243, 729 |
| Mixed two/three-state factors | 5, 6, 7 | 72, 216, 432 |
| Complex fermion hopping | 6, 8, 9 | 64, 256, 512 |
| Fermion pairing and density interactions | 6, 8, 9 | 64, 256, 512 |
| Interleaved fermion/three-state factors | 5, 6, 7 | 72, 216, 432 |

Every family includes four parameter regimes. Controls include exact
multiplets, weakly split low-energy bands, complex couplings, free local modes,
nonuniform interactions and both reference orders. Both many-body fermion
parities remain present. The generator's declared dimension allocation is
64 through 2048; the table gives the dimensions actually tested, not every
permitted dimension or every representation.

Exact tests check spin commutators and Casimir, the clock relation and
unitarity, CAR, adjoints and grading. A second global CAR check includes an
intervening three-state factor. Removing Fock signs or replacing the spin
matrix with an incorrectly normalized matrix fails the independent action
comparison. Thus solver agreement is accompanied by representation and
operator-action checks.

## Counterexamples and repairs

The first 336-case campaign retained three useful-recovery failures on two
weak-anisotropy spin-1 matrices. It found no incorrect accepted spectrum or
subspace. In each failed case the 16 returned states already contained an
11-state low-energy band. The coverage assessment stopped at a smaller
prefix, leaving the complete band unsupported.

The first repair continued expansion when spectral support existed but no
candidate met the declared subspace precision. This fixed two failures, but
the repeated 336-case campaign retained one: sufficiently accurate smaller
prefixes still allowed early closure. That failed intermediate remains
preserved and was not eligible for fresh validation.

The completed change has two parts:

1. An energy-checked window with no sufficiently accurate subspace uses
   remaining window allocation. A refused growth retains the operational
   attempt and the original pre-precision spectral claims.
2. A fixed full-frame polynomial complement can be reassessed at larger
   returned boundaries. The operator, deflated frame, filter and random draw
   remain identical. The same Gaussian projection event supports every
   degree and threshold simultaneously; the boundary residual allowance is
   recomputed. Expansion/inclusion, independent starts and exterior states
   must also support the larger prefix. This changes neither the accuracy
   requirement nor the floating-point assurance level and grants no new
   independence credit.

Random-probe norm estimation is described in
[Halko, Martinsson and Tropp, Section 4.3](https://arxiv.org/pdf/0909.4061).
The simultaneous threshold reuse here follows from fixing the same extremal
eigenvector and Gaussian projection event; it is our inference for this
unchanged deflated operator, not an application of that paper's bound to an
adaptively changed operator or a certified floating-point result.

The second change recovers both 11-state bands in the original 16-state solves.
It requires no gap-ratio threshold, expected degeneracy or additional native
solve. Exact degeneracies need special care: equal energies and residuals
must bind the end of the whole multiplet, not an interior index. A dedicated
zero-residual control checks this and rejects missing start/expansion evidence.

The archive records `reassess_supported_returned_boundaries`; old assessments
without this marker retain their original policy. The reader replays the
threshold reassessment against the retained original probe. Removing the
original probe, changing the threshold or deleting the new policy marker is
rejected when it would change the claimed scope. A new-policy archive also
passes actual write/reopen with eigensolves disabled and unchanged bytes.

## Qualification and cost

Exploration uses seeds 400 through 407 at the first two sizes in each row.
Its three ordinary/omission/biased-frame cohorts contain 288 checks; 48 more
request physical counting, whose applicability remains independently checked.
Unsupported local representations acquire no count certificate.

The final 336-case regression and all same-input comparisons pass. Only then
does its frozen executor run seeds 500 through 503, including the third,
larger size in each row. All 288 fresh checks pass. The combined 624 checks
cover 168 distinct matrices and contain 278 nonempty useful-recovery
requirements. Every case and every predecessor failure is retained. The
complete final local job takes 489.262 seconds and peaks at 300,990,464 bytes
RSS under one thread and a 2 GiB execution allocation.

The retained 1,548-case Pauli/synthetic plan also passes on the final numerical
source, taking 696.966 seconds and peaking at 575,340,544 bytes RSS. Together
the final campaigns cover 2,172 checks across 1,116 distinct matrices and
18 structural families, with 1,097 nonempty useful-recovery requirements.

The original 3×3 configurations retain identical input bindings and commands:

| Configuration | Previous numerical seconds | Current numerical seconds | Hamiltonian action calls |
| --- | --- | --- | --- |
| Main | 239.154 | 237.683 | 91 in both |
| Strict repeat | 646.094 | 666.981 | 154 in both |

Both return 32 states and preserve the 18-state counted subspace. Their
`states.npz` bytes are identical to the respective preceding archives, and
the subspace leakage estimates remain `2.7041e-6` and `8.9944e-6` under the
unchanged `1e-5` requirement. The full solve/assess job takes 908.547 seconds,
peaking at 7,650,721,792 bytes RSS. These are observed concurrent-host elapsed
measurements; the unchanged action counts and state bytes establish that this
increment adds no Hamiltonian applications to these two physical paths.

All 41 earlier archives reopen under the current reader with solve, count,
reference and probe entry points disabled. This audit takes 12.962 seconds,
peaking at 1,706,246,144 bytes RSS. Their original files and policies remain
unchanged, including earlier unresolved attempts.

There are 148 passing affected tests and 144 passing tests in an isolated
receiving copy. The current numerical source passes ordinary G0/G1 in
302.20 seconds, peaking at 3,032,367,104 bytes RSS with zero swaps. The first
gate retained a lexical privacy-scan false positive on an adjacent matrix
product expression; adding whitespace leaves the test AST unchanged and the
successor gate passes. The 41 old archives and both fresh 3×3 archives also
pass scalar metadata validation with NumPy and SciPy imports forbidden.
All nine numerical execution jobs, including both failed exploratory jobs,
are collected and released. Completed predecessor outputs remain unchanged.

## Representation construction and remaining scope

The [representation boundary](../design/first-round-numerical-protocol.md#local-algebra-and-representation-choice)
records a possible future constructor: algebraic relations plus a declared
representation, adjoints, positive inner product and grading can produce
the existing local-space payload accompanied by verification evidence.
Relations alone do not determine dimension or multiplicity. For example,
spin representations additionally have a spin/Casimir label; see
[Tong's representation discussion](https://www.damtp.cam.ac.uk/user/tong/sm/standardmodel.pdf).
An infinite algebra needs a separately declared finite approximation and convergence
obligation; a finite matrix pair cannot satisfy the untruncated CCR exactly.
The general constructor remains deferred. This increment supplies concrete
checked representations and numerical consumer tests.

These finite campaigns do not establish a universal missed-state probability,
certified floating-point index coverage, physical ground-state degeneracy or
a thermodynamic gap. The random size cohorts are not a matched physical
finite-size series. Continue with local-basis covariance, multicomponent
fermions and independently justified approximation studies, retaining this
corpus as regression evidence. Future fresh validation starts at seed 600.

The numerical-methods worktree remains separate from the receiving full-chain
owner. The eight-file incremental source and evidence are prepared under the
work key's `handoff/`; the preceding ten-file reliability delivery is its
prerequisite. Both apply sequentially to receiving `9dc4d73b`, as tested in an
isolated copy preserving its extra consumer tests. During closure, receiving
`57663add` integrated the preceding reliability delivery. Applying only this
increment to its `7684c233` successor in a second isolated copy produces
identical bytes for all 1,171 files under `prototype/` and `scripts/` compared
with the receiving copy that passed the 144 tests. No shared physical contract,
full-chain entry point or existing receiving worktree is rewritten by this work.
