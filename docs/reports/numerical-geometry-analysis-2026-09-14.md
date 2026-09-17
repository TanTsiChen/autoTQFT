# ED shape comparisons and a fixed-width scientific continuation

This increment continues ED scientific interpretation using the existing
Hamiltonian, standard solvers, measurements and numerical research tools.
It separates equal-cell-count shape contrasts from size growth. New sizes
use the qualified implementation and parameterized resource estimate directly;
no same-size complete spectrum, reference-package comparison, performance
campaign or cost trial is required. Ordinary convergence, returned-state
precision and spectral assessment remain part of each result.

## Analysis implementation

`finite_size.geometry_comparison` now retains equal-cell-count families in
addition to oriented uniform-growth and fixed-width families.
`manifold_changes` reports every distinct pair of shapes in each such family
as a `shape_contrast`. Ordering defines the sign of a finite difference, not
a growth direction. Splitting and exterior gaps keep their original intervals,
competing prefixes and unsupported or uncomputed endpoints.

The existing `compare_sizes` tool and frozen-study reader consume this output.
No new research manager, tool, solver, implicit extrapolation or physical GSD
selector is introduced. Equal cell count does not establish compatible filling,
Hamiltonian symmetry, boundary physics or a two-dimensional bulk limit.

## Retained honeycomb evidence

The same spinless-fermion Hamiltonian is compared at one particle per six local
factors on periodic honeycomb geometries. Original states and scientific
statuses remain unchanged. New analysis loads the producer-bound frames;
it performs no Hamiltonian action, repeated ED solve or full reference comparison.
All returned prefixes remain in the scalar comparison. The q=3 measurements
below follow the existing finite-band question and do not select a physical GSD.
Energies use the input's unit t; density witnesses are dimensionless.

| Shape | Sector dimension | q=3 internal splitting | Returned exterior gap | Two-cell local witness |
| --- | ---: | ---: | ---: | ---: |
| 3x2 | 66 | 0.0337295061 | 0.0383163426 | 0.8431445440 |
| 3x3 | 816 | 0.0584798892 | 0.0246386564 | 0.1674948995 |
| 4x3 | 10,626 | 0.0180726013 | 0.0229307062 | 0.1300728684 |
| 5x3 | 142,506 | 0.0177337294 | 0.0308222712 | 0.1378557487 |
| 6x2 | 10,626 | 0.0015252633 | 0.0372948563 | 0.8402866928 |

The local witness is the measured operator norm of
`P O P - tr(P O P) P/q` for a selected unit-norm parity-even Hermitian operator.
It is a finite lower witness of distinguishability, not a topological
classifier or a proof of indistinguishability when small. Each shape uses
the same two cells at coordinates (0,0) and (0,1), with both local factors.
The geometry-owned chain map gives indices [0,1,8,9] at 4x3 and [0,1,12,13]
at 6x2. Reopening confirms the original measurements already used these
matched supports; no old measurement defect was found. Additional one-cell
and two-neighbor-factor observations retain q=2,3,4 and their source assurance.

At equal area, 6x2 has a smaller q=3 splitting and larger exterior gap than
4x3, while its local witness is substantially larger. The previously retained
two-cut MES overlap defects are 0.197156 at 4x3 and 0.017108 at 6x2.
Thus narrower spectral bands and more orthogonal MES can coexist with stronger
local distinguishability. Pooling these shapes into a growth fit or accepting
topological order from either feature would discard relevant physical evidence.
These finite data also do not refute a bulk topological phase.

An additional retained-state measurement diagonalizes the three-dimensional
projected origin number operator using standard Hermitian `eigh`, then measures
densities throughout the corresponding extremal superpositions. At 6x2, the
origin-maximizing state has b0 densities approximately 0.243483, 0.046443,
0.210074 repeating every three cells along x, identically in both rows. Its
full-site density range is [0.046443,0.243483], versus [0.150133,0.184816]
at 4x3. Both states retain four particles. This resolves a local-density
modulation within the finite span; these variational superpositions need not
be energy eigenstates, and this observation alone establishes neither bulk
symmetry breaking nor topological order. No lattice-scale eigensolve is repeated.

## Fixed-width continuation

A normal 5x3, five-particle request extends the width-three series, with
sector dimension 142,506. The existing adaptive request starts at eight
states, permits sixteen, and uses two independent starts, 1e-10 pair tolerance
and 1e-7 subspace tolerance. Its complete-path memory estimate is
13.602511416 decimal GB; C allocates 16 GB and six library threads. All physical
arrays and calculations use double precision. There is no same-size reference
or cost pilot. The request completes in 2,613.343 seconds, with a sampled C
peak of 8.758 GB and process peak of 8.723 GB. Actual sampled CPU use peaks
at about 1.32 cores; the six-thread environment is an allocation ceiling,
not evidence of a six-core speedup for these sparse/native actions. No platform
tuning or matched performance comparison is performed.

