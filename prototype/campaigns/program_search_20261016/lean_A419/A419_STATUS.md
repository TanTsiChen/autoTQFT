# A419: status of the formalization (`A419.lean`)

The existing statements and definitions are unchanged. Every Part I `sorry` is filled.
The only `sorry` left in the project is the open Part II theorem `a419_group`.
`#print axioms` shows only `propext`, `Classical.choice` and `Quot.sound` for every proved
theorem below. The file contains no `axiom`, `admit`, `opaque`, `implemented_by` or
`native_decide`.

**Build note.** `lean-toolchain`/`lakefile.toml` name `v4.35.0-rc3`, but `lake-manifest.json`
pins Mathlib commit `8f9d9cff…` (input rev `v4.28.0`), and only Lean `v4.28.0` was available
here. `lake build A419` succeeds with that toolchain and Mathlib. To keep the proofs
version-robust I avoided unrestricted `simp`, used deprecation-free lemma names (for example
`Finset.card_filter_add_card_filter_not`), and proved small numeric facts such as `m < 2^m` and
`m² + m ≤ 3^m` by hand. I could not compile against `v4.35.0-rc3` itself.

## Part I: everything proved

| Theorem | Content | Proof idea |
|---|---|---|
| `two_le_b`, `b_lt_four` | `2 ≤ b < 4` | `0 ≤ √5 < 3` |
| `fib_equality` | `1 + φ² = b` | `(√5)² = 5` |
| `prod_closure` | `x ≤ b^(m-1)`, `y ≤ b^(n-1)` ⇒ `xy ≤ b^(mn-1)` | `(m-1)+(n-1) ≤ mn-1`; case `y < 0` separately |
| `k_prod` | `k(G×H) = k(G)k(H)` | explicit bijection `ConjClasses (G×H) ≃ ConjClasses G × ConjClasses H` |
| `pgroup_classes` | `|P| = pⁿ ⇒ n(p-1)+1 ≤ k(P)` | class equation without the identity class: `k(P)-1` powers of `p` summing to `pⁿ-1`; arithmetic lemma `card_ge_of_powers_sum_dvd` (base-`p` carrying, by induction on `n`) |
| `pgroup_card_le` | `|P| ≤ 2^(k(P)-1)` | `p ≤ 2^(p-1)` |
| `a419_pgroup` | `|P| ≤ b^(k(P)-1)` | `2 ≤ b` |
| `a419_nilpotent` | A419 for finite nilpotent groups | `G ≃* Π p, Π P : Sylow p G, P` (`isNilpotent_of_finite_tfae`), then the general product rule `a419_pi` (`k` of a finite product is the product of the `k`s, `k_pi`) |
| `a419_comm` | A419 for abelian groups | `k(G) = |G|` and `n ≤ 2^(n-1)` |

Supporting results that may be useful later: `k_pi` (k of a finite product), `k_congr`
(k is an isomorphism invariant), `a419_pi` (A419 is closed under finite direct products) and
`a419_of_mulEquiv`.

## Mis-formalization check

None of the statements is mis-formalized. Natural-number subtraction in `k G - 1` does no
harm because `k G ≥ 1` (`one_le_k`). `prod_closure` holds as stated even for negative `y`,
because `0 ≤ x` is assumed. `pgroup_classes` holds for every `n`, including `n = 0`. So no
corrected versions were needed.

## Part II: `a419_group` remains OPEN (`sorry`)

The general statement implies `k(G) ≥ 1 + log_b |G|`. That is a logarithmic lower bound on
the number of conjugacy classes (Brauer's Problem 3 / Bertram's question), and it is not
settled here.

### New theorems (all proved)

* **`classes_normal_count`** (counting lemma). Let `A ⊴ G`, and suppose every class of `G`
  meeting `A` has at most `s` elements. Then for some `t`: `|A| ≤ 1 + s·t` and
  `t + k(G/A) ≤ k(G)`. Here `t` is the number of non-identity classes inside `A`; the classes
  outside `A` map onto the non-identity classes of `G/A`.
* **`ncard_conjClass_le_index`**: if `H` centralizes `x`, the class of `x` has at most `[G:H]`
  elements.
* **`a419_of_central`** (central extensions): if `A ≤ Z(G)` and `G/A` satisfies A419, then so
  does `G`. This follows from `k(G) ≥ |A| + k(G/A) - 1` and `|A| ≤ b^(|A|-1)`.
* **`a419_of_abelian_normal`** (abelian normal subgroups): let `A ⊴ G` be abelian with
  `m = |G/A|`. If `m² + m ≤ 3^k(G/A)`, then `G` satisfies A419. Classes in `A` have size
  `≤ m`, so `k(G) ≥ ⌈(|A|-1)/m⌉ + k(G/A)`. The rest is the arithmetic in
  `abelian_normal_arith`, together with `3 ≤ b`.
* **`a419_metabelian`**: every finite **metabelian** group (abelian commutator subgroup)
  satisfies A419. Take `A = G'`; then `G/G'` is abelian, so `k(G/G') = m` and
  `m² + m ≤ 3^m`. This covers, for example, all dihedral and generalized dihedral groups,
  `AGL(1,q)`, and Frobenius groups with abelian kernel and abelian complement. It also covers
  every group with an abelian normal subgroup whose quotient is abelian.
* **`a419_of_center_quotient_metabelian`**: if `G/Z(G)` is metabelian, then `G` satisfies
  A419. Examples include `SL(2,3)` and all central extensions of metabelian groups.

### Still open / not attempted

* `a419_group` in full generality.
* Groups of order `pᵃqᵇ` (or solvable groups in general). As far as I know, the best known
  lower bounds on `k(G)` for solvable groups are not linear in `log |G|`, so the statement
  also looks open for this class. I did not attempt it.
* Frobenius groups with non-abelian kernel or non-abelian complement. These are covered only
  when they fall under one of the theorems above.
