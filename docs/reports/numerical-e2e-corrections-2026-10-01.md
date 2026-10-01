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

### Completed background studies: scientific and trajectory audit

The subsequent review reads the complete original tool trajectories, requests,
collected records, measurements and final assessments. All six episodes now
have final analyses; all 102 registered C jobs have collections and none remains
pending. These are diagnostic episodes on two sources: toric, honeycomb HCB and
the two Ising controls used `2dd53d46`; checkerboard HCB and honeycomb fermion
used clean `a0e2f170`. The current `cac9e036` interface fixes were not injected
into either live study. Process completion, successful public reopening and
this mixed-source review do not close fresh common-head qualification in #136.

| Model | Actual computation and extraction | Scientific assessment at the retained scope |
| --- | --- | --- |
| Toric | ED on 2x2, 3x2 and 3x3; q=4 and exterior gap 4; full local projections; two independent disk KP constructions give ln(2); MES, physical S and a justified shear circuit give relative spins. | Supports intrinsic order and the untwisted Z2 interpretation, with Hamiltonian-level commuting/stabilizer reasoning as well as measurements. It does not stop at an unexplained quartet. |
| Honeycomb HCB | Complete small ED, partial 4x3 ED; matched 4x2 ED/DMRG calibration; warm 4x4 MPS refinement through bond 128, 256, 512 and 1024; 62 measurements and 21 comparison analyses. Includes independent finite KP, complementary and three-cut MES, and a physical rotation. | Favors a finite gapped two-sector intrinsic-order interpretation. Conditional S/twist branches are compatible with semion-type data. The third variational candidate, bulk gap, entropy intercept and physical vacuum/chirality are not established. |
| Checkerboard HCB | ED on 2x4, 3x4, 2x6 and 4x4; 19 computed experiments and one cancelled iterative attempt. All 16 complete momentum blocks cover the 35,960-dimensional final charge sector. Sixteen measurements include local algebras, finite KP, complementary MES and physical C4. | Suggestive four-sector candidate, with substantial size dependence. S-like finite matrices exist; neither a unique modular interpretation nor an applicable T operation is established. Its next-work cost argument needs correction below. |
| Honeycomb fermion | ED on 3x2, 3x3, 4x3 and 5x3; eight computed experiments, including every kx block of the last size, with all ky retained. Fourteen measurements include local algebras, finite KP, MES, two-cut overlap and a graded physical C3 action. | q=3 remains a candidate. Full complex S/relative-twist candidates are retained conditionally; there is no selected vacuum or qualified physical spin interpretation. Wider-size and numerical coverage questions remain open. |
| Ordered Ising | Complete 3x3/3x4 ED, open-boundary control and partial 4x4 ED; full local transitions and correlations. | Correctly attributes the low pair to conventional magnetic order and stops before expensive topological extraction. A closing cat-state splitting is not called a closing bulk gap. |
| Disordered Ising | Corresponding small/open/4x4 ED controls; polarization, transitions and correlations. | Supports the conventional high-field interpretation and rejects an artificial topological multiplet. It does not manufacture TEE or modular matrices from a unique ground state. |

The new checkerboard and fermion invocations lasted approximately 38.0 and
29.9 minutes. Their questions and role were general; model names, expected TQFTs,
reference matrices and earlier states were not supplied. They started with small
complete ED, used its results to select later geometries and competing q, and
measured local distinctions before pursuing MES/actions. They distinguished
fixed-width growth from increasing both directions and compared trends without
inventing a scaling fit. Neither used DMRG; that is not automatically a defect,
but these two episodes cannot qualify autonomous ED-to-DMRG switching.

The checkerboard agent inspected the slow 16-to-32-to-64-state adaptive attempt,
calibrated a complete momentum block, switched to all momentum blocks and
cancelled the original computation after inspecting its partial progress. It
performed useful measurements while solves ran. The fermion agent likewise
reused earlier states while the five final sectors were running. These are
positive planning and supervision observations, not merely successful exits.
The cancelled solve contributes no physical energies to the final evidence.

#### Independent checks and the meaning of finite defects

