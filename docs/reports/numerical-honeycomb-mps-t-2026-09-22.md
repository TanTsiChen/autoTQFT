# Contributed honeycomb MPS rotation and twist qualification

This dated work unit follows the user's priority to complete an actual MPS
twist consumer, using Hu and Xiao's accumulated methods and evidence. It does
not continue the completed checkerboard S-type precision experiment or assume
a generic Dehn-twist implementation is needed. Source is frozen `f7ed4dfa`;
evidence is under `WORK/numerical-honeycomb-mps-t-kuj1v7av`. Contributor review,
the actual numerical role and independent receiving are complete. The native
finite-twist route is qualified; accurate universal T data and a wholly
unassisted episode are not claimed.

## Contributor review that changes the experiment

Remote inspection confirms Hu's fork at `8b42e385`, its origin branch at
`56a64531`, and Xiao's origin branch at `1c09ca95`. No contributor update was
assumed from old directory names. The separate main head is `38cc20a6`, which
includes theory PR #60; this numerical experiment uses its own frozen source
without importing that separate delivery.

| Source experience | Evidence and disposition |
| --- | --- |
| Hu's honeycomb microscopic Q | Reuse the explicit site action `(x,y,s) -> (x+y+s,1-x,1-s)`, its order-six and Hamiltonian checks, and cycle matrix `[[1,1],[-1,0]]`. The published adapter is scoped to 4x4; another geometry requires its own physical checks. |
| Hu's S and relative-twist references | Retain the original measured matrix, finite errors, all vacuum/chirality branches and unidentified common phase. The earlier ED receiving already checks the actual finite evidence; no new ED solve is justified solely for reuse. |
| Xiao's native MPS ground/S calculations | Actual 4x4 results retain two chi512 states and a finite S matrix. These are useful scale and method observations, not a prescription to choose the same chi or proof of exact convergence. The honeycomb state HDF5 is absent from the branch, so its summary cannot initialize native TeNPy states. |
| Xiao's actual T attempt | The log records raw Q projection followed by a partial result because U1 MES coefficients were absent; elapsed time is 108.657 s. Final compact `modular_T` is null. This is an executed partial consumer, not a completed T benchmark or merely an unrun specification. Reuse its identification of the required original-MPS coefficient handoff. |
| Xiao's T algebra | Retain the distinction between ket action, inverse twist, full measured matrix, fitted diagonal and all vacuum candidates. In the displayed conventional integer generators, Q is `T0^-1*S0^-1`; a phase from the existing `U*S^-1` consumer must not silently become the forward-T spin. |
| Xiao's replica-SWAP/MES method | Four-layer contraction of retained MPS is a useful alternative to region permutations; controlled analysis compression is an explicitly approximate method worth assessing when an actual cost obstacle appears. Do not import forced sequential orthogonality of physical MES minima or silently substitute whitened states for the observed minima. |
| Contributor execution policies | Do not import walltime termination, remaining-time scientific truncation, fixed model-specific schedules or a requirement to complete S before retaining raw Q. Existing native solvers, per-job threads, scientific resource estimates and public measurement bindings remain the owners. |

