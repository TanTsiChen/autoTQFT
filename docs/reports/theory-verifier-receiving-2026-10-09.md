# Verifier ownership and storage repair: independent receiving packet

This is a finite theory-tool delivery for full-chain independent audit and
consumer receiving, followed by a separately authorized PR. The sender packet
and its qualification are recorded below; the final section records subsequent
independent receiving. It is not a new category, a research-method delivery or
a new reconstruction programme.

## Fixed source and scope

The delivery is one local commit over merged main
`6dc1c687d37d71abcfd765651fb77425c2e97625` (#163). Use the fixed commit supplied
with this packet, not the theory worktree's remaining uncommitted changes or its
entire research history. The commit contains this report and exactly these seven
source/test files:

| Owner | File | Change |
| --- | --- | --- |
| Python mathematical intake | `prototype/autotqft/verification/category.py` | Release expanded input/parent JSON trees after intake and parent binding, before native verification. |
| Native input | `prototype/jl/src/SpecIO.jl` | Unwrap the privately owned duplicate-key-aware JSON tree in place; allow private read-only exact-value reuse. |
| Native matrix verification | `prototype/jl/src/Verify.jl` | Reuse labels, exact coefficients and complete singleton blocks within a read-only verification call; preserve that storage during exact field transport. |
| Batch execution | `prototype/autotqft/backends/category_execution.py` | Release written records, results and input bytes between proofs, and the NF parent after its batch. |
| Retained evidence | `prototype/autotqft/evidence/category_record.py` | Serialize the complete proof body once, preserving the existing envelope bytes and binding. |
| Python regression controls | `prototype/autotqft/verification/category_test.py` | Exercise input/parent and batch lifetimes, failure paths, conditional parent retention and byte-identical single-pass record construction. |
| Native regression controls | `prototype/jl/matrix_hexagon_test.jl` | Check owned/editable versus private/shared inputs, unchanged values after kernels, exact transport, genuine multiplicity and adverse coordinates. |

No public scientific input, proof format, equation predicate, constructor,
research route or host interface changes. Ordinary mathematical readers still
receive independently mutable values and blocks. Original category records,
proofs and DBs are not rewritten. Source/proof identity is retained at its
existing evidence boundary; no development hash/version lock is added.

Excluded: C7 and other discovery programmes, source-ideal certificates,
indicator conjectures/theorems, experimental solvers, stopping/restarting C12,
shared-host task lifetime, numerical/lattice implementation, and unrelated
roadmap/task-history changes. Existing local planning and research documents
are not dependencies of this code delivery. This repair does not reopen #157
or #158, add a release gate, or establish joint P1-A/P1-R completion.

## Review questions and actual consumer checks

Review the resulting whole chain: supplied complete input -> Python intake ->
native exact reconstruction/field transport -> complete verification -> retained
proof -> downstream read. In particular:

1. **Mutable ownership.** Follow every consumer of shared coefficients/blocks.
   Verify that the selected kernels only read them; the ordinary editable reader
   must not inherit aliasing. Keep complete coordinate/duplicate-key checks and
   exact image validation. F and R may require different fields: the second
   checked image is not automatically redundant.
2. **Lifetime and errors.** Verify release occurs after the last necessary use,
   on ordinary and conditional-parent paths. Operational/native failures must
   remain nonresults, not category refutations. A persisted conditional R proof
   must still retain its original complete NF parent after the worker is idle.
3. **Proof bytes.** Compare the new record construction with the previous
   complete encoding, including Unicode, finite runtime metadata and an embedded
   NF parent. Reopen original records without current-code locks or mathematics.
4. **Current full-chain consumers.** On the receiver's combined source, exercise
   the actual category-record/category-input handoff with a complete matrix
   input and a proved NF parent plus R. Preserve complete values, scope,
   optional construction information and parent evidence. Include a bad
   coordinate and an operational failure. Ordinary read/use must not launch a
   constructor or verifier. Reuse the receiver's existing controls rather than
   build a new adapter or acceptance framework.

There is no required consumer migration or new API. A concrete receiving
failure can require a coupled fix; absence of a new interface is not a reason
to skip the existing consumer checks. No live-model campaign or numerical/
lattice physical E2E is required for this unchanged interface. If a receiver
finds a specific unanswered real-use question, qualify that question separately.

## Sender qualification and reproducible evidence

`WORK` below denotes the existing external project work area. Use the original
paths with independent output locations; do not duplicate DBs or overwrite
completed logs/proofs. The selected environment is machine-local and must not
be copied into a commit or report.

| Evidence root | Contents and scope |
| --- | --- |
| `WORK/theory-verifier-storage-20261009-at0e5HiL` | `measure_load.jl`, `intake-before.log`, `intake-after.log`, `tests.log`, `progress-tests.log`, `consumer-recheck.log`, and the first repair's frozen `source/`. Complete intake/transport and native controls; not a completed C12 pentagon proof. |
| `WORK/theory-verifier-chain-20261009-erCpRG` | `measure_chain.py`, `measure_record.py`, `qualification.log`, `input.json`, `nf.json`, `basis.json`, `before/`, `after/`, and final frozen `source/`. Six complete D(A4) public proofs, exact inputs/parents, stage events, resource samples and record-packing comparisons. |

The final frozen source matches all seven delivered executable/test files except
one explanatory comment in `SpecIO.jl`. Executable logic matches. The earlier
native qualification covers the same native logic. This comparison does not
qualify the receiver's later integration changes, and the running independent
researcher uses a different frozen source.

- All **76** Python/native-backed category cases pass without skips in
  **957.465 s**. They cover scalar/matrix NF/NFR, splitting and near-group
  witnesses, conditional R, false/incomplete data, operational failures,
  original proof reads and actual confined research-method consumers.
- Native `matrix_hexagon_test.jl`: **6,842** assertions pass in 32.92 s.
  `verify_scalar_progress_test.jl`: **42,898** pass in 48.63 s. Together these
  cover genuine multiplicity, complex exact values, mutation isolation,
  duplicate keys, strict-unit premises, exact transport and verdict-inert progress.
- The lifetime and duplicate-serialization regressions fail before their
  respective fixes and pass after. These focused tests use mocked plumbing
  where appropriate; the separate native controls provide mathematical coverage.
- The first 74-case storage run had one consumer error because its small
  snapshot omitted two committed DSH contract schemas. After all users of that
  snapshot finished, restoring those schemas from the same base made that
  consumer pass. The original failed log is retained; no production workaround
  was introduced. The final complete 76-case run has no such error.
- The common development suite passed on the implemented repair. Full release
  qualification, independent acceptance and a live-agent trial were not run.

To reproduce the complete category regression, use the fixed delivery source
and the receiver's configured environment:

```sh
source .autotqft/env.local
export PYTHONPATH="$PWD/prototype"
export JULIA_VERIFY_PROJECT="$PWD/prototype/jl"
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.verification.category_test
"$JULIA_BIN" --project=prototype/jl prototype/jl/matrix_hexagon_test.jl
"$JULIA_BIN" --project=prototype/jl prototype/jl/verify_scalar_progress_test.jl
```

Native and confined-method skips are missing coverage, not successful receiving.
The category suite has already taken about sixteen minutes: if rerun, use a
suitable existing fixed source and independent outputs under the normal long-run
policy. Sender results need not be mechanically repeated in full when unchanged
evidence suffices; the receiver chooses independent discriminating controls.
Run the normal applicable publication gate on the final PR source.

## Measured benefit and limits

Complete C12 **intake/field transport only**, preserving all 3,117,383 F
coordinates: wall time 119.72 -> 95.55 s; peak RSS
15,246,688,256 -> 12,760,596,480 bytes (16.3% lower). This is not a pentagon run,
full-proof speedup or high-multiplicity measurement. Do not restart the stopped
C12 calculation to accept this repair.

The complete-path controls use D(A4), rank 14, maximum multiplicity 2, with
497 N rows, 62,317 F and 539 R coordinates. Both arms of each path return
`PROVED`, retain the original input/parent and reopen successfully:

| Complete public path | Before / after wall | Before / after sampled tree RSS |
| --- | ---: | ---: |
| Generic N/F/R | 53.807 / 54.243 s | 3.093 / 3.459 GiB |
| Splitting-evidence N/F | 20.686 / 20.901 s | 2.129 / 2.100 GiB |
| Proved NF plus R | 20.133 / 20.475 s | 1.987 / 1.987 GiB |

This comparison's baseline already includes the first storage repair. It measures
the two later Python lifetime/serialization changes, not cumulative improvement
over main. RSS is sampled every 0.5 s; the generic sample increases. There is
**no demonstrated whole-proof speedup or whole-path memory reduction** from this
pair. All 8,982,806 pentagon and 127,948 hexagon predicates remain; pentagons
dominate at 32.627 / 32.485 s. Native code is identical between these arms.

Separately, five repackings of the retained rank-17/max-16 NF proof reduce
median record construction from 0.031443 to 0.024280 s (22.8%). All 8,035,053
output bytes remain identical; peak traced allocation stays about 24.9 MB.
These limited gains do not establish a solver improvement or general complexity
bound. Necessary ownership cleanup is the delivery, not a globally optimal
verifier or an invitation to keep optimizing this optional workload indefinitely.

## Receiving, PR and lifecycle closeout

Full-chain should record the fixed sender commit, actual receiving/integration
commit, checks and any reproduced findings in its existing receiving record.
Keep implementation complete, independently received, published and joint
release-ready as distinct states. An integrated fix needs its affected controls;
do not restore a redundant compatibility path to simplify receiving.

Prepare one focused verifier PR after receiving, against the then-current main.
Review intervening shared-owner changes and resolve their semantics explicitly;
do not merge the sender's remaining dirty research documents wholesale. Normal
publication authorization and independent review before merge still apply.

The theory session owns the two evidence roots and their source dependencies.
Keep the executed source, measurements and original proofs readable while
independent audit/reproduction needs them. The receiver reports remaining path
dependencies and when they end; then retire only obsolete temporary material.
Do not create another durable supervisor, environment copy, DB copy or large
frozen checkout just to transport this seven-file repair.

## Independent full-chain receiving — 2026-10-09

Received fixed sender `2842feefa9d67acaa928b417453331da3c4a50d3` on main-based
source `3156ca6e1d35272686d5ec81d5e222e5c291da69`. Its complete tree matches the
sender commit. The same seven implementation/test files are integrated with the
newer local full-chain consumers at `3d3430f9dc1ea2defe0925af407662c4156febbd`.
The separate publication contains this verifier responsibility and its receiving
record; it does not publish those newer lattice/numerical consumers or the
theory owner's dirty research/planning changes.

No actionable scientific or consumer regression was identified. The ownership
audit followed the private decoder through generic equations, exact coefficient
transport, splitting/tensor/source witnesses, batch return and retained proof
reading. Shared mutable exact values remain internal to read-only verification
calls; ordinary editable loads retain independent elements and blocks. No new
protocol, construction whitelist, current-code lock or acceptance predicate was
introduced. F/R joint-field checks and complete coordinate checks remain in
place. Operational failures remain nonresults at their actual stage.

Independent validation on the fixed receiving source:

| Check | Result |
| --- | --- |
| Category batch, core, CLI, native core, original-record and optional-context consumers | 74 tests pass without skips in 228.466 s. This includes native failure injection, genuine multiplicity, parent retention, invalid data and cold readers with old owners unavailable. |
| Native matrix ownership/equations | 6,842 assertions pass, including shared/editable input isolation, exact transport, adverse coordinates and unchanged inputs after kernel calls. |
| Scalar reconstruction and progress/unit controls | 42,898 assertions pass. |
| Newer local full-chain consumer join | All 15 original-record/optional-context tests pass in 5.619 s on `3d3430f9d`; these are a separate integration run, not additional distinct tests to add to the first row. |
| D(A4) complete public proof and actual lattice task/Worker handoff | All three paths below pass; original input, proof, parent and optional construction bytes survive. Handoff runs with subprocess creation forbidden. |
| Structural and publication-scope checks | Lifecycle inventory, ledger validity, unchanged source scope, changed-file privacy and diff whitespace pass. The normal publication gate is recorded by the PR. |

The independent D(A4) probe reuses the sender's original input files without
copying or rewriting them: rank 14, maximum multiplicity 2, 497 N rows, 62,317 F
and 539 R coordinates. Generic N/F/R returns `PROVED` after all 8,982,806
pentagon and 127,948 hexagon predicates. Splitting-witness N/F returns `PROVED`;
its original NF record then supports a `PROVED` conditional-R child without a
second pentagon pass. Each result reaches the current category exporter,
ordinary lattice task and actual Worker with the original complete values,
uncomputed identity and separate construction annotation. These are functional
receiving controls, not a new performance comparison, physical TQFT result or
live-agent research campaign.

Receiving source, scripts and logs are retained under
`WORK/theory-verifier-receiving-20261009-prxy3gbw`. Temporary generated proof/task
trees were removed by their scoped test lifetime; original research inputs and
proofs are unchanged. The qualified environment was reused without copying it.
No large C12 calculation or complete theory release battery was restarted.
Sender qualification, this independent receiving, PR publication and subsequent
independent PR review remain distinct. Merge is not part of this receiving.

## Publication and theory baseline receiving — 2026-10-09

PR #164 merged at `0499f0a964e2e72ddaa47b1b4592cf2ba70c1682` after three
independent reviews of `472433dd5` reported no actionable regressions. Each
review passes 74 selected tests and both native suites (49,740 assertions);
one additionally checks 256 proof-byte equivalence/round-trip cases. These are
overlapping qualifications, not totals to add together. Post-merge repository
CI passes; it does not replace the recorded scientific controls or full M3
qualification. The reviews do not extend the performance claims above.

Theory receives published main through local merge `b8cc886f1`, whose committed
tree equals `0499f0a96`. Only this report needed add/add reconciliation; the
remote receiving section was preserved in full. Uncommitted theory research
and planning material, original proofs and the active research snapshot are
not part of that merge. The finite verifier repair is implemented, independently
received, reviewed and published. It is no longer a pending delivery or an open
optimization programme; joint release acceptance and other-owner duties remain
separate.
