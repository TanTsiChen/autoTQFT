# Multiplicity budget: automated-prover and consultant records (2026-10-07 to 2026-10-15)

Inert, claim-scoped copies of the records behind the second Lean phase of the
multiplicity budget conjecture. This phase followed
`docs/reports/multiplicity-budget-conjecture-2026-09-28.md` and
`../tqft_mult_20260927/`. Absolute work-root paths are written
`$AUTOTQFT_WORK`. Account identifiers and host settings are replaced by
placeholders. Nothing here is a live owner, a test or an entry point.

- `writeup/mb-ai-conjecture.html`: the case-study write-up. It covers
  provenance (the conjecture first appears in the output of a gpt-6-astra
  research session on 2026-09-28), the machine-checked status, the near-group
  equivalence for pointed `K`, the remaining open case, the errors that
  formalization caught, and the related literature.
- `aristotle/`: the prompts sent to the Aristotle automated prover (Harmonic),
  by layer and round, and the polling script.
  - `proj/Gaps.lean` holds the original eight open inputs.
  - `layer1`–`layer5` built Drinfeld-centre theory.
  - `layer6` worked on the budget theorem itself (rounds 2–23).
  - The resulting Lean modules are in `prototype/lean_budget/`.
- `codex_routes/route1`–`route9`: the prompt, final message, proof notes
  (`.tex`), scripts and small exact results of each read-only or sandboxed
  gpt-6-astra consultant run on the open core. Route 5 ended in an upstream
  rate limit; its findings were carried into route 6.

## Status at the end of the phase

`prototype/lean_budget/Budget.lean` proves `budget_theorem : Conjecture` from
`budget_core_N_ge_five`. That theorem is split into one proved case and two
cases that are still `sorry`:

- **Proved:** pointed `K` with `N ≡ 2 (mod 3)` and `3 ∣ k`
  (`no_pointed_of_two`).
- **`sorry`:** pointed `K` outside that family. For pointed `K` the conjecture
  is equivalent to the nonexistence of near-group categories `G + m` with
  `m > 2|G|`, an open question in the literature.
- **`sorry`:** non-pointed `K`. If `K ≃ Rep(G)` for `G` one of `S3`, `Q8` or
  `Dic3`, a realization is impossible; these are proved, but as separate
  theorems with that equivalence as a hypothesis. `Rep(D4)` and `Rep(A4)` are
  open.

Every other declaration is proved. Each one depends only on `propext`,
`Classical.choice` and `Quot.sound`, with no `native_decide`. The main workflow
rechecked this by a full local build and `#print axioms` after every round.
The conjecture remains a conjecture. `prototype/lean_budget/BUDGET_STATUS.md`
is the detailed ledger, written by the prover and checked by the main
workflow.