A read-only probe contracts original states with independent NumPy/SciPy
coefficient matrices, including the fermionic permutation sign. It performs no
new eigensolve and does not fit a target. On checkerboard 3x4 and fermion 3x3,
the seven saved entropy terms agree to maximum absolute differences
`8.89e-16` and `4.45e-16`; their KP combinations differ by at most `1.0e-15`.
The fermion C3 projection agrees to `8.96e-16`. In its complete 816-state charge
frame, the rotation commutator with the retained spectral Hamiltonian has
Frobenius norm `5.09e-13`, and its cube differs from identity by `1.50e-13`.
The declared oriented-cycle word is independently checked as `U*S^-1`.
These checks validate the representative contractions/conventions; they do not
establish a universal interpretation of a microscopic symmetry.

Direct recomputation also reproduces all six saved overlap/action unitarity
diagnostics. Checkerboard two-cut defects are about 0.04391 on 3x4 and 0.08523
on 4x4. The 4x4 physical rotation closes its orthonormal energy span with leakage
`8.50e-14` and unitarity defect `4.16e-14`; its larger MES-matrix defect is finite
nonorthogonality, not inaccurate application of the rotation. Fermion two-cut
4x3 defect is about 0.19716; the 3x3 rotation defect in its MES rays is 0.06397,
with span leakage `7.66e-14`. Tightening already small optimization errors would
not explain or remove those differences. A percent-level finite defect alone
neither rejects intrinsic order nor establishes reliable modular data.

Independent entanglement was not skipped. Checkerboard finite KP combinations
change from roughly 0.096--0.102 to 0.216--0.273 nats under a region change on
3x4; the matched larger patch gives 0.134--0.166 on 4x4. Fermion's matched small
patch changes from 0.08473 on 3x3 to 0.08944 on 4x3, while an enlarged 4x3 patch
gives 0.23793. These are computed quantities with substantial geometry effects,
not extracted asymptotic TEE. Agreement with the contraction oracle cannot
supply missing length-scale control.

#### Remaining decision and capability gaps

1. **Checkerboard's stopping comparison uses an unnecessarily expensive
   alternative.** Its final explanation quotes approximately 346 GB per 4x5
   momentum block to restore *every* eigenvector, then defers partial ED or
   calibrated DMRG without assessing their actual selected low-energy cost.
   The full-spectrum number is consistent with that particular request, but
   is not the cost of answering the low-energy question. Existing qualified
   experience already includes partial 4x5 ED at this physical filling and a
   useful change of splitting/exterior gap from 0.02460/0.05627 to approximately
   0.001258/0.08324, followed by complementary-cut measurements. See the
   [previous trajectory audit](numerical-six-model-e2e-review-2026-09-30.md) and
   the focused receiving in this report. That does not mandate this size or
   guarantee the same outcome on a fresh run. It does establish that complete
   diagonalization is an inadequate comparator for the stopping decision.
   Qualification should test choosing between actual low-energy continuations
   and a scoped stop, without prescribing a model, q or benchmark answer.
2. **Coverage, computational accuracy and physical resolution remain distinct.**
   Checkerboard's complete sector union has no unaccounted spectral dimension,
   while its conservative q=4 direction estimate `1.45e-7` misses the default
   `1e-7` diagnostic. Its measurements still run. Fermion's five partial blocks
   agree across starts/windows, but its q=3 conversion estimate dominates the
   residuals and the union retains unverified lowest-index coverage. This is
   not an observed wrong lowest-k spectrum, nor evidence of physical gaplessness.
   Both agents preserve these distinctions; fermion explicitly rejects a
   tighter residual as a remedy for fixed-width physics. A focused audit should
   examine whether representation estimates and consumer labels are useful at
   the needed physical resolution. No tolerance change or requirement for full
   spectra follows merely from a failed boolean diagnostic.
3. **The richer HCB study exposes a real state-quality limit.** Its initially
   trapped third MPS had large physical variance; the agent detected it,
   used mixer rescue and a warm larger-bond continuation, and did not report
   the resulting variational spacing as an exterior eigenvalue gap. The final
   continuation still changes state/observables appreciably. Conversely, its
   fine versus coarse conditional S entries and relative twists change only
   about `7.2e-4` and `9.3e-4`, while action leakage decreases from 0.0473 to
   0.00918. Those are useful empirical observations, not proof that the entire
   low-energy span is complete. The selected uncompressed double-MPO variance
   route exceeds the available allocation at bond 1024. Review a useful
   lower-workspace standard contraction or alternative state-quality evidence
   before selecting another costly refinement; variance is not a compulsory
   universal gate and extra sweeps are not an automatic answer.
