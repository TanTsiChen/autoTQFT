# Matrix TQFT interpretation: theory producer and receiving boundary

This is the scoped F-R2 publication packet, not the entire theory owner's
remaining P1-R backlog. The publication branch starts at main `8bdc2260` and
selects the producer from theory `220bdca4`, together with its native
progress/same-call pivotal-reuse prerequisite `bdadd009`. That prerequisite
also appears in [PR #112](https://github.com/TanTsiChen/autoTQFT/pull/112);
it is the same implementation, not a second mathematical route. No other
pending #112 tools, #113 scientific records, sender checkpoint or divergent
ledger prefix is imported.

During publication, main advanced to `da53ed00` through PR #121. Receive that
main as the merge's first parent, preserve its complete ledger prefix and
replay only this batch's divergent event with the existing writer. The theory
implementation is unchanged; #121 is part of the new base, not this PR's net
diff. The combined publication head receives its own development gate.

## Complete path and ownership

```text
public original complete N/F/R read + bound exact Gram/twist witness
  -> one deadline-aware composite metric/ribbon check
  -> complete transparency, modular and fusion-character checks
  -> scoped TQFT output with original references and supplied witness
```

Theory owns the mathematical producer in the existing
`autotqft.realization.tqft_interpretation` module. `Verify` owns exact
mathematics; `julia_process.capture_process` owns pipe draining, the deadline
and process-group cleanup. The thin `unitary_modular_driver.jl` only decodes
and encodes the native call. Scalar and matrix paths share assembly of
already qualified modular data, not their different mathematical premises.

Full-chain owns actual task/Worker/comparison integration and role exposure.
Numerical methods co-reviews consequential observable meaning; this change
does not implement ED/DMRG, alter blind inputs or claim lattice realization.
The DSH repair in [PR #121](https://github.com/TanTsiChen/autoTQFT/pull/121)
is a separate full-chain delivery. There is no dependency on that repair.

## Inputs, guarantees and nonresults

Use `interpret_retained_category(root, profile=MATRIX_PROFILE,
witness=witness, seconds=native_wall_seconds)` after importing the existing
interpretation module. `MATRIX_PROFILE` is
`matrix-supplied-unitary-ribbon@v1`. Its
[input contract](../design/category-proposal-input.md#supplied-matrix-unitaryribbon-interpretation)
specifies the exact presentation reference, all Gram matrices and every twist.
The operation checks supplied values rather than trusting an earlier report.
The returned witness retains those exact values and the original subject.

An explicit positive finite budget covers the extra native operation,
including command resolution; original proof reading remains separate.
An optional progress callback observes internal phases and finite loop counts.
Observer failure cannot affect the mathematical result. Runtime failure and
timeout remain unresolved, with bounded native diagnostics where available.

No new category schema, parent solve/coherence rerun, proof store, persistent
certificate cache, current-code hash lock or automatic metric/twist solver is
introduced. Complete category intake remains available if this optional
interpretation is unavailable. A rejected Gram matrix says nothing about
existence of another compatible metric. A bad supplied twist refutes only
the supplied extra structure; symmetric/degenerate braiding cannot produce
UMTC predictions.

Complete matrix balancing proves each monodromy block is the indicated
twist ratio times the identity before those ratios are used for transparency.
This is not a trace-only inference. Exact S unitarity and complete sparse
fusion-character equations establish all Verlinde coefficients without a
second quartic contraction. A literal quartic C3 control independently checks
that reduction. All predicates and the full input denominator are retained;
no universal complexity or solver-speed claim is made.

## Qualification on the assembled publication source

The actual main-based producer head `423a31ef`, not merely its sender, passed:

- 101 Python interpretation, category-input and handoff tests (133.650 s).
- 169 native unitary-witness assertions, including non-self-dual C3,
  nonunitary-coordinate gauges, multiplicity-two Rep(A4), literal Verlinde
  contraction and inert-observer controls.
- 107 native refinement assertions covering pivotal/ribbon lineage, complete
  multiplicity blocks, Yang-Lee, gauge and relabelling controls.
- Shared native-process controls for live output, both pipes exceeding
  capacity, final partial lines, silent-child deadlines and failing observers.
- Source lifecycle inventory and its regression controls.

That combined focused run took 178.62 s, peak RSS 2,195,701,760 bytes,
zero swaps. These are host observations, not resource limits.

Original-proof qualification on the assembled source (2026-10-01) reused the
existing A2 and affine records without copying or reconstructing their
category databases. The A2 rank-seven/max-two positive reproduced its retained
S, twists, dimensions, D and anomaly exactly: genus 0--3 dimensions
`1, 7, 148, 9360`, central charge modulo eight `7`, all 1,635 F/133 R
isometries, 133 balancing blocks and 343 fusion-character equations.
It took 16.332 s with 59 progress events. The affine rank-eleven/max-nine
weighted metric returned `DEGENERATE` with all eleven transparent objects
(14.098 s); its saved identity metric remained a scoped `UNRESOLVED`
(16.042 s), not nonunitarizability. All 110 files across these original roots
were byte-identical afterward. The three-case process took 46.81 s,
peak RSS 1,822,785,536 bytes, zero swaps.

Reproduction inputs remain at `WORK/theory-a2-algebra.z4DQsJ/positive-proof`,
`WORK/theory-a2-unitarity.m6uP9l/result.json`,
`WORK/theory-a2-ribbon.wHUwTSFa/result.json` and
`WORK/theory-affine-metric.wfCcYKY1`. The affine `preflight.json` locates its
original proof relative to `WORK`. Build `gram` from each saved `metric` row
(join `channel` with `|`, retain `matrix`) and use saved A2 `theta` or explicit
all-one affine twists. Check the saved parent subjects against the public
exporter's `construction_context.subject` before calling the producer.

Focused commands in the configured environment:

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m unittest \
  autotqft.realization.tqft_interpretation_test \
  autotqft.realization.category_input_test \
  autotqft.realization.category_handoff_test
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.julia_process_test
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" prototype/jl/unitary_witness_test.jl
"$JULIA_BIN" --startup-file=no --history-file=no \
  --project="$JULIA_VERIFY_PROJECT" prototype/jl/refinement_checker_test.jl
```

The ordinary exact-head development gate runs at publication. Its result and
publication head belong in the PR. A development-gate pass is not whole M3
qualification, independent review or downstream receiving.

## Remaining receiving and lifecycle

Full-chain receives the producer on its actual combined head and supplies
the original-bound witness and explicit operation budget. Qualify real task
preparation, Worker reads and comparison, exact-value preservation,
unavailable interpretation without category rejection, and blind-role
exposure. Record the accepting source separately. The new profile is
deliberately absent from automatic CLI choices until that input is wired;
adding its name alone does not provide a witness.

No new research campaign is needed to receive this interface. Preserve the
existing original proofs and their producing source; producer qualification,
consumer integration, publication and the joint P1-A/P1-R release remain
separate claims.

The isolated publication checkout and bounded test logs live at
`WORK/theory-matrix-tqft-pr.6pIyniSZ`. Its creator owns cleanup after review;
no receiver should depend on that checkout once the source is published.
Temporary per-call inputs are removed by their existing owner. This batch
reuses the installed native environment and retains no copied category store.
