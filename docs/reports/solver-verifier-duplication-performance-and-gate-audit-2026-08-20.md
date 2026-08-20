# Solver--verifier duplication, performance, and development-gate audit

**Date:** 2026-08-20

**Scope:** Stage-I theory development before scaling source-blind unknown-category search

**Authority:** engineering/scientific-boundary audit; no mathematical verdict, release, writer, product, census, novelty, or external-union authority

## 1. Why this audit occurs now

The project has enough exact solver and verifier mathematics that repeated
execution and duplicated adapter structure have become a material obstacle to
scientific iteration.  This is the correct checkpoint for a project-wide
review: after the local scalar and A1 validation paths exist, but before a
high-throughput discovery campaign makes every duplicated parse, Julia
startup, C1 check, or candidate compatibility replay multiply across many
proposals.

This audit does not change the current scientific order.  The complete
three-source external scientific benchmark remains the first correctness
target.  Unknown-category search becomes the primary target after that
benchmark closes.  Performance work is permitted now only where it preserves
or strengthens the exact proposition, complete quantifier, independent replay,
fail-closed state, and authority boundary.

## 2. Non-negotiable scientific boundary

The following are not removable duplication:

1. primary and genuinely independent implementations of a claimed theorem or
   exact replay;
2. full C4 pentagon and C5 hexagon evaluation for every presentation that is
   individually claimed valid;
3. complete C7 equivalence and C8 set/coverage work for a claim that quantifies
   over a family or finite domain;
4. source-specific parsing that is intentionally independent across the three
   external databases;
5. fresh release replay where freshness is part of the released claim; and
6. exact source, component, runtime, proposition, and occurrence binding at the
   layer that owns authority.

An early exact counterexample may stop dependent checks for that same scoped
claim.  A heuristic, timeout, memory condition, cached failure, or unverified
producer statement may not.  This audit adds no rank, multiplicity, equation,
time, memory, or candidate-count cap.

## 3. Development-gate measurement

An exact isolated run of the pre-change development Python loop executed 44
tests in 619.342 seconds.  With repository checks and the three direct Julia
programs, the established development-push baseline was approximately 737
seconds.  Four Python tests accounted for about 70.5% of the Python loop:

| Test | Observed time | Finding |
|---|---:|---|
| native KB candidate boundary | 233.858 s | repeated test-only candidate Julia paths behind a public no-write gate |
| proposal adapters | 78.451 s | one real proposal/F/R/CR-1 vertical plus several Julia process starts |
| legacy KB ingest | 72.695 s | fresh classifier replay on a legacy/debug route |
| braided child executor | 52.375 s | standalone scientific differential already represented by the integrated proposal vertical |

The first proposition audit removed five repeated or claim-inapplicable tests
from the ordinary push gate while retaining their files and G2
affected-semantics obligation.  It retained one real proposal-to-N/F/R-to-CR-1
vertical and a cheap real public KB no-mint control.  The measured avoided work
was about 398.443 seconds.

The second proposition audit retained the SAT canonicalization differential
over all 115 current rank-1--7 based rings, because it checks the present
canonical identity and complete `Aut(N)` counts.  It moved three unreleased
successor checks--LRAT-v2, certificate-package, and claim-calibrated
canonicalization integration--to G2 affected-semantics ownership.  Their
measured ordinary-gate cost was about 34.617 seconds.  The files, mathematical
checks, and future activation obligations remain intact.

The remaining direct `gate_test.jl`, `c4_test.jl`, and matrix-equivalence
battery are not currently deduplicated:

- `gate_test.jl` owns broad verdict semantics and positive/negative object
  paths;
- `c4_test.jl` owns completeness certificates, localized/full-ideal replay,
  and the historical-NOCAT positive-witness barrier; and
- the matrix battery owns the active multiplicity/equivalence fail-closed
  boundary.

Their different propositions matter more than their runtime.  They stay in the
development kernel until a later integrated test proves the same predicates
and authority ceilings, not merely similar examples.

The two gate reductions and the measured proposal-startup improvement predict
an ordinary gate near five minutes on the profiling machine.  This is an
estimate, not a budget or acceptance threshold.  One exact-tip isolated gate
must still measure the final outbound commit.

## 4. Runtime-path findings

### 4.1 The correct batch verifier already exists

`solver_verifier_local_verification_batch.py` launches one snapshotted Julia
kernel for one immutable homogeneous batch.  It reuses only C1 under the
complete exact-N domain key.  Every selected F presentation still executes its
full C4 verifier; every selected R child still executes its full parent-bound
C5 verifier.  Independent C6/C7 and release replay do not import this cache.

