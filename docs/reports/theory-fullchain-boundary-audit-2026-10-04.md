# Theory-to-full-chain boundary audit — 2026-10-04

## Decision and scope

The received complete-category reader and mathematical operations remain useful
and qualified at their recorded scope. The entire downstream chain has **not**
yet achieved the reconstruction boundary: selected-category routing, retained
target comparison and lattice feedback still inherit producer-era obligations.
Do not describe the completed reader receiving as completion of that chain.

This audit examines the active full-chain working source based on `3fd8be078`,
including the selected theory delivery received at `f2a2269f` through
`309aa42c` / `9c9faf09`. That source includes uncommitted lattice reconstruction;
the base commit alone does not identify the audited code. Selected source
digests and probes are retained in
`WORK/theory-fullchain-boundary-audit-FjVumMwf`. The audit changed no production
code. The theory owner was at `b0a39b577`, a subsequent planning-only commit.
The earlier [receiving qualification](theory-reconstruction-followthrough-receiving-2026-10-04.md)
retains its scope; this report extends the audit through downstream consumers.

The traced path is:

```text
category research / complete supplied data
  -> exact complete proof and optional recorded construction information
  -> selected category / category view / optional TQFT interpretation
  -> lattice research and selected candidate
  -> physical-only numerical input and observations
  -> separate target comparison
  -> lattice research feedback or continuation
```

The audit follows actual inputs and readers, including `category_handoff`,
`lattice_task`, `study_handoff`, `research_loop`, the operator adapter and the
scientific-file feedback join. It distinguishes original evidence obligations
from live producer requirements. It does not repeat a complete mathematical
kernel audit, native-host release qualification or autonomous-model evaluation.

## Confirmed findings

### 1. Selecting one category still requires unrelated run evidence

[category_handoff.py](../../prototype/autotqft/realization/category_handoff.py)
implements `select_category(category_run=..., validation=...)` by first calling
`inspect_category_run()` for the entire run. That inspection reopens every
positive result, requires the current research-program registry and, when
present, validates the DSH run-accounting document. Only afterward does the
selector choose the requested validation. Full-run inspection is a legitimate
operation; making it a prerequisite for selecting one complete product is the
boundary defect.

A real theory Worker produced two completely proved categories. With the
second, unselected proof temporarily moved away, the first proof still passed
the public evidence reader. Selecting validation 1 and preparing its lattice
task both failed with `A required category-run artifact is missing.` Restoring
the unselected proof restored success. The selected proof bytes never changed.
An independent control retaining both proofs but omitting the live research
registry also rejected the recorded selection.

This affects continuing research, not just an inventory command:
`study_handoff._candidate()` resolves the same run selection again at later
numerical/episode joins, and `research_loop` carries the original category-run
selector forward. Unrelated producer state therefore remains a downstream
dependency after the useful category has been identified.

There is an associated static dependency: `category_handoff` eagerly imports
`search.programs` and `search.programs.validate`. In a fresh process with
research imports excluded, the complete-product export succeeds, but even
`select_category(category_root=...)` fails while importing the adapter. This
is an independence control, not a claim that the installed repository currently
lacks these modules. It shows that the direct route still inherits unnecessary
research implementation dependencies.

**Required change:** keep full-run inspection available for its own purpose.
Resolve a selected occurrence through its original selection/proof bindings,
then pass the independent category product onward. Other research outcomes and
host accounting remain explicitly selected provenance, not validity or
continuation prerequisites. Full-chain owns this selector and routing repair;
theory co-reviews the selected occurrence's necessary evidence join.

### 2. Retained target identity includes today's rendered reader description

[category_input.check_category_input](../../prototype/autotqft/realization/category_input.py)
separates construction context, then requires canonical equality of the rest
of the old and newly exported category views. That remainder includes
`read_boundary.reopen` and `read_boundary.scope`, alongside actual scientific
data and proof references.

An actual lattice Worker submitted a candidate using a real proved category.
Reopening that candidate succeeded. An evolution control changed only the
current export's reader name to `autotqft.evidence.category.read`, or only its
reader-description sentence. Original proof, category input, candidate and
their bindings stayed unchanged. Both `reopen_proposal()` and
`candidate_inputs()` then rejected it as a different target.

This is a reproduced interface-evolution defect, **not** evidence that an
already published archive currently contains those particular changed strings.
It explains how a harmless reader refactor can obstruct an otherwise valid
candidate, its numerical handoff or its feedback. Construction-context prose
already has more appropriate treatment; the outer view still acts as an
accidental protocol lock.

**Required change:** preserve the original bound input bytes and compare the
scientific subject, original proof and applicable mathematical conventions at
their owning boundary. A regenerated explanatory view is not category identity.
Do not solve this by accumulating tolerated wording variants or weakening
original-artifact checks. Full-chain owns the exported-view consumer; theory
co-reviews which scientific assertions require rechecking.

### 3. Candidate feedback still uses the producer archive as its required input

The independent [candidate reader](../../prototype/autotqft/lattice/products.py)
works without a Worker, target or task. The actual feedback path nevertheless
runs through `candidate_inputs()` → `reopen_proposal()` → `lattice_checkpoint()`
and requires `worker/ledger.json`, the original task and recorded research
prefix. Even the new `prepare_scientific_feedback()` join uses this path.

