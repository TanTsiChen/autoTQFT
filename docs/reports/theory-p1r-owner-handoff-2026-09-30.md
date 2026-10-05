# Theory P1-R: remaining owner decisions and receiving packet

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
batches remain separate from this owner-authored packet.
The [#141–#144 closeout](theory-receiving-closeout-2026-09-29.md#pr-141144-publication-and-theory-receiving--2026-10-01)
now records independent review, sequential publication and theory receiving.
F-R2 and the bounded F-R3/F-R4 replacements are closed at those scopes;
the unresolved joint structural/scale outcome below is not thereby closed.

For the next joint handoff, use the
[complete-cutover publication packet](#complete-cutover-publication-packet--2026-10-04).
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
