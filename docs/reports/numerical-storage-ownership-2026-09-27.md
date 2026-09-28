# Numerical storage ownership and producer repair

The subsequent [history-storage audit](numerical-history-storage-audit-2026-09-28.md)
reproduces gaps in portable intake, unmeasured export and ownership transfer
that the qualification below did not cover. Its repair and validation supersede
the broader independence inference; the earlier measured scopes remain valid.

The repair removes redundant archive generation at its producers. One local
study retains its original scientific files across agent invocations; numerical
jobs receive their selected dependencies; collection refers to validated
original C output. The scientific model, solver, precision, result identities,
negative outcomes and comparison rules do not change.

The implementation follows the
[storage contract](../design/numerical-input.md#numerical-storage-ownership-and-continuation).
The scientific release remains unqualified. This is a storage and recovery
delivery, not a new autonomous benchmark result.

## Cause and resulting behavior

| Producer | Previous behavior | Current behavior |
| --- | --- | --- |
| Measurement preparation | Every previous observation entered the next calculation input, even without a scientific dependency. | Capture exactly the original records read for the selected sources, sector unions and MES bases. Preserve original bindings. |
| Agent continuation | Copy the whole numerical tree into each new invocation. | Keep one study owner, a small invocation ledger and one process-held writer lock. Earlier accepted views remain readable. |
| Historical state preparation | Copy retained ED/MPS archives through task staging into another study. | Retain checked owner references. Task staging can be removed after consumption; the original state owner remains required. |
| C input | Ordinary full copy for every state input. | An independent filesystem clone where supported, otherwise a streamed ordinary copy. No hardlink or symbolic link. |
| C collection | Copy the output tree and measurement-input catalogue into research storage. | Retain original C output and add only accepted study records and original provenance. |
| Interrupted publication | A file written before a failed checkpoint could make the original checkpoint unusable. | Publish complete files atomically; resume the accepted ledger and preserve unaccepted writes separately before reusing their names. |

Research history remains complete for the agent. Solvers receive physical and
numerical inputs rather than the research discussion. Measurements receive the
complete dependency closure of their selected states and derived sources.
This separation removes duplicated work without hiding unfavorable evidence.

`numerical_storage` owns only local locations, publication and writer lifetime.
Its location map is neither a new scientific identity nor an agent-visible
catalogue. Existing readers still validate the original evidence. Source loss
or mutation cannot become a successful collection. No content server, global
garbage collector, storage quota or scheduler is added.

Local references deliberately require their producer to remain available.
`export_numerical` is the explicit independent-transfer boundary: it retains
the complete accepted view and its dependencies, reopens it and publishes the
destination only after equality with the original public result. The ordinary
continuation path never calls it. C inputs also need independent lifetimes:
their tests remove or mutate the submitting file after preparation and verify
the accepted computation still uses its original bytes.

## Validation

On clean executable source `f258433f`, all 307 affected numerical job, study,
handoff and execution tests pass in 205.373 seconds with the complete numerical
runtime. The ordinary G0/G1 gate also passes on that clean source in
2,415.767 seconds, including its final native scientific kernel. After extending
the existing ED and native MPS modular consumer tests to use a continued study,
all 91 handoff tests pass again (18.494 seconds including the driver). The
controls cover:

- Actual ED/MPS calculations, retained-state measurements, MES and sector
  dependencies, C submission, reconnection and collection.
- A real worker-process interruption, concurrent-writer refusal, stale-view
  continuation refusal and successful takeover after process exit.
- Failed checkpoint publication after collection followed by collection of
  the same completed job; no replacement solve and no lost original output.
- Preparation failure without a partial published input directory.
- Independent export readable while the original state owner is unavailable.
- Native clone and forced ordinary-copy isolation, source deletion/corruption,
  history, complete failure accounting, report links and downstream feedback.

A separate native probe on the same executable implementation retains two MPS
and one C-computed MES result. With both the original study and original C pool
made unavailable, the independent archive reopens and a new worker successfully
measures entropy. The temporary test owners are restored before cleanup. Its
initial request incorrectly included an ED prefix selector in an MPS
measurement; that invalid probe input was corrected without a production change.

The paired four-dimensional producer probe repeats the original audit workload:
one complete ED solve, eight unrelated observations and three context-only
continuations. It is a storage regression, not a physical-model benchmark.

| Measurement | Original producer | Repaired producer |
| --- | --- | --- |
| Same selected measurement input before unrelated observations | 28,265 bytes | 23,296 bytes |
| Same input after eight unrelated observations | 75,301 bytes | 23,296 bytes |
| Text resources before / after | 5 / 13 | 5 / 5 |
| New state files from three continuations | Three state copies | Zero |
| Per-invocation continuation storage | Another numerical tree | 3,644 bytes of ledger/location data |

Two unchanged original completed studies reopen through the current public
reader, with 297 and 324 resources. This exercises retained C requests and
historical packaging as well as new generated fixtures. Their original ledger
and physical-input bytes remain unchanged; no solve, tensor contraction or
research-role launch is performed by this probe.

Initial failures are retained separately from passing qualification: they
exposed the missing calculation source closure, native HDF5 exclusive-create
semantics, sparse selected MES numbering, tests that intentionally forked a
writer, and frozen-attempt accounting. These were corrected before the passing
affected run. An explicit export now serves deliberate independent test forks.
Frozen analyses still require complete accounting of attempts and observations.
Final review moves writer acquisition before checkpoint reads, eliminating a
concurrent read during handover. The first follow-up suite had one stale test
expectation that attempted a policy-change check while the original writer
was still active; the corrected control checks policy rejection after closing
that writer. The final clean-source suite passes.

## Retention and receiving

Before the producer repair, the owned cleanup converted 935 duplicate files
to verified private filesystem clones and observed 163.63 GiB net free-space
recovery. It removed no scientific paths or content. Logical duplicate size is
not exclusive physical size. Verification reopened 179 C jobs and eight
studies containing 2,089 resources. The compact record is under
`WORK/numerical-storage-closeout-6izqt1bo`.

Repair scripts, passing and failing logs, producer measurements and original
reader results are retained under `WORK/numerical-storage-repair-mjrobekp`.
Disposable small test pools clean up their own outputs. Original research
roots, active C jobs, frozen source and the qualified shared environment remain
unchanged. The coherent clean source is `f258433f`; both qualification stages
return exit code zero. The source checkout is removed after its consumers finish; Git
retains the exact source and the compact logs remain. The ordinary gate run on
`d096dad0` was interrupted only after its passing focused stage to qualify the
subsequent ownership-order refinement instead. Separate pending MPS performance
edits are excluded.

Full-chain receiving should consolidate the shared `_clone_file` helper in
`resource_read.py` with its own file-backed task work. Both use private
filesystem clones with an ordinary-copy fallback. Numerical `copy_file`
serves existing path-valued C state inputs and explicit export; it does not
replace full-chain text-input work or require a separate storage service.
Neither session may remove an original owner while the other's local views
depend on it. Use independent export before transferring that lifetime.

## Full-chain receiving

The [receiver's independent qualification](storage-producer-review-handoff-2026-09-27.md#numerical-storage-receiving)
integrates the storage delta through `f258433f` with full-chain S4 on its working
source over `64e99a6e`. It consolidates the clone helper and passes 396 combined
controls (394 passed, two optional PDF skips), a continued-study comparison and
lattice proposer feedback path, original-result reads and native independent
export. Later numerical capabilities, local MPS performance changes and theory
increments are not part of that receiving. The receiver records the remaining
original-owner dependencies and the sender study outside its current comparison
capability. Receiving is local; no publication or historical deletion follows.
