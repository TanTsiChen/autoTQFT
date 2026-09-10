# C execution compatibility with adaptive numerical studies

This C increment qualifies the connection between D's adaptive working-block
rule, F's resource-informed size planning and C's admission and collection.
The delivery adds three regression tests and strengthens one existing actual
persistent-consumer test. Production code is unchanged relative to the
reviewed D/full-chain combination. This is execution compatibility evidence,
not a solver qualification, a new size study or a phase interpretation.

## Exact baseline and ownership

The isolated C checkout starts from full-chain `5ead051a`, including resource
preflight, geometry/missing-size accounting and the original-request correction.
Its inherited D code patch has SHA-256
`c5d5d9dfb8af23660962a987a58c7b9baa6746f9fc6ff69cd5b68621cf7178c2`.
All 15 inherited files match D's frozen combined manifest
`da0a74a0d79de5d849028422c91781327c387e0e2659223c384abbe4e616a4ec`.
The 28 execution/reader source files selected by this audit also match that
manifest. Neither D's moving checkout nor its running qualification source
is modified. Its inherited patch is not part of C's outbound delta.
The D-authored `docs/SCIENTIFIC_REFERENCES.md` from that same manifest is a
required companion: the code-only patch does not carry its two new reference
registrations. The companion is copied unchanged and remains a D dependency,
separate from C's controls.

D's combined `first_round.method_request` already calls the public
`matrix_free_working_count` rule. Adaptive requests use
`max(requested + block_padding, 2 * requested)`; explicit historical LOBPCG
uses `requested + block_padding`. D owns this numerical rule and its memory
proxy. F consumes it for planning; C enforces the granted allocation and
retains operational outcomes. No second estimate or scheduler is introduced.

## Selected controls

| Boundary | Control and required outcome |
| --- | --- |
| Initial memory preflight | Request eight states with padding two on a 256-dimensional product space. Ten historical working columns fit a budget one byte below the sixteen-column adaptive estimate; adaptive preflight and the solver both refuse before compilation. The pilot and every requested larger size remain in the plan. |
| Method preflight | On a 64-dimensional product space, the historical ten-column request satisfies the native method boundary; sixteen adaptive columns do not. Preview reports no ready instances, and the solver independently refuses before compilation. |
| Admission after preview | A 256 MiB preview creates no reservation. Headroom falls to 128 MiB before submission, producing `RESOURCE_REFUSED`. Later 512 MiB headroom and a fresh consumer cannot resubmit that identity. The bound refusal is unchanged, no driver starts, and no numerical analysis is manufactured. |
| Actual preview-to-collection connection | The declared 16-dimensional complete pilot and 256-dimensional partial instance execute through C. A requested 1,048,576-dimensional instance remains an explicit memory-preflight nonresult. A fresh consumer collects before analysis, retains all three requested sizes and the original input, validates history and reads actual solver progress. |
| Frozen adaptive dependencies | The actual C request binds the exact `block_ritz.py` and `pauli_count.py` bytes, including the fallback module even when a particular accepted solve does not need it. |

The memory estimate is an initial-block planning proxy. Compiled local storage,
later window growth, independent counts and observables retain their existing
checks; this control does not qualify a complete-path memory upper bound or
guarantee convergence.

All **74 affected tests pass in 29.723 seconds** across
`numerical_jobs_test`, `partial_study_test`, `first_round_test` and
`numerical_execution_test`. Existing lifecycle, timeout/memory, lost-driver,
reservation, provenance and failure controls remain included.

Three bounded in-memory mutations are rejected: restore the old memory
preflight rule, restore the old method preflight rule, or omit the fallback
module from the frozen source list. The first two fail the corresponding
semantic assertions; the missing module is caught before submission. These
controls do not change any repository or running numerical source.

## Reused retained evidence

The audit reopens D's completed combined consumer, F's original failed-size
study, and its subsequent request-bound collection control. All **112 files**
in those three run roots remain unchanged. The original F analysis retains
its historical assurance; the later collection and D consumer retain their
original request bindings. F's failed larger attempt stays `quality_failed`.

Reopening and D blind-history validation forbid SciPy, array loading,
eigensolves, submission and runtime qualification. The request bytes remain
outside the blind catalogue. D's existing 19-archive audit and scientific
cohort are retained evidence owned by D; C does not repeat their solves.

After the receiving branch records the completed 800-iteration comparison,
its result and four-study blind history also reopen under the same exclusions.
All 44 files in that run remain unchanged, bringing the checked total to
**156 files across four retained runs**. Its original request matches the
private retained copy; its frozen analysis binding remains
`57d001db0e1a9fd126a0fc721dd96ebedc3285b75ff9c2763d413217543efa0e`.

## Validation and handoff

Source lifecycle, development-entry and validation-policy checks pass, as
does the whitespace/diff check. The first gate stops in the privacy self-test
because read-only snapshot permissions propagate to its temporary scanner,
which the test must modify. A fresh snapshot preserves the original file
modes and identical source bytes. The next gate identifies the missing D
reference-registry companion described above; both unknown-reference errors
are resolved by its existing definitions. Both failed gate logs are retained.
The final frozen **G0/G1 passes in 254.96 seconds**, with peak RSS
2,895,577,088 bytes and zero swaps. All 7,572 snapshot files remain unchanged
after termination; the manifest SHA-256 is
`1820e90955b8136b5db5f8d80575abd91920e180f826f39bf3f2f078852d3938`.
All numerical production and C test bytes match that tested snapshot.
Subsequent report/task closure adds no executable change. No owned gate,
watcher or numerical worker remains live.

Run the affected controls in the configured numerical environment:

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m unittest \
  autotqft.realization.numerical_jobs_test \
  autotqft.realization.partial_study_test \
  autotqft.realization.first_round_test \
  autotqft.realization.numerical_execution_test
```

Work key `c-df-compat-webh5vxs` retains the inherited-patch binding, C-only
delta, regression/mutation logs, unchanged-source and archive audits, and
gate evidence. The ignored checkout locator identifies this local evidence.
Replay C's task events through the receiving ledger writer; do not merge
the worktree's complete ledger or inherited D changes as a C delivery.

E coordinates integration against the final qualified D delivery. If its
execution or reader source changes from the bound manifest, review the delta
and repeat the affected controls. C's compatible combination does not by
itself close D's final scientific qualification or F's convergence/scaling
work. Full-chain `6cc133e7` records completion of F's 800-iteration comparison,
with eight checked states and unresolved expanded-window/lowest-index
coverage. Its changes from `5ead051a` are documentation and task records;
numerical source bytes are unchanged. D's ten-control cohort keeps its own
results and acceptance decision.

An isolated integration rehearsal on `5bca4e67` applies the D code patch,
its reference-registry companion and C's own delta in that order. All 18
selected inherited/delivered files match the reviewed C checkout. The
receiving worktree and ledger are unchanged. C's handoff is ready for E to
review; the receiving session records its accepting commit and qualification.
The receiving commit additionally updates the working agreement and source
discipline; its numerical executable bytes still equal `5ead051a`.

Concurrent theory was reviewed at `03d46162`: retirement of the unused F-only
discovery envelope changes none of the selected numerical source files. Its
immutable Z13 verification and other worktrees remain untouched. No new
complete braided interpretation enters this C control.
