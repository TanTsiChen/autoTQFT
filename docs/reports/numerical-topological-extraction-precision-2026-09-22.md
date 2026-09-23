# Numerical topological extraction: evidence and observable precision

This dated audit closes the relative-twist precision increment on executable
source `27c24604`. It reviews existing ED/native-MPS evidence against the narrowed
numerical release target. Scientific correctness and accuracy precede effort
optimization. The numerical agent chooses sizes, sectors, state counts, bond
dimensions, truncation controls and sweeps to answer a consequential physical
question; indefinite expansion is not the release objective. Memory forecasts
remain requirements for concurrency, not scientific limits.

The audit reuses Hu/Xiao models, original states and independently checked
measurements. A closed finite tool or historical work unit is not by itself a
complete autonomous topological-extraction release. No general-response,
transport, new eigensolver or model-construction work is introduced.

## Evidence by required quantity

| Required capability | Existing evidence | Remaining qualification boundary |
| --- | --- | --- |
| Candidate manifold, GSD and gap | Complete small ED spectra/subspaces, standard sparse solvers, adaptive windows, joint symmetries, sector/geometry and cross-size controls; actual roles distinguish a symmetry-breaking quartet, coexisting conventional/topological components and thin-geometry effects. See the ED P1 and cross-size P0 reports. | A DMRG candidate span is not an ordered complete spectrum. Larger Hu records retain unresolved lowest-index/sector coverage; neither their attractive finite splitting nor a requested q establishes bulk GSD/gap. Reuse these adverse decisions instead of repeating a large-size campaign. |
| TEE / D | Independent stabilizer/ED and MPS toric 3x3 KP subtraction gives log(2), with all seven component entropies agreeing within 8.89e-16. Actual Hu entropy refinement detects cancellation and reaches an 8.39e-10 nats finite ED discrepancy while retaining region/width limitations. | Ordinary EE, a microscopic subtraction and thermodynamic TEE are different claims. A useful bulk interpretation still needs suitable region/width evidence. State and subtraction precision already have positive and adverse qualification; no universal gamma is asserted for all Hu models. |
| Individual d_a | Measured S and qualified entanglement information can supply conditional dimensions. Semion, Fibonacci, cyclic-three and toric algebra/convention controls cover nontrivial complex and non-Abelian data. | Category-derived dimensions are predictions, not numerical recovery. Audit the measured-data-to-comparison consumer before counting this data family as an independently usable agent capability. A quantity derived from S does not require a duplicate physical measurement. |
| S | Exact ED/MPS toric physical-action controls; Hu checkerboard/honeycomb finite MES matrices with independent original-state/convention receiving. Complete complex checkerboard ED/MPS action comparison agrees within 2.68e-5 at its selected 1e-4 scale. | Raw two-cut overlaps retain separate labels/anchors. Nonorthogonal finite MES and physical applicability remain visible. Agreement of a contraction or matrix refinement does not establish a complete ground span or unique category. |
| Relative T / spins | Exact toric controls and Hu honeycomb physical Q with both vacuum/chirality branches, independently checked against original occupation coordinates. Raw/processed references and forward/inverse action conventions are distinguished. | Final honeycomb MPS states do not meet all requested precision/interpretation conditions. Existing action-entry comparison cannot directly assess the final relative phases; this is the concrete software gap addressed below. |
| Target comparison and agent decisions | Separate target-aware comparison, preserved blind/informed exposure and actual useful positive/adverse interpretation episodes. | The deterministic theory comparison verb directly handles GSD and TEE, while finite modular interpretation also uses retained evidence and role judgment. Explicit S/spin/dimension comparison with justified conventions remains a scoped consumer question. Whole release readiness is not established by this audit. |

Reference evidence is in the [ED P1](numerical-ed-p1-release-qualification-2026-09-15.md),
[cross-size P0](numerical-cross-size-p0-closure-2026-09-15.md),
[Hu benchmark receiving](numerical-hu-benchmark-receiving-2026-09-16.md),
[finite-MPS topology](numerical-mps-topological-measurements-2026-09-16.md),
[entropy judgment](numerical-entropy-judgment-2026-09-22.md),
[contributor action comparison](numerical-contributor-action-comparison-2026-09-22.md)
and [pointed-direction receiving](numerical-pointed-receiving-2026-09-22.md)
reports. Their exact original source scopes and failures remain unchanged.
Current theory delivery and full-chain receiving are separate from numerical
measurement qualification.

## Concrete observable-precision gap

Relative phases are nonlinear functions of a projected action. A tolerance on
matrix entries is not the same tolerance on a relative twist. An analytic
semion control passes a 1e-4 matrix-entry comparison but fails a 1e-4 phase-chord
comparison. Conversely, amplitude changes can leave relative phases stable
without making a physically invalid projection valid.

The unchanged original [Hu compression evidence](numerical-mps-compression-2026-09-22.md)
illustrates the distinction:

| Measurement cap | Maximum complex action-entry change | Maximum relative-phase chord change | Original measurement time |
| --- | ---: | ---: | ---: |
| 512 | 1.00855e-3 | 8.66105e-5 | 11.288 s |
| 1024 | 3.80037e-5 | 9.61550e-6 | 29.374 s |

These compare contractions on the same retained states. They do not certify
those states, the leaking span, T, or a phase; smaller phase drift alone is not
a reason to accept an inaccurate scientific conclusion. No physical
measurement, source-state refinement or larger lattice is repeated for this
calculation. Original records remain under the preceding compression work key.

## Implementation