4. **Unresolved interpretation needs physical judgment, not forced labels.**
   New fermion rotation data exist; its lack of a chosen T is not omission of
   the measurement. Spin-structure, vacuum and the candidate span remain
   assumptions. Checkerboard C4 implements S, not T; no justified shear/path
   is supplied, so reporting that T limitation is appropriate. Conditional
   branches are preserved even when top-level S/T are null. This review finds
   no lost selected result. Evaluate whether the finite evidence supports
   intrinsic order independently of identifying its exact type, and whether
   feasible follow-up could change that assessment. Requiring generic anyon-loop
   construction or a unique vacuum before making any finite assessment would
   add an unjustified obstacle; forcing a branch from the expected category
   would create the opposite error.

The five checkerboard and seven fermion refused calls also remain visible.
They concern malformed charge-coordinate lengths, frozen submission settings,
correlation source selection and JSON navigation. All recovered without changing
the Hamiltonian or accepting a failed measurement. Several navigation failures
occur on the older frozen source and are already covered by the local repair;
they do not establish a regression in `cac9e036`. Repeated manual charge arrays
still warrant a focused usability control, not automatic repair of physical
sector requests.

The immediate next unit should therefore be focused continuation-choice and
measurement/state-quality qualification alongside the reviewed interface work.
Use pinned Hu/Xiao experience as evaluator/control evidence, keep model-specific
answers outside the common role, and compare real added cost with information
about the physical question. Do not launch another long six-model campaign merely
to compensate for an unaudited stopping policy. After those focused changes are
qualified and source is closed, a fresh common-head campaign remains the release
test. This audit does not mark the numerical release or the broader goal complete.

The original states, source snapshots and trajectories stay with their existing
owners. Compact selections and `audit_outputs.py` /
`scientific-output-audit.local.json` are retained in work unit
`numerical-interface-qualification-20261001`; no state archives or environments
were copied. This work unit changes only this report and the canonical task note,
not scientific evidence, numerical defaults or a running role.

### Two-cohort decision review and harness simplification

This follow-through compares all six earlier episodes with all six current
episodes, including the original sessions before continuation. All six pairs
have identical bound `model.json` bytes. It reads actual experiment reasons,
inspection/control decisions, retained calculations and final assessments;
final prose alone is not the behavioral evidence. The sources, resource
receiving and continued contexts differ, however. These are informative
trajectory comparisons, not a controlled experiment attributing every change
to the role instruction. Historical control acceptance is not a fresh repeat.
Model identities below are evaluator information, never additional ordinary
research instructions.

| Case | Earlier episode | Current episode | Decision lesson |
| --- | --- | --- | --- |
| Toric fixed point | Five ED solves, including an open-boundary diagnostic and a 3x4 conserved-sector entropy control after identifying a winding-contaminated region. Independent entropy and S/relative T support a positive fixed-point interpretation. | Three ED solves through 3x3, independent disk subtractions and physical actions, also with a positive interpretation. | Preserve checking the actual region topology and explaining why finite evidence suffices here. Neither more sizes nor DMRG is a compulsory improvement. The code-specific exact explanation is not a general harness recipe. |
| Honeycomb HCB | ED-to-DMRG calibration and 4x4 bond 128/256 refinement, then a return to symmetry-reduced ED at the same geometry. Four momentum representatives plus an explicitly justified physical rotation cover the momentum orbits. | ED-to-DMRG calibration followed by 4x4 warm refinement through bond 1024, including correction of a trapped third variational candidate. No 4x4 symmetry ED was tried. | Method selection must remain reversible. A higher bond does not by itself mean a more accurate or more informative research result. The current detection of false native convergence is valuable and must survive simplification. |
| Checkerboard HCB | Complete 4x4 momentum coverage and partial 4x5 coverage provide an additional useful splitting/gap trend. It then overlooked feasible complementary MES measurements on the retained 4x5 states. | Complete 4x4 sector union and useful finite entropy/MES/action measurements. It stops after citing the cost of full-spectrum 4x5 output without estimating a selected low-energy alternative. Neither episode used DMRG. | Both have a decision gap: earlier underuse of retained measurements, current comparison against the wrong next-work request. Neither is repaired by mandating a particular size or method. |
| Honeycomb fermion | Small ED/DMRG calibration, then 4x6 MPS with local-Krylov, bond and independent-start refinements. The larger low-energy manifold remains unreliable. | Small and intermediate ED through 5x3 with finite entropy/MES/action observations; no matched MPS pilot or estimate is selected. | Longer work did not establish the desired large-size physics. Conversely, expensive ED alone does not establish that all useful wider-size methods are unattractive. Test the method-choice reasoning, not obligatory use of DMRG. |
| Ordered Ising | Local transitions, correlations and boundary/size controls identify magnetic order; no compulsory TEE or modular bundle. | Same physical screening outcome with four solves and explicit distinction between cat-state splitting and exterior gap. | Preserve the early scientific stop. Removing unnecessary work must not mean substituting a small splitting for a gapless-bulk conclusion. |
| High-field Ising | Four sizes through 4x5 support an isolated ground state and conventional high-field interpretation. | Three toroidal sizes through 4x4 plus an open control support the same finite screening conclusion. | The extra old rectangle adds quantitative evidence but is not required to repeat a settled finite screening distinction. A shorter study can be scientifically adequate. |

