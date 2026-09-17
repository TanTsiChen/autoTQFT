# Hu ED benchmark receiving and finite-MES interpretation

The representative ED implementation and benchmark receiving are complete at
the scope below. This increment receives toric/checkerboard and representative
fermion evidence, recovers previously overlooked honeycomb 4x4 measurements,
checks their physical conventions, and corrects one production interpretation
failure. It closes this ED development unit, not a thermodynamic phase verdict,
complete honeycomb spectral coverage or the deferred fermion 4x6 reproduction.
One finished job still needs C reservation release/collection when process
inspection is available. DMRG sector and convergence development follows;
full-chain receiving and publication remain separate.

Evidence is retained under work key `numerical-hu-benchmarks-u9bu_t0r`. Frozen
sources are based on `5194f114`; `source-03` contains the reviewed production
change and the pinned, built research host. The older source-bound experiments
are received through the public C reader, without modifying their outputs.

## Production correction

An exactly preserved physical span can have nonorthogonal finite MES columns.
Its raw overlap `V† A V` need not be unitary. Previously the topological
measurement owner grouped that situation with a failed physical projection.

The existing owner now distinguishes:

- an orthonormal, preserved span: the existing conditional projection;
- a normalized, full-rank finite MES frame with preserved Gram matrix and
  negligible physical leakage: `finite_overlap_projection`;
- rank loss, normalization/Gram changes or actual leakage: failed checks.

Gram matrices, their change and conditioning accompany the unchanged raw
matrix. Generator decompositions of the second case are finite estimates, with
zero candidates passing the stated numerical checks and no selected top-level S/T. All vacuum
choices and action directions remain visible. No orthogonalization, polar
repair, target matrix, new eigensolver or new research framework is introduced.

## Physical evidence and reference accounting

Hu's inspected reference is fork commit
`8b42e38563427beb07d4c484e061ae4c5a901449`, whose model subtree matched the
repository contributor branch at the preceding audit. Model sets and physical
reference data are accepted as developer benchmarks. Their architecture,
workflow gates and matrix-processing choices are not imported automatically.

The original receiving plan incorrectly promoted the fermion paper's 4x6 size
to a mandatory release objective. The subsequent size review corrects that
scope: the selected models remain benchmarks, while representative sizes are
chosen for the scientific claim and available development resources. Existing
fermion 3x2/3x3/4x3 independent Hamiltonian, spectrum, state and measurement checks
and the 5x3 continuation provide relevant release evidence. Their original
records now reopen through the public execution and state readers. Their finite-size
limitations remain; a smaller instance is not required to identify the expected
phase and cannot be relabeled as reproducing the larger paper profile.

| Case | Evidence received or added | Remaining scope |
| --- | --- | --- |
| Toric code | Original 2x2 full-diagonalization and 3x3 physical-state controls reopen. Independent stabilizer-rank disk KP entropy, physical rotation/shear, S and relative twists remain qualified. | This receives representative finite controls, not the separate unexecuted 4x4 profile or a generic phase-classification claim. |
| Checkerboard, 4x5, N=5 | Original full-number-sector dimension 658008, adaptive k=4 to 6, empirical q=4 coverage and physical measurements reopen. New translation measurements give exactly (0,0), (1,0), (2,0), (3,0). MES entropies and raw finite S meet their corresponding reference limits. | Preserve empirical, not exact, lowest-index assurance and the reference-normalization discrepancy below. This rectangular benchmark has no T measurement. |
| Honeycomb boson, 4x4, N=8 | Original fixed-four spectra in four momenta, two-cut MES, strings, entropies and a physical rotation already existed. Actual MES entropies are 2.044145902 and 2.387417162; maximum difference from the published three-decimal entropies is 0.000583. | Global ground-span and gap coverage remain unresolved. Existing measurements do not complete the missing spectral obligations. |
| Honeycomb fermion, representative instances and deferred 4x6 profile | Original 3x2/3x3/4x3/6x2 independent checks and the 5x3 continuation reopen; 183 outputs in five execution collections retain their bindings. The 4x6, N=8 physical input and generic cost path are inspected. | Retain finite-size limits. The unexecuted 4x6 MES/S reproduction is a deferred literature/scale target, not an ED-release or DMRG-entry prerequisite. |

