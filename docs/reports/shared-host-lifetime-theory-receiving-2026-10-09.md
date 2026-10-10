# Shared Worker lifetime: independent theory receiving

## Disposition and source

**Theory receiving accepts corrected source
`75ea1281ca99b97fbf268c151807ed5740001981` at the scope below.** The original
P2 is independently fixed; no further actionable issue was identified in the
reviewed correction. Independent PR review, integration/publication and issue
closure remain full-chain responsibilities, not outcomes of this receiving.

Initial delivery `05be810a60f2be960cb2a51bec49a659fdfb8bf9`, based on `e6a654f56`
on `fix/shared-host-lifetime-20261009`, was not accepted because of the P2
recorded below. The corrected delivery is its direct successor. This review
reads and tests fixed source; it neither changes the shared implementation nor
merges it.
The sender report is `docs/reports/shared-host-lifetime-2026-10-09.md` in that
delivery. Full-chain retains implementation/integration ownership of #171;
theory supplies scientific receiving under the
[agreed handoff](theory-p1r-owner-handoff-2026-09-30.md#shared-host-lifetime-handoff-171--2026-10-09).

The design separates waiting from computation without changing mathematical
acceptance: one existing scientific Worker under tmux, a transport operation
record, independent observation, and the existing scientific evidence owners.
Not stacking the DSH jobs registry on this transport is justified by its lack
of an independent compute lifetime. No separate theory task system is needed.
The initial failure below concerns partial-operation accounting, not a false category
proof or a reason to reopen the completed theory reconstruction.

## Initial P2 — retain accounting for completed inputs when a later input is stopped

On `05be810a6`, the actual adapter admits a two-input `run_method` with two proposal slots.
Input one writes a valid untrusted research report; input two sleeps. After
the first experiment is checkpointed, `autotqft_operation` explicitly stops the
second. The Worker retains the completed first experiment and correctly returns
an operational `unresolved` reply, but the host refunds the entire admission:

```text
completed_experiments = 1
first_classification = research_report
proposal_slots_used = 0
pending_proposals = []
```

The receiver assertion that the completed retained input remains charged fails
(`0 != 1`). Repeating such partial batches can spend real research attempts
without consuming their declared allocation. The first result is not lost;
no completed mathematical outcome is invented by this reproduction.

The cause crosses the existing owners:

- `policy.ts:285–299` removes the reservation and returns without charging on
  every error, assuming an error means no committed work.
- `worker_transport.py:173–189` preserves the Worker checkpoint but returns only
  a generic stopped-operation error, without partial-result accounting.
- `method_development/verbs.py:1154–1166` correctly checkpoints each whole
  experiment before starting the next. The normal `slots_charged` result is
  returned only after the whole batch finishes.

The first two paths are under `integrations/dsh/packages/bundle/src/` and
`prototype/autotqft/`, respectively; the third is under
`prototype/autotqft/search/programs/`. Line numbers refer to the reviewed head.
`apply_method` uses the same per-input execution and settlement path; other
multi-item proposal verbs also merit the same interrupted-prefix control.
Those are shared-cause follow-ups, not additional independently reproduced bugs.

The requested correction was to settle an admitted operation from its existing committed
attempt/result accounting even when the remainder stops or fails. Repeated
observation/reconnection must not double charge; refusal before admission must
stay uncharged. Do not count an acknowledgement as an output, discard completed
work, add a second experiment registry, or special-case this one method in the
host. The interrupted input's charging policy must remain explicit and consistent
with the existing attempt contract; at minimum the completed prefix cannot vanish.

## Initial independent validation

| Check | Observed result |
| --- | --- |
| `autotqft.worker_transport_test` | 9 passed, 5.734 s; real persistent process, native GIL-held control, child cleanup, reconnect and lifetime races. |
| DSH `worker-lifetime`, `policy`, `drift` tests | 43 passed, 17.11 s; actual tool delivery, allocation and role controls. |
| Seven theory handoff boundary tests | 7 passed, 2.023 s; complete NF/NFR, deadline cleanup and typed operational outcomes. |
| Bundle TypeScript build | Passed. |
| Additional partial-batch stop probe | Reproduced the P2 above through real tools, confined Python execution and the persistent Worker. |
| Additional scientific receiving probe | Passed through the actual changed adapter, as scoped below. |

All **59 existing tests** passed without skips. The seven boundary test names
are in the linked sender handoff. The additional scientific probe supplies real
scalar and matrix-indexed C2 NF/NFR data and real structured NF/NFR subcategory
parameters. Controlled pauses force deferred replies; constructors, verifiers
and evidence writers execute normally. All six positive paths return `PROVED`;
an invalid R control returns `DISPROVED`. A backend failure and explicit stop
before verification remain `unresolved`; a subsequent constructed NFR succeeds.
Repeated reads do not rerun verification or charge again. Ten admitted validation
requests settle once. Eight original records reopen with constructor/verifier
execution and subprocess launch forbidden; six initial proof files remain
byte-identical.

These are scripted receiving controls, not live-agent research, a full release
gate, a new mathematical qualification, or general high-multiplicity coverage.
The matrix controls use small multiplicity-one data. Existing unchanged large
proof qualifications are not rerun. The first partial-stop probe had invalid
receiver-only statement metadata and was refused before dispatch; correcting
that fixture produced the accounting reproduction above. Production source was
not changed to accommodate a test.

## Reproduction and retained material

Compact receiving material is retained at
`WORK/shared-host-lifetime-20261009-09hcswhn/theory-receiving-IAjUNzRc`:
`partial-stop.mjs`, `partial-stop-rerun.log`, `science-worker.py`,
`science-paths.mjs`, `science-paths.log`, and their controlled run evidence.
After loading the qualified local environment and building the selected bundle,
run `node "$PROBE_DIR/partial-stop.mjs" "$CHECKOUT"` and
`node "$PROBE_DIR/science-paths.mjs" "$CHECKOUT"`. The former fails with the
accounting assertion on `05be810a6` and passes on `75ea1281c`; the latter passes
on both reviewed heads.

The receiver reused the delivered source/environment and created no checkout or
DB copy. The initial roughly 3.5 MiB of probes and run evidence, plus compact
fix/rereceiving outputs, remain for owner reproduction and publication review;
release that temporary dependency when those consumers finish.
Probe processes have exited. The ongoing independent research source and process
were not modified or stopped.

## Corrected-source rereceiving — 2026-10-09

On `75ea1281c`, the scientific Worker counts completed work from its existing
candidate/experiment ledger, with a method's candidate and experiment counted
once. The transport retains the per-operation difference even on stop/failure;
the host settles from that count instead of parsing scientific replies or
interpreting their error flag. Unfinished inputs acquire no invented disposition.
This fixes the shared responsibility without a second experiment registry or
a method-specific host exception. Mathematical writers/verifiers are unchanged.

Independent reruns on this fixed source:

- **20 Python tests pass**, without skips, in 8.702 s: all 11 transport controls,
  two existing completed-prefix owner controls, and the seven theory boundaries.
- **46 DSH tests pass**, without skips, in 23.29 s: worker lifetime, policy and
  role drift. Includes actual method run/reuse, completed failed attempts,
  reconnect, repeat observation, original-request replay and remaining allocation.
- The original receiver `partial-stop.mjs` passes unchanged: one completed
  report, one charged proposal slot, no pending reservation, and an operational
  `unresolved` stop reply. Its original failing log remains available.
- The original `science-paths.mjs` passes unchanged: six complete positive
  scalar/matrix/constructed NF/NFR paths, invalid R, backend failure, explicit
  stop and subsequent verification; ten validation requests settle once, eight
  original records reopen without calculation, and six initial proofs are
  byte-identical.
- TypeScript build and fixed-source diff checks pass; the source remains clean.

The first Python command used a nonexistent receiver-selected test class name;
12 tests passed and one test failed to load. The corrected 20-test command above
passes in full. No production/test source or assertion was changed for receiving.
These are **66 distinct existing tests plus two receiver probes**, not the full
gate or live-agent qualification. The scientific scope/limits stated above remain.
Logs are `receiving-75ea-python-rerun.log`, `receiving-75ea-dsh.log`,
`receiving-75ea-partial-stop.log` and `receiving-75ea-science-paths.log` in the
same compact receiving directory; no additional source/environment copy was made.

The theory review/receiving duty is complete. Full-chain may now proceed with
independent PR review and publication of this fixed shared-adapter unit, keeping
#171 open until its remaining integration/closure conditions are met. This is
not a numerical/lattice acceptance, a new research result or joint release.
