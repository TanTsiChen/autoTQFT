# Complete complex S and MES-overlap comparisons

The existing `compare_measurements` entry now compares saved complex S
candidates across declared size correspondences, alongside relative twists.
This is analysis of existing measurements. It adds no solver, physical action,
controller or prescribed research schedule.

## Scientific scope

Hu's finite ED results and the reviewed native-MPS receiving studies motivate
preserving the full complex matrix, original physical action, every vacuum
branch and finite defects. Their geometry-dependent action is not a universal
lattice permutation. See the [contributor review](numerical-honeycomb-mps-t-2026-09-22.md)
and [observable precision controls](numerical-topological-extraction-precision-2026-09-22.md).

`quantity="modular_s", comparison="size"` consumes the existing `U*S^-1`
decompositions. Each branch already has its declared vacuum gauge. The caller
supplies a complete column correspondence, justified independently of target
agreement, for every later sample. The comparison applies that permutation to
both matrix indices. It does not fit phases, conjugate chirality, choose a
vacuum, orthogonalize MES or replace a finite matrix by a unitary one.

The existing source reader checks the Hamiltonian, coupling and boundary
family, oriented MES cycle and action direction. Restricted source spaces
require the filling/charge sequence. Physical correspondence remains
`caller_declared_not_verified`. Missing anchors remain incomplete. Maximum
complex entry differences and Frobenius norms retain both amplitude and phase
errors; agreement does not establish state accuracy, ground-space coverage,
modular applicability or a bulk limit.

Cut overlaps use the separate correspondence within this same comparison
owner described below. They are not converted to the generator convention.
No cross-size physical ket overlap is constructed.

## Qualification and observed limitations

- Sixteen initial controls pass, including two- through five-column complex
  examples with different Hilbert dimensions, arbitrary phases and known
  permutations. Equal entry magnitudes with conjugate complex phases fail
  agreement, finite amplitude defects remain visible, and unavailable vacuum
  branches are never omitted.
- The public integration control performs actual full ED at three lengths,
  MES optimization and literal physical logical actions. It then compares the
  saved data, reopens the result and repeats from text-only history without
  loading states. This ferromagnetic control checks computation and evidence
  handling; it is not a topological phase benchmark.
- All 319 affected finite-size, modular, numerical-program, native-MPS and
  handoff tests pass in 87.442 seconds, with the producing source unchanged.
- Original Hu-model native-MPS receiving preserves 19 original artifacts and
  performs no new solves or contractions. The two full-S branch differences
  are `0.0015331787178398497` and `0.001760649120667403`, both above the
  unchanged `1e-4` comparison goal. Independent scalar arithmetic from the raw
  physical actions reproduces them. The source interpretations remain
  unresolved. These are two refinements at one physical size, correctly
  reported as one geometry point, not manufactured size-scaling evidence.

The implementation shares the existing generator-branch correspondence and
measurement/history owners. It does not add another evidence or analysis
framework. Whole-study selection and interpretation still require general-task
qualification; the currently continued autonomous study uses its original
scientific source and does not receive this increment during execution.

## Evidence and lifecycle

Work key `WORK/numerical-complex-s-size-rme1xu90` retains focused and affected
test logs, the recoverable producing-source patch, the receiving driver and
report, and the public text-only receiving study. It reuses the qualified
runtime; ordinary test states are cleaned by their test owners. Original Hu
states and scientific evidence remain at their existing retained locations.
After byte comparison, the three duplicate task-staging files totaling
12,525,966 bytes are removed; the completed public study keeps its own inputs.
This delivery qualifies a finite comparison capability, not complete
autonomous extraction or thermodynamic modular data.

## Focused extension to retained cut overlaps

The quantity-level goal review identified a concrete gap: the existing public
comparison could consume generator decompositions, but not the retained
two-/three-cut paths used in Hu's models. This extension reuses the measurement
reader, comparison writer and original phase/linear-solve arithmetic. Every
later sample supplies a complete column correspondence for each cut through
`basis_column_orders`. These maps act on the raw overlaps before phase fixing;
permuting the final S alone does not align a changed intermediate first MES.

The two-cut result remains a phase-fixed overlap with unresolved S
identification, including in the human report. Three-cut results retain all
original physical assumptions and finite defects. Missing anchors or
ill-conditioned inversion produce an unresolved comparison. No automatic
anyon matching, target fitting, orthogonalization or unitary repair is added.

Qualification consists of:

- Complex two-, three- and four-column covariance controls, with independent
  phases and permutations per cut, different ambient dimensions and finite
  Gram defects. Equal magnitudes with opposite complex phases fail agreement.
- Actual small ED at two lengths through the public measurement/comparison
  path, followed by analysis, reopening and text-only historical receiving.
  Native-MPS controls exercise the same route and retain unresolved zero
  anchors. These are interface and finite-arithmetic controls, not phase
  benchmarks.
- All 323 affected tests pass in 92.629 seconds. A subsequent report-label
  correction and its affected public/history consumers pass 89 tests in
  15.134 seconds. The earlier repository gate qualifies the preceding commit;
  it is not reported as a gate pass for this new extension.
- Eight original Hu 4x4 finite-ED records use the identical three MES bases
  with different selected column orders. All seven comparisons agree after
  raw-overlap alignment. Independent scalar phase fixing and a two-by-two
  inverse reproduce the results. Permuting only the final saved S would give
  differences from 0.0160 to 1.4315. All 68 checked original text files are
  unchanged; there are zero solves and zero state loads. This is covariance
  of the same data, not new refinement or size convergence. Original Gram
  defects near 0.00985 and unresolved physical coverage remain.

The Hu check takes 0.472 seconds. An initial receiving probe incorrectly tried
to export the unfinished general study as completed history and was rejected
before task creation. That failed probe is retained; it does not justify
finishing or changing the active study. Public receiving is qualified by the
independent completed ED/native-MPS controls above; the original Hu records
qualify finite complex arithmetic directly.

Work key `WORK/numerical-subspace-observables-ha1n7taf` retains those drivers,
original failed and passing logs, compact measured records and the producing
patch. It also contains the independently described
[state-to-observable controls](numerical-sector-and-dmrg-controls-2026-09-24.md#controlled-candidate-span-error-and-measurements).
Existing states and the qualified environment are reused without another
checkout or state copy. Ordinary test directories are removed by the test
owners. General-task use and physical size interpretation remain open.
