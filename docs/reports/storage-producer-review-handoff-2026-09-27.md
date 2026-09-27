# Storage producer review and session handoff

This dated review hands demonstrated storage-generation problems to the
numerical and full-chain sessions and receives the bounded analogous review
from the theory session below. The principal defect is repeated materialization of
unchanged evidence and unrelated research context during ordinary operation.
End-of-work cleanup alone cannot resolve it.

This is an audit and implementation handoff. The full-chain correction and
the received numerical storage delta below are locally implemented and jointly
qualified. The subsequently authorized bounded historical cleanup is recorded
at the end. This is not a whole-project repair, authority for further deletion,
receiving of pending scientific increments, or release claim. No original
research evidence was deleted and no running computation was interrupted.
The existing [storage lifecycle](../INSTALL_AND_OPERATE.md#close-completed-work-without-retaining-every-working-copy),
[session responsibilities](../FULLCHAIN_PARALLEL_WORK.md#objective-and-allocation)
and scientific contracts remain authoritative.

## Sources and evidence

The original full-chain audit inspected `64e99a6e` with only ongoing
design/report/coordination changes. The full-chain follow-through below is a
local executable increment on that base, not a published commit. The inspected
numerical implementation and the executable probe use `b514f831`; its unrelated
coordination changes are excluded. The active numerical correction snapshot
was also inspected for the same input-copy operation, without changing it or
qualifying its other changes. Theory continues independently; observing its
storage policy is not an audit or acceptance of its latest scientific head.

`WORK` means the configured external `AUTOTQFT_WORK` directory. The existing
local audit root is `WORK/storage-audit-20260927-jfa9cssy`:

| Evidence | Scope |
| --- | --- |
| `data-depth2.tsv` | Complete directory census under the project data root |
| `large-numerical-files.tsv`, `large-numerical-summary.json` | File metadata for four dominant numerical roots |
| `audit-summary.json`, `REPORT.md` | Inventory, live-process observations, sampled content checks and limits |
| `producer_probe.py`, `producer_probe.json` | Reproducible four-dimensional generation/continuation control |
| `fullchain_storage_probe.py`, `fullchain_storage_probe.json` | Four-round registration comparison and actual private-clone controls |
| `proposal-category-copy-probe.json` | Read-only size comparison for one actual category-embedding proposal |
| `fullchain-tests.log`, `fullchain-tests.json` | Full-chain and shared-consumer regression results |
| `theory_receiving_probe.py`, `theory-receiving-summary.json`, `theory-receiving.log` | Complete original D(A4) through corrected category/task/two-worker consumers |
| `post-theory-tests.log`, `post-theory-tests.json` | Affected-consumer regression results after compact category serialization |

These are audit metadata and a small driver, about 5 MiB in total. They do not
duplicate scientific archives. Other sessions can read the same root directly;
no handoff copy is needed. Wider machine inventories remain local and are not
publication inputs. No credentials or personal configuration are required to
understand or reproduce the reported mechanism.

## Size findings and their limits

During the audit the data volume moved from approximately 861 GiB used / 43 GiB
available to 869 GiB used / 35 GiB available. Jobs continued writing throughout;
these are observations at different times, not an atomic census.

The complete work-root scan recorded approximately 681.2 GiB:

| Disjoint directory-name group | Allocated-block GiB |
| --- | ---: |
| `numerical-*` | 534.2 |
| `fullchain-*` and `lattice-*` | 72.4 |
| `theory-*` | 23.7 |
| Other names, scientific outputs and shared runtimes | 51.0 |

Names are grouping hints, not exclusive session authorship. The last group
includes 16.1 GiB of ring-proof evidence and shared Julia dependencies. Code
worktrees are much smaller than these working data. Non-project storage was also observed and is excluded from this project audit.

| Numerical WORK root | First GiB | Later GiB where resampled |
| --- | ---: | ---: |
| `numerical-autonomy-general-1pmiyw4m` | 148.6 | 151.1 |
| `numerical-strict-release-12e85l9p` | 134.6 | 138.3 |
| `numerical-autonomy-transfer-sc9pfgfh` | 81.3 | 81.3 |
| `numerical-autonomy-continuation-czbs56dt` | 31.2 | 31.2 |
| `numerical-autonomy-current-p43d7jwz` | 23.2 | 23.2 |

These five roots initially totaled 418.9 GiB. The first two grew by a combined
6.2 GiB between samples and had active numerical consumers. Their names, ages
and individual terminal jobs do not establish cleanup eligibility.

Directory totals use `du`/allocated-block accounting. APFS clones can share
physical extents; these numbers are not exclusive physical ownership or
reclaimable capacity. Numerical already performed verified private clone
coalescence: its `correction-transfer-private-clones.local.json` under the
strict-release root records 64 files, 82,779,394,432 logical duplicate bytes,
and free space rising from 1,439,883,264 to 83,000,709,120 bytes. That operation
predates this audit. Other clone records can overlap and must not be summed
as new deletion savings. Exact remaining physical savings are unmeasured.

## Confirmed generation mechanisms

### S1. A measurement carries the whole current catalogue

Owner: numerical methods, with full-chain receiving of the shared consumer.

[numerical_program.prepare_measurement](../../prototype/autotqft/realization/numerical_program.py)
selects the binary source frames, but its text payload also serializes all
current plans, runs, selected ledger collections and non-input/non-history
resources. [numerical_jobs.measurement_identity](../../prototype/autotqft/realization/numerical_jobs.py)
already identifies the request, physical sources and selected scientific
dependencies more narrowly. Execution storage still receives the broader
catalogue, and collection retains that payload again as `measurement-input.json`.

The four-dimensional probe performs one solve and eight local observations.
An independently requested entropy measurement has the same scientific
identity before and after those observations, while its prepared payload grows
from **28,270 to 75,306 bytes** and its resource count from **5 to 13**.
This is reproduced over-inclusion, not merely an old temporary directory.
As measurements accumulate, repeatedly embedding their full catalogue can
make aggregate stored inputs grow quadratically.

Use the actual dependency closure in the existing execution path. A local
measurement, an MES/action comparison, a sector union and an ordered transport
path have different required dependencies; reducing the payload must preserve
each one's original source and precision/coverage evidence.

### S2. Research continuation materializes the entire preceding study

Owner: numerical methods for `Session`/task preparation; full-chain for the
callers and history/exposure boundary.

[numerical_program.Session](../../prototype/autotqft/realization/numerical_program.py)
uses `copytree` on the complete preceding numerical directory when restoring a
research context. `prepare_task` first copies historical arrays into task
frames; fresh session initialization can copy those frames into history again.

Three context-only continuations in the probe perform **zero new scientific
operations**, but each materializes another complete **59,727-byte** numerical
tree. The repeated array hashes agree. If retained history size at turn i is
B_i, the current snapshots retain the sum of B_i. Constant history costs grow
with invocation count; steadily growing history can cause quadratic aggregate
storage. No exponential-growth claim is made.

Preserve immutable prior research and new decisions without rematerializing
every old payload. A normal same-study continuation is distinct from a
deliberate portable export to another machine. Original failed attempts,
analysis provenance, source identity and target-exposure history must survive.

### S3. Every execution stages private arrays; collection adds another copy

Owner: numerical methods, inside existing C preparation and collection.

[LocalExecution.prepare](../../prototype/autotqft/realization/numerical_execution.py)
streams each supplied file into a separate frozen job input.
[StudyJob._retain_collection](../../prototype/autotqft/realization/numerical_jobs.py)
copies completed producer output into the receiving study. The original pool
output remains; subsequent continuations can duplicate the collection again.
Successful measurement output itself need not contain another state archive:
the sampled measurement's large cost was its staged input.

In one pool, 184 staged array files correspond to 66 distinct recorded
SHA-256/length bindings: **46.74 GiB total versus 8.87 GiB distinct contents**.
The 37.87 GiB difference is repeated logical input data, not promised physical
recovery. One 1,430,489,642-byte state appears in fourteen staged inputs; two
actual files were streamed through SHA-256 and matched the recorded binding.
This audit did not hash every archived file.

Independent job lifetime and mutation isolation are valid requirements. They
do not inherently require another physical copy per measurement on the same
host. Existing clone recovery shows one possible local representation; it is
not by itself a repair of the overbroad payload or continuation model. Avoid
writable hardlink aliases. Reconnection currently validates frozen files, so
deleting staged inputs behind existing receipts is not a valid remedy.

### S4. Full-chain handoffs repeatedly materialize unchanged research inputs

Owner: full-chain integration; theory co-reviews category meaning if affected.

[prepare_construction_task](../../prototype/autotqft/realization/construction_research.py)
imports the previous input catalogue and research material.
[prepare_feedback_task](../../prototype/autotqft/realization/study_handoff.py)
carries forward the received manifest.
[freeze_task](../../prototype/autotqft/realization/lattice_task.py) writes every
resource, and [lattice proposer session initialization](../../prototype/autotqft/realization/lattice_program.py)
writes the prepared inputs again. Hash bindings identify content but do not
prevent repeated physical storage across task, role and feedback directories.

`WORK/fullchain-candidate-evolution-zaaka4nb` contains 10.6 GiB, of which about
10.1 GiB is JSON. One content-named 35.6 MiB history file occurs 24 times; its
first and last files have equal actual hashes. The whole directory was not
content-deduplicated by this audit. Identical basenames alone are insufficient:
some `retained-identity_kernel.json` files correctly describe different inputs.

A subsequent read-only check also found a 26,383,359-byte `proposal.json`
embedding the same complete category as its 26,125,552-byte task input. This
is a distinct repeated-serialization path: a new revision generates a different
proposal file containing another full category, so file-clone reuse alone does
not remove it.

Keep the lattice proposer's permitted scientific information accessible while
simplifying its storage. Storage reduction must not become outcome-biased
selection, truncation of research history, or a restriction on which category
structures the agent may investigate.

## Full-chain correction and qualification

The full-chain session first corrected S4 at the existing resource reader/writer
and task producers. Numerical S1-S3 receiving is qualified separately below.

1. Construction imports reuse an existing resource with identical bound bytes
   and representation instead of adding another `history-...` alias. Mutable
   history indices retain their previous bytes separately when their feedback
   is updated. Original claims, failed attempts, input contexts and dependency
   bindings remain readable; there is no outcome-based pruning.
2. [The shared resource owner](../../prototype/autotqft/realization/resource_read.py)
   carries an in-memory source hint with captured bytes. Task preparation and
   lattice proposer, independent-check and comparison session writes use private
   filesystem clones for unchanged large local inputs when supported. A clone
   must match the captured bytes; a stale/missing source hint falls back to those
   bytes. Small or newly generated data use ordinary exclusive writes.
   Source hints are not serialized, exposed as model paths or used as evidence
   authority. They do not replace public reopening of actual bound files.
3. All retained files remain ordinary independent files, with distinct inodes
   and link count one. A task/run can move or outlive its origin. No writable
   hard-link sharing, symlink resolution, external object directory, global
   cleanup service, new artifact schema or scientific access gate is introduced.
   Independent storage does not remove original-proof or provenance dependencies
   required by the existing scientific readers.
4. Reusable-program recall now recognizes research records in authorized input
   resources without requiring a generated history filename. Otherwise removing
   a redundant alias could hide a previously supplied program from the lattice
   proposer. A dedicated regression covers this consumer.
5. New DSH proposal revisions use `category_resource` to bind the complete
   existing category input instead of embedding it again. The existing manifest
   and public original-category checks still apply. Historical embedded views
   are checked on read, including conflicting embedded and referenced targets;
   their original records are not rewritten. The independent single-proposal
   assembly helper can still include category data when it has no prepared task.

Applying only this representation change in memory to the actual large proposal
reduces its serialized size from **26,383,359 to 178,011 bytes**. The complete
26,125,552-byte category remains a readable bound input. This is a read-only
size control, not a migration of the historical file or a disk-recovery claim.
New-revision controls verify the small record and continued full-category reads;
adverse controls reject changed resource names, bindings and historical views.

The four-round registration probe compares the original `64e99a6e` registration
function with the corrected function using the same current public readers and
snapshot writers. The supplied reference is 229,376 bytes. These are **logical
catalogue bytes**, not physical allocation or disk-space recovery:

| Round | Prior catalogue bytes | Corrected catalogue bytes | Prior / corrected registrations of the unchanged reference | Retained principles in both |
| --- | ---: | ---: | ---: | ---: |
| 1 | 463,033 | 233,397 | 2 / 1 | 1 |
| 2 | 472,129 | 241,378 | 2 / 1 | 2 |
| 3 | 484,231 | 252,365 | 2 / 1 | 3 |
| 4 | 499,338 | 266,357 | 2 / 1 | 4 |

Claims, decisions and dependency bytes agree across the comparison. Each
variant preserves its own exact original principle records. Newly recorded
principles correctly bind their actual input manifest, so their origin bindings
need not agree across differently prepared catalogues. The corrected path made
eight successful native private clones representing 1,835,008 logical bytes;
this records storage reuse, not independently measured exclusive-byte savings.
All temporary probe fixtures were removed.

The final selected suite ran **258 tests: 256 passed and two optional PDF
renderer/confinement controls skipped**. It covers the resource writer,
construction research, lattice proposer, independent checks, research tools,
category handoff, study handoff, historical category-view consumption and
persistent numerical jobs. Its final results are retained in
`fullchain-tests.json` and `fullchain-tests.log`.

The integrated storage control includes a real four-dimensional ED solve, an
explicit operational nonresult, target-aware comparison and a lattice proposer
`continue` response. It checks original-byte preservation, target-context
exclusion from numerical inputs and independent reopening after deletion of
the test's upstream copies. Four construction continuations keep every version
and failed research record. Additional controls cover local clone operation,
unsupported-clone fallback, mutation isolation, move/delete lifetime, stale
source hints, existing-file protection and rejection of damaged current evidence.
These are deterministic public-interface integration tests, not a new live-LLM
scientific campaign, phase identification or an acceptance of later numerical
increments. No production run or original evidence was removed.

The subsequent numerical S1-S3 receiving is recorded below.
On filesystems without private clone support, flat snapshots still consume
ordinary copy space; no cross-filesystem deduplication is claimed. Historical
duplicates are unchanged and require the separate creator-owned lifecycle
review before any cleanup. This correction creates no source/environment copy
and adds only the small probe driver, summary and test log to the existing
audit root.

## What has not been established as defective

The sampled large ED archive contains eight `complex128` states with shape
`(10518300, 8)`, `float64` energies and `int64` physical coordinates. It does
not store a Hamiltonian matrix. This explains that individual archive's size;
the confirmed amplification is its repeated materialization. This observation
does not certify every producer format or justify every research allocation.

The 15.9 GiB `lex-minimality.lrat` file is original proof evidence. Its size
does not establish redundant generation or authorize deletion. The bounded
theory handoff below found no read-side writes on the selected complete path;
this does not qualify every theory producer or long research history.

All three active sessions have the existing creator-owned storage policy.
The implementation gap is that immutability, execution isolation and readable
history have repeatedly been represented as complete new directory copies.
A still-active episode can therefore accumulate substantial duplication before
an end-of-work cleanup boundary is reached.

## Theory handoff receiving and compact category inputs

Theory report commit **376c2676** records its bounded review of **6eb70211**
in `docs/reports/theory-incremental-receiving-2026-09-24.md` and the linked
`p1r-release-target-review-2026-09-21.md`. Its original evidence and small driver
remain in their existing locations; no report, archive or environment copy is
needed for receiving. The handoff establishes no theory-side storage defect
in the selected complete D(A4) read/export/method path. Repeated task and worker
snapshots are the existing full-chain S4 responsibility.

The concrete additional finding is formatting overhead in the generated
category view. The full-chain task producer now stores this complete JSON
value compactly. The shared display formatter is unchanged: exact `json_path`
reads still return indented, paginated values and the complete resource's byte
binding. No original archive, earlier task, hash or proof is rewritten.

An independent receiver control on **64e99a6e plus the local S4 correction**
reopens the same original rank-14, maximum-multiplicity-2 D(A4), selects it
through the receiver's existing retained-method interface, repeats public
export, prepares a lattice task and instantiates two actual lattice workers.
Both workers read all 14 resources completely through the public paginated
tool, and selected exact N/F/R values through JSON navigation. The complete
497 N /62,317 F /539 R, unknown identity and all seven original files agree.
Read/export/selection produces no writes; construction, verification and
backend launch are forbidden during the probe.

| Representation | Sender's measured task | Corrected receiver task |
| --- | ---: | ---: |
| Complete `category.json` bytes | 14,250,654 | 5,557,874 |
| Task, or each worker's independent input snapshot, bytes | 19,880,700 | 11,187,919 |
| Raw resource pages per worker | 2,493 | 1,406 |

Compact encoding removes **8,692,780 formatting bytes** from the same decoded
category value; the smaller manifest byte count accounts for one further byte
per task. These are logical bytes and page counts, not exclusive physical
allocation or recovered disk capacity. The original archive and task bytes
remain unchanged during reads. Every temporary consumer is removed after the
control; only the small driver/log/summary remains in the existing audit root.

After this change, **260 affected tests run: 258 pass and two optional PDF
renderer/confinement tests skip**. The selection repeats the preceding 258-test
suite with the added compact-input navigation control and real-category
interpretation/read control. It includes historical embedded-category
consumption, reference integrity, private snapshots, actual small numerical
jobs and comparison/feedback. This is deterministic consumer qualification,
not a live-model campaign or full release gate.

This receives the bounded storage finding and implements its full-chain
serialization follow-through. It does not accept theory's later executable
increments, replace its checkpoint, or count as theory's independent review
of the local full-chain changes. Theory's review of the committed correction
remains separate; subsequent numerical S1-S3 receiving follows below.

## Numerical storage receiving

The receiver accepts the **storage delta from 38a8aa56 through f258433f**,
with sender handoff **68a7613c**, into its working change over **64e99a6e**.
The sender's [ownership report](numerical-storage-ownership-2026-09-27.md)
retains its own qualification. This is a scoped integration, not receipt of
the sender's entire branch, earlier pending numerical capabilities, its new
uncommitted MPS performance work, or later theory changes. The receiver keeps
its own checkpoint and appends a new ledger event through the formal writer.

The reviewed implementation addresses S1-S3 together:

- Measurement preparation records the selected evidence dependency closure,
  including original sector and MES records. Solves carry physical model,
  policy and selected state inputs. Unrelated observations and the research
  discussion are not duplicated into every C calculation.
- Continuation uses the original study with a new invocation checkpoint. One
  process-held writer lock and atomic publication preserve accepted views;
  recovery keeps unaccepted writes separate and can collect an already
  completed job without another solve.
- Local history and collected results reference their original state/C owners.
  Input staging can be removed after consumption; those original owners remain
  required. C input snapshots and explicit exports have independent lifetimes.

The shared `resource_read._clone_file` implementation is consolidated with
the full-chain byte-snapshot writer; numerical path-valued inputs and exports
use its streamed-copy fallback. No second clone implementation, storage service,
quota, scientific stopping rule or owner-independent lifetime is inferred.
Conflicts retain the receiver's current scientific validators and numerical
capabilities; they do not import unrelated modular-comparison or MPS changes.

### Receiver validation

On the combined working source, **396 tests run: 394 pass, zero failures or
errors, and two optional PDF renderer/confinement tests skip** (181.144 seconds).
The selection covers numerical execution, jobs, study/program/handoff,
construction research, lattice proposer, independent checks, category handoff
and shared resource readers. Initial test selection also named a nonexistent
standalone report-test module; that loader error was corrected. The final suite
passes, and report generation is exercised by the continuation controls.

The full-chain storage control now actually hands an unfinished numerical
study to a new worker before freezing its analysis. Its small real ED result
and explicit operational nonresult reach comparison and lattice proposer
feedback with original evidence intact and no target-side context in numerical
resources. The resumed invocation has no new numerical tree. Independent
full-chain task snapshots remain readable after their temporary predecessors
are removed.

| Receiver control | Observed result |
| --- | --- |
| Same measurement, before / after eight unrelated observations | 23,299 /23,299 input bytes; five /five text resources; same measurement identity |
| Three context-only continuations | One unchanged 59,896-byte study; zero new state files; 3,648 bytes per invocation |
| Actual JSON-RPC worker processes | EOF and explicit shutdown release the writer; the second process measures the unchanged original state and freezes one shared study |
| Native independent export | Two MPS states and one C-computed MES; exported view reopens and entropy is measured with both original study and C pool unavailable |
| Original completed studies | 297 resources from an original numerical study and 13 from an original full-chain study reopen without backend launch or changed ledger/model bytes |

Existing controls also cover selected source loss/corruption, repeated-source
measurement paths, sector/MES attribution, concurrent writers, process loss,
failed checkpoint publication and native/ordinary-copy isolation. These are
deterministic integration controls, not a new live-LLM scientific campaign or
the full release gate.

One sender study (`case-005`) contains a later `modular_s` measurement-comparison
request which the receiver's prior and current comparison schema do not accept.
The identical `read_derived` and `compare_measurements` implementations on the
receiver base establish that this is a pending capability boundary, not a
storage regression. That study is not counted as received. Its failure and
schema comparison remain recorded; the storage fix does not bypass validation
to accept it. Receiving those earlier numerical capabilities remains separate.

The compact receiving evidence is under
`WORK/numerical-storage-receiving-cdwdmrzu`: exact integration/source bindings,
initial/final test logs, a four-dimensional producer probe, native export
probe and original-result controls. No checkout or environment copy was made.
Temporary probe owners and test jobs clean up at their existing boundaries;
original research roots, C pools, theory evidence and the shared runtime are
unchanged. This receiving is local and unpublished. It authorizes no historical
deletion: a consumer must release its original-owner dependency or first use
`export_numerical` and verify that independent export.

## Owner actions and execution order

| Priority / owner | Concrete next work | Required delivery |
| --- | --- | --- |
| P0 / Numerical | S1-S3 storage delta through f258433f is locally received above. Review the shared-consumer integration before its publication. | Preserve selected dependencies, original owners and independent C/export lifetimes; later numerical science/performance delivery remains separate. |
| P0 / Full-chain | S1-S4 combined receiving is qualified above. Keep this coherent correction separate from pending research-flow implementation and theory increments. | Publish only at an authorized node; retain the stated source, consumer checks and remaining lifetime dependencies. |
| P1 / Theory | The requested bounded audit is complete at 376c2676 and its findings are received above. Review the eventual committed full-chain correction at affected category consumers. | Preserve the scoped no-finding result and original evidence; no new theory executable repair or proof rerun is justified by this control. Later scientific increments retain their own receiving. |
| After producer qualification / Each creator | Classify old staging against remaining consumers and recover storage where authorized. | Original retained evidence, required runtime/source, validation, remaining readers and temporary disposition in the existing handoff. |

Numerical and full-chain changes can proceed at their existing ownership
boundaries with a declared shared-interface handoff. Theory development remains
separate; this audit does not require freezing unrelated scientific work or
mixing theory changes into a numerical/full-chain PR. Use the existing
[publication boundary](../FULLCHAIN_PARALLEL_WORK.md#pr-scope-boundary).

The design target is one stable identity for an original scientific object,
controlled access to its required bytes, and new records for actual new work.
It is not a prescribed content-store service or a universal one-copy rule:
an independently durable remote job or selected portable export may require
another copy. Justify such copies at that boundary. Keep evidence ownership,
job input lifetime and agent checkpoint state distinct. Do not introduce a
global garbage collector, extra storage admission system, arbitrary output
quota or scientific stopping rule to compensate for unnecessary copying.

## Receiving checks

Use small ED and representative small native MPS fixtures. Measure newly
written bytes, retained unique contents and required copies separately; on
copy-on-write filesystems also distinguish directory totals from physical
allocation. The existing four-dimensional probe is a defect reproduction,
not a permanent scientific size recommendation.

| Boundary | Acceptance evidence |
| --- | --- |
| Measurement dependencies | Unrelated earlier observations do not enlarge a fixed measurement's execution payload. Selected MES, sector-union and ordered repeated-source dependencies remain complete and correctly attributed. |
| Continuation | Repeated context-only turns add no new full scientific payload copies unless a declared isolation/export boundary requires them. New observations add their data and necessary metadata without recursively storing all predecessors. |
| Execution and collection | Two measurements reuse the same original state safely; a repeated submit/collect retains the same job identity and does not rerun the solve. Failed/partial results and native convergence evidence remain available. |
| Evidence integrity | Missing or corrupted required artifacts are still detected at reuse/collection boundaries. Mutation of one writable consumer cannot alter frozen input or another completed record. Cached bytes do not resurrect lost evidence. |
| Lifetime | Accepted numerical work remains independent of agent/network/provider lifetime. Original and continued studies reopen through public readers, including after a specifically retired disposable staging copy. |
| Scientific semantics | Values, states, selected-source identities, precision/coverage, measurement conventions and original negative/unresolved outcomes agree. Retain binary64/complex128; no lossy storage substitution. |
| Role exposure | Lattice research retains its permitted category/construction context. Numerical access remains restricted to its declared physical/research/history inputs; shared storage grants no broader visibility. |
| Whole path | A bounded ordinary task-to-numerics-to-comparison-to-lattice-feedback continuation demonstrates correct transport and storage behavior. Label developer-directed controls separately from autonomous scientific E2E evidence. |

Reproduce the original producer control from the audited numerical checkout
using the already qualified local numerical environment:

```sh
env PYTHONPATH=prototype OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  "$AUTOTQFT_PYTHON" -B \
  "$AUTOTQFT_WORK/storage-audit-20260927-jfa9cssy/producer_probe.py"
```

The driver creates and removes only its own tiny temporary fixtures; rerunning
it replaces its small diagnostic JSON. Preserve the original recorded counts
in this report when comparing a corrected implementation. The audit ran this
control successfully, with one four-dimensional solve, eight local observations
and three context-only continuations. That original reproduction did not qualify
a repair. The full-chain correction and its later tests are reported separately
above; no live-LLM campaign, production-size run or full release gate is claimed.

## Handoff disposition

Retain the small audit root and its probe until receiving is complete. Reuse
the existing qualified numerical environment; its location beneath an older
work root does not make it disposable. Large original state/proof archives,
live pools and other sessions' frozen sources remain unchanged. The receiver
should record its actual accepted commit, checks, remaining consumers and
temporary disposition in the existing task/report record. Full-chain S4 is
locally implemented and qualified above. The numerical storage delta through
`f258433f` is also integrated and consumer-qualified above; its other scientific
increments and local performance work remain separate.
The bounded theory audit is received above, including its compact-encoding
finding and independent full-chain consumer check. Review of the committed
full-chain correction and later theory scientific increments remains separate.

## Authorized historical cleanup

The user subsequently authorized cleanup after review of the numerical working
handoff following `68a7613c`. That handoff confirms all 27 receiver source
bindings and reports 150 additional passing resource/job/export controls. It
requests no implementation correction and retains the explicit original-owner
lifetime boundary. The full-chain receiving source is unchanged by this cleanup.
This authorization does not expand scientific acceptance to the pending
numerical capabilities or performance edits.

The local operation record is `WORK/fullchain-storage-closeout-f7aeu6f0`.
It retains the scoped plan, exact file hashes, per-file operations, source
disposition and public-reader checks. No new source snapshot, environment,
scientific solve or model call was created.

| Operation | Result |
| --- | --- |
| Inspect full-chain/lattice work roots | 82 roots considered; roots with open consumers or nonterminal C jobs excluded, as were source/runtime/credential locations |
| Coalesce identical retained files of at least 1 MiB | 7,296 private clones: 7,103 JSON, 134 NPZ and 59 HDF5 files, using 198 unchanged source files |
| Logical duplicate content | 42,920,971,693 bytes, approximately 39.97 GiB; not a measurement of exclusive physical savings |
| Final file integrity | Every source and target SHA-256 checked; target path, size, mode, modification time and independent single-link regular-file ownership preserved; no temporary clone files remain |
| Public-reader qualification | All 133 reads pass before and after, with identical returned evidence: 62 tasks, 31 lattice runs, 35 C jobs and five numerical studies |
| Completed source copies | Initial removal was reversed after CLI startup exposed shared runtime links; both original checkouts and pinned dependencies are retained |
| Retained scientific artifact paths removed | Zero |

The observed available volume space increased from approximately **196.28 to
209.97 GiB**, a net **13.69 GiB** during this operation. Other sessions were
writing concurrently, so this is a volume observation, not an exclusive extent
accounting claim. Prior numerical cleanup is not counted again. APFS directory
totals can still count the same shared blocks more than once; the remaining
`du` total does not imply that these copies occupy separate physical storage.

The initially retired checkouts were
`WORK/fullchain-blind-receiving-__aghpi6/source-c770` at `c7706ff2` and
`WORK/fullchain-hypothesis-research-5tj3olrk/source-origin` at `f5d87bfd`.
Both completed qualification records, clean Git state, main reachability and
ignored generated-file inventories were checked. No process, open-file or live
terminal consumer used either source. Both original source paths were made
unavailable while rerunning all 133 public reads; only after their identical
success were the checkout copies and generated dependencies removed. These
reader controls did not test cold startup of the shared DSH runtime; the
subsequent publication check exposed the omitted runtime dependency below.

The five numerical rereads include the original blind and hypothesis-assisted
studies, candidate-evolution feedback and the later post-60 study. They neither
recompute states nor promote prior finite-size evidence. Read-only process
inspection required by C is allowed; scientific backend launches are forbidden
by the local verification driver.

Original numerical study/C owners, retained category/proof evidence, active
theory and numerical sources, ongoing calculations and the qualified shared
environment are deliberately retained. This includes the unreceived numerical
`case-005` capability and the original ring proof. File coalescence preserves
their independent lifetimes; it does not authorize deleting owners of local
views. Further deletion requires ending the consumers or validating an
independent export. Current producer repairs prevent the demonstrated new
duplication paths; this bounded historical cleanup does not claim zero remaining
duplication throughout the project.

### Runtime dependency correction during publication

The publication CLI E2E found a real omission in that cleanup: the shared DSH
runtime kept its `.pnpm` location and `cordis-plugin-loader` package linked into
generated dependencies under **both** removed source copies. Clean Git state,
no active source consumer and successful scientific reopening did not establish
that the shared executable environment was independent. Python scientific reads
passed while cold CLI startup could not import its packages.

Both exact source commits (`c7706ff2`, `f5d87bfd`) and their pinned dependencies
were restored from reachable Git and the existing offline package cache. Cold
DSH startup passes again. No new package version, scientific artifact, local
authentication or remote configuration was introduced. Both restored checkouts
must remain until those runtime dependencies have a separately qualified owner.
The earlier removal records remain in the local audit as the actual history;
`runtime-owner-restoration.json` records their corrected disposition. The
13.69 GiB figure above is the earlier observation, before restoring the runtime;
it must not be described as the final net saving after this correction.

Before removing a checkout, check incoming shared-runtime dependency links and
exercise the executable's cold startup as well as scientific readers and live
processes. Keep a required runtime owner even when its source work has ended.
This is part of the existing creator/consumer lifetime rule, not a new storage
manager. Exact publication-head CLI checks qualify the restored environment
before publication; their detailed results are recorded below.

## Isolated publication qualification

The storage-only branch starts from published main `a115350a`; it does not carry
unpublished theory/DSH changes, parameter-search design, the pending research-flow
audit or later numerical science/performance work. Numerical producer commits
`d096dad0`, `83555766` and `f258433f`, with handoff `68a7613c`, supply S1-S3;
full-chain integration supplies the shared snapshot writer and S4 consumers.
Original contributor identity is preserved. The published ledger prefix remains
unchanged; selected storage events are replayed through its existing writer.

Qualification uses `WORK/storage-publication-aa5tv2fm`, the shared numerical and
DSH runtimes and a single isolated source checkout. The implementation files
match the independently received storage bytes; only publication scope and
reporting differ from that combined receiving snapshot.

| Check | Result and scope |
| --- | --- |
| Affected Python consumers | 396 tests in 174.897 seconds: 394 pass, two optional PDF renderer/confinement controls skip. Includes actual small ED/MPS, source integrity, original owners, recovery, export and comparison/lattice feedback. |
| Real DSH CLI composition | TypeScript build passes; 77 of 78 controls pass in 142.34 seconds, with one optional graphical-PDF control skipped. Real CLI, bundle and Python workers use scripted models, not a live autonomous research campaign. |
| Selected measurement dependencies | One four-dimensional solve and eight unrelated observations leave the identical selected measurement input at 23,296 bytes and five text resources. |
| Same-study continuation | Three context-only invocations add zero state copies; the original study remains 59,886 bytes. |
| Actual worker process exits | EOF then shutdown across two JSON-RPC processes releases the writer, preserves the original state and permits subsequent measurement/analysis. |
| Independent native export | Two native MPS and one C-computed MES remain reusable with both original study and C pool unavailable. |
| Original scientific studies | The two receiving studies reopen with 297 and 13 public resources, unchanged original bindings and no backend calculation. |
| Publication hygiene | Lifecycle and ledger validation, privacy self-test, local links and intended outbound-diff checks pass. The native Git hook runs the required development gate on the exact clean commit; the PR records its outcome. |

The initial CLI run exposed the local runtime-owner cleanup omission described
above; the retained failing log is not discarded or counted as a passing run.
After restoring both exact dependency owners, cold startup and all nonoptional
CLI controls pass. No repository implementation change or weakened assertion
was needed to resolve that setup failure.

These controls qualify storage and transport, not new phases, autonomous
construction performance or scientific release readiness. Original study/C
owners remain necessary for local views; use and validate independent export
before transferring their lifetime. No auth file, provider setting, raw run
archive or cleanup script is included in the PR. The isolated publication
checkout is disposable after its consumers finish; compact qualification records
remain in the work root, with original scientific inputs untouched.
