# B905L — status (Round 2 and the K11 continuation)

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
| K11: even unimodular positive-definite lattices have rank ≥ 8 | `B905.LatticeL.K11.even_unimodular_rank_ge_eight` | **proved** |
| K11: glue bound `|B|^8 ≤ 2^(c+14g)`, i.e. `b ≤ c/8 + ⌊7g/4⌋` | `B905.LatticeL.K11.glue_bound`, `B905.LatticeL.glue_bound_floor` | **proved** |
| K11: L in the glue range `⌊7g/4⌋ ≤ c/2 − k` | `B905.LatticeL.lattice_core_L_of_glue` | **proved** |
| K11: cyclic character glue has order ≤ 2 | `B905.LatticeL.K11.cyclic_glue_index_le_two` | **proved** |
| K11: integral-projector criterion, lattice part (δ = 0) | `B905.LatticeL.K11.card_range_pow_le_of_halfProj` | **proved** |
| K11: mixed quadratic condition (from the phase law and the exact congruences) | `B905.LatticeL.K11.mixed_quad` | **proved** |
| K11: maximal toral kernel `dim K = c/2` ⇒ `dim B ≤ c/8` | `B905.LatticeL.K11.image_card_pow_le_of_maximal_toral` | **proved** |
| K11: L when `dim K = c/2` | `B905.LatticeL.lattice_core_L_of_maximal_toral` | **proved** |
| K11: L when the glue index is ≤ 2 | `B905.LatticeL.lattice_core_L_of_index_le_two` | **proved** |
| K11: L for cyclic character glue | `B905.LatticeL.lattice_core_L_of_cyclic_glue` | **proved** |
| K11: L when `dim B ≤ c/8 + 1` | `B905.LatticeL.lattice_core_L_of_image_le` | **proved** |
| K11: projector criterion for `δ > 0` with the sharper `8r ≤ 5c − 4δ` | — | **not formalized** (see below) |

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

## K11 continuation (formalized from `K11_REPORT.tex`)

All of this material is appended at the end of `B905L.lean`. Helper lemmas live in the namespace
`B905.LatticeL.K11` and the main corollaries in `B905.LatticeL`. Nothing earlier in the file was
changed except the docstring of `lattice_core_L`, which now lists the new special cases. Its
statement and its `sorry` are unchanged.

### Formalization choices

