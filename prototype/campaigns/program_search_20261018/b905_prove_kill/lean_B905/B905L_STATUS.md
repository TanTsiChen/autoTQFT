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

## Round 3 (this continuation)

**Status of the main target.** `lattice_core_L` is still open and still `sorry`. I proved neither
it nor its negation, and found no counterexample. The computer-campaign facts in the Round 3 brief
(L for glue rank `d ≤ 4`, the `c = 32` cases with `d = 5`, the shape of a minimal counterexample,
the equality cases) are **not** formalized here. I did not rely on them.

### New theorems (appended at the end of `B905L.lean`, section "Round 3")

| Item | Lean name | Status |
|---|---|---|
| **L under integral half-projectors, any `dim K`** (K11 Prop. "stable"): `8r ≤ 3c + 4k`, i.e. `8r ≤ 5c − 4δ` | `B905.LatticeL.lattice_core_L_of_halfProj_defect` | **proved** |
| L under integral half-projectors: `8r ≤ 5c` | `B905.LatticeL.lattice_core_L_of_halfProj` | **proved** |
| Image bound under integral half-projectors: `|B|^8 ≤ 2^(c+4δ)`, i.e. `b ≤ c/8 + δ/2` | `B905.LatticeL.K11.image_card_pow_le_of_halfProj` | **proved** |
| Projector criterion for any sublattice `M ⊇ 2ℤ^c` with `(M,M) ⊆ 2ℤ`, norms in `4ℤ`, `[ℤ^c : M]² = 2^(c+2δ)`: `|B|^8 ≤ 2^(c+4δ)` | `B905.LatticeL.K11.card_range_pow_le_of_halfProj_defect` | **proved** |
| Sufficient criterion: such an invariant `M` with `2k + δ' ≤ c` gives L | `B905.LatticeL.lattice_core_L_of_invariant_sublattice` | **proved** |
| Character-lattice count for a non-unimodular even lattice: `8h ≤ c + 4δ` | `B905.LatticeL.K11.defect_count` | **proved** |
| Rank `≥ 4` for an even lattice of determinant `≥ 4` whose dual is 2-elementary with integral norms | `B905.LatticeL.K11.four_le_of_dual_pair` | **proved** |
| An integral symmetric matrix of determinant 2 has a dual vector of non-integral norm | `B905.LatticeL.K11.false_of_det_two` | **proved** |

Notation:
* `k = dim K`, with `|K| = 2^k`, and `δ = c/2 − k`.
* `M = {v : G v mod 2 ∈ τ(K)}`, the same `M` as in the maximal-toral theorem.
* The hypothesis "integral half-projectors" is `∀ b, ∀ v ∈ M, ∃ w ∈ M, v + S_b v = 2w`.

This is the intermediate target "L under integral projectors (`8r ≤ 5c − 4δ`)", with K11's full
constant. `8 ∣ c` is not assumed. The proof uses **no Gauss sums**: the rank-`≥ 4` step that K11
derived from the signature formula is replaced by an elementary argument (step 4 below).

### Proof outline

1. *Rescaling.* Conjugate the action to a basis `W` of `M`. Then `N = WᵀGW/2` is even,
   positive definite, and `det N = [ℤ^c : M]²/2^c = 2^(2δ)`. The half-projector hypothesis
   makes all character projectors integral on `N` (reusing `charProj_mem_smul_of_halfProj`), so
   `N = ⊕_χ N_χ`.
2. *Determinants.* `∏_χ det N_χ = det N = 2^(2δ)` (`prod_det_cGram_gen`, the non-unimodular
   version of the existing glue identity). In particular every `det N_χ` is a power of 2.
3. *Duals.* Because `2ℤ^c ⊆ M` and `det G = 1`, dual vectors of `N` are half-integral
   (`hPm`: `m ∣ (N z)_i ∀ i ⇒ m ∣ 2 z_i`) and have integral `N`-norm (`hP`). Since `N` is the
   orthogonal sum of the `N_χ` (`G_cP_dvd`), the same holds for each `N_χ`.
