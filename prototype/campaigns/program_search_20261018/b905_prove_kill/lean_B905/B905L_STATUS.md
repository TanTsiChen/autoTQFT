# B905L — Round 2 status

Everything before the "Round 2 targets" header in `B905L.lean` is unchanged. The two Round 2
statements (`weighted_triplyEven`, `semispin_bound`) are also unchanged; only their `sorry`
bodies were replaced. All new material comes after that header.

## Summary

| Item | Lean name | Status |
|---|---|---|
| W. Weighted triply-even bound | `B905.weighted_triplyEven` | **proved** |
| S. Semispin numerical bound | `B905.semispin_bound` | **proved** |
| L. Formal statement | `B905.LatticeL.lattice_core_L` (+ definitions below) | stated; **OPEN** (`sorry`) |
| L, toral kernel bound | `B905.LatticeL.toral_kernel_card_sq_le` | **proved** |
| L, orbit count | `B905.LatticeL.card_eq_kernel_mul_image` | **proved** |
| L for toral actions (all `S a = I`) | `B905.LatticeL.lattice_core_L_toral`, `lattice_core_L_toral'` | **proved** (in the stronger form `2r ≤ c`) |
| L when the isometry image is small | `B905.LatticeL.lattice_core_L_of_small_image` | **proved** |
| Toral bound is sharp; L's hypotheses can be satisfied | `B905.LatticeL.toral_bound_attained` | **proved** (explicit `E8` example, `c = 8`, `r = 4`) |

All proved results depend only on `propext`, `Classical.choice`, `Quot.sound` (checked with
`#print axioms`). `lattice_core_L` is the only `sorry` in the file. There is no `axiom`, `admit`,
`opaque`, `implemented_by` or `native_decide`. The `decide` calls are kernel-checked: they
evaluate `det E8`, check `E8 * E8inv = 1`, and run small finite checks over `ZMod 2`, `ZMod 32` and
`Fin 4 → ZMod 2`.

**Toolchain note.** `lean-toolchain` pins Lean `v4.35.0-rc3`, but that toolchain could not be
downloaded here. The available toolchain was Lean `v4.28.0` with Mathlib at the pinned commit
`8f9d9cf`. On that version, the unchanged part before Round 2 fails to compile in a handful of
places that depend on the API version, for example `ite_eq_left`/`ite_eq_right`, unfolding
`BilinForm.IsOrtho`, and a `Nat.card` rewrite in `c8_count`.

I therefore checked all new code against a locally patched copy of that earlier part (the patches
are not in the delivered file). The new code uses only the *statements* of the earlier lemmas
(`liu_bound`, `selfOrth_bound`, `selfOrth_of_doublyEven`, `weight_eq_sum`, `zmod2_val_ne`,
`weight_one`, `dotB`, `dotB_orthogonal_top`), so it does not depend on those patches.

I tried to make the new proofs robust to API changes:
* they follow the file's own `let : AddCommGroup (ZMod 2) := …` convention;
* orthogonality goals are closed by definitional unfolding, so they work whether
  `mem_orthogonal_iff` yields `IsOrtho` or `B x y = 0`;
* they avoid lemmas that are already deprecated.

## Part I

**W (`weighted_triplyEven`).** Write `M = ∑ w j`. Let `p : Fin M → Fin n` be the projection
coming from `finSigmaFinEquiv : (Σ j, Fin (w j)) ≃ Fin M`. Replication is `LinearMap.funLeft p`.
It is injective because `p` is surjective, which uses `w j > 0`. It sends the `w`-weight to the
Hamming weight (`weight_replicate`). Hence `D.map R` is triply even, and `liu_bound`
(`master_bound` with `y = 1`) gives the bound. The dimension is preserved by
`Submodule.equivMapOfInjective`.

**S (`semispin_bound`).** Write `t = s + ε`, `d = 2^t`, `N = d·q`, and note `2s + ε ≤ 2t`. The cases are:
* `t = 0`: Liu's bound.
* `t = 1`: weights divisible by 4, so the code is self-orthogonal (`selfOrth_bound` with `s = 1`), giving `2 dim ≤ N/2`.
* `t = 2`: even code. It is a proper subspace, since `Pi.single 0 1` has weight 1, so `dim ≤ N/4 − 1`.
* `t = 3, 4`: `dim ≤ N/d`, then `omega`.
* `t ≥ 5`: write `t = u + 5`. Use `2(u+5) ≤ 5·2^(u+1)` (induction) and the inequality `10X + q ≤ 10Xq + 1` with `X = 2^u`.