The first two eight-state LOBPCG calls return two and three pairs; standard GD
recovery returns eight in each case. At sixteen states, the call initialized
with the retained eight states returns nine native candidates but fails the
physical frame checks; those candidates are rejected. The independent default
call returns no converged pair. Both GD recoveries return all sixteen pairs
and pass the physical checks. These are partial requested returns and one
rejected frame, not a demonstrated wrong lowest-k spectrum. Failed attempts
remain in the archive. No new solver, lower precision or looser tolerance is
introduced in response to this run.

The final frame has maximum absolute residual 9.99e-11 and orthonormality
Frobenius error 4.18e-14. For q=3, independent-start subspace leakage is
6.57e-10 and expansion leakage is 6.46e-10; both comparisons also agree on
two exterior energies. The initial window's incomplete stability status
included absent expansion evidence and did not establish a disagreement
between its two independent starts.

The full-window complementary search remains unresolved at degree 800.
The existing policy reuses its retained observations to support q=1 and q=3
at narrower boundaries. Overall status stays `partially_stable`; complete
lowest-sixteen coverage is not asserted. q=3 has a conservative gap interval
estimate [0.0044701088,0.0308222727] and a covered-gap subspace leakage estimate
3.91e-8, below the requested 1e-7. Other boundaries retain their unresolved
coverage or state precision. This is empirical finite-sector evidence, not
a certified indexed count or topological GSD.

For 4x3 to 5x3 the raw exterior gap rises, but its retained intervals overlap;
the comparison therefore leaves that change unresolved. The internal splitting
decreases only slightly, while the measured two-cell local witness grows from
0.130073 to 0.137856. The origin-maximizing three-state superposition has site
densities between 0.147344 and 0.193444 and retains five particles. These finite
observations do not establish improving local indistinguishability with growth.

Two-cut q=3 Renyi-2 MES measurements then reuse the saved frame. Each cut runs
64 searches, retaining repeated minima and every resulting basis combination.
The measurement takes 1.208 seconds; the C job completes in 1.983 seconds
with a 0.295 GB sampled peak. One cut's basis has Gram error 0.554167, while
the other is orthonormal within 5.57e-11. Their raw overlap has unitarity defect
0.554167. The first basis's local coefficient-error estimate is 4.42e-11;
its large finite nonorthogonality is not explained by that local optimization
error estimate. Repeated searches do not prove global MES completeness.
The output preserves this behavior without orthogonalizing the minima or
claiming a unique S or T matrix.

C's forty-minute planning cue triggers an actual progress review. The run
continues because the native iterations are progressing and memory remains
within its estimate. Both submitted jobs have terminal collections; no compute
job remains active.

The width-three sequence fixes the shortest periodic length at 3 sqrt(3) in
the model's length unit. Increasing its long direction does not make it an
all-direction two-dimensional thermodynamic sequence. Comparisons across
particle numbers also retain the explicit fixed-filling sector assumption;
other number sectors are not solved by these requests.

## Validation and development boundary

The changed analysis and affected public/retained-study consumers pass 155
tests. They include skew physical geometry, all pairwise shape contrasts,
overlapping and unsupported intervals, missing sizes, competing q, immutable
source results, and the existing comparison/freeze path with solving and fitting
disabled. These small controls qualify the changed semantics; they do not
create admission tests for every new dimension.

The ordinary frozen G0/G1 gate passes in 283.688 seconds, with a 2.705 GB peak
child RSS and four allocated library threads. The source is frozen from
`5b3a5bc60bbc5f0b3acef357765704afbe0530c9` plus the recorded worktree patch.
Evidence is retained under work key `numerical-shape-analysis-s5l9pthx`, including
the source manifest, test results, C observations, both terminal collections,
retained-state analysis, physical density patterns and MES data. Original
retained files continue matching their 84 collected output bindings. Current
Python source matches the tested snapshot. The increment's self-review keeps
the executable change within the existing finite-size analysis owner and leaves
the qualified solver, physical contract and source states unchanged.

ED scientific interpretation remains active work. Conditional modular generator
interpretation, suitable two-direction size evidence, and physically applicable
TEE remain separate obligations. DMRG receiving does not displace these ED
priorities, and this increment makes no general blind TQFT-identification or
product-release claim.
