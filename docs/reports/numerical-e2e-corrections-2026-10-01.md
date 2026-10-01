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

## Fresh E2E interface findings — 2026-10-01

The fresh toric episode on `2dd53d46` exposes genuine composition and usability
problems. Its eight refused requests and one unavailable action were corrected
by the agent; this does not make the interfaces satisfactory. In particular,
manual coefficient copying should not be required to perform a supported
measurement on an already retained physical state.

A focused public Worker probe reuses that episode's original MES and product
measurements as bound history. `measure(kind=products, mes_bases=...)` is refused
with the generic support-selection error. Selecting the same original ED frame
and explicitly supplying the saved coefficients succeeds and reproduces the
original product records exactly. No new solve is permitted or performed;
temporary task/session data are removed. `interface_probe.py` and its compact
result are retained in work unit `numerical-post138-e2e-20261001`, referencing
the existing state owners. This is an actual public ED/history reproduction;
native MPS has the corresponding restrictive validation branch, but its
end-to-end reproduction remains a separate qualification task.

The common tool description advertises a choice of retained state sources,
including MES. Kind-specific validation accepts MES for overlap/actions while
rejecting products; MPS products also lack the ED explicit-coefficient workaround.
The current MES reader additionally requires a boundary cycle even though an
ordinary product expectation needs no torus-cycle declaration. The remedy should
separate physical-frame resolution from the selected measurement's premises,
using existing retained sources rather than adding a state registry. Preserve
original coordinates, finite Gram matrices, source quality and source evidence
through estimation, direct/detached measurement, collection and historical reads.
Qualify ED and native MPS, including complex/nonorthogonal candidates and a
changed source artifact. Do not fix only the initial request validator.

Other observed obstacles have different meanings:

- A TEE region denotes a set of physical factors. Rejecting `[6,1]` while
  accepting `[1,6]` adds a representation obstacle. Canonicalize region sets at
  the request boundary without changing graded contractions or historical bytes.
- Gate-factor order determines the matrix's tensor coordinates. Preserve an
  explicit convention; never silently sort factor indices without the required
  corresponding matrix transformation. The existing schema describes action
  order and permutation direction but does not clearly expose this increasing-
  support requirement. Any broader ordering support needs graded controls.
- Run-resource paths and local operator IDs should be discoverable directly
  from producer outputs and errors. The observed wrong-path and `h0/o0` versus
  `o0` calls warrant inspecting that join, without making the reader guess
  aliases or adding another catalogue. For JSON selections, distinguish object
  keys, array elements and failed-result structure in actionable errors.

These findings justify focused interface work alongside the ongoing scientific
campaign. They are not solved by adding model-specific instructions or asking
the agent to memorize more exceptions. The initial reproduction changed no
production source or running role. The local repair below is separate from the
campaign, which stays on its original frozen head. Observed recovery preserves
scientific results; final #136 acceptance and follow-up interface qualification
retain their separate scopes.

### Closed-issue review and local composition repair