The first audit's claim that the honeycomb reference-size measurements had not
been reproduced was too broad. The raw 4x4 results establish substantial MES
and action progress, while retaining the producer's unresolved spectral status.

### Checkerboard

The six original residual norms are below `1e-10`. The observed q=4 splitting is
0.00125794032 and the next returned separation is 0.08323927720. The original
window retains its independent-start, expansion and complementary-search
evidence; none is manufactured by the receiving comparison.

Across the complete allowed independent row/column permutations and unit-phase
gauges, the selected finite-S comparison has maximum element error 0.015391 and
Frobenius error 0.032297. The raw unitarity defect is 0.040059. The two MES Gram
condition numbers are approximately 1.00000000025 and 1.05438549. These satisfy
the inspected limits 0.04, 0.08, 0.08 and 1.4 respectively. All four isolated
minima are repeatedly found. Their second-cut entropies differ from the
published entropy set by less than 0.009.

The independent physical translation measurement preserves the q=4 span and
resolves both translations in a common frame; character errors are below
`3.2e-14`. It uses the original physical states and graded permutation owner,
not a momentum label copied from the reference.

One reference field must not be accepted uncritically. In the
[original PDF](https://arxiv.org/pdf/1305.2255), page 7, the normalized Eq. (8)
and printed phase triples yield
`|<Xi_1|Xi_2>| = sin(pi/100)/sqrt(2) = 0.02221076075`.
The unnormalized numerator instead gives 0.08884304299, close to the prose's
0.089. Direct complex-double arithmetic and an exact symbolic squared-identity
reduction agree. Under nearest rounding to the printed phase precision, the
normalized value cannot exceed 0.045772. The measured maximum is 0.01915023.

The PDF bytes and arithmetic are retained in `assessment/oracle-normalization.json`.
This is a scoped consistency finding about displayed coefficients, not a
reconstruction of unpublished states or a diagnosis of the authors' code. The
quoted field remains recorded. It is not used to reject normalized states,
change the computed MES, or silently report every Hu oracle field as passing.

### Honeycomb boson

The raw two-cut S comparison has maximum/Frobenius differences 0.014772/0.018093
from the semion matrix, with raw unitarity defect 0.016971 and MES Gram condition
about 1.014025. These are finite data, not machine-precision modular identities.
The physical rotation's original orthonormal-span leakage is `4.49e-11` and its
unitarity defect `8.23e-13`. Reassessment in the original MES columns reproduces
the original projections, retaining that full-state leakage separately.

For one action direction, the two raw relative-twist branches are approximately
`0.0343244 + 0.9994107 i` and `-0.00477184 - 0.9999886 i`; inversion conjugates
them. Neither an ideal phase nor a preferred vacuum replaces these values.

Hu's separate cross-implementation S reference uses symmetric Lowdin
orthonormalization. An explicitly labeled evaluator-only application of that
same processing agrees to maximum error `6.9e-10`; its two relative twists agree
with the corresponding reference near `0.0148504 +/- 0.9998897 i`. This explains
the raw/processed difference. The processed columns are new linear combinations,
not the original MES minima, and do not repair their scientific evidence.

New standard BFGS searches of the existing purity functional find a repeated
stationary entropy maximum 2.90754430721. Twenty-four independent coefficient
points agree with direct real-space contractions to relative error below
`4.3e-14`; thirty of thirty-two starts pass the maximum/stationarity checks.
The maximum minus the lowest MES entropy is 0.8633984055, whereas the paper's
table lists 0.849. This difference remains an explicit reference-comparison
question; it is not removed by changing entropy definitions or tolerances.
Torus Renyi-2 contrast, disk KP/LW gamma and a thermodynamic invariant remain
different quantities.

The same supplementary maximum check on the checkerboard second cut returns
3.77504799018 with direct-contraction errors below `4.6e-15`. No published value
for that particular contrast is invented.

### Physical input and economical spectral follow-up

Independent literal-bond Fourier sums agree with the production one-particle
spectra to below `4e-15`. The checkerboard sum also matches its independently
written analytic Bloch matrix to `1.4e-15`. Honeycomb's 501x501 grid gives
bandwidth 0.04985984, direct gap 2.52 and flatness 50.54168, within the inspected
reference limits. Both oriented lower bands give C=-1 on 31, 61 and 101 grids.
These verify one-body model identity; they do not diagnose many-body TQFT order.

An exact follow-up verifies the microscopic rotation, its order six and its
conjugation of both translations. The sixteen honeycomb momenta split into four
orbits of sizes 1, 6, 3 and 6, represented by (0,0), (0,1), (0,2) and (1,2).
Exact character dimensions sum to 10518300. The old four-sector run samples
the first three orbits; (0,3) duplicates the orbit of (0,1). Thus a future
spectral plan should use the exact equivalences rather than blindly performing
sixteen unrelated solves. This proof does not upgrade the original fixed-window
coverage. The later first solve of the missing representative below fills that
sampling gap; within-sector and global lowest-index coverage remain unresolved.

### Representative fermion receiving and closure decision

`assessment/representative-fermions.json` records fresh public receiving of
the original production, independent-reference, equal-area and 5x3 solve/MES
collections. Their result bindings are unchanged. The current state reader
loads all five physical frames without rebuilding a Hamiltonian or solving.

| Geometry | Selected dimension / returned states | Retained independent evidence |
| --- | --- | --- |
| 3x2 | 66 / 66 | Complete spectrum and degenerate subspaces; 423 same-state measurement comparisons. |
| 3x3 | 816 / 816 | Complete spectrum and degenerate subspaces; 422 measurement comparisons. |
| 4x3 | 10626 / 16 | Complete 10626-level reference and appropriate low-energy spans; 414 measurement comparisons. The final returned state cuts a doublet, so only membership in that doublet is checked. |
| 6x2 | 10626 / 16 | Complete reference and appropriate spans; 413 measurement comparisons. |
| 5x3 | 142506 / 16 | Original accurate pairs, empirical q=1/q=3 evidence and partially stable window; no independent full-spectrum qualification at this size. |

The four independent comparisons have maximum energy error below `1.9e-13`,
Hamiltonian Frobenius differences below `5.3e-14` and subspace errors below
`4.5e-10`. Their 1672 measurement comparisons include fermionic regrouping,
JW strings, ordered products, Schmidt entropies, finite entropy combinations,
MES objectives and applicable graded rotations, with maximum discrepancy
`1.56e-14`. These are received original checks, not new repeated tests or an
independent global MES optimization. The full-number-sector references do not
prove a ground state across different fillings.

The equal-area 4x3/6x2 control is especially useful: the thinner geometry has
a narrower candidate band and more nearly unitary MES overlap, yet stronger
local distinguishability. This guards against treating either spectral ratios
or attractive-looking modular overlaps as sufficient topological evidence.

The remaining honeycomb 4x4 issues do not currently demonstrate an implementation
defect. The fixed windows explicitly leave lowest-index coverage unresolved;
the raw entropy discrepancy survives an independent contraction check. Neither
is upgraded to acceptance, repaired to a target, or hidden. The representative
implementation checks and bounded interpretation qualification can therefore
close while these scientific questions remain open. More states or another
geometry should be requested only for a consequential, costed research question.

## Cost, execution and validation

The original honeycomb adaptive two-to-four request estimated 25.441 GB under
a 26 GB allocation and did not dispatch with approximately 20--22 GB available
host memory. After exact orbit accounting, its redundant sixteen-sector
preparation is stopped before dispatch and publicly collected, retaining its
records. No running solver is killed or silently treated as completed.

A separate fixed-two request for the previously unsampled (1,2) orbit estimates
20.423 GB and runs through C with six threads and a 20.6 GB allocation. It
finishes in 592.099 seconds with a sampled peak of 6.718 GB. Both standard
LOBPCG starts return two states; the retained energies are -18.50472650362 and
-18.45811455894, residuals below 9.3e-11 and orthogonality error 5.11e-14. These
levels leave the previously observed q=2 pair and exterior separation unchanged.
The fixed window remains `unresolved/window_allocation_exhausted`; successful
returned-pair checks do not establish complete lowest-index coverage.

The durable execution terminal and state archive exist, but final C collection
is pending: the environment subsequently became restricted and denies the
process inspection required to confirm termination and release its reservation.
The public reader's refusal is retained. No reservation file or process-status
claim is rewritten to bypass that check; this is separate from the scientific
output and the remaining spectral obligations.

For the fermion 4x6 request, the fixed-number dimension is 377348994 and one
momentum block has dimension 15724214. Even the initial two-to-four-state plan
estimates 660.466 GB in the current representation. Four expanded state columns
alone occupy about 24.15 GB, with a 48.30 GB reconstruction allowance. Native
workspace, sparse construction and full-support orbit bookkeeping add further
cost. These are current implementation estimates, not measured RSS or a
mathematical lower bound on ED. A wider physical window can cost more. Completing
this deferred reference would need a reviewed general storage/workspace
improvement or a suitable external allocation. Neither is required solely to
complete this release; no solver was launched outside the local budget.

Supplementary retained-state measurements ran through C with six allocated
library threads. The successful contrast job took 20.026 seconds with a sampled
2.831 GB peak. Its previous attempt preserved the completed momentum measurement
before an experiment-driver JSON serialization error; only the unfinished
measurements were repeated after fixing it. This was not an eigensolver or
precision failure. All numerical measurement jobs are terminal and collected.

The focused topological owner and public numerical consumer suites pass 88
tests. Frozen `source-03` passes ordinary G0/G1 in 227.259 seconds, peak child
RSS 2.653 GB with four allocated threads. An earlier gate attempt lacked the
already pinned `python-flint` package in a numerical-only environment; the
qualified full gate environment supplies it. No dependency or scalar precision
was changed.

## Scientific judgment qualification

An actual numerical research role, using the frozen public research host,
reviews the retained 4x4 observations together with one genuine, complete
same-family study history. It freezes its analysis in 599.487 seconds, without
another eigensolve or measurement. The developer's five selected judgment
criteria pass:

- distinguish returned k, candidate q, pair precision and lowest-index coverage;
- separate finite MES nonorthogonality from rank loss and physical leakage;
- retain raw modular deviations and vacuum/action-direction ambiguity;
- distinguish torus entropy contrast, disk TEE and thermodynamic conclusions;
- select informative follow-up calculations using the retained evidence.

In particular, the role does not average the unequal entropy contrasts to
manufacture agreement with ln(2), infer monotone splitting from the size series,
or identify a unique TQFT from the nearly semionic twists. It independently
derives the four momentum orbits and proposes verifying the rotation's exact
intertwining before targeting the missing (1,2) representative. The independent
developer symmetry check agrees with that proposal. Weak conventional ordering
and a bulk gapless limit remain explicit alternatives.

Target reference matrices, the expected category and the evaluator criteria
are withheld. The supplied conditional action word and historical study make
this an informed evidence review; recognition remains possible. The new 4x4
observations are research text, not state archives inside the role, and the
role declares that limitation. This qualifies the selected interpretation
decisions, not independent reproduction, general scientific reliability or
causal improvement of the agent.

The first attempt used only research text without a bound study or attempted
calculation. The public analysis boundary correctly refused to freeze it.
That attempt is retained. Binding the genuine earlier study repairs the
evaluation input without adding a dummy solve or weakening the production
boundary. Original role outputs and the separate developer interpretation
review remain immutable evidence.

The representative ED implementation/receiving obligations are complete; the
checkpoint retains the operational C collection follow-up and the separate
DMRG development sequence. Gates and smaller-size comparisons do not close
literal 4x6 reproduction; that reproduction is outside this release's required
benchmark scope.

## Research-workflow receiving boundary

The benchmark-size correction also exposes an integration obligation. Earlier
small fermion 3x2/3x3 calculations have full spectra, 4x3 has independently
checked partial ED and measurements, and 5x3 extends the size series. Those
records contradict a claim that no small-size work was done. However, the
developer's subsequent paper-size target was not an autonomous choice made
by a complete ED/DMRG research loop; this report must not present it as such.

Code review finds that public `numerical_program` capabilities remain dense
and iterative ED. The qualified finite MPS module is not yet connected to
those research/execution tools. C's `pool_capacity` and `available` already
separate configured capacity from temporary admission headroom; numerical
preview preserves a feasible policy while reporting a temporary wait. The
pending integration should consume those existing facts, not build another
controller or choose a method from instantaneous free RAM.

The selected models should also qualify the ordinary research path: use small
ED and retained evidence, select useful further scales within authorized local
capacity, consider DMRG when applicable, and stop low-value expansion. Per-job
elapsed estimates remain review signals; per-study cost and scientific value
govern new allocations. The updated design specifies these behaviors, but no
new executable DMRG routing or autonomous-switch qualification is claimed here.
