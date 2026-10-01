# Numerical E2E and precision corrections

This numerical-only increment starts from main `5ca520ce` and the prior local
precision corrections, then receives merged main `eba28b05` before publication.
It repairs computational validity, measurement comparison
and operational continuation. It does not turn physical agreement thresholds
into numerical correctness, loosen eigensolver residuals, prescribe a target
TQFT, or close fresh six-case release acceptance.

The received theory changes include shared exact-algebra and execution helpers
used by category interpretation and numerical comparison. Their affected public
consumers are checked separately. The actual agent episodes below remain bound
to their original clean computational source `8ad1e885`; receiving newer source
does not rewrite their provenance or claim that those episodes were rerun.

## Scientific changes and concrete controls

- #114: same-state overlap comparisons include normalized physical-contraction
  precision independently of empirical observable agreement. Actual retained Hu
  honeycomb HCB measurements with a roughly `9.4e-13` contraction discrepancy
  remain comparable; inconsistent Grams remain rejected.
- #122: projection diagnostics distinguish unresolved cancellation-scale
  precision from resolved leakage. Raw projected matrices and uncertainty remain
  available; a true leaky operation is not relabelled as a reliable action.
- #123: ill-conditioned MPS coordinates previously amplified fourth-order
  purity-cache cancellation. Construct an orthonormal working MPS basis when
  the candidate Gram differs from identity beyond roundoff; retain the original physical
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

#110, #116, #118 and #119 receive general-role behavior qualification in addition
to tool repairs. The role exposes actual restored costs and current authority,
distinguishes meaningful waiting from indefinite postponement, and describes
retained-state cut routes without requiring a rotational symmetry for S overlap
interferometry. DMRG refinement is tied to the intended observable and observed
uncertainty, not a universal variance gate, a preset size ladder or target answer.
Focused agent questions keep the next scientific action open.

## Responsibility boundaries after independent review

PR #138 review reproduced three defects and an additional recovery-fixture
defect. The corrected paths have the following owners; these responsibilities
reuse existing functions and do not introduce a precision or resource manager.

| Boundary | Corrected behavior |
| --- | --- |
| Retained evidence → current consumer | Check original bytes, then deterministically convert the retired modular-overlap option in a small JSON view. Reopening and comparison share this mapping. Preserve original numerical input precision and source interpretation; do not requalify historical results or copy states. |
| Physical candidates → MES objective → minimum | Construct a stable orthonormal native working frame before the quartic cache. Optimizer stopping, curvature resolution and independent direct contraction retain their existing meanings. Report minima in original coordinates. |
| Pending request → dispatched grant → completed evidence | Admission and inspection share the effective-ceiling calculation. Pending inspection sees current trusted authorization; dispatched inspection retains the dispatch authorization and actual grant. Archived collections retain actual allocation/cost evidence without requiring their retired producer. |
| Provider inference → research supervision → durable execution | The recovery fixture disables its inner provider retry so injected faults reach the intended research-loop owner. Existing real C tests verify retry and collection of the same job. No production retry policy changes. |

The MES counterexample is a two-dimensional product-state span: every ray has
zero entropy across the selected cut. The reviewed head labelled three attempts
as isolated minima. The repaired representation retains none, including real
and complex changes of candidate coordinates. Positive controls keep true
shallow minima, with tangent curvatures down to approximately `2e-8`, in both
orthonormal and nonorthogonal coordinates. Their comparison uses the reported
binary64 curvature resolution; no fixed physical curvature cutoff is added.

A native control also reuses the Hu honeycomb HCB 32-site states. Across three
coordinate conditionings, both entropy minima remain at approximately
`1.66587513` and `2.12838811` nats. For the two cases newly requiring a native
working frame, cache preparation rises from about 0.25 s to 0.90 s and complete
MES time from 3.6–3.7 s to 4.0–4.1 s. The already-rebased case is unchanged at
about 4.3 s. These are same-environment path timings, not universal performance
claims. The existing superposition estimate covers the working states.

