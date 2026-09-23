# tqft-search-01 launch record (machine-local, not committed)

- Goal (user, 2026-09-18): a potentially new TQFT and the method/program that finds it.
- Experiment: P1-A model-driven category search through the `method-development` program (ADR 0057), one accounted `--mode run` session.
- Source: frozen detached worktree `~/autoTQFT-data/work/checkouts/tqft-search-ea5ced44` at main `ea5ced44` (clean; env.local copied; dsh bundle built; theory env: Julia exact-core gate passes; known CPython 3.11/pin mismatch as on all prior sessions on this machine).
- Model contract: route `relay-openai`, model `gpt-6-astra`, reasoning effort `max` (relay probe returned HTTP 200 / response.completed for effort max on 2026-09-18).
- Allowed information: program skill, `describe` output, the brief in `brief.txt`, the model's own knowledge, typed worker feedback. No external records, retained data or verifier internals. Firewall class `source_blind`.
- Output profile: complete scalar N/F/R presentation (rank <= 12 requested, family ceiling 16) -> completion -> qualified exact verifier -> SP2 identity -> retained root under `<run root>/validations/NNNN`.
- Deterministic floor: the registered constructor families already retained (pointed, TY, A1 levels 1-4, SO(5)_2, dihedral, dicyclic, affine-prime, A4, S4, D(S3), Z2xZ4 extension, stacking). Success question: complete verified identities outside that floor, with non-degenerate braiding (checked post hoc by me from R monodromy), and not matching standard catalogues (post-hoc separate comparison; never a novelty claim).
- Budget: `--slots 16`, validation 16 (one per slot), `AUTOTQFT_METHOD_MAX_VERSIONS=8`, `--identity-budget 3600`, confined execution 60 s per input. Host: 24 GiB RAM, 12 cores, load ~3.6 before launch; expected worker peak well under budget (rank <= 12 scalar).
- Possible outcomes: terminal positive identities; verifier rejections (counterexamples); nonresults (unsupported, invalid output, implementation failure, resource stop, unresolved identity); relay overload -> failed attempt (no manifest). All are recorded; none is a category claim except retained terminal roots.
- Expected terminal artifact: `<run root>/autotqft-dsh-run.json` (written last). Progress: `<run root>/worker.log`, `worker/ledger.json`.
- Process: tmux session `autotqft-tqft-search-01`, window `compute` (launcher) and `progress` (tail of worker.log). One passive watcher (this session) only.
- Resume boundary: none (a failed attempt is re-run with a fresh run root).
- Public consumer: evidence readers (reopen), `scripts/dsh_yield_report.py`, then `category_handoff` for a selected retained validation.

## tqft-search-02 (launched 2026-09-18 ~12:02 local, concurrent)

Same frozen checkout, route/model/effort, budgets and process layout as 01 (tmux `autotqft-tqft-search-02`, own run root under `dsh-runs/tqft-search-02-*`). Distinct question: rank 8-16 non-pointed non-degenerate multiplicity-free braided categories leaving the standard families (brief in `02/brief.txt`). Concurrency admitted with measured headroom: session 01 worker ~150 MB RSS plus a transient Julia identity process ~0.6 GB; host load ~3.6 on 12 cores before launch. Yield point if pressure rises: let 01 finish first; do not start a third model session.

## tqft-search-03 (launched 2026-09-18 ~12:28 local)

Frozen checkout `~/autoTQFT-data/work/checkouts/tqft-search-844b78e7` at local commit `844b78e7` (main `ea5ced44` plus the bounded emitted-presentation ceiling override; focused suites pass: method_development 12, lattice_research, dshworker 28, bundle vitest 68/69 with the pre-existing numerical collect smoke failing). Same route/model/effort and budgets; `AUTOTQFT_METHOD_MAX_OUTPUT_BYTES=16777216`. Question: fusion-changing constructions (zesting with nontrivial associative data, non-product condensations, equivariantizations) at rank 8-16 outside pointed/TY/SU(2)_k/PSU(2)_k/SO(N)_2/(twisted) group doubles/products (brief in `03/brief.txt`). Session 02 finished before this launch; session 01 still running (two concurrent sessions).

## tqft-search-04 (launched 2026-09-18 ~12:47 local, concurrent with 03)

Same frozen checkout `tqft-search-844b78e7`, route/model/effort, budgets and 16 MiB ceiling. Question: braided zestings of D(S3) with nontrivial associative data lambda(1,1) = B (sign boson), secondary D(D5) and parity-twist combinations (brief in `04/brief.txt`). Motivation (machine-local, not supplied to the proposer): the associatively zested D(S3) fusion ring is isomorphic to AnyonWiki ring FR^{8,2}_15, whose FC/PFC/UFC/BFC flags are blank (MFC listed F). A verified braided categorification would be a potentially new braided fusion category; a non-degenerate one would conflict with the listed MFC flag and must go through the external-claim process before any statement.
