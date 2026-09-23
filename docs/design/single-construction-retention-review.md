# Single-construction retention: decision and implementation boundary

**Status:** direction accepted by the full-chain receiving owner on 2026-09-23;
implementation and public cutover remain unaccepted. Prepared on 2026-09-23
against theory `da78152b`; the later local Jiaqi review changes no storage or
consumer contract. **Decision owner:** full-chain, with theory co-review of
scientific joins. This is one P1-R work unit, not a new release gate, archive
framework or claim of whole-repository contraction.

## Reviewed decision

The submitted direction was: for **new results
from one selected structured construction or complete supplied presentation**,
retain the existing construction data and qualified complete proof directly,
without also producing the generic solver request, proposal bundle and
materialization-origin records. Preserve scientific provenance, source mode,
complete N/F versus N/F/R, optional identity and necessary original-result
reads through the existing evidence owner and public consumer functions.

This is not permission to delete original results or remove generic accounting
from actual multi-output solving, finite enumeration or coverage. It changes
the readable attachment set of a lattice proposal task, so theory must not
treat it as a private refactor. Direction approval authorizes a scoped
implementation and consumer qualification; it does not itself accept that
implementation, publish it or close P1-R.

The current [category-input contract](category-proposal-input.md) remains in
force until the reviewed replacement is qualified and accepted. The
[public-contract evolution rule](../FULLCHAIN_PARALLEL_WORK.md#public-contract-evolution)
governs that handoff.

## Reviewed v3 baseline

1. `completion.finite_symmetry.complete_candidate` validates a candidate and
   parameter, constructs one complete presentation, then materializes a
   generic single-member `MaterializedProposalBatch`.
2. `evidence.finite_symmetry._resolve` / `_closed_proposal` join the request,
   bundle, origin, construction and exact presentation. Ordinary complete
   verification and, where supported, exact identity run separately.
3. `evidence.finite_symmetry.run_real` writes the current v3 result, named
   files and sidecars atomically. `inspect_retained_result` reopens those
   original bytes without reconstructing the category.
4. `category_input.read_category_input` exports the original result and
   construction information. `lattice_task.prepare_lattice_task` stages all
   named artifacts and construction references as readable resources.
   `category_handoff.inspect_category_run` joins the original candidate,
   result identity and verification receipt to the category worker ledger.

Relevant implementation:

- [completion owner](../../prototype/autotqft/completion/finite_symmetry.py)
  and [generic batch owner](../../prototype/autotqft/completion/contract.py);
- [retention/read owner](../../prototype/autotqft/evidence/finite_symmetry.py)
  and [then-current v3 schema](https://github.com/TanTsiChen/autoTQFT/blob/a635a89b/prototype/schemas/finite_symmetry_verified_category_v3_candidate.schema.json);
- [category export](../../prototype/autotqft/realization/category_input.py),
  [task assembly](../../prototype/autotqft/realization/lattice_task.py),
  [run handoff](../../prototype/autotqft/realization/category_handoff.py), and
  [theory retained-input selection](../../prototype/autotqft/search/programs/retained.py).

The three records are **not scientifically empty today**. The request carries
`source_mode` and requested profiles; the origin joins the selected inputs,
construction and presentation; the bundle accounts for the sole output.
Their redundancy is specific to this completed single-output route: the
candidate/parameter, construction record and bound proof can express the
required scientific chain without a second generic batch representation.
That is a proposed replacement, not a justification for dropping the records
without preserving their distinct information.

## Proposed information mapping

| Current material | Proposed treatment for new single-construction results |
| --- | --- |
| `SOURCE_CANDIDATE.json` and `SOURCE_PARAMETER.json` | Retain original bytes and references: method labels, actual parameter values, generated-method provenance and optional untrusted splitting-basis input. Do not replace them with a category/family name. |
| Stratum and ruleset sidecars | Retain the actual selected domain, conventions, source provenance and component references. Referenced implementation bytes are not automatically archived or task-readable. |
| Construction sidecar | Retain its exact input references, constructor route, complete spec and any recorded group/module/fusion-basis data. This is construction provenance, not independent mathematical or physical certification. |
| `SOLVER_REQUEST.json` | Stop producing it on this route. Preserve `source_mode` explicitly in the existing result's successor shape; retain the declared complete profile and check it against the construction and proof. Do not infer source blindness from the proposer kind or from a missing field. |
| `PROPOSAL_BUNDLE.json` | Stop producing it on this route. The result represents one complete verified category; attempt/rejection/duplicate accounting remains in the existing category worker ledger. No finite-family coverage is inferred. |
| Materialization-origin sidecar | Stop producing it on this route. The result directly binds candidate/parameter, stratum/ruleset, construction and the proof subject. Original old origin IDs stay in old results; new results need no synthetic replacement origin. |
| `SPEC.json`, verification receipt and kernel | Preserve all original coordinates and the qualified proof/profile/subject joins, including exact zeros, multiplicity indices, coefficient choices and gauge. No weakening of coherence or completeness. |
| Optional identity and separate complete execution evidence | Preserve their actual availability, domain and existing retention policy. Unknown identity is not a failure of complete data and is not distinctness or novelty. Do not fabricate full execution artifacts absent from an old compact result. |

The four currently supported source modes remain distinct:
`source_blind_discovery`, `source_blind_production`,
`external_validation_no_ingest`, and `synthetic_regression`.
Recorded mode is provenance, not independent proof that a run was source blind.

The intended chain is:

```text
original candidate + parameter + stratum/ruleset
                    -> recorded complete construction
                    -> same complete N/F or N/F/R proof + optional identity
                    -> existing retained-result reader -> category input/task
```

This is **not** conversion to a bare `RECEIPT.json` root. The existing bare-proof
consumer intentionally supplies no invented candidate or construction origin;
it cannot replace a result that actually recorded that information. Nor does
this proposal change the optional full-execution archive policy as a side effect.

## What changes for full-chain

For new single-construction tasks, these resources would no longer be emitted:

- `retained-solver_request.json`;
- `retained-proposal_bundle.json`;
- `retained-origin.json`.

The retained result, candidate, parameter, construction, stratum/ruleset,
complete presentation, proof and available identity remain readable through
the current category/task interfaces. `construction-context.json` must index
exactly the resources actually staged, not leave dead references or synthesize
the removed records. `category.json` must preserve the complete presentation
and scientific scope while exposing source mode without reading the old request.

Full-chain must check more than the attachment loop: the exporter currently
recognizes `availability=retained_v3`, original-result comparison embeds the
retained record, and run handoff accesses its `body.artifacts` and identity.
The actual lattice worker and any prompt/skill that names the three resources
must be reviewed. Do not merely remove filenames from a test and call the
consumer accepted. Preserve typed construction groups, invertible objects,
universal grading and optional double-braiding data at their distinct scopes;
no inferred categorical action, microscopic symmetry or physical TQFT.

## Format and historical boundary

Use the existing result/reader ownership, not a parallel store or compatibility
service. The current strict v3 schema requires request and bundle references;
simply omitting them under unchanged v3 semantics is invalid. The recommended
implementation is **one explicitly distinguished successor result shape**
inside the same owner, with the final schema identifier and fields reviewed
with the patch. This is a real structural contract change, not per-test
version matching or a current-code hash lock.

Keep necessary current v3 reads through a bounded read-only branch sharing
the same proof and identity checks. Old results and already prepared tasks
keep their original attachments and bytes; do not rewrite, remint, reconstruct
or reinterpret them as new-format results. Do not reinstate historical v2 or
every retired experiment protocol: those use their producing Git where needed.
No dual writing of old and new generic wrappers for every fresh result.

This reader obligation is a real cost. If it leaves the implementation larger
or simply adds another permanent chain, the candidate has not delivered the
intended P1-R replacement and needs redesign before cutover.

## Validation and acceptance

Theory delivers one focused producer/reader replacement, removed predecessor
code and obsolete protocol-only controls, with complete mathematical checks
and original-read evidence. Full-chain checks the actual joined-source export,
task preparation, worker resource reads and run handoff; numerical consumers
need new qualification only where their inputs or interpretation change.

Required finite comparisons:

1. New scalar N/F/R with supported identity, matrix N/F/R with identity
   unresolved, and matrix N/F only. Every original N/F(/R) entry and requested
   predicate is preserved. All four source modes retain their exact meaning.
2. Read existing A2 neutral, cyclic S3/A4 double and tensor N/F/N/F/R results
   through actual public/task/worker paths, with constructor and subprocess
   execution forbidden during reads and original files unchanged. Reuse the
   [received handoff inputs](../reports/theory-search-campaign-review-2026-09-22.md#incremental-theory-receiving-handoff);
   do not copy DBs or rerun long constructions merely for receiving.
3. Exercise wrong-subject proof, changed parameter/construction join, missing
   retained member and incomplete/malformed coordinates. These must not export
   a category. Preserve mathematical rejection versus unsupported/unresolved
   distinctions. Optional unavailable identity or metadata must not become a
   category rejection or a positive physical claim.
4. Read old prepared tasks unchanged. For new tasks, check all retained
   resources and the absence of the three retired resources through the actual
   worker interface. Test ledger candidate/result/receipt joins, not filenames
   alone. Missing advertised resources must fail before task publication.
5. Preserve original full scalar solver returns, multi-output/empty-domain
   accounting and coverage witnesses. This unit does not retire the shared
   `completion.contract` owner or its schemas while those consumers need them.

Measure complete construction, verification, optional identity, retention,
public read and task preparation, distinguishing algebra cost from packaging.
Report before/after executable files and lines **including retained v3 reads
and tests**. No saving or speedup is claimed yet. The earlier
13-line rematerialization trial
was rejected because it merely reassembled the generic batch during reads;
this proposal must not repeat that implementation.

The public interface must not switch before receiver review. After direction
approval, qualify the local candidate and obtain the accepting source/commit
and consumer evidence before shared cutover. Record method implementation,
consumer acceptance and publication separately in existing records; no new
approval framework is needed. Preserve the source/data lifecycle obligations
without another whole checkout or duplicate scientific archive by default.

## Receiver decision (2026-09-23)

**Direction accepted for scoped implementation; implementation acceptance and
shared cutover remain pending.** The single-output wrapper has no additional
scientific necessity once all its distinct information is bound directly.
The generic multi-output/coverage owner remains necessary. Retiring the three
records from new single-construction results is therefore appropriate, subject
to the mapping and original-read obligations above. A bare proof root cannot
substitute for a result with recorded construction provenance.

Direct source-mode exposure and one distinguished successor result shape are
acceptable. Preserve original candidate/parameter bytes, complete N/F versus
N/F/R, conventions, construction/proof subjects, optional identity and existing
worker accounting. Choose the exact shape in the implementation review; do
not preapprove another envelope, parallel store, dual-writing service or schema
for each constructor. Prefer exposing the mode in the existing result/view to
creating another representation solely for this field. Recorded source mode
does not attest independent source blindness.

The receiving code review adds the following concrete consumer obligations:

- `category_input`, `lattice_task` and `search.programs.retained` currently use
  the storage-specific `retained_v3` availability value to recognize construction
  data. New data must follow the checked construction path, including optional
  modules, fusion bases and actual readable references. Keep format decoding
  with the evidence owner; consumers should use its checked data. A new matrix
  result with unknown identity must not fall through to the bare-proof task
  branch and lose its construction resources.
- `category_input.check_category_input` compares the original category view as
  well as subject-bound construction data. Adding source-mode exposure must
  not make old prepared tasks fail or silently remint their view. Preserve the
  original v3 result/attachments and test existing tasks, not just fresh tasks
  made from old results.
- In addition to `category_handoff`, method-development `_reopen_bound` and
  category validation `_matrix_parent` use the retained result, candidate,
  receipt and method/version/profile joins. Qualify method feedback and reuse,
  and both complete NF/NFR matrix-parent selection. Unknown identity remains
  usable complete data, not a positive identity terminal or a failed category.
- No current lattice skill or harness was found to require the three retired
  attachment names. The actual task catalogue must still advertise only staged
  bytes. Test every advertised resource and missing-member rejection. Preserve
  the separate original-proof-only route and unavailable optional diagnostics.

Target the capability receiving code at `cebea87b` and its subsequent
report-only closeout, on merged main `28413240`. A later committed P1-R base
may be selected explicitly, with the actual joined head qualified; do not
silently follow a moving theory worktree. The eight original roots in the
linked receiving report provide the existing read-only corpus. They were
received without constructors or subprocesses and without modifying originals.
Add fresh scalar-identified, matrix-unidentified and matrix-NF results across
all four source modes, the adverse bindings, old prepared tasks and real
category-run/method-reuse handoffs described above.

Theory owns the scoped producer/reader implementation and scientific joins.
Full-chain owns public category/task/worker and run-handoff acceptance, recorded
with the actual accepting commit after joined-source tests. Numerical methods
need new tests only if their actual inputs or interpretation change; this
retention proposal does not change either. Report full implementation size,
including old v3 reads and tests, and measured complete costs. A net size
increase or replacement wrapper chain requires reconsideration before cutover,
not deletion of scientific checks to meet a line target.

This decision is a separate documentation batch. It delivers no new storage
implementation, product authority or P1-R completion, and authorizes no change
to old results. Independent theory work can continue while the candidate is
implemented and reviewed under these boundaries.

## Local implementation candidate

The first implementation at `80fb52ff` uses `finite-symmetry-verified-category@v4-candidate`
in the existing evidence owner. Its result records `source_mode` directly and
names the original construction instead of request/bundle; stratum/ruleset
references and original bytes remain reachable through that construction.
The six-member completion result is ordinary in-memory data, not a new public
envelope. The one schema owner reads both shapes; v3 retains its original
request/bundle/origin joins and exports unchanged task views. New public views
expose source mode and use checked construction data without a v3-format test.
No original result or task is migrated. The
[local qualification](../reports/theory-search-campaign-review-2026-09-22.md#single-construction-replacement-and-formula-qualification)
passes eight frozen stages, 70 public controls and eight original consumer
roots. Full-chain implementation acceptance remains separate from this sender
evidence and direction approval at `7e504d1c`.

The subsequent local [contract reduction](../reports/theory-contract-redundancy-audit-2026-09-23.md#implementation-follow-through)
also removes that six-member completion wrapper and new stratum/ruleset
sidecars. Completion returns the complete construction; at retention the
construction references its output spec instead of embedding it again.
Mathematical parameters and original input bytes remain. Existing v3/v4
records are read as recorded, without current proposal/receipt builders.
The downstream group, representation and exact splitting-basis information is
preserved. This follow-through requires receiving the actual changed attachment
set; the earlier direction approval is not retroactive acceptance of it.