An actual `eba28b05` producer generated native two- and three-cut observations
with `tolerance=0.1`. The repaired public consumers reopen them, prepare text
history, compute current overlaps, compare, and reopen the subsequent history.
Original files retain identical hashes. Comparison records distinguish the
original `0.1` input precision from the new `1e-7` input check. No new DMRG run
is needed to compare saved measurements. Separate public controls cover an
updated ceiling before retry, unrestricted authorization, dispatched grants
and terminal inspection. The three real persistent-job recovery variants
(dense, iterative and waiting for resources) all reach the outer retry and
finish with the original job identity.

Scientific stages stay separate: Hamiltonian construction and state accuracy,
low-energy/geometry evidence, measurement computation, and refinement or
physical interpretation. A numerical measurement failure does not implicitly
rerun a state solver. Historical conversion does not strengthen scientific
evidence; operational continuation does not decide a phase. These repairs
therefore require focused native and composed-path tests, while #136 remains
the separate fresh autonomous six-model release obligation.

Final repair validation passes 271 scientific measurement tests and 301
execution, handoff and partial-study tests, plus 21 recovery/composition
controls and TypeScript compilation. Additional controls preserve `null` as
the absence of a caller ceiling, check inspection both before retry and after
dispatch, and exercise the flat native MES span in real and complex coordinates.
The actual old-producer and native Hu probes above are separate from those
unit suites. Logs, probe scripts and compact results are retained in work unit
`numerical-pr138-boundaries-20261001`; temporary old-source copies and ordinary
test studies are cleaned, and original Hu states remain with their owners.
The final commit's native G0/G1 push result is recorded on the PR.

## Actual focused agent qualification

Three separate episodes run on clean, immutable source `8ad1e885`, using the
same general numerical role and the qualified native runtime. These are focused
research questions, not a fresh six-model phase campaign. Model names, expected
TQFTs, desired next parameters, cut recipes and desired conclusions are absent
from agent inputs. Historical studies retain their original observations;
these are informed continuations, not independent replications. Every episode
finishes normally, every submitted job is collected, the source remains clean,
and the final public scientific reader reopens the complete result.

| Control | Agent's actual work | Result and scope |
| --- | --- | --- |
| Existing checkerboard HCB evidence | No new eigensolve; two complementary 4×5 MES cuts, complex overlap, matched 4×4/4×5 local-algebra and one-body observations | Seven new measurements in 731 s of agent research; four repeatedly found minima per cut. The overlap magnitudes are approximately 0.495–0.507 and the finite Gram defect is 0.0401. The agent retains a plausible four-sector hypothesis while keeping local distinctions, TEE, labels and the unavailable T operation unresolved. |
| Small Hu fermion reliability | Complete 816-dimensional fixed-charge ED reference and two deliberately limited native MPS supplied; agent chooses three warm-start refinements: bond 4 with more sweeps, bond 32, then more sweeps at bond 32 | Three solves and 15 measurements in 707 s. State fidelity, complex products and fixed-region entropies distinguish sweep drift from bond error and measurement accuracy. Final product differences are below `4.9e-9`, and measured entropy differences below `7.3e-8` nats, against the unchanged ED reference. |
| Continued native measurement with an overestimate | Agent receives one completed comparable variance job and the same unstarted second request with a deliberately conservative 2 GiB inherited estimate; current authorization is explicitly supplied | The agent combines the 363 MB native preflight with the comparable 264 MB sampled peak, records its reasoning, and revises the original unstarted job to 512 MiB. It completes in 3.27 s at 258 MB sampled RSS. No scientific settings or job identity change. Nine total measurements and a justified negative assessment of the poor MPS finish in 557 s. |

The DMRG episode demonstrates a consequential distinction: energy error near
`1.5e-9` coexists with entropy errors around `4e-5` nats. The agent measures the
observables before declaring its chosen accuracy achieved. It recognizes the
fixed-charge Schmidt-rank bound, avoids an arbitrary bond ladder, and stops
after three of eight available solves. Actual solve jobs take approximately
9, 17 and 17 seconds; the longer episode times include inference, evidence
inspection and final assessment. It does not demand machine-spacing physical
agreement. The no-new-solves control instead recognizes inadequate MPS and
concludes that more measurements cannot repair them. Neither finite reliability
question is promoted to a thermodynamic or TQFT verdict.

