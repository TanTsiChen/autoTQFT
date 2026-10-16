# Round 5 physical-process search

The read-only source material is in `inputs/`. `CARDS.md` records 17 new
guesses, their smallest drawn cases, exact tests, and verdicts. Scripts and
machine-readable evidence are in `scripts/` and `results/`.

All Python execution and testing must use:

```bash
<conda init script> && conda activate <local-python-env>
python scripts/reproduce.py
```

The replay uses integer multiplication tables, rational arithmetic, exact
SymPy algebra, permutation groups and binary linear algebra. It does not
use the supplied rounded-character routine. Categorical existence and the
general classification/exponent theorems are external mathematical inputs;
the scripts test the stated exact consequences and examples.

Run a component with `python scripts/reproduce.py --part NAME`, where NAME
is `groups`, `group_cards`, `twisted`, `algebraic`, `measurements`, `symbolic`,
or `audit`. The full command runs each component and then the audit. Runtime
depends on SymPy; the present corpus runs in well under two minutes. No
network access is needed for reproduction. The audit verifies every input
SHA-256, the 17 card fields/verdicts, and the final-message length.

The final full replay passed in `<local-python-env>`. Its audit records 17 cards,
all 22 input hashes unchanged, and a 1,889-character final-message draft.
No unresolved card is counted as a survivor.

| File in `results/` | Content |
|---|---|
| `input_hashes.json` | Original hashes of all 22 read-only inputs |
| `groups.json` | 289 presentations, exponents, double ranks, subgroup counts and coverage |
| `condensations.json` | All subgroups and normal subgroups of the corpus; electric/magnetic conductor checks |
| `walls.json` | 221 equivariant wall records with orbit/stabilizer ranks and center-derived exponents |
| `twisted.json` | Cyclic twists, admissible quotient inflations, C11:C5 inflation and type-III cocycles |
| `group_cards.json` | Primitive cost-6 algebra, A4 chains, D8 bosons, finite Hurwitz image, S3 indicators |
| `algebraic_cards.json` | SU(2) conductor costs, dimension fields, reachable abelian children, defects and TY indicators |
| `measurements.json` | Exact Weyl twirls, stabilizer closure, toric-code syndromes and Choi partial transpose |
| `symbolic.json` | High-power controls and the formula index |
| `arithmetic_proofs.txt` | All-group divisibility proofs, wall conservation and all-power derivations |
| `literature_access.json` | Failed external retrieval attempts, with their actual errors |
| `literature.json` | Claim-scoped references and novelty limitations |
| `cards.json`, `audit.json` | Generated verdict registry and final integrity/coverage audit |

Counts of presentations include duplicates and are not counts of group
isomorphism types. The abelian group enumeration is exhaustive through
order 60; the nonabelian enumeration is not. The all-group arithmetic
arguments in `arithmetic_proofs.txt` provide separate analytic coverage of
the required small-group window, twisted doubles and condensations. They
use the stated classification theorems; they do not construct every
algebra or modular datum. Wall records do not contain full fusion tensors.

The ring catalog is inspected only for its evidence grade, not used to
assert realizability. No generic F/R or pentagon solver is run. The finite
measurement models are logical-channel/protocol statements; they are not
claims to classify intrinsic mixed-state topological order.

`final_message.txt` is the evolving final response, kept below 4,000 characters.
The search is unresolved. `FLAGSHIP.tex` is conditional on qualification;
its absence means that no flagship was certified. E01 remains unqualified
because no current novelty certificate, verified open-problem reduction,
or smallest open case was established. External literature access failed;
the references are not described as freshly read full texts.
