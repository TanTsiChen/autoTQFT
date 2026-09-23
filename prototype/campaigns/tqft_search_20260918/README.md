# tqft-search campaign records (2026-09-18 to 2026-09-20)

Inert copies of the machine-local files behind
[the campaign report](../../../docs/reports/tqft-search-method-development-2026-09-18.md)
(task `T-TQFT-SEARCH-20260918`, sessions 01 to 29). They were written under
the machine-local work root during the campaign and are copied here so a
reader of the report can see the programs it describes. Nothing in this
directory is reviewed source, a verifier, a release, a novelty claim or
product state; every file keeps the authority it had in its run root, which
for generated methods is `untrusted_proposal_only_no_verdict_no_writer`.

## Layout

| Path | Content | Executable-source lifecycle |
| --- | --- | --- |
| `tools/analyze_retained.py` | Post-hoc floating-point reading of retained scalar N/F/R roots (`validations/NNNN/SPEC.json`): dimensions, transparency from the monodromy, S-matrix invertibility, fusion rules. Decides nothing. | claim-scoped |
| `tools/match_anyonwiki.py` | Fusion-ring isomorphism of a retained presentation against the locally cached AnyonWiki ring list (rank <= 9). Web-cached HTML and floating point only. | claim-scoped |
| `tools/open_cells.py` | Mining of open braided cells in the cached AnyonWiki list (blank BFC flag). | claim-scoped |
| `tools/family_screen.py` | Shape screen of a retained ring against the standard families for ranks above the cached list. Its test list is the one the report corrects twice (solvability on the global dimension, the even metaplectic shape). | claim-scoped |
| `tools/memwatch.sh` | The operator-side memory guard used on 2026-09-20 after a memory leak in an external tool. It is not a project watcher under the read-only watcher rule; it terminated processes and is kept only as the record of what ran. | claim-scoped |
| `tools/analysis-sessions-01-02.txt` | Output of `analyze_retained.py` over sessions 01 and 02. | text |
| `sessions/NN/brief.txt` | The brief handed to the proposer of session NN. | text |
| `sessions/NN/launch.sh` | The exact launch driver of session NN: frozen checkout, budgets, ceilings, method roots, run root. | claim-scoped |
| `sessions/NN/verify.sh` | The dedicated standalone verification driver for one candidate of sessions 13 and 16 (the rank-22 control ran from `sessions/16/verify.sh`). | claim-scoped |
| `sessions/NN/run_root.txt`, `verify_root_*.txt` | The run root or verification root the driver wrote, under the work root. | text |
| `sessions/01/LAUNCH_RECORD.md` | The pre-launch classification record for sessions 01 to 04. | text |
| `sessions/28/final_report.txt` | The proposer's final message of session 28. | text |
| `methods/<run root>/` | The `method-experiments/` tree of each run root: `index.json`, and per method `METHOD.json`, `CONCLUSION.*` and per version `VERSION.json`, `STATEMENT.json`, `RATIONALE.md`, `QUALIFICATION.json` (when qualified) and the generated sources `method.py.txt`, `program.py.txt`, `kit.py.txt`. | inert text (`.py.txt`), not executable source |

## What is not here

- The run roots themselves (`$AUTOTQFT_WORK/dsh-runs/tqft-search-*`): worker
  ledgers, candidates, retained `validations/NNNN` roots and logs.
- Each method version's `experiments/` outputs and the `reused/` copies of
  other runs' methods (about 156 MB together). The retained evidence a
  qualification binds is reopened from the run root, never from this copy.
- The dedicated verification receipts under `$AUTOTQFT_WORK/dedicated-verify`
  (including the rank-22 `PROVED` receipt), which are retained evidence.
- The cached AnyonWiki pages the tools read (`$AUTOTQFT_WORK/tqft-search/anyonwiki`),
  which are external-source material.

## Normalization applied to the copies

- Absolute paths under the user's work root were replaced by `$AUTOTQFT_WORK`
  in `launch.sh`, `verify.sh`, `run_root.txt`, `verify_root_*.txt` and
  `analysis-sessions-01-02.txt`. The drivers source `.autotqft/env.local`
  before using it, so they run unchanged.
- `family_screen.py` and `open_cells.py` lost a redundant `sys.path.insert`
  line; a script's own directory is already first on `sys.path` when it is run
  directly, which is how they import each other.
- `match_anyonwiki.py` reads the cache location from `AUTOTQFT_WORK` with the
  original path as the default.
- The generated method records are byte-identical to the run roots. Their
  digests (`source_sha256`, `program_sha256`, `kit_sha256`,
  `statement_sha256`) are recomputable from the copied files.

## Running the tools

```sh
source .autotqft/env.local
"$AUTOTQFT_PYTHON" prototype/campaigns/tqft_search_20260918/tools/analyze_retained.py \
  "$AUTOTQFT_WORK/dsh-runs/<run root>/validations/0001"
"$AUTOTQFT_PYTHON" prototype/campaigns/tqft_search_20260918/tools/family_screen.py \
  "$AUTOTQFT_WORK/dsh-runs/<run root>/validations/0001"
```

They need NumPy and, for `match_anyonwiki.py` and `open_cells.py`, the cached
AnyonWiki pages. Their output is a diagnostic reading with no authority, as the
report's nonclaims state.

## Boundary

ADR 0057 keeps generated code out of trusted source: a method proposal runs
only in its confined execution and its output enters the chain as data. This
directory does not install, import or qualify anything. Reviewed installation
of any of these methods as a repository program remains a separate human
decision.