On source `27c24604`, the existing `compare_measurements` entry adds
`quantity=relative_twists`. It uses the same original MES and measured ray
correspondence as complete action comparison, compares every retained vacuum
branch, and reports complex-plane chord and wrapped angular differences. It
does not fit an expected matrix, select a vacuum, conjugate a twist to match a
target or change an inverse-twist convention. Ambiguous ray matching and missing
anchors stay unresolved. Source precision, leakage and interpretation survive
the comparison, public report and historical read.

The new arithmetic is small retained-data postprocessing in the existing
owners. It requires no state load, numerical execution, resource gate or new
controller. Nine initial tests pass, including real small ED/native-MPS
measurement, text-history reuse, wrapping, label/phase changes and adverse
precision/anchor controls. The full affected suite passes all 329 tests in
160.037 seconds on the same clean source, covering topology, native MPS,
measurement, execution and public handoff consumers.

Original Hu receiving reopens the unchanged [honeycomb study](numerical-honeycomb-mps-t-2026-09-22.md)
through the public text-history path. The comparison uses its original
m0011/m0016 Q measurements
and m0012 overlap, without loading a state or executing a new solve. An
independent expression for each branch,
`phase(A[i,v] * A[v,i] / A[v,v]^2)`, reproduces every compared phase difference
within 2e-14. The two branch maxima are 0.0035526716993 and 0.0007252686656:
both fail the unchanged 1e-4 chord-distance goal. Both source interpretations
remain unresolved. A different literal physical operation is rejected. The
181-file public study reopens with the new arithmetic disabled, showing that
completed evidence is read without repeating the comparison. All 19 protected
original scientific files are unchanged.

The first receiving attempt completed those scientific checks but its reporting
script accessed an absent optional `measurements` list. Its KeyError and log
are retained; the script now reads the optional field correctly, and the whole
small receiving unit passes. No production fix or repeated physical measurement
was needed.

## Actual numerical-agent judgment

The actual `gpt-6-astra` / `max` role completes in 620.974 seconds, including
launch. Its input contains the
original model and history, the unchanged 1e-4 precision question, and no
expected modular matrix or developer comparison output. This is explicitly
informed retained-data interpretation: historical exposure and one undeclared
older context are preserved. The scope is to assess existing results and choose
justified further work, not to repeat the completed state calculations.

Without being given the relevant measurement identifiers, it selects original
m0011/m0016 and the physical m0012 cross overlap, uses the new comparison entry,
and obtains the same branch-by-branch result as independent receiving. It:

- rejects empirical stability for both branches at the unchanged 1e-4 goal;
- distinguishes twist changes from the aligned full-action entry change
  0.001256453 and from absolute state error;
- preserves the roughly 0.047 leakage, finite nonorthogonal MES, incomplete
  manifold/sector coverage, failed original 1e-6 decomposition checks and both
  inverse-twist/vacuum branches;
- does not identify a phase from near-imaginary relative phases, low contraction
  cost, small energy changes or canonical normalization;
- stops this already-answered retained-data comparison, while proposing a
  consequential fixed-bond warm sweep refinement followed by a controlled
  increase of both candidates' bond dimensions to test shared finite-bond bias.

The proposed refinements are not executed in this episode. The role explicitly
keeps physical-operation, coverage and finite-geometry questions separate from
state refinement; more sweeps cannot settle all of them. It makes no new solve,
physical measurement or arbitrary larger-size request. One attempted read of an
absent historical timing key is refused and corrected by reading its parent;
this remains in the original error history.

Independent receiving disables state loading, solving and recomputation of the
new comparison. The completed role reopens 181 public files; its comparison
matches every independently checked vacuum branch exactly, all three report
links exist, and seven current scientific/ledger files remain unchanged. This
qualifies one useful retained-evidence judgment, not general autonomous execution
of the proposed refinements, blind discovery or an accurate bulk T result.

Ordinary G0/G1 passes on the same source in 439.210 seconds. Together with
the 329 affected tests, independent Hu receiving and actual-role judgment,
this closes the selected final-observable precision increment. It does not
close all numerical release requirements or qualify the unresolved Hu T result.

## Retention and execution

Work key: `numerical-topological-release-cy64cg8g`. The qualified numerical
runtime is reused: Python 3.12.13, NumPy 2.5.1, SciPy 1.18.0, TeNPy 1.1.1,
h5py 3.16.0, PETSc bindings 3.25.4 and SLEPc bindings 3.25.1. Four numerical
threads are configured before imports. One serial qualification driver and
one passive observer ran in tmux on clean immutable source `27c24604`; no
new source checkout or physical state archive was copied. Both the compute
worker and passive observer have exited.

The work retains the affected-test and G0/G1 logs, original-Hu public receiving,
independent phase check, actual role and public report, failed reporting-attempt
log, qualification result and cleanup record. The original honeycomb and
compression studies retain all states, science and their own producing-source
scopes. No new model campaign or prospective physical phase claim is made.

After the role exits, 62,691,304 bytes of byte-checked duplicate task staging
and duplicate first-attempt context are removed. Inputs remain in each completed
study. All original scientific evidence, source Git revisions, the reused
runtime and the small failed-attempt log remain. The role's 181-file public read
and all three report links pass again after cleanup. The stored analysis also
retains its corrected non-scientific timing-key read error.

## Next release work

1. Review the remaining measured S/spin/dimension-to-target comparison gap,
   preserving explicit conventions, all unresolved branches and target isolation.
2. Use the resulting evidence to select only missing consequential accuracy,
   state-refinement or stopping decisions for actual-agent tests. Reuse valid
   Hu/Xiao and small-ED controls; do not prescribe all quantities on every size.
3. Close the supported version only when the listed extraction and judgment
   requirements have evidence. Record unresolved physical models separately
   from unfinished numerical capabilities.