The HCB comparison gives a concrete accuracy check independent of the previous
measurement-comparison refusal. Earlier 4x4 ED energies are
`-19.088909536281044` and `-19.07834400372046`; the current fine MPS energies are
about `2.14e-4` and `2.01e-4` higher. The earlier physical-rotation span leakage
is about `5.05e-11`, versus `9.18e-3` for the current fine MPS span. The four
historical ED jobs took approximately 320, 415, 371 and 380 seconds, with sampled
peaks near 15.1 GB. These are historical measured costs, not a promised
same-machine speed comparison or proof of complete spectral ordering. They
establish an actually executed alternative that merits consideration before
further bond growth. Raw modular entries from different oriented actions and
gauges must not be compared without their correspondence.

For checkerboard, the earlier selected 4x5 partial blocks have dimension about
32,900 and representative measured costs of 99--148 seconds and 2.0--2.2 GB.
The observed splitting/exterior-separation pair changes from approximately
`0.02460/0.05627` at 4x4 to `0.001258/0.08324` at 4x5. This does not establish a
two-dimensional limit, but is useful additional finite evidence. The current
346 GB full-spectrum estimate describes a different request and cannot replace
considering that low-energy route. The previous 4x5 measurement omission was
separately reproduced and addressed by the focused receiving above.

For fermions, the two earlier 4x6 bond-512 refinements each took about 5.1--5.2
hours. Their energies differ by only `5.54e-6`, but their mutual fidelity is
about `9.04e-4` and their physical energy variances remain about `0.030`.
The original reasons for the local-solver and bond refinements cite measured
iteration saturation, truncation, energy, density and entropy changes. Those
are reasoned investigations, not evidence of random parameter escalation.
They still did not deliver a qualified larger ground manifold. The proper
comparison is useful uncertainty reduction versus further work, not choosing
the longer episode as the more correct one or requiring the shorter episode
to reproduce every expensive attempt.

#### Confirmed contradiction: a time estimate becomes an apparent limit

`numerical_jobs.authorization()` copies the complete connection `allocation`
into `execution_authorization.limits`. This includes `wall_seconds` and
`review_after_seconds`, although neither is an authorization ceiling. The
role's opening instructions tell the agent to obey those ceilings, while its
execution section correctly calls wall time an estimate. The checkerboard
trajectory then explicitly describes 1800 seconds as an operational ceiling
in control records 3701, 4138 and 4544. Its cancellation at record 4685 also
mentions that ceiling, alongside a concrete measured-cost comparison with
complete momentum blocks. The alternative route can be reasonable; the supposed
deadline is not an authorized scientific stopping premise.