* **Character sublattices and glue index.** For `l ∈ F₂^r`, `charLattice S l` is
  `{x ∈ ℤ^c | S a x = (−1)^{l·a} x for all a}`, and `charSum S = ⨆ l, charLattice S l` is the
  report's `L' = ⊕_χ L_χ`.
  * The characters are indexed by characters of `A = F₂^r`, not of the image `B`. This changes
    nothing: if `l` is nontrivial on the toral kernel `K`, then `L_l = 0`, because `S a = I` there.
  * The glue index `[L : L'] = 2^g` is written as `Nat.card ((Fin c → ℤ) ⧸ charSum S) = 2^g`.
  * `charProj S l x = ∑_a χ_l(a) S_a x` is the unnormalized projector, equal to `2^r e_χ`.
* **The phase function.** `K11.phase L a x = t_a · x + 2^r F_{S_a}(x)` in `ℤ/2^(r+1)`. This is
  the lift phase `φ_a` that the markdown and the report use implicitly. It is a new definition
  built only from the data of `LiftedAction`. The facts proved about it are:
  * `phase_cocycle`: the cocycle law extends from basis vectors to every lattice vector,
    `φ_{a+b}(x) = φ_b(x) + φ_a(S_b x)`. The proof uses `C + Cᵀ = G`, which makes `C − SᵀCS`
    antisymmetric.
  * `phase_square`: the square law `φ_a(x + S_a x) = 2^r (x, S_a x)`.
  * `phase_U`: on the fixed lattice, written in the basis `U_a`, the phase is `2^r (y · b_a)`.
  * `phase_toral`: on toral elements the phase is `2^r (τ_a · x)`.
* **Maximal toral kernel.** This is stated as `|K|² = 2^c` with `K = {a | S a = I}`, i.e.
  `dim K = c/2`. `exists_card_toral_eq_two_pow` shows that `|K|` is always a power of 2, so
  hypotheses of the form `|K| = 2^k` can be discharged.
* **The sublattice `M`.** It is `{v ∈ ℤ^c | G v mod 2 ∈ τ(K)}`, where `τ_a` is the vector of top
  bits of `t_a`. This is the report's `M = {v : v̄ ∈ K}` under the identification
  `L/2L ≅ Hom(L, F₂)` given by `G`.

### What is proved

1. **Rank ≥ 8** (`even_unimodular_rank_ge_eight`). A positive-definite, even, determinant-1
   integral `n × n` matrix with `n > 0` has `n ≥ 8`. The proof avoids Gauss sums:
   * reduction mod 4 gives `det ≡ (−1)^{n/2}` for even unimodular forms, so `4 ∣ n`;
   * Minkowski's convex body theorem rules out rank 4.

   This weaker fact (rank ≥ 8 rather than `8 ∣ rank`) is all the counting arguments need.
2. **Glue accounting and the glue bound** (`prod_det_cGram`, `glue_count`, `glue_bound`,
   `glue_bound_floor`). The identity is `∏_χ det L_χ = [L : L']²`. Every nonzero `L_χ` is even
   and positive definite. If `det L_χ = 1` it has rank ≥ 8; otherwise `det L_χ ≥ 2`. A nonzero
   character lattice exists for at least `|B|` characters (`card_range_le`). Hence
   `8·#{χ : L_χ ≠ 0} ≤ c + 14g` and `|B|^8 ≤ 2^(c+14g)`.
   * For an action satisfying L's hypotheses, `lattice_core_L_of_glue` gives L when
     `⌊7g/4⌋ ≤ c/2 − k`.
   * `lattice_core_L_of_charSum_eq_top` is the case `g = 0`.
3. **Cyclic glue** (`cyclic_glue_index_le_two`). If `ℤ^c / L'` is cyclic, it has order ≤ 2.
   Only `S 0 = I` and `S (a+b) = S a S b` are used.
4. **Integral-projector criterion, lattice part** (`card_range_pow_le_of_halfProj`). Suppose a
   sublattice `M` satisfies:
   * `(M, M) ⊆ 2ℤ`;
   * `(v, v) ∈ 4ℤ` on `M`;
   * `[ℤ^c : M]² = 2^c`;
   * every half-projector `(1 + S_b)/2` maps `M` into `M`.

   Then `|B|^8 ≤ 2^c`. The proof:
   * builds a basis `W` of `M`, the rescaled Gram matrix `WᵀGW/2` (a new `GramData`) and the
     conjugated action;
   * shows that all character projectors preserve `M` (`charProj_mem_smul_of_halfProj`, by
     induction over the generators), so the rescaled lattice has glue index 1;
   * applies the glue bound with `g = 0`.
5. **Mixed quadratic condition** (`mixed_quad`). Take `b` with `S_b ≠ I` and a toral `a`, and let
   `G v ≡ τ_a (mod 2)` and `U_b y = v + S_b v`. Then `2 (y · b_b) + (v, v + S_b v) ≡ 0 (mod 8)`.
   The proof follows K11's Lemma "mixedproof", with these ingredients:
   * `exists_left_inverse`, `exists_dual_preimage`: saturation makes `x ↦ U_bᵀ G x` surjective
     (via projectivity of the image of `S_b − 1`);
   * `charVec_of_phase`: the square law makes the bit vector *characteristic*;
   * `typeZero_transfer`: as a consequence, the type-zero congruence does not depend on the choice
     of basis or of the integral lift of the bits;
   * the congruences for `b` and for `b + a` are compared using the extended cocycle law.
6. **Maximal toral kernel** (`image_card_pow_le_of_maximal_toral`,
   `lattice_core_L_of_maximal_toral`). If `dim K = c/2`, then `dim B ≤ c/8` and `8r ≤ 5c`.
   The proof:
   * `τ(K)` is a Lagrangian subspace for the form `adj(G) mod 2`;
   * `M` has index `2^{c/2}`, is doubly even and is its own dual for the `(,)/2` pairing;
   * `mixed_quad` with polarization gives `(π_σ v, w) ∈ 2ℤ`, and the commutation of toral elements
     with all lifts gives `S_b v ≡ v (mod 2)`;
   * hence every half-projector preserves `M`, and item 4 applies.
7. **Corollaries.**
   * `lattice_core_L_of_index_le_two`: L whenever `[L : L'] ≤ 2`. If `k < c/2` this is item 2;
     if `k = c/2` it is item 6.
   * `lattice_core_L_of_cyclic_glue`: L whenever `L/L'` is cyclic.
   * `lattice_core_L_of_image_le`: L whenever `|B| ≤ 2^(c/8+1)` (K11's Corollary "defect"). So a
     counterexample needs `dim K ≤ c/2 − 1` and `dim B ≥ c/8 + 2`.

### What is not formalized

* **The projector criterion for `δ > 0`** (K11 Proposition "stable": `π_σ M ⊆ M` implies
  `8r ≤ 5c − 4δ`). Its proof needs discriminant-form theory:
  * that each character summand has an even exponent of 2 in its determinant (a nonsingular
    alternating form over `F₂`);
  * the signature Gauss-sum formula, which gives rank ≡ 0 mod 4.

  Neither is available in Mathlib, and I did not build them. The case `δ = 0` is item 4/6 above.
  A cheaper route through the existing glue counting gives only `8r ≤ 5c + 6δ`, which does not
  even imply L, so it was not added.
* **The equality case** (K11 Corollary "equality", `N ≅ E8^{c/8}`) needs the uniqueness of `E8`
  and was not attempted.
* **`lattice_core_L` itself remains open** (`sorry`). By the results above, a counterexample must
  have:
  * `δ = c/2 − k ≥ 1`;
  * `b ≥ c/8 + δ + 1`;
  * glue index `[L : L'] = 2^g` with `g ≥ 2`, `⌊7g/4⌋ > δ`, and non-cyclic glue.

  K11 identifies the remaining gap as the bound `b ≤ c/8 + δ` when `δ > 0` and some half-projector
  is not integral. I did not find a proof or a counterexample.

### Toolchain note (unchanged)

The new code was compiled and its axioms checked (`propext`, `Classical.choice`, `Quot.sound`)
against the same locally patched copy of the pre-Round-2 part described above. The theorems that
go through `toral_kernel_card_sq_le` inherit its use of the pre-Round-2 lemma
`dotB_orthogonal_top`. That lemma is proved in the delivered file but could not be rechecked on
the available Lean 4.28 toolchain. The maximal-toral theorem, the projector criterion, the glue
bound and the mixed quadratic condition do not use any of the patched pre-Round-2 lemmas. In the
patched build, `#print axioms` for them shows only `propext`, `Classical.choice`, `Quot.sound`.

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
  * *Update (K11 continuation):* the hidden consistency is now **proved** from the other
    hypotheses. The square law shows the bit vector is characteristic (`charVec_of_phase`), and
    `typeZero_transfer` shows the congruence is unchanged under `b ↦ b + 2y` and under changes of
    the basis `U_a`. So the formal statement is basis-independent, as intended.
  * In the toral case `H` is unimodular and the issue does not arise.
* **The remark that "the toral kernel has rank at most c".** This is consistent with, but weaker
  than, what is proved here: `dim K ≤ c/2` under the type-zero hypotheses.
* I found no error in the formulas for `C`, `F_S`, the cocycle equation, the shift
  `s_a = ½ U H⁻¹ b`, or `ρ`. They are consistent with the lift
  `g_a(e^x) = exp(2πi/m [t_a·x + (m/2) F_{S_a}(x)]) e^{S_a x}` and the composition
  `g_a g_b = g_{a+b}`.
* **W** is formalized (as in the Lean target) only in the `P = I = D` form. The general weighted
  `(P, I)` statement follows by the same replication argument but is not stated here.