The retained-state episode explicitly evaluates the previously missed
rectangular-cut route; it does not require C4 symmetry to measure those overlaps.
Its phase-fixed two-cut matrix is not silently identified with S. A possible
third cut is considered with its transverse-width and labeling limitations,
rather than declared geometrically impossible. It keeps all physical branches
and does not infer T from a direct S rotation. This qualifies useful follow-through,
not complete positive classification of that benchmark.

Request mistakes remain visible: three in the first episode, three in the
second, four in the third. They concern exact JSON navigation, using the
persistent estimator for direct ED-overlap work, a connected-product selector,
and combining a review interval with an existing-job estimate revision. Each
recovers through the existing error guidance without corrective researcher
hints. None loses a job, changes science, or becomes a physical nonresult.
The interface qualification is recovery and completion, not a claim that an
LLM will never issue an invalid call.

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

An additional 89 translation-sector, conserved-sector, low-energy and partial-
study consumer tests pass. The actual retained HCB same-frame comparison also
replays successfully with both original Gram-source choices. G0/G1, the task
ledger and lifecycle inventory pass. Changed Markdown links and outgoing
privacy are checked before publication.

After receiving main `eba28b05`, all 199 category-input, TQFT-interpretation,
study-handoff and numerical-precision tests pass in 142 seconds. This checks
the shared-helper changes through actual consumers. No numerical production
file changed during this merge; the common push gate also checks the final
submitted head. Canonical task notes are replayed after main's ledger prefix
through the existing writer.

The old continued six-model campaign is diagnostic
input, not six fresh clean-head releases. #136 remains the distinct autonomous
release acceptance obligation; it must use fresh physical-only inputs on one
clean qualified source and examine the complete trajectory and final consumers.
Independent focused development does not wait for a long E2E to finish.

The implementation and focused qualification are ready for independent PR
review. #136 stays open: these three controls neither replace its six fresh
physical-only autonomous studies nor establish universal positive extraction.
The completed benchmark evidence, adverse results and operator/agent decisions
are retained with their actual scope. No new category matching, physical
transport implementation or resource-management service is added.

The retained work unit contains preparation records, clean source identity,
native cache comparisons, test logs, three complete agent trajectories and
public-reader qualification records. Original Hu states remain referenced in
their existing owners. New small fixture states and collected measurement
evidence remain available for independent review; ordinary test temporary
directories have been cleaned by their fixtures. No computation or observer
is left running after these focused episodes complete. Runtime environments
are reused. C retains the private frozen inputs needed by its jobs under their
existing owners; the research sessions reference historical scientific states
without making another copy of the whole study.

## Numerical contribution to the joint P1-R discussion — 2026-10-01

This reviews the theory handoff's scale-decision section at `15b11b4b`, the
full-chain replacement plan at `da943193`, and numerical implementation on
merged main `2dd53d46`. PR #138 is merged; its tree equals independently reviewed
`3129a1ad`. The six fresh autonomous studies required by #136 are running on one
clean immutable merged source. Their acceptance remains open. Neither theory's
earlier semantic review nor numerical repair tests establish that acceptance.
This note changes no release constraint, implementation or other owner's work.

The handoff correctly distinguishes a missing contraction plan from proof that
a smaller architecture is impossible. Its recorded 453-source /221,957-line
census precedes this numerical merge; it is not a new count of the combined
head. The 300-source /120,000-line requirement remains the approved constraint.
No numerical source saving is established here. Meeting it requires a sufficient
joint plan or an explicit reviewed change to scope/constraints; assigning a line
quota to one owner, relabelling tests or removing scientific checks supplies
neither. The five structural P1-R conditions still need actual consumer evidence.

### Numerical responsibilities to preserve

