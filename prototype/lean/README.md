# Lean research checks and the based-ring prototype

The host-independent [selected-theorem entry](../autotqft/backends/lean.py)
builds a research module, uses Lean's bundled kernel replayer and inspects named
propositions with [ResearchAudit.lean](ResearchAudit.lean). It does not depend
on the based-ring definitions or a category record. The
[operator guide](../../docs/INSTALL_AND_OPERATE.md#checking-research-proofs)
owns commands, outcomes, extra-axiom handling and the execution trust boundary.
The core category verifier does not depend on this optional backend. It is not
a default research route or a requirement to formalize every intermediate
claim. Select it for a consequential proposition when its whole formalization
cost is justified; reuse sufficient exact certificates without re-proving them.
When selected, safety and actual axiom declarations/origins matter, not merely
a successful build or familiar axiom names. Step diagnostics remain separate
from machine-readable inspection output.

## Based-ring formalization scope

The formal counterpart of the [Python based-ring checker](../autotqft/verification/based_ring.py).
One generic kernel checks per-candidate theorems generated from data; no
candidate theorem is hand-written.

The implemented E4 scope is based-ring validity only. It is not an E4 proof of
the scalar causal family, pentagon/hexagon, exact category equivalence,
symmetry-family construction, current-view, or product genesis. Those remain
separately graded claims in the roadmap.

## Architecture

- **`BasedRing.lean` -- the generic based-ring kernel.**
  - `Presentation n` -- a candidate as data (fusion table, unit, dual);
  - `Axioms P` -- the based-ring axioms of
    `docs/THEORY_AND_REALIZATION_CONTRACTS.md` section 3.1 as **Props** (the
    mathematical claim);
  - `checkAll P` -- a computable Boolean decision procedure;
  - `checkAll_iff : checkAll P = true ↔ IsBasedRing P` -- **soundness and
    completeness**, proved once and generically. So a `checkAll = true`
    certificate implies the real axioms, and a failing check refutes them -- the
    Boolean procedure is not taken on faith.

  No mathlib: finite integer arithmetic only. mathlib enters at the
  fusion-category / number-field layer, not here.

- **`PartialCanonical.lean` -- rank-independent pruning soundness.**
  - models an L0 partial binary table as fixed or unknown coordinates;
  - models the current and one relabelled lexical coordinate order;
  - proves that a fixed first difference `current=1`, `relabel=0`, preceded
    only by fixed equal coordinates, survives every completion;
  - therefore proves that every such completion is noncanonical under the
    relabelling. Unknown earlier coordinates establish no witness and remain
    fail-open.

  The theorem is the generic mathematical reason the Julia partial-canonical
  candidate may prune; finite ranks-two-through-seven differential evidence
  remains a separate implementation-qualification obligation.

- **`IncrementalAssociativity.lean` -- dependency-based rechecking.**
  A computation depending only on coordinates outside a changed set is
  unchanged; a previously true skipped equation therefore stays true.
  The implementation must separately establish the equation's complete
  support/watch relation. The theorem is not itself qualification of that code.

- **`../gen_lean_cert.py` -- the generator.** Reads a `BasedRingPresentationSpec@v1`
  JSON, decides the outcome with the exact engine, and emits a
  `<output>/<name>.lean` that builds the `Presentation` literal and proposes:
  - PROVED -> `IsBasedRing cand` via `isBasedRing_of_check _ (by decide)`;
  - DISPROVED -> `¬ IsBasedRing cand` via `not_isBasedRing_of_check _ (by decide)`;
  - INPUT_INVALID / INPUT_INCOMPLETE / UNSUPPORTED -> skipped (an input-layer
    failure the typed `Presentation` cannot represent, so not an E4 claim).

  Each header carries the historical JSON content digest. Generation does not
  invoke Lean: its report is `GENERATED` / `NOT_CHECKED`, never `VERIFIED` or
  released evidence. It accepts a fresh external output directory, so source
  qualification need not write into the frozen checkout. The old generic
  pre-ledger store is retired; digest and generated theorem bytes are unchanged.
  Small tables use the pure kernel (`decide`); larger tables fall back to
  `native_decide` (compiled evaluation, with additional native-computation
  axioms and compiler/execution trust). The selected-theorem inspector reports
  the actual transitive axioms; their names vary with the toolchain.

## Check

From the repository root, after the [local environment setup](../../docs/INSTALL_AND_OPERATE.md#first-installation):

```sh
./prototype/lean/check_certs.sh
```

This builds the three generic kernels and checks all generated fixture
theorems. It uses the configured Python and a fresh directory under
`AUTOTQFT_WORK` (or the system temporary directory). Success removes only that
disposable directory; failure retains the generated inputs and reports their
path. Existing `certs/` and completed evidence are never deleted or overwritten.
Input-layer failures are skipped, not refuted; zero generated theorems fails.

For one selected theorem, use a fresh external output directory and retain its
actual check output when evidence is needed:

```sh
"$AUTOTQFT_PYTHON" -B prototype/gen_lean_cert.py \
  prototype/fixtures/fibonacci.json "$AUTOTQFT_WORK/selected-lean-proof"
cd prototype/lean
lake build
lake env lean "$AUTOTQFT_WORK/selected-lean-proof/fibonacci.lean"
```

Generation is not a Lean check. A successful Lean check establishes the encoded
theorem within its declared trust scope, not F/R coherence or release authority.

## Grading

A successful Lean invocation checks the generated theorem within this declared
kernel/compiled-evaluation trust scope. Generation alone supplies no such
evidence. A selected release/assurance profile, including any required fresh
independent replay and canonical-input binding, remains a separate obligation;
there is no automatically activated project-wide `VERIFIED` view.

`certs/` is generated (gitignored). Retain any selected checked certificate and
its actual check evidence outside the checkout; do not rewrite completed data.
