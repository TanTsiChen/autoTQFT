# Numerical E2E and precision corrections

This numerical-only increment receives main `5ca520ce` and the prior local
precision corrections. It repairs computational validity, measurement comparison
and operational continuation. It does not turn physical agreement thresholds
into numerical correctness, loosen eigensolver residuals, prescribe a target
TQFT, or close fresh six-case release acceptance.

## Scientific changes and concrete controls

- #114: same-state overlap comparisons include normalized physical-contraction
  precision independently of empirical observable agreement. Actual retained Hu
  honeycomb HCB measurements with a roughly `9.4e-13` contraction discrepancy
  remain comparable; inconsistent Grams remain rejected.
- #122: projection diagnostics distinguish unresolved cancellation-scale
  precision from resolved leakage. Raw projected matrices and uncertainty remain
  available; a true leaky operation is not relabelled as a reliable action.
- #123: ill-conditioned MPS coordinates previously amplified fourth-order
  purity-cache cancellation. Construct an orthonormal working MPS basis only
  when the coefficient conditioning warrants it; retain the original physical
  Gram, report final coefficients in the original coordinates, and directly
  check candidate minima. Measured MES minima are not orthogonalized.
- #124, #126–#129: source-state validity, optimization stopping, cached/direct
  purity agreement, projective curvature and finite MES overlap have separate
  numerical meanings. Standard SciPy optimization remains the optimizer.
  `modular_s.overlap_tolerance` only labels finite overlap defects; it cannot
  alter source rank, normalization, phase anchors or the small overlap solve.
- #130: remove the assumed trace-distance entropy-continuity allowance from TEE
  producers and consumers. Retain actual entropies and finite subtractions;
  state accuracy, geometry and refinement remain scientific evidence.
- #133–#134: restored collected jobs expose their retained costs without reopening
  retired producers, and stop/cancel accepts explanatory review notes. Routine
  review scheduling remains distinct from a stop or cancellation.

The native cache qualification uses the actual 32-site Hu HCB variational MPS
pair. Reparametrization changes no physical span or target entropy. At Gram
condition numbers approximately `4e4` and `4e6`, the old cache loses the lower
minimum. The repaired cache retains both minima, with Renyi-2 entropies about
`1.66587513038` and `2.12838811477`; cached/direct agreement is approximately
`1e-13` or better. Well-conditioned complete search time is unchanged at about
3.9 seconds. Rebuilding the working basis adds about 0.7 seconds in the two
adversarial cases and avoids another state solve. These variational input states
are measurement controls, not a new ground-space or phase certificate.

## Construction boundary and a rejected implementation

#132 installs an absolute `1e-10` maximum-entry check of the unmodified explicit
`H-H†`, independently of solve quality. Frobenius diagnostics and any pairing
correction remain accounted for in operator error. Exact non-Hermitian model
definitions remain refused; matrix-free compilation retains its exact product
proof and conversion diagnostics without constructing a dense matrix.

For #131, already-real double arrays avoid an imaginary scan. Numerical residue
uses an absolute `1e-12` entry/local-product scale, without normalizing by a
large real Hamiltonian background. Known nonzero imaginary physical action
remains complex, even below that scale. Unresolved exact reality may use the
cheap represented-action bound, with discarded residue included in operator
error; an inconclusive bound retains complex arithmetic. All kernels remain
float64/complex128.

An initial implementation applied the absolute threshold even to proved
physical imaginary couplings. Actual small-scale MPS variance controls exposed
its error: a `1e-12` Hamiltonian scale with a large constant offset lost meaningful
variance. That implementation was rejected. An absolute threshold cannot by
itself distinguish an arbitrary choice of energy units from floating residue.
The retained regression, local imaginary term in a large real background,
complete small spectra and a 65,536-dimensional matrix-free action qualify the
corrected boundary. Requested state/energy error checks are unchanged.

## Execution and research boundaries

#115 uses the existing trusted numerical connection for an explicit operational
authorization update. The agent receives current ceilings and their update
reason through `describe`/`inspect`; immutable historical resource prose is not
rewritten. Pending jobs use explicit updated ceilings without replacing their
request or science. Already dispatched grants remain unchanged. Observing a
larger host does not create permission. This is not a research-agent tool.

#135 extends the existing paced inference recovery across intervals with no
pending jobs: before first submission and after collection, before analysis.
Native transient failure codes retry; quota, authentication and unknown failures
return an actionable retained operational status. Explicit interruption and a
valid pause remain pauses. No accepted job is restarted, cancelled or duplicated
by inference recovery. Real Worker/host controls use injected failures; these
are lifecycle tests, not autonomous scientific research.

#110, #116, #118 and #119 require general-role behavior qualification in addition
to tool repairs. The role exposes actual restored costs and current authority,
distinguishes meaningful waiting from indefinite postponement, and describes
retained-state cut routes without requiring a rotational symmetry for S overlap
interferometry. DMRG refinement is tied to the intended observable and observed
uncertainty, not a universal variance gate, a preset size ladder or target answer.
Focused agent questions keep the next scientific action open.

## Validation and remaining acceptance

Qualification evidence is retained under work unit
`numerical-e2e-corrections-20261001`. Small controls clean their temporary studies;
actual original Hu states remain in their existing owners and are referenced,
not duplicated. Source and runtime are recorded for each work unit. No local
authentication profiles or machine capacity become repository defaults.

The integrated numerical suite passes 394 tests, the execution/storage suite
passes 267, and the final operational-authorization suite passes 56. Construction
and native MPS controls pass 134 tests; the completed construction-boundary module
passes ten tests, including the subsequently added unresolved-reality control.
TypeScript compilation, 17 paced-recovery controls and five actual DSH/Worker
controls pass. The latter exercise a retained pause, persistent C execution and
inference outages before submission and after computation. Overlapping suites
are not summed into a count of independent tests.

Focused agent outcomes are recorded at the final publication checkpoint.
The old continued six-model campaign is diagnostic
input, not six fresh clean-head releases. #136 remains the distinct autonomous
release acceptance obligation; it must use fresh physical-only inputs on one
clean qualified source and examine the complete trajectory and final consumers.
Independent focused development does not wait for a long E2E to finish.