4. *Each non-unimodular summand `N_χ` (Gram `H`, rank `d`) has `det H ≥ 4` and `d ≥ 4`.*
   * `det H ≠ 2` (`false_of_det_two`). If `det H = 2` then `ℤ^d / Hℤ^d` has order 2 (via
     Mathlib's `Submodule.natAbs_det_equiv`), so `adj H = 2H⁻¹` would be even. That contradicts
     `det(adj H) = 2^(d−1)`. Hence `det H ≥ 4`, and there are at most `δ` such summands.
   * `d ≥ 4` (`four_le_of_dual_pair`). Step 3 gives that `A = 2H⁻¹` is integral, symmetric,
     positive definite, and has even diagonal. Also `HA = 2I`, so `det H · det A = 2^d`.
     If `d ≤ 3`, then `det A ≤ 2^d/4 ≤ 2`. But:
     * `det A = 1` is impossible, since even unimodular lattices have rank `≥ 8`;
     * `det A = 2` is impossible by `false_of_det_two` applied to `A`, because `adj A = H` is
       even.
   * Unimodular summands have rank `≥ 8` (`even_unimodular_rank_ge_eight`).
5. *Counting.* `8h_0 + 4h_1 ≤ c` and `h_1 ≤ δ` give `8h ≤ c + 4δ`. With `|B| ≤ 2^h`
   (`card_range_le`) this is `b ≤ c/8 + δ/2`.
6. *Conclusion.* Adding `2^r = |K|·|B|` gives `8r ≤ 8k + c + 4δ = 5c − 4δ`.

### Why this does not close L

* `lattice_core_L_of_invariant_sublattice` reduces L to finding a half-projector-invariant
  sublattice `M'` with `2ℤ^c ⊆ M'`, `(M', M') ⊆ 2ℤ`, norms in `4ℤ`, `[ℤ^c : M']² = 2^(c + 2δ')`,
  and `δ' ≤ c − 2k`. That last condition is implied by `δ' ≤ 2δ`.
* Half-projector-invariant lattices are exactly the decomposable ones, `M' = ⊕ (M' ∩ V_χ)`. So
  `2ℤ^c ⊆ M'` forces `2L_χ^* ⊆ M' ∩ V_χ ⊆ L_χ`, and each summand must be "doubly even".
* K11's sharp `E8` example (`k = 3`, `b = 2`, `r = 5 = 5c/8`) has character lattices of ranks 1
  and 7. The rank-1 one is `ℤα` with `α` a root and `2L_χ^* = L_χ`, which is not doubly even. So
  **no** invariant `M'` exists there, and this criterion cannot prove L in general.
* The gap is therefore exactly K11's: the bound `b ≤ c/8 + δ` when some half-projector is not
  integral on `M`.

### Routes from the brief that I considered but did not complete

* **(A) Weighted code.** A faithful sign representation `R` of `A` with `dim R ≤ 2c`, in which
  every element's `−1`-eigenspace has dimension `≡ 0 (mod 8)`, would give L via
  `weighted_triplyEven`. The obvious choices fail:
  * `L ⊗ ℂ` (rank `c`) is not faithful on `K`;
  * for `E8` with `r = 5`, the code must be `RM(1,4)` (length 16), so toral elements cannot act
    trivially on any 8-dimensional summand.

  A disjoint union of a toral code and an image code just reproduces the inequality
  `b ≤ c/8 + δ`.
* **(B) Induction on `c` by eigenspace splitting.** This needs an induction hypothesis for
  non-unimodular (2-elementary) lattices, with a defect term. The statement
  `card_range_pow_le_of_halfProj_defect` (arbitrary `M`, defect `δ`) is a first piece of such a
  generalized statement, but I did not find the full inductive invariant.
* **(C) Transport.** Not attempted beyond K11's observations.

### Verification and caveats

* **Toolchain.** As before, the pinned Lean `v4.35.0-rc3` could not be downloaded. The whole
  file was compiled with Lean `v4.28.0` and the pinned Mathlib commit.
  * Errors: only the 9 pre-existing, API-related errors in the untouched pre-Round-2 part
    (`c8_count`, `ite_eq_left`/`ite_eq_right`, `dotB` unfolding in `dotB_orthogonal_top`,
    `selfOrth_bound`, `master_bound`). The Round 3 code compiles with no errors.
  * `sorry`: the only one in the file is still `lattice_core_L`.
* **Axioms.** In a local copy with those 9 old proofs replaced by `sorry` (the copy is not
  delivered), `#print axioms` gives:
  * `defect_count`, `card_range_pow_le_of_halfProj_defect`, `image_card_pow_le_of_halfProj` and
    `lattice_core_L_of_invariant_sublattice`: `propext`, `Classical.choice`, `Quot.sound`;
  * `lattice_core_L_of_halfProj(_defect)`: the same three, plus the `sorryAx` inherited in that
    copy from the patched `dotB_orthogonal_top`, which is used by `toral_kernel_card_sq_le`.
    `dotB_orthogonal_top` is proved in the delivered file.
* **Rules.** There is no `axiom`, `admit`, `opaque`, `implemented_by` or `native_decide`. No
  existing statement or definition was changed; only the docstring of `lattice_core_L` was
  extended to list the new special cases.
* **Flags on the markdown/brief.** No new issues with Statement L itself. K11 derives rank
  `≡ 0 (mod 4)` for the non-unimodular summands from the Gauss-sum signature formula. Only rank
  `≥ 4` is needed for `8r ≤ 5c − 4δ`, and it has the elementary proof above.

## Round 4 (this continuation): K12 minimal-counterexample building blocks

### Step 0: the lemmas of the previous task (dc3c4c43) are in the project

I checked the delivered `B905L.lean` against the Round 3 list above. Every Round 3 declaration is
present and compiles: `card_quot_range_mulVec`, `false_of_det_two`, the `*_gen` glue lemmas
(`cGram_symm_gen`, `cGram_posDef_gen`, `cGram_det_pos_gen`, `cM_injective_gen`, `card_cIdx_gen`,
`prod_det_cGram_gen`), `cGram_mulVec_apply`, `cP_mem`, `G_cP_dvd`, `int_mat_cancel_left/right`,
`four_le_of_dual_pair`, `int_eq_two_pow_of_dvd`, `defect_count`,
`card_range_pow_le_of_halfProj_defect`, `image_card_pow_le_of_halfProj`,
`lattice_core_L_of_halfProj_defect`, `lattice_core_L_of_halfProj` and
`lattice_core_L_of_invariant_sublattice`. Nothing had to be restored.

**What went wrong in that task.** That task ended with errors because the final build check could
not run. `lean-toolchain` pins Lean `v4.35.0-rc3`, which cannot be downloaded in this
environment (`lake` fails with an SSL/download error before compiling anything). The only local
toolchain is Lean `v4.28.0`, with Mathlib at the pinned commit `8f9d9cf`. With it:

* the unchanged pre-Round-2 part produces the same 9 API-version errors as before (`c8_count`,
  `ite_eq_left`/`ite_eq_right` in `sum2_ind`/`sum3_ind`, `dotB_orthogonal_top`,
  `selfOrth_bound`, `master_bound`). These proofs are written for the newer Mathlib, and I am
  not allowed to change them;
* everything after "Round 2 targets", including all Round 3 and Round 4 material, compiles with
  no errors and no warnings.

So no Lake target can be reported as built here. The same caveat applies to this round.

### New results (end of `B905L.lean`, section "Round 4")

| Item (K12) | Lean name | Status |
|---|---|---|
| (1) Chevalley–Warning, finite form: `f₁..f_t` of degree `≤ 2` on `F₂^N`, `ℓ` of them affine, common zero set `{0}` ⇒ `N ≤ 2t − ℓ` | `B905.LatticeL.chevalley_warning_anisotropy` (with `IsQuadFn`, `IsAffFn`) | **proved** (uses Mathlib's `char_dvd_card_solutions_of_fintype_sum_lt`) |
| (1) Enlargement: given an invariant phase vector `τ ∉ τ(K)` such that every product `g_a t_τ` is of type zero, the action extends to rank `r+1` with all nonzero elements of type zero | `exists_typeZero_extension` (constructions `K11.extAction`, `K11.extFixed`, condition `ShiftTypeZero`) | **proved** |
| (1) Anisotropy at maximal rank | `anisotropy_of_rank_maximal`, `anisotropy_of_maximal_counterexample` | **proved** |
| (1) Combined dimension bound `dim(W/K) ≤ 2t − ℓ`, given quadratic representatives of the type-zero conditions | `anisotropy_dimension_bound` | **proved** (the quadratic nature of the `f_σ` is a hypothesis; see below) |
| (2) Weighted sign code: all sign weights `≡ 0 (mod 8)` ⇒ `16 b ≤ 5 c` | `K11.weighted_sign_code_bound` | **proved** (via `weighted_triplyEven`) |
| (2) ⇒ L when `|K| ≤ |B|` | `lattice_core_L_of_weighted_code` | **proved** |
| (2) Shape of a violation in this branch: `k > b` and `16k > 5c` (`δ < 3c/16`) | `weighted_code_violation_shape` | **proved** |
| Sign weight of `a` = fixed-lattice corank `c − d_a` | `K11.fixed_rank_eq`, `K11.sign_weight_eq` | **proved** |
| (2) in the language of L: `8 ∣ c − d_a` for all `a` and `|K| ≤ |B|` ⇒ L | `lattice_core_L_of_fixed_corank` | **proved** |
| New special class: **L when all bits vanish** (`b_a = 0` for all `a`) | `lattice_core_L_of_zero_bits` | **proved** |
| (3) Projected cut, first step: `eD` even ⇒ `(1−e)D` even, both projected forms integral, `J = eD + (1−e)D` even and `J ⊆ D^*` | `K11.projected_even_overlattice` | **proved** |
| (3) Lemma "projected cut", full statement | `ProjectedCutClaim` (a `Prop`, with `Dlat` = K12's `D`) | **stated only** |
| (3) Theorem "forced failure of projected evenness", full statement | `ProjectionFailureClaim`, `AllCharProjEven` | **stated only** |
| (3) "would finish Statement L", made precise | `LHoldsAt_of_projectionFailure` | **proved** (logical reduction) |
| Image rank `b ≤ c` and `2r ≤ 3c` under L's hypotheses | `image_card_le_two_pow`, `two_mul_rank_le` | **proved** |
| (4) Existence of a charge-minimal, rank-maximal counterexample | `exists_minimal_counterexample` (`LHoldsAt`, `IsLCounterexample`, `IsMinimalLCounterexample`) | **proved** |
| (4) Structure of such a counterexample (all constraints proved so far) | `minimal_counterexample_structure` | **proved** |
| (4) L reduces to excluding minimal counterexamples | `LHoldsAt_of_no_minimal_counterexample` | **proved** |
| `lattice_core_L` | — | **still open** (`sorry`) |

### Formalization choices

* **Chevalley–Warning.** "Quadratic function" means given by a polynomial of degree `≤ 2`,
  `∑ A_ij x_i x_j + ∑ β_i x_i + γ`; "linear" means degree `≤ 1`. The family is indexed by
  `Fin t` and `Lin ⊆ Fin t` marks the affine ones, so `t` is the number of functions. K12's `t`
  (the dimension of the span) is the special case of a basis: a common zero of a basis is a
  common zero of the span.
* **The enlarged action.** `A' = F₂^(r+1)`, with `a' = (Fin.init a', a' (last))`. Then
  `S'(a') = S(init a')` and `t'(a') = 2·t(init a') + 2^(r+1)·e·τ` in `ℤ/2^(r+2)`. The doubling map
  `ℤ/2^(r+1) → ℤ/2^(r+2)` is `K11.dbl`.
  * The cocycle law needs exactly `S_aᵀ τ ≡ τ (mod 2)` (hypothesis `hinv`); this is K12's
    `v ∈ F = (L/2L)^B` written in dual coordinates.
  * Faithfulness needs exactly `τ ≠ τ_u` for toral `u` (hypothesis `hnot`); this is `v ∉ K`.
  * The new bits are `b_a + e·U_aᵀ τ (mod 2)`. Hence the type-zero condition for `(a, 1)` is
    `ShiftTypeZero F a τ`, which is K12's `f_σ(v) = 0` for every `a` (all translates by `K`
    included, as K12 requires).
  * The W-condition `β_σ(v, K) = 0` is not needed for the enlargement; it is only needed for the
    descent of the `f_σ` to `W/K`.
* **Rank maximality.** It is stated either as "no type-zero action of rank `r+1` exists on `Γ`"
  (`anisotropy_of_rank_maximal`) or as "no counterexample of rank `r+1`"
  (`anisotropy_of_maximal_counterexample`). The extra condition `r + 1 ≤ 2c` that L's scope
  requires is automatic for a counterexample, because `2r ≤ 3c` (`two_mul_rank_le`).
* **Sign weights.** K12's weighted sign code has the characters `χ` with `w_χ = dim V_χ` as
  coordinates. I used `w_l = rank (charLattice S l)`, with characters of `F₂^r`. Characters
  with `L_l = 0` get weight 0 and are dropped. The code is the image of `a ↦ (l·a)_l`, which has
  `|B|` elements. I proved that the sign weight of `a` equals `c − d_a` (`sign_weight_eq`), so
  "all sign weights `≡ 0 (mod 8)`" can be stated with either quantity.
* **Minimal counterexample.** "Charge-minimal" means L holds for every `c' < c`. "Rank-maximal"
  means no counterexample with the same `c` and larger `r` exists, over **all** Gram matrices
  of size `c`, as in K12. `exists_minimal_counterexample` builds one with `Nat.find` and
  `Nat.findGreatest`. `ProjectionFailureClaim` assumes this (stronger) minimality, so it is
  formally weaker than K12's theorem, which assumes only charge-minimality.
* **`D`.** `Dlat Γ L = {x : (x, v) ∈ 2ℤ for all v with G v mod 2 ∈ τ(K)}`. This is K12's `D`,
  with `M = {v : v̄ ∈ K}` written as in K11 under `L/2L ≅ Hom(L, F₂)`.
* **Character projectors.** `e_χ = 2^{-r} charProj χ`, so "`(e_χ x)² ∈ 2ℤ`" becomes
  `2^(2r+1) ∣ (charProj χ x)ᵀ G (charProj χ x)`.

### What is not proved, and why

* **The "exact fixed-shift formula"** (each `f_σ` is a quadratic function on `F` with polar
  form `(π_σ v, π_σ w) mod 2`) is not formalized. It is what turns the type-zero conditions into
  the degree-`≤ 2` functions that Chevalley–Warning needs. `anisotropy_dimension_bound` takes
  the quadratic representatives as a hypothesis (`hf`, `hq`, `hl`). The difficulty is that the
  defect `2(b + Uᵀτ)ᵀ H⁻¹ (b + Uᵀτ) − 2bᵀH⁻¹b (mod 8)` is only well defined after the
  representative-independence of `typeZero_transfer`, and its quadraticity mod 2 needs
  integrality of `2H⁻¹` together with the characteristic-vector property. I did not finish this.
* **Lemma "projected cut" and Theorem "forced failure".** Only the first step (the even
  overlattice `J`) is proved. The rest needs:
  * discriminant forms of `J`;
  * the signature Gauss-sum formula (Gauss sum `= exp(2πi n/8)`);
  * even unimodular overlattices from maximal singular subspaces;
  * uniqueness of `E₈`;
  * K11's transport, strict-slack peeling and all-charge `E₈^{c/8}` theorems.

  None of these is in Mathlib or in this file. Both statements are recorded precisely as the
  `Prop`s `ProjectedCutClaim` and `ProjectionFailureClaim`. They are definitions, not theorems,
  and contain no `sorry`.
* **The `E₈^t` case.** K11's all-charge theorem for `E₈^{c/8}` is **not** formalized. Only the
  toral `E₈` example (`toral_bound_attained`) is. So the final step of the "forced failure"
  proof is not available.

### The attempt at `lattice_core_L` by strong induction on `c`

The induction itself is formalized. `exists_minimal_counterexample` turns a failure of L into a
charge-minimal, rank-maximal counterexample, and `LHoldsAt_of_no_minimal_counterexample` turns
the absence of one into L for every `c`.

`minimal_counterexample_structure` proves that such a counterexample satisfies all of the
following:
1. `dim K < c/2`;
2. `b ≥ c/8 + 2`;
3. glue index `> 2`, and non-cyclic glue;
4. not all half-projectors integral on `M`;
5. not all bits zero;
6. if all `c − d_a ≡ 0 (mod 8)` then `|B| < |K|`;
7. simultaneous anisotropy;
8. `δ < ⌊7g/4⌋`.

**Where it fails.** These constraints are not contradictory with what is proved: K12 itself says
the anisotropy bound is "uniform in c" and "does not supply an upper bound for t sharp enough to
imply five-eighths". Closing the induction would need at least one of:
* the forced-failure theorem plus a proof that evenness of all character projections is forced
  (K12 calls this the open point);
* a bound `b ≤ c/8 + δ` when some half-projector is non-integral (K11's gap).

The minimality in `c` is also not exploited by any proved lemma. The only route to it in K12 is
the projected-cut lemma, which needs the unformalized discriminant-form theory. So
**`lattice_core_L` remains `sorry`**. I found no counterexample, and the results above give no
evidence either way.

### Places where K12 looks wrong or needs care

* **`r + 1 ≤ 2c` at a rank-maximal counterexample.** Statement L assumes `r ≤ 2c`, so
  "rank-maximal" only makes sense inside that range. This is harmless, because `2r ≤ 3c` always
  holds (`two_mul_rank_le`: `dim K ≤ c/2` and `b ≤ c`).
* **Anisotropy needs `τ` invariant under every `S_aᵀ`.** For the toral generator to commute with
  the lifts, the enlargement needs `S_aᵀ τ ≡ τ (mod 2)` for all `a`. K12's `F = (L/2L)^B` is this
  condition after the identification `L/2L ≅ L^*/2L^*` by `G`. Under that identification the
  invariance is for `S_aᵀ`, not `S_a`, which is easy to get wrong when writing coordinates.
* **The weighted-code branch.** K12's hypothesis "the full phase corrections make every sign
  weight divisible by eight" is ambiguous. The sign weight itself is `c − d_a`
  (`sign_weight_eq`), and the phase correction `2bᵀH⁻¹b` is a separate term. The theorem needs
  `8 ∣ c − d_a`, which with type zero is equivalent to `8 ∣ 2 b_aᵀ H_a⁻¹ b_a`. When all bits
  vanish this holds and the toral kernel is trivial, so L follows outright
  (`lattice_core_L_of_zero_bits`).
* **"The inherited results imply c ≥ 32, δ ≥ 1, d ≥ 6".** Only `δ ≥ 1` (item 1 above) and
  `b ≥ c/8 + 2` are formalized. `c ≥ 32` and `d ≥ 6` rest on K11 computer campaigns and are not
  used here.

### Verification of this round

* The whole file compiles on Lean `4.28.0` with Mathlib `8f9d9cf`. The only errors are the 9
  pre-existing, version-dependent ones before "Round 2 targets". The only `sorry` is still
  `lattice_core_L`.
* `#print axioms` was checked on a local copy in which those 9 old proofs are replaced by
  `sorry` (the copy is not delivered). It shows only `propext`, `Classical.choice`,
  `Quot.sound` for:
  * `chevalley_warning_anisotropy`;
  * `exists_typeZero_extension`, `anisotropy_of_rank_maximal`,
    `anisotropy_of_maximal_counterexample`, `anisotropy_dimension_bound`;
  * `K11.fixed_rank_eq`, `K11.sign_weight_eq`;
  * `K11.projected_even_overlattice`;
  * `exists_minimal_counterexample`, `LHoldsAt_of_projectionFailure`;
  * `image_card_le_two_pow`.

  In that copy, the results that go through `weighted_triplyEven` (that is, `master_bound`) or
  `toral_kernel_card_sq_le` (that is, `dotB_orthogonal_top`) also show `sorryAx`, inherited
  from the replaced old proofs. Those old proofs are complete in the delivered file. This
  applies to `weighted_sign_code_bound`, `lattice_core_L_of_weighted_code`,
  `weighted_code_violation_shape`, `lattice_core_L_of_fixed_corank`,
  `lattice_core_L_of_zero_bits`, `two_mul_rank_le` and `minimal_counterexample_structure`.
* There is no `axiom`, `admit`, `opaque`, `implemented_by` or `native_decide`. No existing
  statement or definition was changed; only the docstring of `lattice_core_L` gained a list of
  the new cases.

## Local v4.35 verification (2026-10-18, rounds 3–4)

Aristotle built on Lean v4.28. The delivered file was merged three-way with the earlier
verified v4.35 port. Three version fixes were needed:
- `Finset.prod_le_prod₀` for the nonnegative-factor product inequality;
- the canonical local `AddCommGroup (ZMod 2)` in `image_card_pow_le_of_halfProj`;
- the same local instance in `weighted_sign_code_bound`.

The whole file compiles on Lean v4.35.0-rc3. Its only `sorry` is `lattice_core_L`. Its first
612 lines and the statement of `lattice_core_L` are byte-identical to the previous port. The 16
new main results depend only on `propext`, `Classical.choice` and `Quot.sound`.
