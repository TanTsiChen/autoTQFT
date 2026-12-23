# Grouped anyon encodings

The [verification rules](../design/exact-braid-capability.md#grouped-anyon-encodings)
extend a verified qutrit or Fibonacci qubit encoding to other particle types.
Each row below assumes a single choice of mobile anyon type throughout the
register. The count includes mobile particles only. Partners of vacuum
pairs, particles in unsuccessful trials and unused padding are excluded.

## Rank 26 and rank 16

The [original inputs](evidence/rank26-physics-2026-11-10/rank26-bosonic-fermionic-physics-certificate-20261111.zip)
use computational charge 5, triple total 22 and fermion 30. Repeated fusion
of each of the 14 non-invertible objects in the fermion centralizer reaches
all 16 objects in it. Each of the other ten non-invertible objects generates
the entire ambient category. Both sets contain the computational charge.

| Operation assumptions | Source types | 3 mobile | 6 mobile | 9 mobile | 12 mobile |
| --- | ---: | ---: | ---: | ---: | ---: |
| Selected splitting, bosonic | 24 | 1 | 16 | 3 | 4 |
| Selected splitting, fermionic | 14 | 1 | 10 | 3 | 0 |
| Vacuum pairs and collective readout, bosonic | 24 | 4 | 20 | 0 | 0 |
| Vacuum pairs and collective readout, fermionic | 14 | 4 | 10 | 0 | 0 |

Selected splitting always targets charge 5. For instance, charges 26, 27,
47 and 48 first give 5 at the fourth power, each with 129 fusion paths
counted with multiplicity. The preparation selects a single path.

Vacuum-pair preparation allows either orientation of the computational
charge and measurements modulo attachment of 30. The verifier checks
eight hidden attachment assignments per orientation. Reading the original
tree uses the first pair of groups. Reading the dual tree uses the last
pair in the reversed order of the tree. The protocol uses a consistent
orientation, pure braids and no measurement during gates. The counts are
for these constructions and do not establish optimality.

Across all sources the probability of preparing one accepted group is
greater than 1/40. Given three independently prepared groups, the probability
of the required triple total and one specified logical level exceeds 29/1000.
These are separate rational lower bounds under ideal operations. They do
not bound the fidelity of a microscopic experiment.

## Checks and reproducibility

The current source was tested with the pinned Python 3.12 requirements.
The six focused test modules passed 93 tests. The rank-26 tests compare
the shortest-path calculation with independent full tensor powers and
recompute the fermion centralizer from the original compact coordinates.
The original finite physical qualification passed its 13 controls.
The standalone register verification reconstructed the six-anyon actions
and reached joint rank 1689 across all 12 sectors at prime 241 and root 2.
Its verdict is `proved_conditional`.

The [original global admission](rank26-physical-capability-certificate-2026-11-10.md)
remains a separate earlier run. This development check did not repeat the
complete parent and all 676 tensor decompositions. The joined CLI rechecks
those premises before promoting any encoding. The implementation never
uses the archived success flag as proof.

From the current checkout with `PYTHONPATH=prototype`, the focused checks run with

```sh
python -B -m unittest \
  autotqft.verification.braid_capability_test autotqft.verification.encoded_braid_test \
  autotqft.verification.fermion_encoding_test autotqft.verification.centre_test \
  autotqft.verification.category_braid_test autotqft.verification.grouped_braid_test
```

For the conditional register replay, use `encoded_braid` with the extracted
`input/encoded.json`, `--prime 241 --root 2 --grouped-encodings` and a fresh
`--output` file. For the full joined check with fermion data see the
[command and scope](../design/exact-braid-capability.md#checking-additional-sources).

## Independent Fibonacci example

The ordinary complete-category verifier returned `proved` for the
[A1 level 3 input](../../prototype/fixtures/braid_capability/a1-level-3.json)
with `--grouped-encodings`. The request used an empty sector list and
`max_conductor=48`. The certificate used the rule
`braiding_only_from_complete_category`, an empty sector list, the global
rule `fibonacci_subcategory` and the label `"2"`. This parent has two
non-invertible types. Four particles of type 2 or four pairs of type 1
with pair total 2 implement the same vacuum-total qubit. Complete Fibonacci
subcategory admission precedes this step, so the fusion table alone cannot
establish the gate claim.
