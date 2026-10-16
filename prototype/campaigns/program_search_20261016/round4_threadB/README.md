# Reproducing the round 4 thread B experiments

The input directory is immutable. New source code belongs in `scripts/` and
machine-readable output in `results/`. `CARDS.md` is the research ledger;
`FLAGSHIP.tex` records the candidate audit, including a negative outcome if
no candidate qualifies.

Activate the required environment before every computation:

```bash
<conda init script>
conda activate <local-python-env>
```

Replay all experiments and the integrity audit:

```bash
python scripts/reproduce.py
```

The runner verifies the active environment. It executes, in order:

1. `scripts/run_groups.py`: exact centralizer character degrees for 298 group
   presentations, 269 wall records, and 1,247 adapted electric–magnetic pairs.
2. `scripts/mechanisms.py`: modular-data collisions, Borromean traces, 209
   twisted cyclic doubles, interferometer tests, entropy and wall witnesses.
3. `scripts/high_power.py`: parity-resolved fiber products, boundary cocycles
   with arbitrarily large detection genus, and fringe orthogonality.
4. `scripts/audit.py`: independent hook-length and group-family formulas,
   dimension checks, the 16 card verdicts, and before/after input hashes.

The full run completes locally without external data access (runtime varies).
For a single subsystem, invoke its script directly after activating conda.
Use `python`, not `python3`.

`scripts/exact_groups.py` builds finite group tables and uses **rational CRT
projectors in the class algebra** to recover character degrees. It does not
round numerical eigenvectors. It checks all associativity triples for each
constructed table of order at most 60. Larger groups come from standard
permutation, affine, and matrix constructions. Python, NumPy, and SymPy are
the only mathematical software dependencies.

The 298 records are presentations with repeated isomorphism types. Only the
102-type abelian subcorpus exhausts its order window; this is **not** an
enumeration of all groups of order at most 60. Wall records contain dimensions
and ranks, not complete fusion tensors. Twisted nonabelian tests are restricted
to the specified C11:C5 pair. No survivor or complete gauntlet pass is claimed.

The most useful result files are:

| File in `results/` | Contents |
|---|---|
| `audit.json` | Final checks, coverage counts, verdicts, and input integrity |
| `group_corpus.json` | Groups, centralizers, exact degrees, double spectra, noise algebra dimensions |
| `group_progress.jsonl` | Per-group checkpoints, flushed as each record completes |
| `wall_corpus.json` | H-conjugacy orbit/stabilizer wall spectra |
| `sequential_condensations.json` | Explicit subgroup pairs and adapted costs |
| `modular_tomography.json` | Exact 49-label S,T permutation and Borromean witnesses |
| `twisted_cyclic.json` | Twists and all tested cyclic magnetic descents |
| `measurement_entropy.json` | Small exact physical counterexamples |
| `boundary_intersections.json` | Pairwise-equal but triple-unequal boundary fixtures |
| `boundary_genus.json` | Genus thresholds and product/fiber-product label counts |
| `fiber_products.json` | Exact all-k replay of the supplied A13 kill |
| `parametric_formulas.json` | Closed group-family formulas independently checked |
| `literature.json` | Citation scope and unsuccessful external retrieval attempts |
| `input_hashes_before.json`, `input_hashes_after.json` | Immutable-input audit |

`FLAGSHIP.tex` is a failed-search report with full definitions and proofs of
the retained counterexample families. It deliberately contains no proposed
flagship. `CARDS.md` distinguishes numerical observables, bare modular-data
identities, and categorical existence supplied by standard constructions.
Novelty remains uncertified because live literature retrieval failed.

The requested TeX source is provided. The local MiKTeX invocation produced no
output or artifact and was interrupted; a compiled PDF is not included.
This optional build attempt is recorded in `results/latex_build.json`.