[Issue #119](https://github.com/TanTsiChen/autoTQFT/issues/119) is reopened: its
original selector/discoverability scope includes these post-merge failures.
The independently actionable repairs have cross-linked owners:
[MES sources, #139](https://github.com/TanTsiChen/autoTQFT/issues/139), and
[regions versus gate supports, #140](https://github.com/TanTsiChen/autoTQFT/issues/140).
Closed #116 concerns choosing useful retained-state research, rather than a
tool refusing that research. Closed #114 and #124 concern physical Gram
comparison and source-metric precision. Their repaired invariants remain
required controls; this review demonstrates no recurrence warranting reopening
them. General-role usability qualification stays in #119 and fresh six-model
release qualification stays in #136.

The local implementation uses the existing retained-source readers and
measurement consumers. Source resolution preserves original coefficients,
coordinates and evidence. The selected operation owns its supported source
count and physical premises: products and entropy need no modular-cycle claim,
whereas modular interpretations still require it. Native products contract
the original candidate matrices; native coherent-column entropy uses standard
untruncated MPS sums, one column at a time. Neither path reruns a state solver.
Finite nonorthogonality is retained, and projector averages use the actual
Gram metric. There is no additional state registry or provenance framework.

The same selected-state identity survives estimation, supported C execution,
collection, entropy comparison, historical reopening and an unavailable
contraction. A coherent MPS column does not inherit its bookkeeping anchor's
energy. Declared coefficients remain recorded even when the contraction fails;
computed metrics are added only after computation. Native products remain
direct contractions; persistent entropy and TEE use the existing C path.

New region requests canonicalize members without changing outer region order.
The same interpretation reaches estimation, saved requests and comparisons.
Gate matrices and operator words are not sorted. Invalid gate support order is
rejected before loading states or creating a C job, with the tensor-coordinate
convention stated in the error. Historical evidence bytes and the existing
physical-action convention identifier remain unchanged.

Focused validation now includes:

- 145 operator/topology/native-MPS controls and 205 program/C consumer tests
  passed. The latter include actual estimation, submission, collection,
  comparison, reopening and a next measurement through bound history. Two old
  tests were updated for early gate-order refusal while retaining controls for
  actual numerical-operation failures and successful correction.
- Complex nonorthogonal candidate coordinates and selected rays agree between
  native MPS and independent dense contractions for products, connected and
  projector means, entropy and TEE. Spin and graded-fermion region permutations
  preserve the physical result.
- Four final composition/recovery controls passed after retaining selected-state
  identity before potentially unavailable contractions. Existing changed/missing
  MES source and stale-job controls remain part of the consumer run.
- A public replay of the original toric E2E's retained MES now computes products
  directly, with maximum difference `4.44e-16` from its manual-coefficient
  reference. It performs zero new solves, reopens successfully and removes its
  scratch task. This is a focused retained-state replay, not a new autonomous
  scientific qualification.

Source changes remain local and unpublished on
`fix/numerical-measurement-composition-20261001`. The complete development push
gate passed, including the common Worker and research joins and scientific
kernel; this is not release qualification. Compact probes and logs remain in work unit
`numerical-post138-e2e-20261001`, without duplicate retained states or an extra
environment. The live campaign's source remains clean at `2dd53d46`. Its second
interacting-model episode has resumed valid operational pauses using the latest
checkpoint and original C jobs; this does not change its scientific inputs or
establish a final phase conclusion.

### Trajectory-led interface boundary review

This work unit traces the running HCB study's failed calls before changing
the interface. Its purpose is reliable composition of retained numerical work,
without new scientific parameters. Waiting for that long study, or starting the
two remaining old-source models, would not qualify the demonstrated defects.
The unit ends with real collection/continuation controls and focused common-role
use on frozen repaired source. The remaining two autonomous studies then use
that source. Mixed-source episodes are not fresh common-head acceptance for #136.

The first seven HCB invocations show distinct causes:

- Immediately after a successful solve collection, the response provided only
  execution provenance. The agent guessed a nonexistent `summary.json`, then
  recovered through `describe` and the actual scientific record. Collection now
  returns the existing bound record reference, including on repeated and
  restored collection. Measurement collection similarly retains its reference.
- Several `keys_only` batch reads selected an energy scalar, an attempts array
  or a quality label. The old refusal did not identify the offending selection.
  The shared reader now reports that exact path and actual JSON type, without
  returning a partial successful batch or interpreting the data.
- Guessed child fields and a guessed log byte offset were refused correctly.
  Navigation now identifies the actual parent type, and log guidance separates
  the complete-line cursor from a text offset or reported file size. Text and
  binary entries are explicitly distinguished in the existing catalogue.
- One charge request supplied 33 rows for 32 factors. The rejection protected
  the physical model, but did not explain that mismatch. The charge-coordinate
  owner now validates and reports the instantiated layout for both operator
  conservation and sector planning. It does not choose charges or repair a row.
- An `ed_overlap` call to the persistent estimator recovered through direct
  `measure` using the existing actionable error. That route was already stated
  in the estimator schema; it does not justify a second execution router.
  Premature collection likewise remains refused while owned processes run.
  Pause evidence now names an unregistered reference instead of a generic error.

HCB has not reproduced the separate MES-source or region-order refusals from
the toric episode. Those repairs retain their independent #139/#140 evidence.
Operational mistakes are not source-state errors, failed physical measurements
or evidence against a phase.

The resulting ownership stays explicit:

| Boundary | Owner and meaning |
| --- | --- |
| Locate/read | Existing text catalogue and JSON reader expose exact references and structure; no scientific interpretation. |
| Select physical input | Geometry, charge and retained-source readers validate the supplied coordinates and state identity; no automatic source replacement. |
| Measure | The selected contraction owns region/order conventions and required physical premises; ordinary entropy/products do not inherit modular-cycle requirements. |
| Execute/collect | C owns execution status; the numerical adapter exposes the accepted scientific records. Neither claims convergence or changes a measurement. |
| Interpret/choose next work | The numerical agent assesses state quality, finite-size evidence, observables and further effort; a tool refusal is not a phase verdict. |

No new registry, dynamic-tolerance manager, resource admission layer or
model-specific role instruction is introduced. The running HCB source and jobs
are unchanged; only unstarted old-source launch records are held privately.

The boundary suite exercises 322 program, persistent-job, charge, matrix-free
and shared-reader controls. The first run exposed two consumer details: an
unknown-resource error must not echo arbitrary outside paths, and the existing
catalogue test must check the added text/binary tag alongside the unchanged
array binding. After correction, all 98 program tests pass; the other 224 passed
in the complete run. Seven final actual collection/continuation controls also
pass, including native MES entropy/TEE, repeated measurement collection and
archived collections with retired producers. Returning a collected reference
does not decode a large measurement payload, load states or hash them again.
The complete G0/G1 development gate and TypeScript build also pass. These are
implementation checks; actual common-role qualification has the narrower scope
recorded below.

### Qualified repaired source and remaining studies

The focused episode uses clean immutable source `a0e2f170` and the common
numerical role. Its question asks about local distinguishability, entanglement
of existing entropy-minimizing rays and sensitivity to region choice. It gives
no method-call recipe, desired numbers or corrective hints. Original toric
evidence is available as bound history, so this is an informed continuation,
not an independent blind phase test. No new state solve is allowed or attempted.

The agent directly selects saved MES rays, performs six measurements and four
same-ray region comparisons, and completes in approximately 605 seconds with
zero request errors and every submitted job collected. The six C computations
each take 0.55–1.03 seconds; the episode time includes evidence reading,
inference and assessment. Public reopening and report generation pass.

The measured onsite projections have norms at most `2.1e-11`. Star and plaquette
projections reproduce the retained Gram matrix, with maximum norm defect
`1.5e-15`; the rays are not silently orthogonalized. Both complete microscopic
patches give a finite seven-entropy subtraction of `ln(2)` for all four rays.
Removing one edge gives zero. Independent stabilizer expectations check those
results. The agent correctly treats the undersized control as region sensitivity,
not evidence against intrinsic order, and distinguishes winding operators from
local symmetry-breaking probes. This qualifies the repaired ED source-to-
measurement-to-comparison path and useful interpretation of this focused
question; native MPS has the composed numerical controls above, with further
autonomous coverage supplied by the remaining studies.

The original HCB study has meanwhile finished on unchanged `2dd53d46`: 16 solve
attempts, 62 measurements, 21 size/refinement analyses and all 37 C jobs collected.
Its completed analysis and report reopen through the repaired public consumers.
It favors a finite gapped two-sector intrinsic-order interpretation while
retaining unresolved thermodynamic gap, region-dependent entropy subtraction
and conditional modular branches. It does not force a vacuum label from an
expected category. The omitted `modular_interpretations` field is intentional
because no vacuum branch is selected; the raw complex candidates remain bound.
This is different from losing an already selected scientific output at delivery.

The previously unstarted checkerboard HCB and honeycomb fermion studies now
use `a0e2f170`, serially, with fresh anonymous physical-only inputs and the same
general research question. Their input bytes equal the held original tasks;
no old states or conclusions are supplied. The earlier four studies retain
their original source identity. This mixed-source diagnostic campaign does not
close #136's fresh common-head six-model release obligation, and the three
interface issues remain open pending publication and independent review.

Compact qualification results, the focused trajectory and its public-reader
report are retained in work unit `numerical-interface-qualification-20261001`.
The new scientific studies use independent output roots and the existing shared
execution pool. The environment is reused; original states stay with their
owners. No new full-state copy, source registry or resource manager is needed.

### Tolerance naming versus observed interface failures

The subsequent audit compares actual tool calls and returned errors in 15
pre-#138 invocations (the campaign originating at `999e00a4`, including its
pre-#138 continuations) and ten completed fresh invocations on `2dd53d46`.
The campaigns differ in work performed, continuations and several code changes;
this is a causal trace of concrete failures, not a controlled naming A/B test.

| Matched model | Earlier numerical calls / refusals | Fresh numerical calls / refusals |
| --- | --- | --- |
| Toric | 146 / 5 | 145 / 8 |
| Honeycomb HCB, including continuations | 875 / 17 | 1,093 / 18 |

Earlier agents often distinguished the tolerance roles correctly. For example,
the HCB requests separately describe `1e-10` MES optimization, `1e-3` resolution
of finite overlap effects and `1e-5`-nat ED/MPS entropy agreement. Its later Gram
comparison refusal is an implementation defect, not evidence that the agent
confused physical agreement with contraction consistency. It retained the
failure instead of loosening the comparison until it passed.

There were also genuine old parameter-scope mistakes. HCB continuation
`run-003`, events 18535/18587, supplies unsupported `ed_overlap.tolerance=1e-7`,
then removes it and explicitly keeps the same number as an analysis criterion.
The fermion initial episode similarly supplies an unsupported `1e-6` option.
The common measurement schema advertises a union of options while this kind's
validator accepts only a subset. This discoverability problem predates the
rename and is not evidence of a wrong numerical result.

The substantive public rename in #138 is modular overlap's `tolerance` to
`overlap_tolerance`; most existing scoped names remain unchanged. All six
earlier and ten fresh direct `modular_s` calls omit that optional setting.
There is no observed use of the retired name in the fresh trajectories. These
episodes therefore do not establish either an autonomy benefit from the rename
or a rename-induced failure. The separately tested implementation reason remains:
finite-overlap labeling must not also change normalization, rank, phase-anchor
and overlap-inversion precision. That code coupling is distinct from demonstrated
agent misunderstanding.

One concrete additional source of newer navigation errors is independent of
tolerances. Commit `10835c6db` replaces automatically returned object
`member_keys` with a paginated `keys_only` mode. The fresh episodes contain six
refusals when a batch applies that mode to an array or scalar, sometimes mixed
with valid objects. The bounded key-list motivation does not remove the extra
type-dependent choice imposed on callers. The repaired reader now identifies
the offending path and type; that recovery improvement does not by itself prove
the discovery interface is optimally simple. Old and new trajectories also share
the saved-MES products, region-order, missing-reference and cursor problems.

The resulting design decision is to keep computational precision and physical
interpretation separate, without attributing every interface failure to a
generic parameter name or renaming every native option. Existing kind-specific
options and directly returned references should be discoverable at their owner;
input errors should identify the actual unsupported field. Read navigation
should retain bounded structural discovery rather than shift unannounced schema
work onto the agent. Any further interface change needs a focused composed-path
check; these observations do not justify another full campaign or a tolerance
management system. No numerical default, production code or running source is
changed by this audit.

The audit script and selected event records are retained with the original
trajectories in work unit `numerical-interface-qualification-20261001`. No state
copy or new scientific computation is needed for this comparison.

### Focused interface follow-through

The next change repairs the two remaining interface obstacles identified above.
The supported measurement-option sets remain with the ED and native MPS
implementations. One small validator uses those sets to name the operation,
backend, unsupported fields and allowed public field names. Direct calls,
measurement estimates and C preparation use the same rule, before state loading
or job creation. No option is silently translated or discarded. A further probe
of the previous ED owner confirms that it silently ignored the MPS-only
`permutation_max_bond`; new ED calls now reject that ineffective option. Supported
requests keep their numerical results, precision and source bindings.

The existing JSON reader now supports structural discovery across objects,
arrays and scalars in one batch. Every selection reports `value_type`; objects
and arrays retain their member/element counts. `keys_only` returns paginated
object keys, or `[]` for values without named keys. This empty key list is
explicitly distinguished from the underlying value, which is read normally.
Array indices are not enumerated, large key lists stay paginated, and absent
paths still refuse the complete batch. The original resource bytes and bindings
are unchanged. No new reader tool, schema registry or tolerance controller is
introduced.

Validation follows the actual failure and its next consumer:

- Five focused tests first reproduce the generic option errors and mixed-type
  structure refusals. After repair they pass, including a real native DMRG
  state compared with complete ED, followed by corrected overlap measurement
  without another solve.
- A real C control refuses an invalid measurement without registering a job,
  then submits and collects the corrected entropy measurement, checks it
  against direct contraction, reads its mixed JSON structure, reopens the
  study, continues and repeats collection successfully.
- The 280-test public-consumer run passes 279 tests and identifies one stale
  assertion matching the old generic error. Updating that assertion to check
  the actual unsupported `qs` field makes its complete ED/MPS history control
  pass. All 111 execution, collection, continuation and handoff tests pass.
- All six original fresh-E2E `keys_only` type refusals are replayed against
  their bound original JSON bytes. Structure reads and subsequent exact value
  paging pass, including native MPS diagnostics and array-valued ED attempts.
  Missing-path errors remain errors. The separate large-reader controls cover
  9,360 object keys and a 100,000-element array without returning all indices.
  While these controls ran, the still-frozen fermion episode independently hit
  the same type refusal on a `null` precision diagnostic. The new reader control
  distinguishes null from empty containers and preserves its subsequent exact
  value; the running episode's source is unchanged.
- TypeScript compilation, the ordinary G0/G1 gate and privacy checks pass.

The tests are focused interface and composition qualification, not another
autonomous model study. They do not prove an autonomy improvement or close the
fresh six-model release obligation in #136. Existing scientific runs remain
on their original frozen source. Compact replay/validation evidence belongs to
the existing work unit; temporary test studies are cleaned by their fixtures.

During this local closeout, both remaining anonymous Hu episodes returned
normally on frozen `a0e2f170`, with retained analyses and no pending jobs. The
current public reader reopens both complete studies successfully (about 12.2 s
and 1.3 s). Their scientific conclusions and full trajectories still require
separate review; neither process completion nor readable evidence constitutes
six-model release acceptance.