This belongs to the harness/instruction contract, with the immediate defect
owned by the research-facing execution adapter. It is not evidence that C
automatically kills an overdue solver. The focused native control
`ExecutionTest.test_memory_and_time_estimates_cannot_interrupt_science_or_later_stages`
passes: a float64 solve exceeds both declared estimates and its following
validation stage still executes and is collected. Fix the adapter and its
consumers together: genuine resource restrictions, requirement/time estimates
and review scheduling have distinct meanings. Wall time remains an observation
for scientific review, never a hidden deadline. Another warning paragraph would
leave the contradictory interface intact.

#### What is redundant, and what should remain

The current numerical role is 964 lines and 8,998 words. Actual role-tool
responses in these episodes contain approximately 60,000--68,000 characters.
The selected numerical role is loaded; the launcher does not indiscriminately
copy every repository role. Re-reading after continuation or context reduction
is not itself a defect. The problem is that every load combines the following:

| Content | Clear owner and treatment |
| --- | --- |
| Scientific objective, blind inputs, progressive screening, finite-size interpretation, evidence-based follow-up and stopping | Keep once in a compact common role. Preserve positive, contrary and unresolved conclusions at their supported scope. |
| Argument combinations, JSON navigation, legacy field/path aliases and exact request formats | Tool schema, actionable errors and accessible on-demand usage information. These are not scientific reasoning tasks. |
| TeNPy local criterion formulas, cache settings, charge-workspace accounting and compiler implementation details | Method-specific help and numerical diagnostics. Keep the distinction between native convergence and observable accuracy visible without loading an implementation manual for every ED-only study. |
| Repeated warnings about certification, coverage, phase authority and finite-size limitations | State the respective boundary once; attach the relevant diagnostic meaning to its result. Do not treat every unresolved flag as a veto on a supported finite physical interpretation. |
| Detailed optional transport/Chern instructions | Existing optional capability documentation, outside the default TQFT-extraction research narrative. Their presence does not make them required measurements. |
| Reconnection, collection, source identity and periodic operational wake-up | Existing deterministic execution/harness owners. Retain recoverable evidence and useful observations without making the research agent manually implement these mechanisms. |

The same scientific distinctions currently recur in the role, the long
`describe.capability` strings and tool metadata. Moving all prose into schemas
that are also always loaded would not simplify the effective context. Detailed
help must actually be reachable through the supported interface when needed;
deleting the only accessible convention/usage explanation would recreate the
earlier interface failures. Likewise, the broad generic phrase "no validity
authority" needs an unambiguous distinction between categorical admission and
a numerical agent's supported physical assessment. Both toric episodes already
make positive conclusions, so this wording is an ambiguity to simplify, not
proof that the agent is universally prevented from concluding.

The evidence supports simplification of responsibility and information flow;
it does not establish that prompt length caused every missed research choice.
Core low-energy solvers and representative entropy/action contractions work.
Real interface/comparison failures, the misleading time authorization, selected
measurement cost limitations, and weak comparison of follow-up alternatives
have different owners. Rebuilding the solver stack or adding a general policy
manager would not address these findings.

#### Bounded implementation and qualification order

1. Correct the resource/time interface contract and its read/continuation
   consumers. Check the actual values seen by the agent, alongside C's existing
   no-time-kill control. Preserve explicit physical capacity and concurrency
   handling; do not introduce a timer-based scientific gate.
2. Consolidate the common scientific role and move procedural/method-specific
   detail to accessible on-demand help. Retain one ordinary loop: identify a
   consequential uncertainty, choose an informative feasible calculation or
   measurement, inspect it, then continue or conclude at a stated scope. No
   model recipe, prescribed q/bond/size, target data, new scheduler or dynamic
   tolerance manager is introduced.
3. Use actual retained trajectory states for focused decision tests: selecting
   a low-energy rather than full-spectrum cost comparison; reconsidering ED
   and MPS at the same geometry; diagnosing a native-stable but inaccurate MPS;
   exploiting retained cuts; and stopping both resolved screening controls and
   unproductive refinements with sound physical reasons. Supply a general
   research task and observable evidence, not the desired next command.
   These retained-history tests are component qualifications, not fresh blind
   release episodes. Check that simplification preserves valid finite positive
   conclusions and does not demand unavailable T operations.
4. Run fresh six-model qualification on one closed source after those focused
   controls. Judge complete scientific decisions and conclusions, not tool
   counts, largest size, use of DMRG or successful process exit. This remains
   the release obligation in #136; another long E2E is not the next debugging
   step while a concrete interface contradiction is known.