`solver_verifier_causal_category_attempt.py` already routes archived scalar F
and R batches through this adapter.  It therefore supplies the right production
shape for high-throughput category search: durable normal-return archive,
single process per homogeneous batch, item-scoped receipts, complete failure
poisoning, and no set/equivalence/writer authority.

The initial repository-wide consumer audit found an important activation gap:
this production-shaped route was not yet the category-discovery entry
registered by the main agent.  At that point
`harness/system/agent_system.py` registered only the predecessor
`first-positive-*@v1` proposal/replay/admission actions.  That
predecessor correctly archives every complete presentation already returned by
its solver before choosing a witness, but its Julia runner then verifies the
archived presentations sequentially inside the predecessor path.  The causal
archive-qualified batch API is exercised by focused/integration consumers and
family packaging.  It was therefore not accurate at that checkpoint to call
the causal batch path the active production discovery entry merely because its
underlying runtime existed.

The successor refactor now adds an explicit agent-facing causal result and
fresh replay contract.  It binds the frozen discovery campaign and N input, the
complete producer archive before selection, the exact selected proposal and
receipt.  A single immutable homogeneous F batch receives one local-verifier
process, and a separately registered action freshly replays the selected
presentation through `AtlasFIndependent`.  It may stop after the first proved
witness required by the selected claim, but it may not discard any proposal
already returned in an opened normal-return batch or turn an
empty/resource-stopped batch into a negative or exhaustion result.  Dependent
R and its exact F-parent edge remain the next scientific successor; identity,
novelty, admission, release, writer, and product authority also remain open.
Predecessor first-positive artifacts remain historical/focused evidence; the
current action does not inherit their schema merely for compatibility.

The first bounded follow-up removed a separate Python-side scaling defect in
that current route.  Multi-selection previously rebuilt the complete proposal
and origin lookup for every selected proposal even though all selections came
from one freshly loaded immutable archive.  The archive layer now constructs
one exact index per loaded batch, binds the index to the exact archive root,
and reuses it only while deriving the item-specific complete owner sets.  The
causal batch verifier consumes that same root-bound index once.  Qualification
bytes, owner multiplicity, per-presentation C4/C5 evaluation, receipts, and all
authority ceilings are unchanged; cross-root index reuse fails closed.  This
changes the selection bookkeeping from repeated whole-batch indexing to one
whole-batch indexing pass plus item-local derivation without caching category
algebra or independent evidence.

The older process-local proposal API and its direct source-blind demonstration
campaign still call `verify_one_proposal` in loops.  They are useful focused
oracles and historical bridge inputs, but they must not become the production
high-throughput scheduler.  New discovery work should enter through the causal
archive-qualified batch route.  Their migration is not a prerequisite for the
current route: named historical/focused consumers may retain them, while new
production work does not wait for or extend that predecessor implementation.

### 4.1.1 Immediate action checks and reusable fresh replay are different

The first agent-facing replay integration exposed a concrete harness defect:
one registered replay action ran the same `AtlasFIndependent` implementation
three times.  The adapter builder ran it once, a second CLI process reran it to
validate the newly written file, and the main-agent result-binding check reran
it again.  These were not three independent scientific implementations and did
not strengthen the primary/independent proposition.

The current action now executes the frozen builder exactly once.  Its immediate
output checker reconstructs the selected transport, implementation/component
closure, runtime and evidence references, independent receipt, causal source
binding, and every authority ceiling without rerunning category algebra.  This
checker is action-local and cannot turn an arbitrary stored `PROVED` transcript
into theorem authority.  Any later consumer of the persisted candidate must
use the separate `validate_replay` entrypoint, which still launches a fresh
independent process and compares the complete result.

The exact committed main-agent proposal-to-replay integration fell from 57.52
seconds to 38.67 seconds on the same development machine, an observed reduction
of about 32.8%.  The test poisons any parent-process mathematical replay and
mechanically requires exactly one causal proposal command and one causal replay
command.  Times and memory remain observations, not acceptance limits.

### 4.1.2 A projected redundant coordinate must be checked first

The same review found a scientific, rather than merely structural, duplicate-
representation defect.  The current category-family and A1-symmetry C6
adapters converted complete scalar presentations to strict-unit-normalized
matrix transports by silently dropping every explicitly supplied unit-leg F or
R coordinate.  Normal producer output omits those redundant coordinates, so
positive integration tests did not expose the issue.  A self-consistent
candidate that explicitly supplied a contradictory unit value could therefore
reach a replay of the reconstructed presentation instead of the presentation
it actually supplied.

Both current adapters now check every explicit unit-leg value against the exact
strict-unit F closure or identity R block before projecting it away.  Correct
redundant coordinates preserve the existing transport and all equation counts;
contradictory physical or logical F/R controls fail before the Julia kernel.
This is not a time-for-space optimization and does not add a new cutoff.