## Part II: how Statement L was formalized

Namespace `B905.LatticeL`. The new definitions are:

* `GramData c` holds an integral `c × c` matrix `G` with
  * `Gᵀ = G`;
  * `posDef : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < xᵀ G x`;
  * `evenDiag : ∀ i, 2 ∣ G i i`;
  * `det_one : G.det = 1`.

  *Choice:* positive definiteness is stated on integer vectors. For an integer matrix this is
  equivalent to positive definiteness over ℚ (clear denominators), and hence over ℝ. The
  hypothesis `8 ∣ c` is kept as a separate hypothesis of `lattice_core_L`, as in the markdown.
* `lowerC G` is exactly the matrix `C`: `G i j` for `i > j`, `G i i / 2` on the diagonal (exact
  because the diagonal is even), and 0 above the diagonal.
* `Fbit G S x = ∑_{i<j} (C − SᵀCS)_{ij} x_i x_j (mod 2)`, a value in `ZMod 2`. Wherever the
  markdown "embeds the bit as 0 or 1", the formalization uses `(Fbit …).val`.
* `LiftedAction G r` contains `S a`, and `t a : Fin c → ZMod (2^(r+1))` (so `m = 2^(r+1)` and
  `m/2 = 2^r`), with the following fields:
  * `S 0 = 1` and `t 0 = 0`;
  * `(S a)ᵀ G (S a) = G` and `S (a+b) = S a * S b`;
  * the cocycle equation of item 2, written literally:
    `t (a+b) i = t b i + ∑ j, t a j * (S b j i) + 2^r * (Fbit G (S a) (column i of S b)).val`;
  * faithfulness: `S a = 1 → t a = 0 → a = 0`.

  Here `A = F₂^r` is `Fin r → ZMod 2`.
* `FixedData L` contains `d a : ℕ`, `U a : Matrix (Fin c) (Fin (d a)) ℤ` and `b a : Fin (d a) → ZMod 2`. The fields are:
  * `U_fixed : (S a − 1) * U a = 0`;
  * `U_spans`: every integer `x` with `(S a − 1) x = 0` equals `U a *ᵥ y` for some integer `y`;
  * `U_indep`: `U a` is injective on `ℤ^(d a)`;
  * `b_spec`: the defining congruence of the bits in item 4, `⟨t a, u_j⟩ + 2^r·F(u_j) = 2^r·b_j` in `ZMod 2^(r+1)`.

  *Choices:*
  * The three `U` conditions say exactly that the columns of `U a` form a `ℤ`-basis of the
    saturated kernel. This is equivalent to the finite certificate in the markdown (rational
    rank plus gcd of maximal minors equal to 1), but stated directly.
  * `d a` is the number of columns. Since the columns are independent, this equals `rank U_a`.
  * The bits are included explicitly as data, which the markdown allows. They are then unique,
    because `2^r·x` for `x ∈ {0,1}` takes distinct values mod `2^(r+1)`.
* `shiftNorm G U b` is the rational number `bᵀ H⁻¹ b`, where `H = Uᵀ G U` is mapped to ℚ, `⁻¹` is
  Mathlib's matrix inverse, and `b` is embedded through `.val` as an exact 0/1 vector. When
  `d = 0` the dot product is over `Fin 0` and equals 0, as the markdown requires.
* `TypeZero F a` is `∃ k : ℤ, (c − d a) + 2 · shiftNorm G (U a) (b a) = 8k`, an equation in ℚ.
  Nothing is rounded, and this is not the unshifted condition `8 ∣ c − d`.
* `lattice_core_L (c r) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2c) Γ L F (hT : ∀ a ≠ 0, TypeZero F a) : 8 r ≤ 5 c`.
  **This remains `sorry`: it is open.**

## Part II: what is proved