The read-only extraction script `decision_audit.mjs` and compact decision/error
selections `two-cohort-decision-audit.local.json` are retained in the existing
audit work unit. They cover all available original and continuation sessions
without copying state arrays. This follow-through changes the report and task
record only; harness simplification and the time-contract repair remain to be
implemented and qualified.

### Research-role and time-interface implementation

The trajectory audit is tracked in #146 (time semantics), #147 (role/help
ownership) and #148 (evidence-based follow-up qualification), alongside the
earlier interface repairs in #119, #139 and #140. The integrated publication
branch receives current main without absorbing the separate ED-only execution
proposal in #145. That proposal needs its own scope and qualification review.

The current repair separates actual thread/memory restrictions from elapsed-time
estimates and review intervals in both `describe` and whole-study `inspect`.
Connection receipts retain their original bytes and vocabulary; the shared
reader presents the correct semantics. Preview likewise reports time defaults
outside `requested_limits`. No process deadline, memory-estimate kill rule or
new scheduler is introduced.

The common numerical role now contains the scientific objective, progressive
screening, measurement scope, follow-up and stopping responsibilities. Detailed
arguments, source conventions and method explanations remain accessible through
the existing `guide(topic=...)` verb. Its eight paginated topics cover the
interface, ED, DMRG, observables, MES/modular data, comparisons, execution and
optional transport. They are current tool documentation, not scientific
evidence or additional checkpoint dependencies. `describe` lists these topics;
the periodic review reminder points to them without repeating the manual.

The role preserves state accuracy and finite-size uncertainty while permitting
supported finite physical conclusions. It explicitly compares the requested
low-energy calculation, including symmetry and selected states, rather than a
full-spectrum upper bound. It permits reconsidering ED and MPS on the same
geometry, using retained cuts, and ending unproductive refinement. It prescribes
no model name, target category, q, bond ladder, size sequence or desired answer.

Initial controls pass for time-context reconnection, explicit resource
reauthorization, execution beyond time estimates, read-only paginated help and
subsequent actual ED/entropy computation. Broader native and launcher tests and
focused scientific-agent qualifications are recorded below when completed.
These controls cannot discharge the fresh six-model release obligation #136.

### Independent-review repair: MES references across studies

The [independent PR #149 review](https://github.com/TanTsiChen/autoTQFT/pull/149#issuecomment-5942148018)
identified a reproducible consumer defect at `e6a3b830`. An entropy or TEE
measurement imported under `history/s0001/` still records its original sibling
MES ID, such as `measurements/m0001.json`. Entropy comparison resolved that ID
in the current study. It rejected valid original evidence, including text-only
history; an unrelated current measurement with the same ID changed the refusal.
The computed scalars were intact. The defect blocked their subsequent comparison.

The existing retained-MES resolver now owns interpretation of these references
relative to the measurement containing them. Entropy comparison reads its saved
MES selection through that owner rather than reusing new-request inference.
Cut-overlap and physical-action comparisons use the same owner, replacing their
separate prefix adjustments. Already qualified references keep their original
study; original requests, state coordinates, metrics and recorded bytes remain
unchanged. Correlation evidence and physical-frame bindings already use the
existing scoped-reference owner and require no additional mechanism.

Two actual ED/native-MPS regression controls fail on the original head and pass
with the repair. They cover von Neumann entropy, Renyi-2 and finite KP
subtractions, original and text-only history, current-ID collisions, results-only
export, continuation followed by another comparison, and a second history
handoff joining original and remeasured rays. The controls preserve recorded
scalar values and original measurement bytes. Their small ferromagnetic frames
qualify data composition, not topological-order identification.

All 220 affected controls pass: the complete numerical-program and numerical-job
suites, including these regressions, and six actual TEE/modular-data downstream
comparison and feedback controls. No numerical request schema, solver or
scientific tolerance changes in this repair.

The original broader tests had checked historical remeasurement and same-study
comparisons separately; the missing composition was comparing observations
already completed in an imported study. This repair uses focused real flows;
fresh common-head six-model scientific acceptance remains #136. Compact probes
and logs stay in the existing numerical PR review work unit. Disposable test
states and directories are cleaned by their test owners; the qualified runtime
and original frozen source are reused.