The frozen predecessor CR1 transport has the same projection shape, but its
existing chain binds a primary logical-artifact validator that checks the
strict-unit closure and changing its bytes would remint a large historical
Runtime/component stack.  It is therefore not extended or represented as a
fully independent strict-unit replay.  New discovery uses the current causal
successors.  If a future selected consumer needs that predecessor route, it
must migrate to a successor with the explicit check rather than updating the
historical closure for compatibility alone.

### 4.1.3 One action does not need two identical archive reopens

The causal proposal subprocess already reopened the complete physical attempt
archive, reconstructed every selection qualification, joined every stored
receipt and proposal, and compared the selected output bytes before returning
success. The main-agent parent then called the same persisted validator again
over the same archive. That second call supplied neither a distinct
implementation nor fresh release evidence.

The successful subprocess remains the owner of the complete immediate archive
validation. The parent now checks the exact result schema and content identity,
campaign/source-blind binding, complete ordered proposal/receipt accounting,
first-positive selection, selected output bytes, and every authority ceiling
without reopening the archive. The action-local checker is deliberately not a
persisted-evidence validator. The separately registered replay action and every
later consumer still call the full validator, freshly reopen the complete
archive, and compare qualifications, terminal root, proposal order, and output
bytes against it. Focused controls poison archive reopen during the immediate
check and count one reopen for persisted validation; exact clean-tip proposal
and proposal-to-independent-replay integrations both pass.

A second pass then removed repeated physical reads *inside* the successful
proposal subprocess. The batch verifier already owns one fully validated,
immutable archive snapshot and returns process-local archive-qualified
verification wrappers. Result construction now consumes their exact selected
subject bytes instead of reopening the archive for a summary. Persisted
validation performs one complete physical reopen and reconstructs every
proposal reference and owner qualification from that one snapshot; it no
longer opens the same attempt twice and then separately reloads the batch a
third time. The focused control mechanically observes exactly three complete
attempt reopens in a normal action—completed-capability construction, batch
verification, and final persisted-result validation—and zero in the parent
action-local check. Each later validator invocation still starts a new complete
reopen. The exact clean-tip proposal and proposal-to-independent-replay tests
pass in 25.26 and 37.05 observed seconds; the small rank-two solver dominates
those timings, so the main value here is eliminating archive-size-dependent
duplication and inconsistent repeated snapshots, not claiming a fixed speedup.

### 4.2 Proposal startup and verifier runtime have different trust rules

The configured Julia sysimage contains pinned packages only, never repository
source.  A resolver checks the Manifest and machine-local Julia/depot/runtime
fingerprint.  Using that validated image for an untrusted proposer is safe for
the current find-one/no-family-authority routes: every output remains an
untrusted proposal and receives unchanged exact verification.

The predecessor proposal focused test fell from 78.451 to 66.06 seconds after
using the validated package image.  The same command builder is now shared by
the current causal v2 F/R and full-atlas producer launches, so the optimization
reaches the production search path rather than only the predecessor adapter.
Missing, stale, copied, or mismatched images fall back to plain Julia and
produce no scientific verdict.

The exact verifier must not acquire this optimization yet.  Its current runtime
attestation binds Julia, Project, Manifest, packages, thread environment, and
resource semantics, but not sysimage bytes and runtime fingerprint.  Passing a
sysimage into an authoritative verifier before that closure exists would be an
unrecorded execution influence.  A future verifier-side optimization must first
extend and independently replay the exact runtime contract.

### 4.3 Source-datum validation was arithmetic-bound in an unnecessarily
generic primary field representation

Profiling the AnyonWiki S/h validity path found its dominant primary cost in
SymPy's generic compositum construction, especially number-field isomorphism
and polynomial factorization, followed by exact algebraic-field arithmetic.
It was not source loading or result writing.  A complete-coordinate PARI/GP
candidate route now certifies supported real-cyclotomic blocks, selects every
algebraic root at an exact distinguished embedding, and evaluates the same
fourteen equations without a rank, equation, time, or memory cutoff.  Root
selection is ordered correctly: FP values and the squared total dimension are
first selected in the twist conductor's maximal real subfield; the exact
positive total-dimension root is then selected; and all source `S` roots are
enumerated and exactly ordered at the resulting real place.  Requiring those
`S` roots to split before adjoining the positive total dimension was an
unnecessary capability restriction, not part of the scientific proposition.
An unsupported final exact field falls back to the complete SymPy path;
configured-tool failure is operationally unavailable.  The separate
Julia/Nemo record replay is unchanged and remains the independent scientific
implementation.