1. **Toral kernel bound** (`toral_kernel_card_sq_le`). Let `K = {a | S a = I}`. Under all the
   hypotheses of L, `|K|² ≤ 2^c`, i.e. `dim K ≤ c/2`. Neither `8 ∣ c`, `r ≤ 2c` nor positivity is
   needed. The proof has three steps.
   * *Phases on `K`.* For `a, b ∈ K` the cocycle gives `t (a+b) = t a + t b`, so `2 t a = 0`, so
     `t a = 2^r · τ_a` with `τ_a ∈ F₂^c`. The map `a ↦ τ_a` is additive and, by faithfulness,
     injective on `K`.
   * *Singularity.* For `a ∈ K` with `a ≠ 0`, the kernel of `S a − I` is all of `ℤ^c`. So `U a` is
     unimodular and `d a = c`. Then `H⁻¹ = V G⁻¹ Vᵀ` with `V = U⁻¹` integral, and
     `G⁻¹ = adj G` because `det G = 1`. Item 5 then says exactly that `τ_a` has an integral lift
     `w` with `4 ∣ wᵀ adj(G) w` (`quad_lift`).
   * *Linear algebra.* By polarization (`bilin_zero_of_qlift`), `span τ(K)` is totally isotropic
     for the form `xᵀ (adj G mod 2) y`. This form is symmetric and nondegenerate because
     `G · adj G = 1`. Hence `2 dim ≤ c`.
2. **Orbit count** (`card_eq_kernel_mul_image`): `2^r = |K| · |image of S|`.
3. **L for toral actions** (`lattice_core_L_toral`): if every `S a = I`, then `2r ≤ c`, so `8r ≤ 5c`.
4. **L when the image is small** (`lattice_core_L_of_small_image`): if `|image of S|^8 ≤ 2^c`
   (that is, the isometry group has rank at most `c/8`), then `8r ≤ 5c`. In particular this
   covers the case where the image is `{±I}` (since `c ≥ 8`).
5. **Sharpness and non-vacuity** (`toral_bound_attained`). An explicit instance of all the
   hypotheses with `G = E8` (the Cartan matrix), `r = 4`, `S a = I`, `U a = I`, and
   `t a = 16·τ_a ∈ (ℤ/32)^8`. Here `τ` spans a 4-dimensional totally singular subspace of
   `E8/2E8`. This shows that the hypothesis bundle can be satisfied and that the toral bound
   `2r ≤ c` is attained.

   `det E8 = 1` is computed by a verified Laplace-expansion function. Positive definiteness comes
   from an explicit sum-of-squares identity (the simple roots in `ℝ^8`).

**Reduction of the open problem.** Combining items 1 and 2: L holds for an action unless its
isometry image `B = {S a}` (an elementary abelian 2-subgroup of `O(G)`) has rank greater than `c/8`.
What remains is to bound `dim K + dim B` jointly when `B` is large. The kernel phases must also be
`S_bᵀ`-invariant, which follows from the cocycle with `S_a = I`. A sign-code bound on `B` alone does
not suffice; the markdown itself notes this.

## Places where the markdown looks wrong or needs care

* **Bits in item 4.** The markdown says their existence follows from item 2 with `b = a`. This
  is true, but it needs more than item 2 at basis vectors.
  * First one needs that `x ↦ exp(2πi/m (t·x + (m/2)F_S(x)))` is a lift of `S` for the cocycle
    `(−1)^{xᵀCy}`. This holds because `C − SᵀCS` is antisymmetric with zero diagonal.
  * Then the group law extends from a basis to all of `L`, and with `a = b` this gives
    `phase(u)² = 1` for fixed `u`.

  I did not formalize this. I used the option the markdown offers and included the bits
  explicitly.
* **Representative dependence of item 5.** `H⁻¹` usually has denominators (`2H⁻¹` is integral
  for an involution). So `c − d + 2bᵀH⁻¹b mod 8` is **not** invariant under `b ↦ b + 2y` from the
  rational formula alone. It can change by 4 unless the cocycle constraints are used.
  * The markdown fixes `b ∈ {0,1}^d`, and so does the formalization (through `ZMod 2` and
    `.val`). So the formal statement is well defined.
  * But the claim "item 5 is exactly type zero" relies on that hidden consistency, i.e. that the
    VOA weights are congruent mod 1/2. Anyone re-deriving L should keep the 0/1 normalization.
  * In the toral case `H` is unimodular and the issue does not arise.
* **The remark that "the toral kernel has rank at most c".** This is consistent with, but weaker
  than, what is proved here: `dim K ≤ c/2` under the type-zero hypotheses.
* I found no error in the formulas for `C`, `F_S`, the cocycle equation, the shift
  `s_a = ½ U H⁻¹ b`, or `ρ`. They are consistent with the lift
  `g_a(e^x) = exp(2πi/m [t_a·x + (m/2) F_{S_a}(x)]) e^{S_a x}` and the composition
  `g_a g_b = g_{a+b}`.
* **W** is formalized (as in the Lean target) only in the `P = I = D` form. The general weighted
  `(P, I)` statement follows by the same replication argument but is not stated here.