| Responsibility | Current implementation and boundary |
| --- | --- |
| Physical action and states | The public lattice interpreter and common ordered local products feed `dense_reference`, `low_energy`/`slepc_solver` and `mps`. Standard libraries supply linear algebra and DMRG. Construction, returned-state accuracy and lowest-state coverage are different claims; ED and MPS representations are not interchangeable storage copies. |
| Low-energy and finite-size evidence | `spectral_window`, `spectral_guard`, `finite_size` and the numerical program retain candidate subspaces, coverage, splitting, external gaps and geometry. The agent selects useful refinements from observations; category rank must not prescribe its answer. |
| Topological measurements | `observables`, `topological_observables` and `mps_observables` own entropy/TEE, MES and supported physical modular operations. Shared definitions and backend-specific contractions have distinct purposes. Computational precision, finite-size uncertainty and target agreement stay separate. |
| Scientific research | `numerical_program` and its common role expose physical inputs, experiment/measurement tools and retained evidence. The numerical agent chooses sizes, parameters, reuse and stopping; it does not receive the hidden category target or own category classification. |
| Execution and supervision | `numerical_jobs` bridges the study to minimal C in `numerical_execution`. Pending requests, dispatched grants and completed evidence have different lifetimes. Resource estimation serves safe coexistence; transport failure and resource waiting are not scientific refutations. |
| Retention and downstream use | `numerical_storage`, `study_handoff`, the numerical retained-result readers and `resource_read` own evidence location, reopening and operation-local checks. Full-chain comparison relates checked observations to separately supplied predictions. A new agent invocation does not imply a new scientific-state copy. |

These are responsibilities, not a proposal for more layers or one module per
row. Relevant PR #138 replacements are recorded above: one historical request
conversion for consumers, stable MES working coordinates, shared effective
authorization and existing inference recovery. They are correctness outcomes,
not evidence that every remaining owner can be retired or that the whole-chain
refactor is complete.

### Findings and bounded follow-through

**F-R2 is a real consumer gap.** On `2dd53d46`,
`lattice_task.prepare_lattice_task` still calls `interpret_category_input` with
the profile alone, and `research_loop` exposes a supplied interpretation or
profile, without forwarding the matrix witness and operation budget. Full-chain
should connect those explicit inputs to the existing producer. Numerical
co-review should check S/twist orientation, dimension and TEE conventions,
geometry qualifications and typed unavailable outcomes at comparison. The blind
numerical role must remain independent of those target predictions. This needs
focused actual task/Worker/comparison controls, not another six-model campaign
merely to qualify transport.

**F-R3 needs measured responsibility selection.** The current public reader
already creates an operation-local `checked_reader`; independent operations
check their own sources. A dynamic probe reopens the actual fresh ordered-Ising
endpoint on `2dd53d46`: 45 metadata resources, four retained ED archives totalling
286,305,170 bytes, each archive read once, and about 0.28 seconds for the whole
reopen. It also records 50 metadata paths read twice, adding 8,066,310 bytes;
the dominant pattern is streaming inventory validation followed by payload
consumption. That is a concrete inspection candidate, not evidence of a large
bottleneck or permission to cache mutable evidence across operations. Trace the
remaining comparison consumer before deciding whether ordering or reuse can
remove repeated work without retaining unnecessary payloads. This probe does
not close F-R3, exercise MPS or establish universal read costs.

**F-R4 must preserve distinct lifetimes.** Scientific responses, accepted
checkpoints, pending C jobs and inference transport state are not redundant
because they describe the same research episode. Current reconnection restores
collected jobs from retained evidence without requiring retired producers and
reconnects pending jobs to their actual execution owners. Any consolidation
must preserve the next action after export, producer retirement, interruption
and reconnect, including collected solve plus pending measurement. Reuse the
existing composition controls; do not reopen the storage redesign or add a
second scheduler merely to reduce representations.

The numerical work order is: continue #136's independent scientific acceptance;
co-review the affected F-R2 quantities when its consumer change is concrete;
support bounded F-R3/F-R4 traces and qualify only demonstrated replacements;
then check changed shared consumers on the combined candidate. Routine focused
work does not wait for the long campaign, and a local interface change does not
invalidate every unchanged scientific computation. A change to actual state,
measurement or autonomous decision behavior requires appropriately new evidence.
Whole-repository P1-R completion still awaits the joint structural/scale decision.

The probe records and original endpoint remain in work unit
`numerical-post138-e2e-20261001`. No states, environment or source checkout were
copied for this review; the E2E source and theory worktree are unchanged. Only
this existing numerical report and the task note are updated, without remote
publication or a new tracking system.