A targeted current-snapshot `FR_6_1_0_14` run exact-joins both implementations
and replaces the former tens-of-minutes primary compositum path with a
subsecond block calculation.  It finds exact assertion-level failures in
unitarity, FP first-row equality, `S^2=C`, simultaneous diagonalization,
Verlinde reconstruction, balancing, and projective `ST`, while the other
conditions pass.  This is not an AnyonWiki error, a complete-record
disposition, or completion of the 410-pair campaign.

The final-field correction additionally moves current record
`FR_6_1_0_18` from the complete but impractically slow SymPy fallback to the
exact PARI route: its primary block calculation takes about 0.19 seconds.  A
fresh current-source primary/independent join then checks both physical
pairings and all fourteen equations in 108.88 seconds, with maximum RSS
912,392,192 bytes and no swap.  Both implementations return the same
assertion-level refutation state and the same equation failure counts.  These
times and memory values are observations, not gates.  An earlier full run on
the predecessor component was explicitly interrupted after it reached this
now-obsolete fallback; it is neither a pass nor a failure and supplies no
campaign authority.  The successor full campaign must start from frozen
successor bytes in a clean worktree.

The accepted fourteen source-datum equations remain mandatory.  Further safe
directions include equation-minimal exact coefficient fields, exact structural
prechecks, or certified interval/nonzero proofs with exact fallback.  A
smaller field or faster nonzero certificate is useful only if every equation
keeps its exact meaning and every inconclusive route falls back rather than
returning a verdict.

## 5. Structural duplication census

A diagnostic AST scan over repository Python found 140 groups of identical
nontrivial function bodies.  Equality of syntax is not a redundancy verdict.
The important classes are:

1. **Independent scientific implementations:** preserve.  Shared canonical
   envelope/hash utilities are allowed, but source parsing, theorem evaluation,
   and replay logic must remain genuinely distinct where independence is
   claimed.
2. **Versioned candidate/history chains:** preserve as evidence while a named
   archive, migration, or released consumer requires them.  Do not keep
   reminting every unreleased predecessor merely for ordinary development.
3. **Current runtime duplication:** consolidate.  The most immediate example
   was the near-copy of proposal driver/validation logic in predecessor and v2
   adapters, which caused a performance fix to land on only one path.
4. **Small structural helpers:** consolidate only when doing so does not merge
   independent trust roots.  Schema loaders, canonical reference checks, and
   source-firewall environment construction are candidates; primary and
   independent theorem algorithms are not.

Large version-numbered validator registries are a separate migration problem,
not a target for a broad mechanical rewrite during external scientific
validation.  Their current cost is primarily maintenance and accidental
compatibility pressure.  The science-first remedy is to select the current
consumer, freeze its exact scope, and retire unconsumed candidates from active
gates; it is not to alias all historical versions to one mutable implementation.

## 6. Refactor sequence

The bounded sequence before scaling unknown-category search is:

1. retain the completed primary hybrid and separate Julia/Nemo candidate
   replay, then run the complete current 410-pair source-datum campaign without
   weakening any of the fourteen conditions;
2. keep the ordinary pre-push gate proposition-deduplicated and run it only
   once on the exact outbound tip;
3. completed: implement and register the agent-facing causal F result/fresh
   replay contract and make the causal archive-qualified batch route the sole
   current F-category search entry; retain predecessor first-positive paths
   only for named focused/historical consumers until their last consumer
   migrates;
4. completed for the current causal action: remove repeated immediate CLI and
   same-implementation mathematical replay while preserving fresh persisted
   replay; next replace duplicated predecessor/v2 proposal validation and
   origin-accounting code only through explicit consumer migration, then stop
   updating the predecessor rather than preserving accidental compatibility;
5. introduce shared parsing/closure helpers only below the independence
   boundary, with one-fault controls proving that primary and independent
   scientific logic did not collapse;
6. profile one real multi-proposal discovery batch, recording Julia launches,
   C1 domains, C4/C5 evaluations, retained-object high-water mark, wall time,
   and peak RSS as observations rather than limits; and
7. after the complete external benchmark passes, run the first controlled
   source-blind unknown-category experiment through both category and symmetry
   lanes.

The first discovery milestone is one complete exact independently verified
positive with candidate-specific equivalence and novelty review.  It is not an
unbounded census.  Conversely, any finite-window or family-completeness claim
still requires its full declared denominator, quotient, and replay.

## 7. Commit, gate, and push cadence

Each coherent refactor above should be committed locally after its focused
changed-surface checks.  Several such commits may accumulate.  The shared
development gate runs once on the exact final outbound tip in an isolated clean
worktree, after the code and full-repository documentation checkpoint is
stable.  A passing exact-tip gate then supports one milestone push.  No commit
count, elapsed time, or memory observation is a scientific or governance
limit.
