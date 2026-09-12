# General ED actions and region diagnostics, 2026-09-12

This increment builds on public-sector ED `64b9b4f0`. It improves a generic
operator action and extends existing physical measurements. Standard full CSR
is separately evaluated as the next representation option; this report does
not claim it is already a public numerical method or that release is complete.

## Action work and complete-task comparison

Generic diagonal tensor terms now share one row-weight accumulation and one
state-block multiplication per chunk. All terms and physical coordinates remain
present, in double precision. The implementation stores local descriptors,
without allocating a full diagonal. Existing Pauli groups and row/column
parallelism retain their ordinary roles. This applies to supplied finite local
spaces without construction names or target information.

Work key `numerical-ed-release-_jba1xca` retains a clean `64b9b4f0` baseline,
the action candidate's complete source manifest, exact inputs, all native
attempts, archives, comparisons and operational failures. The 104-case
same-input comparison preserves all previously correct supported subspaces,
required recoveries and passing whole requests. Both versions pass 68/72
ordinary strict whole-request comparisons; 32 deliberate fault cases retain
their required detection behavior. The new 96000/96001 seed cohort is also
run on both versions: no regression is observed, but both pass only 63/72
strict ordinary whole requests. Large-bandwidth failed returns, large-origin
reference defects and fine Ising/qutrit direction disagreements remain visible.
Matching these counts does not close them. Every supported-claim/recovery
assessment passes in all four 104-case runs.

The interacting 3x3 qutrit input previously studied through the numerical agent
is then run with identical physical input, native allocations, state accuracy
and final measurements. It has dimension 19,683. Each job receives 2 GiB and
an explicit four- or eight-thread setting. Each returns 18 states; comparison
uses the retained independent QuSpin partial reference, including cluster
subspaces, entropy and the local projected-operator spectrum.

| Action representation | LOBPCG, 4 threads | LOBPCG, 8 threads | PRIMME, 4 threads | PRIMME, 8 threads |
| --- | ---: | ---: | ---: | ---: |
| Previous tensor action | 69.89 s | 68.88 s | 110.72 s | 105.08 s |
| Grouped diagonal action | 42.10 s | 41.58 s | 64.69 s | 61.00 s |
| Exploratory standard CSR | 15.33 s | 15.29 s | 14.09 s | 14.11 s |

These times include ED, archive writing and the same final physical
measurements. All 12 outcomes pass: maximum energy error 1.05e-12, cluster
subspace error 5.95e-9 and entropy error 9.09e-14. Grouping reduces action groups
from 90 to 37. The CSR matrix has 373,965 nonzero entries. CSR costs include
compilation and assembly; its larger retained storage fits the same allocation.
The source-bound CSR experiment substitutes the action, not an eigensolver,
physical sector, truncation or target-aware preconditioner.

Four and eight threads perform similarly here. Matrix-free LOBPCG reaches
four/five action workers; PRIMME's narrower blocks reach two. The standard CSR
action is the library operation, with the native solver's same thread settings.
These observations do not establish universal scaling, favor one backend for
every model, or justify a single-core restriction. The next decision is to
qualify sparse/tensor representation selection with conservative assembly and
resident-memory estimates across more than this input. The tensor improvement
remains relevant when a sparse representation does not fit.

## Complete local-region algebra

The existing `measure` tool adds `kind="local_regions"`. It forms every
transition density matrix of the requested span on each declared region,
including off-diagonal state transitions, and tests the parity-even Hermitian
local algebra. It returns a norm-one Hermitian witness, its scalar deviation,
and the induced Hilbert-Schmidt norm with an upper estimate over all norm-one
local operators. These are finite-frame floating estimates, not a phase test.

Controls show why this is needed. Two GHZ states have equal individual local
density matrices but a distinguishable joint span; the transition test detects
it. A four-qubit distance-two code hides every single-site operator but exposes
two-site logical operators. Random frame rotations preserve the induced norm,
and the retained witness agrees with an independently embedded operator.
Fermion controls exclude parity-odd local probes and compare full/compressed
noncontiguous coordinates. Public sector measurements and frozen reopening
retain these diagnostics and their original spectral evidence.

The 101-test action, measurement, public-tool and topological-kernel regression
run passes. Earlier focused tests, cohort results and failed experiment-driver
launches remain retained separately. None of this completes global sector
ordering, fine-direction precision, physical transport/T qualification,
interacting geometry/perturbation studies or actual general blind-agent research.
