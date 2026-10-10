# Theory P1-R: owner boundaries and receiving record

This bounded cross-session handoff started at theory source **`d746e0e8`**.
The producer from **`220bdca4`** is now published through PR #125, merged at
**`5ca520ce`**. This report retains the earlier owner allocation and subsequent
source-specific receiving records. [Status](../../STATUS.md) owns current facts;
the [theory execution plan](../design/theory-development-execution-plan.md#implementation-and-receiving-ownership)
and [session agreement](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
own current implementation boundaries. The [roadmap](../ROADMAP.md#first-matrix-research-release)
owns release acceptance. No other session's worktree is changed by this packet.
The [separate receiver record](theory-records-receiving-2026-10-01.md#separate-shared-guidance-receiving)
now receives this documentation through `27d08f1a`; scientific records have
their own `d92ad046` scope. The later full-chain implementation/publication
batches remain separate from this owner-authored packet. The
[2026-10-08 closeout](#published-theory-reconstruction-unit-closeout--2026-10-08)
records the merged #157 core and separate #158 extension. Earlier pending
actions below retain their historical source scope; they are not a current
instruction to repeat the completed theory reconstruction.
For current acceptance, use the [received-main release reconciliation](#received-main-release-reconciliation--2026-10-09),
which includes the later received repairs and distinguishes the remaining
shared-host and joint scale/release decisions.
The [#141–#144 closeout](theory-receiving-closeout-2026-09-29.md#pr-141144-publication-and-theory-receiving--2026-10-01)
now records independent review, sequential publication and theory receiving.
F-R2 and the bounded F-R3/F-R4 replacements are closed at those scopes;
the unresolved joint structural/scale outcome below is not thereby closed.

For the successor source reviewed in #157, start with the
[receiver-probe recheck and fixed source tail](#receiver-probe-recheck-and-fixed-source-tail--2026-10-07),
then the [finite capability/consumer reconciliation](#finite-release-capability-and-consumer-reconciliation--2026-10-06)
and [combined-source gate](#current-combined-source-gate--2026-10-06), then the
[successor procedure](../design/theory-development-execution-plan.md#construction-procedure-for-the-successor)
and the [execution-inheritance audit](#execution-inheritance-audit-and-construction-correction--2026-10-05).
That packet identifies the implemented successor and caller delta;
sender qualification is not independent receiver acceptance. Earlier records
retain their then-current source and conclusions.
The existing [complete-cutover publication packet](#complete-cutover-publication-packet--2026-10-04)
retains the working-whole publication boundary.
It builds on the [committed-consumer closeout](#committed-consumer-receiving-closeout--2026-10-04)
and [documentation receiving instructions](#documentation-delivery-and-receiver-instructions--2026-10-04),
without treating local incremental receiving as incremental main publication.
The [fixed receiving packet](#fixed-receiving-packet--2026-10-04)
has already been accepted at `f2a2269f5`; do not resend it. The
[historical implementation table](#requested-work-in-dependency-order)
retains the earlier allocation, not current requirements to preserve its
interfaces. The [received full-chain correction](#theory-receives-the-full-chain-handoff-correction--2026-10-04)
records that distinction without discarding later theory work. The
[scope/scale decision brief](#the-unresolved-scale-decision) remains input to the
joint decision **after** the owners' implementations, not a prerequisite for
independent theory work or a decision made by this packet.

The subsequent verifier repair from **`2842feefa`** is independently received
at `3156ca6e1`, integrated with the newer full-chain consumers at `3d3430f9d`,
and published in #164, merged at `0499f0a96`. The
[verifier receiving record](theory-verifier-receiving-2026-10-09.md#independent-full-chain-receiving--2026-10-09)
retains the seven-file implementation/test scope, complete-path costs and actual
consumer evidence. Three independent PR reviews report no actionable findings.
No resubmission or repeat caller migration remains for this repair. Uncommitted
planning/research material is outside that publication; original proofs and the
running researcher's frozen source remain untouched. The receiving scope covers
verification and original-proof downstream use, including conditional NF-parent
binding and operational nonresults; it is not numerical/lattice physical E2E
or joint release acceptance.
[Status](../../STATUS.md#current-code-state) and the
[roadmap](../ROADMAP.md#priority-order) own current state and order.

For the three-side reconstruction discussion, read the
[theory recommendations for joint repository reconstruction](theory-joint-reconstruction-recommendations-2026-10-03.md).
They propose repository responsibilities, dependency/product boundaries and
incremental receiving, incorporating theory's newly selected control cutover.
They are decision input, not an accepted layout or a replacement for the other
owners' plans. Independent theory implementation need not wait for that review.

## Residual boundary correction — 2026-10-05

The review of theory source `95cecd15a` found three executable boundary
residuals, not a defect in the qualified category mathematics and not a reason
to restart reconstruction. Correct them in the theory development worktree;
do not hot-patch the separately running publication candidate.

| Residual | Corrected responsibility |
| --- | --- |
| Worker validation still executes optional scalar identity before returning; retry repeats complete verification. | `validate` ends at the retained complete proof. Explicit `identify(validation_ordinal, seconds)` reads that original proof, records its own result and reuses recorded identity on later calls. Its failure cannot negate validity. The existing call budget and whole-occurrence cost accounting apply. |
| TQFT mathematics imports the downstream category-input producer and takes its envelope. | `verification.tqft` owns the existing scalar/matrix mathematics, supplied data, subject and witness. `realization.tqft_interpretation` is only the consumer join; no old import aliases are added. |
| Current product views mimic historical construction document nesting and empty candidate/parameter bytes. | `evidence.category.read` normalizes old archives once. Current products expose optional construction information directly; original archives, references and consumer-visible scientific data are unchanged. |

Implementation is local at `256145a7d`, with diagnostic separation at
`d67e4a10f`, explicit consumer-test calls at `f4af026f0` and browser requests at
`9eb8f90d`. Optional identification cannot overwrite verification/retention
diagnostics. Matrix-only gauging does not advertise scalar identity. Browser
controls that require identity now explicitly request it; complete-proof-only
controls do not acquire an identity requirement or budget.

The first broad run on `256145a7d` ran 220 tests in 825.431 seconds and failed
with five failures and two errors; it is **not** passing qualification. Three
failures were stale verb-list/reader-shape expectations; two matrix subtests
exposed the overwritten validation diagnostic. Two errors were consumer
fixtures still expecting validation to compute identity. The affected checks
were corrected and rerun. A later browser-driver run found the same fixture
assumption; the explicit two-operation fixture now passes.

| Qualification | Source and result |
| --- | --- |
| Existing scalar/matrix TQFT mathematics, including native execution | Initial 35 controls pass. Static comparison with `95cecd15a` preserves 14 mathematical function bodies/signatures; the matrix entry changes only its input boundary, not the native predicate. |
| Corrected complete proof, original reader, representation input, Worker and method consumers | `f4af026f0`: 119 tests pass in 164.647 seconds, including complete matrix NF/NFR positive/negative controls, identity failure/retry, original-byte preservation and out-of-order comparisons. |
| Independent mathematical/product imports | Cold TQFT import blocks research, Worker, realization and the old archive reader. The separate genuine-multiplicity construction/proof/read control passes on `f4af026f0`. |
| Actual DSH host/bundle/Worker, scripted model | `f4af026f0`: build and three selected controls pass; explicit identity uses one original validation/proof, accounts its call, and does not reconstruct or reverify. The other 67 host controls were not selected. |
| Browser driver and downstream joins | `9eb8f90d`: all 19 browser-driver controls pass in 6.345 seconds, retaining the standalone interpreter boundary. Two selected proof/target consumer controls pass in 0.190 seconds on `f4af026f0`. |

The remaining changes after these code sources are documentation/checkpoint
closeout only. Lifecycle and relevant privacy/diff checks pass. This does not
rerun the full publication gate, a live-model study or the other owners' E2E.

Receiving scope is limited to the changed research verb, direct mathematical
imports and normalized reader consumers. Actual category inputs, retained
mathematics, native predicates and numerical/lattice responsibilities do not
change. Existing accepted deliveries stay accepted at their recorded sources;
this locally qualified delta still needs integration and review on the
publication candidate. Its running source was not hot-patched.
No remote publication, whole-repository closeout, new category or physical
qualification is claimed.

Self-review: this unit removes the three demonstrated dependencies and migrates
their actual callers. It adds no compatibility facade, research memory,
universal protocol, verifier or scientific release requirement. Stop the unit
after affected controls and handoff are complete; that local correction is now
closed. Do not expand it into unrelated Worker replacement or another
mathematical campaign. All 14 remaining duty groups retain their prior scope.

Retention: `WORK/theory-boundary-correction.1zB1jo` keeps the initial failure and
final qualification logs and commands. The one owned frozen checkout was
removed after all children finished; its sources remain recoverable from the
commits above. The temporary progress session is stopped. No completed DB,
original proof, shared environment or other owner's candidate was removed or
copied.

## Read first: ownership and already completed work

The exact-integer integration [PR #121](https://github.com/TanTsiChen/autoTQFT/pull/121)
is merged at `da53ed00`. Full-chain repaired actual CLI-package resolution and
request-correlated typed refusal for an integer the Python decoder cannot
admit, and qualified all 150 distinct host controls plus real exact report/method
reuse. The [receiving report](dsh-exact-transport-boundary-2026-09-30.md) retains
the precise source and scope. No mathematical integer/schema or external
package change is needed.

The earlier [receiving reconciliation](theory-receiving-closeout-2026-09-29.md#publication-receiving-reconciliation--2026-09-30)
remains valid at its recorded heads. Full-chain has merged
PRs #111–#113/#137 through main `eba28b05`, preserving #125's native producer and
their distinct scopes; [Status](../../STATUS.md#current-code-state) records
the current shared baseline. The review links below identify the exact reviewed
heads. Another session's working tree is not accepted evidence. The later
`e67471fb` intake repair is independently received and published in separate
[PR #137](https://github.com/TanTsiChen/autoTQFT/pull/137), initially at
`3891a50c`, now joined at `1650d05a`.
Do not repeat those deliveries or import the sender's whole checkpoint/ledger.
Review, actual-head validation and merge remain separate.

Independent reviews cover the merged proposals' heads:
[#111 / `9866537f`](https://github.com/TanTsiChen/autoTQFT/pull/111#pullrequestreview-5375577188),
[#112 / `fa45125d`](https://github.com/TanTsiChen/autoTQFT/pull/112#pullrequestreview-5375684453),
[#113 / `6264913c`](https://github.com/TanTsiChen/autoTQFT/pull/113#pullrequestreview-5375577321)
and [#137 / `1650d05a`](https://github.com/TanTsiChen/autoTQFT/pull/137#pullrequestreview-5375577474).
They report no actionable findings at their stated scopes. Theory now receives
the published stack locally, without performing remote merges or substituting
sender tests for independent review.

| Disposition | Concrete boundary |
| --- | --- |
| Already received | Fixed theory delivery, T1–T3, nine later tool/kernel units and scientific records through the stated `7ca94e83` cutoff. Preserve their recorded accepting sources; do not redevelop them. |
| Later delta received and merged | `e67471fb` in PR #137, receiver `3891a50c`, merged at `eba28b05`: shared failed-output disposition, 32 selected controls and ordinary gate pass. The receiver also corrects one stale diagnostic-file expectation; theory retains that exact test correction. |
| Closed without a code replacement | `79fdea5a`: original-proof reader trace. Proof binding, frozen values and disk integrity have distinct responsibilities; the trace found no justified reader consolidation. No saving is available to book again. |
| Published shared baseline | PR #121 transport and PR #125 matrix mathematical producer are merged. #143 publishes the qualified automatic consumer; #144 publishes the separately reviewed operation-local reader replacement. Theory receives final main `c23e371b`, preserving its later review records. None establishes microscopic realization. |
| Still open | The specific owner units below, a sufficient joint structural/scale outcome, affected active-document reconciliation and final candidate qualification. |

## F-R2 delivery and receiving status

F-R2 connects an already verified matrix N/F/R category and a supplied compatible
metric/ribbon witness to conditional TQFT predictions and the existing lattice
research consumers. It is not another category verifier, arbitrary-input
unitarization, an automatic witness search or proof of a lattice realization.

The earlier receiving checks below retain their own sources. Theory now
receives main `2dd53d46` through local merge `d0531154`, with 199 affected
consumer tests passing. Full-chain's separate automatic-input implementation
`b3cd8dc5` has a completed [theory co-review](theory-receiving-closeout-2026-09-29.md#automatic-matrix-interpretation-theory-co-review--2026-10-01).
It is now published in #143 at `11b68834`. The later `02498093` input-reuse
change now has its own [passing theory review](theory-receiving-closeout-2026-09-29.md#checked-input-reuse-theory-co-review--2026-10-01),
with 217 consumer tests and original-category/adverse read controls. The earlier [discussion replies](#three-session-discussion-evidence)
retain their attributed scope and do not decide the joint scale outcome.
#144 publishes that later change at `c23e371b`, after independent exact-head
review; combined theory receiving is recorded in the closeout linked above.

| Boundary | Delivered / received evidence | Remaining distinction |
| --- | --- | --- |
| Native mathematical prerequisite | `bdadd009` supplies the observable composite metric/ribbon operation; the shared kernel is received at `96e2f2f1` in #112 and also included in #125. | Kernel acceptance does not by itself create or consume a public interpretation. |
| Public mathematical producer | `220bdca4`, qualified publication head `2bb635ab`, merged by [PR #125](https://github.com/TanTsiChen/autoTQFT/pull/125) at `5ca520ce`; inherited by current main and the full-chain baseline. Original A2 positive, weighted affine degenerate, wrong/missing witness, runtime and scalar controls are recorded [below](#published-producer-qualification--2026-10-01). | Producer implementation, qualification and publication are complete at their stated scopes; automatic consumer integration is separately closed in #143. |
| Explicit supplied-output task/Worker route | Theory record `f0ffe44a` preserves original A2 predictions and affine nonpredictions with all 110 original files unchanged; full-chain's later original-data consumer checks are recorded at their sources. | This already supported route does not need a replacement reader or repeated parent proof. |
| Automatic witness/budget input | Full-chain `b3cd8dc5` forwards exact inputs through the existing task/operator/research entries. The independent theory co-review passes 14 controls and original A2/affine research-loop/Worker probes, with one producer call per subject and all 110 original files unchanged. | Independently reviewed at publication head `fb876c48` and merged in #143 at `11b68834`. Receiving, later-change qualification and publication retain distinct evidence; do not redevelop the forwarding. |
| Comparison and role premises | Full-chain's `b3cd8dc5` report retains actual small ED, target-comparison Worker and feedback checks, with physical-only numerical inputs and separately exposed target predictions. Theory independently checks automatic complete-category/prediction reads, not a new numerical study. | These scripted finite controls are not a live-agent study or a physical realization. Preserve the role boundary on the final candidate; do not repeat unchanged controls by default. |
| Post-merge general receiving | Full-chain `73c9c1b0` records 131 selected tests, native/cache and five scripted DSH controls, and original HI26/A4 task/Worker reads on `eba28b05`. | These qualify their existing consumers, not automatic matrix witness/budget input or F-R2 E2E. |

The full-chain acknowledgement is directly recoverable without copying source:

```sh
git show 73c9c1b0:docs/reports/theory-receiving-closeout-2026-09-29.md
```

The `b3cd8dc5` candidate closes the published `2dd53d46` profile-only gap:
`lattice_task.prepare_lattice_task` forwards explicit witness/budget input to
`interpret_category_input(..., witness=..., seconds=...)`, with existing
operator, handoff and research-loop callers sharing that owner. Naming
`MATRIX_PROFILE` alone still cannot infer a witness.
The [existing input contract](../design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation)
defines the exact original-presentation reference, complete channel Gram data,
twists and positive finite native-operation budget. Proof reading remains a
separate operation; the budget is not a scientific rejection rule.

Full-chain's bounded delivery is now independently reviewed and published;
theory receives it with the separately reviewed #144 reader change.
Reuse the co-reviewed exact-input, wrong-witness, runtime and unavailable
controls when their predicates and consumers are unchanged. Qualify subsequent
changes at their affected boundaries, preserving scalar/supplied-output paths,
original evidence and isolated role exposure. Blind numerical work receives
only its permitted physical input/history; target-aware comparison stays
separate. Unavailable predictions leave the complete category usable.

The existing receiving report records the accepting and publication commits.
Numerical methods co-reviews consequential observable changes; the
forwarding candidate changes no mathematical quantity definition. No second
interpreter, witness solver, expensive numerical campaign or source lock is
needed merely for this interface. The user's subsequent merge authorization
does not automatically accept further changes; the separately reviewed and
published F-R3/F-R4 replacement does not close whole P1-R either.

<a id="requested-work-in-dependency-order"></a>

## Historical owner work requested at `18f7f92f8`

This section records the 2026-10-01 plan and its then-current sources. Preserve
the table and evidence as historical rationale, not an active implementation
mandate. Reader names, research envelopes and result/storage shapes below have
no default inheritance right in numerical reconstruction. Current work follows
the [session responsibilities](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
and [delivery/receiving boundaries](../FULLCHAIN_PARALLEL_WORK.md#starting-and-closing-work).

F-R2 and the bounded F-R3/F-R4 replacements are closed through #143/#144.
The remaining units are the finite owner handoff at `18f7f92f8`, not another
copy of their completed trace or new acceptance machinery. Read that owner's
complete responsibilities and controls without copying a checkout:

```sh
git show 18f7f92f8:docs/design/fullchain-p1r-replacement-plan.md
```

| Receiver / unit | Requested action | Return evidence and ending condition |
| --- | --- | --- |
| Numerical methods: original-result reader | Consolidate original study/output, state/measurement selection and recorded-request semantics across `reopen_numerical`, `read_result`, `read_derived` and their callers. Return the existing checked evidence view without depending on a live research Session or decorated tool verb. | Deliver one qualified responsibility and all changed consumers, preserving original bindings, source namespaces, columns, metric/quality, unavailable states and text-only evidence. Cover ED/native MPS, original and additional-history reads, missing/corrupted inputs, archived collections and pending continuation as specified by the owner handoff. No new evidence protocol or duplicate reader. |
| Numerical methods: detached computation, after the reader | Remove research `Worker` construction in `execute` and partially initialized `Session` construction in `execute_measurement`. Direct and detached callers use the same numerical operation and existing result/provenance output. | Qualify complete small ED/native-MPS paths, original-state reuse, stop/unavailable outcomes, reconnection and collection. Preserve frozen pending producers, C job semantics and solver/contraction algorithms. Return the checked commit, retired predecessor or justified retention, and measured net cost/size. |
| Full-chain: coupled consumers and independent receiving | Integrate the numerical owner's checked reader/operation into handoff, comparison, reports, continuation and affected operator use. Review meaningful theory-interface deltas with theory; do not create another numerical validation owner. | Record the actual accepting head and complete affected-consumer checks. Preserve conditional category predictions, permitted blind inputs/history, source-bound observations and feedback distinctions. Reuse sufficient unchanged evidence; use a real agent only where changed behavior requires it. No extra category proof or numerical campaign merely for interface acknowledgement. |
| All owners; full-chain coordinates: implementation, then scale decision | Complete the agreed finite owner changes and actual consumer receiving first. Combine measured nonoverlapping outcomes with theory's existing dispositions; the user defers the joint scale decision until those implementations are complete. | Preserve the five structural conditions and current constraints. Judge the remaining scope/constraint issue from the actual resulting code; do not preassign the gap, claim proposed savings, silently relax constraints or extend implementation into indefinite polishing. |
| All owners: F-R6 and final receiving | Qualify the changed shared consumers on the eventual release candidate, retaining existing independent assurance. Review affected active instructions and dispose of task-owned temporary material. | Separate implementation, sender qualification, receiver acceptance and publication. Preserve meaningful regression coverage; no new all-campaign gate or duplicate testing registry. |

F-R1's completed storage redesign and F-R5's received mathematics are not
reopened. The bounded F-R3/F-R4 trace/replacement is published, not a
whole-P1-R result or a reason to restart a larger deletion search by default.
Their completed publication does not require another disjoint theory trial.
The two remaining numerical refactors belong to numerical methods; their
shared-consumer integration belongs to full-chain. Theory does not implement
them in another worktree. They preserve numerical methods rather than commission
new solvers, and do not wait for or restart the independent #136 campaign.

The current dependency check confirms implementation is still outstanding:
numerical source `fee1f339f` has `study_handoff` importing result readers from
`numerical_program`, `execute` constructing a research `Worker`, and
`execute_measurement` constructing `Session.__new__(Session)`. This supports
the ownership work specified at full-chain `18f7f92f8`; it is not evidence of
a wrong numerical result or authority for theory to rewrite that owner.
Return the qualified reader and operation heads, their changed consumers and
actual receiving evidence, not a completion claim based on a plan.

Theory's [current-source research qualification](theory-receiving-closeout-2026-09-29.md#theory-current-source-research-qualification--2026-10-01)
is closed in `6c996fae`; the [operator/symbolic instruction review](active-documentation-inventory-2026-09-24.md#operator-and-symbolic-tool-instructions--2026-10-01)
is closed in `a8ba5ffa`, without a runtime change. These are reusable inputs to
receiving, not another numerical implementation dependency. Do not repeat the
unchanged category proofs, model studies or full gate merely to acknowledge
this packet. The final combined candidate and other-owner semantic acceptance
remain distinct obligations.

The #111–#113/#137 publication and local baseline-receiving unit is now closed
at its recorded scope, not another requested batch. The lower-priority
[catalogue scope reconciliation](theory-scientific-architecture-review-2026-09-25.md#contributed-construction-catalogue-theory-scope-reconciliation--2026-10-01)
has received full-chain's scoped support in `02498093`; this is not closure of
every T-DSH-P3/M3 obligation and requests no new constructor or identifier change.

The [2026-10-01 issue review](theory-scientific-architecture-review-2026-09-25.md#remote-issue-scope-and-disposition--2026-10-01)
closes published theory capabilities #55/#56/#29, not these remaining receiving
units. The [theory semantic co-review of PR #138](theory-scientific-architecture-review-2026-09-25.md#numerical-interpretation-co-review--2026-10-01)
at `69c50d82` covers the committed #114/#122/#124/#130 interpretation/comparison
changes, with four before/after diagnostics and 16 passing consumer controls.
No actionable new theory-facing defect was found in that scope. Unresolved
projection precision is not detected physical failure; source-metric validity,
finite measured S/TEE and exact category predictions remain separate. Retain
raw data and supported alternatives without fitting to the target or requiring
an assumed trace-distance bound. Numerical methods still owns algorithms and
their qualification, full-chain owns integration, and no independent numerical
implementation or additional theory gate is assigned by this note. This is
reusable co-review input, not whole-PR approval, issue closure or consumer
integration; review subsequent changes only where they affect these meanings.
The newer numerical `3129a1ad` follow-up is outside that recorded co-review.

The [downstream runtime-instruction co-review](active-documentation-inventory-2026-09-24.md#downstream-role-claim-boundaries--2026-10-01)
on `bef601db` closes the bounded theory claim review of lattice-proposal,
proposal-check and target-comparison guidance, unchanged, with 17 focused
controls. It is reusable input to F-R2, not another delivery batch: no runtime
contract or production code changes. The separate automatic witness/budget
candidate is now qualified at the sources in the delivery table; that later
work is not part of the earlier instruction-only co-review.

## Theory guarantees and remaining local responsibility

Theory retains proposal/construction, full exact NF/NFR verification, scoped
identity and original-evidence ownership. Complete supplied data skip solving,
not checking. Generated methods cannot certify themselves. No refactor may
replace independent equations, shrink a denominator, reinterpret unsupported
or operational failures as nonexistence, or infer novelty from unknown identity.

The public F-R2 connection does not need a fresh category constructor or parent
proof. Theory has already delivered native dependency `bdadd009` and reviewed
the original unitary A2 positive, weighted affine metric and adverse controls.
The A2 Galois receiving control is not that unitary positive. The exact
predicates and conventions remain in the linked co-review rather than a
second contract here. Theory has implemented and qualified the mathematical
producer, including its existing public interpretation module, without moving
files merely to match session names. Full-chain retains changes to task/Worker,
comparison and role exposure; numerical methods reviews consequential
observable meaning. Shared consumer files currently being developed elsewhere
are not edited concurrently by theory.

The first producer work unit connects a complete retained parent and an
explicit exact fusion-space metric/twist witness to the existing composite
checker and scoped modular-data output. It introduces no automatic witness
solver, family-name dispatcher, new receipt store or verifier self-certification.
The complete scalar output and original category proof must remain unchanged.
An explicit operation budget and live inner-stage progress cover native work;
timeout is an operational nonresult. The producer is delivered separately from
#121 and later scientific records. Its acceptance does not claim downstream
integration or numerical realization.

The existing complete high-multiplicity method, verification, comparison and
readback controls remain available. A new local implementation requires a
named capability or structural gap; neither waiting for receiving nor an
unfinished optional category study justifies a new known-family campaign.
This handoff does not establish that all remaining theory code is optimal or
that all scientific obligations are closed.

## Theory structural return and implementation-first order — 2026-10-01

This returns the theory portion of full-chain's `18f7f92f8` handoff against
the received source **`c553ba31`**. The full-chain boundary review is complete;
it is not an outstanding request for that session to promise a particular
reduction. Its numerical reader/operation replacements remain implementation
work with numerical methods and shared-consumer receiving with full-chain.
No other worktree, checkpoint, runtime source or mathematical artifact is
imported by this return.

The user now orders **implementation and actual consumer receiving before the
joint scale decision**. The five structural conditions and current 300-source
/120,000-line constraints remain; the decision's timing changes, not the
scientific scope or the acceptance bar. The finite unit ends when its named
responsibility and affected consumers are qualified, not when every possible
optimization is exhausted.

The following reuses existing evidence; it is neither a new whole-source audit
nor a rerun of the cited mathematics. Current validation, completion, verification
and evidence entrypoints were read to check their correspondence to the
[actual owner map](../ARCHITECTURE.md#one-complete-category-through-the-actual-owners).

| P1-R condition | Existing theory evidence and remaining duty |
| --- | --- |
| Scientific ownership | The actual proposal/validation bridge calls completion, closed verification, scoped identity and retention owners. The [native/flat-source dispositions](p1r-release-target-review-2026-09-21.md#remaining-mathematical-responsibilities-and-reference-output--2026-09-28) preserve independent propositions. No additional complete owner replacement is established by this return. Recheck a boundary when a concrete change affects it, not because six packages exist. |
| Direct data flow | Supplied complete inputs avoid missing-data solving; [received tool and public-reader units](theory-receiving-closeout-2026-09-29.md#publication-receiving-reconciliation--2026-09-30) and the separate original-proof trace retain direct scientific/evidence ownership. #143/#144 close the supplied-witness and operation-local consumer joins. Future numerical-reader changes require affected public-consumer receiving, not another category producer. |
| Maintainability | The shared primary-N/scalar-action, exact-algebra, Reynolds, witness-stream and typed-outcome owners have recorded complete-consumer qualification. [Current retained responsibilities](../design/theory-development-execution-plan.md#remaining-structural-work-units) are not obsolete merely because they are large or claim-scoped. No new large theory retirement is justified here; this does not assert that the code is globally optimal. |
| Practical extension and replacement | [Generated-method research](method-development-loop-2026-09-17.md), shared exact helpers and the [Python/native owner map](../ARCHITECTURE.md#one-complete-category-through-the-actual-owners) supply actual method development and selected replacements without another acceptance/store. Retain their input/output and confinement boundaries. A later inadequate scientific interface needs a concrete extension, not a forced language-wide rewrite now. |
| Preserved usable science | Complete scalar/matrix NF/NFR, genuine multiplicity, typed failures, scoped identity and original reads retain their source-bound evidence. [Combined receiving](theory-receiving-closeout-2026-09-29.md#pr-141144-publication-and-theory-receiving--2026-10-01) passes 279 affected controls; it does not requalify every historical predicate. Final M3 must join the advertised theory guarantees with actual current consumers and claim-required independent assurance. |

There is **no newly established broad theory implementation gap** in this
bounded return. That is not whole-P1-R or whole-P1-A completion. Remaining
theory duties are consequential fixes or interface changes exposed during the
agreed implementation, affected mathematical co-review/consumer qualification,
and final candidate reconciliation of the five conditions and advertised
capabilities. Reuse sufficient unchanged evidence; do not restart a category
case, native audit, original-proof consolidation or import-count exercise to
fill the queue. The known shared-exception/thread-constant reverse edges alone
do not justify a new scheduler, framework or claimed large contraction.

Full-chain can use this return alongside the numerical implementations without
waiting for another theory campaign. Apply new theory co-review to consequential
changes in category/TQFT meaning, exact data, original evidence or their public
producer/consumer contracts; do not rerun unchanged mathematics. Independent
P1-A work still follows its named framework capability or qualification question.
Once the agreed implementations and
their receiving are complete, combine their measured outcomes for the deferred
scale decision and final F-R6. Necessary improvements are not blocked by the
old early-decision wording; unsupported savings and blanket closure remain
prohibited.

This documentation-only return passes 572 local file/anchor checks, the 20-case
privacy self-test, the changed-file privacy scan, lifecycle and ledger checks.
All fourteen duty groups, earlier completion history and producer qualification
are preserved. No runtime suite or scientific calculation is rerun for prose.

## F-R2 producer implementation and qualification

The producer is implemented at `220bdca4` and published through PR #125.
Actual full-chain consumer integration remains separate. The complete path is:

```text
public original category read + presentation-bound exact Gram/twist witness
  -> one deadline-aware native composite metric/ribbon check
  -> complete transparency, modular and fusion-character checks
  -> scoped public TQFT data, original references and supplied witness
```

Ownership is deliberately small: the existing `tqft_interpretation` module
binds inputs and assembles output; `Verify` owns exact mathematics;
`julia_process.capture_process` owns concurrent pipe draining, deadline and
process-group cleanup. The thin `unitary_modular_driver.jl` only decodes and
encodes the native call. Existing scalar and new matrix paths share assembly
of already checked modular data; their distinct premises stay in their
mathematical owners. No existing category schema, proof reader, DSH integration,
lattice task, Worker, comparison or numerical implementation is changed.

Use `MATRIX_PROFILE` (`matrix-supplied-unitary-ribbon@v1`) explicitly, with
`witness` and `seconds`; see the [input contract](../design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation).
The budget covers the additional native operation, including command resolution,
not the original evidence read. The returned `supplied_witness` contains the
checked exact values and original subject; it is not a second receipt or an
unverified earlier success flag. Missing witnesses are not synthesized.

The mathematical reduction retains all predicates. Complete matrix balancing
first proves each monodromy block is `theta(c)/(theta(a)theta(b)) I`.
Transparency can then use those exact scalars, without another block
multiplication or a trace-only inference. Complete sparse fusion-character
equations plus exact S unitarity establish all Verlinde coefficients; literal
quartic contraction on the non-self-dual C3 control independently checks this
reduction. These reduce redundant work, not the input/equation denominator.
No solver speedup or universal complexity bound is claimed.

Sender observations:

- All 31 pre-existing interpretation tests pass after shared assembly
  (28.703 s). Native non-self-dual C4 agrees exactly with the scalar producer;
  dense-zero encoding preserves results. Rep(A4), with genuine multiplicity
  two and its weighted Gram, returns `DEGENERATE`; removing a twist returns
  `INPUT_INVALID`. The three new public boundary/native tests pass (40.372 s).
  The final complete 34-test interpretation module passes (64.561 s), including
  single original-read forwarding, native-deadline staging cleanup, preserved
  runtime diagnostics and supplied-output association. Automatic CLI choices
  deliberately do not expose a profile that needs an as-yet-unwired witness.
- The original unitary A2 rank-seven/max-two positive reaches `interpreted`
  through the actual public original-proof reader and supplied saved witness.
  All 1,635 F/133 R metric blocks, 133 balancing blocks and 343
  fusion-character equations pass. S, twists, all dimensions, D and Gauss
  anomaly agree exactly with the retained ribbon study. The conditional genus
  0--3 values are `1, 7, 148, 9360`, with charge modulo eight `7`.
  Native-operation wall time is 15.617 s (15.92 s whole process), peak RSS
  1,425,129,472 bytes, zero swaps. One metric check emits 59 complete-path
  progress events. All 75 files across the original parent/metric/ribbon roots
  are byte-identical; no fresh category proof or copied archive is generated.
- The complete existing native metric/ribbon suite plus new modular C3,
  nonunitary-coordinate-gauge, literal Verlinde and observer controls passes
  169 assertions. Live-process controls cover output before child exit, both
  pipes beyond buffer capacity, final partial lines, observer failure and
  silent-process timeout/cleanup.
- The original affine rank-11/max-9 supplied weighted metric passes all
  1,641 F/131 R blocks but returns `DEGENERATE`, correctly preserving all
  eleven transparent objects and refusing UMTC predictions (12.879 s).
  The saved identity-metric alternative returns `UNRESOLVED` with
  `negative_scope=rejected_candidate_metric_only` (15.329 s). All 55 original
  proof/study files remain unchanged. A2's positive but incompatible metric
  is likewise `UNRESOLVED`; its wrong twist is `DISPROVED` only at the
  supplied-structure scope, publicly `inapplicable`. These four public controls
  finish in 55.23 s, peak RSS 1,508,868,096 bytes, zero swaps.
- All 67 existing category-input/handoff tests pass (60.367 s), and the complete
  shared native-process test passes. Actual new interpretation task/Worker/
  comparison integration is not inferred from those existing-consumer controls.

Original inputs stay at the existing `WORK/theory-a2-algebra.z4DQsJ`,
`WORK/theory-a2-unitarity.m6uP9l` and `WORK/theory-a2-ribbon.wHUwTSFa` roots.
The last two `result.json` files name the same original `parent_subject`.
Build the call's `gram` mapping from saved `metric` rows (`channel` joined by
`|`, value `matrix`) and use saved `theta`, not an identity regenerated from
the category name. Read `positive-proof` with `export_category_input`, check
the saved subjects against its `construction_context.subject`, and compare
the resulting data to the saved `S`, `quantum_dimensions`,
`positive_total_dimension` and `gauss_anomaly`. That is a reproducible extra
interpretation, not a new parent solve.
The weighted affine and identity controls are saved in
`WORK/theory-affine-metric.wfCcYKY1`; its `preflight.json` names the original
proof relative to `WORK`. Use those saved Gram rows and explicit all-one
twists to test symmetric braiding, not a reconstructed parent or assumed UMTC.

Focused commands, with the existing configured native environment:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -m unittest autotqft.realization.tqft_interpretation_test
"$AUTOTQFT_PYTHON" -m autotqft.backends.julia_process_test
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" prototype/jl/unitary_witness_test.jl
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
```

Full-chain's remaining receiving is specific: apply this producer on its
actual combined head; qualify supplied output through real task preparation,
Worker reads and comparison, preserving complete N/F/R and exact numerical
conventions. Select how the existing consumer supplies the witness and native
operation budget; merely adding the profile name to automatic choices does
not supply them. Check unavailable interpretation without category rejection,
original read-only inputs and blind-role exposure. Record the accepting
source separately. Numerical methods only co-reviews a changed observable
meaning; no ED/DMRG implementation or new full research campaign is requested.

### Published producer qualification — 2026-10-01

The isolated publication selects only `220bdca4`'s producer and native
prerequisite `bdadd009`, also present in #112, onto main `8bdc2260`.
It excludes the remaining #112 tools, #113 records, sender checkpoint and
`e67471fb`. After main #121 is received, exact head `2bb635ab` passes the
ordinary G0/G1 gate in 833.37 s, maximum RSS 3,048,488,960 bytes and zero swaps.
Independent reviews find no actionable defect at their recorded scopes.
PR #125 merges at `5ca520ce`; its whole source tree equals the qualified head.

The assembled producer `423a31ef` passed 101 Python tests, 169 native
unitary-witness assertions, 107 native refinement assertions, native-process
and lifecycle controls (178.62 s, peak RSS 2,195,701,760 bytes). Original A2
reproduced all saved modular values and 343 fusion-character checks in
16.332 s with 59 progress events; weighted affine remained `DEGENERATE`
(14.098 s), and its identity metric a scoped `UNRESOLVED` (16.042 s).
All 110 observed original files were unchanged; the combined original-read
process took 46.81 s, peak RSS 1,822,785,536 bytes. These observations retain
their actual source and input scopes, not a fresh whole-theory qualification.

The creator-owned `WORK/theory-matrix-tqft-pr.6pIyniSZ` retains bounded
publication logs and recoverable source, not copied category databases.
No receiver depends on that checkout after publication. The pending task/
Worker/comparison join needs the witness and explicit budget, not another
matrix proof or an automatic profile-name change.

### Existing supplied-output consumer probe — 2026-10-01

The next bounded theory check reuses frozen `2bb635ab`, whose entire source
tree equals published main `5ca520ce`, and the original parents/witnesses above.
It establishes what the existing explicit-input route already does before
full-chain changes the automatic route. No production source is changed.

| Original subject | Producer and existing consumers |
| --- | --- |
| Unitary A2, rank 7 / maximum multiplicity 2 | The producer returns `interpreted` in 18.213 s with 59 progress events. Exact S and twists match the saved ribbon study; genus 0--3 examples remain `1, 7, 148, 9360`. Actual `prepare_lattice_task(interpretation=...)` and paged `lattice-proposal.read` preserve all 40,004 interpretation bytes and the complete category. |
| Weighted affine, rank 11 / maximum multiplicity 9 | The producer returns native `DEGENERATE`, publicly `inapplicable`, in 15.383 s with 45 progress events. The same task/Worker route preserves all 1,834 output bytes and the complete category, with no positive derived predictions. This is not category rejection. |

For both inputs, task preparation and Worker reads pass while subprocess
launch is forbidden; altered presentation association is refused before task
publication. Interpretation qualification stays with the producer. The
receiving reader binds the exact original subject and declared scope; it is
not another mathematical verifier or permission to trust arbitrary predictions.

The existing deterministic `finite_quantity_comparison` accepts the positive
output's algebraic total dimension and keeps `physical_regime` explicitly
unestablished. This uses a **synthetic** TEE diagnostic with no numerical error
allowance, not numerical research. The degenerate input returns
`prediction_unavailable`. This check does **not** exercise an actual numerical
archive, target-comparison Worker, live model, blind-role study or automatic
research-loop integration; those outcomes must not be inferred from it.

The remaining connection is now localized: `prepare_lattice_task`'s
profile-only path calls `interpret_category_input` without `witness` or
`seconds`. Selecting `MATRIX_PROFILE` alone therefore returns `inapplicable`
when uninterpreted input is allowed, while preserving the complete category.
The explicit qualified-output route already works. Full-chain should select
how its existing task/operator/research-loop entry supplies the exact witness
and operation budget, then qualify actual role exposure and comparison on its
combined head. This requires neither a second interpreter/store nor a new
parent proof. Theory supplies semantic co-review, not a competing consumer.

The whole control finishes in 34.46 s, maximum RSS 1,767,292,928 bytes, zero
swaps; all 110 observed original files are byte-identical. Task/Worker scratch
is temporary and removed. `WORK/theory-matrix-consumer.MjKIIOMc` retains the
small probe and logs, with no copied source, environment or category DB. An
initial probe-loader failure is retained separately: diagnostic reports may
contain floating-point timings and are read as reports, not as exact category
JSON. The corrected probe uses the existing task serializer without changing
any production decoder. This closes the bounded theory probe, not F-R2
integration, whole P1-A/P1-R or release qualification.

## The unresolved scale decision

**Deferred decision input.** The user places the three-session scale decision
after the agreed implementations and actual consumer receiving. The current
300-source /120,000-line requirement remains in force; no target, census rule,
release capability or session ownership is changed by this packet. F-R2 is
closed at its published supplied-witness scope; remaining justified work does
not wait for a scale decision.

### Facts to agree before choosing a plan

The [current source counts](../../STATUS.md#repository-contraction-and-scientific-evidence)
give 458 sources /225,370 lines, including tests, on `a16365886` plus the
qualified reconstruction delta. Against the approved **300 /120,000**, the
local **158-source /105,370-line** gap is not covered by the qualified replacement
map. Published main and older local counts retain their original sources.
These measurements are neither a deletion budget nor a census of every
session's latest tree.

Keep three measurements separate: the actual selected request's control path,
its necessary mathematical kernels, and the test-inclusive physical repository.
Neither loaded-module counts nor the union of every possible backend describes
one executed request. The [original ceiling rationale](p1r-release-target-review-2026-09-21.md#evidence-and-the-original-rationale)
used multiples of the then-current core, not a replacement estimate for today's
three research systems. The [core review correction](p1r-release-target-review-2026-09-21.md#the-running-core-is-not-the-whole-repository-census)
also requires a justified smaller actual core; growth elsewhere is not a reason
to abandon that requirement. This distinction does not itself relax either
the whole-repository ceiling or the structural acceptance conditions.

The earlier [disjoint ownership calculation](p1r-release-target-review-2026-09-21.md#post-receiving-structural-decision-input--2026-09-30)
shows why assigning the whole gap to theory while fixing all other regions is
not a sufficient plan. It is not a proof that a smaller architecture is
impossible. Necessary mathematical owners and independent controls have not
been shown obsolete. Relabelling sources, excluding tests, arbitrary file
merging or compressing code cannot resolve this obligation.

### Three-session discussion evidence

The following owner-authored additions were reviewed locally on 2026-10-01.
Both were uncommitted at that review. Full-chain subsequently commits them in
`02498093`, with its explicit local record/guidance receiving conclusion.
These remain attributed owner evidence, not newly repeated theory tests or a
decision changing constraints; numerical scientific acceptance is separate.

- Full-chain: `docs/reports/theory-receiving-closeout-2026-09-29.md`, section
  "Theory handoff reviewed on main #138". On `2dd53d46` it reports 39 existing
  interpretation/handoff controls, five catalogue controls, original A2/affine
  task/Worker/comparison/feedback checks and central-module N/F proof/task/method
  reads. The matrix control uses actual small ED and entropy subtraction on a
  dimension-16 fixture, not a realization of A2 or affine. All 110 original
  matrix files and 334 central-module input files are reported unchanged.
  Local receiving is recorded in `02498093`; separate scientific-record
  and guidance publication is complete through #141/#142. The Multiplicity Laws intake is not
  a verified category batch.
- Numerical methods: `docs/reports/numerical-e2e-corrections-2026-10-01.md`,
  section "Numerical contribution to the joint P1-R discussion". It separates
  solver/state, spectral, measurement, research, execution and retained-evidence
  responsibilities. Its ordered-Ising reopening probe reads four ED archives
  totalling 286,305,170 bytes once each, in about 0.28 seconds overall, while
  50 metadata paths are read twice, adding 8,066,310 bytes. This identifies a
  bounded F-R3 inspection candidate, not a large proven bottleneck, MPS coverage
  or permission for cross-operation caching. F-R4 must preserve scientific,
  checkpoint, pending-job and transport lifetimes. Numerical #136 scientific
  acceptance remains separate from these interface and repair checks.

Both replies support proceeding with F-R2 without waiting for a long numerical
campaign and tracing F-R3/F-R4 before selecting replacements. Neither provides
sufficient verified whole-repository savings. Theory retains P1-A capability
qualification and its owned P1-R work; full-chain coordinates the shared joins
and continues lattice research; numerical methods retains its scientific
development and acceptance. No new framework, numeric target or release duty
follows from this documentation reconciliation.

### What each session brings to the discussion

| Session | Existing evidence and requested contribution | Boundary |
| --- | --- | --- |
| Theory/category/TQFT | Bring the current theory owner map, qualified responsibility replacements, native/flat-source dispositions and F-R2 producer/consumer distinction. Identify any further complete responsibility that can be replaced or retired, with its current scientific consumers and supported extension needs. State unknowns rather than promising the entire remaining scale reduction. | Preserve complete scalar/matrix NF/NFR, exact coordinates, scoped identity, original reads and necessary independent mathematics. A `claim-scoped` label, large file or unexecuted optional path is not a deletion proof. Existing qualified deliveries are not restarted. |
| Full-chain/lattice | Use the `02498093` responsibility map, committed receiving evidence and independently reviewed #141–#144 publication. Qualify subsequent changes separately; coordinate nonoverlapping owner outcomes and the combined release boundary. | F-R1/F-R5 are closed at their scopes. The bounded joins do not establish sufficient scale reduction or justify retiring whole scientific/recovery owners. Preserve isolated roles, original observations, continuation/recovery and distinct comparison authority. |
| Numerical methods/execution | Use the responsibility review and bounded F-R3 probe above. Co-review concrete F-R2 quantity changes, extend affected F-R3/F-R4 consumer traces where needed, and qualify a replacement only when its full responsibility is established. Continue numerical capability work and independent #136 acceptance. | Numerical methods owns these implementations and qualification. Theory does not replace ED/DMRG, state validation or job lifecycle. Local numerical fixes and a theory semantic co-review do not establish final numerical acceptance. |

For each proposed work unit, the existing owner record should identify the
responsibility and affected complete path, successor and predecessor if any,
preserved premises/independence/original reads, extension behavior, validation,
dependencies and source-backed net effect. Distinguish observed savings from
estimates and unresolved opportunities. Reuse existing inventories and completed
reviews; no new registry, mandatory per-file forms or repeated all-repository
census is requested. Full-chain combines only nonoverlapping owner outcomes.

### Decisions to record after discussion

1. Confirm the first-release capabilities and retained research interfaces for
   all three systems. Do not silently trade away science to satisfy a count or
   make every optional research question a release condition.
2. Identify the remaining core-chain structural work and how its complete
   consumers demonstrate clear ownership/data flow, maintainability, practical
   extension/replacement and preserved science. These five
   [P1-R conditions](../ROADMAP.md#p1-r--physical-repository-focus-and-usability)
   remain necessary whatever numeric outcome is chosen.
3. Complete the agreed owner implementations and affected consumer receiving.
   Record actual changes, preserved guarantees and net effects in the existing
   owner reports; do not book proposed reductions as completed savings.
4. Only then choose a sufficient remaining plan for the whole-repository
   ceiling, or explicitly decide a revised scope/constraint using the actual
   resulting code and tradeoffs. A missing plan is not an impossibility proof;
   no relaxation is preselected. Reconcile the existing roadmap and receiving
   records, then qualify F-R6. A document, gate or code count alone does not
   establish P1-R completion.

Before that deferred decision, preserve the current constraints and complete
the agreed implementations and consumer receiving. It constrains changes to
release scope and the unsupported whole-P1-R completion claim, not concrete
correctness repairs or separately justified theory research. No source removal,
cross-owner edit or automatic remote publication is authorized by this brief.

## Bounded receiving for the later intake repair

The repair is independently received at `3891a50c` in PR #137. These commands
remain focused regression controls for affected joins, not a second receiving
assignment. The receiver additionally checks retained diagnostics versus
privacy exclusion in the existing typed-nonresult control:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m unittest \
  autotqft.search.programs.method_development_test.MethodDevelopmentAdvertisementTest.test_failed_output_retention_covers_the_whole_ingestion_boundary \
  autotqft.search.programs.method_development_test.MethodDevelopmentAdvertisementTest.test_output_retention_preserves_intake_guards_and_single_success_copy
```

The [sender qualification](theory-receiving-closeout-2026-09-29.md#one-failed-output-disposition)
contains 28 focused controls, including 20 new subcases, actual confined
revision/fresh proof and interrupted accounting. Reuse that evidence for
unchanged mathematics; select additional receiver checks for affected joins.
The tests clean their temporary outputs and need no new environment, category
copy, full-rank computation or model campaign. These two tests alone do not
qualify #121 or whole M3.

## Local reconstruction batches for the next receiving unit — 2026-10-03

The theory tree at `a16365886` plus its bounded working delta qualifies inherited
capabilities and three small code repairs, not the first three architectural
[cutovers](../design/theory-development-execution-plan.md#finite-transition-to-the-first-release).
The subsequent control-path review through `f2bbe6c76` corrects that earlier
batch-completion interpretation: the ordinary Worker-to-`run_real` orchestration
is unchanged. The [minimum mainline scope](../design/theory-development-execution-plan.md#minimum-mainline-scope)
defines the actual replacement and caller work still required. The three code
units have local commits `deda4230`, `ed4ed77f` and `ffa06082`, not independent
acceptance or remote publication. This is not a
request to repeat closed F-R2/F-R3/F-R4 work. [Current status](../../STATUS.md#current-code-state)
and the [unit reports](p1r-release-target-review-2026-09-21.md#independent-complete-verification-boundary--2026-10-03)
give the implementation, failures, checks and original-evidence scopes.

The actual consumer deltas are the default qualified scalar complete-verifier
route and the retirement of the scalar-only subcategory proposal in favor of
the common `FUSION`/`BRAIDED` profiles. Completed original results remain
readable; old pending proposals use the current profile when proposed again.
No category input schema, full-chain task format or physical interpretation
changes. The additional internal repair restores the finite-family quotient's
missing staged gauge-compiler dependency; theory owns its native qualification.

The [combined local reconciliation](p1r-release-target-review-2026-09-21.md#combined-reconstruction-and-receiving-boundary--2026-10-03)
traces these changes against all five structural conditions and the inherited
release capabilities. It does not establish joint acceptance or resolve the
physical scale gap. Keep the following coherent source units identifiable when
selecting the combined delivery and later PRs:

| Theory delivery unit | Owned change and review boundary |
| --- | --- |
| Direct verification: `deda4230` | `verification/closed_object.py` and its object-executor control use the qualified Python scalar route from the ordinary entry. Matrix/native domains and proof subjects remain unchanged. |
| Subcategory caller cutover: `ed4ed77f` | `search/subcategory.py`, the completion table and stacking caller use common NF/NFR profiles; the three affected constructor/Worker tests follow those callers. Do not restore the obsolete scalar-only proposal alias. Original completed records keep their proof-bound reader. |
| Isolated quotient repair: `ffa06082` | `identity/scalar_quotient.py` and its existing progress test include the shared native gauge compiler in the actual staged source set. F and F/R coverage/quotient evidence keeps its original scope. |
| Shared guidance and qualification | Review the explicit mainline scope and corrected execution order separately from the three repairs. Inherited-path qualification does not complete the planned control replacement. Historical C2/campaign science and other unpublished branch records retain separate attribution and claim-selected receiving; they are not all consumer implementation changes. |

The selected combined source is **`9c454a0d`**. Its [ordinary gate and full
Worker/method regressions pass](p1r-release-target-review-2026-09-21.md#selected-reconstruction-delivery-qualification--2026-10-03):
127 Worker/method tests and 31 common consumers, no skips, plus the native
scientific kernel; 2,630.36 s overall, terminal exit 0. The source stayed clean.
This source contains the three code units and coherent guidance; the subsequent
records-only commit documents the run without adding implementation. The later
scope clarification changes documentation, not that tested implementation.
Keep tested source, independent review, actual receiving and publication distinct.
The owned frozen copy is retired after checks; source is recoverable in Git
and logs/configuration remain in the report's local work location. Receiving
does not depend on that expanded copy. No receiving or publication is claimed.

Receiving should check the unchanged complete category/task/Worker consumers
against that source, preserving
NF/NFR, exact coordinates and optional metadata. Reuse the recorded high-rank
and real method-study evidence where unchanged. There is no requirement to
rerun R4, create another model campaign, copy a DB or ask the numerical session
to review unchanged physical meaning. Record the actual accepting source
separately. Theory's bounded source/consumer reconciliation can conclude
locally without waiting for unrelated numerical development. The ordinary and
affected qualification above closes the baseline-check duty for this source,
not the theory reconstruction. Next theory must reorganize the shared control
and product path and switch real callers; supply changed public behavior and
affected evidence in a later usable receiving unit. Review/receiving of these
three repairs can proceed separately and does not block that implementation.
Complete the actual theory cutovers, agreed other-owner implementations and
receiving before the joint structural/scale decision; keep existing constraints
in force rather than repeating smaller local cuts.

## Candidate execution and evidence boundary — 2026-10-03

The first actual control/result cutover is locally implemented and focused-tested
after the preceding inheritance baseline. Its
[implementation and qualification record](p1r-release-target-review-2026-09-21.md#candidate-execution-and-evidence-boundary--2026-10-03)
is separate from the three earlier small repairs; it does not close the whole
first reconstruction batch.

For receiving, compare the Worker/accounting output and actual category/task
reader on the new `search.execution.CandidateExecution` path. The evidence
owner no longer invokes mathematics. Complete verification outcomes, original
NF/NFR bytes and schemas, optional identity and physical-interpretation scope
are unchanged. The direct executor CLI moves to `autotqft.search.execution`;
the original category/proof readers remain in place. The known-category
reference caller and maintained operator/DSH guides have been switched.

Review successful proof retention before identity failure/interruption, writer
failure and refusal to adopt an existing path; also check real matrix NF/NFR
and invalid F/R feedback. The sender tests cover these joins. No shared
transport, lattice/numerical implementation or runtime-agent instruction is
changed. Receiving is pending; no accepting commit or publication is claimed.
Theory's following complete-data intake cutover is described below. Method-loop
and remaining reconstruction work do not wait for unrelated owner work.
No category/proof DB is copied or rewritten.

## Supplied complete-data receiving — 2026-10-03

The next unit over `f7599c9ac` removes the presented passthrough constructor.
The [implementation and qualification record](p1r-release-target-review-2026-09-21.md#supplied-complete-data-cutover--2026-10-03)
is the producer evidence, not independent acceptance. Supplied complete NF/NFR
keeps the original candidate, method/input document, exact spec, full proof and
optional identity; new output has no synthetic CONSTRUCTION file or constructor
route. Actual mathematical constructions retain those fields and useful data.
The current result schema permits both shapes, and original DB/proof bytes are
unchanged. No format version or permanent migration layer is added.

Full-chain receiving should review the narrow `lattice_task.prepare_lattice_task`
change together with this producer: choose task attachments by the checked
archive type, not construction presence or identity status. The preceding code
mislabels a construction-free result as a receipt and omits its real source
and proof attachments. Check supplied scalar NFR with identity, supplied NF and
genuine-multiplicity NFR without identity, bare proofs, and unchanged real
constructions. Receipt/result names must resolve to the actual original bytes;
all method inputs, explicit zeros and optional exact proof inputs must survive.
No new interpretation, physical claim, runtime-agent permission or numerical
implementation is part of this unit.

The sender exercises actual task preparation and lattice Worker reads; the
receiver still records its accepting commit and affected consumer checks.
Until then integration and publication remain pending. Do not request another
known-category research campaign or repeat unaffected mathematical proofs for
this packaging change. No new persistent test DB or frozen checkout is retained.

## Independent complete-method products — 2026-10-03

The subsequent runtime cutover over `b22190116` replaces the intermediate
generated/reused-method packaging above. Its
[implementation and qualification record](p1r-release-target-review-2026-09-21.md#complete-method-input-and-independent-product-cutover--2026-10-03)
tracks the affected chain. It is not a request to accept the old and new method
packaging as two permanent runtime interfaces.

New complete method output is a spec or spec plus mathematical auxiliary inputs,
not a presented parameter/candidate. Its complete category/proof is the existing
closed-proof product under `verification/<ordinal>`. The run's method/version,
source, experiment and input remain research records; optional scalar identity
is a separately bound kernel. `retained_root` identifies the actual product.
The input ID is an opaque run-local occurrence, not a mathematical identity.
Structured construction results and existing original proofs keep their current
readers until their own bounded replacement is qualified. No completed DB is
rewritten and no new category format or schema version is introduced.

For receiving, review these actual joins on the delivered source:

- `inspect_category_run` connects the exact method input/profile and all selected
  auxiliary inputs to the original proof; the exported proposal view keeps the
  method provenance. `export_category_input` opens the proof independently of
  the run and does not invent construction metadata or identity.
- Complete validity without identity is `verifier_positive`. An optional identity
  failure does not erase a retained complete category; verifier/proof-retention
  failure does not create one. DSH accounting and feedback distinguish complete
  yield from identity/novelty. Neither status implies physical qualification.
- Bare-proof task attachments, original reads, selected matrix comparisons,
  retained-input method reuse and explicit browser identity reads preserve the
  original mathematical values and do not re-run construction or verification.
  The scalar run identity join rejects changed kernel/proof bindings separately
  from complete-category access.

Sender tests include actual category/task consumers and the DSH host with a
disclosed scripted provider. They do not substitute for independent receiver
acceptance or constitute a live-model discovery study. Record the receiver's
actual accepting commit and affected consumer checks; no receiving commit is
claimed here. No transport implementation, numerical/lattice research or role
permission changes are requested. Do not repeat unchanged high-rank proofs or
create another campaign/registry merely for acknowledgment.

## This packet's completion boundary

The [subsequent architecture audit](p1r-release-target-review-2026-09-21.md#reconstruction-boundary-reset--2026-10-03)
reopens structural completion of the former first two theory batches. Their
useful supplied-data/task attachment repair and focused scientific evidence
remain the bounded receiving subject above; accepting it would not accept the
future framework design. The corrected theory plan no longer prescribes the
old candidate/parameter/result protocol as the successor interface. No new
public API or replacement framework is delivered by this planning correction.
Review future public boundaries before their cutover, and accept usable actual
consumers incrementally. This does not reopen closed F-R units or assign
numerical/lattice implementation to theory.

The subsequent [method-caller closeout](p1r-release-target-review-2026-09-21.md#open-method-caller-closeout--2026-10-03)
qualifies generated/reused methods, failure/revision and separate research
products on that supplied-data path. It adds no further public result format,
role permission or receiving task. Include its honest construction-free
feedback and producer regression evidence with the same bounded delivery;
do not require a separate full-chain campaign or acceptance cycle for it.

The packet supplies the three-session discussion input, the bounded theory
structural return, the approved implementation-first order and the next local
reconstruction receiving boundary. F-R2 and the
earlier intake repair are published, not a new receiving queue. The earlier
delivery makes construction reference/route optional together in the existing
result contract; the current complete-method delivery removes that result
wrapper from fresh method outputs and uses the existing proof product. Neither
changes a completed DB, permission or other-owner worktree. Source,
qualification, receiver acceptance and publication remain separate; neither
the packet nor a producer pass closes P1-A/P1-R or the source-size gap.
Original evidence stays at its existing location and Git retains source.
Record agreed decisions and actual accepting commits in the existing plan,
receiving reports and current status, not a new task system.

### Mathematical-construction boundary follow-through — 2026-10-03

Keep this with the current theory reconstruction delivery, not another
full-chain experiment or public-data migration. The preceding complete-method
cutover remains its base. Pointed, TY and full-subcategory mathematics now
have independent `completion` owners accepting mathematical arguments;
proposal domains and schema dispatch stay in `search`. The reverse
`completion.finite_symmetry` owner is retired. Current source callers move to
their real owners; no forwarding alias is required for development tests.

Complete N/F(/R), exact conventions and available group/module/fusion-basis
information are unchanged. Original retained reads call the independent
restriction relation rather than current proposal validation. This does not
change a completed DB, public result schema, physical interpretation, method
permission or numerical implementation.

The [construction qualification](p1r-release-target-review-2026-09-21.md#construction-mathematics-and-research-dispatch--2026-10-03)
records 1,091 equal complete outputs, twelve research-unavailable proof paths,
the affected caller controls and their limits. Receiving should check current
imports and actual original category/task consumers on the accepting head.
Do not repeat all mathematical campaigns merely to acknowledge an owner move.
Structured category product ownership and remaining mathematical imports are
still a theory task before combined capability/receiving closeout; this packet
does not claim either independent acceptance or whole P1-A/P1-R completion.

### Structured Worker product follow-through — 2026-10-04

The bounded unit over `5cefec5d1` removes the second structured RESULT from new
Worker attempts. See the [implementation and qualification](p1r-release-target-review-2026-09-21.md#structured-worker-independent-products--2026-10-04).
This belongs with the complete-method product cutover, not numerical changes
or another research campaign. Original completed databases are unchanged.

New structured and complete-method outputs share the independent complete
proof under `verification/<ordinal>`. `retained_root` names that actual product;
the run retains proposal/method provenance and optional identity. A proved
category with unknown/failed identity stays `verifier_positive`. Ordinary
category reads need neither the producer nor its research records.

Construction-group/module/fusion-basis information remains available as optional
subject-bound `CONSTRUCTION.json`, without another spec or validity claim. The
public reader and task attachment owner carry its exact bytes; consumers must
not assume that every construction artifact has the original archive envelope.
Read it through `category_input.read_category_input`/`read_category_artifacts`,
and use the advertised references and claim scope. Group/module data is not
physical symmetry or an independent representation proof.

Receiving should exercise actual category/run selection, prepared task and
Worker reads, retained-input reuse and scoped matrix comparison on the accepting
head. Preserve exact NF/NFR, genuine multiplicity, basis/field premises,
nonresults and optional identity. The public export has no invented source
candidate/parameter: original research provenance is in the run feedback.
Record an accepting commit and affected consumer evidence separately; sender
tests do not establish independent receiving. No lattice/numerical algorithm,
permission, external package change or repeat high-rank campaign is requested.

The direct CLI and original structured archive still need theory-owned caller
disposition before retirement. This packet does not claim whole reconstruction,
independent acceptance or publication.

### Deligne complete-input follow-through — 2026-10-04

This bounded unit is based on `027813aad` and belongs to the same theory
reconstruction delivery. The [source boundary and qualification](p1r-release-target-review-2026-09-21.md#deligne-mathematics-and-complete-stacking-inputs--2026-10-04)
distinguish unchanged mathematics from the changed caller path.

Direct tensor-product callers import `completion.deligne`; there is no
`search.deligne` compatibility alias. Whole and explicitly selected products
still provide complete scalar/matrix N/F or N/F/R in the same gauge and basis.
The ordinary stacking verbs and selection/allocation policy are unchanged.
Their candidate artifacts now contain plain complete input, with the declared
`categorical_profile` in the run row, just like complete experimental output.
The opaque run-local candidate ID is not a category identity. Parent selections,
deterministic construction origin, failed slots and cost remain research data;
the complete proof remains independently readable.

Receiving should check actual stacking proposal/validation and complete-category
selection alongside method output on its accepting head. Preserve repeated
attempts, supplied NF/NFR, original proofs and unknown identity. Do not parse a
candidate ID as a digest or assume that every candidate artifact is a parameter
envelope. The host already consumes complete method inputs; no numerical
implementation, role permission or external-package change is requested.
Record actual receiving separately from this sender's qualification. The old
direct CLI/archive disposition and whole P1-A/P1-R closeout remain open.

### Theory review of the joint host boundary — 2026-10-04

Reviewed full-chain's working `docs/design/fullchain-p1r-replacement-plan.md`
and `docs/FULLCHAIN_PARALLEL_WORK.md` at `3fd8be078` plus their uncommitted
host/Worker and receiving sections, against theory `937c9cfc3`. This is a scoped
design reception, not a merge, qualification of the other worktree or a recorded
consumer accepting commit. Other owners' files and scientific evidence were read
only. The [theory plan](../design/theory-development-execution-plan.md#theory-research-and-the-dsh-adapter)
owns the resulting implementation boundary; the roadmap owns its priority.

- Accept explicit scientific/host boundaries, independent complete products and
  useful qualified DSH services. Preserve theory's open method execution,
  mathematical reduction, failure feedback, revision and reusable findings;
  do not reduce theory to a fixed constructor menu or a kernel-only package.
- Accept one editing owner per coupled common-adapter change, which may be
  theory, numerical methods or full-chain. Full-chain coordinates integration
  and actual receiving; role contexts/grants remain separate. This is not a
  mandate for another runtime, domain Worker forks or a universal Context.
- Research source and necessary state must remain scientifically usable without
  reviving an entire model conversation. That does not require every host verb
  to become a standalone service or preservation of every old ledger format.
  An adapter may use its Worker; reusable mathematics and product reads may not
  require the whole Worker. Preserve the distinct native exact worker and its
  justified process/calculation reuse. Numerical C ownership does not make C a
  prerequisite of every theory call.
- Correct the joint draft's old `validate_candidate -> run_real` replacement
  description when integrating this node. New Worker inputs already call the
  independent closed verifier and proof writer. Direct CLI, known-reference and
  old structured-archive uses remain; the Deligne and structured-product switches
  are complete at their sender-qualified scopes, not future implementation work.
- The receiving audit reproduces an old full-chain reader rejecting a complete
  proof with optional `CONSTRUCTION.json`. Receive proof/context readers, export
  and affected task/candidate consumers together; do not strip useful context,
  weaken proof bindings or require optional identity/physical interpretation.
  The receiver's reported controls are its evidence, not newly rerun theory tests.

No new first-release algorithm, permission, host choice or mathematical campaign
is introduced. The next implementation closes actual direct/archive consumers,
then demonstrated method/reuse coupling. Mathematical/performance and Python/native
changes need concrete whole-path value; capabilities and actual receiving are
reconciled before joint structural/scale and release acceptance. Independent
owner work continues between usable deliveries.

The affected active-document diff, three distinct added local link targets and
anchors, exact checkpoint JSON, task-ledger validation and targeted privacy
scan pass. This documentation unit runs no new algebra, live agent or release
gate; prior mathematical qualification retains its recorded scope.

### Known-reference caller cutover — 2026-10-04

Theory owns this bounded category-intake change in `realization/reference_study.py`.
The existing toric-code/three-fermion controls now use mathematical bicharacter
coordinates, the ordinary complete verifier/proof writer, optional construction
information and the public reader. No parameter, candidate or RESULT archive is
created, and identity is not a validity prerequisite. Selected coordinates are
recorded with input selection. `derive_pointed_data` takes the actual matrix,
not a parameter envelope; its existing callers are updated. Lattice/numerical
algorithms, role exposure and physical qualification are unchanged.

Forty-six tests pass across `realization.reference_study_test`,
`lattice.target_handoff_example_test` and
`realization.category_input_test.FusionGroupMapTest`. They include actual
proposal/Worker consumption, a cold process excluding search/DSH/old archives,
proof-only reads with construction/verification unavailable, exact input and
original-file preservation, wrong-category and failed-proof refusal, and the
existing physical/construction distinctions. Final caller review also reproduced
the need for explicit N/F/R proof scope: actual native NF-only proofs may retain
R data but cannot satisfy this braided-control entry. The caller now checks the
public export's qualified completeness, not merely the presence of R. This
native control runs with `AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY=1`, set for the
reported final suite; all 46 tests pass without skips. The dense-N control first
reproduced an old interpretation refusal of explicit zero rows; the local
mathematical comparison now ignores only those already validated zeros without
changing retained data. Sparse and dense complete proofs yield the same
interpretation. The final native-inclusive run took about 38.5 seconds; no comparative
performance gain or broader mathematical qualification is claimed.

This leaves the old standalone structured CLI as the remaining production
`CandidateExecution` writer caller. Its dedicated tests and the original
structured-archive readers still need disposition; they are not retired by
this change. Other-owner worktrees and completed DBs were untouched. Test
outputs were scoped temporary directories and cleaned on exit; no new frozen
source, environment copy or heavy process was created. Source-lifecycle,
diff and targeted privacy checks qualify only this unit. Receive this caller
delta with the already pending proof/context consumer set; sender checks are
not independent full-chain receiving or whole P1-A/P1-R acceptance.

### Direct structured CLI and archive-writer retirement — 2026-10-04

This unit closes the remaining production compact-archive writer, not the
whole theory reconstruction. A direct structured parameter now follows:
mathematical resolution → complete NF/NFR verification → one independent
complete proof. The CLI is `python -m autotqft.search.execution parameter.json
fresh-proof-directory`; plain complete data still uses `closed_object`
directly. Useful original construction information is optional beside the proof,
without a second presentation. Identity, source exposure and research provenance
remain separate responsibilities, not conditions of category validity.

`CandidateExecution`, its second output/state machine and duplicate proof
binding, and the production `finite_symmetry` archive writer are retired.
Progress observation stays with execution. Existing original-reader controls
use an explicit test-only archive fixture, not a runtime compatibility API;
obsolete writer-lifecycle tests are replaced by live CLI/Worker failure controls.
No new source file, registry, schema, execution framework or method manager is
introduced. The browser test's fixture call changes, not DSH or Worker runtime.
The two production owners shrink by 255 lines net; that is an effect of removing
the duplicate path, not a P1-R acceptance criterion.

The original archive's scientific boundary matters: its complete spec,
receipt/kernel and original joins do not necessarily include every raw
runtime/implementation artifact needed by the independent proof reader.
`evidence.finite_symmetry` therefore remains a scoped **read-only** v4 owner.
Do not rename an old receipt into a new proof, supply today's implementation
bytes as original evidence, or rerun a completed DB automatically. Necessary
older-format reads/conversions use the producing revision and actual evidence.
No stored DB or completed proof is migrated by this unit.

Validation on the final source:

- 76 tests pass without skips in 25.664 s: `search.presented_test`,
  `realization.category_input_test.CategoryInputTest`, the method-development
  complete-scalar control, the Worker construction/group/representation control,
  and the browser-driver test module. The native control is explicitly enabled
  with `AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY=1`.
- The CLI controls include real complete scalar NF/NFR and genuine-multiplicity
  matrix NF, cold producer/read processes without Worker or old archives,
  exact complete bytes/profile, a DISPROVED associator, retained
  IMPLEMENTATION_FAILURE, propagated resource/interruption failures, bad-output
  refusal and complete-proof survival after optional-information failure.
  Auxiliary basis/coordinate/source forwarding is separately tested as a caller
  boundary with no mocked positive mathematical verdict.
- `evidence.finite_symmetry_test`, `search.pointed_quadratic_test`,
  `search.braided_ty_e3_test` and `search.quantum_group_test` pass.
  The latter includes four complete A1 controls, cross-path/adverse checks and
  33 unchanged original files. Pointed optional Julia/orbit campaigns are not
  rerun. These are inherited mathematical and original-read controls, not a
  new-category search or comparative performance measurement.

Affected active commands and owner/consumer documents are updated in place.
Full release qualification, live-agent search and independent downstream
receiving are not rerun or claimed. Receive this caller change together with
the already pending proof/context/exporter consumer set; the archive fixture
does not need to become a downstream production dependency.

Self-review: conclude this unit and move to demonstrated method/reuse coupling,
then capability/actual-consumer reconciliation and joint release/scale closeout.
Do not continue polishing the retired CLI or reopen unchanged mathematics.
Tests use scoped temporary data cleaned on exit; no new retained checkout,
environment copy or computation is needed by this delivery. Other-owner source
and mathematical kernels are unchanged.

### Method source and reuse ownership — 2026-10-04

This bounded audit follows the direct CLI/writer unit at `d8965ddf9`. The
remaining method chain does not justify another runtime or a wholesale split
of its verbs:

| Responsibility | Result of the owner review |
| --- | --- |
| Exact mathematics and confined execution | Reuse the independent mathematical modules and existing Python/Julia executors. Generated helpers are untrusted tools, not verification authority. |
| Current method creation | Capture current helpers only while publishing a new version. The previous eager module-level capture made even recorded-method imports depend on today's helper files. |
| Recorded execution/reuse | Select original source/helpers; keep prior-root authorization, current execution grants and explicit withdrawal in the host. No current-source equality lock or inherited result. |
| History, feedback and products | Keep attempt accounting and report selections in the existing research record. Complete output joins the independent proof path; reports need no category. Original proof reads do not reconstruct a research manager. |

The eager dependency is reproduced against the base with only current
mathematical resource access refused, not third-party schema resources.
Current Python helper capture now happens in version publication, as native
helper capture already did. Program assembly requires the selected helper
explicitly. A failed current-helper read leaves no new version or changed
method state; it does not block the old source/history. This removes a real
dependency without installing a second method manager, source format, cache,
hash check or compatibility layer. The changed contract is private source
preparation; public verbs, grants, wire data and category products do not change.

Qualification on the final source:

- 51 tests pass without skips in 7.128 s: the coordinate-helper and method
  advertisement classes, 13 selected execution/reuse/revision controls and
  both Python confinement authority controls in `method_development_test`.
  The selected loop controls cover fresh-run adaptation, retired-statement
  reads, native grant refusal, refused-input retry, per-attempt accounting,
  interruption, malformed helper retry, partial reports, complete scalar
  proof, authorized reuse, counterexample/revision and typed nonresults.
- A fresh process imports and advertises the method tools with current
  mathematical helper access refused. Real confined tensor-basis methods read,
  execute locally and reuse their original helper, yielding equal complete
  bytes and ordinary exact positive verification. Failed/current/new helper
  controls distinguish creating a version from reading an old one.
- The current helper bundle and six Python/Julia driver-byte comparisons
  match the base. Native recorded-helper, malformed-input and grant checks
  pass; no new native mathematical run, live-agent campaign, full release gate
  or performance improvement is claimed. Prior qualified high-rank and
  genuine-multiplicity evidence is not rerun merely for this source change.

Self-review: **conclude this method-source unit**. Next reconcile the advertised
capabilities and affected consumer paths against the qualified owners, then
join actual full-chain receiving and the existing structural/scale decision.
Neither this audit nor 51 controls completes whole P1-A/P1-R or independent
receiving. The pending proof/context/exporter join remains the receiving unit;
this unchanged public method contract adds no separate downstream gate.
Tests use disposable temporary outputs; no new checkout, environment, DB
copy or retained computation is created. No other session's implementation
is modified, and no remote publication is included.

### Capability and actual-host consumer reconciliation — 2026-10-04

Starting from `f1ea3ac40`, theory owns this bounded category-consumer review in
its own worktree. The actual DSH complete-category smoke reproduces a stale
`validations/0001/RESULT.json` read after the new independent proof succeeds.
The free-exploration and named-symmetry controls contain the same retired
product assumption. Review the actual consumer join, not just replace a path
or restore the retired writer. The permitted shared-file edit is limited to
these category controls in `composition.smoke.test.ts`; no DSH dependency,
shared runtime or other-role implementation is changed. Full-chain retains
independent receiving. End the unit with affected-path qualification and the
capability/remaining-receiving disposition; a new research campaign is not
needed to test this product connection.

The dependency trace additionally finds `backends.confined.isolated_python`
importing the numerical job controller solely for six thread-environment
names. A shared-constant import would break that controller's independently
copied single-file driver; its actual lifecycle control exposed the failure.
That attempted sharing is withdrawn. The final change is theory-owned:
declare the same standard process keys locally in `backends.confined` and
remove its controller import. A six-name configuration list is not a reason
to couple execution lifetimes. Numerical source, source closure, policy and
lifecycle remain unchanged. Qualify cold theory execution with research and
realization imports forbidden, plus the existing numerical driver control.
No sibling worktree is edited.

The corrected actual-host checks follow the product instead of assuming an
archive layout. The manifest's complete-proof location must agree with the
Worker's retained product and receipt; public category export preserves the
whole presentation, and the actual run reader joins the corresponding positive
ordinal. Those reads cannot start a subprocess and leave original proof files
unchanged. Free exploration and the named symmetry entry retain the same proof,
without a legacy RESULT. Manifest and Worker fields retain their distinct
responsibilities; no additional runtime fields are introduced for the tests.

Qualification on the final source:

- Eleven selected real DSH composition tests pass in 71.21 s; the other 58
  are not selected. These cover direct and structured inputs, free exploration,
  the named symmetry entry, genuine-multiplicity NF/NFR with unknown identity,
  exact method inputs, launch grants, reuse accounting and drift termination.
  They use the pinned CLI and actual Python Worker with a scripted model,
  not a live-agent efficacy or discovery study.
- Seventy-three focused Python tests pass without skips in 5.245 s: exact
  helpers and method advertisement, direct execution and confinement authority,
  category handoff, operation catalogue/native-failure controls and yield
  reporting. The numerical driver's existing independent-process lifecycle
  control also passes with its source unchanged; the cold theory plus driver
  pair passes in 1.725 s. Counts overlap and are not added as distinct checks.
- The construction, verifier and identity mathematics are unchanged. Reuse
  their recorded high-rank and multiplicity qualifications, not the small host
  controls as a substitute for them. No full release gate or comparative
  performance result is claimed.

The resulting capability disposition is bounded to this reconstruction:

| Capability and owner | Evidence to retain; remaining obligation |
| --- | --- |
| Complete scalar/matrix NF/NFR: `verification.closed_object` and qualified exact kernels | Independent supplied-data proof/read controls and the distinct affine, D(A4), near-group and quotient studies in Status retain their scopes. Changed host paths now consume complete proofs; unrestricted arbitrary-N matrix completion is not promised. |
| Mathematical construction: `completion`; structured proposal selection: `search.execution` | The construction, Deligne, known-reference and direct-CLI units above qualify the owner separation. Reuse their exact output and cold-process controls. Selected structured domains are not general gauging/orbifold; unsupported operations remain explicit. |
| Open method research: existing research verbs plus independent executors | Original helper selection, new-version capture, exact input, grant, revision and fresh-proof controls remain qualified; the new cold execution control removes the last numerical-controller import. Reports and methods require neither a carrier category nor a new manager. |
| Scoped identity: `identity`; complete validity: verifier | Existing pair/partition proofs retain their domains. Actual NF/NFR host controls retain complete categories with identity unknown. No global distinctness or novelty follows. |
| Independent product and optional construction context: proof/construction readers; delivery: `category_input`, `category_handoff`, task consumers | Sender paths pass, including original-byte preservation and producer-free reads. The coherent proof/context/exporter/task join still needs independent full-chain receiving on its actual accepting source. |
| Bounded enumeration and external comparison: existing scoped owners | `search.bounded_scalar`, `verification.scalar_coverage`, `evidence.scalar_batch` and selected external evidence retain finite denominators and their original qualifications. They are unchanged by this cutover; no R4 census or three-DB union is inferred or newly required. |
| Original archives: scoped read-only `evidence.finite_symmetry` | Its remaining research-parameter dependency checks original v4 joins; it is not a fresh-product owner or reason to restore its writer. Missing original proof closure is never fabricated from current code. |

Self-review: **conclude this local capability/host reconciliation**. It finds
no additional first-release mathematical algorithm requirement at this scope.
Next assemble the coherent receiving source and affected instructions, then
qualify that combined delivery through the ordinary gate and actual independent
consumers. This has greater current release value than another optional case or
constant-level optimization. Independent receiving, other owners' required
implementations, active-document semantic review, the joint structural/scale
decision and final release qualification remain open. None is replaced by this
table or by a passing smoke test.

Test outputs are disposable and cleaned on exit. No new frozen checkout,
environment copy, retained campaign or DB copy is created; completed scientific
evidence and other-owner implementations are unchanged. Local delivery and
remote publication remain separate.

### Committed product receiving and browser correction — 2026-10-04

Reviewed the committed full-chain branch `receive/theory-product-input-20261004`,
not its sibling worktree's ongoing changes. `220ff890f` receives theory
`027813aad`'s independent complete proof, optional construction context and
actual task consumers; `040432d35` receives the corresponding research-record,
method and scoped comparison consumers. Their source report is
`docs/reports/theory-product-intake-receiving-2026-10-04.md` in those commits.
The four public proof/context/export/run-reader source files match theory's
`b03913d0f`. This closes that earlier receiving scope, not the later whole branch
or remote publication. Earlier pending statements above retain their dated scope.

The receiver's browser correction is a real missing caller switch. Reproduced
on theory: the actual structured Worker retains a positive complete category
and a separate identity, but the browser verifier case opens only the category
product, sees no embedded identity and reports failure. Now it forwards the
selected validation ordinal to the existing public run reader. No identity
is inserted into the proof or inferred from another result. Method cases already
select their validation; complete-proof-only cases intentionally need no identity.
The operator, direct-category selection and operational yield readers retain
their distinct product/original-run scopes. No new reader or compatibility
wrapper is needed.

Theory receives the browser fix and its regression, plus the receiver's two
optional-context tests and prepared-task producer-retirement test. It does not
restore the receiver's older `CandidateExecution`, fixture calls or Deligne
location over newer theory changes, and does not import lattice/numerical
implementation. The new tests preserve their full-chain origin; one explicitly
closes its test Worker during cleanup.

All **88 tests pass without skips in 64.054 s** across `category_input_test`,
`category_handoff_test` and `integrations/dsh/e2e/dsh_e2e_test.py`, with native
object verification enabled. They cover exact NF/NFR scope, optional context
versus proof authority, original-file preservation, actual prepared task/Worker
reads and producer-independent tasks. The browser transport is scripted; the
category producer and public read are real, not model inference or physical
realization. Disposable proof/task/run roots are cleaned on exit.

Theory's receiving commit is **`4e1d5ead5`**. Remaining receiving is the later
Deligne/stacking (`937c9cfc3`), known-reference/direct-CLI (`299a98752`,
`d8965ddf9`) and helper/executor
(`f1ea3ac40`, `b03913d0f`) delta, not the already accepted proof/context chain.
Preserve its existing qualification and test actual affected callers; no new
high-rank campaign is required for acknowledgement. The joint structural/scale
decision and final release qualification remain open.

### Combined-source qualification and receiving tail — 2026-10-04

The ordinary gate plus complete Worker/method regressions **passes** on clean
frozen source `4e1d5ead576cc592d9ef68ba92ff4a4707bca298`, from 15:23:50 to
16:04:18 UTC. Command: `scripts/prepush_suites.sh --theory-regressions`;
exit code 0, whole-command wall time 2,428.12 s and maximum process RSS
3,026,206,720 bytes. The 137 Worker/method tests pass in 1,773.996 s and the
31 common consumers in 11.383 s, both without skips; the native scientific
kernel also passes. The ordinary presented-input suite has one optional native
CLI skip, whose explicitly enabled 76-test qualification is recorded in the
[direct-CLI unit](#direct-structured-cli-and-archive-writer-retirement--2026-10-04).
This is sender qualification, not a new R4/high-rank campaign, live-agent
evaluation, independent receiving or whole-release acceptance.

`WORK/theory-reconstruction-gate-Ea8rof` retains about 3 MiB: `gate.log`,
`exit-code`, `run-gate.sh`, `run-note.txt` and `environment.local`. The clean
expanded source (about 96 MiB), empty disposable directories and completed
tmux session with its sole passive watcher are retired after process/open-file
checks. Git retains the exact source. The local environment record reuses the
prior qualified dependency configuration; that small configuration remains a
reproduction dependency, not a running task or an extra environment copy.
The run used one native/BLAS thread with isolated writable roots. No auth,
installed environment or scientific DB was copied or removed. No partial gate
resume or automatic relaunch is provided.

Later documentation changes are outside that executable source. The affected
DSH guides and skills are corrected in place: no deleted execution owner,
second RESULT product or negative interpretation of uncomputed identity.
This does not alter a role grant, program domain or mathematical predicate.
See the [five-surface semantic review](active-documentation-inventory-2026-09-24.md#independent-category-product-instructions--2026-10-04).

The subsequent read-only boundary review on `18b3a52f5` passes seven existing
controls in 1.581 s: cold independent product reads with research/constructors
and backend launch unavailable; prepared-task reads after retiring the test's
producer; optional construction publication failure; cold method import without
current helper capture; independent confined Python execution; a bounded
research report without a carrier category; and positive proof versus identity
or failed retention. No new implementation gap was identified at this scope.
Current entry diagrams now state optional identity separately from proof
retention. This review does not establish general research yield or mathematical
correctness beyond the retained qualifications.

Receive the remaining theory delta as one coherent follow-through, reviewing
these dependency boundaries rather than creating another gate for each commit:

| Boundary | Receive and check |
| --- | --- |
| Deligne mathematics and stacking caller | Independent `completion.deligne` and plain complete input from stacking; preserve exact fields, bases, all multiplicities and NF versus NFR. Reuse recorded mathematical qualification and check the actual retained-parent/stacking consumer. |
| Known-reference and direct CLI | Receive independent known-control construction, the current structured CLI and retirement of `CandidateExecution` together. Retain the original archive reader/test fixture, not the retired production writer. Include the already received browser occurrence fix when joining consumers. |
| Method source, confinement and guidance | Capture current helpers only for a new version, reuse recorded helpers under current grants, and keep independent Python execution free of numerical orchestration. Receive the affected real-host controls and corrected instructions; permissions and mathematical acceptance do not change. |

The already accepted proof/context and research-record chain is not rescheduled.
The committed receiver remains `040432d35`: its own next-boundary statement
excludes this later delta. Against qualified sender `4e1d5ead5`, the production
construction-info, closed-proof, category-input, category-handoff and browser
driver files are already byte-identical. Do not resend or overwrite that
accepted chain. The remaining source delta is the three caller/helper groups
above and their matching tests; the inventory follows the Deligne move.
Later sender changes through `18b3a52f5` are instructions/records only.
Review the actual delta on the receiver's selected source, preserving its
unrelated work; these source comparisons are not an accepting commit.
Receiver source and affected tests still need that explicit acceptance.
A sender gate pass will not supply it, close the joint structural/scale
decision, or authorize remote publication. Conclude this local qualification
unit; next integrate the scoped delivery and select further implementation only
for a named unmet release/structural condition, not another optional experiment.

### Theory-local reconstruction disposition — 2026-10-04

Review source: `4046cd9ee`; executable source is still qualified `4e1d5ead5`.
This closes the local disposition of the agreed mathematical/product and
research-caller cutovers, not independent acceptance or whole P1-A/P1-R.
The five roadmap conditions distinguish source-backed local work from the
remaining joint obligations:

| Structural condition | Local implementation and qualification | Still owed |
| --- | --- | --- |
| Scientific ownership | Construction mathematics no longer imports search dispatch; scalar/matrix verification, scoped identity and independent proof retention keep their existing owners. The required original compact-archive reader is scoped, not a second production writer. | Receiver review of the remaining caller/helper delta; preserve required independent mathematics on the joint source. |
| Direct data flow | Supplied/generated and materialized Deligne data bypass synthetic parameters; structured proposals, known controls and the CLI reach the same complete proof. Cold construction/read controls exclude research hosts; later reads also exclude constructors and backend launches. | The later direct-CLI/stacking consumers are not accepted by receiver `040432d35`. |
| Maintainability | `CandidateExecution`, the compact production writer and redundant complete-data envelopes are retired without aliases. Confinement no longer imports numerical orchestration. No additional manager, verifier, product store or permanent parallel stack is introduced. | Joint owner integration and the unchanged physical constraints; the local cuts do not establish an optimal or irreducible implementation. |
| Practical extension/replacement | Actual generated/reused Python/Julia methods keep grants, original inputs/helpers, accounted failures, revision and separate findings. Complete data use ordinary verification without registering a constructor; a report needs no carrier category. Existing substantive high-multiplicity studies retain their original scientific scope. | The later helper/executor and affected host consumers still require receiving. No general research-yield or model-advantage claim is made. |
| Preserved usable science | Complete NF/NFR, exact coordinates and auxiliary premises, typed adverse outcomes, unknown identity and original reads retain their recorded qualifications. The combined sender gate and later seven boundary controls pass as recorded above. | Actual receiving, applicable independent review and final combined-source qualification; local tests cannot supply another owner's acceptance. |

The source inspection covers current completion, verification, identity,
evidence and backend imports and the actual method/structured/stacking/direct
callers. The only retained evidence-to-search dependency is the explicitly
selected original compact-archive reader. Identity and native mathematical
kernel sources are unchanged across `b22190116..4046cd9ee`. Adequate existing
qualifications are reused, including all four cold Deligne proof/read paths;
no new gate or scientific experiment is run for this documentation disposition.
This is not an exhaustive audit of every mathematical theorem or future domain.

The unchanged inventory on this source contains **461 executable sources /
226,542 lines**, including tests: live-core 184 /76,642, claim-scoped
276 /149,783 and historical 1 /117. The 300 /120,000 ceilings remain unmet.
These are this checkout's counts, not a merged projection of the other owners'
successors. They neither waive the joint decision nor justify deleting science.

Conclude the agreed local implementation sequence; no additional release
algorithm or general Worker rewrite is justified by this review. Deliver the
three already scoped receiving groups above as one coherent follow-through.
After the owners' implementations and receiving, full-chain coordinates the
joint structural/scale decision and actual release candidate. A newly
demonstrated scientific, usability or structural gap can reopen a finite unit;
another optional case, unchanged gate or repeated owner polling cannot.
The older exact-integer transport blocker is already closed by published
PR #121 and its received qualification; it is not a remaining theory gap.
Broader AI-proposal research and all other release duties remain separate.
No other-owner checkout, original data, permission or release scope is changed.

### Shared category-reader repair — 2026-10-04

Base: `dcada476e`; this finite correction follows the bounded local disposition
above. Review reproduced a real consumer inconsistency: an unrelated `RESULT.json`
beside a complete independent proof left public export unchanged but hid that
proof from research inventory and selected receipt lookup (one result became
zero). Original proof bytes and its PROVED outcome were unchanged. This was a
selection defect, not a failed category or a new mathematical limitation.

`evidence.category` now owns product selection and checked reads for public
category/artifact consumers, retained research inputs and operator discovery.
It reuses `closed_object` and optional construction binding, not another verifier,
writer, stored contract or cache. Existing public views and original reference
identities remain unchanged. Headers still cheaply exclude unrequested IDs;
selected inputs cross the checked proof boundary and must match the selected ID.
Current receipts take precedence over old summaries. Malformed JSON, a directory
or dangling-link receipt, and missing bound inputs remain unreadable; there is
no fallback to an old summary. The research module no longer eagerly imports
the compact archive reader. Consumer tests mock the owning reader rather than
retaining an obsolete module alias just for fixtures.

The same-cause inspection covered completion, verification, identity, evidence
and backend imports; method input/reuse, retained inventory, stacking, original
matrix parents, category handoff, operator and browser reopening. Remaining old
protocol references serve original compact archives and their recorded
candidate/validation joins in `validate` and `category_handoff`; their historical
scientific inputs can lack the full standalone proof closure. Those reads are
not new production routes and cannot invent the missing closure. The archive
fixture writer remains test-only. No live `CandidateExecution`, retired
`completion.finite_symmetry` or `search.deligne` owner is restored. No additional
production defect was established by this bounded inspection; it is not an
exhaustive mathematical audit.

Qualification: the complete category-input, category-handoff and operator
modules pass **83 tests in 59.195 s**. Six selected method controls pass in
**93.824 s**, including genuine multiplicity-two NF/NFR, wrong invertible F/R
blocks, original matrix-parent selection, generated/reused retained inputs,
independent method imports/execution, partial reports and proof versus identity
or retention failure. Current proof reads pass in cold processes with the old
archive unavailable; public reads additionally exclude research, constructors
and backend launch. Required original archives remain readable and unchanged.
The existing optional coefficient/splitting-input and method-reuse test passes
its six-case qualification in **312.897 s**, including original auxiliary inputs,
false-basis fallback and unchanged complete proof bytes. Twelve selected Worker
retained/stacking controls pass in **77.636 s**, preserving header nonauthority,
fresh observations, bounded live presentation retention, exact product/subcategory
inputs and typed operational failures. In total **102 tests pass without skips**.
Source lifecycle and its regression check, task-ledger validation, scientific
reference checks (82 dependencies), privacy self-test (20 cases), changed-file
privacy scan (16 paths) and whitespace checks pass. These are affected-consumer
checks, not a full pre-push gate or a new live-agent study; the earlier gate
still applies only to its recorded executable source.

The subsequent read-only boundary review reruns 11 existing controls in
1.211 s, all passing: independent proof/context and cold product reads,
header nonauthority, fresh retained observations, bounded live presentation
retention, cold method import and independent confined Python execution.
These overlap the qualification above; they are not 11 additional distinct
cases. The inspected current mathematical owners do not import research hosts;
the only evidence-to-search dependency remains the lazily selected original
archive reader. No further actionable boundary defect was established.
Lifecycle, ledger and whitespace checks pass again. This review changes no
mathematical implementation, original data or other owner's checkout.

The working-tree inventory is **462 sources /226,704 lines**, tests included:
live-core 185 /76,663, claim-scoped 276 /149,924, historical 1 /117. The repair
extracts one small shared owner while removing duplicate consumer read branches;
production grows by 21 lines, regression controls by 141. It does not waive the
joint structural or physical conditions.

Receiving remains at `040432d35`, not this working change. Include the shared
reader and changed actual consumers in the later caller/helper handoff; do not
resend unchanged mathematics or rewrite the earlier receiving record. No
original DB, other-owner checkout, auth, native kernel or remote state changed.
Disposable fixtures are test-owned and cleaned; no source/environment copy or
new background campaign is retained. Conclude this finite correction and return
to scoped receiving and the existing joint release obligations. Local source
and tests are complete; this qualification does not imply remote publication
or receiving acceptance.

### Fixed receiving packet — 2026-10-04

Sender implementation: **`9c9faf090cbd8b7414f8def7f4ff90fe95fac218`**.
Last recorded receiver: **`040432d35`**, still the tip of
`receive/theory-product-input-20261004` at this preparation. This is one coherent
local receiving unit, not a request to merge the whole theory development
branch or copy its task history into the receiver. Both sides have other
changes; inspect selected source differences and preserve receiver-owned work.
The source checkpoints below locate changes, not independent cherry-pick ranges.

| Boundary | Implementation and actual consumers to receive |
| --- | --- |
| Complete Deligne inputs | `937c9cfc3`: `completion/deligne.py`, `search/candidate.py`, stacking and method input writers, their complete scalar/matrix controls and the lifecycle move. Mathematical construction must remain independent of research dispatch. |
| Known controls and structured CLI | `299a98752`, `d8965ddf9`: the known-category construction/read functions in `realization/reference_study.py`, `search/execution.py`, archive-writer retirement in `evidence/finite_symmetry.py`, and affected tests/instructions. This is not a numerical-method replacement. Preserve necessary original-archive reads and the already accepted browser occurrence fix. |
| Method helpers and host boundary | `f1ea3ac40`, `b03913d0f`: `search/programs/method_development/verbs.py`, `backends/confined.py`, method controls and the actual host composition test. Include subsequent DSH/operator instruction corrections from `0d768f011` and `18b3a52f5`. New versions capture current helpers; reuse reads its original helpers. No new grants, runtime or numerical controller. |
| Shared category product reads | `9c9faf09`: `evidence/category.py`, `realization/category_input.py`, operator discovery, `search/programs/retained.py` and their Worker/method/handoff controls. Current receipts select the original proof even beside an unbound old summary; damaged proofs remain unavailable. This layer adds no stored protocol or validity authority. |

Paths in the table are relative to `prototype/autotqft/` unless otherwise named.
Carry changed consumer tests and the relevant current guidance with each
responsibility; reconcile inventory entries instead of overwriting the receiver's
whole inventory. The current architecture/operating guidance describes the
resulting ownership. Historical report sections retain their source-specific
evidence and are not additional work requests.

Do not resend unchanged mathematics: on these two sources, `completion/`
differs only by the Deligne move, `verification/` and `identity/` are unchanged,
and `evidence/construction.py`, `verification/closed_object.py`,
`realization/category_handoff.py` and `integrations/dsh/e2e/dsh_e2e.py` are
byte-identical. The latter browser/occurrence fix is already received.
Independent proof/context and research-record acceptance through `027813aad`
remains intact; only the selected later consumers and reader change here.

Receiver checks should exercise the supported joined paths: complete NF/NFR
with genuine multiplicity through retained selection and generated/reused
methods; stacking; the known-control/CLI independent proof; and prepared
task/Worker consumption of those products. Cold public category/artifact reads
must work without research, constructors or backend launch. Preserve exact auxiliary
inputs, optional identity/context, original archive reads and typed unavailable
outcomes. The mixed/damaged-marker controls qualify the new reader selection.
Use the existing tests and sufficient unchanged mathematical evidence, not a
fresh high-rank campaign or a second category proof to acknowledge delivery.

Sender qualification is the earlier combined gate on `4e1d5ead5`, followed by
the 102 affected repair tests and overlapping 11-test boundary review recorded
above. **No full gate has run on `9c9faf09`.** A local focused-tested commit is
not a push pass; publication must run the ordinary gate on its actual final
outbound source and follow independent review before merging a PR.

Return the actual accepting commit, the selected source/consumer scope and
checks, plus any concrete unresolved issue. That closes this receiving unit,
not whole P1-A/P1-R or M3: remaining owner implementations, the joint
structural/scale decision and final release qualification retain their existing
owners. No original DB or other-owner worktree was changed, and no checkout,
environment, transfer archive or additional background job was created for
this packet. Recover source from Git and reuse the qualified environment.

### Receiving return and protocol-residue review — 2026-10-04

Theory review base: `b1dfa47f6`. Receiver **`f2a2269f5`** accepts delivery
`309aa42c`, implementation `9c9faf09`, after `040432d35`. Its committed
`docs/reports/theory-reconstruction-followthrough-receiving-2026-10-04.md`
records the selected Deligne/CLI/helper and shared-reader changes, independent
product-to-lattice probe, and the joins into the full-chain working tree.
The receiver reports 202 isolated and 323 combined tests, with overlap, plus
scripted native-host controls. These are receiver evidence, not tests rerun
here, whole-reconstruction acceptance or remote publication.

Receive only its `scripts/prepush_suites.sh` correction: replace the retired
exception-chain test selection with the three existing controls for bound
verification outcomes, operational nonresults and complete cause traversal.
The retired test assumed the earlier exception-mediated outcome boundary;
restoring its name or an alias would preserve a stale testing interface.
No second selector registry, fallback outcome adapter or compatibility test
wrapper is introduced. All 71 explicit gate selectors resolve to distinct
existing tests. Five outcome/retention/optional-identity controls pass in
8.413 s; nine reader/header/cold-method controls pass in 0.699 s. The first
reader command selected the cold-method test under the wrong class; its eight
other tests passed, and the corrected complete nine-test command passed.
Small command logs are retained in `WORK/theory-p0-receiving.sO8KaBCf`.
Lifecycle and its regression, 82 scientific-reference dependencies, 20 privacy
self-tests, the seven-file privacy scan and 602 local document targets pass.
The shell is syntax-checked and its selector correction matches the receiver.

The same-cause review follows research input resolution, one complete verifier,
its returned and retained proof, accounting, shared product reads and the gate.
Verdicts come from the current attempt's proof, not exception attributes,
filesystem discovery or an earlier attempt. The writer's checked return is
reused rather than reopened again by accounting. A later identity failure does
not negate a retained complete proof. Current product reads need neither the
old archive reader nor current helper capture; the required original compact
archive reader remains lazy and scoped. No additional production defect was
established in this bounded review. It is not an exhaustive mathematical audit.

The full-chain working report
`docs/reports/theory-fullchain-boundary-audit-2026-10-04.md`, on base `3fd8be078`
with the received source, identifies a separate unfinished consumer cutover:
one-category selection requires unrelated run evidence; target comparison
includes regenerated reader prose; selected-candidate feedback requires the
producer ledger. Those findings are not accepted as necessary historical-data
reads. Full-chain owns their repair; theory co-reviews original occurrence/proof
binding, mathematical subject and applicable conventions. Full-run inspection
and recovery retain their own evidence obligations. No whole-view wording
exceptions, fabricated ledger or duplicate bridge should replace that repair.

Current status, execution order and checkpoint now distinguish this completed
P0 receiving return from those pending caller changes and joint release duties.
The modular-data study is positioned as independent mathematical support for
later full-chain comparison, not a new numerical-side task or production module.
No mathematical kernel, original DB, other-owner checkout or remote state is
changed. No source/environment copy or heavy/model run is created. The existing
sender/receiver gate evidence retains its exact scope; no fresh full gate or
whole P1-A/P1-R completion is claimed by this bounded closeout.

## Consumer scientific bindings and release-gap disposition — 2026-10-04

This is theory's bounded co-review after `06dc338de`, not another framework
implementation or blanket acceptance of full-chain work. The full-chain owner
has since begun repairing the three findings above on base `3fd8be078` with
uncommitted work. The earlier audit's "to be implemented" conclusion describes
its earlier source. Review the observed caller changes in `category_handoff`,
`category_input`, `study_handoff` and the independent lattice product reader;
do not merge that moving worktree or edit its files.

The scientific boundaries are:

- Selecting a run occurrence must bind its original proposal/input, complete
  proof, NF/NFR profile and any supplied mathematical witnesses. That is a
  different operation from using an explicitly selected independent proof.
  Neither needs unrelated categories, current host registration or run-wide
  identity comparison. Full-run inspection and attempt recovery retain their
  own obligations; a selected-only view cannot claim their conclusions.
- A retained target keeps the original task bytes, complete presentation and
  evidence. Exact root choices, ordered labels, fusion-space indexing, gauge,
  explicit zeros, unit convention and proof profile remain scientific data.
  Today's reader name or explanatory rendering is not target identity.
  Removing prose equality must not weaken separately supplied metric/ribbon,
  construction or interpretation claims; their original subjects and scopes
  still apply. Optional uncomputed diagnostics remain uncomputed, not false.
- A selected lattice candidate binds its original model/source/proposal and
  selected context without recovering its producer. Target association is a
  separate checked join. The physical numerical input excludes target answers;
  candidate validity, category validity and physical realization remain distinct.
  Missing evidence is not repaired with a fabricated ledger or fresh proof.

Eleven existing focused tests pass without skips in **1.624 s** on the observed
full-chain work: unrelated-result failure, selected-run retirement, cold
independent category reading, target rendering, original context/proof rejection,
producer-free candidate continuation and target-independent numerical inputs.
The continuation uses scripted Workers and tiny numerical controls, not a live
model or phase claim. A first command found no local environment file in the
receiving tree and launched no test; the corrected command reused the existing
qualified environment without copying or modifying it.

A separate read-only probe uses the original **rank-7/max-3 N/F/R** (63 N,
3,367 F, 97 R) and **rank-18/max-17 N/F** (341 N, 118,101 F, no R).
Reader/convention-description changes preserve target association. Fourteen
adverse matrix controls reject changed proof, indexing, labels, unit, N/F/R,
explicit zero omission, exact algebraic-root index, completeness, identity,
physical status and construction subject. Two additional large-NF controls
reject invented R and braided completeness. All **14 original files** stay
unchanged; backend launch is prohibited. The two read/check units take
**0.728 s** and **7.327 s**; these are consumer timings, not solver improvements.
The target-binding source stays unchanged during the probe. Small driver and
logs remain in `WORK/theory-consumer-coreview.0h84CR`; no category, source checkout
or environment copy is retained. No additional production defect is established
in this bounded scientific co-review. It does not qualify the owner's entire
uncommitted reconstruction or replace review of its eventual accepting commit.

The instruction trace does find a stale live [category-input contract](../design/category-proposal-input.md#category-program-output-to-a-proposal-task):
it still places new complete products in
the retired compact `validations/` layout and calls identity-uncomputed output
unresolved. Correct it to the actual independent `verification/` proof and
`verifier_positive` accounting, including later identity failure. Also document
the shared product reader's receipt precedence. The related live architecture,
operator, reconstruction and host guidance distinguish current production from
necessary original-archive reads; no compatibility writer or alias is added.
Lifecycle and 82 scientific-reference dependencies pass, as do the privacy
self-test and seven-file scan. All fourteen checkpoint duty groups and 64 prior
done records are preserved; local document targets resolve. No full gate runs
for this instruction/co-review-only change.

The capability reconciliation remains concluded at its declared scope. Existing
high-rank/genuine-multiplicity mathematics, actual method/revision studies and
the reconstruction's host qualification cover the advertised first-release
research capabilities; these consumer controls do not replace those proofs or
establish arbitrary-N completion, discovery or model advantage. No new campaign,
case-specific optimization or mathematical tool is justified by this unit.
The next dependency is full-chain's committed caller repair and affected
receiving, followed by the remaining owner implementations, joint structural/
scale decision and final candidate qualification. Keep those release duties
open; do not make another unchanged capability audit the default next task.

### Selected target-binding return — 2026-10-04

Receive the full-chain repair's **`category_input.py` delta only**, from the
recorded `WORK/theory-fullchain-boundary-fix-iKl6WVqF/repair.patch`. Its caller
signature and dependencies are unchanged, so it needs neither the pending
selected-category routing nor the new lattice candidate/feedback implementation.
The implementation is identical to the co-reviewed sender's file. The accepting
source is the local commit containing this section, not the sender's base
`3fd8be078` or an acceptance of its entire working tree. No other sender files,
task history, numerical implementation or runtime are received; the sender's
worktree is unchanged.

Extend the existing real proof/task/Worker/proposal-read control instead of
introducing another fixture or compatibility interface. Before receiving,
changing only reader/convention explanations reproducibly fails that actual
consumer with `Proposal target differs from its publicly reopened category`.
After receiving, the original proposal view and original proof bytes are
unchanged and the read succeeds. The corresponding negative convention control
now changes the presentation's machine indexing, not explanatory text.

**40 focused tests pass**, no skips, in **3.744 s** on the theory consuming
source: independent and original compact products, construction claims,
unavailable diagnostics, original task/proposal bindings, physical-scope
separation and substituted-target refusal. The existing original-matrix probe
also passes all **16 adverse controls**, retaining all fourteen original files.
The rank-7/max-3 N/F/R and rank-18/max-17 N/F read/check units take **0.665 s**
and **6.399 s**, with backend launch prohibited. Reuse the earlier probe driver;
this unit retains only small logs at `WORK/theory-target-binding.PL6AXS`.
No heavy solve, model run, checkout/environment copy or new scientific claim is
needed to receive this bounded repair.

This closes the target-association defect in the theory worktree as well as
its scientific co-review. The other two caller changes remain with full-chain
until a coherent delivery is available. Their producer-free workflow tests and
broader qualification are sender evidence, not implementation now present here.
The whole reconstruction, joint structural/scale decision, final release gate
and independently reviewed publication remain open.

### Reconstruction scope and extraction rule — 2026-10-04

P1-R now names the agreed reconstruction line's scientific and architectural
implementation, qualification and receiving, not a perpetual improvement or
old-code ablation queue. Its current definition is owned by the
[roadmap](../ROADMAP.md#p1-r--physical-repository-focus-and-usability); the
[execution plan](../design/theory-development-execution-plan.md#minimum-mainline-scope)
specifies the scientific responsibilities and actual caller cutovers.

Start from supported science and use cases, then extract necessary mathematics
and structure. Old modules, interfaces and workflows have no default inheritance
right. Reuse qualified kernels and independent assurance without importing
their redundant surrounding control chains. Complete all agreed scientific and
architectural work on the new line: missing duties and known redundancy cannot
be moved to later maintenance to declare completion. Finite scope does not mean
a toy subset or an allowance for redundant structure.

This correction preserves prior qualifications and original evidence. It neither
declares reconstruction complete nor changes P1-A's scientific capability scope,
the numeric constraints or another owner's implementation. The joint structural/
scale decision remains explicit after the agreed implementations and receiving;
it must not become an indefinitely renewed sequence of small cuts. M3 release
qualification and remote publication remain separate outcomes.

The full-chain selected-category routing/feedback work is now committed at
`dda85c8e4`; that availability does not receive it into theory. The separate
target-binding repair is already local at `175fe6a4f`. Next review the coherent
committed consumer delta and its dependencies, not the ongoing lattice material-
ownership worktree. This document is the shared-scope handoff for the existing
receiving process; it adds no runtime permission, registry or review service.

Validation is documentation-scoped: the eleven changed Markdown files have
941 existing local link targets, with the new and retained navigation anchors
checked. All 64 historical checkpoint completion records and fourteen remaining
duties are preserved; only the selected scope/receiving entries are refined.
Lifecycle, ledger, whitespace and privacy checks pass, including the twenty-case
privacy self-test. No executable source, scientific data or other-owner worktree
changes; no new runtime qualification, full gate, model study or publication is
claimed.

### Theory implementation ownership tightening — 2026-10-04

The theory plan is reconciled with the committed full-chain joint plan and
session boundaries at `6a9d190af`, on theory source `175fe6a4f` plus the current
documentation refinement. The full-chain working material-ownership changes
are not received or modified. This is a responsibility correction within the
existing reconstruction, not another reconstruction line or a new release scope.

Theory owns its category operations, qualified acceptance, method research and
independent scientific products. Full-chain owns lattice construction/check
research, target exposure, comparison/feedback and its consumers. Numerical
operations, empirical assessment and execution remain numerical-owned. Retain
the existing F-R2 supplied-witness mathematical producer and separate consumer
assignments; neither optional use nor this clarification withdraws its capability.

The [execution-plan boundary](../design/theory-development-execution-plan.md#implementation-and-receiving-ownership)
and [roadmap order](../ROADMAP.md#priority-order) now distinguish owned changes,
required consumer evidence and scientific co-review. Reconcile the category-facing
evidence at `dda85c8e4`; receive code only for an identified shared category-boundary
dependency, not to import or redevelop the owner's routing/feedback. The receiver
should identify any such dependency in the existing handoff. Otherwise its scoped
accepting-source/evidence record supplies the return; no new scientific campaign
or whole-worktree merge is requested. Later owner work does not renew theory's
closed implementation units.

The affected active guidance and checkpoint are consistent with that division.
All 64 earlier checkpoint completions and 14 remaining duties are preserved.
Documentation link/anchor checks, lifecycle, ledger, whitespace and privacy
checks pass, including the 20-case privacy self-test. No executable source,
scientific data, other-owner worktree, capability or runtime qualification changes;
no full gate, new model run, commit or publication is claimed. Joint structural/
scale disposition and final release qualification remain open with their owners.

### Committed-consumer receiving closeout — 2026-10-04

Theory source: `175fe6a4f`, plus documentation-only scope/ownership refinements.
Full-chain's `dda85c8e4` commits the previously co-reviewed selected-category,
target and producer-free consumer cutovers. The category selector and target
checker are unchanged through `2c7a41f6b`; qualification below runs on that
committed continuation, including its new local material references. Its working
tree is clean before and after the tests. No other-owner files are modified.

The fixed theory delivery `309aa42c` / `9c9faf09` was accepted at `f2a2269f5`.
Theory's independent target-binding return is already in `175fe6a4f`. Comparing
these current theory/full-chain sources finds no difference in completion,
verification, identity, evidence, exact backends, native sources, category input
or TQFT interpretation. No further shared category-code dependency is identified.
This closes theory's category-facing consumer reconciliation, not a merge or
wholesale acceptance of the lattice reconstruction.

| Reviewed join | Evidence and limit |
| --- | --- |
| Selected occurrence to complete proof | Checks the selected original proposal/input, proof and profile without reopening unrelated results or requiring current host registration. Full-run inspection still refuses missing run evidence; selecting one occurrence makes no run-wide comparison claim. |
| Original category to retained lattice target | Uses the existing shared reader and scientific target checker. Changed proof or conventions are refused; changed explanatory rendering is not a different category. Optional construction context cannot certify the category. |
| Selected product to subsequent research | The selected candidate proceeds through the consumer loop without its producer. Physical-only numerical input remains target-independent. This is a scripted finite consumer control, not autonomous research or physical realization. |
| Optional physical interpretation | Witness/budget forwarding preserves the complete category when the selected interpretation is unsupported. Conditional derived checks do not replace complete coherence; equal coarse predictions do not establish category distinction. The original native F-R2 proof domains remain unchanged. |

**Sixteen focused tests pass without skips**: twelve consumer controls in
**1.549 s**, then four interpretation/claim-boundary controls in **1.327 s**.
The first command selects the four occurrence/producer/cold-import tests in
`category_handoff_test.CategoryHandoffTest`, all six tests in
`category_input_test.IndependentProofContextTest`, and the independent-candidate
and undisclosed-target tests in `study_handoff_test.EpisodeHandoffTest`.
The second selects `test_matrix_witness_reaches_both_research_entries_without_rejecting_category`,
`PhysicalCoherenceBoundaryTest`, and the primary-proof subject-binding and
equal-coarse-prediction controls in `study_handoff_test.StudyHandoffTest`.
These exercise real small exact category proofs, actual task/Worker consumers,
and dimension-four numerical reference fixtures where called. They are not fresh
high-multiplicity/native qualification or a live-model study. Reuse the earlier
original-matrix adverse controls and independent mathematics at their recorded
scopes; this receiving unit changes none of those implementations.

Full-chain's separate material-ownership report at `2c7a41f6b` records its broader
tests and pending real-agent follow-through. This review checks the affected
category consumers, not every storage/export/recovery path or that unfinished
study. Local locators are not portable archives. The consumer owner must preserve
selected originals, or explicitly export and reopen their necessary closure,
before retiring a depended-on path. No theory storage manager or duplicated
scientific product is needed to acknowledge this change.

**Next handoff boundary:** theory supplies this scoped review and the separately
reviewable scope/ownership guidance; no new category-code packet is requested.
Full-chain retains its caller/material qualification and joins the agreed owner
implementations when ready. Theory participates in the actual combined-source
category checks and existing joint structural/scale decision, then final M3
qualification and independent review. The 300-source/120,000-line constraints
remain unmet, not waived or converted into a theory-only deletion task. No
new mathematical campaign, universal completion/interpretation tool, numerical
implementation or repeated closed reconstruction unit is added to fill the wait.

Executable source and scientific products remain unchanged. Test-owned temporary
fixtures are cleaned; no checkout, environment or retained scientific-data copy
is created. Current status, roadmap and checkpoint record this finite closeout;
all earlier completion records and remaining scientific/release duties remain.
Lifecycle, ledger, whitespace and the 20-case privacy self-test pass; the
14-file privacy scan and 12-document local-target/added-anchor checks pass.
The 64 previous checkpoint completions and 14 duty groups are preserved, with
only the two affected receiving entries updated. This unit closes the named
dependency rather than extending theory's implementation scope.
This is not the full G0/G1 or M3 gate, remote publication, or whole-repository
P1-A/P1-R completion.

### Documentation delivery and receiver instructions — 2026-10-04

The local commit containing this section delivers only the reviewed scope,
ownership, receiving record and affected guidance, on executable theory source
`175fe6a4f`. It contains no mathematical implementation, public format, host
permission, numerical code or scientific-data change. The existing source and
consumer qualifications above retain their exact scopes; they are not new runs
on this documentation commit. The shared scientific model default is unchanged;
the router now states that existing DSH use does not require every host to be DSH,
consistent with the already reviewed full-chain guidance at `6a9d190af`.

Full-chain is asked to review the finite P1-R scope and the
[implementation/receiving allocation](../design/theory-development-execution-plan.md#implementation-and-receiving-ownership),
then reconcile those clauses into its current instructions and record the scoped
acceptance in its existing handoff. Preserve the F-R2 producer/consumer split,
all agreed scientific obligations and the unresolved joint scale/release duties.
No new runtime consumer or numerical implementation is requested by this packet.
Numerical co-review is needed if a later integration changes physical meaning,
not to acknowledge this theory documentation alone.

Do not replace the receiver's newer `fullchain-p1r-replacement-plan.md`, current
status, roadmap or coordination state with whole files from this theory tree.
Shared prose needs semantic integration on the receiver's source; the sender's
checkpoint and ledger are evidence of its work, not the receiver's task state.
Retain the original commit attribution when recording that integration. A local
delivery commit is not remote publication, another owner's acceptance or joint
P1-A/P1-R completion. No new report registry, gate or repeated campaign is needed.

### Complete-cutover publication packet — 2026-10-04

The agreed publication unit is the complete theory reconstruction and its
necessary consumer changes. Focused commits remain independently reviewable;
incomplete producer/consumer states must not be merged into main. The updated
[PR scope rule](../FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary) permits a bounded
joint PR when the coupled change cannot safely be split. This is a planning
and dependency review, not an assembled or qualified publication head.

| Fixed source | Use and limit |
| --- | --- |
| Published main `c23e371bc` | Baseline for this inventory. Recheck published main when assembling the authorized delivery; preserve intervening contributor work and qualify affected joins. |
| Theory `8c754e642`, executable source `175fe6a4f` | Complete local reconstruction candidate, not permission to publish every commit in its long-lived branch. Existing mathematical, research and consumer qualifications keep their recorded sources and limits. |
| Full-chain `465373502`, runtime material change `2c7a41f6b`, test correction `bd02b0a22` | Committed consumer reference for closure review. Its report records successful three-role material-reuse follow-through and an ordinary gate pass; those are owner results, not newly rerun theory tests or acceptance of the whole branch. |
| Receiving `f2a2269f5` and theory target-binding return `175fe6a4f` | Already completed local receiving. The later full-chain source has the same theory mathematical/product owners and target checker. Do not request another receipt of that unchanged theory packet. |

The full-chain report at `465373502` also records acceptance of theory's
documentation-only `8c754e642` for finite scope and implementation/receiving
ownership. That closes the earlier guidance request; it does not answer this
new publication-closure question or receive numerical reconstruction.

#### Proposed delivery map

The comparison against published main identifies these coupled responsibilities.
Paths are current source locations, not requirements to preserve old APIs.

| Unit | Required contents and affected consumers |
| --- | --- |
| Mathematics and scientific obligations | Direct pointed/TY, subcategory and Deligne owners; complete scalar/matrix verification and scoped identity operations; necessary native/confined dependencies and independent assurance. Include changed callers/tests and retired predecessor disposition, not just the moved implementation files. |
| Independent category products | `evidence/category.py`, construction context, complete proof retention/read and `category_input.py`. Preserve complete NF versus NFR, proof/subject binding, exact conventions and optional identity; justified original-result reads remain evidence readers, not a fresh legacy production path. |
| Open theory research and direct use | `search/execution.py`, proposal/method/stacking/retained callers and their shared helpers. Complete supplied data bypass missing-data solving. Actual method failure, feedback, revision and reuse remain usable without modifying trusted acceptance. |
| Necessary host and reporting consumers | The DSH run schema/surface, browser proof reopening, allocation/yield readers and their tests already changed in the theory candidate. In particular, `verifier_positive` without an identity terminal must survive every affected consumer. Do not change mathematical data to fit host transport or import a new host runtime. |
| Required downstream proof intake | The candidate's category handoff, lattice-task proof/context preparation, operator discovery and known-category reference callers, including scientific target association. Qualify actual input/task/Worker use; another domain's scientific research implementation is not automatically part of this unit. |

The newer selected-occurrence interface at `dda85c8e4` is a **separate consumer
delta to settle with its owner**, not an implied prerequisite for every theory
operation. If included, its `category_handoff.py` behavior must travel with the
affected `study_handoff.py` / `research_loop.py` callers and their real dependency
closure. The shared Worker/method test correction `bd02b0a22` relies on that
interface: selected feedback contains one validation; whole-run ordinal lists
belong to explicit inspection. Picking the test correction alone, or restoring
run-wide fields merely for it, is not a valid delivery.

Later lattice products/decision routing, selected-method preferences and local
material ownership are not included merely because they are in `465373502`.
Nor are unrelated numerical/matrix-free fixes or numerical reconstruction.
Where a selected consumer genuinely depends on a coherent lattice unit, the
owner must identify it for joint scope review instead of forcing a partial
extraction or bringing over the whole branch silently. This packet neither
rejects those contributions nor assigns their implementation to theory.

#### Consumer-owner confirmation and next handoff

Full-chain should return, in this existing receiving record or its own current
handoff:

1. The fixed consumer source and actual category entry points to use in the
   combined delivery; whether the already integrated proof intake is sufficient
   or the selected-occurrence cutover belongs in this package.
2. The necessary consumer changes, their original commits and any inseparable
   dependencies; identify independent lattice work left for its own delivery.
   Preserve both owners' contribution history without copying task checkpoints.
3. The affected consumer checks and receiving owner on the assembled source.
   Reuse unchanged category evidence and prior receiving; test the changed join
   rather than require completion of unrelated lattice or numerical research.

The ordering and push/merge conditions live in the [roadmap](../ROADMAP.md#priority-order).
The proposed head must exercise the complete scientific boundaries and actual
method/host/consumer changes, including invalid, incomplete, unsupported,
operational and excluded-dependency controls. Earlier head-specific passes are
evidence to reuse where unchanged, not an automatic gate pass for an assembled
source. Finish affected guidance and storage disposition in that package; keep
independent PR review, main cutover and final joint M3 qualification distinct.

No runtime source, category data, other-owner tree or remote ref is changed by
this packet. No new source/environment copy or live-model/heavy calculation is
needed to prepare it. The consumer closure remains proposed pending the owner's
confirmation; assembly and actual-head qualification remain next work. The
existing structural/scale obligation is neither solved nor waived here.

Documentation checks pass: eight changed Markdown files, 749 local link targets,
15 added anchors, the 20-case privacy self-test, ten-file privacy scan, source
lifecycle, ledger and whitespace checks. All 64 prior checkpoint completions
and 14 remaining duty groups are preserved. No scientific regression suite,
ordinary G0/G1 or combined-release qualification was run for this prose-only unit.

### Theory receives the full-chain handoff correction — 2026-10-04

Theory receives the documentation return `0a48d0403` on its later source
`a90812ed8`. The accepting commit is the local commit containing this section.
Current navigation no longer describes the earlier `18f7f92f8` implementation
table as unfinished work. Its original text and link anchor remain available;
scientific obligations, original evidence and pending-execution lifetimes are
preserved without prescribing old numerical interfaces or outputs. The
corresponding current theory guidance contains no other link treating that table
as a live implementation requirement.

Only that semantic correction is received. Full-chain's later joint plan,
checkpoint, ledger and runtime code are not copied; theory's later records and
complete-cutover proposal remain intact. The return explicitly does not accept
the new publication package. Its fixed consumer reference is `465373502`, and
`bd02b0a22` still requires the selected-occurrence interface at `dda85c8e4`.
Those facts do not authorize importing the whole lattice reconstruction.

Next assemble a local theory candidate from published `c23e371bc` with the
already integrated proof consumers, while keeping any newer consumer inclusion
an explicit scope decision. Validate the actual source and preserve original
contributions. This receipt does not start a new mathematical campaign, close
joint qualification or authorize remote publication.

### Theory receives the common guidance correction — 2026-10-04

Reviewed full-chain `531a418ad` against theory `af291a7d9`. The accepting commit
is the local commit containing this section. Receive the common documentation
rule, its router/session links and the distinction between finite acceptance
criteria and completed implementation. The theory roadmap already records the
finite P1-R scope; its receiving row now explicitly separates incremental local
review from complete publication. The earlier historical-table correction is
already received at `d19a7b2de` / `af291a7d9`.

The user-approved complete-cutover direction remains local guidance. This
receipt does not claim full-chain acceptance of its proposed consumer closure,
the joint-PR scope or an assembled publication head. Scope confirmation stays
in the existing publication work unit. No new approval workflow, fixed API,
research restriction or compatibility path is introduced.

The sender's lattice-status updates concern its newer reconstruction source;
they are not copied into this older consumer baseline. Its numerical-draft and
upstream-host study are not received as implementation or independent theory
qualification. No sender checkpoint, ledger or whole document replaces newer
theory work. Current runtime instructions, mathematical code and original
scientific evidence remain unchanged.

The one local publication candidate already assembled from `c23e371bc` is
preserved and will receive this guidance delta before qualification. It is not
yet committed or running a long test. This documentation receipt neither
restarts a completed scientific study nor expands the candidate into the
sender's later lattice implementation.

### Complete theory candidate assembly and qualification — 2026-10-04

Local candidate `a0b4f93c` on `publish/theory-reconstruction-20261004` is assembled
from published main `c23e371bc` and reviewed theory source `cb58085c`. It contains
the complete theory operations/products/research path and the already integrated
proof consumers, not the later selected-occurrence, lattice-material or numerical
reconstruction. Outside coordination records, its source matches that theory
delivery except an omitted unrelated blank-line removal in a lattice test.
Original implementation and scientific contributions retain their attribution
in the source commits and receiving records; no old branch history is rewritten.

The published ledger's original 3,908 events remain byte-for-byte intact.
All 219 missing theory events are replayed through the committed writer, with
no changed terminal states for existing main tasks. The publication checkpoint
preserves all fourteen prior completions and six duty groups, adding only the
current candidate task and its qualification dependency. It does not replace
another session's checkpoint with the theory session's state.

On the assembled source, 33 focused method/product/claim-boundary tests pass in
2.902 s, along with lifecycle, ledger, whitespace and staged privacy checks.
The external environment is reused, not copied. Initial preflight found local
data/work and Julia-project bindings pointing outside this new checkout; those
local settings are corrected. The subsequent theory environment check, including
the native exact-core gate, passes. No package, mathematical input or runtime
acceptance rule is changed to obtain that result.

One serial qualification is now launched on clean fixed `a0b4f93c`:
`./scripts/prepush_suites.sh --theory-regressions`. The `theory-cutover-a0b4`
tmux session has one compute window and one read-only progress window. Output
is `work/theory-complete-cutover-mxTSuP/qualification.log` under the configured
external data root; its sibling source and runner are retained until qualification
and the receiving/review dependency end. No additional environment, scientific
data copy or live-model run is created. This known-long scope has prior runtime
of tens of minutes; suite/native events, not an invented percentage, show progress.

The terminal condition is the ordinary gate and complete Worker/method success
messages plus `qualification_exit=0`. It is currently pending, not a gate pass.
Keep the candidate source unchanged while the job runs; a demonstrated failure
requires a scoped repair and new qualification. Consumer-scope confirmation,
independent publication review, remote publication and joint P1-A/P1-R/M3
acceptance remain separate and unfinished.

### First-release scope clarification for receiving — 2026-10-04

The [documentation reconciliation](active-documentation-inventory-2026-09-24.md#first-release-products-and-conditional-output-scope--2026-10-04)
clarifies research-product preservation versus maintained-tool adoption and the
already scoped F-R2 modular/TQFT output. It fixes misleading current summaries,
not mathematical APIs or runtime permissions. No R-recovery service, observation
classifier, new numerical campaign or repeated producer receipt is requested.
Full-chain should reconcile affected guidance into its current owner documents
without replacing its newer implementation or task state. This delivery does
not imply its acceptance of the complete publication package. The frozen
candidate remains unchanged; incorporate this prose increment at final assembly
with its own documentation checks, preserving the exact source of gate evidence.

### Conditional-output consumer fixture repair — 2026-10-04

On candidate `a0b4f93c`, six selected interpretation/consumer controls reproduce
one failure: the task witness-intake test supplies a partial mocked category
without `retained_result`. The reconstructed task reader now uses the actual
proof kind, rather than optional construction or identity, to select its bound
resources. This is an incomplete fixture, not evidence of a production category
failure or a reason to restore the retired protocol.

The repair starts from a real verified scalar proof and its public category
reader. Only the optional interpreter's three nonresults are controlled. It
checks exact large-integer witness transport, original presentation/receipt
resources, no backend invocation during task preparation and unchanged original
proof bytes. This is a transport/nonresult control, not new matrix-interpretation
or witness-validity qualification. The separate matrix controls keep their scope.

Trace analogous reader mocks in category handoff, input, interpretation and
lattice research tests. Existing complete-view and explicitly transport-only
fixtures need no production workaround. On the corrected test source, six
targeted controls pass in 1.399 s, 27 proof/handoff controls in 1.862 s and three
analogous transport controls in 0.088 s; these sets overlap. Lifecycle, whitespace
and the 20-case privacy self-test pass. Logs remain with the candidate's existing
external qualification output, including the original failing reproduction.
Only a test changes; mathematical/runtime code, public contracts, original
scientific data and other-owner trees remain untouched. The running frozen
qualification source is not patched; carry this repair into the final package
after that job ends and retain the separate validation scopes.

### Complete publication candidate qualified — 2026-10-04

The frozen `a0b4f93c` job terminates with both success markers and
`qualification_exit=0 elapsed_seconds=2396`. Ordinary G0/G1, all 137 Worker/method
regressions (1735.364 s), 31 common public joins (12.743 s) and the native
scientific kernel pass. The ordinary selector skips one optional native direct-CLI
control; its earlier explicit qualification is not represented as a new run.
The finished job's sole passive tmux observer is removed after worker exit.

Candidate `76e68fa7` then carries the first-release guidance through `536207173`
and the test-only repair `b1bda3f2`. Comparison against the gate source confirms
that the only changed executable file is that test; no production mathematical,
runtime, schema or host source changes. Publication-main ledger bytes and every
original main checkpoint completion/duty remain intact. Scope notes use the
existing ledger writer; the theory checkpoint does not replace main's state.

On `76e68fa7`, the TypeScript build and eleven selected actual DSH composition
controls pass in 62.48 s (64 s whole command). The other 58 composition cases
are unselected, not newly qualified. These use the real installed CLI, bundle
and Python Worker with a scripted model: exact integer inputs/allocation, grants,
independent proofs, complete matrix NF/NFR with unknown identity, selected-bundle
isolation, accounted execution, free exploration, named symmetry and refusal/
drift controls. All selected workers dispose correctly. This is not a live-model
efficacy or new discovery study. Six conditional-output consumer controls also
pass on that source in 1.414 s, including the repaired complete-proof fixture.

The static dependency review and actual consumers support the candidate's
already integrated proof intake. The later selected-occurrence/lattice delta
remains separately scoped; no further shared mathematical/product dependency
is identified. **Next receiving action:** full-chain confirms this fixed consumer
closure or names a necessary inseparable delta and its affected checks. This
does not request another receipt of unchanged mathematics or completion of
unrelated lattice/numerical work. Independent review of the final package and
separately authorized publication remain; joint structure/scale and M3 stay open.

Keep the one candidate checkout for that review/publication dependency, with
reused environment and host dependencies, not copies. The existing external
work root retains commands, terminal logs and the original failing test
reproduction. Test-owned run outputs are cleaned; original scientific products
are unchanged. The final records-only commit does not claim a new native gate
or alter the qualified executable source. No remote ref or other-owner tree is
changed by this closeout.

### Full-chain publication receiving — 2026-10-04

Full-chain reviews fixed candidate `9038942dc`, assembled on published
`c23e371bc`, against the already received mathematical source and the active
full-chain consumers at `531a418ad`. The necessary consumer closure is present:
complete proof access, optional construction information, positive verification
without proved identity, task preparation and existing DSH/CLI research callers.
No additional lattice or numerical reconstruction dependency is identified for
this theory delivery. The later selected-occurrence/material/research-decision
changes remain a separate full-chain unit; this receiving does not claim that
the publication candidate implements them.

Fifteen independent consumer tests pass on `9038942dc` in 1.910 s, without skips.
They cover original proof reads with producer/research imports unavailable,
producer retirement, explicit target bindings, optional matrix-witness exposure,
unavailable interpretation and the repaired complete-proof task fixture.
These controls complement the earlier qualified native kernel, 137 Worker/method
regressions and selected actual-host checks; they do not repeat the high-rank
campaigns, qualify a new live-model study or establish numerical phase evidence.
Only the documented test fixture differs in executable source from the
gate-qualified `a0b4f93c`.

The first-release product and conditional-TQFT scope is accepted. Preserve
original complete categories, independent findings and experimental source;
trusted tool adoption remains separately qualified. Unavailable interpretation
cannot refute a proved category. Supplied modular data and numerical observations
retain their distinct mathematical and physical scopes.

The session agreement and agent entrypoint are reconciled before PR creation:
theory uses a separate PR including its necessary shared consumers. The proposed
general joint-cutover exception is not adopted. Historical numerical reader/output
names also cease to be current reconstruction instructions. Architecture now
states the same F-R2 mathematical-producer/physical-consumer ownership as the
scoped design; its older wording must not reassign the implemented producer. This is a guidance correction only;
the qualified mathematical/runtime source is unchanged. Independent PR review,
merge, joint scale/structural acceptance and final release qualification remain
separate. Numerical reconstruction is not received by this package.

### Residual correction integrated into the publication candidate — 2026-10-05

Receive the bounded `95cecd15a..93b8c5c36` theory correction into the existing
PR #157 candidate at `9cb6076d2`. Preserve the later full-chain consumer receipt,
F-R2 ownership clarification and separate-publication scope. Do not merge the
long-lived development branch or replace main's checkpoint/ledger with its
parallel theory records. Record this receiving through the committed task writer.

The source delta contains the three qualified boundaries described above and
their actual callers, including explicit browser identity requests. It adds no
mathematical predicate, compatibility facade or other-owner implementation.
Reconcile the remaining execution-plan and roadmap wording with the accepted
separate theory PR; the old general mixed-PR exception is not restored.

The assembled executable source is **`cf5ae30784aa71c07668f4230ce969823fd1b787`**.
It stayed fixed throughout qualification; subsequent closeout edits change only
guidance and task records, not qualified executable source.

| Qualification | Result on the assembled source |
| --- | --- |
| Proof reader, cold import, identity diagnostics/retry and conditional-output joins | Eleven controls pass in 1.379 s. |
| Ordinary development gate | Pass in 757.54 s, including 40 Worker/method controls, 31 common consumer controls and the native scientific kernel. The opt-in genuine-multiplicity CLI test is not enabled in this ordinary gate and is skipped; its prior recorded qualification is not counted as a new pass. |
| TypeScript build and actual DSH/Worker scripted controls | Build passes; three selected controls pass in 6.98 s, with 67 other tests unselected. They exercise selected small work, named symmetry construction and explicit identity without repeated validation. |
| Browser-driver controls | Nineteen pass in 5.900 s. This is not a live-model or browser campaign. |

The driver finishes with `gate=0 host=0 browser=0`. Prior 119-test, native TQFT
and genuine-multiplicity evidence retains its recorded source; no new high-rank
campaign is required for unchanged mathematics. The bounded caller review finds
no additional actionable issue in optional identity, yield accounting, moved
mathematical imports or historical construction reads. This sender review does
not replace independent review of the increment.

The run reuses the one existing candidate checkout and qualified environment.
Logs and the exact driver remain at
`WORK/theory-complete-cutover-mxTSuP/boundary-qualification.JFviIj`; no additional
source or environment copy is created. The completed compute session and its
sole passive watcher are retired. Retain the candidate for review/publication;
no original proof or DB is changed or removed.

Review this correction against the existing PR #157 head `9cb6076d2`, using the
three responsibility boundaries above and their changed actual consumers.
The earlier full-chain acceptance of `9038942dc` remains valid at its stated
scope; it is not independent acceptance of this later increment. Do not request
that earlier receipt again. No push, PR update, merge, new consumer acceptance
or whole-repository closeout is claimed. The next local action is independent
review and separately authorized publication of this already qualified delta,
not another mathematical campaign or replacement framework.

### Near-group mathematical input boundary — 2026-10-05

A native audit of `f741ec12c` reproduces one further reconstruction residual:
identical exact source values and complete N/F are refused when a cyclic source
declares literature access or a proposer name outside the old whitelist. The
source ID was rebound in these controls, so this is not stale evidence. The
same shared source reader gates construction, source-equivalence comparison
and the sufficient-theorem verifier. The in-memory mathematical checker also
required a descriptive branch label. Existing tests preserved these old
research-protocol requirements instead of the intended mathematical boundary.

The working-tree correction keeps one source owner and the same equations:

- The cyclic and noncyclic input schemas require mathematical fields only.
  Research origin, ruleset, ansatz/branch labels, blindness declarations and
  historical authority flags are optional annotations, never proof premises.
- Fresh encoding no longer invents authority/firewall declarations. Direct
  exact tuples need no research record; supplied annotations remain readable.
  Exactification and source assembly no longer reject a descriptive label.
- Existing stored-byte binding, exact coefficient/embedding replay, every
  source equation and complete normal-gauge N/F binding remain. Mathematical
  branches and conventions are unchanged. Invalid auxiliary premises remain
  `UNRESOLVED`, not refutation or permission for a generic fallback.
- Source-blind information access remains a research-caller responsibility;
  this change grants no additional access. Supplied declarations cannot grant
  validity, identity, novelty, execution or release authority.

| Focused qualification | Result and scope |
| --- | --- |
| Native source equivalence and new boundary controls | 38 existing plus 98 new assertions pass; repeated on final source in 54.637 s. Cyclic and V4 inputs preserve complete N/F and `PROVED` under metadata changes or absence. Wrong equations, altered F and missing F keep their distinct refusals/nonresults. Generic pentagons independently check the two complete controls. |
| Existing source, coefficient and V4 suite | All 536 assertions pass in 700.969 s, including selected Z13/Z15 source arithmetic and complete V4 verification. This ran before the two additional label-only guards in exactification/source assembly were removed; their equations and arithmetic were not changed. |
| Exactification/source-assembly follow-through | All 153 assertions pass on final source in 33.259 s, including absent/empty/non-string annotations and unchanged exact recognition/residual obligations. |
| Python input and method controls | Eleven input/schema/orbit controls and 27 method-advertisement controls pass together in 1.321 s. |
| Actual confined native method | The existing Worker test passes in 96.874 s with neither provenance nor branch labels in its source. Complete output is `PROVED`; altered F is `UNRESOLVED`. No live model, new grant or verifier import in the method is used. |
| Public construction, proof and receiving | Trivial/Z3/conjugate complete construction, original proof reads, source partition, coordinate refusal and typed source-theorem controls pass. The fresh feedback attempt, separate R checks, completeness controls and V4 consumer then pass; V4 exposes 29 N rows, 698 F entries and no R, with identity uncomputed and original bytes unchanged. |

The initial public run stopped at an unchanged baseline assertion expecting
`unresolved` for all four method validations. Its actual outcomes were three
`verifier_positive`/`PROVED` records and the expected invalid-source nonresult;
identity was not computed. Correct that test to require the already adopted
separation, including an explicit identity-state assertion. No production
validation/status behavior is changed to satisfy the old test. The corrected
tail uses a fresh method run over the already completed, reopened proof inputs;
it reuses no partial solve or verifier state. All remaining public controls
complete. The final follow-through driver exits successfully in 413.587 s.

This is one coupled theory correction over `f741ec12c`, not another framework,
mathematical family or research campaign. Review the shared source owner,
schema, helper guidance and affected callers together; do not publish just a
producer or schema fragment. Necessary consumer checks concern optional source
annotations, unchanged complete proof access and separate identity/R claims.
No lattice/numerical implementation, old-result rewrite or new compatibility
layer is required. The ordinary release gate, independent receiving/review and
publication remain separate; no push or merge is made by this work unit.

One fixed source copy and the existing qualified environment were reused for
the serial tests, with one compute task and one passive observer. The first
worker exited before the final label/test corrections were copied in. Retain
the initial failure log/ledger, final logs, exact drivers, base commit and
source patches under `DATA/work/theory-near-group-boundary.o60nua4e`.
The disposable source copy and generated public test products are removed after
the worker exits; the compute session and observer are closed. Existing DBs,
original scientific proofs and other-session trees remain untouched.

### Research-entry decision deferred behind the scientific core — 2026-10-05

The user confirms a thin entry that does not force a mathematical search route.
A human through an external agent, or a research agent itself, may select or
combine bounded enumeration and symmetry/structured methods within the declared
scope. This does not identify the old launcher or program catalogue as the
successor interface. Domain-local versus shared project entry remains an open
design choice, to revisit after the core boundaries are qualified and before
an entry cutover; no new launcher implementation is selected now.

The current design is owned by
[research entry and route choice](../design/theory-development-execution-plan.md#research-entry-and-route-choice),
with order in the roadmap. The focused documentation change also corrects
operating prose that could be read as prescribing the current hosted interface.
The development focus remains the complete theory scientific-core reconstruction,
its actual callers and independent products. No runtime interface, mathematical
capability, release claim or other session's implementation is changed.

For later receiving, theory supplies its scientific/public-operation and research
requirements; full-chain coordinates affected cross-domain consumers and shared
adapter changes; numerical methods retains its own research and execution
responsibilities. Choose one editor for each coupled shared change. This note
records the user's direction and theory's local documentation, not an assertion
that another owner has received it or that an entry layout is agreed.

The previously started bounded host study has already exited successfully at
the process level after 367.303 s on fixed source `e5d8a9cad`. Its execution
record reports all six original proof files unchanged; its Worker ledger records
two method experiments and one positive complete validation. Those records are
not independent artifact qualification, a new category claim or acceptance of
the old entry design. Retain the generated methods, output, logs and fixed
source under `DATA/work/theory-host-path-20261005.xwKBtk` pending the remaining
artifact/lifecycle closeout. The finished run's passive observer is closed;
no follow-up model experiment is launched for the deferred entry question.

### Semantic reconstruction preparation — 2026-10-05

The follow-up audit of PR #157 at `a2b277f25` finds residual protocol coupling:
descriptive `ring`/`cat` fields are required at mathematical intake and selected
constructor/completion boundaries; raw fusion-row order and explicit zeros can
change parent/restriction acceptance. Passing import-isolation and scientific
controls did not detect those dependencies. Execution ownership also needs
review: a single scalar completion currently uses the campaign's preparation
and source-copy machinery. That observation alone proves neither that all
freezing is redundant nor that it is the principal runtime cost.

The local preparation over `f741ec12c` updates the existing design, priority,
architecture, operating and development guidance. It adds three opt-in classes
to the existing object-executor test file, not another runner or runtime
framework. The [semantic acceptance contract](../design/theory-development-execution-plan.md#semantic-reconstruction-acceptance)
owns the obligations; old test call wiring and serialized envelopes do not
prescribe the successor. This unit changes no production mathematics and does
not modify the independently owned publication candidate.

| New construction check | Observed result |
| --- | --- |
| Scientific preservation controls | Six pass: exact positives/refutations, invalid coordinates, changed-parent refusal, operational failure, original-subject binding and cold producer-independent reads. |
| Native preservation control | One test with two scopes passes in 47.638 s: genuine-multiplicity complete matrix N/F/R and N/F restriction, including cold reads. This is rank four/max two, not high-rank qualification. |
| Successor boundary obligations | Five tests expose ten failing subcases: missing descriptions, description-neutral completion/constructor acceptance and equivalent N encodings. The final run exits 1 with four assertion failures and six rejection errors in 0.356 s. These are live unmet obligations, not passing expected failures. |

The A1 test verifies supplied semion data and isolates output acceptance with
a stub; it does not qualify native q6j construction. Existing high-rank,
near-group, affine, open-method and consumer evidence remains scoped to its
tested source. Select affected complete and adverse cases on the successor;
these initial probes do not replace that qualification or establish P1-A/P1-R
completion. Ordinary pre-push qualification remains separate from the opt-in
unmet-boundary checks.

The next unit defines and builds the mathematical input/operation/product path,
selectively retaining qualified kernels and necessary evidence mechanisms.
Review actual execution and dependencies before switching direct/research
callers and retiring the superseded responsibility. Full-chain owns its actual
consumer adaptations and shared integration; theory provides changed meaning,
fixed source and mathematical/product checks. This is a design/construction
handoff, not a request to accept a new core or a claim of downstream receipt.
There is no new worktree, model run, DB rewrite, permission change or publication.

Preparation checks pass: source lifecycle classification, 24 added local
Markdown links, 20 privacy self-tests, the 15 selected documentation/test/task
files and diff whitespace. The six preservation controls were rerun after the
test-output cleanup and pass in 0.587 s. This is a targeted construction-guidance
review, not a full-repository scientific audit or the ordinary release gate.

### Theory receipt of the semantic construction review — 2026-10-05

Review the full-chain owner's working-tree `Semantic reconstruction plan review`
over `005c3addb`, together with its preceding real semion/Rep(A4) proof probes.
Receive its three points at their stated scopes, not another implementation or
whole-release approval:

1. Keep mathematical relations distinct from recorded-byte binding. The existing
   semantic contract already requires this; no weaker basis, embedding, coordinate
   or proof check is introduced.
2. Include complete parent-bound proofs in the product cutover. Static tracing
   confirms primary-only resolution in persistence/reopening and reference
   selection, plus direct-reference-only collection in the category reader.
   The scope-specific mathematical readers already check complete evidence.
   The successor must carry the full original parent proof through retention,
   reading and actual consumers, not relabel the child or repeat full verification
   solely for storage. Existing receipt classes are not prescribed interfaces.
3. Remove the competing current-closeout narrative from the execution plan.
   Replace it with links to historical qualification and receiving evidence;
   those sources keep their scope without selecting successor APIs or closing
   the newly demonstrated obligations.

The existing independent-process test helper now supplies scalar Rep(D3) and
genuine-multiplicity Rep(A4) parent-bound product probes. Both prove N/F and then
R, reopen the complete original parent/child evidence without a backend, and
reject missing or changed parent evidence. Both subsequently fail ordinary
retention with `primary receipt crossed its one-object scope`: one selected
test, two failed subcases, 40.403 s. Its later cold product-reading assertions
are therefore not yet exercised. This independently confirms the reported gap
on the local theory implementation; it does not repair it.

The six preservation tests plus the native NF/NFR test pass again after the
shared-helper changes: seven tests, no skips, 43.730 s. The shared helper's retention
controls prohibit backend launch/reverification and compare the full reopened proof
bytes. Existing cold-read tests still exclude producer/research dependencies.
Actual inventory, selected-product and lattice/task receiving remain separate
consumer qualifications owned with full-chain. Rank-four/max-two controls do
not establish the high-rank release domain.

The plan, operating commands, roadmap, Status and task checkpoint incorporate
this return. It extends the construction harness, not production mathematics,
storage formats, runtime permissions or another owner's worktree. It makes the
acceptance requirement explicit for an existing proof route, not a mandate to use
parent reuse or restart deferred optimization studies. The next unit remains
the independent mathematical input/operation/product reconstruction; no new
proof-graph framework, research campaign, commit or publication is introduced.

### Mathematical intake and complete proof product replacement — 2026-10-05

Implement the next bounded unit on the theory working tree over `f741ec12`,
following the semantic construction review above. This is local implementation
and qualification, not an independently accepted or published successor.

**Responsibility replaced.** Complete `spec@v3` mathematical intake no longer
requires `ring`/`cat`. Python and native loaders accept their absence; emitters
do not invent descriptions. Scalar completion, full-subcategory relations and
A1/SO5 constructor-output checks use mathematical coordinates and validated N
coefficients, not descriptions, N-row order or explicit zero rows. Independent
C6 transport carries mathematics without synthetic names. Exact F/R, basis
order, coefficient embeddings and original subject-byte binding remain owed;
duplicate/unknown zero coordinates and genuinely changed parents still fail.

`evidence.category.persist/reopen` now own complete proof files. The old
`closed_object` persistence/reopening functions are removed, not wrapped.
The existing scope-specific mathematical readers remain distinct. Their actual
reads identify the full original closure, including a proved N/F parent of a
checked R child. Storage writes that closure and publishes its root last;
the category view exposes positive complete proofs only. Negative and invalid
child evidence remains retainable without becoming a category. No new verifier,
proof graph, archive schema, source lock, research entry or compatibility writer
was added. Existing CLI, research callers, selected comparisons and downstream
category readers use this owner. Historical compact archives retain their
necessary read-only boundary; original DBs were not rewritten.

**Qualification.** The four selected reconstruction classes pass together:
16 tests, no skips, 197.439 s. They cover scalar and genuine-multiplicity NF/NFR,
nameless completion, independent C6, mathematical counterexamples/nonresults,
producer-independent cold reads and complete parent-bound products. The latter
exercise every advertised artifact, actual inventory/selection, task preparation
and paged Worker reads, then remove/change parent evidence and require refusal.
The matrix is Rep(A4), rank four/max two: this is not a new high-rank qualification.

The affected category-input, handoff, reference-consumer, scalar/structured-input
and selected method-regression run passes **118 tests, no skips, 92.566 s**.
The complete-child native control separately passes dense/sparse N, positive,
zero-R and changed-F cases; it retains nonpositive child proofs and rejects them
as category inputs. Positive receiving uses the original child proof, not a
fresh primary verification. Python negative/operational controls and existing
retention interruption, truncation, symlink and contradictory-receipt controls
also pass. Source-lifecycle and diff checks pass.

The real DSH/scripted-model smoke passes **six selected tests, 55.140 s**:
complete scalar proof, matrix NF/NFR with unresolved identity, explicit optional
identity, small-category selection and the named A1 entry. The other 64 tests
were not selected. One stale smoke expected automatic identity after `validate`;
it now checks the actual complete-proof outcome and absent identity instead.
The separate explicit-identify smoke still proves that operation works. A
consumer test's call-count probe was also moved from the retired file API to
the actual mathematical proof read; the one-read obligation was retained.
These are test corrections, not restoration of old coupling. Full release gate,
live-model research and fresh high-rank/reduction campaigns were not rerun.

**Receiving and next boundary.** Full-chain can inspect the local API move,
complete-parent proof closure and current consumers together. Formal receiving
still needs the fixed integrated candidate; these local tests do not claim it.
Do not cherry-pick an API retirement apart from its caller changes. The next
core work is affected high-rank/reduction and open-method qualification plus
remaining execution-responsibility review under the existing finite plan, not
another launcher, general proof system or repeated low-rank campaign. Whole
P1-A/P1-R and M3 remain open. All generated test proofs/runs were disposable;
the completed checks' temporary logs were removed after recording these results.
No scientific DB, other-owner worktree or persistent source checkout was created
or removed for this unit. No commit, push or merge was performed.

### Execution-inheritance audit and construction correction — 2026-10-05

Audit source: the local theory working tree over `f741ec12c`, including the
uncommitted mathematical-intake/product replacement above. This is not a review
of a newer remote PR head. The following results were reproduced in the
preceding read-only audit; this documentation unit does not fix them.

| Remaining boundary | Reproduction and scope |
| --- | --- |
| Strict-unit F representation treated as different mathematics | A valid explicit unit F entry leaves complete C2 verification positive but breaks Python parent binding, scalar completion-output and restriction checks. A real native Rep(A4) parent and complete child both prove, while dependent-child verification returns `INPUT_INVALID` (rank four/max two). Native scalar identity accepts implicit units and fails on the explicit-unit variant. The contract already allows both representations. |
| Research environment policy inside identity | Adding an unrelated ambient `KB_DIR` or `ANYONWIKI_DIR` makes scalar identity unavailable despite explicitly supplied sanitized execution settings; the same complete-category verification still proves. No source access or mathematical input change is involved. |
| Unused native source closure required by Python execution | The Python child snapshot reads 15 Julia files, totalling 523,076 bytes, while its runtime has no Julia execution. A mocked file-access failure for native sources leaves Python primary verification working but raises `FileNotFoundError` in the Python child. No native files were deleted; this is a dependency-isolation reproduction. |
| Sparse-only N at matrix-polynomial input | `matrix_polynomials.reconstruct` succeeds for sparse C2 N and rejects the same coefficients with a valid explicit zero row. This is public-input inconsistency, not evidence of incorrect polynomial equations. |

The preceding audit also passed six `ReconstructionScientificControls` tests;
the independent C6 input path accepted the explicit-unit control. Those results
do not qualify the affected relations or every identity backend. No full release
gate, live-agent or new high-rank campaign was run. The unit-coordinate,
environment and source-isolation probes are not yet maintained regressions.

History review distinguishes the preserved algorithm from its surrounding
policy: the identity ambient guard dates to the earlier implementation, and the
Python child's native snapshot selection survived later module/caller cutovers.
The existing guidance had already forbidden automatic interface inheritance.
Repeated definition was therefore not the missing deliverable; implementation
selection and architecture qualification had not enforced that distinction.
Import isolation cannot detect copied preconditions, and passing a scientific
fixture cannot establish the independence of its surrounding execution path.

The documentation correction gives the existing execution plan one concrete
construction procedure. Start the successor's mathematical/product path without
the inherited control graph; select algorithmic functions and their necessary
dependencies, then produce a running scalar/matrix NF/NFR proof/read path before
adapting research callers. It covers complete parent-bound proof as well as
one-pass proof. Preserve exact adverse controls, source recoverability, original
byte binding and independent assurance. Whole-module reuse needs its actual
responsibilities justified; creating a new directory or copying a module is not
architectural evidence. Review at implementation selection, first retained proof
and caller closeout using existing tests/records, not another harness or registry.

Current status, roadmap, entry instructions, architecture, operator coverage and
checkpoint distinguish this unfinished implementation from earlier qualified
repairs. The old reports and original scientific evidence retain their scopes.
Affected high-rank/reduction, open-method, optional-operation and public-consumer
qualification remain within the existing P1-A/P1-R release scope; no new family,
classification, inverse solver or numerical research obligation is introduced.

**Receiver boundary.** Full-chain may review this instruction change without
accepting a replacement core. Theory next supplies actual source, changed public
meaning, original-proof behavior and the necessary caller changes as a working
whole. Earlier receiving is not blanket acceptance of that future source.
Full-chain owns its consumers/integration; numerical work and the F-R2 allocation
are unchanged. No other-owner checkout, production source, test implementation,
DB, runtime permissions or remote Git state is changed in this documentation unit.

Documentation checks pass: 41 added local links in the selected working diffs,
checkpoint JSON, whitespace, 13 selected privacy-scanned files and the 20-case
privacy self-test. These working diffs include the preceding uncommitted batch;
the counts are not new scientific qualification. The existing parent-task note
records the correction without closing reconstruction. No new production tests
or publication gate were run for these instruction-only changes.

### First independent mathematical/product slice — 2026-10-05

Local implementation over `f741ec12c`, following the construction correction
above; existing uncommitted work is preserved. This is not a new remote review,
whole-mainline cutover or downstream receipt.

**Actual path and implementation selection.** `verification.category.verify`
accepts supplied exact NF/NFR, validates coordinate accounting, selects exact
arithmetic, invokes the qualified mathematical predicates and produces one
`evidence.category_record.CategoryRecord`. Python scalar/based-ring predicates
are extracted from their historical envelopes; the historical callers use the
same algorithms, not duplicated pentagon/hexagon implementations. Native execution
calls explicit mathematical operations in `Verify.jl` through `category_verify.jl`.
It does not instantiate the old campaign, batch, candidate, receipt hierarchy,
identity computation or completion engine. Native source bytes are staged for
that call and cleaned afterwards. Generic process transport no longer imports
research confinement for ordinary verification; that import stays at its actual
confined-research operation.

The retained record has the original input bytes, declared NF/NFR scope, ordered
checked stages, selected implementation text and runtime observation. The one
original-record digest protects scientific evidence, not development requests or
source-version compatibility. A parent-bound record embeds the full original
positive NF evidence and checks the child's exact coordinate relation before R.
There is no generic proof graph, candidate identity, database-version registry or
new research launcher. The reader imports neither mathematical kernels nor a
producer; original recorded outcomes do not depend on today's runtime. This is
a candidate replacement product, not permission to keep a permanent second store.

**Scientific and semantic controls.** Complete C2 scalar and genuine-multiplicity
Rep(A4) NF/NFR work without descriptions. Both one-pass and parent-bound products
work in fresh interpreters that refuse the old executor, batch, receipt,
search, Worker, completion, realization and confined-research imports. Separate
cold readers also refuse verification/backend imports and subprocess execution.
Correct explicit unit F/R, N-row permutations and zero-N encodings preserve
acceptance; wrong units, changed F, duplicate coordinates and incomplete tables
remain errors. Matrix off-diagonal strict-unit zero entries are covered. The
parent-bound route's observed native stages include hexagons, not pentagons.
Nonrigidity and degenerate braiding, runtime failure, malformed kernel returns,
expired native deadlines, missing/changed parent evidence and original-record
tampering have separate controls. Python-only execution does not read native
source files. Native progress comes from the kernel's existing internal phases,
not an external liveness poll.

Two other audited input-policy issues are corrected in their existing owners:
scalar identity respects the explicitly selected runtime despite unrelated
ambient DB variables, and matrix-polynomial reconstruction normalizes validated
N coefficients before using the sparse ring kernel. Duplicate, unknown, negative
and Boolean zero rows still fail. Neither repair adds an identity requirement
to category verification. The old completion/restriction/native-identity unit
comparisons and old child snapshot route still need actual replacement or
correction during their caller cutovers; these tests do not silently cover them.

**Acceptance limit and next unit.** This is the first running mathematical/product
slice, not whole P1-A/P1-R completion. It has not yet received the optional
coherence/coefficient witnesses, advertised high-rank qualifications, research
method consumers, public inventory/downstream consumers or process-reuse
qualification. Their absence is not permission to route back through the old
executor. Next transfer the needed mathematical routes, qualify their actual
inputs and reductions, then switch and retire responsibilities with their real
callers. Keep scoped operations optional and preserve independent assurance.
No performance gain is claimed from small fresh-process controls; complete-path
cost and source/environment recovery need the selected release qualifications.

Full-chain receiving is not requested for a partially switched public interface.
The working-whole handoff will identify the changed product and necessary agreed
consumer closure. No other-owner checkout, production DB, existing original
scientific evidence, model account or remote Git state was changed. Tests use
disposable input/output/source staging, not new permanent frozen checkouts.

Validation on the final selected implementation: 17 successor tests pass in
136.421 seconds, including six native controls; no skip. The preceding 12
scientific/boundary controls pass in 46.183 seconds, and the preserved Python
executor script passes with Julia execution explicitly unselected. The full
matrix-polynomial test passes 12,101 path predicates, 595 strict-unit predicates
and 15 mathematical/claim mutation controls, plus the new zero-N tests. The
focused explicit identity-runtime/environment test passes. Lifecycle, whitespace
and selected-file privacy checks pass. No full release gate, live-agent E2E or
new high-rank campaign was run; the full native identity suite was not rerun.

### Verification, execution and retention boundaries — 2026-10-05

This corrects the preceding unpublished slice in the existing theory worktree
over `f741ec12c`, preserving earlier local changes. It is not another reconstruction
branch, a research-host replacement, or permission to discard qualified mathematics.
The review found two correctness defects: an algebra failure during intake could
become input rejection or escape the nonresult boundary, and Python could attach
current disk source to previously imported functions. Format names, the existence
of a retained-record digest, and source size alone were not evidence of defects.

The implemented responsibilities are now:

- `verification.category.verify` returns mathematical checks and execution
  observations. It reads no Python source for packaging and constructs no product.
  Intake and parent-binding algebra failures remain UNRESOLVED at their actual
  stage. A conditional R-on-NF check takes the exact NF subject and makes that
  assumption explicit; it is not an unconditional complete-category proof.
- `backends.category_execution.verify_record` freezes the selected Python source,
  executes it once, and joins the original complete positive NF record when
  required. The native adapter freezes and executes its actual selected Julia
  source. Python-only checks do not read native source. This uses the existing
  process/staging primitives, not a new controller, registry or durable service.
- `evidence.category_record` retains the original subject, scope, checks, runtime
  and source bytes. Source is opaque base64-encoded original bytes: a valid
  non-NFC source comment must not be rejected by mathematical JSON normalization.
  An unchanged implementation is stored once in the full retained NF parent and
  referenced by the child. New source keeps its own bytes. No generic proof graph
  or source-version lock is introduced. Checked record access and saving do not
  reparse or rehash it. Cold opening still checks the complete original bindings.

The existing exact input format is retained for its coordinate and algebraic
embedding meanings. Parser diagnostics and the redundant multiplicity flag are
optional; supplied annotations are still checked. Scalar coordinates still reject
N greater than one, and genuine-multiplicity inputs keep complete matrix accounting.
Python/Julia readers and affected scalar consumers agree on the optional fields;
no fake metadata is injected or stored. Input checking is performed once per
subject in the Python operation; native execution retains its own input boundary.
The qualified mathematical kernels and independent controls are unchanged.

The retained execution deadline now covers the entire process, including input
algebra. Nested native execution stays in its owning process group, and temporary
native materials stay under the outer disposable staging tree. A bounded probe
confirms timeout leaves neither an active nested process nor staging. Direct
in-process Python mathematics remains synchronous; its optional deadline is for
native calls. This distinction is documented, not a new scientific time bound.
The writer stages complete bytes before a non-overwriting publication; an injected
interruption publishes no partial record and leaves the same target retryable.
Retention and cold reads invoke no verifier, constructor or research ledger.

Validation:

- 28 successor tests pass in 146.722 seconds, including six native tests and no
  skips. They cover complete C2 and genuine-multiplicity Rep(A4), exact adverse
  cases, complete and conditional proof scopes, original parent/tamper refusal,
  cold reading, optional annotations, unexpected backend exceptions, no repeated
  validation on access, interruption cleanup, deadlines and actual-source execution.
- A fresh direct mathematical process also succeeds with product, old verifier
  and research owners unavailable. The pre-existing 12 scientific/boundary controls
  pass in 44.648 seconds; the seven bounded-cohort tests pass in 51.738 seconds.
  Those seven use synthetic orchestration and do not establish R4 mathematical
  enumeration or fresh category validity. Shared process observation/deadline
  controls pass. Lifecycle, whitespace and selected privacy checks pass.
- Five complete C2 calls give approximately 0.62 ms median for direct checking
  and 225 ms for frozen execution plus record generation. These are different
  requested operations, not a claimed speedup. A final NF parent occupies 246,343
  bytes and its dependent record 247,378 bytes, including the full original parent;
  the shared source bytes occupy 183,539 bytes once. Opaque source encoding and
  the explicit execution implementation cost space. No high-rank throughput or
  persistent-runtime performance qualification is claimed from this small control.

Self-review conclusion: finish this finite boundary correction before transferring
more scientific routes; otherwise those callers would inherit the confirmed
misclassification/source defects. The alternative of adding another high-rank
case is lower value until that correction holds. This unit is now locally
qualified, not whole P1-A/P1-R acceptance. Next transfer the required reduction
witnesses and affected advertised high-rank cases, then qualify actual direct,
research and public-consumer cutovers and retire replaced responsibilities. Source
packaging cost and useful runtime reuse remain explicit release qualifications,
not a reason to add a new host framework here. Existing original records and DBs
are unchanged. No other-owner implementation, permanent checkout, model run,
commit, push, independent receiving or full release gate is included in this unit.

### Stage and execution-source ownership — 2026-10-05

The follow-up review reproduced inherited ambient Sage selection, native
braiding errors attributed to fusion, and lost native source after abnormal
process exit. Previous successful-path and cold-read controls did not establish
those boundaries. This unit changes the existing unpublished successor, not
the scientific scope, a new framework or a production DB.

**Implementation disposition.** Retain the qualified scalar/matrix predicates,
exact coordinate contract, independent product reader and shared process tools.
Replace the draft pair of native complete/conditional wrappers and the CLI's
whole-call error attribution with one `Verify.verify_category` operation. It
loads once, owns fusion/braiding stage results, and preserves completed NF when
a subsequent caught braiding exception occurs. The CLI transports that result;
it has no independent scientific classification policy. The transport adapter
keeps selected source even when launch, exit, deadline or decoding fails. It
does not fabricate observed runtime or recover a proof from progress. Abrupt
exit without a usable result stays unresolved; this adds no partial resume.

Default Python zero decisions now use SymPy without inspecting installed Sage.
The existing Sage primitive remains available by explicit backend selection,
with unavailable arithmetic returning unknown. Existing raw-input consumers
and their exact-failure controls follow the same default; no per-caller shim or
backend registry is added. Actual Sage scientific qualification was not run.

**Validation.** The new ambient-selection and failed-source regressions fail on
the preceding implementation. After correction, 24 Python successor tests pass
in 7.683 seconds and seven native tests in 167.748 seconds, without skips. The
native set includes genuine-multiplicity Rep(A4), complete NF/NFR, parent-bound
R, wrong/incomplete data, cold reads and isolated operational/abrupt failures
whose exact altered source survives retention and reopening. Twelve existing
scientific/boundary controls pass in 48.036 seconds. Exact literal, explicit
zero-backend, existing category/modular failure and shared process observation
controls pass. Transport fault controls cover both complete and conditional
verification. Lifecycle, whitespace and selected-file privacy controls pass.
These are bounded controls, not new high-rank performance data
or independent Sage assurance.

**Closeout boundary.** This closes the reviewed execution/result/source defects
on the independent mathematical/product slice. It does not switch production
research/public callers, receive the required high-rank/reduction witnesses or
qualify whole P1-A/P1-R. The next work remains those selected mathematical routes
and their real caller cutover under the existing plan, not another framework
definition or blanket claim from test counts. No new source files, persistent
checkout, hash lock, compatibility facade, other-owner implementation, original
DB rewrite, model run or Git publication was introduced in this unit. Disposable
test inputs, source variants and outputs are cleaned by their owning contexts.

### Matrix reduction witness transfer — 2026-10-05

This finite unit transfers two already qualified mathematical tools to the
independent input/check/execution/product path. It does not design another
framework or switch the still-old production research/public callers. The
choice over another scientific case is concrete: the new line must preserve
existing high-rank reductions before those callers can move without a loss of
capability. The unpublished working tree extends the preceding successor;
existing DBs and producing-revision evidence are unchanged.

**Path and responsibility.** `verification.category.verify` accepts optional
original splitting-basis and coefficient-coordinate bytes. The existing native
`Verify` owner checks the sufficient basis premises or every used coefficient
image, then the same complete fusion/braiding obligations. Execution stages the
selected inputs with the same source bundle; it does not call the old batch,
closed-object receipt or research controller. `category_record` retains the
original witness bytes with the subject and original proof binding. There is
no auxiliary hash lock, route registry, new source file or repeated verification
on retention/reopening. This edits an unpublished product draft, not released DB
formats or a perpetual old-format reader.

Malformed/false splitting proposals retain the complete generic pentagon route;
wrong F or R still fails the actual category predicates. Failed field embedding,
coefficient image or coordinate parsing is unresolved, not category refutation.
Only the exact images actually used can justify arithmetic; retained auxiliary
bytes alone are not witness acceptance. A proved NF parent keeps its original
basis evidence, and a dependent R call neither repeats that proof nor duplicates
the unused basis as a child input. Scalar inputs and conditional R refuse
inapplicable matrix/fusion witnesses explicitly instead of silently ignoring them.

**Complete high-rank control.** The ordinary construction operation supplies
D(A4), rank 14/maximum multiplicity 2: **497 N, 62,317 F and 539 R** coordinates.
Both the generic and complete-splitting routes prove the same original complete
N/F/R. Construction with the basis takes **5.933 s**; `verify_record` takes
**52.054 s** generically and **21.841 s** with the basis. These two times include
verification and frozen-source proof generation, not construction or later
file retention. Both products also retain/reopen without algebra, with unchanged
input bytes. This is a bounded matched observation, not a general speedup,
new category, identity, unitary/modular or physical claim.

**Controls.** The 26 Python boundary tests pass in 8.112 s. Five new native
controls cover the full D(A4) comparison, genuine-multiplicity good/false/malformed
bases, changed F and R, exact complex coordinates and wrong embeddings/images,
one-pass versus parent-bound R, original witness retention and cold reads.
They pass in grouped executions. An initial coordinate fixture used integer
text instead of the established exact `p/q` coordinate encoding; the verifier
correctly returned unresolved. The fixture was corrected, not the mathematical
or input predicate weakened. The original twelve scientific/boundary controls
also pass in 47.487 s. The seven existing successor native controls also pass;
their combined rerun with the coordinate control takes 245.067 s. In total,
**38 successor tests plus 12 preservation controls** pass across the focused
commands. Lifecycle, task-ledger, whitespace and selected-file privacy checks
pass; the privacy self-test passes all 20 cases. No full release gate or
live-agent run was included.

**Focus review and remaining boundary.** Conclude this reduction-transfer unit;
do not make its next optimization the next project task. The near-group source-
theorem route, remaining advertised high-multiplicity qualification and actual
construction/open-method/public-consumer cutover still precede retirement of
the old production responsibility. Runtime reuse and receiving retain their
declared scope. These are unfinished implementation/integration duties, not
evidence that the qualified mathematical/product slice needs another rebuild.
No other-owner implementation, permanent checkout or Git publication is part
of this unit. Bounded input/source/product staging is cleaned by the tests.

### Mathematical input and evidence text boundary — 2026-10-05

**Finding and scope.** The repeated mainline review found one inherited policy
crossing three boundaries, not evidence that the independent mathematical slice
needs another rebuild. Its shared canonical-identity codec required every string
to be NFC. A description alone therefore changed complete category acceptance;
a native diagnostic could discard an already proved fusion stage; and a Python
operational diagnostic could prevent retaining an otherwise correct unresolved
result. Four regression controls reproduced the failures before correction,
including exact-but-distinct Unicode labels and actual frozen Python execution.
The preceding direct native control accepted the same described matrix input.

**Responsibility correction.** Mathematical input and native-result transport
now use the existing source JSON decoder: duplicate keys, floating mathematical
values and nonfinite tokens remain rejected, while supplied text is preserved.
The category contract and predicates still own coordinate and mathematical
validity. Labels are neither normalized nor merged. The product owner uses
ordinary deterministic JSON serialization for its evidence binding, with JSON
escaping preserving diagnostic text, including filesystem surrogate escapes.
Runtime metadata need not be mathematical exact-number data. The retained
subject, witnesses and source stay original bytes; altered checks/parents still
fail the evidence binding. JSON formatting is not a scientific identity.

No shared canonical-identity protocol was weakened or changed. This is a local
correction of the unpublished product draft, not a completed-DB rewrite, new
compatibility reader, hash lock, text-cleaning wrapper or runtime framework.
The tests now supply ordinary caller JSON instead of filtering every fixture
through the same identity codec that caused the bug. Cold producer-independent
reading and source capture remain part of the exercised path.

**Validation.** The 31 Python successor controls pass, including full proof and
NF-parent-plus-R descriptions, exact distinct labels, invalid JSON, retained
operational diagnostics and evidence tampering; the final rerun takes 12.558 s.
All 12 native core/matrix-witness tests pass in 441.872 s, without skips. They
include genuine multiplicity, non-normalized native input and diagnostics,
preservation of proved NF after R failure, original parent/source/witness reads,
wrong F/R, false splitting premises and failed coefficient images. Complete
D(A4), rank 14/maximum multiplicity 2 with 497 N/62,317 F/539 R, passes both
generic and splitting routes on identical input bytes, taking 53.616/22.394 s
for verification and record generation; this is a regression control, not a
new optimization claim. Twelve existing scientific/boundary controls also pass
in 47.633 s: **55 focused tests pass in total**. The unchanged exact-JSON/identity
regression, lifecycle check, selected-file privacy scan, all 20 privacy self-test
cases and whitespace checks pass. No full release gate or live-agent E2E is
claimed.

**Closeout boundary.** This unit resolves the identified text/identity-policy
inheritance on the independent slice. It does not establish that the old live
research/public callers have switched. The required near-group source-theorem
transfer, remaining advertised high-multiplicity qualification, actual caller
cutover, retirement of superseded production responsibility, necessary runtime
reuse and independent consumer receiving remain the existing finite next work.
Do not add another rebuild or indefinite defect-discovery gate. No original DB,
other-owner source or background task is modified; disposable tests own their
input/source/output cleanup. No full release gate, live-agent test, commit or
publication belongs to this bounded correction.

## Near-group theorem transfer — 2026-10-05

**Purpose and boundary.** Transfer an already qualified high-multiplicity proof
route into the independent mathematical/product slice, not add a new research
question, constructor family or controller. The sufficient theorem remains
Evans–Gannon Corollary 5 with the qualified full normal-gauge binding. A source
solution alone does not prove the supplied category. Full input domain, units,
rigidity, exact source equations and every actual F coordinate remain checked;
R, identity, classification, novelty and physical qualification are separate.

**Implementation.** `verification.category.verify` and
`backends.category_execution.verify_record` now accept an optional original-byte
`near_group_source`. Its mathematical fields are `group_orders`, `pairing`, `a`, `b`,
`c`; the selected positive-dimension G+|G| theorem derives dimension and
multiplicity. No artifact ID, research metadata, source-question declaration or
canonical JSON formatting is required. Source-number encoding remains the
existing exact-number contract. Group product ordering is documented at the
[operator entry](../INSTALL_AND_OPERATE.md#theory-reconstruction-development-checks).
Additional annotations do not gate the mathematics and have no validity or
identity authority. Old envelopes missing these mathematical fields are not
silently unwrapped by the core.

The selected native process adds only the qualified Cuntz mathematics and the
`NearGroupSource` mathematical reader/checker. It does not load the old invariant
artifact owner, branch-search/completion module or sparse equation solver.
Coefficient-image replay and source-equation evaluation have one implementation:
old artifact consumers delegate to the same mathematical owner, and both proof
routes share the same complete F binding in `Verify`. Existing old artifact
formats are not a new-core input or a compatibility obligation.

Branch-specific coefficient proposals remain mathematical tools of their
construction/research callers. The new checker accepts their exact
`coefficient_coordinates` and replays the actual images; no proposal grants
validity. The large control below supplies those coordinates. It does not claim
the same cost when generic field construction is needed without them.

A false/malformed source or a different F gauge returns UNRESOLVED, not a
category refutation, and does not trigger generic pentagons implicitly. Missing
or invalid category coordinates retain their typed outcomes. A source witness
cannot replace R checks, be combined with another fusion proof route, or be
resupplied to conditional R when the complete original NF parent owns it.
Original subject/witness/source bytes remain in the ordinary category record;
cold reading executes no mathematics.

**Completed capability control.** The original rank-26/maximum-multiplicity-25
N/F from the [HI Fourier study](hi-fourier-near-group-study-2026-09-30.md) is
PROVED by the independent operation. The input is the same complete **701 N /
500,477 F / no R**. All **701 b residuals** and **500,477 F bindings** finish,
in addition to base/source/domain checks. No constructor or generic pentagon
run is invoked. Verification plus record generation takes **52.660 seconds**;
the child peak RSS is **3,002,318,848 bytes**. This is a fixed-input capability
transfer, not a controlled speedup or a new-category claim.

The study reads the old proof only to select original data. Its one-time
auxiliary-envelope reduction copies the five mathematical fields without
changing values; the new proof process never imports that reader. All seven
original evidence files, **35,658,055 bytes**, remain unchanged. The fresh
independent proof, exact executed source, progress, summary and study program
are retained in `WORK/theory-near-group-transfer.Wl3fr7` (about 45 MiB). No
expanded source checkout or environment copy is retained. The record owns its
selected source; this directory is useful evidence for the following caller
cutover, not a second category database.

**Qualification.** Six new native controls pass: complete Z3+3 and V4+4,
source-field coordinates and their failure, wrong/missing/unit F, malformed or
false source, separate valid/invalid braiding, complete parent reuse, selected
source retention after transport failure and fresh producer/cold-reader
independence. The five scientific/transport tests take 238.713 s; the separate
cold-reader test takes 32.329 s. The Z3 control also agrees with full generic
pentagons. The final auxiliary-format/adverse controls also pass in 109.963 s:
opaque annotations cannot gate a proof, but an old nested artifact is not
implicitly unpacked. Thirty-one Python core controls pass in 13.192 s, and 39 existing
boundary/scientific/method-helper controls pass in 56.268 s. These counts do not
double-count the separately run three helper tests. The unchanged exact-JSON
controls, scientific-reference check and lifecycle check pass.

Twelve existing native core/matrix-witness tests pass in **459.683 s**, including
ordinary matrix NF/NFR, original-parent use, failure-stage preservation, wrong
F/R, splitting fallback, coefficient-image failures and complete D(A4) via both
generic/splitting routes. Their D(A4) times are 55.510/22.940 s, with unchanged
input bytes. The actual confined complete-constructor/ordinary-verification
test passes in **101.760 s**, using the new shared helper closure and preserving
bad-F feedback. **89 unique unittest cases pass, without skips**; repeated
selections are not additional cases. The large retained record above preserves
its actual tested implementation. The later annotation-neutral intake change
does not change its five-field mathematical input or the shared predicates.

During qualification, two disposable legacy-test snapshots initially omitted
test-only inputs (a schema and the constructor CLI); the snapshot selection was
corrected. One new fixture incorrectly used an unreduced rational outside the
existing exact-number contract. It was corrected to test ordinary noncanonical
JSON formatting, without weakening the exact-number parser or changing a
mathematical acceptance rule. The full legacy source/binding suite then reached
its 600-second test limit without completion. Historical evidence already reports
**730.68 seconds** for that full suite: the selected limit was too short, and
this timeout cannot establish performance regression. No full-suite pass is
claimed. The follow-up explicitly selects the existing shared-source/binding/CLI
and V4 controls; Z13/Z15 branch-completion studies are outside that selection.
Their full rerun remains unperformed, not a new scientific optimization task.
The selected source/binding/CLI/V4 regression passes **468 native assertions in
82.345 seconds**, including direct V4 pentagons and untrusted deeper-field
coordinates. Its selection and log remain beside the large proof. All owned
checks are terminal; disposable input/source staging is removed by its owners.
Scientific-reference, lifecycle, selected-file privacy and whitespace checks
pass. No permanent checkout, background worker or watcher was added.

**Next work.** This transfers the source theorem into the independent slice; it
does not switch actual construction/research/public callers, retire their old
runtime responsibilities, qualify runtime reuse or establish independent
receiving. Proceed to those real caller cutovers, using the remaining declared
high-multiplicity controls where affected. Do not turn every historical case or
the next local optimization into another prerequisite. Scientific preservation,
architectural replacement and consumer receiving remain distinct. No original
DB rewrite, other-owner implementation, live-model run, full release gate,
Git commit or remote publication is claimed by this work unit.

## Structured CLI and public-product cutover — 2026-10-05

**Scope and ownership.** This is a local, uncommitted delta over `f741ec12c`
and the preceding dirty successor implementation, not an accepted/published
head. Theory owns the structured producer and category product. The coupled
public export, inventory and prepared-task changes are receiving adaptations,
not implementation of a lattice/numerical research controller. Full-chain still
independently reviews and accepts the changed public behavior.

**Actual replacement.** `search.execution.main` now resolves its mathematical
input, calls `category_execution.verify_record` and retains `CATEGORY.json`.
It no longer invokes `closed_object`, `local_batch`, receipt construction or the
old proof writer. Complete input bypasses construction; native internal progress
is forwarded, and an optional verification deadline remains operational.
Optional construction information takes the exact subject reference rather
than an executor object. Its failure does not erase a completed category proof.

`evidence.category.read` opens the new original record without old execution or
research modules. The existing original-archive readers are selected lazily;
damaged selected evidence cannot fall back to another format. This is necessary
original-data reading, not a conversion to a synthetic legacy receipt. The
public export's compact `retained_result` contains format/scope/outcome; its
reference binds the full original record. The `retained_members` map names the
actual readable bytes. Task assembly consumes that map rather than switching on
receipt schemas. Original source, witnesses and complete parent proof remain in
the record, not duplicated into each category view. Retained inventory and the
existing stacking selection can inspect these products without reconstruction.

**Related semantic correction.** Complete scalar shape checking no longer uses
canonical-identity Unicode rules. Optional fusion-group mathematics has a pure
data operation; original-byte binding remains with its evidence-facing caller.
Rechecking a different valid group-coordinate view does not pretend its
reserialization equals the original bytes. Distinct labels and wrong group maps,
exact fields, full coordinates and changed evidence remain checked.

**Validation.** The core/public/category-handoff/known-input selection runs 122
tests: 121 pass, one opt-in native legacy NF-with-R control is skipped. Ten
structured-CLI tests then pass without skips in 14.467 s, including genuine
multiplicity-two NF through the new native verifier, public export, prepared
task and complete paginated Worker read. Native internal pentagon progress is
observed. Another 27 helper-advertisement tests pass, and all 20 browser-driver
tests pass in 5.994 s. The latter include the actual new-record public reopening
through the configured repository interpreter while the standalone browser
interpreter has no project dependencies. The browser adapter reads optional
identity without requiring a legacy result body. There are 178 distinct passing
tests across these selections, with the one optional legacy control skipped. The
seven new public-product controls include cold reads with predecessors excluded,
actual task/Worker/proposal consumption, inventory/stacking, original parent
retention/tampering, negative/operational results and nonnormalized distinct
Unicode labels. The initial CLI rerun exposed two old receipt-based fixtures
and a test treating one read page as the whole matrix input. Tests now select
the actual producer/record and consume all pages; no old production path or
larger read allowance was restored.
Source lifecycle, ledger validation, whitespace checks, the 20-case privacy
self-test and the 24-file affected-content scan also pass.

The original rank-26/max-25 record from the preceding theorem transfer also
reopens through the public exporter and original-member reader without a process:
701 N, all 500,477 F, no R. Export plus original-member read takes 0.999 s;
the record is 47,284,593 bytes and the compact category view is 34,854,514 bytes,
predominantly complete mathematical input. This is a read-path measurement,
not another verification or a solver speedup. Original bytes remain unchanged;
a disposable hardlink supplies the new marker name and is removed afterwards,
without copying a DB or checkout. Ordinary test staging is also temporary.

**Self-review and next boundary.** This unit replaces an actual caller and its
public consumers; it does not enlarge the scientific agenda or add a controller.
The research Worker's validation/identity/matrix-comparison chain, old raw-input
CLI, remaining known-reference writers and runtime-reuse qualification remain
open. In particular, discovering a new record in inventory does not qualify
the still-receipt-based comparison caller. Complete those coupled callers and
retire their obsolete responsibilities before publication as a working whole.
The full release gate, live-agent run, independent receiving and P1-A/P1-R
closeout are not claimed. No original DB, other session's worktree, commit or
remote publication was changed.

## Research Worker and comparison cutover — 2026-10-05

**Scope.** This continues the local, uncommitted replacement over `f741ec12c`;
it is not a new launcher or downstream research controller. The replaced unit
is method/structured input, complete verification, optional identity, selected
matrix comparison, diagnosis, retained-input reuse and public handoff.

**Responsibilities.** Worker validation now calls `category_execution.verify_record`
and retains its `CATEGORY.json`, rather than building an old receipt/execution.
The execution owner checks that the process returned this exact input, scope,
witnesses and complete parent. Retention returns the checked original record;
Worker accounting does not reopen or adopt an earlier file after a failed write.
Fresh rows use `verification_record_id`. Optional identity never determines
whether a category is complete and verified. Failure feedback reads the actual
recorded check stages, not old fusion/braided/contract receipt projections.

Matrix comparison consumes two publicly reopened positive products of the
requested NF/NFR scope. Its native operation takes mathematical inputs, not a
parent receipt or research ledger. Exact comparison and replay of the serialized
mathematical certificate run in one bounded process, including runtime
observation. A supplied gauge is checked even for identical inputs; failure
proves neither inequivalence nor category invalidity. One comparison record
joins the original parent references, result, replay, runtime and any proposed
witness. It does not copy parents or synthesize legacy proof envelopes. Source
recovery follows the existing run-owned qualified-checkout/Git lifecycle, not a
new per-pair source store or version lock. Original archive readers remain
separate and read-only.

The finite near-group source partition can consume new complete records with
their actual source-theorem witness. The source operation uses only group
orders, pairing, a, b and c; original packaged source conversion stops at the
reader. Generic positive NF plus an unrelated source proposal cannot claim the
source theorem. The finite orbit remains conditional on the checked theorem
premises and proves no global classification, braiding or novelty. Three reused
matrix comparison/replay/gauge mathematical sources now have `live-core`
lifecycle classification because the new live driver directly uses them; this
is not blanket approval of their old producer interfaces.

**Semantic and cost corrections.** Candidate writes, method parameters/reuse,
mathematical-input reads and native identity transport use ordinary exact JSON,
not canonical-identity Unicode rules. Native scalar identity accounts for the
nonunit orbit coordinates while accepting explicit strict-unit entries; their
validity is the upstream verifier's premise. Sparse/dense N, explicit units and
different Unicode label encodings reach the same appropriate scalar identity
without changing original bytes. Reading a complete original research product
checks its input correspondence without repeating complete-coordinate validation.
Optional distinct mathematical operations still own their necessary input checks.
The original compact-DB branch explicitly handles its absent executor rather
than passing `None` to an old execution reader.
Reading prior method history also keeps the original diagnostic and its recorded
proof-reference field. A reproduced missing-field failure is fixed at that
read boundary, without rewriting old records or rerunning their methods/proofs.

**Qualification.** The coupled unit is locally qualified by these bounded runs:

- 32 core controls and the native source-partition control pass. Six scalar
  encoding/profile cases agree through Python and forced-native identity.
- All 75 nonnative method controls pass in 25.081 seconds; the nine native
  methods pass in separate selected runs. They cover complete genuine-multiplicity
  NF/NFR, altered equations, sufficient witnesses and fallback, selected comparison
  and gauge replay, failed coordinates, confined native research and fresh reuse.
  The encoding loop checks all three complete variants, shared identity and
  unchanged original downstream inputs, not an empty success denominator.
- All 57 Worker controls pass in 389.550 seconds. Negative and operational
  outcomes, original-proof reuse, constructor failures and bounded inventory
  liveness retain their adverse controls. Old-executor mocks and obsolete
  diagnostic/file-name expectations were migrated, not restored as dependencies.
- 104 public category/handoff/reference controls pass; one opt-in legacy native
  consumer control is not run. All 20 browser-driver controls pass in 7.843 seconds.
- Six selected real DSH/bundle/Worker compositions pass in 47.80 seconds: complete
  scalar proof/public read, both matrix NF/NFR profiles, separate identity,
  free-exploration and named symmetry entry. The other 64 composition cases are
  outside this selection. These use a scripted model, not live-model research.
- Three original pair/replay contract selections, lifecycle/reference checks,
  privacy controls and whitespace checks pass. Recorded replay remains distinct
  from algorithmically independent assurance.

These are scoped development runs, not a full release gate or fixed-source
independent receiving. No new-category or general performance-gain claim follows.

**Self-review and next unit.** This repairs the actual research path rather than
adding another family, workflow or mathematical gate. The new core neither
imports DSH/Worker nor requires their accounting to verify or read a product.
Old raw-input and known-reference producers (`closed_object.main` and the category
writer in `reference_study`), remaining advertised capability
and runtime-reuse reconciliation, and working-whole receiving remain explicit
next duties. Their remaining implementations are not silently labelled retired;
this unit does not finish P1-A/P1-R. No original DB, other-owner worktree, remote
branch or published history is modified. Test staging is temporary; no permanent
source checkout, environment copy, watcher or retained campaign is added.

## Raw-input and known-reference producer cutover — 2026-10-05

**Scope and boundary.** This is the next local, uncommitted unit over `f741ec12c`
and the preceding successor work. `evidence.category` provides a thin file
adapter for complete input, explicit NF/NFR scope, optional mathematical witness
files and one original positive NF parent. It calls independent retained
verification and saves `CATEGORY.json`; reopening imports no verifier/backend
and starts no process. It does not select a search route, create a research
controller, compute identity or grant physical/DB admission. `closed_object.main`
and its command entry are removed without a compatibility shim. The remaining
old executor and original readers are not declared retired.

The known toric-code/three-fermion producer constructs mathematical inputs
directly and uses that same independent verification/record path. Optional
construction information binds the record's original input. Failed verification
is retained but cannot become a target. Existing complete inputs remain
read-only, with neither reconstruction nor reverification. Fresh output checks
still protect occupied paths and scientific state. No numerical algorithm or
lattice research controller is changed.

**Scientific and semantic checks.** NF requires absent/empty R; the file adapter
does not drop supplied R or silently broaden the declared scope. Generic
Rep(A4), with multiplicity two, accounts for the full 1,846-coordinate pentagon
denominator, including 595 checked strict-unit identities, and exposes
completed/total observations. Its NFR child joins the complete
original NF record. A separate genuine-multiplicity splitting control retains
the original binary-basis witness, proves NF without the generic pentagon loop,
then verifies R against that parent without repeating NF. Original bytes,
declared scopes and process-free public/task reads are checked.

Initial fixture failures identified old assumptions: NF accepted supplied R,
progress used an outer receipt prefix/count key, and structured CLI fault
injection patched only the parent interpreter. The tests now exercise the
actual contract and process. All six F/R decoder fault variants are injected
into the frozen executed source; they retain `UNRESOLVED` at the correct stage,
including a completed fusion check before an R failure. Negative structured
results are read as original category records, not nonexistent old receipts.
No production fallback or old executor dependency was restored to pass tests.

**Qualification.** The combined core/CLI, reference, public-input/handoff and
presented-input selection runs 174 tests in 84.130 seconds: 173 pass and one
opt-in native control is skipped. That control is separately enabled and passes
in 14.180 seconds, including actual prepared task/Worker consumption. The added
native splitting-parent/R CLI test passes in 29.977 seconds. Standalone generic
matrix CLI/progress/cold-read controls and original scalar receipt
positive/negative/failure/read controls also pass. Source-lifecycle, scientific
reference, privacy (20 self-tests and scoped scan) and whitespace checks pass.
These are scoped development checks, not the full release gate, the full tensor
or graded-splitting suites, new high-rank campaigns, live-model research or
independent downstream receiving.

**Self-review and next unit.** Actual production references to the old execution
owner remain in bounded scalar/batch work, notably `completion.scalar`,
`search.scalar_attempt`/`bounded_scalar`, `verification.local_batch` and coverage
assurance. Replace those connections around mathematical inputs/results and
complete parent/occurrence obligations; preserve useful process reuse and
internal progress. Do not wrap the old executor, discard batching merely to
pass isolation checks, or remove needed original readers. Old receipt persistence
currently serves original-format qualification, not these new producers.
Retire superseded execution/fixture responsibilities with that actual caller
cutover. Capability/instruction/storage reconciliation, whole-chain qualification
and working-whole receiving remain open. This unit adds no permanent source or
environment copy, new mathematical family, DB rewrite, other-owner edit, commit
or remote publication; it does not finish P1-A/P1-R.

## Construction and restriction semantic closeout — 2026-10-05

**Decision and reproduced gap.** This local unit continues over `f741ec12c` and
the preceding uncommitted successor. Reusing an implementation, protocol or
interface is not contamination; responsibilities, dependencies and scientific
behavior decide. Prior kernel/caller qualifications missed live structured
builders and restriction receiving: a valid decomposed-Unicode description
passed direct verification but failed construction/proposal copies, while a
proved child without optional annotations failed its actual research receiver.
Literal F/R comparison also refused valid explicit versus implicit unit entries.
These were incomplete earlier fixes, not evidence that the whole mathematical
core must be rewritten or that every retained interface is unnecessary.

**Resulting chain.** Deligne, restriction, presented-input and scoped gauging
builders detach data without canonical-identity text policy. Structured writers
and their common payload reader use ordinary exact JSON; duplicate keys and
inexact inputs remain errors. The payload's recorded original bytes still bind
its candidate/source reference: alternate whitespace is legal for a new input,
not permission to modify an already bound file. No identity codec, source lock,
alternate proposal protocol or DB migration is introduced.

One same-coordinate F/R view now serves NF-parent binding, restriction relations
and the scoped original-gauge gauging guard. It checks the unit entries it omits,
including labels, fusion support, matrix indices and exact identity values.
Ordered simple bases, nonunit coefficients/embeddings and full fusion data stay
unchanged. This is not general gauge equivalence or category validity. Deligne
also checks supplied unit values before its strict-unit lookup can replace them;
wrong explicit input is no longer silently repaired during construction.
An out-of-domain gauging parent remains `unsupported`, not a backend failure
or a category nonexistence claim.
Optional original-gauge representation data is copied without Unicode policy
while its existing shape/exactness checks and independent category scope remain.

**Validation.** Five initial discriminating controls pass. The expanded
construction/proposal/core/CLI/public-input/handoff run then passes 186 of 187
tests in 150.960 seconds, with one optional native case not selected there.
Three explicit native controls pass in 79.837 seconds, including that case:
genuine multiplicity, complete NF/NFR, conditional R on original NF, and actual
prepared-task/Worker reads remain qualified. After the additional gauging guard
and builder correction, 17 affected controls pass in 17.751 seconds. These runs
overlap and are not additive counts or a full release gate.

The new actual stacking control writes and validates a complete parent, proposes
and writes its structured child, retains the new proof, and consumes the actual
research-to-public handoff without a constructor, schema recheck or backend on
read. It checks original files remain unchanged. Direct scalar/multiplicity-two
controls cover missing annotations, distinct Unicode labels, nested product
labels, N order/zeros, implicit/explicit F/R units, malformed unit coordinates,
changed nonunit values and tampering. The gauging control constructs the real
complete D(A4) parent but isolates its admission guard before child construction;
it is not a new full rank-21 gauging qualification. Lifecycle, scientific-reference,
privacy self-tests and scoped scan, task-ledger and whitespace checks accompany
the unit. No live-model research or independent receiving was performed.

**Self-review and remaining work.** Keep the existing interfaces where they fit;
do not start another design-reset cycle or globally replace all canonical codecs.
Integer-only constructor parameters, identity encodings and original evidence
references have different responsibilities from copied category data. This
unit qualifies the named construction/restriction/payload consumers, not every
host metadata contract. Bounded scalar/batch execution, useful runtime reuse,
advertised capability reconciliation, retirement of replaced production owners
and working-whole receiving remain open under the existing plan. The earlier
core tests did not close those duties and this unit does not close P1-A/P1-R.
Tests use temporary staging; no permanent checkout/environment, original DB,
other-owner worktree, commit, publication or new runtime harness is created.

## Near-group source consumer closeout — 2026-10-06

**Decision and scope.** The follow-up audit over the same local successor found
an incomplete public-consumer cutover: the research partition read new products,
but the advertised source CLI still selected only old receipts. Its N-only
helper also required canonical JSON and imported the old executor. Choose this
finite consumer correction before the larger bounded scalar/batch replacement;
it closes an already advertised operation without expanding scientific scope
or redefining the reconstruction. Existing adequate interfaces are retained.

**Resulting chain.** Both public source commands and the research partition use
the ordinary complete-product reader. The evidence owner selects the original
qualified source theorem and converts necessary old source packaging to the
five mathematical fields. One finite automorphism/orbit implementation and
one selected-partition implementation remain. The old parallel orbit/partition
functions and source-proof reader in the N-only verifier are removed, without
compatibility aliases, new formats, identity digests or category re-verification.

The N-only operation accepts labels, unit, full N rows, group coordinates and
the noninvertible label. It checks all fusion coefficients, including supplied
zero/duplicate/unknown-coordinate controls, without a subject envelope or text
format rule. The consuming source view binds that result to its original
category proof. The same input-encoding issue in constructor coefficient
coordinates is corrected: ordinary exact JSON reaches the native field checker
unchanged; malformed/inexact inputs and wrong arithmetic still refuse.

**Scientific and delivery limits.** An ordinary positive pentagon proof without
the qualified source theorem remains insufficient for source equivalence.
The source view exposes mathematical fields and `parent_proof`, not an old
source-artifact/receipt envelope. Complete category export is unchanged; any
downstream use of this optional source view needs its own receiving. N-only
structure is neither F/R validity, a microscopic symmetry nor a physical
qualification. No new category, classification, novelty or speedup is claimed.

**Validation.** The final focused Python/core/public-consumer run passes 53
tests in 16.102 seconds. The native Z3 source-product/CLI control passes in
67.763 seconds, with ordinary JSON/Unicode input, selected partition, duplicate
and unqualified-parent refusals, cold processes excluding old execution and
producer modules, and changed-witness rejection. The original-receipt and
actual constructor control passes in 48.008 seconds: the small complete source
is checked, retained, read without new processes, normalized to the same source
coordinates and inspected through the same CLI. Source/spec/kernel corruption
still rejects at the original reader; original fixture files stay unchanged.
The constructor receives indented exact coefficient coordinates and returns
the same complete N/F. Two earlier failures in the newly added test were test
wiring mistakes (a reader function name and copying a noncopyable old receipt),
corrected before this pass; neither is a passing or skipped control.
The genuine-multiplicity Worker source-nonresult/feedback/revision control also
passes in 25.021 seconds, preserving the original failed attempt while a revised
complete proposal passes ordinary verification. These 56 distinct focused tests
are not a full release gate, live-model study or independent downstream receiving.
Lifecycle, scientific-reference, scoped privacy and whitespace checks pass.

**Self-review and next unit.** This closes the named optional source consumers,
not all P1-A/P1-R work. The bounded scalar path still binds materialized proposal
occurrences and completed F-parent evidence through `completion.scalar`,
`search.scalar_attempt`, `search.bounded_scalar` and `verification.local_batch`.
Its replacement must join the existing independent category operation/product,
preserve useful native process reuse, complete selection/occurrence accounting,
conditional R proof and operational nonresults, and update its real readers
together. Replacing one verifier call or deleting the batch to pass an import
test would not satisfy that duty. Capability/instruction reconciliation,
retirement of superseded production responsibilities and working-whole receiving
remain open. No original DB, other-owner worktree, permanent snapshot/environment,
commit or publication is changed by this unit; tests clean their temporary roots.

## Near-group mathematical input boundary — 2026-10-06

**Findings and scope.** The follow-up scientific/consumer audit reproduced two
remaining protocol errors. The public constructor accepted a canonical legacy
artifact but refused the same input with a trailing newline and refused the
five mathematical source fields already supported by verification. Separately,
a complete positive source-theorem proof containing a floating diagnostic
annotation could be reopened but not consumed by source identity or research
reuse: those readers imposed a whole-document ban on floats. The research
candidate reader had the same mismatch. Inspection also found that an opaque
`body` annotation could wrongly select historical source conversion.

**Resulting responsibility chain.** Construction and verification share
`NearGroupSource`'s exact source checks on `group_orders`, `pairing`, `a`, `b`
and `c`. Construction calls the single Cuntz normal-gauge formula owner after
checking all source equations, returning complete unverified N/F. The formula
assembler is an explicitly untrusted mathematical operation, not a validity
token or bypass into proof. The public file adapter no longer imports the
artifact codec or branch-search module and no longer requires an artifact ID,
canonical text or named calibration alias. Calibration mathematics remains
directly available. Both QQBar and relative-field arithmetic remain; proposed
field coordinates must pass exact embedding and source/conjugate-image checks.
Case-specific field proposals remain mathematical research tools, not an
implicit artifact-reader dependency or a universal performance guarantee.

Original proof bytes and stored-byte bindings are unchanged. The evidence owner
projects qualified sources to their five mathematical fields for identity and
research input. It selects those fields before considering historical wrapping,
so unrelated `body` annotations cannot change interpretation. Witness JSON
decoding accepts annotations; the mathematical owner still rejects inexact
coefficients. Research candidate reading follows that same division. Fresh
method helper bundles expose the mathematical source constructor and omit the
old artifact codec; recorded methods keep their actual original helper sources.
Necessary original artifact/receipt reading remains at its existing evidence
boundary, not as a new constructor requirement.

**Validation.** The 50-test Python/core/method run passes in 112.910 seconds.
It includes actual confined Julia construction, ordinary complete verification,
deliberately changed F, and a further confined research operation reading the
annotated positive parent's mathematical input without recertifying it. The
native independent-polynomial source controls pass 70 assertions; complete
normal-gauge construction and ordinary full matrix verification pass another
65, including wrong and missing F and observer-failure controls.

The initial ten-test native source suite runs in 414.439 seconds: nine pass,
and one adverse subcase exposes an error in this refactor. Moving JSON loading
outside source checking let malformed auxiliary JSON reach the general
`INPUT_INVALID` handler. The auxiliary-source verification boundary now keeps
these input failures `UNRESOLVED`; malformed category data retain their own
invalid/incomplete outcomes. This failure is corrected, not skipped. The
affected source/gauge/format controls, expanded public-constructor rejection
controls, annotated original-proof/partition/cold-reader test and both real
method-loop controls pass together on rerun: five tests in 286.792 seconds.
Thus all 60 distinct focused Python/native-source tests pass across these runs;
the five-test rerun is not five additional independent tests. Lifecycle,
scientific-reference, scoped privacy and whitespace checks also pass.

The positive controls include compact, indented and newline-terminated source
JSON, opaque floats and `body` metadata, cyclic and noncyclic full-source
construction parity, exact field proposals, complete F accounting and read-only
original evidence. Negative controls distinguish missing/changed F, invalid
source equations, floating mathematical coefficients, wrong field coordinates
and missing source premises. No sampling replaces a complete denominator.

**Self-review and limits.** This is a bounded repair of a usable research chain,
not a new near-group framework, campaign or mathematical classification. The
scope remains finite-abelian `G+|G|` complete N/F in the qualified normal gauge;
R, physical qualification and novelty are separate. No rank-26 recomputation,
new speedup claim, live-model study, full release gate or independent downstream
acceptance is asserted. Tests use disposable temporary roots; no original DB,
other-owner worktree, permanent source/environment copy or publication is
changed. The next reconstruction unit remains the coupled bounded scalar/batch
execution and its actual readers, preserving complete accounting, parent joins,
conditional R, useful runtime reuse and typed nonresults. P1-A/P1-R as a whole
remain open; this correction does not renew a family-specific research agenda.

## Independent batch execution checkpoint — 2026-10-06

**Decision and boundary.** Continue the planned scalar/batch cutover, not further
near-group research. The implementation trace found that archived F/R attempts,
bounded occurrence/identity accounting and finite-family C8 coverage all consume
the old object receipts. Replacing only the verifier call would leave those
scientific joins on the old path. This checkpoint qualifies their reusable
execution replacement; those callers have **not** been switched or retired.

**Implemented.** `backends.category_execution.CategoryVerificationSession`
uses the existing `category.verify`, exact native predicates and `category_record`.
One frozen Python worker serves ordered batches, with a lazy native process
reused across requests. Only an exact N-domain check can be reused within one
batch; every F/R predicate still runs and N proof state resets between batches.
Original complete NF evidence accompanies dependent NFR records. Ordinary input
JSON, source freezing, actual runtime, source-independent reads and existing
one-shot/witness paths retain their responsibilities. No new proof envelope,
research host, resume mechanism or current-version lock is introduced.

Transport returns all requested records or fails without publishing a prefix.
Native unavailability remains an operational failure, not category rejection.
Progress failures do not change scientific records. Deadline, abrupt-exit and
malformed-response controls poison and clean the operation. Reviewing cleanup
also identified that an already exited owner could leave its native child
holding stderr: stdout EOF now ends the failed request immediately, and abort
kills the owned group even after the direct process exits. An actual child
heartbeat control checks this case; it is not just a mocked process result.

**Validation.** The broad core, native-category and cyclic/noncyclic near-group
regression passes 46 tests in 282.840 seconds. After the final transport and
cleanup and stale-response controls, the final batch/core/native-reuse rerun
passes 42 tests in 35.448 seconds. These overlap: 50 distinct controls pass
across the runs, not 88. The expanded native probe includes genuine-multiplicity
Rep(A4), not only matrix-indexed multiplicity-free data. It observes one startup,
two N checks for four inputs spanning two exact N domains in the first batch,
fresh N checks in later primary batches, all six F evaluations, and R extensions
without rechecking their proved NF parents. One-pass native NFR is checked too.
The first stale-response run exposes a Julia dictionary value-type error when
adding the serial request number. The transport now explicitly permits that
operational integer; the final run passes. The counter is discarded before
mathematical interpretation and is neither a hash nor part of the proof format.
The initial timeout test expected the wrong exception class; it now checks the
existing `TimeoutError` contract rather than changing operational semantics.
No new high-rank run, general speedup, full gate, live model or receiving is claimed.

**Continue the same unit.** Switch completion/attempt positive-parent binding,
original per-input proofs, full proposal/occurrence accounting, C8 premises and
bounded-result readers together. Retire the superseded execution responsibility
after its actual consumers move; do not synthesize old receipts from new records
or waive coverage obligations. Capability/instruction/retention reconciliation
and working-whole receiving follow. P1-A/P1-R remain open. All test staging is
temporary and cleaned; no original DB, other worktree, permanent checkout,
commit or remote publication is changed.

## End-to-end encoding responsibility repair — 2026-10-06

**Scope and cause.** User-requested repair before the pending scalar/batch
caller cutover. The earlier review reproduced valid complete matrix N/F/R
becoming uninterpretable solely because of decomposed description text, and a
valid pointed interpretation becoming unreadable with decomposed object labels.
Shared Python/Julia exact JSON had confused deterministic bytes with NFC text.
Further actual-caller controls found canonical-byte equality at scalar solver
intake and exact-only JSON checks on ordinary research parameters/annotations.

**Implemented boundary.** The shared exact codecs preserve valid Unicode code
points; composed and decomposed labels remain distinct. Existing canonical byte
vectors and IDs stay unchanged. Source/research JSON and exact JSON share numeric
parsing but retain their different responsibilities: finite research parameters,
diagnostics and construction annotations are not exact coefficients, and opaque
failure text remains readable with its original escapes. Duplicate keys and
nonfinite research numbers, including exponent overflow, remain errors. Exact
N/F/R and conditional TQFT predictions still reject approximate coefficients.
No normalization, new identity protocol, compatibility framework or DB rewrite
is introduced.

The actual research loop accepts finite-number parameter domains, then validates
every category output exactly. A number outside a method's integer domain is a
recorded, nonexecuted `unsupported_input`, not malformed JSON or a refuted category.
Declared numeric bounds no longer inherit the arbitrary magnitude ceiling
`10^12`; statement/input size and execution grants remain their resource owners.
Scalar F/R completion accepts ordinary JSON and binds its original input bytes;
cold scalar-return readers preserve them. TQFT transport/readback separates
predictions from diagnostic metadata. External based-ring headings/display tokens
and FP source text no longer impose NFC; their mathematical grammars and complete
source comparisons remain. Existing source-tree path rules are unchanged and do
not apply to category labels.

**Qualification and self-review.** The receiving/TQFT regression passes 120 tests
in 178.060 seconds. The core/native/method run executes 102 tests in 913.375
seconds: all scientific controls pass, while one old test still expects every
floating research input to be a transport refusal. A later targeted run exposes
the scalar completion precondition and an overbroad Unicode validity check
introduced during this repair that would discard original escaped diagnostic
text. These are corrected, not waived; the three affected controls pass together
in 57.845 seconds. The final affected-chain rerun passes **82 tests in 197.079
seconds**. After removing the arbitrary parameter-bound ceiling, both affected
research controls pass again in 0.488 seconds, including a `2^300` bound. Across
overlapping runs, all **236 distinct selected unittest controls** pass after
correction; this is not a claim that 236 ran together on one frozen head.

The broad native controls include complete D(A4), rank 14/max multiplicity 2,
with 62,317 F coordinates through both generic and splitting-basis routes;
complete cyclic/noncyclic near-group source checks; changed/missing F; wrong
coordinates; and original parent/proof reads. Python/Julia original canonical
vectors and the scalar-return archive controls pass. Focused external display,
based-ring and FP controls pass without rerunning the full external databases.
Supplied-F/F-R request rejection, lifecycle inventory, scientific-reference,
scoped privacy and whitespace checks pass too. The final matrix and scalar
controls retain original bytes and distinguish invalid coefficients, incomplete
coordinates, failed mathematical predicates and operational nonresults.

**Receiving and next unit.** Changes are local and not independently received or
published. Full-chain receiving needs ordinary category/interpretation task
readback, exact coefficient rejection and original-byte preservation; it does
not need a new bridge, format version or numerical-method change. Receive the
shared codec and affected callers together, not only a producer. Source-tree
identity formats, original DBs and other-owner worktrees are untouched. Test
roots are disposable; no permanent source/environment copies are added. Return
to the already planned coupled scalar/batch callers, parent/occurrence/C8 joins
and reader retirement after this repair; P1-A/P1-R whole-mainline acceptance
remains open. No new classification, novelty, speedup, live-agent result or full
release-gate completion is claimed.

## Full-chain input responsibility follow-through — 2026-10-06

**Actual failures and correction.** The following audit went beyond a supplied
verifier input and exercised method output, complete proof retention, research
occurrence readback and reuse. It found two reproducible blockers and one
same-class redundant restriction:

- Near-group proofs retained the original witness, but the common input
  reader projected it to five mathematical fields. Receiving then compared
  that projection with the unchanged original research input and rejected a
  valid category containing an annotation. Further tracing reproduced the
  same mismatch for archived witness envelopes. New and archived input reads
  now preserve the original decoded witness. Source-orbit operations select
  their five coordinates separately, including necessary archive conversion;
  neither reader rewrites the original proof or its research input.
- Method intake recursively interpreted any `rat`, `coeffs` or `polynomial`
  key as mathematics, including keys in inert witness notes. Resource checks
  now select the actual near-group, splitting/graded-associator and coefficient-
  coordinate fields. The exact owner still checks the complete mathematical
  premises. Declared literal limits and the total output-byte limit remain;
  annotations are neither coefficients nor proof authority.
- Fixed 64-character category-label and 200-character description limits,
  together with a derived F/R-key limit, duplicated the total output-byte
  boundary and excluded valid inputs accepted by the core. These limits are
  removed. Method/path names retain their separate filesystem responsibility;
  complete coordinate syntax, exact coefficient checks and resource grants
  are not relaxed.

**Qualification completed at the scopes below, not a clean full-head gate.**
One frozen working-source copy based on
`f741ec12c` ran the complete category-core and method/Worker modules, public
category/handoff/interpretation consumers, comparison and partition controls,
structured/Deligne inputs, and bounded scalar completion/attempt/batch/C8
checks. Script-style suites run through their actual `main` entrypoints, not
an empty unittest collection. The disposable qualification command and logs
are under `autoTQFT-data/work/theory-full-chain-20261006-TYMkQY`. The broad run
finished at 16:37 UTC; its compute and read-only watcher are closed. Existing
environments were reused, with serial single-native-thread execution in the
broad run and one supplemental task at most. Neither source copy was edited
while a test consumed it. Per-stage exits remain unchanged:

- Core: **73 tests**, exit 0, 992.311s.
- Method/Worker: **143 tests**, 141 pass and two obsolete-fixture failures,
  exit 1, 1473.544s. Both were corrected and rerun as described below.
- Consumers/constructions: **199 tests**, 198 pass and one default native
  skip, exit 0, 316.024s. The skipped control passed its explicit follow-up.
- **10 of 11 independent script entrypoints pass**: matrix comparison,
  original finite-symmetry evidence, exact JSON, scalar completion, scalar
  attempts, persistent attempts, local verification batches, scalar coverage,
  coverage integration and matrix polynomial reconstruction. The remaining
  forced-native scalar-identity diagnostic exited 130 as detailed below.

`qualification.exit` is therefore **1, not PASS**. Corrected controls do not
rewrite initial failing logs, and a stopped diagnostic does not qualify its
unrun remainder. These are extensive theory-chain checks, not live-model
research, three-domain E2E, an external census or a release gate.

The complete core/native module passes **73 tests in 992.311 seconds**.
D(A4) complete rank-14/max-2 N/F/R passes both generic and splitting routes
(56.188s and 23.442s; not a new optimization claim). The new complete
rank-4/max-3 near-group annotation control passes actual confined method
execution, native proof, cold public receiving and cross-run method reuse;
altered original mathematical input is still rejected.

A final working-source copy under `final-M4ehWe` also covers long Unicode
labels, finite research parameters, enlarged literal grants, complete matrix
positive/negative controls, annotated splitting/coordinate input and reuse,
and source-orbit reads. Its 37-test run in 436.578 seconds found one obsolete
resource-bound fixture: it used `fusion_basis.injections`, not actual
`fusion_basis.channels[].injections`. Those duplicate assertions were removed
in favor of the resource tests that use the real mathematical fields. The
broader research run independently found a generated Julia reuse fixture
requiring annotations to be stripped; it now checks both mathematical fields
and preserved original annotations. No production compatibility branch was
added to satisfy either old expectation.

After the first final-source test process exited, only these test corrections
were applied to that copy. The full advertisement/entry controls plus actual
Julia construction, altered-F nonresult and annotated reuse pass **30 tests in
74.653 seconds**. Across the overlapping runs all **38 distinct affected
controls pass**, not 67 tests on one final head. The supplemental compute and
watcher exited before the additional follow-ups below. The broad chain used
its original frozen source throughout. Initial failing logs remain intact. A subsequent reader
docstring clarification changes no executable behavior.

The archived-source follow-up removes the remaining projection from original
input readback. It extends the existing actual historical-proof fixture, not
a new archive producer or compatibility layer: the native proof, cold read,
research input join, original annotation and source-orbit view are checked
together; an altered occurrence is rejected and proof bytes stay unchanged.
This supersedes that fixture's earlier expectation of a projected witness.
The follow-up also reruns the new-record annotated method/reuse and partition
controls. The one default-skipped native structured-CLI consumer control is
selected separately with its existing native-test switch enabled. These
follow-ups pass **3 tests in 145.199 seconds** and **1 test in 14.612 seconds**.
Together with the earlier supplement, all **40 distinct affected controls**
have passing final-behavior runs; their overlapping counts are not added.
The final method-input instruction clarification also passes the 29 entry/
advertisement controls (1.682s); it changes no mathematical operation.

The broader archived-source composite test also needed caller repair: its
method generated old source envelopes, and it reopened fresh proofs as old
receipts. It now explicitly converts the historical fixture into mathematical
proposal coordinates and reads new products through their actual record owner.
Missing or changed source evidence is still refused. The complete script
passes construction, coordinate transport/refusals, source theorem/nonresult,
generated method/feedback/partition, separate R obligations, missing-input and
noncyclic controls, including V4+4 with 29 N rows and 698 F entries. Its 14
Python unit controls also pass. No new legacy input branch enters the verifier.

**Performance finding, not a category verdict.** The broad scalar-identity
script passed its initial fusion, phase and rational controls, then reached
the D(S3) Eisenstein-field crosscheck. Its ordinary Python complete proof and
default identity completed before the test forced the generic native route.
That native call remained in `F_CHARACTER_LATTICE` for about eleven minutes;
process sampling found FLINT `fmpz_mat_hnf_transform` / naive-transform HNF
arithmetic, with one CPU busy and roughly 2--3 GiB RSS. It was not shown to be
a deadlock or an ordinary complete-verifier regression. The owned diagnostic
test was interrupted, its child was reaped, and the broad runner proceeded.
The module's exit is **130, not PASS**; its remaining controls are unqualified.
The two actual inputs (about 154 KiB) and bounded-follow-up instructions remain
in the run's `hnf-diagnostic-vtG8Zc` directory. This identifies a costly optional
arithmetic route; it neither proves native/Python equality for that case nor
justifies replacing the scientific mainline with an HNF optimization project.

The completed batch controls cover 43,008 outcome/index/route combinations,
actual complete Rep(D3) parents and Rep(A4) multiplicity, positive and false R,
changed F, dense/sparse N, whole-operation failures and public task/Worker
readback. Disposable and persistent scalar completion emit the same complete
F/R; useful within-batch N reuse and independent R obligations remain intact.
Coverage integration passes the Vec(Z2) full-ideal atlas, Fibonacci main-slice
plus empty-pivot strata, and Vec(S3) empty braiding locus with refusal controls.
These are bounded propositions, not a universal or R4 classification. Matrix
reconstruction checks 12,101 predicates across six complete ordered tensors,
plus an independent 595-predicate strict-unit control covering all 15 masks.

**Retention.** Both temporary source copies are 96 MiB and reuse the existing
environments; no completed category DB was duplicated. They remain only until
the qualified uncommitted source variants are durably recoverable at the next
publication unit, then this theory session removes them. Keep the small logs,
per-stage outcomes and the selected HNF reproduction inputs. Generated source-
campaign controls cleaned their temporary directories on exit. No other owner
depends on these test copies, and no owned qualification process remains.

The incomplete-input control also submits untrusted rank-two fusion data with
multiplicity `10^9`. It reports the exact missing denominator
`m^2 + (1 + m^2)^2` and eight diagnostic examples without materializing the
coordinate universe or claiming categorifiability/nonexistence (0.109 seconds
in the focused run). No complete high-multiplicity category or new performance
algorithm is inferred from that intake-only control.

**Architecture remains open.** Static tracing confirms that the new
`CategoryVerificationSession` has no production caller yet. Scalar completion,
attempt/batch accounting and C8 still use the old receipt-connected chain and
must switch together, retaining every input occurrence, original positive NF
parent, coverage premise, typed nonresult and useful process reuse. The old C7
producer is also superseded in production but still hosts assurance/optional
arithmetic controls; transfer those before removing its orchestration. Passing
either lower-core or old-path tests does not close these reconstruction duties.
No new compatibility layer, source/version lock, permanent runtime harness,
other-session implementation or original DB rewrite is introduced. Broad
tests plus responsibility tracing can find blockers and redundancy; they do
not prove that none remain. Publication and independent receiving are separate.

## Open-research guidance and live boundary guards — 2026-10-06

**Scope:** bounded instruction and reconstruction-test correction on the local
working source based on `f741ec12c`; no production mathematics, public product,
execution grant or release scope changed. The trusted acceptance boundary is
distinct from optional research algorithms. Completion/enumeration remain
supported tools whose execution/proof connections must be decoupled, not stages
every agent must traverse. Existing README, contributor, architecture, roadmap,
construction-procedure, operating and checkpoint guidance now agree. The
contributed wild-methods continuation informs this boundary without promoting
its reported category claims to independently checked results.

The same-class audit found obsolete negative guards in migrated method and
Worker tests: blocking `execute_closed_presentation` did not intercept the
current verifier, and blocking an inner constructor did not exclude the
current complete-input caller's parameter-resolution path. Guards now select
the actual forbidden operation and assert no call, even if an injected error
is swallowed. This covers incomplete/report-only output, supplied scalar/matrix
data, revision/reuse, optional identity, comparisons and current-product reads.
A duplicate retained-comparison guard now separately forbids construction and
verification. Controls actually producing or reading original-format evidence
keep that scope; old names were not mechanically removed from every test.

**Qualification:** 18 distinct focused tests have passing results: 13 direct/
research controls (6.936s), two Worker receiving/identity controls (0.995s),
and three native matrix controls. The first native run passed ordinary m=2
NF/NFR/negative cases and selected matrix comparison, but its temporary flat
test layout could not locate the coefficient/splitting fixture: 3 tests,
577.980s, exit 1. Restoring the test's relative fixture layout and selecting
that one test passed in 220.870s, exit 0, with no skips. This is not one clean
18-test invocation. Two additional in-memory fault-injection probes deliberately
entered the forbidden verifier/constructor and swallowed the exception; both
updated tests detected the call. Lifecycle, affected-file privacy, task-ledger
and diff checks pass. This is neither live-model research nor a full release gate.

Native checks reused the existing byte-matching mathematical source under
`work/theory-full-chain-20261006-TYMkQY/final-M4ehWe/source` in the workspace
data root. No new checkout, environment or category DB was copied. Logs, small
drivers and the changed test source are under
`work/theory-boundary-guards-20261006-kCPifz`; the original exit 1 and follow-up
exit 0 remain separate. After both tasks ended, the redundant flat test-source
copy was removed; its identical bytes remain in the nested copy. The theory session
retains one copy only until the test edit and its source dependencies are
durably recoverable, then removes this disposable run material; no downstream
consumer depends on it. Both owned compute sessions have ended.

**Next:** finish the already selected optional scalar completion/attempt/batch/
bounded-coverage caller cutover, preserve parent/occurrence/coverage semantics
and useful runtime reuse, then retire the superseded execution responsibilities.
Check open method use alongside that work rather than adding a new controller,
family or model study by default. P1-A/P1-R, required receiving and publication
remain open; this unit does not impose new obligations on the other sessions.

## Scalar completion coordinate boundary — 2026-10-06

**Selection and reproduction.** Before switching archived scalar attempts to
the independent category record, a direct control produced PROVED for complete
C2 N/F and its conditional N/F/R check, while `completion.scalar.validate_presentation`
rejected the same parent because only one encoding explicitly listed strict-unit
F entries. The raw-return and cold-archive paths share that check. Correcting
this scientific-input blocker was selected over another research case or a
verifier-call-only migration that would inherit the refusal.

**Change.** Use the existing `category_contract.symbol_coordinates` owner for
same-gauge F comparison. It checks supplied unit values and admissible channels
before omitting their redundant encoding; every nonunit F entry remains compared.
N, labels, unit and indexing keep their existing checks. No equivalence search,
normalization of original data, extra hash, schema or new controller is added.
Original parent/output bytes still bind the retained evidence. Subcategory
receiving and `verification.category` already use the same coordinate owner; inspection of
remaining legacy child/coverage readers does not qualify or retire them.

Raw scalar completion no longer eagerly imports the old parent-proof and C8
owners. The archived-parent and finite-family assembly consumers still load
their needed owners locally, pending their coupled cutover. This is selective
dependency ownership, not a substitute receipt or a claim that the old producer
protocol has migrated.

**Evidence.** Four new fast controls cover all explicit/implicit parent-child
unit combinations, changed or invalid coordinates on either side, complete
return/cold-archive preservation and independent import. The actual native
control excludes old proof, batch, coverage and research modules throughout raw
N-to-F-to-R execution, independent batch verification, retention and cold reading.
It produces four complete positive N/F/R records with their original NF proofs;
this is known-case qualification, not novelty or coverage. Its first run passes
in 31.583 seconds. Cold reads assert no solver or verifier call.

The additional core/batch/open-method selection passes 43 tests in 17.356 seconds,
including negative/incomplete/operational outcomes and report-only research.
Five existing affected script suites also pass: scalar completion, scalar batch
archive, scalar attempts, persistent attempts, and coverage integration. These
exercise one-shot/reused workers, complete occurrences, interrupted returns,
Vec(Z2) full-atlas and Fibonacci main-slice coverage, and the empty Vec(S3)
braiding locus with adverse controls. They preserve those specific scientific
obligations; they do not qualify a new proof protocol. No full release gate,
live model or independent receiving was run.

After changing only the native test's supervising call to reuse existing
process-group cleanup, its final five-control rerun passes in 33.159 seconds.
There are 48 distinct passing unittest cases across these runs, not a sum of
all overlapping reruns. The final test source and `final.log`/`final.exit` remain
with the unit; both serial runs exit zero. Lifecycle, diff and changed-file
privacy checks pass. The owned computation and its passive watcher have ended.

**Source and storage.** Reuse the existing mathematical snapshot at
`work/theory-full-chain-20261006-TYMkQY/final-M4ehWe/source` under the workspace
data root; its affected dependencies match the working source. The unit at
`work/theory-scalar-input-20261006-0PqWVf` links to that snapshot and copies only
the changed scalar implementation and test, not another checkout or DB.
`run.log` and `run.exit` record the successful serial qualification. Test-created
category products are disposable controls and clean up normally; no original
scientific data are changed. The source overlay and small logs/drivers remain
only until the changed source is durably recoverable, then the theory creator
removes them. No receiver depends on this disposable unit.

**Next bounded responsibility.** Replace the archived parent/proposal proof
joins, not the mathematical solver: completion preparation consumes mathematical
data; `scalar_attempt` must consume original category products for its separate
verification joins. `bounded_scalar` must preserve all
request occurrences and conservative whole-unit recovery; C8 and
`identity.scalar_quotient` must consume the same complete positive premises and
original coverage evidence. Switch their consumers together, qualify actual
reads and process reuse, then retire superseded execution. Do not synthesize
old receipts from new records, reprove on read, reopen boundary planning or make
this optional enumeration workflow compulsory for research. P1-A/P1-R remain
open at that explicit boundary; publication and receiving are separate.

## Scalar completion takes data, not proof — 2026-10-06

The next caller review found a misplaced prerequisite: prepared R completion
required a positive verifier execution and copied its receipt into the solver
request and lossless return. The native solver uses only complete N/F. This
coupled mathematical tool selection to an old proof protocol before any new
record could replace that protocol. The selected unit removes that prerequisite
through its actual consumers, rather than synthesizing old receipts for the
independent verifier. It was chosen over another optional category case or
solver optimization because it removes a concrete reconstruction dependency.

Implemented boundary:

- `prepare_scalar_braiding` and `propose_scalar_braiding` take the original
  N/F reference and bytes, like N-to-F preparation. Completeness, strict-unit
  coordinates and byte binding remain checked; the input is not asserted valid.
  A complete false associator can be studied, but gains no positive proof.
- Ordinary R returns retain one mathematical input, all returned occurrences
  and original outputs, without a verifier receipt. Ordinary archive reads no
  longer import the old proof/coverage owners. Finite-family witness processing
  retains its own, still separate coverage dependency.
- Archived attempts retain their original F occurrence and positive proof in
  the attempt record. Dependent verification and selected-identity intake still
  validate that proof. The bounded reader uses the same one-input request.
- C8 receives positive F evidence separately in `domain_evidence_by_id`; every
  returned member, parent binding, witness and denominator is still required.
  Nonempty coverage, empty-locus replay and subsequent quotient reads share
  this boundary. A complete return or an empty return proves neither claim.

A further executable probe found that C8 refused a newline-terminated original
N/F despite both its NF and NFR checks being PROVED. The domain reader now uses
ordinary exact JSON, while retaining the original byte reference. Mathematical
witness encoding and its original bindings are unchanged. The R coverage
control now carries noncanonical source JSON through actual replay and cold
quotient reading; removal of the separate F proof is an explicit negative
control. The old standalone child executor also retains a canonical-input
precondition; the independent complete-data entry has no such precondition.
That superseded executor remains part of the pending caller/product cutover,
not a second public path to extend with compatibility exceptions.

Qualification uses the existing frozen source and environment with only changed
files copied. The temporary source tree shares unchanged source/data by hard
links; no new category DB or environment is created. A first staging attempt
used a directory symlink for L0 evidence and correctly failed the existing
in-root evidence check; in-root hard links fixed staging without changing that
reader or any original data. One serial tmux computation and one passive watcher
own the native suites. Disposable scientific outputs are test-local.

Validation completed:

- 14 completion/native/bounded controls passed in 83.700 seconds, plus four
  open-method controls in 3.583 seconds: 18 distinct unit tests, not a sum of
  overlapping reruns. The native completion control retains and reads four
  fully verified N/F/R products without the old proof/research owners.
- Real ordinary/full-domain F/R archives, complete causal attempts, dependent
  verification and persistent-worker loss/progress controls passed.
- C2 full-atlas coverage, Fibonacci main-slice coverage and Vec(S3) empty-R
  witness replay passed through their actual coverage/quotient consumers,
  including incomplete, altered, missing-parent and false-witness refusals.
- After the final source-JSON correction, the F/R coverage and cold quotient
  suite passed again with a newline-terminated original NF parent. Missing
  separate NF proof still fails. Native identity intake then passed three
  occurrences over two original archives, rejecting a foreign F attempt even
  when its mathematical data and proof bytes equal the original.
- Lifecycle, ledger, diff and privacy checks passed. The initial failed L0
  staging check above was not a scientific failure or a waived test.

The shared local work directory
`autoTQFT-data/work/theory-scalar-domain-20261006-4iBQKJ` retains the scoped
source and qualification logs. `run2.log` records the complete coupled suites;
`run3.log` records the final source-JSON/coverage and original-occurrence
identity checks. Both completed with exit zero; the one passive watcher was
closed. Test scientific outputs were temporary and cleaned by their owners.
No receiver depends on this staging directory. Theory removes the retained
staging once the changed source is durably recoverable; no new environment,
category DB or permanent checkout is introduced.

These are scripted behavior controls, not a live model study, new mathematics,
full R4 enumeration or a whole-release gate. This completes the selected
data-versus-proof separation, not the broader migration below. Nothing was
committed or published by this unit.

The broader migration is **not closed**: archived attempt verification still
uses `local_batch`/`closed_object`; C8 and quotient premises still consume their
old object proof protocol. Replace that coupled execution/product responsibility
with original category records, retain useful process reuse and occurrence/count
semantics, and retire the old path without a receipt facade. The current change
does not make this optional search workflow compulsory for other research.
P1-A/P1-R, final-head qualification, independent receiving and publication remain
open. Original completed data are not rewritten or silently resumed under the
new request shape; old experiment protocols remain at their producing source.

## Independent records through scalar consumers — 2026-10-06

**Scope.** This is the coupled optional-tool cutover selected after
“Scalar completion takes data, not proof”. It does not add a research route,
category family, scientific result or mandatory agent workflow. Complete-data
verification remains independent of construction, search and coverage.

**Changed responsibility chain.**

- Archived scalar verification and bounded cohorts call
  `CategoryVerificationSession` directly. An attempt summary retains each
  original `CategoryRecord` with its original proposal reference. The child
  contains the complete positive NF proof; the attempt separately binds its
  original producing occurrence. No old object receipt is manufactured.
- F/R coverage consumes a complete positive record per counted point, original
  domain bytes, and its own count/chart/empty-locus witnesses. Missing, duplicate,
  wrong-scope, nonpositive or detached-parent records do not fill its denominator.
  The generic receipt envelope no longer requires object premises to themselves
  be receipts; actual C8 owners still check every mathematical premise.
- The joint F/R quotient consumes exactly C8's positive pair union. Terminal
  accounting takes explicit original NF members and exactly one positive or
  proved-empty terminal per member, not a second supplied-family manifest.
  Quotient readback also matches the actual kernel claim, not merely its
  positive status. No ambient F coverage or classification follows from this
  supplied-member accounting.
- Cold reads do not run algebra, consult current producing source or reconstruct
  proofs. Conservative unfinished-ring reuse uses the independent executor's
  actual source closure, then freshly verifies the complete retained return.
  That reuse comparison is never a completed-DB read condition.

**Local qualification complete for this unit.**

- 54 independent core/batch/CLI/completion boundary tests, eight bounded
  accounting/resume and fresh-import controls, and three report/revision/reuse
  controls pass. Report-only findings and untrusted method revision/reuse do
  not require a category carrier or inherited research route.
- Actual native ordinary/full-domain archives, persistent request-causal F/R
  proposals and source-blind Vec(C2) completion pass. Reads retain every original
  proposal and do not launch algebra. Worker loss stays nonterminal, including
  when operational logging is unavailable.
- Exact F/R coverage and separate quotient controls pass, including the complete
  C2 atlas, Fibonacci main slice plus zero strata, and Vec(S3) empty R locus.
  Both empty-query protocols and malformed/missing/wrong-parent/count/quotient
  evidence controls pass.
- Actual rank-one completed-ring re-verification reuses the complete archive
  without another proposer dispatch; original-result readback launches no
  algebra. Three identity occurrences over two archives remain separately
  accounted, and an equal-data parent from another attempt is refused.
- The native batch test passes on matrix C2 and genuine-multiplicity Rep(A4):
  complete NF, dependent R and one-pass NFR; wrong F/R remain disproved.
  Instrumented execution confirms one native worker, N-domain reuse only in the
  selected batch, and all required F/R checks. This is capability and reuse
  qualification, not a new category or comparative speedup result.
- Shared contract checks, lifecycle inventory, 82 registered scientific
  references, privacy self-test/affected-document scan and whitespace checks pass.

The first ordinary attempt script passed in `run2.log`; coverage/C2/Fibonacci
passed in `run4.log` before the malformed-empty-input failure described below.
After its correction, `run5.log` completes the empty, persistent, archive,
completed-ring/occurrence and genuine-multiplicity controls with
`ALL_SCALAR_RECORD_CONSUMERS_PASS`, exit 0. The nonempty mathematics was not
changed by that correction. These selected qualifications are not a full
release-gate run.

The initial runs exposed obsolete test assumptions (nonserializable proof
handles and the retired persistent verifier), plus the generic receipt
envelope's obsolete requirement for old object-parent receipts. The latter is
removed at that owner, without adding a CategoryRecord-to-receipt adapter.
An older direct-request control also still supplied the retired second proof
input; it now checks the data-only arity and all existing adverse mutations.
The empty-locus chain also caught a pre-validation field lookup that leaked
`KeyError` for malformed candidates. The shared domain validation now derives
the parent reference only after validating the candidate; executor and recorded
quotient readers use that same owner, with no extra parent-reference argument.
Both empty-query protocols refuse malformed candidates before algebra.
Nonempty coverage and quotient readers already validate before field access.

**Retention and boundary.** One small changed-source staging tree reuses
unchanged files and the existing exact environment; independent outputs and logs
are under `autoTQFT-data/work/theory-record-consumers-20261006-EdpMZF`.
No new checkout, DB, environment or credential copy is created. Ordinary test
inputs/results clean themselves up; the changed-source staging remains only
until its uncommitted source is durably recoverable. The owned compute session
has ended and its one passive watcher is closed; no worker remains from this
unit. Earlier failed runs remain explicit diagnostics, not passing runs.
No other session's task is stopped.

Old experimental attempt/family wrappers remain replayable at their producing
revision; no completed database is modified or silently converted. The remaining
old executor and necessary original-reader responsibilities still require
capability/consumer reconciliation before retirement. This batch is not that
retirement, whole P1-A/P1-R closeout, live-model research, final release
qualification, independent downstream acceptance or authorized publication.

## Scientific controls on independent verification — 2026-10-06

**Scope and retirement.** This is progress within the remaining execution
retirement, not a new research route or whole P1-R completion. The optional
`verify_one_proposal` dispatcher is removed: no production caller remains,
and the current scalar attempt already owns producing-occurrence binding.
A complete verifier does not need a registry of producer routes. Its exclusive
old-dispatch tests are removed; current attempt, parent/occurrence and batch
controls remain. No CategoryRecord-to-receipt adapter replaces it.

**Scientific obligations retained.** Tests of complete scalar identities,
native/Python field agreement, gauge and conjugate data, NOCAT proposal
contracts, Ising completion, A1-even restriction, TY and quantum-group
constructions now call the independent verifier. Tests requiring a durable
product use the original category record; purely mathematical checks do not
package a receipt. Matrix tests retain their independent Julia controls,
including all 123 selected coordinate mutations, complex splitting bases,
graded splitting, genuine multiplicity, tensor reduction and generic fallback.
False F/R, missing coordinates, bad coefficient fields and unavailable runtimes
retain distinct outcomes. Optional physical interpretation does not replace
complete coherence.

The near-group controls likewise use complete records for construction,
source-theorem checking, comparison, generated-method use and read-only
receiving. The reference calculation's old artifact is projected to its five
mathematical source fields at the test caller. Supplying the whole historical
artifact to the new mathematical operation failed the first migration run;
that failure did not justify teaching the core another archive protocol.
Original-format proof readers remain separately necessary for completed data.

Current construction-context, explicit-unit and physical-witness receiving
controls also use the new product. Three current Worker matrix controls now
start from that record too: optional braiding diagnostics, actual full-subcategory
proposal/verification, and complete tensor-product proposal/verification.
They keep full NF/NFR, original bytes and missing/damaged-proof refusals.
Across these controls, optional context and identity remain separate from
complete proof; malformed records cannot fall back to an unrelated old summary.
`run10` passes all six selected Worker controls in 321.155 seconds, including
these three complete paths and failed-retry/optional-identity/writer controls.
Its script exits 0; the owned computation and passive watcher are closed.
This changes test wiring, not lattice or numerical policy.

**Qualification and explicit limits.** The independent core/batch/CLI and bounded
accounting suites pass 56 tests; source-coordinate unit controls pass 14;
the selected construction-context/physical-input consumers pass 19. The
complete native matrix, coefficient, splitting, graded and tensor controls
pass in `run6.log`. The same script then fails at the old-artifact/new-witness
join, so `run6` is not an overall passing run. After correcting that test
boundary and remaining old-reader calls, `run7` completes the entire near-group
sequence, including generated methods, false-source feedback, unchanged R
obligations and the V4+4 public consumer (29 N rows, 698 F coordinates). It then
passes the eight complete F-identity cases before exposing one stale mock of
the retired verifier name. That guard now intercepts the current verifier and
actual pentagon predicate, not an unused old wrapper. `run8` then passes the
eight NF cases, occurrence-preserving batch, eight phase cases and twelve
rational gauge cases before entering the forced generic D(S3) HNF identity
comparison. This repeats a previously recorded long diagnostic; the owned
probe was terminated and the script exits 1, not PASS. No mathematical
disagreement was observed. The ordinary D(S3) verification/default identity
had already returned, but this run does not qualify native identity agreement.
The unchanged expensive comparison is now an explicit test-only
`--native-double-identity` selection, not a default prerequisite for the
migrated verifier. Full input coordinates, default D(S3) identity/gauge
checks and native category-verifier controls are not removed.
`run9` completes the remaining scalar sequence: D(S3) default identities,
the selected degree-eight-field positive/gauge/conjugate and false-coordinate
checks, original Fibonacci/Ising/semion/toric-code gauges, sparse/explicit-zero
N at NF/NFR scopes, and ordered/mixed/native batch transport with no repeated
occurrence removed. Native category verification remains checked for the
D(S3) orbit; its forced native identity comparison remains unqualified.
The same run then passes the complete NOCAT producer/empty-candidate accounting,
two equal four-table Ising emissions with ordinary and independent checks,
the complete R4_005 A1-even N/F/R construction and independent C6, A1 levels
1–4 with all 33 original files unchanged, fixed metaplectic public retention,
and TY's full finite parameter/gauge/adverse controls. This is not an R4 census
or a new-category claim. Its final 20 explicit-unit/construction/physical-input
consumer tests pass in 44.954 seconds. `run9` exits 0 with
`AFFECTED_SCIENTIFIC_CONSUMERS_PASS native_double_identity_comparison=not_run`.
The scalar qualification is the documented complete selected sequence across
`run8` and `run9`, not a claim that the interrupted full script passed.
None of the failed or terminated runs is reported as an overall pass.

The remaining local Python batch and solver/verifier contract controls,
14-module syntax/global-name review, lifecycle inventory and mutation controls,
82 registered scientific references and their controls, privacy self-tests and
affected-text scans, and whitespace checks also pass. These are scoped
development results, not the full release suite.

**Remaining retirement frontier.** Old original-proof readers are still used
by `evidence/category`, `evidence/finite_symmetry` and
`identity/presentation_pair`. Remaining pair/compact-archive and original-source
reader tests still generate some old products through the old fresh executor.
Separate current scientific/consumer checks from actual original-format
read obligations before retiring that producer and its exclusive worker
tests. Preserve a bounded representative original proof where that reader
really remains required; do not rebuild an old runtime producer or retain
every historical test merely for compatibility. This batch does not claim
the entire old fresh executor has been deleted.

Qualification reuses the existing
`autoTQFT-data/work/theory-record-consumers-20261006-EdpMZF` source staging and
installed environment, with independent run logs and temporary scientific
outputs. No production DB is changed; no new checkout or environment is
created. Two independent test computations reused this immutable source with
one passive terminal watcher each after checking aggregate headroom.
The changed Worker test alone was frozen separately; no second source tree was
needed. Both computations have ended and both passive watchers are closed;
no worker from this unit remains. Ordinary temporary inputs and products are
cleaned by their tests. The staging owner remains theory until the uncommitted
source is durably recoverable. No independent receiving, live-model experiment, full
release gate, commit or publication is claimed.

## Current consumers separated from original archives — 2026-10-06

**Decision and scope.** Continue the finite execution-retirement unit rather
than start another family, HNF optimization or host design. Its whole-path
value is to make current scientific and receiving qualifications actually test
the maintained verifier/product. Original archive reads remain a separate
obligation; neither deleting them nor using them as the default fresh test
producer is justified. This batch changes test wiring and current guidance,
not production predicates, numerical implementation or stored DBs.

Complete supplied scalar/matrix input and subcategory tests now call the
structured CLI and read its original CategoryRecord. NF/NFR task attachments
contain the complete record and exact input, not a reminted old receipt or
invented source parameter. Constructor dispatch stays unavailable for complete
supplied data. Separate scalar identity reads the proved input without repeating
verification. Original proposal files remain unchanged; proposal origin belongs
to its research caller, not to a fabricated provenance field on a direct proof.

The pointed quadratic and TY(E3) actual-product controls also use this path.
They retain complete exact counts, formula/native negative controls and
separate identity/orbit comparisons. The identity result is a mathematical
object, not an old result-ID string; summaries print the record reference and
scoped result instead of duplicating a potentially large canonical identity.
The finite comparison itself still uses the complete identity object.

The broader public consumer suite now constructs five actual current products:
strict pointed V4, two distinct quadratic V4 inputs, Z2×Z4 and braided TY(V4).
It checks complete data, nontrivial F/algebraic R, checked group coordinates,
conditional physical interpretation, task/Worker reads, proposal receiving,
optional identity failure, original-byte references and no second verification.
The old duplicate complete-proof directory and unused proposal-envelope setup
are removed. Missing optional construction information remains supported;
changed proof content or a wrong construction-subject binding is rejected.
JSON whitespace is not a new mathematical error. Existing original-format
selection/no-fallback, retired-layout refusal and recorded provenance/address
checks live in explicit original-reader test classes. Their original producer
has not yet been retired.

**Qualification.** The first assembled run, `run11`, fails at six assertions:
two leftover field/file assumptions, one test rebuilding a parameter inside
its own forbidden-validator context, and three assertions treating whitespace
or missing optional context as corruption. The migrated production chain did
not require changing to satisfy those old-format assumptions. These failures
were corrected in the tests, with real altered-evidence/binding controls kept.

`run12` exits 0:

- 76 focused tests pass in 39.208 seconds, with the native genuine-multiplicity
  CLI/complete-product control explicitly enabled; no skip in this run.
- The existing 37-input pointed native comparison passes all 34 positive and
  three false-R cases. Formula, finite parameter/action and exact-byte controls
  retain their scope.
- The two Z2×Z4 parameter representatives have equal separately computed
  braided identities; each actual current product retains 64 N, 343 F and
  49 R coordinates. The Z3×Z3 current product retains 81/512/64.
- TY(E3) passes its 896-point parameter denominator, 16 GL(3,2) orbits,
  complete 88/722/71 data, exact coefficient controls, actual verification,
  separate identity and read-only retention checks.

The final removal of unused consumer proposal fixtures and the bounded identity
summary are checked in `run13`: all 29 current public-consumer tests pass in
3.134 seconds, and both Z2×Z4 representatives plus Z3×Z3 pass through the actual
current writer/read/identity path again. This run also exits 0. The preceding
three small migration smoke tests pass; they are not additional independent
scientific assurance. No failed run is counted as a pass.

**Remaining finite frontier.** Current production callers do not invoke
`execute_closed_presentation` or `execute_primary_batch`; the remaining
definitions call each other and test fixtures still use them. Required
original-proof readers remain in category evidence and recorded pair evidence.
Before retiring those fresh producers:

1. Reconcile the old pair/selected-partition tests with current direct comparison,
   exact certificate replay, real method/Worker partition tests and the existing
   native coefficient-route metadata regression. A deleted old protocol must
   not silently delete its mathematical counterexample or assurance.
2. Keep bounded representative original proof-read checks, including near-group
   source binding and complete dependent-parent evidence. Do not convert a new
   record into an old receipt or retain an old fresh executor simply to supply
   test fixtures.
3. Retire the old fresh executor/batch and exclusive process/protocol tests once
   those obligations have qualified replacements. Current lifecycle labels and
   source reachability alone do not establish that endpoint.

The end condition remains one fresh verification path with necessary scientific,
original-evidence and actual-consumer checks passing. This is not whole P1-A,
P1-R, release qualification or independent downstream receiving.

**Execution and retention.** Runs reuse
`autoTQFT-data/work/theory-record-consumers-20261006-EdpMZF` and the installed
environment. Only changed test inputs were refreshed between completed runs;
the few initial test files preserve the preceding batch\'s qualification source.
The two superseded intermediate test-source copies are removed after successful
final qualification; their run logs remain. No additional checkout, environment
or DB copy is created. Each computation
uses tmux and one passive visible watcher. All three computations and their
watchers have ended; test temporary products self-clean. The selected source
and logs remain with theory until the uncommitted source is durably recoverable.
No commit, push, merge or new agent campaign was performed.

## Conditional matrix comparison without the old pair executor — 2026-10-06

**Decision and scope.** Close the next finite execution-retirement unit rather
than start another constructor family or HNF optimization. The useful boundary
is exact conditional comparison, separately checked complete category products,
and recorded evidence—not an additional receipt-family execution pipeline.

Fresh matrix comparison now has only its existing direct path:
`compare_inputs` takes exact inputs, an explicit NF/NFR scope and an optional
full witness; `category_compare.jl` decides and replays the serialized
mathematical certificate in one native lifetime. The consumer joins already
checked category products with `comparison_record`; original reads run no
algebra. This operation is optional research mathematics, not category
verification, global identity, novelty or a required search stage.

The old Python pair producer, replay-receipt assembly and receipt-specific
partition entry are removed. The matching native process driver and native
parent-receipt parser/dispatcher are also removed, not copied into the new
owner. The supplied-family builder/schema had no production consumer after
these cutovers; it and its exclusive structural tests are removed. Two remaining
old object/batch tests lose only their now-unused family-wrapper assertions.
Their actual proof and mathematical controls remain for the next retirement
unit. Original pair/result/replay readers still resolve their complete original
positive parents, including dependent NFR evidence; they do not translate a
CategoryRecord into an old receipt.

**Scientific obligations retained.**

| Obligation | Qualification path |
| --- | --- |
| Full matrix gauge equations and all-map unit-ideal exclusion | Unchanged mathematical functions; complete current A4 parents; native full-verification differential |
| Supplied witnesses, arbitrary label/basis directions and unit channels | Native positive and oversized/missing/singular/unit/wrong-map/wrong-F/R controls; no fallback enumeration or field solve |
| Self-braiding obstruction versus fusion equivalence | Complete C2 NFR parents, trace replay and full-gauge/trace-collision controls |
| Relative coefficient arithmetic and operational failure | Direct optional mathematical constructor, complete serialized replay and existing metadata-versus-mathematics regressions |
| Finite selected scope, contradictions and original parent admission | Existing graph owner with all 729 four-subject edge assignments; actual method/Worker consumers |
| Original evidence | Six captured original producer pairs, 47 unique artifacts, 90 semantic adverse joins; no algebra/current-source lookup or modified original bytes |

A source comparison confirms that, after excluding the retired protocol
blocks/export, the retained `MatrixEquivalence.jl` mathematical code—including
`compare_inputs`—is unchanged. No independent exact algorithm or coordinate
predicate is removed to reduce source size.

**Whole-path corrections.** Three stale Worker guards intercepted the unused
old pair function; they now forbid and assert absence of the actual
`compare_inputs` call. A malformed native check can no longer inject an extra
field or invalid runtime into an otherwise retained unresolved record. Changed
staged inputs, including a supplied witness, yield a nonresult rather than
misattributed evidence. These checks use the existing input bytes, not new hashes
or source-version locks.

The old supplied-witness negative controls also exposed a real successor gap:
a witness-only replay could coexist with a result claiming an exhaustive
based-ring map count. The new regression fails before correction. The shared
comparison check now preserves that mathematical scope, for both fresh return
and recorded reads. Supplied-witness adverse controls increase from 13 to 17;
ordinary native witness/trace results still do not require map enumeration.

**Qualification and limits.** Work reuses the existing frozen source/environment
in `WORK/theory-record-consumers-20261006-EdpMZF`; it creates no extra checkout
or environment.

- `run14` completes the two existing original pair/partition qualifications and
  captures their actual original bytes, not synthesized positive receipt labels.
- `run15` fails at the test's NF input selection: the A4 fixture includes R.
  The test now explicitly projects to empty R, without changing that fixture or
  loosening verifier acceptance.
- `run16` passes five current comparison tests in 111.562 seconds, the six
  original pairs/90 adverse joins, and both actual Worker comparison/partition
  and proof/negative-feedback controls in 613.424 seconds. Its superseded native
  tail is intentionally interrupted during the final protocol retirement; this
  run is not an overall pass.
- Final fixed-source `run17` exits 0 with
  `FINAL_PAIR_EXECUTOR_RETIREMENT_PASS`. Five direct NF/NFR and failure-boundary
  tests pass in 108.471 seconds; six original pairs/90 adverse joins, six graph
  and refused-call tests, and the original receipt-contract script pass.
  The actual Worker NF comparison/witness/history/partition arm passes.
  Native conditional differential/witness controls pass 196 assertions;
  serialized-certificate and operational-failure controls pass another 109.
  The final run does not repeat the whole Worker suite: the earlier two-profile
  and proof/feedback results retain their `run16` source scope.
- All eight changed source/test files match the final qualified frozen source.
  Lifecycle, scientific-reference (82 dependencies), affected privacy and
  whitespace checks pass. Owned computation and passive watcher have ended.

**Retention and next unit.** Reuse the single 16 MiB frozen source and installed
environment. The six original pairs share one 1.7 MiB artifact collection;
724 KiB of prior changed source preserves its producing revision without
another checkout. These original-reader inputs, logs and source supplements
remain under the same work root until their actual source is recoverable and
the remaining original-reader retirement obligations are reconciled. Test
category/method staging is temporary; no new completed DB or permanent test
producer is introduced.

The finite next unit is original near-group/dependent/compact proof-reader
reconciliation followed by old object/batch fresh-executor retirement. Its end
condition is that actual new work has one verifier/execution path, required
original reads and independent/scientific controls still pass, and no adapter
or old fixture factory is kept solely to preserve old tests. A unique uncovered
mathematical obligation is a reason to reconsider retirement, not to erase it.
This closes the duplicate pair unit; it does not select another HNF experiment
or constructor family.

This is focused reconstruction qualification, not a full release gate, live
model research, a new-category claim or independent downstream receiving.
The necessary public-operation instructions and source inventory are updated.
The full remaining object/batch fresh-executor retirement, capability
reconciliation, whole P1-A/P1-R and release/receiving obligations remain open.
No completed DB, numerical implementation, other-owner source, commit or remote
publication is changed.


## Original-proof readers without fresh object executors — 2026-10-06

**Scope and decision.** Complete the already selected predecessor retirement,
not another mathematical family, discovery campaign or framework reset. Fresh
verification uses the independent mathematical operation and category record;
original evidence stays readable without current construction or algebra.
This is a theory-owned implementation unit, not whole P1-A/P1-R or M3 closure.

**Changed responsibilities.** Remove the old `local_batch` executor, dedicated
native receipt/batch dispatcher, fresh object execution/source-snapshot methods
and unused primary/dependent receipt builders. Keep the shared exact
mathematics, current process reuse and independently scoped coverage/quotient
claims. `closed_object` is now only an original-proof reader. Seventeen retained
reader functions are AST-identical; the remaining helper only loses an unused
argument. Original trace, source, subject, auxiliary-input and parent joins
remain checked.

The old compact-archive test factory is replaced with three authentic small
archives written by the predecessor before retirement. The approximately
64 KiB fixture contains their original bytes, not new records converted into
old receipts. The separately retained original corpus contains eight actual
Python/native primary and dependent proofs, positive and negative, plus a
near-group source-theorem proof. Its 35 shared artifacts remain external;
no full source checkout or environment is added to the repository.

Current semantic and family tests now call the independent operation/product.
They retain wrong F/R, exact-field selection, complete native coordinates,
independent C6, no-descriptor completion, full NF-parent-plus-R evidence,
cold reads and actual inventory/comparison/task/Worker consumers. Original
reader tests remain separate; adversarial reminting tests do not supply positive
mathematical authority. Ordinary G0/G1 now selects the current core/batch/CLI
controls and the original trace-contract controls instead of depending on an
obsolete archive producer for its verification coverage.

**Qualification record.** The existing source/environment under
`WORK/theory-record-consumers-20261006-EdpMZF` is reused. Each selected run has
separate logs and a terminal exit file; the frozen source is not edited while
consumed.

- `run18` and `run19` stop at capture-script mistakes (method argument and NF
  summary expectation); they are not successful captures. Corrected `run20`
  exits 0 and captures eight actual proofs and three compact archives.
- `run21` passes the original eight proofs, six original pairs/90 adverse
  joins, ten archive/consumer tests, and the matrix/C6/nameless-completion
  controls. Its parent-consumer test uses a nonexistent view field and fails;
  the run is not an overall pass. Correcting that test also separates its task
  outputs from the registered product pool and targets missing embedded parent
  evidence rather than deleting the whole product marker. Production consumers
  receive no compatibility field, fallback or relaxed admission.
- `run22` exits 0 with `FINAL_OBJECT_EXECUTOR_RETIREMENT_PASS`. The eight
  original proofs, 43,008 complete trace-contract combinations and six original
  pairs/90 adverse joins pass. Twelve compact-archive/consumer tests pass in
  1.297 seconds; seven scientific/parent-product tests in 32.943 seconds; 56
  core/batch/CLI/native tests in 222.062 seconds; three native source-theorem
  tests in 199.968 seconds; six complete matrix-witness tests in 319.695 seconds;
  and four open-method research tests in 5.381 seconds. These 88 unit tests are
  supplemented by actual Python family/adverse controls and the raw matrix CLI.
  Method revision, findings without a carrier category, untrusted helper reuse
  and typed nonresults are covered; this is not a new live-model experiment.
- The complete D(A4) rank-14/max-2 control retains all 497 N, 62,317 F and 539 R
  entries. On the same supplied data, generic verification/record generation
  takes 58.588 seconds and the qualified splitting route 23.365 seconds;
  construction takes 6.145 seconds separately. This requalifies an existing
  mathematical reduction, not a new optimization or universal speedup. Wrong
  F/R, failed witness premises, coefficient coordinates and complete original
  parent reuse retain their adverse controls. Near-group checks include both
  cyclic and noncyclic complete source-bound F data and cold original reads.
- After the running source is released, `run23` qualifies the final removal
  of unused primary/dependent receipt builders. It exits 0 with
  `FINAL_ORIGINAL_READER_RETIREMENT_PASS`: the original object/pair controls,
  12 archive/consumer tests in 1.199 seconds and the full shared receipt-contract
  script pass. The 17 remaining shared receipt definitions are AST-identical;
  independent coverage/quotient writers are not removed or reimplemented.
- All 11 changed source/test/fixture files match the final qualified source;
  the three retired files are absent from both trees. The compact fixture is
  byte-identical to its captured original, and original object/pair artifacts
  remain unchanged. Lifecycle, scientific-reference, affected privacy and
  whitespace checks pass. Owned computations and passive watchers have ended.

**Preservation and remaining work.** No completed DB, original scientific
artifact, shared mathematical predicate or numerical-owner implementation is
modified. Preserve the original corpus and the small predecessor-source
supplement until the actual uncommitted producing source is recoverable; do
not keep the old executors active solely to regenerate these tests. The single
reused source/environment, small original corpora, producing-source supplement
and run logs retain that recovery boundary; ordinary category/method staging
is temporary. This unit is locally complete. Ordinary G0/G1 in its entirety,
whole P1-A/P1-R, final release qualification, independent receiving and
publication are not claimed; no commit or remote action is performed here.
The next unit is advertised-capability and actual-consumer reconciliation against
the finite release scope, followed by required qualification/independent receiving.
Further HNF optimization or family expansion requires a concrete missing
framework capability; neither is the default successor to this retirement.

## Intake and research-product lifetime corrections — 2026-10-06

**Received findings.** The full-chain deep-audit follow-up after the optional-tool
cutover independently identifies inconsistent null/finite-parameter intake,
selected method/report dependence on the producer ledger, and three complete
category reads for one selected input. Owner rechecks reproduce all three on
current source. These are concrete existing-release defects, not grounds for
another reconstruction reset, mandatory research algorithm or generic product
service. The preceding object/batch retirement has separate local qualification;
the earlier independent audit explicitly did not qualify its moving tail.

**Implementation.** `category_contract.split_input` owns only complete-input
shape and optional witness selection. Parameter resolution, structured CLI,
Worker intake and method outputs share it. Omitted/null known witnesses mean
absent; malformed non-null values, unknown wrapper fields and inexact F/R
remain invalid. Ordinary finite research parameters and optional descriptive
construction metadata are not proof coefficients. Coordinate completeness,
coherence and typed outcomes stay with their existing mathematical owners.

Methods retain a small `METHOD.json` version/attribution/withdrawal index beside
their existing source, helpers and statement. Findings retain `FINDING.json`
selected input/context beside the original `report.json`, without duplicating
report bytes. Prior-root listing, selected reading and source reuse no longer
require its `worker/ledger.json`. Available history still supplies complete
counts; missing/unreadable history supplies unknown totals, not a zero count.
Explicit withdrawal still stops already-copied execution. Current grants,
root authorization and fresh verification of every new category remain.
Atomic metadata publication and failure controls prevent partial versions,
phantom reuse and failed report ingestion from becoming reusable findings.

Current category retention adds a dispensable `CATEGORY.json.id` lookup hint
using the existing original-product address. Selected reads try matching hints
first, then fall back to originals for unresolved selections. Each selected
proof is still fully checked; missing/stale hints, damage, subsequent repair
and falsely matching hints cannot supply another proof. Full inventory and
direct cold reads require no hint. No new scientific digest, validity cache,
database, source lock or version compatibility service is introduced.

**Qualification.** The existing source/environment under
`WORK/theory-record-consumers-20261006-EdpMZF` is reused with separate run logs
and one passive watcher; a running snapshot is not edited.

- `run24` completes 185 Worker/presented/method tests in 1,385.019 seconds,
  but is not an overall pass: two tests fail in seven subcases. The snapshot
  lacks the finite-symmetry skill document, and one directory assertion does
  not yet allow the dispensable lookup hint. The other tests pass, with one
  optional native-CLI test skipped. Required source is added to the same
  released snapshot; the directory control now also checks the hint equals
  the original product's address. The analogous raw-CLI assertion is updated.
- `run25` passes 16 final method-context/history controls in 3.346 seconds,
  including moving only a selected method/finding to another authorized root,
  absent/malformed history, original input context, withdrawal and publication
  failures. This measured short test needs no additional snapshot.
- `run26` runs 76 tests in 235.772 seconds and fails one existing control:
  hint retention recomputes the immutable record address. The no-rehash/no-reparse
  control is retained and strengthened, not relaxed. Record creation/read now
  materializes its address once and returns copies on reference access;
  retention only writes already known bytes. This also consolidates duplicated
  record assembly. Serialized proof/reference meanings stay unchanged; no path
  cache, new digest contract or source lock is added. Seven focused
  record/CLI/selection controls pass in 3.656 seconds.
- Final `run27` exits 0 with `FINAL_AUDIT_INPUT_PRODUCT_QUALIFICATION_PASS`:
  77 tests pass in 242.830 seconds, with no skips. This includes the corrected
  controls, explicitly enabled native CLI, complete core/batch/CLI/native
  classes, selected original-category reading and the 16 method/history
  controls. Genuine multiplicity, complete NF/NFR, wrong F/R, original parent
  binding, typed operational failures and process/deadline boundaries pass.
  The eight actual original proofs, 43,008 complete trace combinations, six
  original pairs/90 adverse joins and shared proof-contract script also pass.
  Original artifact bytes remain unchanged; cold reads run no algebra.
- Final `run28` separately passes five intake tests in 6.110 seconds:
  actual structured CLI and Worker, confined method outputs and supplied
  Worker files share null/omission and finite ordinary-parameter meanings.
  Both NF/NFR, malformed non-null witnesses, unknown wrapper fields,
  nonfinite research numbers and inexact F/R are covered. These five tests
  are distinct from `run27`; final combined unit-test coverage is 82 tests,
  not the sum of all repeated/failed intermediate runs.
- Thirteen affected source/test files and two required skill documents match
  the final tested snapshot. The compact historical fixture is byte-identical
  to its captured original. Current evidence remains in the one reused
  source/environment and bounded original corpora; no extra checkout,
  environment or completed-data copy is created.
- Lifecycle, scientific-reference, ledger, affected privacy and whitespace
  checks pass. This unit's computation and passive watcher have ended.

**Receiving and preservation.** This unit changes selected research-product
storage, not complete category/proof semantics or numerical implementation.
For newly retained methods/findings, keep the selected version statement,
source/helpers and any required input/proof dependencies. Campaign retirement
still requires deciding which negative evidence/history is necessary. No old
run or DB is rewritten or deleted here. Needed older generated-method material
requires a scoped packaging conversion before using the new selected-product
reader; its producing revision remains available, not a permanent second live
reader. The receiving side should exercise its actual selected method/report
inputs and category selection, including the same negative boundaries.
This finite correction is locally qualified. The next work unit reconciles
advertised capabilities and actual consumers against the finite release scope;
it does not repeat executor retirement or extend the mathematical-family list.
No whole P1-A/P1-R completion, new LLM study, full release gate, independent
acceptance, commit or publication is claimed.

## Finite release capability and consumer reconciliation — 2026-10-06

**Decision.** Reconcile the eight existing M3 capabilities and five P1-R
conditions after the completed executor retirement and intake/product repairs.
This bounded review identifies no additional core mathematical tool required
by that scope. It does not prove absence of undiscovered defects. The next
unit is combined-source qualification and independent affected-consumer
receiving, not another family, HNF experiment, model study or framework reset.

| Existing M3 duty | Current implementation and scoped evidence | Remaining release duty |
| --- | --- | --- |
| Complete scalar/matrix NF and NFR | `verification.category`, `category_execution` and `category_record`; final `run27` covers complete/adverse/native/batch/CLI and dependent-parent paths. | Full current combined-source gate; retain declared arithmetic and witness domains, not arbitrary-input completion. |
| Structured and supplied/generated proposals | Direct mathematical constructors and method-neutral complete-input intake; actual Worker/CLI tests in `run27`/`run28`, complete D(A4) in `run22`, original affine input requalified below. | Independent receiving of the final caller/product changes; no new constructor list or discovery requirement. |
| Open method research | Existing confined methods, report-only work, failure/revision/reuse and selected method/finding products. Final lifetime/intake controls supplement the original generated-affine and actual R-completion studies in the [high-multiplicity receiving report](theory-high-multiplicity-receiving-2026-09-25.md). | Receive the changed selected-product lifetime boundary. Preserve original study limits; scripted controls are not a new live-model experiment. |
| Exact correctness and performance | Complete generic matrix predicates, qualified splitting/coefficient and near-group source reductions, independent mathematical controls and adverse witnesses retain their recorded scopes. `run22` measures complete D(A4); this unit adds the current full affine path, below. | Current ordinary gate and affected-source review, not a universal cost bound, duplicate verification of every candidate or additional local optimization. |
| Identity and separate research products | Direct conditional NF/NFR comparison, original-parent joins and finite partitions pass `run17`; original pair evidence and 90 adverse joins pass again in `run27`. Methods/findings survive producer-ledger retirement. | Receive the final boundaries; uncomputed identity remains usable but proves neither distinctness nor novelty. |
| Conditional modular/TQFT outputs | Existing `verification.tqft` mathematics and consumer adapter retain supplied-witness scope; current native/consumer tests below cover positive, degenerate, missing/invalid and operational cases. | Qualify affected consumers only. No new interpreter, witness discovery, S/T inversion or numerical implementation is added. |
| Actual downstream use | Public category reader, prepared task and actual Worker preserve full data, group/module/basis context and original evidence. Current rank-11 proof and 31 controls below complement the previously received F-R2 operations. | Full-chain independently receives the current product/caller deltas on its actual source. Prior F-R2 receiving is not restarted or mistaken for receiving this successor. |
| Maintainability and handoff | The actual-owner map traces direct math, retained execution, optional research/identity and products. Fresh legacy executors are retired; original readers and independent science remain. | Ordinary qualification, independent receiving, current instructions/storage closure and the explicit joint structural/scale decision; theory-only tests cannot close whole-repository P1-R. |

**Current-source consumer qualification.** The same released source snapshot
and environment under `WORK/theory-record-consumers-20261006-EdpMZF` are reused;
`prototype/autotqft`, native `src` and `category_verify.jl` match the working
theory source over `f741ec12c`. `run29` exits 0 with
`CURRENT_RELEASE_CONSUMERS_PASS`:

- Read the original generated affine rank-11/max-9 proof without a subprocess,
  then freshly execute the current complete N/F/R verifier on its exact
  supplied bytes: 131 N, 12,520 F and 190 R. No constructor, model, identity or
  missing-data solver runs. Full verification/record generation takes 22.391 s.
  The progress log closes all 1,341,331 pentagon checks, 1,641 associator blocks
  and 26,242 hexagon entries, including explicit strict-unit accounting.
- The public view, prepared task and actual Worker read all category/input/proof
  resources through 447 pages. Every byte agrees; no native process is allowed
  during receiving. Identity remains `not_computed`, physical interpretation
  `not_assessed`, and the complete category remains usable. Read/consumer time
  is 0.136 s; the complete probe is 22.91 s with reported peak RSS
  1,936,015,360 bytes and zero swaps. This one observation is qualification,
  not a controlled before/after performance claim.
- All 31 selected public-product, construction-context, representation,
  original-archive, explicit-unit and conditional-interpretation tests pass in
  133.385 s, with no skips. Actual native nonselfdual/multiplicity inputs,
  Unicode/zero encodings, wrong/missing witnesses, deadline cleanup,
  nonpredictions, changed proof/context and no-fallback controls remain.
  These are not an additional 31 independent mathematical algorithms or a
  rerun of the whole gate.
- All 28 original affine files remain unchanged. One fresh current proof is
  kept in `rank11-current/CATEGORY.json` with `consumer-check.json` and its
  actual embedded source; the task/Worker staging is removed. The original
  study is neither rewritten nor made dependent on today's code. The existing
  source/proof corpora stay available for receiving; no new checkout or
  environment is created. Owned computation and passive watcher have ended.

**P1-R disposition.** One mathematical owner, direct dataflow, distinct product
lifetimes and method/kernel extension points are supported by actual source
and positive/adverse/cold-reader controls, not only an import diagram. The
remaining acceptance is of this implemented result, not another reconstruction
proposal. Current local inventory is 467 executable sources /226,133 lines:
live-core 193 /78,589, claim-scoped 273 /147,427, historical 1 /117. Against the
unchanged joint 300 /120,000 constraint, the gap is 167 /106,133. This is the
theory worktree including tests, not a projection of three merged sessions or
permission to delete science. The joint decision follows agreed owner
implementation and receiving; it has not been waived or satisfied here.

**Finite receiving order.**

1. Theory qualifies the current combined source with ordinary G0/G1 and the
   complete theory regression selection, preserving explicitly enabled native
   and prior independent evidence at their own scopes. The old passing gate
   on `4e1d5ead5` does not qualify this source.
2. Full-chain reviews the fixed complete cutover and exercises its actual
   category/task/Worker and selected method/report consumers. Specifically
   check null/finite-parameter intake, original complete NF/NFR with unknown
   identity or unavailable interpretation, selection without unrelated proof
   reads, and authorized methods/findings after producer-ledger retirement.
   Preserve adverse evidence/withdrawal/grant checks. Any needed older selected
   method packaging gets one scoped conversion, not a permanent second reader
   or a rewrite of its historical scientific evidence.
3. After affected-owner receiving, reconcile instructions, remaining storage
   dependencies and the joint structural/scale result. Record theory delivery,
   consumer acceptance and M3 release separately. Publication needs separate
   authorization and actual-head independent review. Numerical reconstruction
   remains with its owner and user-notified readiness; no new numerical work
   is requested by this packet.

This concludes the finite capability/consumer reconciliation. No production
algorithm, DB, other-owner source, commit or remote state changes in this unit.
Lifecycle, scientific-reference (82 dependencies), task-ledger (4,182 events),
affected privacy (seven files) and whitespace checks pass. Active status,
execution order and architecture prose now distinguish the completed local
units from the remaining qualification/receiving duties; no new gate is added.

## Current combined-source gate — 2026-10-06

**Scope.** Run the existing ordinary G0/G1 gate with `--theory-regressions`
and explicitly enabled native CLI on current theory working source over
`f741ec12c`, not on the older passing source. The single reused snapshot under
`WORK/theory-record-consumers-20261006-EdpMZF/source` is filled out to the actual
source/fixtures/instructions, with isolated Git metadata sharing the original
Git objects and the already qualified runtime environment. Before launch, every
selected file matches its working-source bytes, tracked diffs and untracked
path sets agree, and lifecycle checks pass. Snapshot links to prior source
are replaced locally; their targets are not modified or deleted. The snapshot
is not edited during a run. One tmux computation and one passive watcher own
the sequential test run; no new model study, numerical campaign or gate is added.

**Initial failures and correction.** `run30` stops in 3.65 s at the privacy
self-test, before mathematical qualification. Synthetic repositories inherit
the caller's explicit privacy-frontier path and overwrite that cache, defeating
their cold/warm isolation. The self-test now clears that one override alongside
its existing Git-context isolation. All 20 controls pass with an externally
supplied sentinel frontier, which remains unchanged. The original scanner and
its acceptance rules are unchanged; it safely rebuilds an invalidated frontier.
The analogous caller-local Git variables already have an isolation boundary.

`run31` stops in 64.11 s after a complete cold privacy scan: one UTF-8 CJK
label in the native interpretation regression triggers the conversation-text
heuristic. The test uses the equivalent Unicode escape, retaining exactly
U+4E8C and bytes E4 BA 8C. No input label normalization/restriction, mathematical
predicate, assertion or scanner exception is introduced. Selected source
privacy and whitespace checks pass. Both failed logs remain; neither is a
passing gate or a mathematical failure.

**Extended regression result.** `run32` exits 1 after 1,944.96 s, with the
full 150 Worker/method tests passing in 1,380.278 s and all 49 independent
category core/batch/CLI tests passing. One of the subsequent 31 shared joins
fails before numerical execution: 553 reused source files still have hard
links, and the existing execution owner requires private regular source files.
The native scientific-kernel stage has not run; this is not a passing gate.

Only the reused snapshot's file isolation is corrected, preserving source bytes,
its source location and environment. No numerical code or acceptance rule is
changed. An early standalone retry (`run33`) repeats that same preparation
failure before materialization finishes and supplies no qualification.
After all retained source files have link count one, `run34` passes the failed
join in 5.995 s and the actual native Unicode proof/interpretation/readback
control in 41.904 s, with no skips. Supplied Unicode values and original proof
bytes remain intact. Before later documentation closeout, all 7,465 current
source items other than the three ongoing status/report/ledger records match
the captured files or symlink targets.

**Sender qualification completed — 2026-10-07.** `run35` exits 0 with
`DEVELOPMENT PUSH GATE PASS` and `CURRENT_ORDINARY_THEORY_GATE_PASS`:
721.09 s, reported maximum RSS 3,046,129,664 bytes and zero swaps. The existing
ordinary G0/G1 command passes, including all 49 core/batch/raw-input controls,
40 common Worker/method controls, all 31 shared consumer controls and
`development_push_scientific_kernel: ALL PASS`. No selected unit test is skipped;
the explicitly enabled native CLI and the separate Unicode control retain their
actual scopes.

Together with the complete 150-test Worker/method result in `run32`, on the
same executable bytes, this closes current combined-source sender qualification.
The common 40 tests are a subset of those 150, not additional distinct coverage.
The original-reader trace controls, general mathematical suites and qualified
original-proof/high-multiplicity corpora retain their recorded scopes; no new
live-model study, universal-completion claim or numerical-owner E2E is implied.
The earlier failed invocations remain failures, not relabelled passing runs.

Owned computation and the sole passive watcher have ended. Keep this one source
snapshot/environment, logs and existing proof corpora for independent receiving;
the uncommitted successor must remain recoverable. Temporary test/job outputs
self-clean; the disposable frontier sentinel is no longer needed. No extra
checkout, environment, DB copy or generic supervisor is added. Actual public
and selected-product receiving, final joint structural/scale disposition and
authorized publication remain separate responsibilities.

**Concrete receiving cutover.** Read-only inspection of full-chain source over
`005c3addb` still finds receipt-shaped category/task joins and old closed-object
research readers. Receive the complete responsibility together, not only the
new verifier file or record name:

- `evidence.category` and `category_record` provide complete checked products
  and original member bytes. `category_input` and `lattice_task` consume their
  explicit `retained_members`, not guessed historical receipt layouts.
- `programs.validate` joins original validation inputs/proofs; category handoff
  and optional identity/comparison use that join. Unknown identity and missing
  optional interpretation do not make a complete category unusable.
- The known-reference producer writes current records; operator/task/browser
  readers consume the shared view. Original archive reads remain read-only and
  cannot fall back to another format after a selected proof is damaged.
- Selected methods/findings carry their own retained context. Receive the
  corresponding selection/reuse/report callers together; do not reintroduce
  producer-ledger dependence or weaken grants, withdrawal and source checks.

The current source includes the required category-facing consumer changes and
their controls. The receiver reconciles these with its own concurrent changes,
then records its actual accepted source and consumer results. No other-owner
worktree, numerical implementation, development branch or remote state is changed here.

**Current-state reconciliation.** `STATUS.md` now replaces repeated intermediate
migration accounts with the implemented owner boundaries, scoped qualifications
and real remaining duties. Historical results remain in this report, not as
new current tasks. The local test-inclusive inventory is 467 sources /226,136
lines: live-core 193 /78,589, claim-scoped 273 /147,430 and historical 1 /117.
The three added lines are privacy-test isolation, not another scientific layer.
Existing continuity guidance now records the observed snapshot-layout pitfall:
respect the selected consumer's requirements without weakening its checks or
creating another checkout.
The unchanged 300 /120,000 joint constraint remains unresolved; this gate and
documentation contraction cannot waive it or establish whole P1-R completion.

Final source comparison finds zero differences in 7,462 files/symlink targets
outside the six coordination documents updated during closeout. Lifecycle,
scientific references (82 dependencies), task ledger (4,185 events), current
incremental privacy (7,790 items) and whitespace checks pass. The roadmap and
checkpoint now choose independent receiving next, instead of leaving completed
implementation/qualification as renewed TODOs. No commit, push or merge is made.

## Pre-handoff research-path adversarial audit — 2026-10-07

**Conclusion and scope.** This finite audit finds no new scientific-acceptance
defect or required replacement of the reconstructed mathematical core. It tests
actual research use, not only the previous gate: one external research agent
chooses and exercises direct tools, while a separate read-only audit traces both
contributed campaigns. Both use the required development model/effort. The owner
tests the actual DSH tools, Python Worker and headless entry. These are
operational/adversarial qualifications, not blind discovery, model advantage,
independent-kernel proof or whole-repository release acceptance.

**Source and evidence.** Reuse the qualified source under
`WORK/theory-record-consumers-20261006-EdpMZF/source` and its existing environment;
no new source checkout, environment or DB copy was created. New scripts, logs
and results are under `WORK/theory-adversarial-handoff-20261007-nVGwrz`.
The direct agent's `direct-agent/REPORT.txt`, `SUMMARY.json` and reproducers
record the exact requests, embedded executed sources, full denominators and
original-proof immutability. The host-tool probe uses the existing built bridge
and frozen Python checkout; the final headless control uses the already built
owner checkout over `f741ec12c`. HEAD alone does not identify these dirty-source
qualifications. No authentication was copied or published.

### Lessons from both contributed campaigns

The original first campaign at `537ee919` and second at `9d88e5d8` were read
alongside the [first review](theory-search-campaign-review-2026-09-22.md) and
[second intake](multiplicity-laws-receiving-2026-09-30.md). Historical reports
retain their original conclusions; current capability is checked separately.

| Observed historical obstruction | Present disposition and discriminating evidence |
| --- | --- |
| Matrix mathematics existed, but method intake admitted scalar data only. | The first review's five-base check establishes this was an actual agent-interface gap, not a missing matrix kernel. Current real DSH tool → confined Python method → Worker → exact verifier proves the supplied rank-11/max-9 NFR without completion or identity. |
| Failed/unqualified methods and report-only research could not be reused; diagnostic stdout was truncated. | Two actual JSON-RPC Workers execute failure, revision and a report exceeding 65,536 bytes; the complete report and selected source remain readable/reusable after this probe's producer ledger is moved aside. No carrier category or verification is created. |
| Changing the launch's rank setting invalidated intact earlier products. | New selected products are read without their producer or current algebra. Method declaration, current execution grant and original evidence are distinct; current grants still govern fresh execution. No current-code/rank lock is added. |
| Advertised grants, large outputs and selected input transport disagreed. | Actual describe reports the chosen grant. The hosted high-multiplicity method receives its full parent through input_files, not the small parameter channel. Null auxiliary inputs and an ordinary finite research parameter reach a complete positive proof. |
| Empty optionals prevented reading computed reports. | Actual installed DSH ToolRuntime → tools adapter → Worker accepts empty method_root/report_reference and an empty selected partition; feedback reports complete_verified_identity_unresolved. |
| Native witness-loader failures were opaque. | Existing real malformed-coordinate/revision controls remain qualified. This audit additionally distinguishes missing runtime, inexact coefficients and incomplete coordinates from genuine F/R counterexamples, and restores the same input after runtime recovery. |
| Request/model limits stranded expensive work and obscured completed attempts. | Scaled actual bridge test times out a request at 200 ms and a queued ledger read at 80 ms while the real confined batch continues. Its completed first report remains on disk; the second input ends as resource_stop and the later ledger contains both, with measured elapsed time. The existing startup requestTimeoutMs override remains necessary for a deliberately longer call. This is not durable theory execution or provider-recovery qualification. |
| Reports and research programs were committed, while original category/run products were recorded as machine-local. | The [location follow-through](multiplicity-laws-receiving-2026-09-30.md#material-availability-and-framework-follow-through--2026-10-07) confirms that the research sources are available, including the later wild-methods records. Original products for the second campaign's category claims have not been located; those claims remain unreceived. This does not block method study or framework receiving, and does not require rerunning the whole campaign. |

The first campaign's report-only/grant/host incidents include S15, S18, S23 and
S28; the second's empty-optional and coordinate-loader incidents include S01/S02.
Genuine failed ansatze are not infrastructure defects. Their useful lesson is
freedom to revise mathematical methods, not a compulsory construction pipeline,
universal solver or automatic adoption of campaign code.

### Actual execution and scientific boundaries

The external agent selects the original rank-11/max-9 affine representation
category, with 131 positive N rows, 12,520 F and 190 R coordinates. It removes
descriptive names, varies Unicode/JSON ordering and expands N to all 1,331 rows.
All nine direct requests use real mathematics; eight retain original records:

| Request | Result |
| --- | --- |
| Same complete input without the native environment, then restored | UNRESOLVED, then PROVED NFR |
| Correct dense/reordered input | All 1,341,331 pentagon predicates, 1,641 invertibility blocks and 26,242 hexagon entries pass |
| Changed nonunit F, still invertible | DISPROVED at a concrete pentagon; no ring-nonexistence claim |
| Whole invertible R block scaled by two | Full NF passes; a concrete hexagon fails |
| One F coordinate removed | INPUT_INCOMPLETE, precisely 12,519/12,520 F |
| Floating-point exact numerator | INPUT_INVALID, not silent exactification |
| Complete NF, then R with that original NF parent | Complete NF and dependent NFR pass without duplicate NF verification |
| Pure mathematical call with product/research/control imports forbidden | Full NFR passes without a campaign or retained-product prerequisite |

The nine calls total 119.104 s; the maximum observed descendant-process RSS is
1,952,563,200 bytes, not an aggregate-host estimate. All eight records cold-open
with verification/backend/search/completion/identity/Worker imports and subprocess
execution forbidden. Only the three positive retained records become public
category inputs. Changed proof bytes and overwriting a completed record are
refused; original input remains unchanged.

The separate hosted path makes six actual tool calls through the installed DSH
ToolRuntime and current bridge. Complete matrix verification returns PROVED
after 21.644 s elapsed from probe start, with identity explicitly uncomputed.
The scaled transport continuation passes in 3.410 s. A complete headless
scripted-model run then reuses the retained report method with its producer
ledger absent, closes a conforming completed manifest in 1.103 s and charges
one declared/used slot. These host controls deliberately use scripted replies,
not another live-model research/advantage trial; the direct investigation above
is the natural-language external-agent path.

### Findings, corrections and deliberately excluded changes

1. **Ambiguous historical reader.** Python category.reopen selected only
   RECEIPT.json, unlike the module's current CLI reopen. The original archive
   reader is now explicitly reopen_receipt_archive; current category input uses
   read, and all-outcome current evidence uses category_record.reopen. Its sole
   maintained explicit caller is updated. No compatibility alias, extra reader,
   re-verification or data rewrite is added. All 40 affected core/CLI tests pass
   in 14.059 s; eight original proofs and 43,008 complete trace combinations pass
   with original bytes unchanged and algebra prohibited for reads.
2. **Entry/instruction friction.** The operator guide no longer implies DSH is
   the required theory entry or that validation necessarily computes identity.
   The existing method skill clarifies short report_reference versus full
   input_files experiment path. These remain two necessary selection scopes,
   not additional schemas or permissive compatibility aliases.
3. **Overbroad initial transport diagnosis corrected.** A private _LineWorker
   probe with a one-MiB frame and a child not reading stdin (or flooding stderr
   first) exceeds its 0.2 s deadline, until the independent 3 s guard fires.
   Both actual category-batch callers send small path-only frames, not category
   bytes. This therefore does not establish a current high-rank blocker.
   No generic transport rewrite is justified here; the actual DSH timed-call/
   prefix-retention test above passes. If a future caller sends large frames,
   its sending/reading/deadline behavior must be qualified before reuse.
4. **Probe preparation failures retained.** An initial direct selected-report
   request used a full path instead of the method-local reference; an initial
   JavaScript test object included undefined, which is not JSON. Correcting
   these probe requests succeeds; neither is a mathematical defect or grounds
   to weaken intake. The source-only snapshot has no generated DSH lib/launch.js;
   its attempted headless launch fails before computation. Reusing the existing
   built owner environment succeeds. This does not justify another environment
   copy or a claim that a Python gate qualified an unbuilt DSH entry.

**Handoff and stopping condition.** The selected historical blockers have current
owners and practical evidence or an explicit remaining configuration/artifact
limit. This closes the requested bounded pre-handoff audit, not an assertion
that all possible categories, providers or long campaigns have been tested.
Keep the existing whole-cutover independent receiving and joint structural/scale
decision next. Do not restart P1-R, add a permanent auditing/runtime system, or
turn another optional mathematical case into a release gate. All new probes
have ended; retain their small scripts/results and the existing shared source
until receiving finishes. Other sessions, original DBs and remote state were
not changed.

## Receiver-probe recheck and fixed source tail — 2026-10-07

**Current receiving request.** Independently receive the implemented successor
and its necessary consumer changes, not the older PR head. Remote PR #157 is
still open at `a2b277f25`; it does not contain this subsequent replacement.
Neither that PR nor clean HEAD `f741ec12c` identifies the qualified working
source. No PR, branch or other-owner worktree is changed by this unit.

Use the existing frozen source
`WORK/theory-record-consumers-20261006-EdpMZF/source` plus
`WORK/theory-receiver-probes-20261007-ZvKi1u/receiving-tail.patch` as the fixed
delivery. The patch applies to that snapshot, not to the receiver's unrelated
current branch; review the scientific/consumer change against the receiver's
actual source before integration. It adds the explicit historical receipt-reader
name and its test caller, plus current instructions/coordination. The remaining
executable files match the qualified snapshot. Original full-gate/native/research
evidence retains its source scope; the later reader correction has its own
40-test/eight-original-proof qualification above. Reuse the existing environment;
no source checkout, environment or DB copy is added. Do not apply the patch to
the original qualification snapshot in place.

**Why another check was selected.** The receiver's latest follow-up still
records four defects on its earlier captured source. Its original `probe.py`
and `semantics.py` are reused, with only their output root redirected. The
receiver's original assertions and request construction remain unchanged. Because its
drivers recorded some defects without asserting their absence, a small external
runner additionally asserts the repaired outcomes; exit zero alone is not used
as acceptance.

| Receiver's finding | Result on the current theory source |
| --- | --- |
| Null optional witnesses differ between parameter validation and CLI. | Omitted and all three null-witness variants retain PROVED through the actual structured CLI; no null witness is selected for mathematics. |
| An ordinary finite research parameter fails while exact category data are unchanged. | Parameter construction, actual CLI and confined method execution accept the finite parameter and prove the exact data. The adverse floating R coefficient remains INPUT_INVALID. |
| Method application, selected report reading and listing require the original producer ledger. | All three return successfully while only the freshly generated producer ledger is moved aside. The report retains its value and selected method/report bytes are unchanged. Restoring the ledger also preserves reuse. |
| Selecting one new category fully reads three authorized products. | Exactly the selected category is read; its complete input is correct. No unrelated complete product read occurs. |

Both original scripts and the additional repaired-outcome assertions pass in
**4.075 s**: semantics 2.746 s, reuse/selection 1.329 s. The scripts themselves
are unchanged. This is theory-owner rerunning independently authored probes,
not independent receiver acceptance, a new live-model trial, a full gate rerun
or a new high-rank mathematical result. The receiver's earlier failures remain
valid evidence for its earlier source and should not be rewritten as passes.

The output root above keeps `recheck.py`, per-script logs, both detailed result
files and `SUMMARY.json`; generated small products total about **3.2 MiB** before
the source-tail patch. Inputs/programs from the receiver's original review were
read in place; those historical files and the original category DBs are unchanged.
All probe execution has ended. Retain these results and the shared source until
independent receiving completes, then retire only staging no longer depended on.

**Remaining responsibility.** Full-chain checks this fixed source against its
actual category/task/Worker, conditional-output and method/report consumers,
retaining negative/operational and original-evidence controls. The completed
optional-tool and fresh-executor cutovers need affected-source review, not
another mandatory research workflow or repeat of unchanged mathematical studies.
Record the accepting source and consumer scope when that owner accepts; until
then it remains pending. Publication/update of PR #157 still needs authorization
and independent review of its eventual actual head. Joint structural/scale/M3
acceptance remains separate; the unlocated campaign products do not block this
framework receiving. No new core implementation or permanent test gate is added.

### Independent full-chain receiving of the boundary correction — 2026-10-05

Full-chain receives the `cf5ae3078` correction at **`a79988d5`** after reviewing
sender closeout `213953e11`. The newer consumer selects one original category
occurrence without reopening unrelated results; its lazy research imports,
reader-rendering independence and material ownership are preserved. Only the
mathematical import and optional identity diagnostics cross that newer join.
Those independent lattice changes are not added to this theory PR.

The independent review confirms that default validation returns a complete
proof without identity, explicit identity reuses that proof, and TQFT mathematics
takes mathematical inputs rather than a task/view envelope. Current proof reads
work with the old archive reader unavailable; the expressly historical reader
remains solely for the needed original format. Fourteen moved mathematical
definitions are unchanged. This is bounded architectural acceptance, not a
claim that all repository legacy code or joint release duties are closed.

Validation on the actual receiving paths:

- All 66 selected publication proof, context, handoff, scalar/matrix TQFT and
  optional-identity tests pass on `213953e11` in 75.740 s, without skips.
- A separate cold native matrix call works while research, completion, Worker,
  realization and the historical archive imports are unavailable. Eight derived
  outputs exactly match the scalar C4 interpretation.
- The integrated full-chain consumer suite runs 185 tests in 93.200 s:
  183 pass and two optional MPS tests skip for an absent optional dependency.
- An extra actual DSH control initially fails because it expects identity from
  proof-only validation. The revised test preserves proof reopening and original
  bytes while requiring uncomputed identity, no identity artifact and no
  identity-positive occurrence. The separate explicit-identity test remains.
  The repaired publication selection passes all six actual DSH/Worker controls
  in 58.27 s, including scalar and matrix proof-only outputs; the full-chain
  selection passes all four controls in 8.22 s. Both TypeScript builds pass.

This is a test-consumer correction, not a mathematical or production-behavior
repair. Analogous host expectations were checked without restoring implicit
identity or weakening complete-proof checks. The scripted host controls are not
live-model efficacy tests. Earlier sender qualifications retain their sources.

The existing candidate and environment are reused; receiving drivers and logs
remain under `WORK/theory-complete-cutover-mxTSuP/independent-boundary-receiving`.
No original DB, proof archive or numerical reconstruction is changed. Publish
this bounded PR #157 increment through the ordinary gate and request independent
remote review; do not merge automatically. Full-chain continues its independent
lattice research after the publication handoff.


### Independent near-group mathematical-boundary receiving — 2026-10-05

Receive the owner's frozen source delta over `f741ec12c` after independent
review and actual native/public-consumer execution. Its twelve changed source,
schema and test files match the owner's retained final qualification patch.
The active theory tree, its task state and original scientific data are not
modified. The existing publication and full-chain checkouts and qualified
environment are reused; no additional source or environment copy is created.

The reproduced residual was a scientific-boundary error: a shared mathematical
reader rejected otherwise identical exact inputs because of proposer whitelists,
source-access declarations or descriptive branch labels. The correction removes
those acceptance conditions at their one owner and the two label-only helpers.
It does not add a protocol adapter. Cyclic and noncyclic source shapes now require
mathematical premises; optional research annotations remain inert recorded data.
Fresh serialization invents no authority flags. Exact source equations, selected
coefficient embeddings, complete normal-gauge N/F and stored-byte binding remain
necessary. A declared authority cannot bypass a failed equation or incomplete F.

The analogous-path review covers construction, source equivalence, the sufficient
source theorem, exactification, method helper exposure and category export.
No remaining caller consumes the removed whitelist/flag constants. Mathematical
branch choices remain explicit mathematical inputs; descriptive labels have no
such role. The native constructor still reports runtime failure as a nonresult.
The optional-identity status correction is confined to its stale test: complete
verification does not silently request identity. No new actionable issue was
found in this bounded increment.

| Independent check | Result and actual scope |
| --- | --- |
| Native source/equivalence and boundary controls | 136 assertions pass in 50.429 s, including generic pentagon controls for complete cyclic and V4 presentations, annotation invariance, and adverse equation/F cases. |
| Exactification/source assembly | 153 assertions pass in 30.710 s; exact recognition obligations remain unchanged with optional labels. |
| Publication schema/method consumers | 39 tests pass in 93.457 s without skips, including actual confined Julia construction followed by ordinary positive and altered-F verification. |
| Combined full-chain consumers | 34 tests pass in 1.375 s without skips; eleven input tests overlap the publication selection. Newer selected-occurrence and lattice material consumers remain intact. |
| Native V4 construction to public proof/export | Passes in 54.552 s: 29 N rows, 698 F entries, no R, and identity explicitly uncomputed. Original proof bytes remain unchanged. |
| Cold original-proof export | Passes in 0.262 s with research, completion, the historical archive reader and lattice Worker imports unavailable, and subprocess launch forbidden. |

The unchanged larger source/field controls retain the owner's earlier
536-assertion qualification and its stated source boundary; they are not reported
as newly rerun here. Local drivers, source delta and compact logs remain under
`WORK/theory-complete-cutover-mxTSuP/near-group-receiving`. These are exact
mathematical/public-consumer and actual confined-method tests, not live-model
research or numerical phase evidence. NF is not silently promoted to NFR,
identity, novelty or a microscopic TQFT realization.

Publish this bounded theory correction through existing PR #157 after the
ordinary development gate. Independent PR review and merge remain separate.
Numerical reconstruction is still unreceived; later lattice reconstruction is
not part of this theory publication. The joint structural/scale and full release
obligations remain open. Return to consequential lattice construction and
parameter/feedback work after this receiving and publication boundary.

Full-chain acceptance commit: `eb284018`. This publication contains the same
scientific source delta and its necessary shared consumers, without importing
the later lattice reconstruction. Source ownership and the original owner
qualification remain attributed separately from this independent acceptance.


### Optional mathematical-input boundary audit — 2026-10-05

Receiving baseline: theory PR #157 at `45cb99140`; the newer full-chain
consumer baseline is `f6aced821`. The review's explicit-null failure was
reproduced for all three optional fields through the real scalar CLI.
The defect was in ownership of input semantics, not an incorrect coherence
verdict: parameter validation treated null as absence, resolution serialized it
as an actual witness, and retained research reads interpreted it independently.

The through-chain audit covers structured proposals, confined method outputs,
constructor enrichment, scalar/native matrix verification, original proof
reopening, method reuse, category export and full-chain receiving. It found the
following related boundary defects and inconsistencies:

- A null splitting basis suppressed the basis already supplied by a constructor.
  Reopening could also compare an absent original field against the actual
  recorded basis and refuse an otherwise valid proof.
- Resolution could append an inferred splitting basis after a source witness
  was explicitly supplied, producing two mutually exclusive coherence inputs.
  The selection control uses untrusted objects; it makes no source-validity
  claim. Real complete verification remains responsible for every premise.
- Method-output intake independently parsed optional fields, so the same null
  spelling had different semantics across research entries. Its accepted-data
  writer also rebuilt the wrapper instead of preserving the supplied input.
- Reading complete method evidence repeated fresh coordinate accounting. The
  original proof/input comparison is sufficient at this boundary; current
  proposal intake must not govern whether recorded evidence can be reopened.

The existing `evidence.category_contract` now owns optional-value selection and
mathematical input parsing. Omitted/null values are absent; empty objects,
incorrect non-null types and conflicting supplied witnesses remain distinct.
Fresh intake still performs full coordinate accounting before the qualified
verifier. Structured resolution uses a recorded construction basis only when no
coherence witness was supplied. The exact verifier's raw-byte contract, equations,
input bindings and scientific authority are unchanged.

Method output is retained in its supplied mathematical shape, including a
`spec` wrapper and null fields when present. Proofs bind the actual mathematical
inputs used. Research readers compare those inputs with the original recorded
source without construction, new witness selection or fresh completeness
validation. Historical archives retain their original products and checks;
there is no migration, new envelope, acceptance authority or compatibility layer.

Validation at the corrected source:

- **88 distinct publication tests pass** across the focused and extended
  selections, the corrected matrix rerun and two existing boundary controls. They include real scalar NF/NFR
  CLI proofs/export; native matrix proof/reopening with a constructed basis;
  genuine multiplicity-two NF/NFR and altered-F/R controls; actual confined
  methods; original-input corruption checks; coefficient and splitting inputs;
  ordinary exact fallback after a false basis; and fresh method reuse.
- **79 tests pass** on the newer full-chain consumer tree, without skips,
  covering category input, category handoff and the new confined-method loop.
  Later selected-occurrence/material work is preserved by scoped patching.
- Harness adjustments preserve the existing assertions: create the native proof
  output's parent directory; compare retained input with the emitted wrapper;
  inject intake failure at fresh coordinate accounting; and observe the renamed
  mathematical-input reader when checking one read per selected parent.
  The normal gate exposed the stale injection; the follow-up search found the
  stale reader spy. Both complete controls then passed in 645.331 s, including
  real NF/NFR matrix comparisons, retained reads and adverse evidence cases.
  These final changes affect tests only; the production correction is unchanged.

The common parser is exercised before expensive coordinate accounting, and
retained reads no longer redo that accounting. Resource/literal guards and
failed-output retention still pass their existing controls. No test was removed
or skipped to obtain these results. These are real mathematical backends,
confined-method and public-consumer tests, not a new live-model research campaign
or full release qualification. The final ordinary publication gate and remote
head are recorded in the PR after push.

The receiving patch stays on the existing separate theory PR #157. The active
theory worktree is untouched, numerical reconstruction remains unreceived, and
no automatic merge is authorized by this closeout. Local compact drivers/logs
remain under `WORK/theory-complete-cutover-mxTSuP/optional-input-receiving`;
no new checkout, environment or archive copy was created for this audit.

## Published theory reconstruction unit closeout — 2026-10-08

The authorized merge of independently reviewed #158 concludes the defined
theory reconstruction unit together with #157. It does **not** declare joint
whole-repository P1-A/P1-R or M3 complete.

| Published unit | Fixed source and disposition |
| --- | --- |
| Complete-category core and actual callers | [#157](https://github.com/TanTsiChen/autoTQFT/pull/157) merged at `21538dcdc33ded78c13b5726b5cd782278d1ca47`. Its tree equals reviewed `3fd46638762999bff30bd8777bd577d77c70ac45`. Independent category-record receiving and subsequent review cover the complete mathematical/execution/product boundaries and necessary consumers. |
| Optional pointed fermionic interpretation | [#158](https://github.com/TanTsiChen/autoTQFT/pull/158) merged at `8ae22bbfa6beb70ecc91530f86016e25c046db3f`. Its tree equals reviewed `25d8ea97449b913729b94dd478179a5b8e5c257c`; both remote privacy checks passed. The [extension report](pointed-fermionic-interpretation-2026-10-07.md#independent-review-receiving-and-merge--2026-10-08) separates sender gates, independent review, scripted receiving and later real-agent receiving. |

The concluded responsibility is direct scalar/matrix NF/NFR verification;
one execution/evidence owner; original-proof cold reading; optional
construction, completion, bounded enumeration, identity and conditional
interpretation; and actual CLI/Worker/method/public consumers. Qualified
high-rank/genuine-multiplicity mathematics and necessary independent controls
are retained. Methods and findings need not manufacture a category; optional
identity/interpretation do not gate validity. DSH, research accounting and
downstream decisions do not own mathematical acceptance. Retired fresh
executors are not retained as a parallel route.

Local baseline reconciliation uses main `8ae22bbf` for the theory development,
main and extension worktrees. The old theory history diverged, so it was not
force-updated or replayed wholesale. Its complete dirty source, including
untracked research, is preserved in a local Git recovery ref; the unpublished
Multiplicity Laws proof audit and research-architecture/open-discovery report
are restored separately. No executable difference from merged main is carried
into the new development baseline. The source is recoverable without another
expanded checkout or category DB copy. Other owners' working trees, original
proofs, shared environments and frozen running sources are untouched.

The [independent #158 review](https://github.com/TanTsiChen/autoTQFT/pull/158#issuecomment-6063049617)
reproduces a test failure on both `21538dcdc` and the extension head; a post-merge
focused rerun also fails in 0.125 s:
`study_handoff_test.EpisodeHandoffTest.test_episode_rejects_omitted_checks_altered_response_and_wrong_category`.
The initial diagnosis as a production selection defect was incorrect. The test
replaces `inspect_category_run` with a fixed one-row view and thereby bypasses
the real ordinal check. Actual invalid selection returns `ValueError` before
indexing. The [post-merge boundary followup](theory-pr157-chain-audit-2026-10-08.md#post-merge-research-boundary-followup)
corrects the transport-only test double and adds real Worker/product selection
controls; it does not add a second production check. This is not an introduced
#158 defect or an invalid category accepted as valid. The full-chain owner's
separately repaired host startup-retry defect remains in its own delivery.

Current guidance and the task record now end the theory reconstruction unit.
Further work must name a real capability or consumer gap; the next optional
theorem, rank increase, identity comparison or optimization does not renew P1-R.
The user-selected Multiplicity Laws prior-art/proof review continues as science,
with conditional formal statements, the written categorical bridge and novelty
kept distinct. The already running C12 generic verifier retains its frozen
source and original output; its unfinished result is not a release gate.
Subsequent decision: [C12 is stopped on 2026-10-09](theory-research-architecture-assessment-2026-10-07.md#c12-calculation-retired-from-active-work--2026-10-09)
for insufficient new-category value; the preceding observation is not a
continuation/restart instruction. Original research data remain available.

Other owners' reconstruction/E2E, joint structural/scale resolution and final
release qualification are still open. No new category, general fermionic/spin
TQFT interpretation, Hamiltonian realization, R4 census, whole-repository size
waiver or production DB activation follows from this closeout.

## Received-main release reconciliation — 2026-10-09

**Source and decision.** Theory receiving merge `b8cc886f1` has the same
committed tree as main `0499f0a96`. The local unpublished delta is documentation
and task records, not another implementation. This review reconciles the
existing eight M3 duties and five P1-R conditions; it adds no acceptance
criterion. The October 6 table's then-pending qualification, consumer receiving
and publication have since completed through #157, #158, #161 and #164.
Their original evidence is reused at its declared scope, not relabelled as a
new full-repository release run. No additional required theory algorithm or
unreceived theory implementation is identified by this reconciliation.

| Existing M3 duty | Received implementation and qualification on the relevant source | Current disposition |
| --- | --- | --- |
| Complete scalar and genuine-multiplicity NF/NFR | `verification.category` → `backends.category_execution` → `evidence.category_record`; #157 qualifies the independent chain. #164 qualifies the changed input/record lifetimes and native read-only storage, with complete generic NFR, splitting NF and original-NF-plus-R controls. | Implemented and received within the declared exact-coordinate and witness domains. No arbitrary-N completion or resource-independent runtime guarantee. |
| Structured and supplied/generated proposals | Existing independent constructors, raw complete-input intake, actual CLI/Worker and generated rank-11/max-9 NFR receiving; construction owners are unchanged by the subsequent repair stack. | Implemented and received. A constructor catalogue is neither a route whitelist nor a completeness/novelty claim. |
| Open executable method research | #157's actual method/Worker, revision, findings and producer-ledger-independent selected products; #161's usable diagnostics and fault-isolated method listing. Confined source remains untrusted until ordinary output verification. | Implemented and received. Shared host wait/compute lifetime is the separate open item below, not a second method framework. |
| Exact correctness and useful performance | Qualified generic equations and selected source/splitting reductions retain their original premises and independent controls. #164 has 74 receiver tests, 49,740 native assertions and complete D(A4) consumer paths; its report separates intake-only and whole-proof cost. | The finite correction is closed. The counts describe one qualification scope, not the sum of overlapping PR reviews or an all-input complexity bound. C12 stays stopped. |
| Scoped identity and separate research products | Direct comparisons/partitions and original-evidence readers remain; #161 permits NF comparison of an original NFR proof without copying or weakening its recorded proposition. Reports and methods do not require a completed category. | Implemented and received at their named domains. Uncomputed identity/novelty stays uncomputed; specialized near-group source comparison is not a universal matrix-identity algorithm. |
| Conditional modular/TQFT data | Supplied-witness original-input interpretation remains optional. Separate #158 qualifies pointed unitary super-modular orbit data, including reduced S and squared twists, and its actual consumer. | Implemented and received at that scope. Neither a general spin TQFT nor a successful fermionic phase-identification experiment is claimed. |
| Actual downstream use | #157/#158 public/task/Worker receiving; #161 receiver corrections; #164 receiver `3156ca6e1`, newer consumer join `3d3430f9d` and reviewed publication `472433dd5` are now in main. Exact original data/context and unavailable optional claims survive actual consumption. | The theory delivery has no outstanding consumer acceptance for these changes. Future shared-consumer changes require their own affected checks, not repetition of this handoff. |
| Maintainability and whole-repository handoff | The reconstructed owners, retired fresh executors, necessary independent mathematics and cold readers are qualified. Current documents now distinguish completed theory duties from research and other-owner work. | The defined theory unit is closed; joint structure/scale, final combined qualification and release remain open. No theory-only size waiver or whole-project acceptance follows. |

**Five structural conditions.** (1) Scientific ownership is explicit in the
mathematics/execution/evidence split, with optional identity and interpretation
separate. (2) Direct complete data reaches verification without a constructor,
research ledger or host; completed reads do not rerun mathematics. (3) The
covered fresh legacy executors are retired, while needed independent science
and actual original-data readers remain. (4) Isolated experimental methods and
selected Python/native kernels are replaceable through mathematical inputs,
not a new runner/store or a frozen research route. (5) Qualified science remains
usable through positive, adverse, operational, original-read and actual-consumer
controls. These establish the finite theory reconstruction's conditions, not
the other two sessions' implementations or the joint repository-size result.

**Current-source checks.** Comparing #157 main `21538dcdc` with `0499f0a96`
attributes the later mathematical/product changes to the separately qualified
pointed interpretation, research-boundary and verifier-storage deliveries.
Completion owners and the generic equation predicates were not replaced.
Eleven bounded current-source tests pass in 2.230 s, without skips: all seven
`IndependentProofContextTest` controls, the unreadable-method-index control,
and the three Python intake/batch/record ownership regressions. No new native
campaign or unchanged long qualification is run. Existing #164 native and
complete-path evidence remains the authority for its storage change.

The current test-inclusive lifecycle inventory has **467 executable sources /
227,364 physical lines**: live-core 193 /78,870; claim-scoped 273 /148,377;
historical 1 /117. Counts use the inventory paths and `wc -l`, and describe this
whole checkout, not theory production code alone or a projection of unmerged
owner work. Against the unchanged 300 /120,000 joint ceilings, the gap is
167 /107,364. It is unresolved; neither labels, file concatenation nor deleting
required qualification proves maintainability. Other owners' agreed work and
the joint scope/scale decision must resolve it explicitly.

**Remaining receiving/release decisions, in order.**

1. Publish the separate research/documentation reconciliation when authorized;
   it is not another unreceived verifier change. Keep original proof archives,
   source recovery and active researcher inputs intact; retire temporary copies
   only after their actual consumers finish.
2. Full-chain owns implementation/integration of the existing
   [host lifetime item](theory-pr157-chain-audit-2026-10-08.md#shared-host-handoff-waiting-is-not-computation-lifetime),
   under the confirmed allocation and finite acceptance packet below. A DSH
   wait timeout currently does not stop the serial Python calculation or free
   its Worker. The release must not advertise cancellation/compute bounds that
   this path does not supply. Theory receives the changed construction and
   verification paths; it neither silently waives a real requirement nor builds
   a second Worker/supervisor.
3. When the other owners' agreed implementations are ready, join their actual
   receiving, final-source affected qualification, current instructions and
   storage disposition; resolve the five structural conditions and numeric
   conflict on that combined source. Full-chain coordinates M3/release, with
   theory co-review of changed category meaning. No claim is made here about
   uninspected numerical/lattice readiness.

Independent high-rank/genuine-multiplicity research and the Multiplicity Laws
author followup proceed separately. A new category, universal formal MB proof,
R4 census or all external DB reproduction is not an additional release gate.
The next implementation must fix an evidenced supported-capability gap; this
reconciliation is not permission for another indefinite reconstruction cycle.

## Shared-host lifetime handoff (#171) — 2026-10-09

**Decision and ownership.** Full-chain owns the shared implementation and
integration; theory supplies construction/verification requirements, the
reproduction and scientific acceptance controls. This allocation is confirmed,
not an outstanding owner-selection question. No shared runtime change has been
implemented by this handoff; [#171](https://github.com/TanTsiChen/autoTQFT/issues/171)
remains open. Increasing the RPC timeout is not the repair. The sender baseline
is `2bc386574` (production tree from merged #212, `8f468f285`). Full-chain's
inspected `42f6adeee` has concurrent tool, Worker and run-surface changes;
integrate against that owner's selected current baseline rather than copying
older shared files over it. Other worktrees and active research are untouched.

### Reproduction and reusable mechanisms

A bounded probe compiles the actual `worker.ts`/`exact-json.ts` in memory and
connects its transport methods to the actual Python `dshworker.serve` loop.
Diagnostic verbs substitute short controlled waits for science. Ten controls
reproduce: timeout leaves work running; a queued call can time out before it
executes and still execute later; caller abort sends no compute-cancellation
message; late replies have no waiter; the server accepts a subsequent call
after completing the earlier work. The child shuts down normally. These are
positive reproductions of the open defect, not passing repair regressions.

The installed, configured DSH runtime already has `dsh-jobs-local` and
`dsh-tool-jobs`. Ten controlled registry assertions pass: bounded waiting and
aborting a wait leave the producer running; completion remains readable more
than once; explicit stop remains `stopping` until the producer settles. The
project bundle disables `tool-jobs`. This is a reuse candidate, not permission
to enable the whole tool catalogue or evidence of integrated qualification.
The first probe invocation used an incorrect receiver-side teardown method;
after changing it to the actual Cordis fiber disposal API, the complete probe
exits successfully. No dependency or production source was patched.

Important limits: this registry is process-local, and owner/service disposal
calls its producer's cancellation hook. It neither independently executes
category mathematics nor guarantees survival of host exit. A hook that only
abandons `worker.call` would repeat the defect. Do not advertise host-independent
computation merely by registering a Promise as a background job. Full-chain's
separately delivered command executor is another possible execution primitive;
its receipt/publication and applicability must be checked before any reuse.
Theory adds no competing job store, supervisor or Worker fork.

The compact receiver material is
`WORK/theory-host-lifetime-20261009-jPLo1wAn/probe.mjs`. With the qualified local
environment loaded, run `node "$PROBE" "$CHECKOUT"`; configuration remains
local. It imports the selected runtime via the actual CLI package and reads
the chosen checkout, without a source snapshot or category-data copy.

### Finite acceptance at the actual shared caller

| Scenario | Required observable behavior |
| --- | --- |
| A supplied complete NF/NFR verification outlives a tool wait | Return an identifiable running operation, not a mathematical rejection; query and later retrieve that same operation without re-verification. |
| A structured candidate stalls before verification | Cover construction/preparation as well as verification; a kernel-only deadline must not impersonate whole-call control. No universal compute timeout. |
| A short wait expires, or only that wait is cancelled | Computation continues under its declared owner. Repeated observation does not submit or charge another attempt. |
| The serial Worker is busy | Status/result reads remain usable independently of the blocked command stream. A new computation is either explicitly admitted/queued with a visible handle or refused as busy; no invisible timeout-then-execute queue. Parallel computation on one mutable Worker is not required. |
| Explicit computation stop | Act at the actual execution owner, expose stopping until resources are released, and preserve typed operational nonresults. Qualify nested child cleanup and a subsequent request. Never translate stop into category nonexistence. |
| Completion races with waiting/cancellation | Preserve the actual complete outcome and original evidence. A lost RPC reply is not lost mathematical validity; do not fabricate success, delete a completed proof or launch a duplicate. |
| Deferred proposal/validation result reaches the host | Preserve exact JSON, role-scoped access, proposal allocation, once-only validation accounting and terminal-turn behavior. An acknowledgement is not a completed proposal or proof. |
| Host/agent disposal or restart | State and test the selected lifetime explicitly. Session-local jobs must not claim durable execution; if continued calculation is promised, it needs a real independent owner and a usable reconnect path. |

The shared consumer review includes `worker.ts`, `tools.ts`, `policy.ts`,
`run-surface.ts`, role profiles and the Python entry only where needed. Current
proposal policy charges on the tool result, so simply returning a job handle
can mischarge proposal slots; simply retrieving the result through another tool
can miss terminal-turn behavior. The pending full-chain tool changes must be
preserved. Do not resolve this by exposing another role's jobs or changing
mathematical inputs, predicates, evidence formats or method permissions.

### Theory controls and receiving node

Seven selected existing tests pass without skips on the sender baseline:
five category-core/CLI tests in 1.956 s and two Worker tests in 0.086 s.
They establish the present mathematical/execution boundaries, not #171's fix:

```text
autotqft.verification.category_test.CategoryCoreTest
  .test_record_deadline_bounds_input_algebra_too
  .test_record_deadline_cleans_nested_native_process_and_staging
  .test_direct_math_needs_neither_source_packaging_nor_record_creation
  .test_full_nf_and_nfr_without_legacy_envelopes
autotqft.verification.category_test.CategoryCommandTest
  .test_operational_exception_and_deadline_do_not_publish_a_false_result
autotqft.dshworker_test.DshWorkerTest
  .test_operation_failures_do_not_mint_verifier_outcomes
  .test_bound_verification_outcomes_reach_accounting_without_exceptions
```

Return one fixed shared-adapter source and its changed contracts to theory
after full-chain's local implementation. Theory then checks the complete
supplied/constructed NF/NFR paths, original-result reopening, interrupted
nonresults and subsequent requests through the **actual changed adapter**.
Use short controllable stalls for lifecycle races, plus small real proofs;
do not restart C12 or repeat unchanged large mathematical qualifications.
Full-chain owns other-role checks and independent-review/PR integration.
Current passing lower-level tests and registry probes do not close the issue,
qualify live-agent behavior or reopen the completed theory reconstruction.

### Fixed-source receiving — 2026-10-09

Full-chain initially delivered `05be810a6`. The independent
[theory receiving report](shared-host-lifetime-theory-receiving-2026-10-09.md)
records 59 passing existing tests, actual complete NF/NFR and original-proof
controls, and one reproduced partial-batch stop accounting defect. Corrected
`75ea1281c` is now independently received: 66 existing tests and both unchanged
receiver probes pass, including completed-prefix accounting and complete NF/NFR
with original-proof reads. Theory accepts this fixed source at the report's
scope. Full-chain owns independent PR review/publication and #171 closure;
the completed theory duty need not be repeated without affected changes.

### Shared-host merged-delivery closeout — 2026-10-10

The later startup/release and observation correction is accepted at `5f2dd10fd`
and independently reviewed. #213 merges that identical tree as `d2bd7cf73`
into #211's publication branch; full-chain records post-merge qualification
at `c56c03fa4`. The [theory closeout](shared-host-lifetime-theory-receiving-2026-10-09.md#theory-closeout-of-the-merged-delivery--2026-10-10)
concludes this bounded implementation/receiving duty. #211 is still open, so
main integration and #171 closure remain with full-chain. This does not reopen
the theory reconstruction, trigger a scientific restart or qualify joint M3.
