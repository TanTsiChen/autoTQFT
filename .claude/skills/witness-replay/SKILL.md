---
name: witness-replay
description: Replay emitted witness@v1 certificates engine-free through the SparsePolys chain, flipping their trust annotation from "engine - Singular" to "replayed". Use after any certificate campaign that emitted witnesses, and whenever a completeness claim's trust basis is questioned.
---

# Engine-free witness replay

The point (docs/design/replayable-witnesses.md, trust residual T1): a replayed witness removes
Singular from that claim's trust base — the replayer checks cofactor identities, ideal
membership, Buchberger S-polynomial reduction and the combinatorial vdim/emptiness claim using
only rational/cyclotomic arithmetic + SparsePolys. No sampling: the flip is per-certificate
and total, so replay EVERY witness a campaign emitted.

```
julia --project=prototype/jl prototype/jl/witness_replay.jl <witness_root> <ring_spec_dir> <hex_spec_dir>
```

- Strata witnesses live at `<witness_root>/<ring>/strata_pivot*.json` and replay against the
  ring's N alone; hexagon witnesses at `<witness_root>/<name>_hex.json` replay against (N, F)
  of the solved spec.
- Set `RESULTS_JSONL=<file>` to capture structured rows (logs are never data carriers).
- Exit 1 means at least one replay FAILED — that is a finding, not a nuisance: the checks dict
  in the row says which binding/check broke (gens_sha mismatch = the witness doesn't bind to
  this N/F; buchberger/membership failure = the emitted basis is wrong). Do not re-emit and
  retry to make it pass; report it and record it in the ledger.
- A SKIP (no spec found) is a coverage hole, not a pass — account for every skipped item.

Interpretation caveats (recorded residuals, do not re-litigate): the replayer rebuilds
generators through the same Solve builders the emitter used (common-mode T2 — E3 dual
implementation and Lean E4 are the closure paths); radical-path claims remain engine-cited
until squarefree witnesses land (T1 residual). After a full sweep, feed replay counts into the
campaign's results/report with its full emitted-certificate denominator and
every failed or skipped item. The retired debug coverage report is not a
current campaign gate; replay its historical records at their producing source.