With the candidate's model, source, proposal, task and complete category proof
intact, moving only the probe-owned Worker directory left the selected candidate
reader working but made feedback preparation fail with
`Missing research artifact: worker/ledger.json`.

This is a confirmed **unfinished caller cutover**, not a newly introduced
regression in the independent reader. Complete invocation inspection and
interrupted-session recovery legitimately require their ledger. Reading a
selected candidate and assembling a fresh scientific feedback context should
not inherit that entire responsibility.

**Required change:** carry the selected candidate's original artifact binding,
physical definition, separate target association and selected scientific
context into feedback. Preserve complete archive inspection for callers that
actually request it. Do not fabricate a predecessor ledger, remint the original
proposal or simply delete integrity checks. This is the full-chain/lattice
reconstruction owner's remaining responsibility, not a numerical solver task.

## Preserved and justified boundaries

- Complete proof reads require the original receipt and its selected evidence.
  Moving a complete proof to an independent directory preserved candidate
  reopening and feedback preparation. Altering its bound presentation bytes
  correctly rejected the read. An arbitrary proof-root dependency is not itself
  an obsolete producer dependency.
- `spec@v3`, scalar/multiplicity indexing, fusion bases, exact coefficients and
  original proof readers express needed mathematics/evidence. Their age is no
  reason to replace them. Existing compact archives keep their scoped original
  reader; new complete proofs need no fabricated old candidate or parameter.
- Optional construction context has its own bindings and no proof authority.
  Missing context is supported. A caller requesting corrupt context cannot
  silently relabel it valid; a proof-only read is a distinct responsibility.
- Complete N/F is not automatically a braided category or its Drinfeld center.
  A valid category, identity, positive unitary/ribbon structure and physical
  TQFT interpretation remain distinct. The normal research-loop and operator
  preparation paths allow an unavailable interpretation; their old default
  pointed profile does not impose a general eligibility rule.
- The physical numerical input excludes target category answers. Numerical
  observations and target comparisons remain separate. Standalone comparison
  operations do not need a theory producer or numerical execution archive.
  A missing prediction remains unavailable; it does not refute observed order.
- DSH remains a useful research host. Its invocation bookkeeping does not
  become the scientific product's lifetime or acceptance boundary. This audit
  recommends neither a replacement host nor a new common runtime.

## Root cause, test gap and receiving order

The remaining problem is reuse of an operational reader for a different
scientific responsibility: one-product selection invokes all-run inspection,
target checking compares rendered views, and product feedback invokes attempt
reopening. Adding a small independent reader below those callers does not
remove their inherited prerequisites. This is why the earlier bounded receiving
can pass while whole-chain architectural acceptance remains open.

Some retained tests deliberately isolate transport using a mocked category
view; their assertions remain useful. The producer-retirement test stops at
reading the prepared lattice task. Neither qualifies subsequent candidate
reopening, numerical handoff and feedback after producer retirement or reader
evolution. Add real product-to-feedback controls at those changed boundaries;
do not remove the existing archive/recovery integrity controls.

The next bounded receiving work is:

1. Repair selected-category routing and scientific target association (findings
   1 and 2), including their later workflow consumers. Recheck both intact and
   absent unrelated producer context, while rejecting changed selected evidence.
2. Finish the selected-candidate feedback cutover (finding 3) with its original
   binding and explicit target/context. Reuse the existing independent reader;
   keep full-run recovery separate.
3. Qualify the combined real proof → candidate → physical observations →
   comparison → feedback path, then the affected hosted continuation. Preserve
   the earlier exact-math qualification and numerical owner's separate delivery.

No new universal envelope, compatibility registry, per-read verifier, agent or
audit service is required. Theory can continue its own mathematical research;
these full-chain caller repairs do not require rebuilding its accepted kernels.

## Validation and limits

- All **42** selected existing tests passed, without skips: independent proof
  context, category handoff, standalone topology comparison and scientific-file
  numerical feedback. They include actual Workers and small numerical operations.
- Independent probes used two real verified categories and a real lattice
  Worker. They reproduce the findings and confirm relocation, original-evidence
  rejection and direct product independence. Excluded imports and changed current
  rendering are explicit boundary controls, not naturally occurring run failures.
- A complete round trip used the real category proof, the binary-cell density
  Hamiltonian with four two-state local factors (dimension 16), full ED, an
  entropy subtraction, conditional TEE comparison, selected scientific files
  and a fresh lattice Worker decision. No category reader was mocked on this
  path. Its final `complete_episode` was scripted and made no TQFT/phase claim;
  this is not a live-LLM or novel-model result.
- The probe's selected production-source digests were unchanged throughout.
  The broader received matrix qualification remains the earlier report's result;
  no fresh high-rank or multiplicity-completion release test is claimed here.
- All mutations and generated proofs/states belonged to temporary probe roots
  and were cleaned. Only small scripts, results and logs remain in the cited
  work directory. No authentication material or local configuration is retained.

The production repairs remain to be implemented. Passing these controls does
not close reconstruction acceptance or the independent numerical release.
