# Multiplicity budget campaign records (T-TQFT-MULT-SEARCH-20260927)

Inert, claim-scoped copies of the programs and delegation records that the
report `docs/reports/multiplicity-budget-conjecture-2026-09-28.md` and the
campaign report `docs/reports/tqft-multiplicity-campaign-2026-09-27.md` cite
as living in the machine-local work root. Absolute work-root paths are written
`$AUTOTQFT_WORK`. Nothing here is a live owner, a test, or an entry point.

- `scratch/`: the main-workflow and referee check programs (Python, shell,
  scratch Lean), with the small text outputs the reports cite. Caches, pickled
  scans, PDFs, literature texts and logs stay machine-local.
- `lean_audit/`: the axiom audit drivers for `prototype/lean_budget/`
  (`Axioms.lean`, the original 54 declarations; `AxiomsAll16.lean`, the final
  305). Run from the Lean package directory with `lake env lean <file>`.
- `lean_delegation/`: the prompt and final message of every gpt-6-astra
  package that wrote a Lean module (the modules themselves are in
  `prototype/lean_budget/`; each was re-verified by the main workflow).
- `lean_reviews/`: the prompt and final message of every read-only
  gpt-6-astra review (review3 has no final message: it ended in an upstream
  rate limit; its findings were salvaged from its log).