Sources are the immutable Hu
[`Q` geometry](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/library/common/geometries/honeycomb_torus/square_4x4_rotation_q.md)
and [twist reference](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/modular_t_candidates_v1.toml),
and Xiao's
[T implementation](https://github.com/TanTsiChen/autoTQFT/blob/68ad2ded0089f794c6340e3c3b208ef754ad0b4d/lattice_numerics/dmrg/honeycomb_hardcore_boson_dmrg/dmrg_calculateT.jl),
[actual partial log](https://github.com/TanTsiChen/autoTQFT/blob/68ad2ded0089f794c6340e3c3b208ef754ad0b4d/lattice_numerics/dmrg/honeycomb_hardcore_boson_dmrg/log/slurm-t-finalize-133757.out)
and [compact result](https://github.com/TanTsiChen/autoTQFT/blob/68ad2ded0089f794c6340e3c3b208ef754ad0b4d/lattice_numerics/dmrg/honeycomb_hardcore_boson_dmrg/data/result.json).
These three links use the [privacy-remediated historical replacement](privacy-history-remediation-2026-10-15.md);
their linked blobs are identical to the originally reviewed `1c09ca95` source.
The [earlier ED receiving](numerical-hu-benchmark-receiving-2026-09-16.md)
distinguishes the raw finite MES results from the separately Lowdin-processed
reference. No processed matrix becomes the raw-state oracle here.

This review corrects the development order: those contributions should guide
selection of the next executable consumer, rather than be cited only after
independent design. Repeated checkerboard S refinement cannot substitute for
this missing MPS T qualification. The existing interface already binds native
candidate states and original MES coefficients, so Xiao's particular missing
handoff does not justify another schema or storage layer.

Generality is a separate acceptance question. The contributed Hamiltonian,
geometry-specific Q and measured benchmark observations are inputs to existing
generic native-state, MES and physical-action consumers. Neither the honeycomb
formula, a two-state assumption, a fixed bond schedule nor an expected twist
belongs in those consumers. Physical applicability must be established for the
actual Hamiltonian, geometry, oriented cycles and candidate span. Passing this
control qualifies one contributed route; it does not supply an arbitrary-model
rotation, identify every mapping class, or complete general MPS transport.
Any implementation change prompted by the experiment must preserve the existing
finite-local-space and charge/parity controls and improve the demonstrated
shared operation rather than add a model-specific production branch.

The shared projection is broader than the currently qualified algebraic word
`U*S^-1`. That word has controls with q=2,3,4, including complex non-self-dual
and non-Abelian examples, arbitrary input phases and label permutations. These
test the matrix decomposition, not the existence of a microscopic operation
for another Hamiltonian. Native permutations also have independent full-vector
bosonic and graded-fermionic controls. General physical applicability and
efficient contraction at larger bonds remain separate from those algebraic
and representation checks.

Four focused controls were replayed on the frozen source for this generality
review: phase/label-aware q=2,3,4 generator recovery, leaking/bad-frame negative
controls, native physical permutations against full ED coordinates, and region
measurements across all seven tested local spaces. All pass in 2.870 s with
189.2 MB peak RSS (`genericity-controls.log`). They do not turn this bosonic
torus example into a fermionic modular benchmark: spin-structure closure and
the physical interpretation of a fermionic mapping class require their own
evidence. The declared group word and its physical hypotheses remain explicit.

## Finite-control selection

The complete retained 2x2, N=2 ED spectrum starts with
`[-4.743282525818, -4.738359213500, -4.738359213500]`. Selecting two states
cuts the excited doublet and gives Q leakage 0.8660254; all three have leakage
2.31e-15. Exact compilation confirms that the small torus cancels the imaginary
hopping contribution and uses float64. It is a useful negative scope control,
not a replacement for the 4x4 two-state chiral comparison. Existing rectangular
4x2 MPS states do not provide this torus rotation either.

The selected physical control is consequently the original Hu 4x4, N=8
Hamiltonian, with its already retained ED states and physical Q. The existing
exact local-product checker again verifies Q conjugation and the literal
permutation has order six. The represented Hamiltonian is complex128; its
fixed-number dimension is 10,518,300. No new ED spectrum is computed.

Ordinary native single-state estimates at chi128/256/512 are
1.216/3.561/12.515 GB before adding retained exclusions and measurement work.
The actual numerical role chooses useful native precision and effort under the
32 GB local capacity agreement; estimates arrange concurrency and review.
The selection follows a required physical symmetry, existing finite evidence
and contributor cost experience, not a requirement to reproduce every paper
size. `control-selection.json` retains the source binding, exact checks,
original small-spectrum observations and native forecasts.

The role uses neutral renamed operator, domain and basis identifiers. The
independent `physical-model-receiving` run compares their complete exact local
product sum with Hu's original input: all 384 terms agree, and Q conjugation
remains exact. It completes in 8.980 s with 128.6 MB peak RSS. Nine retained ED
source and measurement files, totalling 757,548,147 bytes, match their original
bindings; `reference-scope.json` is evaluator-side only.

## Native measurements and independent receiving

The numerical role first selects chi256 candidates, a warm chi512 refinement,
and a separately excluded candidate. The single-state Q measurement takes
64.324 s with 2.453 GB observed peak RSS. The existing native permutation keeps
every nonzero singular value; this actual cost does not justify introducing a
new compression method. That one-state span has leakage 0.701 and is correctly
rejected as an invariant modular subspace.

The first two-candidate MES measurement retains both minima, their original
coefficients and their nonzero Gram defect. The same saved coefficients are
consumed by the native Q measurement, closing the concrete handoff missing in
Xiao's retained T attempt. Both vacuum choices remain in the output. The
coarse pair gives nontrivial inverse-twist phases approximately
`-0.00318242-0.99999494i` and `0.01296657+0.99991593i`, but Q leakage is 0.180.
Refining one candidate changes the leakage to 0.136 and changes one phase by
about 0.023. These are finite decompositions, not precision-qualified T data.
Raw matrices, actual Gram metrics, direction, common-phase ambiguity and failed
checks remain visible; no fit to the expected answer repairs the state errors.

Independent receiving contracts the retained MPS in all 10,518,300 fixed-N
occupation coordinates, in bounded batches, without a full `2**32` ket or a
new ED solve. It uses explicit occupation permutation for Q and complete
charge-block Schmidt decompositions for entropy. A small complete-state check
first verifies batch normalization to 2.97e-16. All five initial measurements
pass this receiving in 111.719 s with 7.335 GB peak RSS. Native MES entropies
and Q projections agree to double-precision rounding; the largest Q-matrix
error is 1.18e-14 and the largest independently computed leakage difference is
4.87e-14. All relative-twist branches agree with the independent invariant
ratio `phase(Q[j,v]*Q[v,j]/Q[v,v]**2)` to below 4.6e-15.

The original ED states provide a separate state-precision check. The distance
from its retained two-column span falls from 0.0923 for the first chi256
candidate to 0.0259 after warm chi512 refinement. The other chi256 candidate
has distance 0.0903. ED/MPS MES overlaps fix the relative column labels and
phases before comparing Q, without fitting its entries: the Q difference
falls from 0.0158 for the coarse pair to 0.0108 after refining one state.
These observations support an actual state-precision limitation, while the
existing ED sector-coverage limitation remains. The final pair and the role's
interpretation receive the additional checks below.

The second successfully collected chi512 candidate has ED two-span distance
0.0256. The role then measures six local products, including their transition
matrix elements and Gram-corrected scalar deviations, and a new MES/Q pair.
An independent occupation-bit implementation checks all six projected
operators and scalar deviations to below 3.8e-14 in 4.089 s. Equal diagonal
expectations alone are therefore not the local-indistinguishability test.
These selected supports do not establish bulk local indistinguishability.

With both candidates at chi512, Q leakage falls to 0.0468. Native Q takes
155.527 s with 3.174 GB peak RSS. Independent MES/Q receiving takes 7.052 s:
entropy errors are at rounding level, Q-matrix error is 6.18e-15, and leakage
agrees to 1.09e-13. Wavefunction-aligned Q differs from the original ED matrix
by 0.00200. The finite MES Gram defect is 0.01056, closer to the original ED
value 0.00985 even though it is larger than in the coarse MPS measurement.
This is a concrete reason to retain the measured minima and their metric:
forcing an orthogonal frame without reporting its change would obscure the
finite-geometry comparison. Both inverse-twist branches remain finite
decompositions, with nontrivial entries approximately
`-0.00819480-0.99996642i` and `0.03378510+0.99942912i`.

The role independently chooses one additional warm, fixed-chi512 solve to
separate unfinished optimization from bond truncation. It does not change the
Hamiltonian or geometry. The solve completes in 1,632.591 s with 2.525 GB peak
RSS, exceeding its 1,600 s estimate without interruption. All six declared
solve slots have been used; five produce usable states and one retains the
operator-induced failure described below.

The extra-sweep comparison fails its original energy and selected-observable
agreement tests: energy changes by 0.00020185 and one local product by
0.00077080. The single-state fidelity is 0.981338, but the role uses the actual
candidate Gram and observes that most vector motion is internal to the old
two-state span. The final pair is nonorthogonal and is never assigned the
old pair's identity metric.

Final MES and Q receiving passes. The independent Q projection differs from
the native result by 6.31e-15; its wavefunction-aligned difference from original
ED is 0.00098684. Q leakage remains 0.04697, rather than disappearing with
additional sweeps. The nontrivial inverse-twist branches become
`-0.00464220-0.99998922i` and `0.03306024+0.99945336i`. The role preserves
their changes, the original 1e-6 failed checks, vacuum/framing ambiguity and
`finite_decomposition_only` status. Top-level S/T remain null; canonical
precision and a suggestive phase are not promoted to a precision certificate.

The role also selects a useful new control without a developer-prescribed
measurement schedule: it measures primitive y translation in the same MES
frame to test the affine translation in Q. Independent occupation permutation
and exact Hamiltonian conjugation agree with the native result. Its projected
matrix differs from the actual MES Gram by 0.0008196, with leakage 0.04805.
This supports a near-common translation action in this finite span, without
transferring the reference ED momentum label to the variational MPS. The
microscopic translation is not relabeled a Dehn twist.

Four MES records, five Q records, one translation record, three six-product
transition records and the fixed-bond overlap comparison receive independent
coordinate checks. These verify the main physical consumers among the 17
retained measurements; the pilot variance is not claimed as an independent
large-system residual benchmark or as the final states' residual.

## Scientific judgment and completed reads

The actual role finishes in 7,221.929 s and retains five computed MPS states,
one unavailable attempt, all 17 measurements and all 16 collected C jobs.
It correctly separates state precision, contraction precision, spectral
coverage and finite-to-bulk interpretation. It preserves finite local bond
distinctions, ambiguous vacuum labels, inverse/forward convention, and the
absence of a certified GSD or gap. Its next questions concern state/span
precision and interpretation, not a new eigensolver or framework. This is
evidence of useful numerical research judgment in one informed benchmark,
not a general learning advantage or an unrestricted autonomous qualification.

The original public readers reopen 175 files and every C job in 5.179 s with
state loading and numerical solves disabled. The reader with the subsequent
[binding correction](numerical-binding-scope-2026-09-22.md) does so again in
4.468 s with current-runtime identity queries also disabled. Original analysis,
ledger, execution outcomes and all nine ED reference files remain unchanged.
The role's statement about a four-thread pool reflects its original allocation
context; the development operator changed global capacity to eight during the
run. Individual job allocations and the 32 GB physical agreement were retained.

## Operator intervention and retained failure

During this qualification the development operator changed the live pool's
thread capacity from four to eight, without changing individual job threads
or scientific inputs. That was an invalid operation under the current
implementation: each job binds the complete pool configuration, and the driver
rechecks it after computation. The chi512 second-candidate solve completed and
saved its native state, but final validation changed the execution outcome to
`FAILED / driver_ValueError`. This is an operator-induced execution failure,
not a solver failure, and prevents classifying this episode as wholly
autonomous success. The role correctly recorded the failed experiment as
unavailable and continued through valid newly prepared jobs.

The failed result, original request and all native outputs remain unchanged.
Existing C collection validates their complete retained inventory without
requiring today's pool configuration to match the old one. The native state
reader successfully reopens the complex128, chi512 result with energy
`-19.075165500075514`; its state is 29,470,840 bytes. No reclassification or
solver rerun was needed for this recovery check. The active pool is left
unchanged so newly prepared jobs can finish consistently.
The public `reopen_numerical(..., stage="computation")` reader also accepts
the original completed inner computation in 0.972 s. Scientific completion
and the outer execution failure are consequently recorded separately.

The requested follow-up [binding-scope audit](numerical-binding-scope-2026-09-22.md)
separates scientific inputs, state and measurement identity from mutable
scheduling configuration. It corrects new execution requests without weakening
selected scientific source checks or modifying this completed frozen run.

## Storage closeout

All scientific workers and their observers have stopped. Fourteen staging files
match the study's retained copies byte for byte; those 128,717,616 bytes of
duplicates are removed. The 841,471,209-byte derived occupation-vector cache is
also removed after receiving. Original native states, ED vectors, measurement
outputs, role inputs/analysis and every C request/result, including the failed
attempt, remain. `storage-closeout.json` retains the per-path checks and replay
sources. The clean unused producer checkout is retired; `f7ed4dfa` remains
reachable in Git and the shared qualified runtime is reused in place.

After cleanup, current public readers reopen all 175 study files and 16 C jobs
in 5.448 s, with no state loading, solves or current-runtime identity queries.
Original analysis, ledger, execution outcomes and all nine ED references remain
unchanged. Restoring the producing revision from Git supports producer replay;
ordinary completed-result consumption does not require that checkout. No other
session's files or shared dependencies are removed. Local qualification remains
separate from receiving and remote publication.
