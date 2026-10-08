# Lattice research storage ownership audit

## Scope and finding

The completed three-preference live-agent pilot at source `9568c18e` exposes a
remaining storage defect in the lattice reconstruction. Ordinary input reuse
still becomes repeated permanent payloads in prepared tasks, run inputs,
calculation records and prepared independent checks. Independent product
readers and selection of only relevant history are useful, but do not by
themselves give the selected payload a single durable owner.
This is a failure to meet the reconstruction's storage target, not an observed
corruption of scientific evidence or a failed calculation in this pilot.

The audit covers only `WORK/lattice-preferences-ch0g7wns`: three completed
invocations, their prepared tasks/checks and local qualification records. It is
not a whole-project disk survey. No original evidence was deleted or relocated,
and no numerical reconstruction increment was received. The selected target
boundary is documented in the [lattice design](../design/lattice-proposer.md#selected-reconstruction-storage-boundary)
and [operating layout](../INSTALL_AND_OPERATE.md#lattice-research-storage-layout).

## Measured material

Before writing the audit JSON, 329 files contained 55,065,112 logical bytes
(52.514 MiB). Grouping exact byte identities gives 17,922,272 unique-payload
bytes (17.092 MiB) and 37,142,840 repeated-payload bytes (35.422 MiB). These
figures are not a safe-deletion or filesystem-space-reclamation estimate.
Distinct scientific representations and required recovery records must not be
discarded merely because some of their bytes repeat.

| Material | Files | Logical bytes |
| --- | ---: | ---: |
| Prepared lattice tasks | 42 | 9,213,546 |
| Run inputs | 42 | 9,213,546 |
| Research products, including copied calculation inputs | 94 | 9,692,914 |
| Prepared checks, not yet executed | 75 | 12,402,778 |
| Host sessions and recovery records | 9 | 11,455,876 |
| Other run records | 33 | 142,537 |
| Local controls and logs | 34 | 2,943,915 |

The largest exact-byte repetitions are:

| Payload | Bytes each | Copies | Bytes beyond one copy |
| --- | ---: | ---: | ---: |
| Complete category view | 1,939,755 | 13 | 23,277,060 |
| Original complete presentation | 974,668 | 13 | 11,696,016 |
| Supplied physical interpretation | 40,004 | 16 | 600,060 |
| Exact-algebraic research helper | 34,161 | 15 | 478,254 |

For each of the first two payloads, copies occur in three prepared lattice
tasks, three run input sets, three calculation input sets and four prepared
checks. The category view and original presentation are distinct byte products;
this audit counts repetition of each independently, not their semantic overlap.
Literature retrieval was disabled in the matched pilot, so it provides no
measured PDF duplication result. The same task materialization path admits
selected PDFs and derivation files, which is why the ownership fix must cover
them too. Host transcripts have separate recovery requirements and are not
classified as disposable by this audit.

## Cause across the actual path

| Current boundary | Observed behavior | Responsibility to replace |
| --- | --- | --- |
| `lattice_task.freeze_task` | Receives every selected input as bytes and writes every payload into the new task. `read_task` requires those local files. | Ordinary task selection must retain the original material reference; independent packaging belongs to explicit export. |
| `lattice_program.Session.__init__` | Writes all prepared inputs again under the invocation. | Bind the selected immutable input version without duplicating its durable owner. Keep actual invocation recovery separate. |
| `lattice_research.ResearchRecords.record_research` and confined calculation | A needed private execution copy is returned and retained as another permanent input copy. | Keep isolated execution staging temporary. Bind retained immutable input; freeze an actual mutable input version once. Store new outputs and failure evidence. |
| `proposal_check_program.prepare_check_task` | Copies selected subject/reference payloads into another task; launching the check would snapshot them again. | Selected check input uses the same original scientific subject, without acquiring its own duplicate evidence archive. |
| `research_loop` feedback preparation | Correctly selects required program dependencies, but turns each back into bytes for another `freeze_task`. | Preserve selected references through feedback instead of reconstructing an independent archive each round. |

The root problem is an ownership decision embedded in the byte-only transport:
ordinary local reuse is treated as independent portable packaging. At each
boundary the original owner is forgotten, so the next container must own a new
copy. Removing one intermediate directory or replacing writes with hardlinks
would leave that logic intact. Copy-on-write can reduce physical duplication
where available but does not settle evidence lifetime, mutable-input isolation
or cleanup responsibility.

The predecessor fixes addressed real embedded-data and unnecessary staging
problems. They did not qualify this remaining whole-path ownership requirement.
The reconstruction should not inherit the full-snapshot interface simply
because existing recovery tests exercise it.

## Required replacement and qualification

Use ordinary durable product/material directories, selected bound references,
one writable inquiry workspace and adapter-owned invocation recovery. Reuse the
qualified framework source/environment. Keep theory proofs and numerical
state/measurement ownership outside lattice. Do not add a common database,
storage service, global cleaner, provider-dependent reader or hard dimension
filter on useful research.

The next bounded implementation spans task preparation, role input resolution,
calculation retention, selected checking and feedback. It must replace the
materialization responsibility and its consumers together, while preserving
scientific readers and source bindings. Required controls are:

1. Repeated references to a substantial original input add only records and
   genuinely new outputs in durable storage; temporary execution copies are
   separately accounted for and cleaned on success and failure.
2. Fresh research reads an earlier model, method and conclusion with its
   producer invocation/scratch unavailable. The required durable evidence
   remains available; removing or changing that evidence is still detected.
3. Replacing a draft, current brief or routing guide cannot change an older
   calculation/check subject. Input isolation also holds during concurrent use.
4. Actual host continuation preserves catalogue order, committed decisions,
   exact selected inputs and attachments without turning ordinary product reads
   back into invocation recovery. Retain the existing interruption controls.
5. A deliberate portable export reopens independently after the original owner
   becomes unavailable. Missing/corrupted required files prevent publication;
   failed preparation and cleanup cannot remove supplied inputs.

Qualification should include a real agent reusing an earlier scientific product
after the direct controls pass. No new physics result is required; useful
failures and alternative-phase evidence remain products. Numerical receiving
stays deferred and is not required for this storage unit.

## Current disposition

The report and target design complete the ownership audit, not its runtime
replacement. All three original pilot invocations reopen; eight recorded
program attempts pass selected product reads, and five check tasks preserve
their exact subjects. Those checks were prepared, not executed. The audit
demonstrates current duplication rather than claiming its removal.

The original pilot products, source revision, selected inputs and qualification
logs remain retained. Their outstanding consumers are this ownership
replacement's regression/receiving work and scientific review of the unverified
construction outputs. No task, snapshot or evidence copy is removed by this
documentation unit. Later retirement follows the established creator/receiver
lifecycle after the replacement and affected readers are qualified.
