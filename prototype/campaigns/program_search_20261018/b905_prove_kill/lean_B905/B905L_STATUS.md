# B905L — status (Round 2 and the K11 continuation)

> **File layout (Round 7).** The project now has three Lean files, built in this order:
>
> | File | Contents | First line |
> |---|---|---|
> | `B905L.lean` | everything up to and including Round 4 (6507 lines) | `import Mathlib` |
> | `B905L_R56.lean` | **all Round 5 and Round 6 declarations** (2041 lines) | `import B905L` |
> | `B905L_Milgram.lean` | Round 7: Milgram's sign formula, proved (1288 lines) | `import B905L_R56` |
>
> Rounds 5 and 6 used to sit at the end of `B905L.lean`. They were moved verbatim into
> `B905L_R56.lean` and not edited. Wherever the Round 5 and Round 6 sections below say "end of
> `B905L.lean`", read `B905L_R56.lean`. All three files are roots of the `B905L` library in
> `lakefile.toml`. The complete source of `B905L_R56.lean` is also pasted at the end of
> `ARISTOTLE_SUMMARY.md`.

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

## Round 5: discriminant forms over `F₂`, the gap bound, and what remains

`lattice_core_L` is **still open**; it remains the only `sorry` in the file. Round 5 adds a
"Round 5" section at the end of `B905L.lean` (namespaces `B905.F2Quad`, `B905.Disc`, and
`B905.LatticeL`). No existing statement or definition was changed; only the docstring of
`lattice_core_L` gained a pointer to the new results.

### (A) Discriminant-form theory (all proved)

Everything is finite. A quadratic function is `q : V → F₂` on a finite abelian group `V` whose
polar form `B(x,y) = q(x+y) − q(x) − q(y)` is additive (`IsQuad`). The Gauss sum is
`gauss q = ∑ₓ (−1)^{q x}` (an integer).

| Fact requested | Lean name | Status |
|---|---|---|
| `gauss q ² = |V|·|rad|` (if `q` vanishes on the radical); `= |V|` if nondegenerate | `F2Quad.gauss_sq_gen`, `F2Quad.gauss_sq` | **proved** |
| dimension formula `|Λ|·|Λ^⊥| = |V|·|rad|` for `Λ ⊇ rad` | `F2Quad.scard_mul_scard_orth_gen` | **proved** |
| maximal totally singular `Λ`: either `Λ^⊥ = Λ` and `gauss = |Λ|`, or `|Λ^⊥| = 4|Λ|` and `gauss = −2|Λ|` | `F2Quad.maxSing_dichotomy` (with `exists_maxSing`) | **proved** |
| hyperbolic (has a Lagrangian) ⟺ Gauss sum positive ⟺ Arf invariant 0 | `F2Quad.exists_lagrangian_iff_gauss_pos`, `F2Quad.arf_eq_zero_iff` | **proved** |
| Gauss sums multiply, Arf invariants add, two Arf-one spaces glue to a hyperbolic one | `F2Quad.gauss_osum`, `F2Quad.arf_osum`, `F2Quad.exists_lagrangian_osum_of_neg` | **proved** |
| classification of nondegenerate forms over `F₂` up to isometry by size and Arf invariant | `F2Quad.isometric_iff_card_eq_and_arf_eq` (and `isometric_of_card_eq_of_gauss_eq`) | **proved** |
| 2-elementary discriminant forms with integral norms are `F₂`-quadratic spaces | `Disc.qA`, `Disc.isQuad_qA`, `Disc.polar_qA_eq`, `Disc.cast_halfNorm`, `DualPair.isRadSing_qA` | **proved** |
| even overlattices of `D` inside `D^*` ⟷ totally singular subgroups | `DualPair.J_even`, `DualPair.lamOf_totSing`, `DualPair.J_lamOf` | **proved** |
| maximal singular (Lagrangian) subgroups ⟷ even unimodular overlattices | `DualPair.evenUnimodular_of_lagrangian`, `DualPair.lamOf_lagrangian` | **proved** |
| `D` has an even unimodular overlattice ⟺ Gauss sum of `D^*/D` positive | `DualPair.exists_evenUnimodular_iff_gauss_pos` | **proved** |
| two pieces with Gauss sum `< 0` glue to an even unimodular overlattice of their orthogonal sum | `DualPair.exists_evenUnimodular_osumPair_of_neg` | **proved** |
| Milgram: Gauss sum sign is `+` iff `8 ∣ rank` (positive definite, 2-elementary) | `DualPair.MilgramSignClaim` | **stated only** |
| even unimodular of rank 8 is `E₈` | — | not needed and not formalized (see below) |

**Formalization choices.**

* *Lattices as coordinates.* A 2-elementary even lattice is `D = ℤ^d` with Gram matrix `H`. The
  data `DualPair` record `H` (symmetric, even diagonal) and an integral `A` with `H A = 2I` and
  even diagonal. So `D^* = (A/2)ℤ^d`, `2D^* ⊆ D`, and `D^*` has integral norms. These are exactly
  the hypotheses of K12's "binary discriminant form". Symmetry of `A` is derived (`A_symm`).
* *Discriminant form without quotients.* `D^*/D` is never built as a quotient type. Instead,
  `q_A(u) = ∑_{i<j} A_{ij}u_iu_j + ∑_i (A_{ii}/2)u_i` on `F₂^d`. For integral `x` this is the
  norm of `A x/2` modulo 2 (`cast_halfNorm`, `two_mul_halfNorm`). Its polar form is `uᵀĀv`, whose
  radical is `D` modulo `2D^*`, and `q_A` vanishes there (`isRadSing_qA`). The whole `F₂` theory is
  therefore proved for forms that vanish on their radical, not only nondegenerate ones. This is
  the "quotient by the radical" step done without quotients.
* *Overlattices.* An overlattice is an additive subgroup `J` of `ℚ^d`. "Even unimodular over
  `D`" (`IsEvenUnimodularOver`) means: `ℤ^d ⊆ J`, all norms even, all pairings integral, and
  every rational vector pairing integrally with `J` lies in `J` (so `J^* = J`). No basis or Gram
  matrix of `J` is needed.
* *Arf invariant.* `arf q` is `0` if `gauss q > 0` and `1` otherwise. This is the Gauss-sum
  definition of the Arf invariant. Its equivalence with hyperbolicity and the classification are
  theorems.
* *`E₈`.* Uniqueness of `E₈` is not proved and not needed for the facts above. The `E₈^t` case
  of `lattice_core_L` is **not** in the file. The only `E₈` material is the explicit sharp toral
  example `toral_bound_attained`, and K11's maximal-toral theorem, which avoids `E₈` uniqueness.

### (B) The gap bound `b ≤ c/8 + δ`

* `gap_bound_iff` proves that **K11's missing bound is equivalent to Statement L at the same
  instance**. With `|K| = 2^k`, `|B| = 2^b` and `δ = c/2 − k`, we have `r = k + b` and
  `k ≤ c/2`, so `b ≤ c/8 + δ ⟺ 8r ≤ 5c`. The "gap" is therefore not a weaker intermediate
  statement: it is L itself, in the case (non-integral half-projectors) that
  `lattice_core_L_of_halfProj` does not cover.
* `LHoldsAt_of_gap_bound`: if the gap bound holds at every charge-minimal, rank-maximal
  counterexample, then L holds for all `c`. At such a counterexample the half-projectors are
  automatically non-integral (`minimal_counterexample_structure`).
* "Under the projected-failure hypothesis": `ProjectionFailureClaim` alone does not give the gap
  bound. `LHoldsAt_of_projectionFailure` also needs every minimal counterexample to have all
  character projections of `D` even (`AllCharProjEven`). K12 does not derive this, and says so
  ("an obstruction to an even projection, not a proof").

### Status of K12's two claims after Round 5

`ProjectedCutClaim` (K12 Lemma "projected cut") now needs only these unformalized inputs:

1. **Milgram's signature formula** for the 2-elementary even lattice `P = eD`
   (`MilgramSignClaim`), giving Gauss sum `+` when `8 ∣ rank P`;
2. **K11's transport theorem**: every even unimodular overlattice `U ⊥ R` of `D` carries a full
   lifted action of `F₂^r` with the same rational action, phases and type-zero data, i.e. a new
   `LiftedAction`/`FixedData` on another Gram matrix;
3. **K11's strict-slack peeling**: a summand of image rank `< n/8 + s` produces a violation of
   smaller charge.

The existence of the even unimodular `U ⊇ P` and `R ⊇ P'` from a positive Gauss sum is now proved
(`exists_evenUnimodular_iff_gauss_pos`). So is the fact that `P*/P` is a 2-elementary form with
integral norms (from `projected_even_overlattice` and `D^* = M/2`).

`ProjectionFailureClaim` needs `ProjectedCutClaim`, Milgram's formula (to force ranks `≡ 0, 4
(mod 8)`), and K11's all-charge theorem for `E₈^{c/8}`, which is not in K11 or in the file. The
pairing step "two rank-`4 mod 8` pieces glue" is now proved (`exists_lagrangian_osum_of_neg`,
`exists_evenUnimodular_osumPair_of_neg`).

### Exactly what remains for `lattice_core_L`

The single statement that would close L by the formalized reductions is:

> **(No minimal counterexample.)** For every charge-minimal, rank-maximal counterexample
> (`IsMinimalLCounterexample`), with `|K| = 2^k` and `|B| = 2^b`: `b ≤ c/8 + (c/2 − k)`.

This is the hypothesis of `LHoldsAt_of_gap_bound`, and `lattice_core_L_of_LHoldsAt` turns its
conclusion into `lattice_core_L`. By `gap_bound_iff` it is equivalent to L, restricted to
minimal counterexamples. Such a counterexample has all the properties in
`minimal_counterexample_structure`. K12's route would supply it from `ProjectionFailureClaim`
together with the forced evenness `AllCharProjEven`; neither is a theorem of K11/K12. No
counterexample to L was found or claimed.

### Places where the markdown/TeX looks wrong or needs care (Round 5)

* **"b ≤ c/8 + δ" is not a reduction.** As above, it is equivalent to the conclusion of L.
* **Milgram's formula is used for an unproved sign.** K12's "Gauss sum `exp(2πi n/8) = 1`" is
  Milgram's theorem, which the file does not contain (it has only `4 ∣ rank` for even unimodular
  lattices). The `F₂` consequences are proved here, with the sign as an explicit hypothesis.
* **`P*/P` 2-elementary with integral norms** follows from `J^* ⊆ D^* = M/2` only because `M` has
  norms in `4ℤ`. This is K11's `D^* = M/2`, which is used but not separately formalized.

### Verification of this round

* The whole file compiles on Lean `4.28.0` with Mathlib `8f9d9cf` (the pinned `v4.35.0-rc3`
  toolchain cannot be downloaded here). The only errors are the same 9 pre-existing,
  version-dependent ones before "Round 2 targets". The Round 5 code has no errors and no
  warnings.
* `#print axioms` shows only `propext`, `Classical.choice`, `Quot.sound` for all of `B905.F2Quad`
  and `B905.Disc`, including `isometric_iff_card_eq_and_arf_eq`, `maxSing_dichotomy`, `arf_osum`,
  `exists_evenUnimodular_iff_gauss_pos`, `J_lamOf` and `exists_evenUnimodular_osumPair_of_neg`.
  These parts do not depend on any earlier lemma of the file.
* `gap_bound_iff` and `LHoldsAt_of_gap_bound` use `toral_kernel_card_sq_le`. On Lean 4.28 they
  therefore inherit `sorryAx` from the old version-dependent proofs. Those proofs are complete in
  the delivered file.
* There is no `axiom`, `admit`, `opaque`, `implemented_by` or `native_decide`. The new `decide`
  calls are small kernel checks over `ZMod 2`. One is a 4-element Gauss-sum evaluation
  (`gauss_qPl`).

## Round 6 (continuation of Round 5)

### Step 0: the Round 5 lemmas are in the project

The checked-out `B905L.lean` already contains the complete Round 5 work (sections "Round 5:
discriminant-form theory over `F₂`" and "Round 5 (continued): the gap bound"), and the "Round 5"
section above documents it, including what failed (`MilgramSignClaim` stated only; no `E₈^t` case;
K11 transport / peeling / all-charge theorems not formalized; the gap bound is equivalent to L).
I recompiled the whole file. Round 5 names checked present and error-free include
`gauss_sq_gen`, `maxSing_dichotomy`, `exists_lagrangian_iff_gauss_pos`, `arf_osum`,
`isometric_iff_card_eq_and_arf_eq`, `DualPair`, `qA`, `J_even`, `J_lamOf`, `lamOf_lagrangian`,
`exists_evenUnimodular_iff_gauss_pos`, `exists_evenUnimodular_osumPair_of_neg`,
`MilgramSignClaim`, `gap_bound_iff`, `LHoldsAt_of_gap_bound` and `lattice_core_L_of_LHoldsAt`.
If an earlier download looked identical to Round 4, that copy predates the Round 5 commit. The
present file is a strict extension of it.

### New results (end of `B905L.lean`, section "Round 6"), all proved

| Result | Lean name |
|---|---|
| `Λ^⊥⊥ = Λ + rad` (finite, via the dimension formula) | `F2Quad.orth_orth` (with `orth_sup_rad`, `rad_le_orth`) |
| for totally singular `Λ`, `q` restricted to `Λ^⊥` vanishes on its radical (`= Λ + rad`) | `F2Quad.isRadSing_restrict_orth` |
| Gauss sum of `q|_{Λ^⊥}` equals Gauss sum of `q` | `F2Quad.gauss_restrict_orth` |
| **`Λ^⊥/Λ` is hyperbolic iff the whole space is** (K12: "the discriminant `I^⊥/I` of `J` is again hyperbolic") | `F2Quad.exists_lagrangian_restrict_orth_iff` |
| expansion `q(∑ aᵢvᵢ) = ∑ aᵢ q(vᵢ) + ∑_{j<i} aᵢaⱼ B(vᵢ,vⱼ)` | `F2Quad.IsQuad.map_sum_smul` |
| abstract quadratic functions on `F₂^N` are degree-≤2 polynomials, additive ones affine | `F2Quad.IsQuad.isQuadFn`, `F2Quad.IsQuad.isAffFn` |
| K12 "maxquad" for abstract quadratic functions: only common zero `0` ⇒ `N + ℓ ≤ 2t` | `F2Quad.quad_anisotropy_bound` |
| same on any finite-dimensional `F₂`-space | `F2Quad.quad_anisotropy_bound_finrank` |
| **same with the descent to `W/K`**: functions vanishing on `K ⊆` every radical, common zero set exactly `K` ⇒ `dim W − dim K + ℓ ≤ 2t` | `F2Quad.quad_anisotropy_bound_quotient` (with `descend`, `isQuad_descend`) |

`quad_anisotropy_bound` reuses Round 4's `chevalley_warning_anisotropy`, so there is no second copy
of the Chevalley–Warning argument. The descent is done with Mathlib's `W ⧸ K`. A quadratic function
vanishing on `K`, with `K` in its radical, is constant on cosets (`q_add_of_mem`).

**Formalization choices.** In K12, "`t` = dimension of the span of the `f̄_σ`, and `ℓ` = dimension
of its linear part" is formalized as a finite family. You apply the theorems to a basis of the span
that contains `ℓ` additive elements. Additivity of `q` means its polar form is identically zero.
The theorems hold for any family, so they are slightly more general.

### What this changes for K12's claims

* `ProjectedCutClaim`: the step "the discriminant of `J = P ⊥ P'` is again hyperbolic binary" is
  now proved in finite form. It combines `exists_lagrangian_restrict_orth_iff` with Round 5's
  correspondence between overlattices and totally singular subgroups (`J_lamOf`). The remaining
  inputs are unchanged: Milgram's sign formula, K11's transport theorem, and K11's strict-slack
  peeling.
* Proposition "maxquad" is now proved for the abstract quadratic functions of Round 5, including
  the descent to `W/K`. The link to the lattice data is still missing: no formal statement shows
  that the actual functions `f_σ(v) = a(g_σ t_v) − a(g_σ)` are quadratic with polar form
  `(π_σ v, π_σ w) mod 2`. Round 4's `anisotropy_dimension_bound` still takes this as a hypothesis.

### What failed / was not attempted to completion

* **Milgram's formula** (`MilgramSignClaim`) is still unproved. Before writing any code, I checked
  whether K12 can avoid it. It cannot. The data `D ⊆ J ⊆ D^*` give only
  `gauss(P)·gauss(P') > 0` (from `gauss_restrict_orth` and `gauss_osum`), i.e. the two signs
  *agree*. To fix the sign you need the rank modulo 8, which is exactly Milgram's input. Every
  proof I know needs theta series, Gauss reciprocity, or the 2-adic Jordan decomposition, and
  none of these is in Mathlib.
* **(B) / `lattice_core_L`**: there is no new progress. By `gap_bound_iff`, the bound
  `b ≤ c/8 + δ` with a non-integral half-projector is still equivalent to L at a minimal
  counterexample. `lattice_core_L` is still the only `sorry`, and no counterexample is claimed.

### Verification of this round

* Whole file compiled with Lean `4.28.0` and the pinned Mathlib commit `8f9d9cf`. The pinned
  `v4.35.0-rc3` toolchain is still not available here. The only errors are the same 9
  version-dependent ones before "Round 2 targets"; the Round 6 code has no errors or warnings.
* `#print axioms` for `orth_orth`, `exists_lagrangian_restrict_orth_iff`, `IsQuad.isQuadFn`,
  `quad_anisotropy_bound`, `quad_anisotropy_bound_finrank`, `quad_anisotropy_bound_quotient` and
  `chevalley_warning_anisotropy` shows only `propext`, `Classical.choice`, `Quot.sound`.
* There is no `axiom`, `admit`, `opaque`, `implemented_by` or `native_decide`. No existing
  statement or definition was changed.

## Round 7: persistence fix, and Milgram's formula proved

### (1) Round 5 and Round 6 are now in their own file

You reported that the `B905L.lean` you downloaded matched the Round 4 version (6504 lines), with
no Round 5/6 material. In the working copy here, `B905L.lean` *did* contain Rounds 5 and 6
(8539 lines), so the work was not lost. It just did not reach your download. To make delivery
robust:

* `B905L.lean` now ends exactly where Round 4 ended (6507 lines). The only difference from your
  6504-line copy is a three-line docstring pointer in `lattice_core_L`, which names the
  continuation file. No statement, definition or proof before that point was changed.
* **`B905L_R56.lean`** (first line `import B905L`) contains every Round 5 and Round 6 declaration,
  copied verbatim. Among others: `maxSing_dichotomy`, `exists_lagrangian_iff_gauss_pos`,
  `isometric_iff_card_eq_and_arf_eq`, the whole `DualPair` overlattice theory
  (`J_even`, `lamOf_totSing`, `J_lamOf`, `evenUnimodular_of_lagrangian`, `lamOf_lagrangian`),
  `exists_evenUnimodular_iff_gauss_pos`, `MilgramSignClaim`, `osumPair`,
  `exists_evenUnimodular_osumPair_of_neg`, `gap_bound_iff`, `LHoldsAt_of_gap_bound`,
  `orth_orth`, `isRadSing_restrict_orth`, `gauss_restrict_orth`,
  `exists_lagrangian_restrict_orth_iff`, `IsQuad.isQuadFn`, `IsQuad.isAffFn`,
  `quad_anisotropy_bound`, `quad_anisotropy_bound_finrank` and `quad_anisotropy_bound_quotient`.
  Nothing had to be re-proved.
* The full text of `B905L_R56.lean` is also pasted at the end of `ARISTOTLE_SUMMARY.md`.

### (2) Milgram's sign formula: **proved** (`B905L_Milgram.lean`)

| Result | Lean name | Status |
|---|---|---|
| **`MilgramSignClaim` holds for every `DualPair`** | `B905.Milgram.milgramSignClaim_holds` | **proved** |
| positive definite ⇒ `4 ∣ d` and (`gauss (qA A) > 0` ⟺ `8 ∣ d`) | `B905.Milgram.milgram_sign` | **proved** |
| quadratic Gauss sum `∑_{r mod 2m} e^{πi r²/(2m)} = (1+i)√m` | `B905.Milgram.gauss_sum_even_modulus` | **proved** |
| positive definite, `8 ∣ d` ⇒ even unimodular overlattice exists | `B905.Milgram.exists_evenUnimodular_of_posDef` | **proved** |
| positive definite ⇒ `4 ∣ d` | `B905.Milgram.four_dvd_rank_of_posDef` | **proved** |
| two pieces of rank `≡ 4 (mod 8)` glue to an even unimodular lattice | `B905.Milgram.exists_evenUnimodular_osumPair_of_rank_four_mod_eight` | **proved** |
| lattice step of K12's projected cut (`U ⊇ P`, `R ⊇ P'`, `U ⊥ R`) | `B905.Milgram.projected_cut_lattice_step` | **proved** |

The Round 5 statement `MilgramSignClaim` is unchanged, and `milgramSignClaim_holds` proves it as
stated. Round 5's conditional `exists_evenUnimodular_of_milgram` is therefore now unconditional
(`exists_evenUnimodular_of_posDef`).

**How the proof goes.** You suggested a direct count with theta-free Gauss sums over the
discriminant. That handles every step except one: some analytic or reciprocity input is
unavoidable, because Milgram's formula implies quadratic reciprocity together with the sign of the
quadratic Gauss sum. The proof keeps that input to a single one-variable statement and proves it
from Mathlib's theta functional equation. Everything else is a finite count.

1. *Analytic input* (`gauss_sum_even_modulus`). Put `τ = 1/(2m) + it`. The value `θ(τ)` is
   computed exactly in two ways:
   (a) split `∑ₙ e^{πin²τ}` into residue classes mod `2m` and apply the two-variable theta
   transformation to each class (`theta_residue`);
   (b) apply `θ(τ) = (−iτ)^{-1/2} θ(−1/τ)`, then the 2-periodicity, then the transformation once
   more (`theta_double_transform`).
   This gives an identity valid for every `t > 0` (`residue_sum_identity`). As `t → 0⁺` every
   theta factor tends to `1` (`tendsto_jacobiTheta₂_one`, by dominated convergence), and the
   branch of `(·)^{1/2}` is tracked explicitly. The only Mathlib inputs are
   `jacobiTheta₂_functional_equation`, `jacobiTheta₂_add_right` and standard analysis.
2. *Finite Fourier analysis.* `boxSum N g` sums a function on `ℤ^d` over `(ℤ/N)^d`.
   `boxSum_shift` (shift invariance for `N`-periodic `g`), `orth_vec` (orthogonality of the
   characters `v ↦ e^{2πi b·v/δ}`) and `sum_comp_hom` (fibre count for a homomorphism of finite
   groups) are proved.
3. *Diagonalization* (`exists_int_orth_pos`). Mathlib's orthogonal-basis theorem over `ℚ`, plus
   clearing denominators and a sign flip, gives an integer `C` with `det C > 0` and
   `Cᵀ H C = diag(dd)`. Positive definiteness gives `ddᵢ > 0`, and evenness gives `ddᵢ = 2mᵢ`.
4. *Change of lattice* (`boxSum_comp`). Let `g(z) = exp(πi ∑ zᵢ²/ddᵢ)`. Then the box sum of
   `x ↦ g(Cᵀx)` is `|ker(Cᵀ mod N)|` times the box sum of `g`. This is the invariance of
   discriminant Gauss sums when passing to a sublattice of finite index. It is proved by explicit
   characters: shifting by `CᵀHv` multiplies `g` by a character (`gDiag_shift`), averaging over
   `v` selects `z` with `z·adj(C) ≡ 0 mod det C` (`boxSum_select`), and that set is exactly the
   image of `Cᵀ mod N` (`select_iff_mem_range`).
5. *Bridge to the `F₂` form.* `g(Cᵀx) = (−1)^{q_A(x mod 2)}` (`gDiag_ct_eq_sgn`). It uses
   `Cᵀ x · adj(C) A x = det C · xᵀAx`, i.e. `C D⁻¹ Cᵀ = A/2 = H⁻¹`, written over `ℤ`. The box sum
   of this sign function is a positive multiple of `gauss (qA A)` (`boxSum_sgn`).
6. *Conclusion.* By the product formula over coordinates, `gauss(q_A) · K₁ = R · (1+i)^d` with
   `K₁, R > 0` (`boxSum_gDiag`, `sum_zmod_gauss`). `sign_of_eq_one_add_I_pow` then forces
   `4 ∣ d`, and gives `gauss > 0` iff `8 ∣ d`.

Positive definiteness is used only in step 3, to get `ddᵢ > 0`. For indefinite `H` the same
argument gives the general signature formula, but that is not stated here.

### (3) `ProjectedCutClaim`: what is now proved, and what is still missing

K12's proof of "projected cut" has three ingredients.

* **Lattice/discriminant step: now proved, in `DualPair` form.** Write `J = P ⊥ P'`. The
  discriminant of `J` is hyperbolic (Round 6). Milgram gives Gauss sum `+` for `P` and `P'` when
  `8 ∣ n` and `8 ∣ c − n`. Even unimodular `U ⊇ P` and `R ⊇ P'` then exist. All of this is
  `projected_cut_lattice_step` with `milgram_sign`. One link is still not formalized: the
  coordinate bridge that turns the sublattice `eD ⊆ ℚ^c` into a `DualPair` (choosing a `ℤ`-basis of
  `eD` and showing `2H⁻¹` is integral with even diagonal). Mathematically this follows from
  `projected_even_overlattice` and `D^* = M/2`.
* **K11's "transport theorem": not formalized, and not a finite statement in the reports.** In K10
  and K11 it is a VOA-level orbifold statement ("rank-preserving orbifold transport"). Its finite
  shadow would be: since `B` acts trivially on `D^*/D`, every overlattice `D ⊆ J ⊆ D^*` is
  `S_a`-invariant, and new phases `t_a` and fixed-lattice data satisfying the cocycle equations
  and congruences exist on the Gram matrix of `J`. Neither report states this precisely,
  including how the phases are re-chosen.
* **"Strict-slack peeling": not formalized, and absent from the reports.** K12 cites "K11's
  strict-slack peeling", but no such result appears in `K11_REPORT.tex`; `peel` and `slack` do
  not occur there. **This is a place where the source text looks wrong or incomplete:** the
  inequality `dim(B|_{e(L⊗ℚ)}) ≥ n/8 + s` needs a peeling theorem that is not in the inputs
  provided.

So `ProjectedCutClaim` stays **stated, not proved**. Its Milgram input and its lattice step are no
longer gaps. `ProjectionFailureClaim` additionally needs K11's all-charge theorem for
`E₈^{c/8}` (not in the reports) and uniqueness of `E₈`. Its two lattice-theoretic sub-steps are now
proved: ranks `≡ 0, 4 (mod 8)` (`four_dvd_rank_of_posDef`) and gluing of two rank-`4 mod 8` pieces
(`exists_evenUnimodular_osumPair_of_rank_four_mod_eight`).

### `lattice_core_L`

Still **open**, and still the only `sorry` in the project (in `B905L.lean`). No counterexample is
claimed. The reduction chain is unchanged (`gap_bound_iff`, `LHoldsAt_of_gap_bound`).

### Verification of this round

* The pinned `v4.35.0-rc3` toolchain is still unavailable here. Everything was compiled with Lean
  `4.28.0` against the pinned Mathlib commit `8f9d9cf`. Nine errors that depend on the toolchain
  version appear in the protected part of `B905L.lean` (before "Round 2 targets"), the same ones
  reported in earlier rounds. To compile the files that import it, those nine proofs were stubbed
  in a private local copy only. The delivered `B905L.lean` is untouched.
* `B905L_R56.lean` and `B905L_Milgram.lean` compile with **no errors and no warnings**.
* `#print axioms B905.Milgram.milgramSignClaim_holds` and
  `#print axioms B905.Milgram.gauss_sum_even_modulus` show only
  `[propext, Classical.choice, Quot.sound]`. The axiom check was run against the stubbed local copy
  and still shows no `sorryAx`, so these results use none of the nine stubbed proofs.
* There is no `axiom`, `admit`, `opaque`, `implemented_by`, `native_decide` or `sorry` in
  `B905L_R56.lean` or `B905L_Milgram.lean`. No existing statement or definition was changed.
* To make the proofs robust, the computations with `I` use `Complex.ext_iff`/`norm_num` or an
  explicit `I² = −1` normalizer, not fixed `ring_nf` normal forms. Mathlib names were checked
  against the pinned commit.

## Round 8: peeling (P) proved, transport (T) reduced, assembly of K12's route

New files, each importing the previous one: `B905L_R8.lean` ← `B905L_R8_Peel.lean` ←
`B905L_R8_Transport.lean` ← `B905L_R8_Assembly.lean` ← `B905L_R8_Example.lean`. The first one
imports `B905L_Milgram`. Everything is in namespace `B905.LatticeL.R8`. Existing files,
statements and definitions are unchanged. None of the five files contains `sorry`, `axiom`,
`admit`, `opaque`, `implemented_by` or `native_decide`. `#print axioms` for
`peel_block_violation`, `overlattice_invariant`, `lattice_core_L_of_route` and
`toral_image_on_summand_can_exceed_half` shows only `[propext, Classical.choice, Quot.sound]`.

### Formalization choices

* **Orthogonal splitting `Γ = U ⊥ R`.** This is stated in coordinates. The Gram matrix lives on
  `Fin (n + m)` and is block diagonal (`IsBlockDiag n m n m`). The first `n` coordinates span `U`,
  the last `m` span `R`. "Both pieces S-invariant" means every `S a` is block diagonal too. Any
  S-invariant orthogonal splitting with a unimodular `U` can be brought to this form by a change
  of basis, but that change of basis is **not** formalized. The transport statement
  (`CutTransport`) therefore asks for the transported vertex directly in block form.
* **Restriction to a subgroup** (`restrictSub`, `restrictSubFixed`, `restrictSub_typeZero`). An
  injective `F₂`-linear map `ι : F₂^{r₀} → F₂^r` gives a `LiftedAction` of rank `r₀`. The phases are
  renormalized from `ZMod (2^{r+1})` to `ZMod (2^{r₀+1})`. This is needed because the phase ring in
  `LiftedAction` depends on `r`. Type zero is preserved exactly.
* **Restriction to `R`** (`blockR`, `blockR_typeZero`). If the action is trivial on `U` (identity
  isometry and zero phases there), it restricts to `R` with Gram matrix `gramR`. Then
  `det G = det G_U · det G_R` (`det_block`) gives `det G_R = 1` once `det G_U = 1`. Fixed-lattice
  data on `R` always exist (`exists_fixed_basis`, `exists_bit`, `exists_fixedData`: saturated
  bases from the structure theorem for submodules of `ℤ^c` (`Submodule.basisOfPid`), and bits from the square law). Type zero transfers because
  the fixed lattices split as `U ⊕ (fixed part of R)` and the `U`-part contributes `n` to both
  `c` and `d_a`, plus `0` to the shifted norm.

### (P) Peeling: proved

`peel_block` says: if `Γ = U ⊥ R` (block form), every `S a` preserves both pieces, all nonzero
elements have type zero, `0 < m`, `8 ∣ m` and **L holds at charge `m`**, then the subgroup `A_U`
of elements acting trivially on `U` (isometry and phases) satisfies `8 · dim A_U ≤ 5 m`.

`peel_block_violation` gives the exact inequality. Write `r_U := r − dim A_U`. This is the
**full** image rank on `U`: the image of `a ↦ (S_a|_U, phases on U)` has size `2^{r_U}`. Then

  `8 r ≤ 5 m + 8 r_U`, and if `8 r > 5 (n + m)`, then `8 r_U > 5 n`.

So the slack is `s = r − 5c/8`, and the image rank on `U` is at least `5n/8 + s` (strictly more
than `5n/8`). L at the smaller charge `m < c` is supplied by strong induction
(`IsMinimalLCounterexample`). Here `r ≤ r_U + r_R` is the equality `r = r_U + dim A_U`, and
`dim A_U ≤ 5m/8` is L for the restricted action on `R`. The hypotheses "U even unimodular" and
`8 ∣ n` are not needed for this inequality; they only enter through `8 ∣ m = c − n`.

`cut_image_rank_of_transport` applies this at a minimal counterexample to any transported
vertex.

### (T) Toral transport: partly proved, reduced to a precise statement

Proved (`B905L_R8_Transport.lean`), with `M = {x : Gx mod 2 ∈ τ(K)}` (`InM`) and `D = Dlat`:

* `M_pair_even`: `(x, y) ∈ 2ℤ` for `x ∈ M`, `y ∈ D`. (This is the half of `D = M^⊥/2` that is
  needed.)
* `S_sub_mem_D`: `S_a x − x ∈ D` for every `x ∈ ℤ^c`.
* `S_two_mem_D`: `S_a v − v ∈ 2D` for `v ∈ M`. So the isometry image acts trivially on `½M / D`.
  The proof uses the mixed quadratic identity and polarization of the cocycle.
* `overlattice_invariant`: **every** additive group `J` with `D ⊆ J ⊆ ½M` is invariant under all
  `S_a`. Since K11 shows `½M = D^*`, this means every overlattice of `D` (in particular every even
  unimodular one) is S-invariant. The invariance hypothesis in (T) is therefore automatic. The
  identity `½M = D^*` is not formalized; `J ⊆ ½M` is taken as the hypothesis instead.

**Not proved:** the existence of a `LiftedAction` + `FixedData` of the same rank on the overlattice
with all nonzero elements of type zero. This is the "dual toral group" construction: new phases
from the characters of `D^*/D`. It is stated, in exactly the form the route needs, as
`CutTransport` (same rank `r`, block form, type zero, and isometric image on `U` equal in size
to the image of `a ↦ S_a e` on the cut `e`). `CutTransportTor` is `CutTransport` plus the toral
bound `2 (dim A_U^iso − dim A_U) ≤ n`.

### Flag: K12's "b_U ≥ n/8 + s" needs an extra toral bound, which is not automatic

`ProjectedCutClaim` counts the **isometric** image on the cut (`|{S_a e}|`). Peeling controls
the **full** image rank `r_U` (isometries and phases). These differ by the toral part
`dim A_U^iso − dim A_U` (`card_isoImage`: `|iso image| · 2^{dim A_U^iso} = 2^r`). K12's step
from `r_U ≥ 5n/8 + s` to the projected-cut inequality implicitly uses
`toral part ≤ n/2`. With that bound, `projectedCutClaim_of_transportTor` proves
`ProjectedCutClaim` from `CutTransportTor`.

`toral_image_on_summand_can_exceed_half` (`B905L_R8_Example.lean`) shows this bound **does not
follow from the hypotheses of L**. On `E₈ ⊥ E₈` (`c = 16`), take the diagonal toral action of
`F₂^8`: `S_a = I`, with phase vector `(a, a)`. All nonzero elements have type zero, `A_U = 0`, and
`A_U^iso = F₂^8`. So the toral part on the first `E₈` is `8 > 8/2`. This is not a
counterexample to L (`8·8 ≤ 5·16`), but it shows that the toral bound must come from the
transport construction itself (for example, from the dual toral group having rank `≤ n/2` on
`U`). It cannot be derived from type zero. This is the gap in the K12 text.

### Assembly

* `projectedCutClaim_of_transportTor`: `CutTransportTor` for every eligible cut at a minimal
  counterexample implies `ProjectedCutClaim`.
* `no_proper_char_rank_div_eight`: from `ProjectedCutClaim` and `AllCharProjEven` at a minimal
  counterexample, no character projector `e_χ = 2^{-r} ∑ χ(a) S_a` (`eChar`, proved idempotent,
  self-adjoint and commuting with all `S_a`) has rank `n` with `0 < n < c` and `8 ∣ n`. Its
  isometric image has at most 2 elements, so the projected cut would give `n + 8r ≤ 5c + 8`.
* `LHoldsAt_of_route` / `lattice_core_L_of_route`: Statement L (in exactly the form of
  `lattice_core_L`) holds for all `c`, given three hypotheses at every charge-minimal, rank-maximal
  counterexample:
  - **(A)** `CutTransportTor` for every eligible projected cut;
  - **(B)** `AllCharProjEven`;
  - **(C)** the "rank-four case" is impossible: no minimal counterexample has all character
    projections even and no proper character of rank divisible by 8.

### What remains (`lattice_core_L` is still open)

`lattice_core_L` (in `B905L.lean`) is still the only `sorry` in the project. No counterexample is
claimed. Using `peel_block_violation` (proved), the remaining input is the single statement:

> **(R)** For every charge-minimal, rank-maximal counterexample `(Γ, L, F)`:
> (A) every eligible projected cut `e` admits a transported vertex as in `CutTransportTor`,
> **and** (B) all character projections of `D` are even, **and** (C) such a counterexample cannot
> have all character projections even with no proper character of rank divisible by 8.

The hypothesis list of `lattice_core_L_of_route` is exactly (R). Taken separately:
(A) is the dual-toral-group construction **plus** a toral bound that type zero alone does not
give (see the example above). (B) is K12's "forced evenness", which is the opposite of
`ProjectionFailureClaim`. (C) needs K11's all-charge theorem for `E₈^{c/8}` and the uniqueness of
`E₈`. None of the three is proved here.

### Verification of this round

As in earlier rounds, only Lean `4.28.0` with the pinned Mathlib commit `8f9d9cf` was available.
The nine version-dependent errors in the protected part of `B905L.lean` were stubbed in a private
copy only, and the axiom checks above show that no new result depends on those stubs. The new
files compile there with no errors.

## Round 9: persistence restored, and part (C) of (R) — the rank-four case

### Persistence

All five Round 8 files (`B905L_R8.lean`, `B905L_R8_Peel.lean`, `B905L_R8_Transport.lean`,
`B905L_R8_Assembly.lean`, `B905L_R8_Example.lean`) are in the project and listed in
`lakefile.toml`, together with the new `B905L_R9.lean`. They were recompiled in this round
(see "Verification" below); nothing had to be re-proved. Their full source, and that of
`B905L_R9.lean`, is in `B905L_R8_SOURCE.md` (the project summary file is regenerated
automatically at the end of each run, which is why source pasted into it does not survive).

### Flag: there is no "Statement L for `E₈^t`" theorem

The request refers to "K11's all-charge `E₈^{c/8}` theorem (lattice_core_L for E8^t is proved in
`B905L.lean`)". **No such theorem exists**, neither in `B905L.lean` (nor `B905L_R56.lean`,
`B905L_Milgram.lean`, the Round 8 files), nor in `K11_REPORT.tex`:
* the theorems of `B905L.lean` about `E₈` are `E8_det`, `E8_symm`, `E8_even`, `E8_posDef`,
  `toralE8_typeZero`, `toral_bound_attained` (one rank-5 action on `E₈`);
* the closest general results are `lattice_core_L_of_maximal_toral` (`dim K = c/2`),
  `lattice_core_L_of_image_le` (`dim B ≤ c/8 + 1`), `lattice_core_L_of_small_image`, the glue
  results, and `lattice_core_L_of_halfProj`; none of them covers arbitrary actions on `E₈^t`;
* `K11_REPORT.tex` proves the maximal-toral theorem (whose equality case is `E₈^{c/8}`) and
  reports **computer searches** of specific families on `E₈` (the root-sign family, maximum rank
  five) and of specific actions on `E₈^2`, `E₈^3`, Niemeier lattices; it contains no
  theorem asserting L for every action on `E₈^t`.

So the phrase "K11's all-charge theorem for `E₈^{c/8}`" in `K12_minimal_counterexample.tex`
(proof of "projection failure") has no source to point to. Statement L for every action on
`E₈^t` is itself a special case of L that is open here. It is stated as the hypothesis
`LHoldsOnBlocks8` below, for **any** block lattice of rank-8 blocks, so uniqueness of `E₈` is
not needed. (For a `GramData` that is block diagonal with `8 × 8` blocks, each block is even,
positive definite and integral, and the block determinants are positive integers with product
`1`, so each block is even unimodular of rank 8; this remark is not needed by any proof.)

### What is proved (`B905L_R9.lean`, namespace `B905.LatticeL.R9`)

| Result | Lean name | Status |
|---|---|---|
| Rank equals trace for a rational idempotent; full-rank idempotent is `1` | `rank_eq_trace_of_idem`, `eq_one_of_rank_eq` | proved |
| Character projectors are pairwise orthogonal and sum to `1` | `eChar_mul_eChar_of_ne`, `sum_eChar` | proved |
| At a minimal counterexample the isometric image has more than 4 elements | `four_lt_card_image` | proved |
| K12 step 2: no character projector of positive rank divisible by 8 (with `ProjectedCutClaim`, `AllCharProjEven`) | `char_rank_not_pos_dvd_eight` | proved |
| K12 step 3: for `l ≠ m`, `e_l + e_m` cannot have rank `≥ 16` divisible by 8 | `pair_rank_not_ge_sixteen_dvd_eight` | proved |
| K12 steps 2–3 combined: `CharRankMod8` ⇒ every character has rank `0` or `4` | `allCharRankFour_of_mod8` | proved |
| Refined route: L from (A), (B), (Mod8), (C₄) | `lattice_core_L_of_route_four` | proved |
| (C₄) from L on rank-8 block lattices plus transport | `rankFour_false_of_blockTransport` | proved |
| Fully assembled route: L from (A), (B), (Mod8), (T₄), (E8) | `lattice_core_L_of_route_blocks` | proved |

New definitions: `CharRankMod8 L` (every `rank e_χ` is `0` or `4` mod 8), `AllCharRankFour L`
(every `rank e_χ ∈ {0, 4}`), `IsBlockGram8 G` (block diagonal with `8 × 8` blocks),
`LHoldsOnBlocks8 t` (Statement L for all `GramData (8t)` with `IsBlockGram8`),
`RankFourBlockTransport c r` (some anomaly-free action of the same rank `r` lives on a block
lattice of rank-8 blocks of rank `c`).

Formalization choices:
* the whole-space case (`rank e_χ = c`, or `rank (e_l + e_m) = c`) is handled with
  `minimal_counterexample_structure`: `e = 1` forces the image of `S` to have at most 2 (resp. 4)
  elements, while a minimal counterexample has more than `2^(c/8+1) ≥ 4`;
* the projected cut is used through `ProjectedCutClaim`, which Round 8 derives from (A)
  (`projectedCutClaim_of_transportTor`);
* step 3 uses `n + 8r ≤ 5c + 16` with `8r ≥ 5c + 8` (since `8 ∣ c`), giving `n ≤ 8`.

### What remains

Part (C) is now reduced to:
* **(Mod8)** K12's Milgram step: at a minimal counterexample with all character projections
  even, every `rank e_χ` is `0` or `4` mod 8. Milgram's formula is proved
  (`B905.Milgram.milgram_sign`, `four_dvd_rank_of_posDef`), but applying it needs `e_χ D` as a
  `DualPair` (a 2-elementary even lattice with integral dual norms), i.e. `D^* = M/2` and the
  discriminant of `e_χ D`; that bridge is not formalized.
* **(C₄)** the rank-four case. It follows (`rankFour_false_of_blockTransport`) from
  **(T₄)** `RankFourBlockTransport` (pair the rank-4 pieces with
  `exists_evenUnimodular_osumPair_of_rank_four_mod_eight`, then transport the action, the same
  construction that (A) needs) and **(E8)** `∀ t, LHoldsOnBlocks8 t`, which is not proved
  anywhere (see the flag above).

`lattice_core_L` is still the only `sorry` in the project; no counterexample is claimed.

### Verification of this round

Only Lean `4.28.0` with the pinned Mathlib commit `8f9d9cf` was available. As before, the nine
version-dependent proof errors in the protected part of `B905L.lean` were repaired in a private
copy only (proof-level edits, no statement changed); your `B905L.lean` is untouched. In that
setting `B905L_R56`, `B905L_Milgram`, the five Round 8 files and `B905L_R9` compile with no
errors, and `#print axioms` on every Round 8 and Round 9 result listed above shows only
`propext`, `Classical.choice`, `Quot.sound`. The new files have not been compiled on Lean 4.35.

## Round 10: blocks permute, `D* = ½M`, `(Mod8)` proved, and `c = 8` reduced to (B)

### Files

Three new files, all roots of the `B905L` library in `lakefile.toml`, each importing the
previous one: `B905L_R10_Blocks.lean` (imports `B905L_R9`) ← `B905L_R10_Mod8.lean` (also imports
`B905L_Milgram`) ← `B905L_R10_E8.lean`. Namespace `B905.LatticeL.R10`. Their complete source is
in `B905L_R10_SOURCE.md`. No existing file, statement or definition was changed. The new files
contain no `sorry`, `axiom`, `admit`, `opaque`, `implemented_by` or `native_decide`.
`#print axioms` for `isometry_permutes_blocks`, `orthProj_comm`, `invol_eq_pm_one_of_lt`,
`mem_dual_Dlat_iff`, `four_dvd_rank_of_projHyp`, `charRankMod8_of_even`, `LHoldsAt_eight_of_even`,
`lattice_core_L_of_route_blocks'` and `orbit_sum_bound` shows only
`[propext, Classical.choice, Quot.sound]`.

### What is proved

| Result | Lean name | File |
|---|---|---|
| Eichler: on a positive definite lattice any two integral `G`-orthogonal projectors commute | `orthProj_comm` (with `mem_closure_indec`, `indec_proj`) | `R10_Blocks` |
| An even unimodular lattice of rank `c` splits into at most `c/8` nonzero orthogonal summands | `card_nonzero_le` | `R10_Blocks` |
| Rank `< 16`: integral orthogonal projectors are `0`, `1`; an involutive isometry `≡ 1 (mod 2)` is `±1` | `orthProj_trivial_of_lt`, `invol_eq_pm_one_of_lt` | `R10_Blocks` |
| A rank-8 block of an `IsBlockGram8` lattice does not split | `sub_blockProj_trivial` | `R10_Blocks` |
| **Every isometry of an `IsBlockGram8` lattice permutes the blocks**: `∃ σ, S P_i = P_{σ i} S` | `isometry_permutes_blocks`, `isometry_maps_block` | `R10_Blocks` |
| **`D* = ½M`**: `y` pairs integrally with `D` iff `2y ∈ M` | `mem_dual_Dlat_iff` | `R10_Mod8` |
| Generic Milgram step: `eN` even + dual condition ⇒ `4 ∣ rank e` | `four_dvd_rank_of_projHyp` (`ProjHyp`) | `R10_Mod8` |
| `M ⊆ D`; `4 ∣ v²` on `M` | `M_sub_D`, `M_norm_four` | `R10_Mod8` |
| **`(Mod8)` is a theorem**: type zero + `AllCharProjEven` ⇒ `4 ∣ rank e_χ` for every `χ` | `four_dvd_rank_eChar`, `charRankMod8_of_even` | `R10_Mod8` |
| **`c = 8`**: no minimal counterexample of charge 8 has all character projections even | `no_minimal_counterexample_eight_of_even` | `R10_E8` |
| **`c = 8`**: `LHoldsAt 8` from (B) at charge 8 alone; `LHoldsOnBlocks8 1` from `LHoldsAt 8` | `LHoldsAt_eight_of_even`, `LHoldsOnBlocks8_one_of_LHoldsAt` | `R10_E8` |
| The Round 9 route with `(Mod8)` removed | `lattice_core_L_of_route_blocks'` | `R10_E8` |
| `9 + s ≤ 5·2^s` (`s ≥ 1`) and the orbit sum `5f + ∑(9+s_j) ≤ 5(f + ∑ 2^{s_j})` | `nine_add_le_five_mul_two_pow`, `orbit_sum_bound` | `R10_E8` |

### How the block theorem is proved (no roots, no uniqueness of `E₈`)

The user's hint ("roots stay inside a block") needs the blocks to be root lattices, i.e. the
uniqueness of `E₈`, which is not in Mathlib. The proof here avoids it.
1. Every vector of a positive definite lattice is a sum of *indecomposable* vectors (vectors
   that are not `y + z` with `y, z ≠ 0`, `(y, z) = 0`), by induction on the norm.
2. An integral orthogonal projector `E` satisfies `Ev ∈ {0, v}` for indecomposable `v`, since
   `v = Ev + (v − Ev)` is an orthogonal splitting. Hence any two such projectors commute.
3. For a family of orthogonal projectors summing to `1`, the involutions `1 − 2∑ a_k P_k` form an
   action of `F₂^n` whose character sum is everything (glue index `1`). K11's glue count, which
   rests on `even_unimodular_rank_ge_eight`, then gives `8 · #(nonzero P_k) ≤ c`. So a rank-8
   block cannot be split.
4. For an isometry `S`, the conjugates `Q_j = S⁻¹ P_j S` are integral orthogonal projectors.
   They commute with `P_i`, so `Q_j P_i` is a sub-projector of `P_i`, hence `0` or `P_i`.
   Exactly one `j = σ(i)` gives `P_i`. `σ` is surjective, hence a permutation, and
   `S P_i = P_{σ i} S`.

### How `(Mod8)` is proved

K12's step "Milgram ⇒ every `rank e_χ` is `0` or `4 (mod 8)`" is now a theorem. It needs only
type zero and `AllCharProjEven`, not minimality. With `P = e_χ D`:
* `P* = V_χ ∩ D* = V_χ ∩ ½M` by `D* = ½M`. This is only the easy direction of "dual of a
  projection".
* `2P* ⊆ P` because `M ⊆ D` and `e_χ v = v` on `V_χ`.
* Norms on `P*` are integral because `4 ∣ v²` on `M`.

A `ℤ`-basis of `2^r e_χ D ⊆ ℤ^c` (`Submodule.basisOfPid`) gives `H` (the Gram matrix of `P`) and
`A = 2H⁻¹`. Together they form a `DualPair`, so `four_dvd_rank_of_posDef` (Milgram) gives
`4 ∣ rank P`. The step `rank P = rank e_χ` is `rank_e_eq`.

### Status of the inputs of `lattice_core_L_of_route_blocks`

| Input | Status after Round 10 |
|---|---|
| (A) `CutTransportTor` | **not proved** (see below) |
| (B) `AllCharProjEven` at minimal counterexamples | not proved |
| (Mod8) `CharRankMod8` | **proved** (`charRankMod8_of_even`); removed in `lattice_core_L_of_route_blocks'` |
| (T₄) `RankFourBlockTransport` | **not proved** (the same construction as (A)) |
| (E8) `LHoldsOnBlocks8 t` | `t = 1` reduced to (B) at charge 8 (`LHoldsAt_eight_of_even`); `t ≥ 2` not proved |

`lattice_core_L` is still the only `sorry` in the project. No counterexample is claimed.

### Part (1), transport: what was done and what blocks it

Done: `D* = ½M` (`mem_dual_Dlat_iff`), the missing piece flagged in Round 8. With
`overlattice_invariant` (Round 8) this gives that every overlattice `J` with `D ⊆ J ⊆ D*` is
invariant under all `S_a`.

Not done: the construction of a `GramData` for `J` together with a `LiftedAction` and
`FixedData` of the same rank, all of type zero. So `CutTransport`, `CutTransportTor` and
`RankFourBlockTransport` remain unproved. The precise difficulty, in Statement L's language:
* Write `A = K ⊕ A₁` and choose lifts `g'_a` of `S_a` (`a ∈ A₁`) on `J`, agreeing with `g_a` on
  `D`. The group generated by these lifts and the dual toral group `K' = (J/D)^` is a priori
  only an extension of `B` by `K'`: squares and commutators of the `g'_a` are characters of `J`
  that are trivial on `D`, i.e. elements of `K'`.
* Because `S_a` acts trivially on `D*/D` (`S_two_mem_D`), changing a lift by an element of `K'`
  does **not** change these commutators. So the commutator pairing `A₁ × A₁ → K'` is intrinsic,
  and one must prove that it vanishes (and that the squares can be killed) before the cocycle
  law of `LiftedAction` can hold on `J` with `F₂^r` as the indexing group.
* Type zero of the new elements `(a, κ)` must then be checked from the congruences on `Γ`. For
  `κ ∈ K'` alone it holds, because the characters of `J/D` are represented by vectors of
  `M ∩ J` and `4 ∣ v²` on `M` (`M_norm_four`). The mixed elements are the real work.
* The toral bound of `CutTransportTor` must come from this construction
  (`toral_image_on_summand_can_exceed_half` shows that type zero alone does not give it).

The heuristic behind K12's claim ("gauging an anomaly-free subgroup `K` of an anomaly-free
elementary abelian group with split extension gives a split dual group without anomaly") is
plausible, but its lattice-level proof is a separate project. It was not attempted beyond
the points above.

### Part (2), `LHoldsOnBlocks8`: what was done and what remains

* `t = 1`: by `LHoldsAt_eight_of_even`, L at `c = 8` follows from (B) at charge 8 alone.
  The other inputs are discharged:
  * the projected cut is vacuous at `c = 8`;
  * `(Mod8)` is proved;
  * two characters of rank 4 give an isometric image of size `≤ 4`, while a minimal
    counterexample has more than 4 (`four_lt_card_image`).

  The finite facts proved for a single block are `invol_eq_pm_one_of_lt` (the kernel of
  `B → O(Γ/2Γ)` is inside `{±1}`) and `orthProj_trivial_of_lt`. These did not suffice to close
  `t = 1` without (B), so **`t = 1` is not proved unconditionally**.
* `t ≥ 2`: the block permutation (`isometry_permutes_blocks`) and the orbit arithmetic
  (`orbit_sum_bound`) are proved. The remaining steps of K11's argument are not formalized:
  the reduction of `LHoldsOnBlocks8 t` to the factor-preserving case, the kernel bound, and the
  factor-preserving induction.

### Places where the TeX/markdown looks wrong or needs care (Round 10)

* **"roots stay inside a block"** presupposes that each block is a root lattice (`E₈`). For
  `IsBlockGram8` with arbitrary even unimodular rank-8 blocks this is the uniqueness of `E₈`.
  The block permutation is true without it (proved here by Eichler's argument).
* **"a nonsingleton orbit contributes zero cyclic anomaly"** (K11_E8t_bound.tex). In Statement
  L's language, for `a` in the kernel `A₀` and an orbit of `2^s ≥ 2` blocks, the contribution
  to `c − d_a + 2 b_aᵀ H_a⁻¹ b_a` is `2^s` times the contribution `n` of one block. Being
  `≡ 0 (mod 8)` needs `4 ∣ n` per block. This is the statement "an order-2 lift has
  `ρ ∈ ¼ℤ`" (van der Blij/Milgram for the fixed lattice). It is not stated in the markdown and
  is not proved here.
* **"its kernel injects into one `E₈` for each other orbit, of rank at most 9"** is a
  Lie-theoretic fact (2-rank of the group `E₈`). Its lattice analogue is: a lifted action on a
  rank-8 even unimodular lattice, without type zero, has `r ≤ 9`. It is not a consequence of
  anything in Statement L's formal setup proved so far, and needs its own proof.
* **K12 (B) "forced evenness"** remains the one input that `t = 1` depends on. K12 itself
  presents it only conditionally ("if forced by strict violation, would finish Statement L").

### Verification of this round

Only Lean `4.28.0` with the pinned Mathlib commit `8f9d9cf` was available. As in previous
rounds, the protected part of `B905L.lean` was repaired **in a private copy only**, by
proof-level edits, and your `B905L.lean` is untouched. The edits were:
* line 58: `smul_eq_mul`/`invOf_eq_inv` instead of `Nat.card_eq_fintype_card`;
* `if_pos`/`if_neg` for `ite_eq_left`/`ite_eq_right`;
* `show dotB _ _ = 0`/`change` before rewriting `dotB_apply`;
* `simp only at h2` before a rewrite at line 407.

In that setting all three new files compile with no errors and no warnings. The axiom checks
above were run there. The new files have not been compiled on Lean 4.35. Names that may need
port edits are `LinearMap.IsRefl.nondegenerate_iff_separatingLeft`,
`LinearMap.BilinForm.orthogonal_orthogonal`, `Submodule.basisOfPid`,
`LinearMap.finrank_range_of_inj`, `mul_eq_one_comm` and `Matrix.mul_nonsing_inv`.

## Round 11: the type-zero quantity is in `4ℤ`; odd projections occur at the extremal rank

### Files

There are two new files. Both are roots of the `B905L` library in `lakefile.toml`, and both
use the namespace `B905.LatticeL.R11`:
* `B905L_R11_Quarter.lean` (imports `B905L_R10_E8`);
* `B905L_R11_OddExample.lean` (imports `B905L_R11_Quarter`).

Their complete source is in `B905L_R11_SOURCE.md`. No existing file, statement or definition was
changed. The new files contain no `sorry`, `axiom`, `admit`, `opaque` or `implemented_by`, and
no compiled-evaluation tactic. Every finite computation uses `decide +kernel`, which the kernel
checks. `#print axioms` shows only `[propext, Classical.choice, Quot.sound]` for:
`four_dvd_card_of_char`, `charNorm_mod_four`, `exists_twoInv`, `typeZero_iff_int`,
`typeZero_quantity_mod_four`, `typeZero_iff_bit`, `shiftTypeZero_extFixed` and
`odd_projection_extremal_example`.

### What is proved

| Result | Lean name | File |
|---|---|---|
| Core van der Blij/Milgram step: `A` positive definite with `A D = 2`, `D` even, `γ` characteristic for `A`, `A e = e` and `γ·e = 1` for some basis vector `e`, and `4 ∣ γᵀAγ`. Then `4 ∣ n` | `four_dvd_card_of_char` | `R11_Quarter` |
| **van der Blij mod 4**: `A` symmetric positive definite with `H = 2A⁻¹` integral and even, `γ` characteristic for `A`. Then `γᵀAγ ≡ d (mod 4)` | `charNorm_mod_four` (via `four_dvd_add_of_pad`) | `R11_Quarter` |
| For every element `a`, `A_a = 2H_a⁻¹` is integral, symmetric and positive definite, and the bits `b_a` are characteristic for `A_a` | `exists_twoInv` | `R11_Quarter` |
| Type zero as an integer congruence: `TypeZero F a ↔ 8 ∣ (c − d_a) + b_aᵀ A b_a` | `typeZero_iff_int`, `typeZero_iff_bit` | `R11_Quarter` |
| **The type-zero quantity is always in `4ℤ`**: if `4 ∣ c`, then `c − d_a + 2 b_aᵀ H_a⁻¹ b_a ∈ 4ℤ` for **every** `a`. So type zero is a single bit per element (`ρ ∈ ¼ℤ` for every order-2 lift; Round 10 flagged this fact as missing) | `typeZero_quantity_mod_four` | `R11_Quarter` |
| Type zero of shifted bits, and its behaviour under toral enlargement | `two_shiftNorm_of`, `shiftTypeZero_iff_int`, `shiftTypeZero_extFixed` | `R11_OddExample` |
| **Odd projection at the extremal rank** (exact). On `E₈` with `r = 5` (`8r = 5c`), there is a type-zero action with a non-toral element and `x ∈ D` such that `(e_χ x)² = 3/2` for `χ = (0,1,0,0,0)`. Hence `¬ AllCharProjEven` | `odd_projection_extremal_example` | `R11_OddExample` |

### Part (1): the odd-projection case

**What the mod-4 theorem gives.** By `typeZero_quantity_mod_four`, the type-zero congruence of
Statement L carries exactly one bit per element: the quantity is in `4ℤ` automatically, and
type zero asks that it be in `8ℤ`. This is the van der Blij congruence for the fixed lattice
`U_a`. The bits `b_a` are a characteristic vector of `A_a = 2H_a⁻¹`, and
`b_aᵀ A_a b_a ≡ d_a (mod 4)`. The mod-8 refinement (the signature-mod-8 form of van der Blij)
needs the norm of a characteristic vector of the even 2-elementary lattice `U_a`. That is a
Gauss-sum statement for the discriminant form of `U_a`, and it is not formalized.

**The example shows (B) is not forced by the hypotheses of L.**
`odd_projection_extremal_example` gives a configuration satisfying every hypothesis of
Statement L in which a character projection of `D` contains an odd vector:
* lattice: `G = E₈` (the Gram matrix `E8` of the original file), `c = 8`;
* group: `r = 5`, so `8r = 5c` (extremal, **not** a counterexample);
* base: two commuting non-toral involutions `exS1`, `exS2` (with `exS3 = exS1·exS2`). Their fixed
  lattices have ranks `3, 3, 2`, bits `(1,0,0), (1,0,0), (1,0)`, and `A = 2H⁻¹` equal to
  `[[3,2,1],[2,2,1],[1,1,1]]`, `[[19,21,6],[21,25,7],[6,7,2]]` and `[[2,1],[1,1]]`;
* base phases modulo 8 (index `a₀ + 2a₁`): `(4,2,4,4,2,2,4,6)`, `(4,0,0,2,0,6,0,2)`,
  `(0,4,6,0,4,2,6,4)`;
* three toral enlargements (`extAction`) with phase vectors `(0,0,0,1,0,1,1,1)`,
  `(0,1,1,0,1,0,0,1)` and `(1,0,0,0,0,0,0,0)`;
* odd witness: `x = (0,0,0,0,1,0,1,1) ∈ D`. For `χ = (0,1,0,0,0)`,
  `charProj χ x = 8 (1 + S₁ − S₂ − S₃) x`, of norm `1536 = 2^10 · 3/2`.

All 31 nontrivial elements have type zero. These are 32 integer congruences, one per base
element and toral shift. Every fact is checked exactly in Lean (`decide +kernel`).

**Consequence for the route.** Any proof of (B) at a minimal counterexample has to use the
strict inequality `8r > 5c` or the minimality. It cannot follow from the type-zero conditions
plus extremality alone. In particular, ProjectionFailureClaim (K12) and (B) are not in conflict
with the existence of type-zero actions that have odd projections. The open case is exactly
"odd projection together with strict violation".

**Search for a strict violation (exploration only, not Lean-verified).** I ran randomized
searches over actions on `E₈` generated by products of reflections in an `A₁⁸` frame, plus
toral enlargements, with base ranks `b = 2..5`. They found many `r = 5` type-zero actions, and
many of them have odd character projections (norms `1/2, 1, 3/2, 5/2`). **None has `r = 6`.**
Other observations from the same searches:
* the family `B = ⟨D₄-involution, −1⟩` gave only even projections;
* a single non-`±1` involution allowed at most 3 toral generators (`r ≤ 4`);
* every sampled lift had type-zero quantity in `4ℤ`, as `typeZero_quantity_mod_four` predicts.

These searches are not exhaustive, so they do **not** prove L at `c = 8`. No candidate
counterexample was found.

**A bound `b ≤ c/8 + δ` in the odd case** was not obtained.

### Part (2): Statement L at `c = 8` without (B)

This part is **not proved**. The example above shows the route via (B) cannot use type zero
alone. An unconditional proof at `c = 8` needs either:
* a classification-strength input (the 2-subgroups of `W(E₈)` with the lifting data); or
* a direct proof that a type-zero action on a rank-8 even unimodular lattice has `r ≤ 5`.

A finite `decide` enumeration over all isometries of `E₈` is out of reach: `|W(E₈)| = 696729600`.
The kernel would also need the uniqueness of `E₈`, which is not in Mathlib, to cover arbitrary
even unimodular `G` of rank 8. The facts proved so far for a single block are:
* `invol_eq_pm_one_of_lt` and `orthProj_trivial_of_lt` (Round 10);
* the mod-4 theorem (this round).

### Part (3): CutTransport

This part was not attempted this round. Its status is as described in Round 10.

### Places where the markdown looks wrong or needs care (Round 11)

* **"(B) forced evenness"** cannot be a consequence of the hypotheses of L. Odd projections
  occur in exact type-zero actions at `8r = 5c` (`odd_projection_extremal_example`). A proof
  of (B) at a minimal counterexample must use strict violation or minimality, as K12 phrases
  it conditionally.
* **"van der Blij: the norm of a characteristic vector ≡ signature mod 8"** applies to
  *unimodular* lattices. The fixed lattices `U_a` are 2-elementary, not unimodular. For them,
  what holds without discriminant-form input is the mod-4 statement proved here
  (`charNorm_mod_four`). The mod-8 statement needs the Gauss sum of the discriminant form.
* `e_χ x` need not be integral (in the example, `e_χ x = ¼ (1 + S₁ − S₂ − S₃) x`). So
  "`(e_χ x)²` odd" should be read as "`(e_χ x)² ∉ 2ℤ`". The example has `(e_χ x)² = 3/2`.

`lattice_core_L` remains the only `sorry` in the project. No counterexample is claimed.

### Verification of this round

Only Lean `4.28.0` with the pinned Mathlib commit was available, not Lean 4.35. As before, the
protected part of `B905L.lean` was repaired in a **private copy only**, with the same
proof-level edits listed in Round 10. Your `B905L.lean` is untouched. In that setting both new
files compile with no errors and no warnings, and the axiom checks above were run there. The
`decide +kernel` checks in `B905L_R11_OddExample.lean` take about 25 seconds in total.

## Round 12: uniqueness of the even unimodular lattice of rank 8

### Files

There are five new files. All are roots of the `B905L` library in `lakefile.toml`, and all use
the namespace `B905.LatticeL.R12`:
* `B905L_R12_Minkowski.lean` (imports `Mathlib` only);
* `B905L_R12_Complement.lean` (imports `B905L_R12_Minkowski`);
* `B905L_R12_Frame.lean` (imports `B905L_R12_Complement`);
* `B905L_R12_GramData.lean` (imports `B905L_R11_OddExample` and `B905L_R12_Frame`);
* `B905L_R12_E8Unique.lean` (imports `B905L_R12_GramData`).

Their complete source is in `B905L_R12_SOURCE.md`. No existing file, statement or definition was
changed. The new files contain no `sorry`, `axiom`, `admit`, `opaque`, `implemented_by` or
`native_decide`. The finite checks use `decide` or `fin_cases`, which the kernel checks.
`#print axioms` shows only `[propext, Classical.choice, Quot.sound]` for:
`exists_short_vector`, `exists_root_rank_eight`, `two_elementary_det_le`, `exists_root_frame`,
`exists_frame_matrix`, `gramData8_exists_root`, `gramData8_exists_frame`, `code_coordinates`,
`frameCode_finrank`, `even_unimodular_eight_equiv_E8`, `gramData8_equiv_E8` and
`gramData8_equiv_E8_unimodular`.

**Toolchain note.** These files were compiled with Lean 4.28 and the Mathlib that matches it,
which was the only toolchain available in this session. They were not compiled on Lean v4.35.
Proofs avoid fragile `simp` normal forms where possible; most rewriting uses named lemmas
(`mulVec_mulVec`, `dotProduct_mulVec`, `vecMul_transpose`, `adjugate_mul`, `Matrix.rank_transpose`,
`LinearMap.finrank_range_add_finrank_ker`, `Fintype.exists_ne_map_eq_of_card_lt`, ...).

### What is proved (target (2))

| Result | Lean name | File |
|---|---|---|
| Minkowski's convex body theorem for integral positive-definite Gram matrices: if `2ⁿ √det G < Rⁿ πⁿᐟ² / Γ(n/2+1)` then some `x ≠ 0` has `xᵀGx < R²` | `exists_short_vector` | Minkowski |
| An even positive-definite rank-8 Gram matrix with `det ≤ 11` has a root (`xᵀGx = 2`) | `exists_root_rank_eight` | Minkowski |
| The orthogonal complement of a root (via a primitive functional) has `g²·det = 2·det G`, `g ∈ {1,2}` | `root_complement` | Complement |
| The orthogonal complement of `k` mutually orthogonal roots in a unimodular lattice is `2`-elementary, so its determinant is at most `2^k` | `two_elementary_det_le` | Frame |
| Every even unimodular positive-definite lattice of rank 8 has 8 mutually orthogonal roots | `exists_root_frame` | Frame |
| Frame form: an integral `V` with `Vᵀ G V = 2·I` and `V Vᵀ G = 2·I` | `exists_frame_matrix` | Frame |
| `GramData 8` versions | `gramData8_exists_root`, `gramData8_exists_frame` | GramData |
| The frame code `C = Vᵀ G ℤ⁸ mod 2` is self-dual, has no word of weight 2, and has dimension 4 | `frameCode_selforth`, `frameCode_dual`, `frameCode_no_weight_two`, `frameCode_finrank` | E8Unique |
| Such a code has words `a, b, c` with `j ↦ (a_j, b_j, c_j)` a bijection `Fin 8 → (ZMod 2)³`, so it is the extended Hamming code | `code_coordinates` | E8Unique |
| **Uniqueness of `E8`:** every positive-definite even unimodular integral Gram matrix of size 8 satisfies `Pᵀ G P = E8` for some integral `P` with `det P = ±1` | `even_unimodular_eight_equiv_E8`, `gramData8_equiv_E8`, `gramData8_equiv_E8_unimodular` | E8Unique |

Here `E8` is the Cartan matrix already defined in `B905L.lean`.

### Route taken for (2), and why

1. *Roots.* Minkowski's theorem gives a root once `det` is small, but used alone it stalls after
   five mutually orthogonal roots: the complement determinants grow faster than the volume bound.
   Two arguments fix this. The complement of a root has `det(UᵀGU) = 2 det G / g²`
   (`root_complement`). The complement of `k` orthogonal roots in a unimodular lattice satisfies
   `2N* ⊆ N`, so `det ≤ 2^k` (`two_elementary_det_le`). In rank `8 − k` the bound `2^k` is
   always small enough for Minkowski (`vol_one` … `vol_eight`). Iterating (`frame_step`) gives 8
   orthogonal roots.
2. *Construction A.* With the frame matrix `V`, `y ↦ m(y) = VᵀGy` is injective and
   `m(y)·m(z) = 2·(yᵀGz)`. Also `m(Vt) = 2t`, so the image is `{m : m mod 2 ∈ C}`. The code `C`
   is self-orthogonal because `m·m'` is even. It is self-dual because `adj G · G = 1`: if `d·m`
   is even for every `m` in the image, then `Vd = 2·adj(G)·w` and `m(adj(G)·w) = d`. It has no
   word of weight 2, since `m·m = 2·yᵀGy ≡ 0 (mod 4)`. Rank–nullity together with
   `rank Cᵀ = rank C` gives `dim C = 4`.
3. *Code classification without enumeration.* Weight 2 words are excluded, so `C` separates any two
   coordinates. Three pigeonhole steps give `a, b, c ∈ C`. If `j ↦ (a_j, b_j, c_j)` were not
   injective, a fourth separating word `e` would make `1, a, b, c, e` linearly independent
   (`five_indep`), which contradicts `dim C = 4`.
4. *Explicit `E8`.* `e8Table` lists 8 vectors of `ℤ⁸` whose parities are affine functions on
   `(ZMod 2)³` (`e8Table_parity`) and whose Gram matrix under `x·y/2` is `E8` (`e8Table_gram`).
   Both facts are checked by `decide`. Transporting these vectors along the bijection and lifting
   them gives the columns of `P`.

### What remains for `LHoldsAt 8`

`LHoldsAt_eight_of_even` (Round 10) reduces `LHoldsAt 8` to `AllCharProjEven` at minimal
counterexamples of charge 8. Uniqueness of `E8` is one ingredient of K12's argument for this.
Two further steps would be needed, and neither was done this round:
* **Basis-change invariance of the Statement L data.** Transport `LiftedAction`, `FixedData` and
  `TypeZero` along `P`, so that one may assume `G = E8`. This is routine but long, because the
  phases `t_a`, the bases `U_a` and the bits `b_a` must all be conjugated.
* **The `E8` case itself.** One needs `AllCharProjEven` (or directly `8r ≤ 5c` with `c = 8`, i.e.
  `r ≤ 5`) for lifted actions on `E8`, for example by a finite argument on elementary abelian
  2-subgroups of `O(E8)` acting on `E8/2E8`.

### Targets (1) and (3)

* **(1) (B) at a minimal counterexample.** Not achieved. The suggested count of type-zero bits of
  the elements with `χ(a) = −1` against the single bit lost by passing to the even sublattice of
  `e_χ D` was not turned into an inequality. `typeZero_quantity_mod_four` controls each element
  separately. The suggested injection would need a statement about the whole character group
  that ties the bits of the elements with `χ(a) = −1` to dimensions of `B`. No such statement was
  found or formalized this round.
* **(3) CutTransport (A).** Not attempted this round.

### Flags on the markdown / prompt

* The prompt's intermediate target "`2E8* ⊆ L`" is presumably meant as "`L` contains a frame
  `√2·ℤ⁸`", i.e. `2L* ⊆ F ⊆ L` for a sublattice `F ≅ √2ℤ⁸`. Read literally, `2E8* = 2E8` is
  contained in every lattice isometric to `E8`, which is trivial. What was proved is the frame
  version (`exists_frame_matrix`), and from it the full identification with `E8`.

## Round 13: transport of L-data, and Statement L for `E8` proved unconditionally

All Round 13 files are new (`B905L_R13_*.lean`) and listed in `lakefile.toml`. Their full
source is in `B905L_R13_SOURCE.md`. `B905L.lean` and all existing statements and definitions are
unchanged.

### (1) Transport along an integral equivalence (`B905L_R13_Transport.lean`)

* `IntEquiv G G'`: integral `P`, `Q` with `PQ = QP = 1` and `Pᵀ G P = G'`. `intEquivOfDet`
  builds one from `det P = ±1`.
* `transAction E L`: `S'_a = Q S_a P` (`= P⁻¹ S_a P`). The phases are transported as
  `t'_a = (φ_a(P eᵢ) + 2^r (g(eᵢ) + g(S'_a eᵢ)))ᵢ`. Here `g` is the upper-triangular quadratic
  correction of `A = C' − Pᵀ C P`, and the key identity is `Dmat_conjS`.
* `transFixed E F`: `U'_a = Q U_a` (`= P⁻¹ U_a`), with the same `d_a` and the same bits. The
  Gram matrices of the fixed lattices agree (`transFixed_gram`).
* `transFixed_typeZero_iff`: type zero is preserved. The group rank `r` is unchanged because
  the index type is the same.
* `LHoldsFor_transport`, and `LHoldsAt_eight_iff_E8 : LHoldsAt 8 ↔ ∀ r ≤ 16, LHoldsFor E8 r`.

### (2) Statement L for `E8`, unconditionally

**Route.** None of (a)/(b) as stated. The proof uses a weight-one trace and a classification of
involutions:

1. **Trace** (`B905L_R13_Trace.lean`). For a finite set `R`,
   `trc L R a = tr S_a + ∑_{x∈R, S_a x = x} (−1)^{φ_a(x)/2^r}`. On fixed vectors the phase is
   `0` or `2^r` (`phase_fixed_cases`). `sum_trc_nonneg` shows `∑_a trc L R a ≥ 0`: the Cartan
   part gives `∑_a tr S_a ≥ 0`, and for each `x` the stabilizer sum of a `±1` character is
   `≥ 0`. `trc_transport` shows the trace is invariant under (1).
2. **Roots of `E8`** (`B905L_R13_Roots.lean`). `rootE8` is the explicit list of 240 roots.
   `mem_rootE8` proves the list is complete, using frame coordinates (`m·m = 4`) and a finite
   check.
3. **Classification** (`B905L_R13_Refl.lean`, `B905L_R13_Classify.lean`). Every involutive
   isometry of `E8` is integrally conjugate to `± s_C`, where `C` is one of six configurations
   of orthogonal roots, `[]`, `[α₀]`, …, `[α₀,α₁,α₂,α₃]` and `[α₀,α₁,α₂,α₃']`
   (`classify_invol`).
   * WLOG the `(−1)`-eigenlattice has rank `≤ 4` (`negRankLe_or`).
   * This eigenlattice is 2-elementary, so its determinant is `≤ 2^rank`. Minkowski
     (`exists_root_of_vol`, `vol_all`) then gives a root in it (`exists_neg_root`).
   * Peel this root off with its reflection and move it to a standard root by a word of at most
     two reflections in roots orthogonal to those already found. The four word tables
     (240/126/60/26 entries) are checked by `decide +kernel`.
   * At four roots, a fifth one is impossible.
4. **Models** (`B905L_R13_RepTheory.lean`, `B905L_R13_Models.lean`). For each of the 12 models
   we give:
   * an explicit basis `U` of the fixed lattice and a left inverse `R`, with
     `U R (1+S) = 1+S`;
   * `A = 2H⁻¹`;
   * the `R`-coordinates of the fixed roots.

   `typeZero_model` converts the type-zero condition from the arbitrary basis `F.U a` to `U`.
   The two bases differ by a unimodular matrix, and the bits `β` of the phase on `U` are
   characteristic for `A` (`charVec_of_phase`), so `bᵀA'b ≡ βᵀAβ (mod 8)`. The finite check
   `checkRep` runs over all `β ∈ {0,1}^d` that are characteristic, have type zero, and are
   nontrivial (`β ≠ 0` when `S = 1`; faithfulness). For each such `β` it verifies
   `tr S + ∑_{fixed roots} (−1)^{y·β} ≤ −4`. All 12 checks pass (`model_*_valid`, about 90 s
   in total).
5. **Assembly** (`B905L_R13_E8L.lean`).
   * `trc_le_of_typeZero`: every nonzero type-zero element has `trc ≤ −4`.
   * Averaging: `0 ≤ 248 − 4(2^r − 1)`, so `r ≤ 5` (`rank_le_five_E8`, for every `r`).
   * Hence `LHoldsFor_E8`, **`LHoldsAt_eight`**, **`LHoldsOnBlocks8_one`**, and
     `rank_le_five_of_gramData8` (any rank-8 `GramData`, any `r`).

   `#print axioms` gives `[propext, Classical.choice, Quot.sound]` for all of them. There is no
   `sorry`, `native_decide`, `axiom`, `opaque` or `implemented_by`.

The Round 10/11 statement that "`t = 1` is not proved unconditionally" is superseded:
`LHoldsAt 8` and `LHoldsOnBlocks8 1` are now proved outright. Hypothesis (B) is no longer
needed at `c = 8`.

Remark (checked numerically during development, not formalized): at every model, the
type-zero `β` give trace exactly `−8`. Characteristic `β` without type zero give `24`, and the
identity gives `248`. These are the traces of the involutions of the Lie algebra `e₈`.

### (3) `LHoldsOnBlocks8 t` for `t ≥ 2`: not proved

What was examined:
* The trace argument does not extend to blocks. For `E8^t`, `trc(0) = 248t`, but a nonzero
  type-zero element can have positive trace: two blocks of trace `24` each satisfy the global
  mod-8 condition. Averaging therefore only bounds `r` logarithmically in `t`.
* The per-block kernel bound ("rank `≤ 9`") cannot come from traces or characters alone.
  Write `n_B` for the number of nonzero elements with trace `24`. With the dichotomy
  `trc ∈ {−8, 24}`, the integrality conditions of the trace character and of the 256-dimensional
  character `trc + 8` are both equivalent to `2^{r−5} ∣ 8 + n_B`. This is satisfiable for every
  `r` (take `n_B = 2^r − 8`).
  * A proof of `r ≤ 9` needs the commutator constraints on lifts of commuting Weyl elements.
    These come from the `Fbit` cocycle: for example, the 2⁸ diagonal sign changes in frame
    coordinates together with the 4-dimensional fixed space on `Λ/2Λ` would allow `r = 12`
    without them.
  * The classification machinery of this round (`classify_invol`, models, `checkRep`) handles
    one element at a time. Extending it to pairs of commuting involutions up to conjugacy is the
    natural next step, but it was not attempted.
* The orbit decomposition step (nonsingleton orbits contribute `≡ 0 (mod 8)`, using
  `typeZero_quantity_mod_four`) and the factor-preserving induction also remain unformalized.
  The factor-preserving induction does not go through naively: the image of `A` on one block
  need not be type zero.

### Verification of this round

As before, only Lean `4.28.0` with the pinned Mathlib commit was available. All eight new files
compile there with no errors. The protected part of `B905L.lean` was again repaired only in a
private copy, with the proof-level edits listed in Round 10. Your `B905L.lean` is untouched.

Names that may need port edits on Lean 4.35:
* `List.mem_ofFn'`, `List.getElem?_ofFn`, `List.getD_eq_getElem?_getD`, `List.getD_eq_getElem`;
* `List.card_toFinset`, `List.dedup_sublist`, `List.Sublist.eq_of_length`, `List.sum_toFinset`;
* `List.pairwise_iff_getElem`, `List.ofFn_injective`, `List.ofFn_succ`;
* `pow_le_pow_right₀`, `LinearMap.finrank_le_finrank_of_injective`, `Fin.sum_univ_eight`.

The kernel checks (`decide +kernel`) reduce plain `List`/`ℤ`/`ℕ` computations, plus a few
`8 × 8` matrix identities.

## Round 14: block lattices `E8^t` — block-preserving reductions, and `t = 2` reduced to two lemmas

New files (all listed in `lakefile.toml`; full source in `B905L_R14_SOURCE.md`):
`B905L_R14_Local.lean`, `B905L_R14_Product.lean`, `B905L_R14_Swap.lean`, `B905L_R14_Additive.lean`.
No existing statement or definition was changed, and `B905L.lean` is not touched.
`#print axioms` for every theorem below shows only `propext`, `Classical.choice`, `Quot.sound`.

### New definitions
* `blockOf M κ`, `embV κ y`: restriction of a matrix to a coordinate block `κ : Fin k → Fin c`,
  and extension of a vector by zero.
* `LocalTypeZero L a κ`: the block projection of `a` to the coordinate block `κ` is anomaly-free.
  That is, the congruence of Statement L holds for the restricted matrix `blockOf (S_a) κ` with
  the Gram block `blockOf G κ`, using the phases of `L` restricted to vectors supported on `κ`.
* `IsSwap2 S` (for `c = 16`): `S` maps block 1 onto block 2 and block 2 onto block 1.
* `E8RankBound`: every lifted action on a rank-8 `GramData` has `r ≤ 9`. This is a hypothesis
  that is **not proved**; mathematically it is the statement that an elementary abelian
  2-subgroup of `E8(ℂ)` has rank at most 9.

### Proved theorems
* `rank_le_of_locallyTypeZero` / `LHoldsOnBlocks8_of_locallyTypeZero`. Suppose the Gram matrix
  is block-diagonal with `t` rank-8 blocks, every `S_a` preserves each block, and every block
  projection of every `a` is anomaly-free. Then `r ≤ 5t`, i.e. `8r ≤ 5c`. No global type-zero
  hypothesis is needed. The proof is by induction on `t`: peel off the last block, use
  `LHoldsAt_eight` on the projection, and restrict to the kernel of the projection.
* `rank_le_of_locallyTypeZero_butLast`. Same conclusion `r ≤ 5(t+1)` if the action is
  globally type zero (the hypothesis of Statement L) and locally type zero on every block except
  the last.
* `LHoldsOnBlocks8_two_of_firstBlock`. The case `t = 2`, block-preserving, assuming one block
  projection is anomaly-free.
* `typeZero_iff_blocks` (additivity of the anomaly). For a block-diagonal Gram matrix
  `G = G_U ⊕ G_R` and a block-diagonal `S_a`, assemble a fixed-lattice basis from per-block
  bases. Then `TypeZero` holds iff the **sum** of the two local quantities
  `(n − d_U + 2 b_Uᵀ H_U⁻¹ b_U) + (m − d_R + 2 b_Rᵀ H_R⁻¹ b_R)` lies in `8ℤ`. Supporting lemmas:
  * `basis_congr_of_typeZero` (converse of `typeZero_of_basis`): type zero gives the
    congruence for *any* saturated fixed basis;
  * `phase_of_bits`;
  * `blockMat_fixed_basis`;
  * `shiftNorm_blockMat`.
* `block_dichotomy` (`t = 2`). Every isometry of a block lattice with two rank-8 blocks either
  preserves both blocks or swaps them.
* `rank_le_of_swap`. If some `S_g` swaps the two blocks, then `r ≤ r₁ + 1` for some lifted action
  of rank `r₁` on a rank-8 `GramData`. No type-zero hypothesis is needed. The proof restricts to
  the index-2 subspace of block-preserving elements. Its projection to block 1 is faithful,
  because an element trivial on block 1 is also trivial on block 2 after conjugating by `g`
  (`trivial_of_swap`).
* `rank_le_ten_of_swap`: assuming `E8RankBound`, the swap case gives `r ≤ 10 = 5 · 2`.
* `LHoldsOnBlocks8_two_of_rankBound`. `E8RankBound`, together with the block-preserving `t = 2`
  case of L, implies `R9.LHoldsOnBlocks8 2`.

### What remains open for `t = 2`
1. `E8RankBound`, the 2-rank bound for a single `E8` block.
2. The block-preserving `t = 2` case when **neither** block projection is anomaly-free.
   By `typeZero_iff_blocks`, global type zero forces the two local quantities to be
   congruent to each other's negatives mod 8. So "exactly one block anomaly-free" is impossible
   for type-zero elements. The remaining case has both blocks anomalous for some `a`.

### Mathematical findings (exploration only, not formally verified)
* **Swap case.** The `t = 2` swap case appears *equivalent* to `E8RankBound`. Given an action of
  rank `r₁` on one `E8`, the diagonal action on `E8 ⊕ E8` together with the swap is type zero,
  so `L` for `E8²` would force `r₁ + 1 ≤ 10`. The swap case therefore cannot be done without the
  rank-9 bound.
* **Block-preserving case.** The general block-preserving `t = 2` case seems to reduce to a
  "self-paired" lemma: if `X` is the subspace acting trivially on block 2 and `N` is the
  subspace with anomalous projections, then `dim X + dim N ≤ 10`. This was not formalized.
* **Character methods are insufficient.** Character and trace methods cannot prove the rank
  bounds on their own. Fake configurations satisfy all the integrality tests for the
  characters of degree 248, 3875 and 30380. Examples: rank 10 with `n_A = 248` elements of the
  first trace class, and rank 11. Commutator information (the `Fbit` cocycle) is essential.
* **Under global type zero.** By additivity, "all blocks but one locally type zero" implies "all
  blocks locally type zero". So `rank_le_of_locallyTypeZero_butLast` is equivalent in strength
  to `rank_le_of_locallyTypeZero` restricted to globally type-zero actions.

### Verification of this round
As before, only Lean `4.28.0` with the pinned Mathlib commit was available. All four files
compile there with no errors and no `sorry`. The protected part of `B905L.lean` was compiled
only in a private copy with the proof-level edits listed in Round 10. Your `B905L.lean` is
untouched.

Names that may need port edits on Lean 4.35:
* `Fin.val_castSucc`, `Fin.exists_fin_two`;
* `finrank_span_singleton`, `Submodule.exists_isCompl`;
* `Submodule.finrank_add_eq_of_isCompl`, `Submodule.finrank_add_le_finrank_add_finrank`.

## Round 15: `E8RankBound` up to image rank 4, and the general-`t` assembly

New files (all listed in `lakefile.toml`; full source in `B905L_R15_SOURCE.md`):
`B905L_R15_LinAlg.lean`, `B905L_R15_Toral.lean`, `B905L_R15_E8Small.lean`, `B905L_R15_Quad.lean`,
`B905L_R15_E8Sixteen.lean` (target 1), and `B905L_R15_Perm.lean`, `B905L_R15_Orbit.lean`,
`B905L_R15_Moved.lean`, `B905L_R15_Assembly.lean` (target 3).
No existing statement or definition was changed, and `B905L.lean` is not touched. No `axiom`,
`admit`, `opaque`, `implemented_by` or `native_decide`; the two finite checks use `decide`.
`#print axioms` for every theorem below shows only `propext`, `Classical.choice`, `Quot.sound`.

### Target 1: the single-block bound `E8RankBound` (partial)
Write `r = k + b` with `k` the rank of the toral kernel `{a | S_a = 1}` and `2^b = |image of S|`.

* `toral_commutes`, `toralVec_fixed`. The cocycle equations for a toral `a` and any `g` give
  `t_a S_g = t_a`. Writing `t_a = 2^r v_a`, the vector `v_a mod 2` is **fixed (acting on rows)
  by every `S_g` mod 2**. This is the criterion you suggested ("`t_v` commutes with the lift of
  `S` iff `v` is fixed mod 2"), in the row/dual-lattice convention.
* `toral_card_le_rowFix`, `two_pow_le_rowFix_mul_image`. Let `rowFix L` be the common row-fixed
  subspace of all `S_g mod 2`. The map `a ↦ v_a` is injective on the toral kernel, so
  `2^r ≤ |rowFix L| · |image|`, i.e. `k ≤ dim rowFix L`.
* `E8_isometry_eq_pm_one`, `gram8_isometry_eq_pm_one`. An isometry of a rank-8 even unimodular
  lattice that is `≡ 1 mod 2` is `±1` (through the uniqueness of `E8` from Round 12). Hence the
  image mod 2 has at least `|image|/2` elements.
* `finrank_rowFix_inf_add_two_le`. Two distinct nontrivial isometries mod 2 have common fixed
  space of codimension `≥ 2`.
* `rank_le_nine_of_image_card_le_eight`: `r ≤ 9` when `|image| ≤ 8` (`b ≤ 3`).
* `card_le_four_of_codim_two` (pure linear algebra over `F₂`). Let `Q` be a quadratic form on
  `F₂ⁿ` with nondegenerate polar form. A set of involutive `Q`-isometries that all fix a
  subspace of codimension 2 pointwise has at most 4 elements. Each such isometry is determined
  by a `2 × 2` matrix, and the invariance conditions leave at most 4 matrices
  (`card_quadConstraint_le_four`, checked by `decide`). The quadratic form is essential here:
  for the bilinear form alone the bound is false (8 elements are possible).
* `Qmod`, `Qmod_add`, `Qmod_vecMul`. The dual form `A = adj G = G⁻¹` of an even unimodular `G` is
  even (`adj_even_diag`). So `Q(u) = (ũ A ũᵀ)/2 mod 2` is well defined on row vectors mod 2. Its
  polar form is `A mod 2`, and every isometry preserves it.
* **`rank_le_nine_of_image_card_le_sixteen`: `r ≤ 9` when `|image| ≤ 16` (`b ≤ 4`).** No
  type-zero hypothesis.
* `E8RankBound_of_large_image`. `E8RankBound` holds as soon as `r ≤ 9` is known for actions whose
  image has **more than 16** elements (`b ≥ 5`).

**What remains for `E8RankBound`:** images of rank `b ≥ 5`. The mod-2 counting
`k ≤ dim rowFix` cannot by itself give `k ≤ 9 − b` there (an informal remark, not
formalized). Example: take four mutually orthogonal roots whose sum lies in `2L` (such quadruples
exist in `E8`), and the group generated by their reflections and `−1`. Its image has `b = 5`,
and its common fixed space mod 2 has dimension 5, so the counting gives only `r ≤ 10`. In such
cases the lift (`Fbit`) data must also exclude toral characters. This is the "pairing" in your
plan, and it is not formalized. A finite kernel-checked table of commuting involution models
was not attempted: the relevant subgroups of `W(E8)` are too large to enumerate by `decide`.

### Target 3: the general-`t` assembly (done, modulo `E8RankBound` and the block-preserving case)
* Transport: `permGram`, `exists_perm_transport` (coordinate permutations, type zero preserved),
  `exists_cast` (`c = c'`), `blockPermFin` (block permutations), `exists_prefix_perm` (move any
  set of blocks to the front).
* Orbits: `sig hG L a` is the block permutation of `S_a` (`exists_mapsBlock`, which uses
  `isometry_permutes_blocks`), a homomorphism to commuting involutions. Also `orbF`, `repF`,
  `presF`, `sum_orbits` (orbit sizes sum to `t`) and **`card_le_pres_mul_orbits`**:
  `2^r ≤ |block-preserving subgroup| · ∏ |orbit|`.
* `triv_transfer` (the conjugation argument, for general `t`). An element acting trivially on
  block `i` acts trivially on every block `g` maps `i` to. So `eq_zero_of_triv_on`: an element
  trivial on one block of each orbit is zero.
* `rank_le_nine_mul_of_pres` (assuming `E8RankBound`): a block-preserving action on `t` blocks
  has `r ≤ 9t`.
* `finrank_presMod_le` (assuming `E8RankBound`): the block-preserving subgroup has rank
  `≤ 9 · #orbits`, since it acts faithfully on the orbit representatives.
* **`rank_le_five_mul_of_moved`** (assuming `E8RankBound`, no type-zero hypothesis). If every
  block is moved by some element, then `r ≤ 5t`. This follows from
  `2^r ≤ 2^{9·#orbits} ∏|orbit| ≤ ∏ 2^{5|orbit|}`, using `2^9 x ≤ 2^{5x}` for `x ≥ 2`. It
  contains the Round 14 swap case.
* **`LHoldsOnBlocks8_of_rankBound`**. `E8RankBound`, together with `BlockPresL f` for all
  `f ≤ t`, implies `R9.LHoldsOnBlocks8 t`. Here `BlockPresL f` is the block-preserving,
  type-zero case of L on `f` blocks, in the form `r ≤ 5f`. The proof splits the blocks into
  moved blocks and blocks fixed by every element.
  * The subgroup acting trivially on the moved blocks acts block-preservingly and with type
    zero on the fixed blocks (`blockR_typeZero`), so it has rank `≤ 5(t − m)`.
  * A complement acts faithfully on the `m` moved blocks and still moves each of them, so it
    has rank `≤ 5m`.

  This generalizes `LHoldsOnBlocks8_two_of_rankBound` from Round 14 to every `t`.

So, for every `t`, Statement L on rank-8 block lattices now reduces to two statements:
1. `E8RankBound` for images of rank `b ≥ 5`;
2. the block-preserving case `BlockPresL f`. It is already proved (Round 14) when every
   local block projection is anomaly-free.

### Target 2: block-preserving `t = 2`, both projections anomalous (not proved)
The following reduction was found but **not formalized**. For an `E8` action `L₁` with
anomaly function `ε(x)` (type zero or not), let
`Rad = {z | TZ(x + z) ↔ TZ(x) for all x}`. Suppose every `E8` action satisfies the
"self-pairing" bound `r + dim Rad ≤ 10`. Then `BlockPresL 2` follows. Sketch:
* global type zero and additivity (`typeZero_iff_blocks`) make the two local anomaly functions
  equal on the group;
* hence the kernel `K₂` of the projection to block 2 projects into `Rad(ε₁)`, which gives
  `r − k₁ + k₂ ≤ 10`;
* the symmetric inequality with blocks swapped then gives `r ≤ 10`.

The self-pairing bound is again a statement about `E8(ℂ)`. It is not implied by the trace
bound of Round 13. Like `E8RankBound`, it seems to need the commutator data.

### Flags on the markdown statement
No new issues found this round.

### Verification of this round
As before, only Lean `4.28.0` with the pinned Mathlib commit was available. All nine files
compile there with no errors and no `sorry`. The protected part of `B905L.lean` was compiled
only in a private copy with the proof-level edits listed in Round 10. Your `B905L.lean` is
untouched.

Names that may need port edits on Lean 4.35:
* `Submodule.exists_dual_map_eq_bot_of_notMem`, `LinearMap.pi_apply_eq_sum_univ`;
* `Module.finBasisOfFinrankEq`, `Fintype.linearIndependent_iff`;
* `Submodule.exists_isCompl`, `Submodule.finrank_add_eq_of_isCompl`;
* `Finset.card_le_mul_card_image`, `Finset.prod_pow_eq_pow_sum`, `Nat.pow_le_pow_iff_right`;
* `Matrix.adjugate_transpose`, `Matrix.mulVec_single_one`;
* `ZMod.intCast_eq_intCast_iff_dvd_sub`, `ZMod.natCast_zmod_val`;
* the `induction x, hx using Nat.le_induction` syntax.

## Round 16: the toral mechanism, four orthogonal reflections, and exact traces on `E8`

New files (all in `lakefile.toml`; full source in `B905L_R16_SOURCE.md`):
`B905L_R16_FourRoots.lean`, `B905L_R16_Extend.lean`, `B905L_R16_TraceExact.lean`.
Neither target of this round was closed: **`E8RankBound` for `b ≥ 5` and `BlockPresL` are still
open.** The proved results below change what the remaining statements actually say.

### Proved results
* `R16.no_four_orthogonal_reflections` (`B905L_R16_FourRoots`). Take any lifted action on any
  `GramData c`. Then four mutually orthogonal roots `α₀..α₃` with `α₀+α₁+α₂+α₃ ∈ 2L` can never all
  be reflections `S_{a_i}` of that action. No type-zero hypothesis is needed. The proof uses the
  phase cocycle: `phase_comm`, `phase_neg`, `phase_zsmul`, and the bilinear form of a reflection,
  `bil_refl`. So the obstruction example from Round 15 is already non-realizable at the level of
  the reflections, before `−1` is added.
* `R16.exists_full_toral` (`B905L_R16_Extend`). For every lifted action `L` there is another
  lifted action `L'` with the same image `Set.range L'.S = Set.range L.S` and
  `2^{r'} = |rowFix L| · |image|`. The construction `extendAction` takes a row-fixed vector
  `v mod 2` that is not yet toral and adds it as a new toral generator. The cocycle equations
  still hold for **every** such `v`.
* `R16.E8RankBound_iff`: `E8RankBound ↔` for every lifted action on every rank-8 `GramData`,
  `|rowFix L| · |image| ≤ 2^9`, i.e. `b + dim rowFix ≤ 9`.
  `R16.E8RankBound_of_large_image_fix` is the same statement restricted to the open case
  `|image| > 16`.
* `R16.trc_eq_E8` (`B905L_R16_TraceExact`). This is an exact form of the Round 13 trace bound on
  `E8`. For `a ≠ 0`, `trc(a) = −8` if `a` has type zero, and `trc(a) = 24` otherwise. The proof
  goes through `classify_invol`, transport, and twelve `decide` checks on the involution models
  (`model_*_ex`).

`#print axioms` for all five theorems gives `[propext, Classical.choice, Quot.sound]`.

### Flag: the suggested toral mechanism does not hold as stated
The Round 16 prompt says a toral element `t_v` commutes with the lifts of all `S_a` "only when the
phase cocycle allows it". `exists_full_toral` shows the opposite. Whenever `v mod 2` is fixed by
every `S_a`, `t_v` can be added as a toral element that commutes with every lift. So there is no
extra phase condition, and "each image direction beyond 4 removes a toral dimension" cannot come
from a commuting condition on toral elements. By `E8RankBound_iff`, the real content of
`E8RankBound` is a **realizability** statement. An elementary abelian `B ≤ W(E8)` with
`b + dim (fixed space of B mod 2) ≥ 10` must not lift to an abelian-mod-toral group with a
consistent phase cocycle. `no_four_orthogonal_reflections` is the first theorem of this kind.

### Computational findings (exploratory Python only, NOT verified in Lean)
* `W(E8)` has 199951 involutions. Among random commuting pairs of involutions, about 9% are
  already non-realizable.
* A greedy search for maximal realizable `B` found `(b, dim fix) ∈ {(5,3), (5,4), (6,2)}`, with
  the maximum of `b + dim fix` equal to 9, and the same when `−1` is included. This is consistent
  with `E8RankBound`, but it is not a proof.
* If `−1` is in the image, then `2 t_b = t_0 (1 − S_b)`. Realizability then becomes a linear
  system over `F₂`: lifting `B/⟨−1⟩` into the Tits group `2^8 · W(E8)`. A full conjugacy
  classification of the rank `≥ 5` subgroups, with a `decide` check of each one, looked too large
  to finish this round. It remains the most direct route.

### Target 2 (self-pairing / `BlockPresL`): what the exact traces give (informal)
* With `trc_eq_E8` and integrality of the twisted characters, `trc = −8 + 32q + 256δ`. A short
  computation then gives: `Rad ≠ 0 ⇒ r ≤ 8`, and positivity alone gives `dim Rad ≥ 4 ⇒ r = dim Rad ≤ 5`.
  The only case left over is `(r, dim Rad) = (8, 3)`, where a fake quadratic function `q̄ ≡ 1` on
  `F₂^5` passes every character constraint. The case `dim Rad = 0` needs `E8RankBound`.
  None of this is formalized.
* The self-pairing bound is **equivalent** to `BlockPresL 2`, by doubling: `A × Rad` acting by
  `(a, z) ↦ (a + z, a)` on `E8²` has type zero. So it only gives `f = 2`. `BlockPresL f` needs a
  multi-block version, and that version follows from L on `2m` blocks, so no induction closes on
  this route. Two-block characters give `r ≤ 8 + min(k₁, k₂)`, with one exceptional case
  `r = 11`, `k₁ = k₂ = 3`.

### Flags on the markdown statement
No new issues with `COMBINATORIAL_CORE.md`. The only flag this round is the one on the suggested
toral mechanism above.

### Verification of this round
Only Lean `4.28.0` with the pinned Mathlib was available. The three new files compile there with no
errors and no `sorry`/`admit`/`axiom`/`opaque`/`implemented_by`/`native_decide`.
`B905L_R16_TraceExact` takes about 65 s because of the `decide` checks. Your `B905L.lean` is
untouched.

Names that may need port edits on Lean 4.35: `ZMod.lift`, `ZMod.lift_coe`, `Fin.snoc`/`Fin.init`
lemmas (`Fin.snoc_init_self`, `Fin.init_snoc`), `dotProduct_single`, `Int.eq_nat_or_neg`,
`Nat.card_le_card_of_surjective`, `Nat.card_pos_iff`, `Nat.pow_le_pow_iff_right`,
`ZMod.natCast_eq_zero_iff`.

## Round 17: frame reduction of the `E8RankBound` image condition

New files (both in `lakefile.toml`; full source in `B905L_R17_SOURCE.md`):
`B905L_R17_Table.lean`, `B905L_R17_Frame.lean`. Python exploration scripts are in `scripts/R17/`
(not part of the Lean development).

**Result: the image condition is not proved this round.** `E8RankBound` is still open. What is new
and proved is a reduction: it is enough to check frame-monomial lifted actions on `E8`.

### Proved (namespace `B905.LatticeL.R17`)
* `IsFrameMonomial S`: `S` maps each frame vector `fr i` to some `±fr j`. Here `fr j` are the 8
  vectors `2e_j` of `D8 ⊂ E8`, written in the `E8` root basis as the columns of `dcL`.
* `norm4_class`: the norm-4 vectors of `E8` that are congruent to `v0 = 2e₁` mod `2E8` are exactly
  the 16 vectors `±fr j`. The proof uses the doubled `D8` coordinates `dc` (`dcᵀ dc = 4·E8`).
* `exists_frame_action (Γ : GramData 8) (L : LiftedAction Γ.G r)`: there is a lifted action
  `L'` on `E8` of the **same rank** `r` with every `L'.S a` frame-monomial. The proof:
  1. transport to `E8` (Round 12 uniqueness of `E8`, Round 13 transport);
  2. `B` acts on the 135 nonzero singular vectors of `E8/2E8` (`q(v) = (v,v)/2`). Since 135 is
     odd, the 2-group `B` fixes one of them (Mathlib's `IsPGroup.nonempty_fixed_point_of_prime_not_dvd_card`);
  3. for each singular class there is a word of at most two reflections taking `v0` into it
     (`rt_class`, checked by `decide +kernel` over all 256 vectors). Conjugating by that word
     gives an action that fixes the class of `v0`;
  4. an isometry fixing the class of `v0` permutes the 16 vectors of norm 4 in that class
     (`norm4_class`), so it is frame-monomial (`isFrameMonomial_of_fix`).
* `E8RankBound_iff_frame`: `E8RankBound ↔ ∀ r (L : LiftedAction E8Data.G r), (∀ a, IsFrameMonomial (L.S a)) → r ≤ 9`.
* `E8RankBound_iff_frame_image`: the same with the image form
  `|rowFix L| · |range L.S| ≤ 2^9` (combined with Round 16's `E8RankBound_iff`).

`#print axioms` for `E8RankBound_iff_frame_image`, `exists_frame_action` and `norm4_class`:
`[propext, Classical.choice, Quot.sound]`.

So the remaining problem is about elementary abelian subgroups of the monomial group
`2^7 : S8` (even sign changes and coordinate permutations of `D8`) that carry a lift.

### On the suggested counting route (flag)
The pure `F₂` counting route (steps i–iii of the prompt) **cannot prove the bound by itself**.
Eight mutually orthogonal roots give an elementary abelian group of 8 reflections in `O(E8)` with
`b = 8` and `f = dim fix(B mod 2) = 4`, so `b + f = 12`. This configuration passes every mod-2
constraint. It is ruled out only by the lift, through Round 16's `no_four_orthogonal_reflections`.
Any proof therefore has to use the phase cocycle, not just the image in `O⁺(8,2)`. (This example
is a hand computation. It is not formalized as a separate theorem.)

### Computational findings (Python, `scripts/R17/`; NOT verified in Lean)
* Further odd-orbit arguments (perfect matchings 105, `A1^8` frames 2025, pairings of pairs 3)
  place `B` inside a Sylow 2-subgroup of order `2^14` of the monomial group. Only the first step
  (singular classes, 135) is formalized.
* Enumeration of elementary abelian monomial subgroups up to partial conjugacy: 79 968 records.
  Those with `b + f ≥ 10`, by `(b, f)`: (6,4) 1472, (7,4) 70, (5,5) 2, (7,3) 2, (8,4) 1, total 1547.
  The lift test (solving the `Q/Z` cocycle equations as a linear system, mod `2^24`) found **all
  1547 non-liftable**. Each one already contains a non-liftable *pair* of elements. Liftable
  records with `b ≥ 5` reach `b + f = 9` only in the case (5,4). If correct, this means the bound
  holds and is attained.
* Whether a pair lifts is **not** determined by the obvious lattice invariants (ranks, determinants
  and discriminant forms of the eigenlattices, mod-2 data): records with the same invariants
  split both ways.
* The reduction "if `−1 ∈ B` then the lift condition is a linear system over `F₂`" does not cover
  the general case. `−1` cannot always be adjoined: in a sample, 190 of 1494 liftable pairs
  stop being liftable once `−1` is added.

### Possible next step
Turn the enumeration into Lean, following the prompt's fallback route. For each conjugacy
representative of rank ≥ 5 with `b + f ≥ 10` inside `2^7 : S8`, exhibit a non-liftable pair and
check it by `decide`. Each check would be a pair version of `no_four_orthogonal_reflections`,
stated as an explicit `ZMod (2^k)` linear-system obstruction. Doing this needs (a) a formal
conjugacy-completeness argument for the representatives, and (b) a uniform way to certify that a
pair does not lift. Neither is done.

### Flags on the markdown statement
No new issues with `COMBINATORIAL_CORE.md`.

### Verification of this round
Only Lean `4.28.0` with the pinned Mathlib was available. Both new files compile there with
`lake build` with no errors and no `sorry`/`admit`/`axiom`/`opaque`/`implemented_by`/`native_decide`.
`decide +kernel` is used for the finite tables. `B905L.lean` is untouched.
Names that may need port edits on Lean 4.35: `Int.eq_one_or_neg_one_of_mul_eq_one`,
`Fintype.bijective_iff_surjective_and_card`, `ZMod.intCast_eq_intCast_iff_dvd_sub`,
`ZMod.intCast_zmod_eq_zero_iff_dvd`, `IsPGroup.of_card`, `Matrix.vecMul_transpose`,
`Matrix.dotProduct_mulVec`. In `q2_red` and `norm_eq_two_Qint`, the trailing `all_goals …` /
`try ring` are no-ops on 4.28 (they produce linter warnings). They are there in case `simp`
leaves a residual goal on a newer Mathlib.

## Rounds 18–19: `E8RankBound` proved

**Result: `R14.E8RankBound` is now a theorem**, `B905.LatticeL.R19.e8RankBound` in
`B905L_R19_Main.lean`. `#print axioms` gives `[propext, Classical.choice, Quot.sound]`. Only
`decide +kernel` is used for the finite checks; there is no `native_decide`, `axiom`, `admit`,
`opaque` or `implemented_by`. `B905L.lean` is untouched and `lattice_core_L` is still open (see below).

The proof follows the route of the previous prompt: `E8RankBound_iff_frame`, a reduction to the
monomial group `2^7:S8`, and a kernel-checked certificate whose checker is proved sound.

### Files (all new, all in `lakefile.toml`)
Hand-written (full source in `B905L_R19_SOURCE.md`):
* `B905L_R18_Code`, `_Rep`, `_Fast`, `_Valid`, `_Enc`, `_EncData`, `_Par`, `_Conf`, `_Lam`. These cover:
  codes for signed permutations; the representation `RepC S c` of frame-monomial matrices
  (`S · dcL = dcL · mon c`); the encoding `e = m + 256 q` of a Sylow 2-subgroup `P2` of the
  monomial group (sign mask `m`, permutation index `q < 128`) with multiplication `mulE`;
  configurations `Conf r` (a lifted action on `E8` whose matrices have codes `codeOf (E a)`);
  transport by conjugation `Conf.conj`; and the **pair obstruction** `pair_obstruction`. That
  last one is the decidable lifting condition for a commuting pair: an integer vector `λ` that
  kills the coefficient matrix of the cocycle equations for `(a,a)`, `(b,b)`, `(a,b)` but has odd
  product with the bit vector.
* `B905L_R19_Sylow`: `exists_conf`. Every frame-monomial lifted action is conjugate, by a
  coordinate permutation, to a configuration with the same image size and the same number of
  row-fixed vectors mod 2. It uses Sylow's theorem in `S8`; `Qsub` has order `2^7` and index 315.
* `B905L_R19_Grp`, `B905L_R19_Span`, `B905L_R19_Bits`: the group law on encodings, spans of
  commuting involutions (`spanL`), and bit-mask utilities with their specifications.
* `B905L_R19_Check`: the certificate checker (`nodeChk`, `p1Chk`, witnesses, counting checks).
* `B905L_R19_Sound`: **soundness**. `bound_of_tabsOK : TabsOK T rec → ∀ C : Conf r, Bound C`,
  where `Bound C` is `|image| ≤ 16 ∨ |rowFix| · |image| ≤ 2^9`. It is combined with
  `e8RankBound_of_bound` (Round 15's `rank_le_nine_of_image_card_le_sixteen` and
  `two_pow_le_rowFix_mul_image`).
* `B905L_R19_Tab`, `B905L_R19_TFacts`, `B905L_R19_Fx`: the data representation, and the kernel
  checks for the table facts with their soundness lemmas. For `FX` this includes a bridge from
  `ZMod 2` matrices to 64-bit row masks (`vecMul_bm`).
* `B905L_R19_Main`: the assembly `tabsOK_TT`, then `bound_all`, then `e8RankBound`.
* `B905L_R19_Cor`: unconditional versions of the Round 14–15 results that assumed `E8RankBound`.

Generated by `scripts/R19/gen.py`, `reps.py`, `emit.py`, `emit2.py`, `emit3.py` from the search
data `scripts/R18/cert.pkl` (listed, not reproduced, in the source file):
* `B905L_R19_TData`, `B905L_R19_TNS`, `B905L_R19_TMat` contain the tables;
* `B905L_R19_Nd0`–`Nd103` hold the 3301 node records, each chunk checked by `decide +kernel`;
* `B905L_R19_TInv*`, `TComm*`, `TFib`, `TFX*`, `TMD*`, `TMQ*`, `TBad*` and `TRep*` check the table facts.

### The mathematical argument (as formalized)
1. (Round 17) It suffices to treat lifted actions on `E8` whose matrices are frame-monomial, i.e.
   lie in the monomial group of the `D8` frame `{±2e_j}`.
2. (`exists_conf`) The image is an elementary abelian 2-group. Its permutation part is a 2-group,
   so it lies in a conjugate of the Sylow subgroup `Qsub ≤ S8`. After conjugating, every matrix
   is `codeOf e` with `e < 32768`, an element of `P2 = 2^8 ⋊ Qsub` with an even number of signs.
3. (Certificate) Let `G = image` (a subgroup of `P2`) and `D` the sign changes. The search tree
   enumerates `G` up to conjugation in `P2`:
   * **phase 1** runs over the subgroups `K` of `D`;
   * **phase 2** extends a group `H` by non-diagonal elements, with `H ∩ D` kept fixed.

   Every node `H` (a list of generators) is closed in one of three ways:
   * **kind 0:** `H` contains a non-liftable pair;
   * **kind 1:** a counting bound shows that no `G ⊋ H` with the same diagonal part can violate
     the bound. It counts `|G| ≤ |H ∩ D| · #permutation parts`, and the candidates that keep at
     least `2^f` fixed vectors mod 2;
   * **kind 2:** every candidate `y` (commuting with `H`, not in `H`, not in a fibre of `H`, not
     paired badly with `H`) has a witness. The witness is a conjugator `p ∈ P2` mapping
     `⟨y, H⟩` onto a node of rank one higher (`wit_step`, a cardinality argument).
4. Non-liftable pairs: 8938 unordered pairs are used. They fall into 201 orbits under
   conjugation, and each orbit representative is certified by `pair_obstruction` (`TRep*`). Each
   pair is transported to its representative by an explicit conjugator (`TBad*`).
5. Totals: phase 1 has 704 nodes and 80011 witnesses; phase 2 has 3301 nodes (kinds 0/1/2:
   1058/1938/305) and 52072 witnesses.

The whole kernel check takes roughly 45 CPU-minutes (Lean 4.28, 8 cores, about 8 minutes wall
clock). The largest single file, `B905L_R19_Nd0`, takes about 60 s.

### What this gives for Statement L (unconditional now, `B905L_R19_Cor`)
* `rank_le_nine_E8`: every lifted action on a rank-8 `GramData` has `r ≤ 9`.
* `rank_le_ten_of_swap'`: two blocks, swap case, `r ≤ 10`.
* `rank_le_five_mul_of_moved'`: on `E8^t`, if every block is moved then `r ≤ 5t` (no type zero
  needed).
* `LHoldsOnBlocks8_of_blockPres`: Statement L on `E8^t` follows from `BlockPresL f` for `f ≤ t`.
  `LHoldsOnBlocks8_two_of_blockPres` is the `t = 2` form.

### What is still open
* `BlockPresL f` (block-preserving, type zero) for `f ≥ 2`. For `f = 2` it is equivalent to the
  self-pairing bound `r + dim Rad ≤ 10` on `E8` (Round 16 notes). With `E8RankBound` now proved,
  the case `Rad = 0` of that bound holds.
* The general Statement L (`lattice_core_L`). Lattices other than `E8^t` (for example `D16⁺`)
  are not covered by the block results, and the route theorems of Rounds 8–10 still need their
  open claims (`CutTransportTor`, `AllCharProjEven`, `RankFourBlockTransport`).

### Flags on the markdown statement
No new issues with `COMBINATORIAL_CORE.md`.

### Verification of this round
Only Lean `4.28.0` with the pinned Mathlib was available. Every new file builds there with
`lake build` with no errors and no `sorry`. `B905L.lean` is untouched. Possible port issues on
Lean 4.35:
* `Nat.testBit_two_pow_sub_one`, `Nat.testBit_eq_false_of_lt`, `Nat.ne_of_beq_eq_false`,
  `Nat.shiftRight_eq_div_pow`, `Finset.card_le_mul_card_image`, `List.toFinset_card_of_nodup`,
  `Nat.card_coe_set_eq`, `Set.ncard_coe_finset`, `IsPGroup.exists_le_sylow`;
* the kernel-reduction behaviour of `Nat.land`/`Nat.shiftRight` on large literals. These are
  used by every `decide +kernel` check, but they are core kernel features.

## Round 20: the self-pairing bound, and `BlockPresL 2` up to one configuration

`lattice_core_L` is **still open**. `B905L.lean` is untouched. Every declaration below has
`#print axioms` equal to `[propext, Classical.choice, Quot.sound]`, with no `sorry`, `axiom`,
`admit`, `opaque`, `implemented_by` or `native_decide`. All three files are new and listed in
`lakefile.toml`. Their full source is in `B905L_R20_SOURCE.md`.

### Files and results
* `B905L_R20_Twisted.lean` covers twisted trace averages for a lifted action `L` and an
  `S`-stable finite set `R` of vectors. Write `χ_l(a) = (−1)^{l·a}` (`chi`).
  * `sum_chi_trc_nonneg`: `0 ≤ Σ_a χ_l(a) · trc L R a`.
  * `two_pow_dvd_sum_chi_trc`: if `R` is stable then `2^r ∣ Σ_a χ_l(a) · trc L R a`. This uses
    Burnside's lemma for the action of `F₂^r` on `R` through `a ↦ S_a`, together with
    `stabSum_eq`.
* `B905L_R20_SelfPair.lean` works with rank-8 Gram data (so `≅ E8`). It uses the exact traces
  `trc ∈ {−8, 24}` of Round 16 (`trc_eq_E8`).
  * `IsAnomalyRadical F W` (definition): translating by any `w ∈ W` does not change type zero.
  * `SelfPairBound` (definition): `r + dim W ≤ 10` for every anomaly radical `W` of every lifted
    action on every rank-8 `GramData`.
  * `rank_le_eight_of_radical_E8`: if `W ≠ 0` then `r ≤ 8`. This is integrality of the twisted
    average at a character that is odd on some `w ∈ W`.
  * `rank_le_five_of_radical_E8`: if `dim W ≥ 4` then `r ≤ 5`. The twisted averages over the
    annihilator of `W` are `≥ −8` and divisible by `16`, so they are `≥ 0`. They also sum to `0`.
    Hence all of them vanish, there is no anomaly at all, and Round 13's `rank_le_five_E8`
    applies.
  * `selfPair_or_exceptional`: `r + dim W ≤ 10`, or `(r, dim W) = (8, 3)`. This also uses
    `R19.rank_le_nine_E8`.
  * `selfPairBound_of_no_exceptional`: if no rank-8 lifted action on a rank-8 Gram matrix has a
    3-dimensional anomaly radical, then `SelfPairBound` holds.
* `B905L_R20_BlockPres.lean` handles two `E8` blocks.
  * `trivR`/`trivU` are the subspaces of `F₂^r` acting trivially on one block.
  * `projR` is the restricted lifted action on one block, and `projR_faithful_of_compl` shows it
    is faithful on a complement.
  * `half_U`, `half_R`, `rank_le_ten_of_selfPair`.
  * **`blockPresL_two_of_selfPair : SelfPairBound → R15.BlockPresL 2`**.
  * `blockPresL_two_of_no_exceptional`.
  * **`LHoldsOnBlocks8_two_of_selfPair : SelfPairBound → R9.LHoldsOnBlocks8 2`**, i.e.
    Statement L on `E8 ⊥ E8` (combined with Round 19's `LHoldsOnBlocks8_of_blockPres`).
  * `LHoldsOnBlocks8_two_of_no_exceptional`.

So **Statement L for `G = E8 ⊥ E8` (`c = 16`) is reduced to excluding one configuration**: a
rank-8 lifted action on `E8` with a 3-dimensional anomaly radical.

### Why the character argument stops at `(8, 3)`
With `r = 8` and `dim W = 3`, the anomaly indicator descends to `F₂^5`. The two constraints
(twisted averages `≥ 0` and `≡ 0 mod 2^8`) then only require its Fourier coefficients to be
`≥ −1`, plus at least 7 anomalous classes. Fake data such as "every non-zero class is anomalous"
satisfies both. Adding the `3875`-dimensional character gives no further obstruction either. Any
exclusion of `(8, 3)` therefore needs finer information about the subgroup structure of `W(E8)`.

### Computational evidence (Python, `scripts/R20/`; **not** Lean-verified)
* Random searches over lifted elementary abelian subgroups of `W(E8)` covered about 1 100 maximal
  groups (`t5run.py`, six seeds) plus rank-8 hyperplanes. The largest value of `r + ρ` found was
  `10`, where `ρ` is the dimension of the maximal anomaly radical. Here `(8, 2)` and `(9, 0)` were
  common. No group with `r ≥ 7` had `ρ ≥ 3`.
* `t6.py` started from 2B-pure rank-3 subgroups `W` and extended them as far as possible while
  keeping `W` an anomaly radical. The largest extensions found had rank `6` (`< 8`).
* The toral configuration `(4, 3)` does exist, so `ρ = 3` itself is possible.
* If `(8, 3)` existed, gluing it with a trivial block would give a counterexample to L on
  `E8 ⊥ E8` with `r = 11 > 10`. Our searches found no such configuration.

### Markdown statement
Nothing new to flag this round.

### Verification note and port hints
Only Lean 4.28 / Mathlib `v4.28.0` was available for checking. The proofs avoid fragile
automation, but these Mathlib names are used and could be renamed in a newer release:
`MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group`, `Submodule.prodEquivOfIsCompl`,
`Submodule.coe_prodEquivOfIsCompl'`, `Submodule.exists_dual_map_eq_bot_of_notMem`,
`LinearMap.pi_apply_eq_sum_univ`, `Submodule.equivMapOfInjective`,
`Submodule.map_comap_eq_of_le`, `Fintype.card_multiplicative`.

### Still open
* Excluding `(8, 3)` on `E8`. Possible route: a kernel-checked certificate over the frame-monomial
  group in the style of Rounds 18–19, restricted to `r = 8`.
* `D16⁺` at `c = 16`.
* General Statement L (`lattice_core_L`).

## Local v4.35 verification of Rounds 18–20 (2026-10-20)

The consolidated E8RankBound certificate builds as modules on Lean v4.35.0-rc3: B905L_R19_Core,
B905L_R19_Cert1–Cert8, B905L_R19_Main and B905L_R19_Cor, followed by B905L_R20_Twisted,
B905L_R20_SelfPair and B905L_R20_BlockPres. The build runs sequentially, peaking at about 5.5 GB per
module and taking about 2–8 minutes per certificate file.

Port edits are proof-level only:
- the `AddCommGroup (ZMod 2)` instance line;
- `set_option maxRecDepth 100000` in the certificate files, for elaborating large list literals;
- `decide +kernel` (under the same option) instead of `rfl` for six `*_len` list-length checks;
- `revert; decide` for the `ZMod 2` dichotomy;
- `try` before `simp only` steps that no longer make progress.

No statement or definition changed.

These depend only on `propext`, `Classical.choice` and `Quot.sound`:
- `R19.e8RankBound`: every lifted action on a rank-8 even unimodular lattice has r ≤ 9;
- the unconditional corollaries `rank_le_nine_E8`, `rank_le_ten_of_swap'`,
  `rank_le_nine_mul_of_pres'`, `rank_le_five_mul_of_moved'`, `LHoldsOnBlocks8_of_blockPres` and
  `LHoldsOnBlocks8_two_of_blockPres`;
- the Round 20 results `rank_le_eight_of_radical_E8`, `rank_le_five_of_radical_E8`,
  `selfPair_or_exceptional`, `selfPairBound_of_no_exceptional`, `blockPresL_two_of_selfPair`,
  `LHoldsOnBlocks8_two_of_selfPair` and `LHoldsOnBlocks8_two_of_no_exceptional`.

`lattice_core_L` remains the only `sorry`.

## Rounds 21 and 23: the exceptional `(8, 3)` case reduced to `NoP53` (2026-10-20)

Aristotle (slim project without the certificate files; `E8RankBound` passed as a hypothesis)
returned two new sorry-free modules, both ported to Lean v4.35 / current Mathlib and checked
locally with axioms `[propext, Classical.choice, Quot.sound]`:

* `B905L_R21_Reduce`: positivity of the twisted averages gives `ε̂(l) ≥ −8` (`l ≠ 0`) and
  `ε̂(0) ≥ 56`; inversion over the annihilator of a 3-dimensional anomaly radical `W` shows that
  anomalous elements are closed under addition modulo `W` (`anomalous_add`).  Restricting to
  `W ⊕ ⟨a, b⟩` for two anomalous elements in distinct cosets yields `h83_of_noP53`:
  the `(8, 3)` configuration on `E8` is excluded once `NoP53` holds.
* `NoP53`: no rank-5 lifted action on `E8` has type-zero set exactly `{x | x 3 = x 4 = 0}`.
* `B905L_R23_ToralRadical`: `noP53_of_toralU` proves `NoP53` when the type-zero subgroup acts
  trivially on the lattice (the action is then toral and a Gauss-sum count of the `E8/2E8`
  quadratic form gives `16 ≠ −16`); consequently `h83_of_toral_radical`.

Open: `NoP53` when some type-zero element acts nontrivially (`S_u ≠ 1`).  Heuristic only (not a
proof): in the Griess classification of elementary abelian 2-subgroups of `E8(ℂ)`, non-toral
rank-5 subgroups are 2B-pure, and type zero matches the 2B class in the toral case, which would
make every element type zero.  `NoP53` then gives `LHoldsOnBlocks8 2` through Round 20.

K15 (codex, gpt-6-astra) supplied a paper proof of the remaining `NoP53` case
(`../K15_nop53_proof/NoP53_proof.md`, exact checks in `scripts/`): the root Lie algebra of `E8`
built from `E8Data.G`, a faithful representation of `A` with `tr ρ(a) = trc`, the averaging
identity `dim g^A = dim g^U = 24`, conjugation of a type-zero involution to the standard `z`,
`C(z) = Spin(16)/⟨c⟩`, and a pointwise stabilizer of order 16 for `g^U`, contradicting `|A| = 32`.
It has been sent to Aristotle for formalization; it is not a Lean result yet.

## Rounds 24–28: `NoP53` proved; Statement L holds on `E8 ⊥ E8` (2026-10-20)

Aristotle (task 1b32a954, files republished by task 172f6ca0 after a sync loss) proved `NoP53`
by a frame-based route rather than K15's Lie-algebra proof: the action is conjugated to
frame-monomial form, the root trace splits as an `so(16)` part plus a half-spin part, and two
cases (the frame involution `z` lies in the action, or adjoining it gives a rank-6 action) end in
the `code1_proj` and `quat_obstruction` finite obstructions.  `E8RankBound` is not needed.

Live chain: `B905L_R27_Frame` → `B905L_R27_Code` → `B905L_R25_Vrep`, `B905L_R26_Comb` →
`B905L_R26_NoP53` → `B905L_R22_NoP53` (`R22.noP53`).  `B905L_R28_E8E8` combines it with Rounds
20–21 and `R19.e8RankBound`:

* `R28.no_exceptional`: no rank-8 lifted action on a rank-8 even unimodular lattice has a
  3-dimensional anomaly radical;
* `R28.selfPairBound`: `r + dim W ≤ 10` for every anomaly radical;
* `R28.LHoldsOnBlocks8_two`: **Statement L holds on `E8 ⊥ E8`** (`8r ≤ 5·16`).

Local Lean v4.35 verification: all seven modules build; `#print axioms` for `R22.noP53`,
`R28.no_exceptional`, `R28.selfPairBound` and `R28.LHoldsOnBlocks8_two` lists only `propext`,
`Classical.choice`, `Quot.sound`; no `native_decide`, `axiom` or `implemented_by`.  Port edits
were proof-only: `fin_cases` on `ZMod 2` replaced by an explicit `u = 0 ∨ u = 1` case split,
`Int.dvd_iff_emod_eq_zero` before `decide`, explicit `Matrix.transpose`/`Matrix.of_apply`
unfolding for lambda-defined matrices, the current `Finset.noncommProd_mul_distrib` argument
form, and `try` on no-progress `simp only`.  `lattice_core_L` (general `c`) remains the only
`sorry`.

## Round 29: `BlockPresL f` for every `f` reduced to `AffH83` (2026-10-20)

Aristotle (task aad8c02b) strengthened the block induction to affine radicals.  An *affine
radical* of the anomaly bit `τ` (`abit`) is a pair `P ≤ B` with `τ(x + p) = τ(x) + τ(p)` for
`x ∈ B`, `p ∈ P`.

* `B905L_R29_Core`: `affBound_add` / `affBound_sum` — the bound `dim B + dim P ≤ c + 2 dim(B ⊓ K)`
  is subadditive over sums of translation-invariant bits.
* `B905L_R29_Induct`: `blockPresL_of_affPair8 : AffPair8 → ∀ f, BlockPresL f` (the anomaly bit
  is additive over blocks; `dim B + dim P ≤ 10f`, and type zero everywhere gives `2r ≤ 10f`).
* `B905L_R29_AffPair`: `AffPair8` reduces to `AffH83` (no rank-8 action on a rank-8 lattice has a
  3-dimensional affine radical with `B = ⊤`); the case `(7, 4)` is impossible (`no_aff74`, a
  Parseval contradiction `4608 ≠ 8192`); `blockPresL_all_of_affH83'` uses the verified
  `R19.e8RankBound` and `R28.selfPairBound`.

Local Lean v4.35 verification: the three modules build; `#print axioms` for
`blockPresL_all_of_affH83'`, `blockPresL_of_affPair8` and `affBound_add` lists only `propext`,
`Classical.choice`, `Quot.sound`.  Port edits: `R28.selfPairBound` in place of the slim
project's `selfPairBound_of_no_exceptional hE8 …`; the current Mathlib name
`Submodule.ker_projectionOnto`; and a plain `attribute [-instance]` line in place of a
`run_cmd`-guarded one that did not take effect.  Open: `AffH83` in the case where `τ` is a
nonzero linear functional on `P`; if it failed, an abstract bit of this shape would allow rank
21 on four `E8` blocks (`c = 32`).

## Round 30: `AffH83` proved; Statement L holds on `E8^t` for every `t` (2026-10-20)

Aristotle (task 6946b28b) proved `AffH83` (`B905L_R30_AffH83`, `R30.affH83_proof`) with the
ingredients of `B905L_R30_Pure`: `aff83_struct` (positivity, `∑ ε̂ = 0` and Parseval force the
anomaly bit off `P` to be a hyperplane indicator), `code16` (a doubly-even self-dual code of
length 16 has no repeated coordinates, stated for the multiplicities of a faithful 16-dim
representation with traces in `8ℤ`), `case2_contra` and `no_quad_off`.  After the frame
reduction the three cases (frame involution `z` in the action but not in the kernel, `z` in the
kernel, `z` not in the action) end in `no_quad_off`, `4096 ≠ 8704`, and
`(8 − s)² + s₀(s₀ − 1) = 8` having no integer solution.  K16 (codex, gpt-6-astra) independently
gave a paper proof via a type-zero period and a self-dual doubly-even code of length 16
(`../K16_affh83_proof`).

Combined with Rounds 19, 28 and 29 in the local module (`B905L_R30_AffH83`, appended theorems):

* `R30.blockPresL_all : ∀ f, BlockPresL f`;
* `R30.LHoldsOnBlocks8_all : ∀ t, LHoldsOnBlocks8 t` — **Statement L holds on every orthogonal sum
  of `t` rank-8 even unimodular lattices** (`8r ≤ 5·8t`, any lifted action, anomaly-free).

Local Lean v4.35 verification: both modules build; `#print axioms` for `affH83_proof`, `code16`,
`blockPresL_all` and `LHoldsOnBlocks8_all` lists only `propext`, `Classical.choice`, `Quot.sound`.
Port edits: `R28.no_exceptional` in place of the slim project's `h83_target hE8`, a plain
`attribute [-instance]` line in place of the `run_cmd` guard, and `try` on one no-progress
`simp only`.  `lattice_core_L` (general even unimodular lattices) remains the only `sorry`; the
docstring of `LHoldsOnBlocks8` in `B905L_R9` predates this round.

## Rounds 31–34: Statement L at every charge `c < 24` (2026-10-21)

Aristotle (tasks through e731a38e) proved, on Lean v4.28 in the slim project:

* `R31_Route`/`R31_Analysis`/`R31_Split`: the route-block reduction is equivalent to L; the
  affine strengthening `L⁺` is additive over orthogonal splittings; `LHoldsAt_lt_sixteen`.
* `R32_*`: `D16⁺` as `GramData`, every isometry an even signed frame permutation
  (`d16_isometry_monomial`), and the reduction of rank 16 to `D16⁺` and `E8 ⊕ E8`.
* `R33_*`: `LOnD16_holds` (`r ≤ 10` on `D16⁺`) by the 32-dimensional vector representation, type
  zero as `16 ∣ χ_V`, and a doubly-even code bound.
* `R34_*`: `rootSublattice16` (Blichfeldt gives a 16-root frame; its doubly-even self-dual frame
  code is the star code (`D16⁺`) or the Fano code (`E8 ⊕ E8`)), hence `R32.LHoldsAt_sixteen` and
  `R34.LHoldsAt_lt_twentyfour`.

Local Lean v4.35 verification (`B905L_R31_*` … `B905L_R34_*`, `B905L_R32_Sixteen`): all modules
build; `#print axioms` for `R33.LOnD16_holds`, `R34.rootSublattice16`, `R32.LHoldsAt_sixteen` and
`R34.LHoldsAt_lt_twentyfour` lists only `propext`, `Classical.choice`, `Quot.sound`.  Port edits:
the plain `attribute [-instance]` line, `ZMod 2` case splits by `decide`, explicit
`noncommProd` distribution, typed `D16plus` phase lemmas, `try` on no-progress `simp only`, and
the shim `B905L_R29_BlockPres` (`R29.blockPresL_all` from `R30.blockPresL_all`).
`B905L_R31_Route_local` keeps the local three-block reduction.  **A minimal lattice counterexample
to Statement L needs `c ≥ 24`.**  `lattice_core_L` remains the only `sorry`.

## Rounds 35–38: charge 24 — `D24⁺`, `E8³`, `E8 ⊕ D16⁺`; frame-route limits (2026-10-21)

* Round 35 (`B905L_R35_*`): `R35.LOnD24_holds` (every type-zero lifted action on `D24⁺` has
  `r ≤ 15`, via the 48-dimensional frame representation and `code_boundN`); `R35.LOnE8cube_holds`
  (`E8³`, all actions including summand permutations, from `E8^t`); and
  `R35.LHoldsAt_twentyfour_iff`: given `E8RankBound`, `LHoldsAt 24 ↔ Remaining24`.
* Round 36 (`B905L_R36_*`): every isometry of `E8 ⊕ D16⁺` is block diagonal
  (`e8d16_isometry_blockDiag`), the split radical bound `2r ≤ c_U + c_R`, a radical bound with
  constant 21 on `D16⁺`, hence `R36.LOnE8D16_holds`; `R36.LHoldsAt_twentyfour_iff'` reduces
  `LHoldsAt 24` to `Remaining24'` (all rank-24 lattices other than `E8³`, `D24⁺`, `E8 ⊕ D16⁺`).
* Round 37 (`B905L_R37_MultiScalar`): `R37.code_boundK`, the frame code bound with an arbitrary
  sign kernel `K`: `r ≤ 5N/16 + dim K`.
* Round 38 (`B905L_R38_*`): `R38.code_boundK_sharp` / `R38.not_uniform_code_bound` (Heisenberg
  representations show the `+ dim K` loss is optimal for frame-representation arguments alone,
  so `K` must be bounded from the lattice side); `R38.frame_fixed_of_odd_lifted` (an odd number
  of frames of a given type forces a fixed frame).  Frame counts are not formalized.

Local Lean v4.35 verification: all twelve modules build; `#print axioms` for the nine theorems
named above lists only `propext`, `Classical.choice`, `Quot.sound`.  Port edits beyond the usual
recipe: `R35.pre_u` (a single `decide +kernel` over 576 pairs, > 10 GB) split into 24 per-index
lemmas; typed `D24plus` phase lemmas; `ZMod 2` case split by `decide`; one `simpa` replaced by
`simp … at this; exact this`; a `heis_mul` proof reordered to avoid a stale `Decidable` instance.
Open at charge 24: the other Niemeier lattices with roots and Leech (`Remaining24'`); no
counterexample has been found.

## Rounds 39–40: `N(A1^24)` — toral structure and the diagonal case (2026-10-21)

* Round 39 (`B905L_R39_*`): `R39.typeZero_toral_iff` (an element with trivial `S` is type zero
  iff its toral vector is singular), `R39.rank_le_singular_add_image` (`r = dim T + dim E`, `T`
  totally singular), the Lean model `A1_24 : GramData 24` from the extended Golay code,
  `R39.golay_minWeight`, and `R39.a1_isometry_monomial` / `R39.a1_lifted_monomial` /
  `R39.a1Sign_isometry` (every isometry and every lifted `S` is a signed frame permutation;
  every sign change is an isometry).
* Round 40 (`B905L_R40_*`): in the `Q_8^24/C` model of diagonal actions,
  `B905.R40.model_diag_rank_le_15` (`r ≤ 15`) and `B905.R40.model_diag_trio_sharp` (the trio of
  three disjoint octads attains 15), via the general support bound
  `finrank_le_finrank_Dsp_add` and `golay_diag_bound`.  The identification of the project's
  diagonal `LiftedAction`/`TypeZero` on `A1_24` with this model is checked in Python only.
  Aristotle's exact M24 enumeration (all 7507 elementary abelian subgroups of a Sylow
  2-subgroup; Python, not Lean) leaves five permutation-image types — one 2B involution, one 2A
  involution, a fixed-point-free `2²` of 2A involutions, the `2³` with orbits `2⁸4²`, the `2⁴`
  with orbits `2⁸8` — where the coarse bound gives 16–17; these are the remaining places for a
  counterexample on `N(A1^24)`.

Local Lean v4.35 verification: all five modules build; `#print axioms` for the ten theorems named
above lists only `propext`, `Classical.choice`, `Quot.sound`.  Port edits: the Golay
minimum-weight `decide +kernel` (4096 messages, > 14 GB) and `signE_z` split into 16 and 24
lemmas; `try` on a no-progress `simp only`.

## Rounds 41–42: the five `N(A1^24)` types; three charge-32 lattices at `r = 20` (2026-10-21)

* Round 41 (`B905L_R41`): `B905.R41.typeZero_toral_iff_typ` (the project's `TypeZero` for toral
  elements on `A1_24` equals the model type), `golayCode_wt_four` (the Golay code is doubly
  even), and the model linear-algebra step `central_bound` / `model_central_bound`.  Aristotle's
  exact searches (Python, not Lean) bound all five open M24 permutation-image types by
  `r ≤ 14, 15, 15, 14, 15`, so no `N(A1^24)` action with `r ≥ 16` exists in the model; the
  model link for non-toral elements, the group-theoretic reduction and the search certificates
  are not formalized.
* Round 42 (`B905L_R42_Data`): the three rank-32 even unimodular lattices `R42.L1`, `R42.L2`,
  `R42.L3` with root systems `D20 D12`, `D18 E7²`, `D16 D8²` (`c32_targets.json`, from codex
  thread K12's charge-32 reduction), with symmetric even Gram matrices, determinant 1,
  positive definiteness and an orthogonal frame of 32 norm-2 vectors.  Aristotle found (Python,
  independently re-checked on all `2²⁰ − 1` elements) an anomaly-free action with `r = 20 = 5c/8`
  on each lattice (four disjoint frame octads plus 16 toral generators).  Whether `r ≥ 21`
  occurs on these lattices is open; `r = 21` would refute B905.

Local Lean v4.35 verification: both modules build; `#print axioms` for the four Round 41
theorems and for `l{1,2,3}G_det`, `l{1,2,3}G_posDef`, `l3_frame` lists only `propext`,
`Classical.choice`, `Quot.sound`.  Port edits: the doubly-even Golay `decide +kernel` split into
16 lemmas; triangularity decided on the defining row lists (a two-index `Decidable` instance on
matrix entries is not synthesized on v4.35).

## Rounds 43–45: charge-32 lattices — frame reduction, cubic type zero, critical configurations (2026-10-21)

* Round 43 (`B905L_R43`): `B905.R43.model_diag_finrank_le` (general diagonal support/central
  bound `dim X + dim A₀ ≤ n + n/w₀`; for the length-32 weight-4 frame codes the crude bound
  `r ≤ 24`), `eight_dvd_of_complementary`, and `type_not_quadratic` (type zero is not a
  quadratic function of the group coordinates).  Computed (Python): the numbers of orthogonal
  32-root frames of `L1`, `L2`, `L3` are odd, so every 2-group of isometries fixes a frame
  (component swaps included).
* Round 44 (`B905L_R44`): `alt4_TM` (fourth alternating sum of the type) and the three-generator
  reduction `TM_eq_zero_of_le_three` / `typN_eq_zero_of_le_three`: under orthogonal polar
  vectors, type zero on products of at most three generators implies type zero everywhere.
  Computer-assisted (two independent checkers, not Lean): `r ≤ 20` for diagonal configurations
  whose support span contains all unions of its atoms.
* Round 45 (`B905L_R45`): `bound_of_critical` / `eX_hyperplane_of_critical` (the diagonal bound
  reduces to critical configurations) and `orth_Mσ_le` (in rank one the coarse bound is exactly
  21).  Computed: among the 877,951 octad-preserving involutions of the `L1` frame code exactly
  three reach coarse bound 21, and no sign twist or commuting involutive lift of them extends
  the explicit `r = 20` action to type-zero `r = 21`.

No action with `r ≥ 21` has been found on `L1`, `L2` or `L3`; `r ≤ 20` on them is not proved.
Local Lean v4.35 verification: all three modules build; `#print axioms` for the theorems named
above lists only `propext`, `Classical.choice`, `Quot.sound`.

## Rounds 46–48: diagonal charge-32 bound reduced to one residual class (2026-10-22)

* Round 46 (`B905L_R46`): `critical_pair_ext` and companions (vanishing patterns extend from a
  hyperplane to a critical configuration).  Computed: the critical diagonal problem on `L1`,
  `L2`, `L3` is one finite atom problem; Claim U (`8e ≤ |supp X|`) holds on all tested ranges
  (two independent checkers, > 3·10⁸ cases); the earlier conjecture S′ is false.
* Round 47 (`B905L_R47`): the strengthened excess `e'` with `e ≤ e'`, `claimU_of_claimUs`
  (U* `8e' ≤ |supp|` implies Claim U), `bound_of_criticalS` (reduction to critical*
  configurations) and their structure (`criticalS_coord_ext`, `criticalS_coord_surj`,
  `criticalS_pair_ext`).  Computed: no U* violation for `k ≤ 6` (7.8·10⁸ configurations); the
  conjecture S″ is false (hexacode example); excess `e ≥ 5` needs `k ≥ 7`.
* Round 48 (`B905L_R48`): `criticalS_transversal` (critical* = unions of disjoint line atoms),
  `ustar_of_remaining` / `ustar_of_remaining2` (U* reduces to `RemainingClass2`), the type-zero
  package `TZ` with `TZ_mono`, and `diag_bound_32_of_ustar`: U* on `RemainingClass2` for
  type-zero data implies `dim X + dim A₀ ≤ 36`, i.e. `r ≤ 20` for diagonal actions at `n = 32`.
  No configuration of `RemainingClass2` was found in exhaustive (`k ≤ 6`) and random (`k ≤ 8`)
  searches.

The diagonal bound `r ≤ 20` on `L1`, `L2`, `L3` therefore rests on one open combinatorial
statement (U* on `RemainingClass2`) and the `TZ` hypotheses for the actual groups; the
non-diagonal case is open.  Local Lean v4.35 verification: all three modules build;
`#print axioms` for the theorems named above lists only `propext`, `Classical.choice`,
`Quot.sound`.

## Rounds 49–50: independent indicators closed; the diagonal bound reduced to E0 (2026-10-22)

* Round 49 (`B905L_R49`, `B905L_R49_Frame`): `ustar_of_atomIndep` (U* for type-zero data when
  the atom indicators are independent), `diag_bound_32_of_ustar_dep`, `frameCode_doublyEven`
  (the frame codes of `L1`, `L2`, `L3` are doubly even, from the Round 42 frame identities) and
  `diag_bound_32_frame_dep`.
* Round 50 (`B905L_R50`): the support span is doubly even and orthogonal to `A₀`; atoms outside
  every relation have size divisible by 4 (`four_dvd_asz_of_ind_mem`); single-atom blocks and
  clean pairs force size divisible by 8 and cannot occur in the residual class
  (`remaining_no_block`, `remaining_no_clean_pair`); `diag_bound_32_of_dep_nonpos` derives
  `r ≤ 20` for diagonal type-zero data at `n = 32` from E0 (`e' ≤ 0` on `RemainingClass2` with
  dependent indicators).  An exact full-type-zero kill search over structured families
  (`k = 4…8`; Python, not exhaustive) found no U* violation and no type-zero configuration of
  `RemainingClass2` with `e' ≥ 1`.

Open: E0; the link from an actual diagonal `LiftedAction` on `L1`, `L2`, `L3` to the model data;
the non-diagonal case.  Local Lean v4.35 verification: all three modules build; `#print axioms`
for the theorems named above lists only `propext`, `Classical.choice`, `Quot.sound`.

## Rounds 51–53: E0 refuted, U* for e' ≤ 1; end of the census; first uniform reduction (2026-10-22)

* Round 51 (`B905L_R51*`): E0 is false — `E32.E0_fails_at_length_32` (an 8-dimensional totally
  singular, non-F₄-linear subspace of `V₄⁸` with multiplicity 4: `TZ`, `RemainingClass2`,
  dependent indicators, `e' = 1`, `nsupp = 32`) and `H14.E0_fails_at_length_56`; both satisfy U*
  (with equality at length 32) and give no `r ≥ 21` lift.  `rc2_pair_defect` bounds pair defects.
* Round 52 (`B905L_R52`): `ustar_of_eXs_le_one` (U* for `e' ≤ 1`),
  `eXs_nonpos_of_nsupp_lt_eight`, and `diag_bound_32_frame_of_dep_le_one`: `r ≤ 20` for diagonal
  actions on `L1`, `L2`, `L3` under E1 (dependent residual configurations have `e' ≤ 1`).  E1 is
  open.
* **Strategy change (2026-10-22).** The lattice-by-lattice census cannot reach all charges and
  was stopped after Round 52; work now targets a uniform proof of `lattice_core_L`.
* Round 53 (`B905L_U1`): the half-projector stabiliser reduction
  `U1.lattice_core_L_of_halfProjStab` / `U1.lattice_core_L_of_toralStab` (`8r + 4δ ≤ 5c + 8s`,
  so L holds when `2s ≤ δ`, with `δ = c/2 − dim T`), `halfProj_image_isotropic`, and
  `stab_eq_top_of_maximal` (the maximal-toral case).  An explicit type-zero `F₂⁵` action on `E8`
  with `dim T = 3` (Python, two independent checks; `r = 5 = 5c/8`, not a counterexample) shows
  that this reduction, the maximal-toral theorem and the defect theorem cannot close
  `lattice_core_L` uniformly; the proposed toral/image trade-off hypothesis is refuted by it.

Local Lean v4.35 verification: all seven modules build; `#print axioms` for the theorems named
above lists only `propext`, `Classical.choice`, `Quot.sound`.  `lattice_core_L` remains the only
original `sorry`.

## Rounds 54–55: uniform routes — trace LP, fixed-rank inequality, relative statement (2026-10-22)

* Round 54 (`B905L_R54`, `B905L_R54_Fixed`): the whole-group weight-1/weight-2 twisted-trace LP
  is exactly tight on `E8` (`not_traceLP_E8`: infeasible for `r ≥ 6`) but feasible at `r = 12`
  on `E8 ⊥ E8` (`traceLP_E8E8_twelve`), so it cannot prove L at `c = 16`.  The fixed-rank
  inequality `8(k + e) ≤ 4f + 5(c − f)` implies L (`lattice_core_L_of_fixedRankIneq`) and holds
  for maximal toral kernels, for `e ≤ δ`, and for every type-zero action on `E8`
  (`fixedRankIneq_E8`); a counterexample to it needs `1 ≤ δ < e`.
* Round 55 (`B905L_R55`): a relative statement `8ν(X) ≤ 5n + 4 log₂|D|` for twisted-sector
  groups with a bicharacter; its gluing step (`glue_Lrel`), its toral case (`toral_Lrel`) and the
  fixed/moved assembly (`fixed_moved_Lrel`) are proved, so L is inductive in the toral
  (bicharacter) sector.  `rank_counting_nogo`: no penalty on the rank inequality alone can glue
  (`A1 ⊕ E7 ⊂ E8` witness).  On the moved part the anomaly is cubic; what remains is
  subadditivity of the stable isotropic index for cubic forms over `F₂` (proved only in the
  quadratic case).

No counterexample has been found.  `lattice_core_L` remains the only original `sorry`.  Local
Lean v4.35 verification: all three modules build; `#print axioms` for the theorems named above
lists only `propext`, `Classical.choice`, `Quot.sound` (`rank_counting_nogo`: `propext`,
`Quot.sound`).


## Rounds 56–57: cubic anomaly reduction and the toral coset formula (2026-10-22)

* Round 56 (`B905L_R56_Cubic`, `B905L_R56_Reduce`): Conjecture S holds for every `F₂`-valued
  anomaly function (`conjS`); `fibre_product` and `naive_subadd_fails` show that naive
  subadditivity of the isotropic index fails. `LHoldsAt_of_cubicAnomalyData` reduces L to one
  base case, the moved-piece bound `4ι(ω_M ⊕ ω_M) ≤ 5m + 4δ`, which is as strong as L.
  `anomaly_quarter` is the supporting quarter-phase identity.
* Round 57 (`B905L_R57_Formula`, `B905L_R57_Toral`): an explicit type-zero formula on toral
  cosets: `Q(k+a) = Q(a) + 4⟨s,u⟩ + ½⟨u,u⟩` (`typeZero_coset_formula`, `phase_toral_shift`).
  When `S_a = −1` every element of the coset has type zero (`typeZero_toral_coset_neg_one`, the
  `2^9` `E8` example). `typeZero_triple` gives a first coupling between toral and image
  elements. For a quadratic anomaly with nondegenerate polar form on the toral module,
  `ι(ω ⊕ ω) ≤ 2e + t` (`isoIndex_osum_self_le_of_toral`). So the moved-piece bound holds when
  `8e ≤ m` (`movedLrel_of_toral`, `movedLrel_of_toral_image`); this is tight on `E8`.
  `cubic_no_linStruct_large_iso`: degree alone cannot help, because the cubic
  `x₀(x₁x₂ + x₃x₄)` on `F₂⁵` has no linear structure yet has `ι(ω ⊕ ω) ≥ 8`.

No counterexample has been found. `lattice_core_L` remains the only original `sorry`; the open
case is the moved-piece bound with `e > m/8`, which needs a toral–image coupling. Local Lean
v4.35 verification: all four modules build; `#print axioms` for the theorems named above lists
only `propext`, `Classical.choice`, `Quot.sound`.

## Round 58: toral–image coupling and an `E8` example refuting two shortcuts (2026-10-22)

* `B905L_R58_Coupling`: a toral vector `v` gives `v + S_a v = 2p` for a lattice vector `p`
  (`toral_half_exists`). If `a` has type zero, then `k + a` has type zero exactly when
  `4 ∣ ⟨p,p⟩ + 2 b_a(p)` (`typeZero_coset_iff`). In a fully type-zero group the
  half-projections are 2-isotropic (`coupling_isotropic`). Half-projectors map the toral lattice
  into its 2-dual (`halfProj_toral_mem_dual`, `toralLattice_projections_even`).
* `B905L_R58_E8Example`: an explicit type-zero `F₂²` action on `E8`, made of a toral element and
  a lifted reflection (`e8_reflection_example`). It refutes two intermediate claims: type-zero
  elements with `S_a ≠ ±1` can have moved rank 1, and half-projectors need not preserve the
  toral lattice.
* A Python search (not formalized) found no violation of the moved-piece bound. It covered
  Barnes–Wall-32 sign-change images from Reed–Muller subcodes, translations and hill-climbing,
  and reached at most `r = 20 = 5c/8`. The search used a restricted `Z/4` phase model, so it is
  not exhaustive.

`lattice_core_L` is still the only original `sorry`. Still open: the moved-piece bound when
`8e > m`, and cross terms between half-projections for distinct image elements. Local Lean
v4.35 verification: both modules build. The port needed only per-index `fin_cases` for two
vector-equality decides. `#print axioms` for every theorem lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 59: cross terms, the toral rank bound, and L for small image rank (2026-10-22)

* `B905L_R59_Cross`, `B905L_R59_F2`: cross terms between half-projections are determined by
  the single-coset conditions (`cross_identity`, `cross_term_congr`), so they add no new
  constraint. The map `k ↦ p_a(k)` is linear over `F₂` into `V_a = Λ^{S_a}/(1+S_a)Λ`, and
  `⟨·,·⟩ mod 2` is nondegenerate on `V_a` (`mem_radA_iff`). Its image is totally isotropic, so it
  has dimension at most `dim V_a / 2` (`psiA_rank_bound`, `toral_dim_bound`), and the same holds
  for any family of image elements (`psiFam_rank_bound`). This is an upper bound on `t`, not
  the lower bound that `8e > m` would need.
* `B905L_R59_Cases`: Statement L for image rank `e ≤ 2` and `e ≤ 3` at every `c`
  (`L_of_image_rank_le_two`, `L_of_image_rank_le_three`), for `e ≤ 4` given `E8RankBound`
  (`L_of_image_rank_le_four`), and for every `e` when `c ≤ 16`, again given `E8RankBound`
  (`L_of_charge_le_sixteen`). `L_of_image_rank_le` repackages the earlier image bound as the
  condition `8(e − 1) ≤ c`. Liu's code bound `16e ≤ 5m` fails on the Round 58 `E8` example
  (`liu_fails_reflAction`).
* `B905L_R59_Model`: `toral_model_sharp_e_two` refutes the abstract toral model as a route.
  The model satisfies every hypothesis of `R57.movedLrel_of_toral` with `e = 2`, `m = t = 8`,
  but has `4ι(ω ⊕ ω) = 48 > 40`, so the case `8e > m` needs lattice input beyond that model.
* A Python search in the `Z/4` model (not formalized) found BW32 images that break Liu's bound,
  with `e = 13`; they still reach only `r = 20 = 5c/8`.

`lattice_core_L` is still the only original `sorry`. Still open: L for `c ≥ 24` with
`8(e − 1) > c`. Local Lean v4.35 verification: all four modules build after small port fixes
(a `ZMod 2` case split, an `IsOrtho` simp, a finrank `simpa`, and `embM_injective` via
`congrArg`). `#print axioms` for all 23 theorems lists only `propext`, `Classical.choice`,
`Quot.sound`.

## Round 60: the induction on image rank fails at the `−S_a` piece (2026-10-22)

* `B905L_R60_Split`: for an image element `a`, every `S_b` preserves `Λ^{±S_a}`, and the glue
  group has exponent 2. The image rank drops on the `+S_a` piece (`card_imgP_mul_two_le`). On
  the `−S_a` piece only the image modulo `±1` drops (`card_projM_mul_two_le`). The action
  restricts to a phase-function action on any invariant sublattice (`restrictAction`).
* `B905L_R60_Obstruction`: an explicit type-zero `F₂³` action on `E8` (`simplexAction`). Its
  image is the simplex code of sign changes on an orthogonal-root frame
  (`simplexAction_typeZero`). For every nonzero `a`, the image does not drop on
  `Λ^{−S_a} ≅ D4` (`simplex_minus_no_drop`, `simplex_minus_det`). Rank counting on the pieces
  gives only `8r ≤ 5c + 16s` (`counting_step_bound`), and that is too weak here
  (`counting_step_insufficient`). So a naive induction on `e` fails. It needs a gluing law for
  pieces whose group contains `−1`, which by Round 55 is as strong as L.
* A heuristic Python kill test (not formalized) used the `Z/4` and `Z/8` phase models. It
  covered the Niemeier lattices `A1^24`, `A2^12`, `D4^6`, `A3^8` at `e = 5..7`, and the three
  `c32` targets and `BW32` at `e = 6..8`. The best type-zero ranks were 13 at `c = 24` (bound
  15) and 18 at `c = 32` (bound 20). Nothing exceeded `5c/8`.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: both
modules build (one `simp` made `try`, and per-index `fin_cases` for vector-equality decides).
`#print axioms` for all 40 theorems lists only `propext`, `Classical.choice`, `Quot.sound`
(`counting_step_bound`: `propext`, `Quot.sound`).

## Round 61: the minus-rigid dichotomy and the glued overshoot (2026-10-23)

* `B905L_R61_RouteA`, `B905L_R61_Rigid`: `minus_dichotomy` splits every action into two cases.
  In case (i), some `S_b ≠ 1` is trivial on some `Λ^{−S_a}`, and the image rank drops on both
  pieces. In case (ii) the action is minus-rigid. Minus-rigidity is exactly the condition that
  the sign code (`SignFrame.minusRigid_iff_intersecting`), or in general the character code
  (`minusRigid_iff_charCode`), is intersecting. In case (ii), `e ≤ min_{S_a ≠ 1} rank Λ^{−S_a}`
  (`card_range_le_of_minusRigid_gen`), so L holds when some image element has
  `8(rank Λ^{−S_a} − 1) ≤ c` (`L_of_minusRigid_gen`). The shortcut "minus-rigid ⇒
  `e ≤ c/8 + 1`" is false: `simplexAction` is minus-rigid with `8(e − 1) = 16 > 8`
  (`minusRigid_not_image_bound`).
* `B905L_R61_RouteB`: a relative inequality `8ν ≤ 5n + 4d + κ` with gluing laws that carry the
  corrections (`glue_counting_kappa`, `glue_Lrel_kappa`). On the `D4 ⊕ D4 ⊂ E8` pieces of
  `simplexAction` (kernel-checked data), the best glued bound from rank counting is `8r ≤ 48`.
  That exceeds `5c = 40` by exactly 8 (`simplex_counting_overshoot`). Isotropic gluing would
  remove the overshoot, but it needs an abelian anomaly module for the `−1` piece, and that
  anomaly is cubic.

`lattice_core_L` is still the only original `sorry`. Still open: L in the minus-rigid case
without a small moved rank, and in case (i) without a gluing law. Local Lean v4.35
verification: all three modules build after port fixes (a `try simp`, and case-split per-index
decides for vector equalities). `#print axioms` for all 60 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 62: the anomaly transfer to eigenlattices and the smallest rigid gap (2026-10-23)

* `B905L_R62_Transfer`: an element `b` has type zero if and only if `Ω₊ + Ω₋ ∈ 8ℤ`
  (`typeZero_transfer`). Here `Ω±` are the anomalies of `b` on `Λ^{±S_a}`, computed with the
  projected shifts. The glue term for other shift choices is explicit (`typeZero_transfer_glue`).
  Toral elements split with no glue term (`toral_transfer`). In case (i) the minus piece
  contributes only a norm term (`typeZero_transfer_caseI`). Only the sum of the two piece
  anomalies is constrained, so the pieces need not have type zero. An exact gluing step
  would therefore need a version of L with nonzero anomalies on the pieces.
* `B905L_R62_Rigid`: in an intersecting code, `wt(u) ≥ dim C` and `n ≥ 2 dim C − 1`
  (`Intersecting.card_le_wt`, `Intersecting.card_le_cowt`). For minus-rigid actions,
  `e ≤ (c+1)/2` (`card_range_sq_le_of_minusRigid`). L holds if some `Λ^{S_a}` has rank at most
  `c/8` (`L_of_minusRigid_plus`). The proved constraints do not imply L:
  `(c, e, μ, t) = (24, 5, 5, 11)` meets all of them with `8(t + e) = 128 > 120`
  (`rigid_gap_witness`), and it is the smallest such tuple (`rigid_gap_minimal`). Whether an
  actual action realises it has not been tested.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: both modules
build unchanged. `#print axioms` for all 29 theorems lists only `propext`, `Classical.choice`,
`Quot.sound`.

## Round 63: the rigid gap reduced to one deficiency-one configuration (2026-10-23)

* `B905L_R63_DefectOne`: the gap `(24, 5, 5, 11)` has deficiency one (`2t + 2 = c`, so
  `|M^♯/M| = 4`). `L_of_singular_stable` proves `8r ≤ 5c` whenever some singular subspace of
  dimension at least `dim K` gives a lattice that every half-projector preserves. This
  generalises `lattice_core_L_of_halfProj`. In deficiency one, `M + ℤy` is 2-self-dual for
  singular `y` (`lineSub_orth`, `lineSub_stable`). So L holds when all half-projections of `M`
  lie in one `M + ℤy` (`L_of_defectOne_singular_line`), or when they do so on a subgroup whose
  image is at least half of the full image (`L_of_defectOne_singular_line_sub`).
  `defectOne_counterexample_obstruction` states what a counterexample at the gap must look like.
  `rigid_gap_minimal_defectTwo` is arithmetic: if deficiency one were fully excluded, the next
  gap would be `(24, 6, 6, 10)`.
* Still open: the configuration where every half-projection lands in `M + ℤy₃` with
  `⟨y₃,y₃⟩ ≡ 2 (mod 4)`. A Python sample of 21 intersecting `F₂⁵` sign groups on `A1^24` found
  no action with `r ≥ 16`. It also showed that the bilinear constraints alone allow `t = 11`.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: the module
builds after one port fix (`ZMod 2` cases by `decide`). `#print axioms` for all 8 theorems
lists only `propext`, `Classical.choice`, `Quot.sound`.

## Round 64: Statement L for toral deficiency at most one (2026-10-23)

* `B905L_R64_Cocycle`: the half-projector cocycle law `π_{a+b} = π_b + S_b π_a − S_b`
  (`halfProj_cocycle`, `halfProj_class_cocycle`). In deficiency one, `X = M^♯/M` is a hyperbolic
  plane (`defectOne_X_hyperbolic`, via Milgram). A group is never a union of two proper
  subgroups, and three proper subgroups cover it only if all have index 2
  (`addSubgroup_union_two`, `addSubgroup_union_three`).
* `B905L_R64_OddDecomp`, `B905L_R64_Ell3`: a character decomposition of a half-projector-stable
  lattice. In it the odd characters span at most two dimensions, and the even pieces are even
  unimodular of rank divisible by 8. This gives `e ≤ c/8 + 1` when all half-projector classes lie
  in one `M + ℤy`, singular or not (`L_of_defectOne_line`).
* `B905L_R64_DefectOne`: **`L_of_defect_le_one`**. Every type-zero action with
  `2^c ≤ 4|K|²` (toral rank `t ≥ c/2 − 1`) satisfies `8r ≤ 5c`. The proof splits on whether some
  `ρ(b)` swaps the singular lines, and uses the covering lemma otherwise. A minus-rigid
  counterexample therefore needs `2t + 4 ≤ c`. The smallest remaining rigid gap is
  `(24, 6, 6, 10)` (`rigid_gap_minimal_after_defectOne`), and the earlier gap
  `(24, 5, 5, 11)` is closed.

`lattice_core_L` is still the only original `sorry`. Still open: deficiency at least two. That
needs `e ≤ c/8 + 2` when `X` has dimension 4 and `ρ` is a general element of `O(X, q)`. Local Lean
v4.35 verification: all four modules build after port fixes (`prod_le_prod` replaced by
`prod_induction`, a `Subtype.val` projection, `ZMod 2` identities by case split). `#print axioms`
for all 17 theorems lists only `propext`, `Classical.choice`, `Quot.sound`.

## Round 65: the Lagrangian line case for every deficiency; where δ = 2 stops (2026-10-23)

* `B905L_R65_Lagrangian`: with toral rank `t = c/2 − δ`, Statement L is exactly `e ≤ c/8 + δ`
  (`L_of_image_le_deficiency`). Take a Lagrangian `U` (`U^⊥ = U`) whose pre-lattice is
  half-projector stable, and suppose its odd-norm vectors fall into `j` classes modulo `M`.
  Then `e ≤ c/8 − 1 + 2j` (`card_range_le_of_lagrangian_classes`), so L holds when
  `2j ≤ δ + 1` (`L_of_lagrangian_classes`). The cases `j = 0, 1` hold at every `δ`
  (`L_of_lagrangian_singular`, `L_of_lagrangian_single_class`).
* `B905L_R65_Stable`: stability of the pre-lattice is equivalent to `4 ∣ ⟨v + S_a v, w⟩`
  (`stable_iff_four_dvd`). This condition is an alternating form on `U/T` that vanishes for
  `δ = 1` but not in general (`obstruction_symm`). It suffices to check it on generators
  (`stable_of_gens`, `L_of_lagrangian_gens`).
* The induction stops at `δ = 2` (paper analysis, not formalised). It still needs a ρ-stable
  Lagrangian containing all classes, and the obstruction form must vanish. Even then, one
  exceptional configuration remains: an odd part `ℤ⁸` whose characters span 4 dimensions, plus
  an even part of `c/8 − 1` copies of `E8`, with `e = c/8 + 3`. At `c = 24` this matches
  `(24, 6, 6, 10)` numerically, but it is not minus-rigid. Its isometries occur in
  `E8³ ⊇ √2E8 ⊕ √2E8 ⊕ A1⁸`. Whether a type-zero lift with toral rank 10 exists is undetermined.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: both modules
build unchanged. `#print axioms` for all 9 theorems lists only `propext`, `Classical.choice`,
`Quot.sound`.

## Round 66: the δ = 2 exceptional configuration fails on E8³ and D24⁺ (2026-10-23)

* `B905L_R66_Exceptional`: on every `E8³` block Gram matrix, a type-zero action has `r ≤ 15`
  (`rank_le_fifteen_E8cube`, assuming `E8RankBound`). So the rank-16 action that the
  exceptional configuration needs at `c = 24` does not exist there
  (`exceptional_impossible_E8cube`). The same holds on `D24⁺` with no hypothesis
  (`exceptional_impossible_D24`).
* Refuted (paper and Python, not formalised): the even `E8` pieces need not be orthogonal
  summands of `Λ`. The configuration's isometries also fit inside `D16⁺ ⊕ E8` and `D8³⁺`.
  Python pair and exhaustive tests suggest each class group contributes at most one image
  dimension, i.e. `e ≤ c/8 + 1`; that would exclude the configuration in general, but it is not
  proved. (G1) and (G2) at `δ = 2` remain open.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: the module
builds unchanged. `#print axioms` for the three theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 67: the pair lemma is false; a fixed-class bound (2026-10-23)

* `B905L_R67_PairData`, `B905L_R67_PairCounter`: the conjectured pair lemma, which said that
  two elements with distinct nonzero restrictions to one class group cannot both be type zero,
  is false. A type-zero `F₂⁴` action on `E8` with pre-lattice `A1⁸`, `δ = 2`, and both (G1) and
  (G2) holding refutes it (`pairLemmaStatement_false`).
* `B905L_R67_SharpData`, `B905L_R67_SharpCounter`: the sharpened bound `e ≤ c/8 − 1 + j` is
  false (`sharpClassBound_false`). A type-zero `F₂⁵` action on `E8` with `j = 2` odd classes and
  `e = 3` attains L with equality, `8r = 5c`.
* `B905L_R67_FixedClass`: a class containing an `A`-fixed odd vector contributes at most one
  image dimension (`card_range_le_of_lagrangian_classes_fixed`). Hence
  `e ≤ c/8 − 1 + 2j − |J|`, and `8r ≤ 5c` whenever `2j ≤ |J| + δ + 1`
  (`L_of_lagrangian_classes_fixed`). Given (G1) and (G2), L at `δ = 2` follows unless no odd
  class contains a fixed odd vector, and `δ = 3` needs every class to contain one. The lemma
  never suffices for `δ ≥ 4`, so the deficiency induction is not uniform in `δ`.
* Python evidence (not formalised): in the `c = 8` model the obstruction involves three elements
  rather than two. This suggests "at most one odd class group spans two dimensions", which would
  give `e ≤ c/8 + 2` at `δ = 2`.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: all five
modules build unchanged; the largest, `B905L_R67_SharpCounter`, takes about 30 minutes.
`#print axioms` for all 16 theorems lists only `propext`, `Classical.choice`, `Quot.sound`.

## Round 68: the triple condition, small toral rank in the rigid case, the window (2026-10-23)

* `B905L_R68_Cubic`: the cubic triple condition. Take three elements that pairwise act trivially
  on each other's minus parts and share shifts with denominator `N`. If all seven of their
  nonzero sums have type zero, then `2N²` divides the cyclic sum
  `⟨m_a w_b, m_a w_c⟩ + ⟨m_b w_c, m_b w_a⟩ + ⟨m_c w_a, m_c w_b⟩` (`typeZero_triple_local`).
  Showing that this sum fails the divisibility in the critical configuration is still open.
* `B905L_R68_ClassSpan`: L holds for `δ ≤ 2` provided that, at `δ = 2`, Lagrangian data are given
  and every odd class spans at most one dimension (`L_of_defect_le_two_of_span`,
  `ClassSpanLeOne`). Classes containing an `A`-fixed odd vector satisfy this
  (`classSpanLeOne_of_fixed`).
* `B905L_R68_SmallToral`: in the minus-rigid case, `e ≤ c/2`
  (`card_range_le_half_of_minusRigid`), so L holds whenever `8t ≤ c`
  (`L_of_minusRigid_of_toral_le`); `t = 0` is a special case. In case (i) this fails: a Python
  search found a `t = 0`, `e = 4` action on `E8` built from `RM(1,3)`.
* `B905L_R68_Window`: given `E8RankBound`, any counterexample has `c ≥ 24`,
  `2 ≤ δ ≤ c/2`, `5 ≤ e ≤ c` and `e > c/8 + δ`. In the minus-rigid case it also has `2e ≤ c` and
  `8δ < 3c` (`counterexample_window`). Numeric windows for `c = 24, 32, 40` are
  `window_24/32/40` and `window_rigid_24/32/40`.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: all four
modules build after two port fixes (a `ZMod 2` case split, and `simp` made `try`).
`#print axioms` for all 24 theorems lists only standard axioms (`window_rigid_deficiency`:
`propext`, `Quot.sound`).

## Round 69: a tight case-(i) action with trivial toral part; the c = 24 window (2026-10-23)

* `B905L_R69_T0E5Data`, `B905L_R69_T0E5`: an explicit type-zero `F₂⁵` action on `E8` with
  trivial toral part (`t = 0`, `e = 5`). It falls in case (i) (not minus-rigid) and attains
  `8r = 5c` (`case_i_toral_trivial_sharp`). Any small-toral-rank bound in case (i) must
  therefore be exactly tight on it.
* `B905L_R69_Window`: the `c = 24` window as an explicit finite set. It has 154 points `(δ, e)`,
  28 of them minus-rigid (`window24_card`, `window24_rigid_card`). Every point has `r ≥ 16`, and
  the smallest is `(δ, e) = (2, 6)`.
* Exploratory Python searches on `A1²⁴`, `D4⁶`, `A2¹²` and `A3⁸` (sign changes on root frames
  plus a toral part) found at most `r = 15 = 5c/8` and nothing above `5c/8`. They are heuristic,
  not exhaustive. `ClassSpanLeOne` cannot hold for every class (R67's L4/L5), so the δ = 2
  route needs only one of the two odd classes to span at most one dimension; that remains open.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: all three
modules build unchanged (`B905L_R69_T0E5Data` takes about 55 minutes). `#print axioms` for all
13 theorems lists only `propext`, `Classical.choice`, `Quot.sound`.

## Round 70: no same-class triple; the corrected δ = 2 assembly (2026-10-23)

* `B905L_R70_Triple`: within one odd class, an odd vector `x` fixed by `S_b` and `S_c` cannot have
  congruent partners `n`, `n'` that are negated by `S_b` and `S_c` respectively. The R65 bit lemma
  would force `b_b(x) = b_c(x) = b_{b+c}(x) = 1`, which contradicts bit additivity
  (`no_congruent_negators`). So the same-class triple never occurs, at any `δ`
  (`triple_same_class_false`, `triple_frame_same_class_false`).
* `B905L_R70_Assembly`: `ClassSpanLeOne` is exactly the negation of `ClassSpansTwo`
  (`classSpanLeOne_iff_not_spansTwo`). `L_of_defect_le_two_of_not_both_span` proves `8r ≤ 5c`
  for `δ ≤ 2`, given (G1), (G2) and the condition that the two odd classes do not both span two
  dimensions.
* `B905L_R70_Examples`: checks against R67's `L5` (two pieces share a class; the third piece is in
  the other class) and R69's sharp example (trivial toral subspace).
* Still open at `δ = 2`: a coupling between the two odd classes, which differ by the singular
  class `z ∉ M`, together with (G1) and (G2). The windows are unchanged.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: all three
modules build unchanged. `#print axioms` for all 14 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 71: the z-coset bit identity; both classes can span two dimensions (2026-10-23)

* `B905L_R71_ZCoset`: a coupling for pairs whose sum lies in `M` (`coupling_pair`). It reaches
  the singular class `z = y₀ + y₁`, where `x₀ − x₁` lies (`zcoset_mem`). This gives the bit
  identity `f_a(z) = f_a(y₀) + f_a(y₁) + β_a(y₀, y₁)` (`zcoset_bit_identity`). Here `f_a` is
  constant on classes (`class_value_eq`) and additive on `U/T` inside a stable Lagrangian
  (`zcoset_bit_identity_lagrangian`). At `δ = 2`, `β_a(y₀, y₁) = 0` exactly when some
  `S_a`-eigenvector of the pre-lattice lies outside `M` (`beta_zero_iff_eigen`), and Lagrangians
  generated by eigenvectors are stable (`stable_of_eigen_gens`).
* `B905L_R71_BothData`, `B905L_R71_BothCounter`: R70's "not both span" hypothesis is false
  (`notBothSpan_false`). The type-zero `F₂⁵` action `LB` on `E8` (`δ = 2`, Lagrangian `A1⁸`)
  has both odd classes spanning two dimensions, but its four odd characters span only three.
* `B905L_R71_Assembly`: if the odd characters span at most three dimensions, then
  `|S(A)| ≤ 2^{c/8+2}` (`card_range_le_of_oddSpan_three`), so L holds for `δ ≥ 2`
  (`L_of_oddSpan_three`), and for `δ ≤ 2` given a stable Lagrangian with `OddSpanLeThree`
  (`L_of_defect_le_two_of_span_three`). `OddSpanLeThree` can fail only with four independent
  odd characters, which is the R65 exceptional configuration (`e = c/8 + 3`).

`lattice_core_L` is still the only original `sorry`. Still open at `δ = 2`: (G1), and
`OddSpanLeThree`, i.e. the exceptional configuration in general. Local Lean v4.35 verification:
all four modules build unchanged. `#print axioms` for all 21 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 72: (G1) is false; the Lagrangian route cannot close δ = 2 as designed (2026-10-23)

* `B905L_R72_G1Data`, `B905L_R72_G1Counter`: `LG` is an explicit type-zero `F₂⁴` action on `E8`
  with `δ = 2` and `r = 4` (`LG_typeZero`). Its eigen-sublattices glue to `E8` with exponent 4.
  Consequently no subspace `U` has a half-projector-stable pre-lattice
  (`LG_no_halfProj_stable`), and no isotropic `U` contains all half-projections of `M`
  (`LG_no_covering`). (G1) and (G1)+(G2) are false in general (`coveringAtTwo_false`,
  `stableLagrangianAtTwo_false`). The hypothesis of `L_of_defect_le_two_of_span_three` cannot be
  met for `LG` (`LG_spanThree_hyp_false`), although L holds there (`LG_L_holds`).
* `B905L_R72_OddSpan`: `OddSpanLeThree` holds whenever `|S(A)| ≤ 8`
  (`oddSpanLeThree_of_card_range_le`), in particular at `c = 8` (`oddSpanLeThree_of_c8`).

`lattice_core_L` is still the only original `sorry`. The R63–R71 Lagrangian machinery cannot close
`δ ≥ 2` as designed. Round 73 tries an exponent-4 (quarter-projection) repair. Local Lean v4.35
verification: all three modules build. One port fix gives explicit `Module` and `Module.Free`
instances for a dual annihilator. `#print axioms` for all 11 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 73: level-q lattices; no uniform level (2026-10-23)

* `B905L_R73_Decomp`: a level-`q` lattice is a half-projector-stable `N` with `N(1/q)`
  unimodular. Such a lattice has a character decomposition at every scale `q`
  (`scaledProj_odd_decomp`) and contains `qℤ^c` (`smul_mem_of_scaled_unimodular`).
  `L_of_scaled_split` derives `8r ≤ 5c` from a level-`q` lattice whose odd characters span at
  most `δ + 1` dimensions.
* `B905L_R73_Data`, `B905L_R73_Level4`: the literal quarter-projection closure is not even, so
  it is self-dual at no even scale (`LG_quarterClosure_not_even`,
  `LG_quarterClosure_not_scaled`). `LG` has a level-4 lattice (`LG_level4`) but no level-2 lattice
  (`LG_no_level2`). R69's tight example `LT` has no level-4 lattice (`LT_no_level4`). Hence no
  single level works for every action (`no_uniform_level`).
* Route assessment (report): the most promising route is a mixed-level (2-adic Jordan-type)
  character decomposition with an odd-character count at each level. The hardest missing lemma
  is that count at levels `≥ 4`, via a mod-8 coupling. No counterexample evidence; exhaustive
  searches were only feasible at `c = 8`.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: all three
modules build after port fixes (`prod_le_prod` replaced by `prod_induction`, and per-index
decides for a triangularity check). `#print axioms` for all 9 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 74: the quarter coupling and mixed-level splits (2026-10-23)

* `B905L_R74_Quarter`: the mod-8 quarter coupling. For a type-zero action, `v ∈ M`,
  half-projections `2p_g = v + S_g v` and `y = p_a + S_b p_a`, we have
  `⟨y,y⟩ ≡ 4 (b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b})) (mod 8)` (`quarter_coupling`, from
  `quarter_norm_identity` and three uses of `coupling_M`). Consequences: `quarter_bit_odd`,
  `quarter_bit_even`, `level2_quarter_even`, and `no_level2_of_quarter_odd` (one odd quarter bit
  rules out a level-2 lattice).
* `B905L_R74_Mixed`: mixed splits with one scale per character (`IsMixedSplit`). The combined
  count is `card_range_le_mixed`. `L_of_mixed_split` proves `8r ≤ 5c` under the rank-weighted
  odd bound "odd span ≤ δ + n_O/8"; `L_of_mixed_split_deltaOne` is the δ + 1 form.
* Not proved: the rank-weighted bound in general, and existence of a mixed split for every
  action. The literal δ + 1 bound fails at `c = 16` on `L1' ⊥ L1'` (Python only, not formalised);
  L still holds there.
* `B905L_R74_QuarterTest` (Lean checks of the quarter bits of `LG`, `LB`, `LT`) is not included
  here. Its v4.35 build was stopped by host memory pressure after about an hour, so it has not
  been verified locally yet.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: both included
modules build unchanged. `#print axioms` for their 14 theorems lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Round 75: the rank-weighted odd bound is as hard as L at δ = 2 (2026-10-24)

* `B905L_R75_RankWeighted`: `RankWeightedOddBoundTwo` states the rank-weighted odd bound for mixed
  splits at `δ = 2`, and `L_of_rankWeightedOddBoundTwo` derives `8r ≤ 5c` from it via
  `R74.L_of_mixed_split`.
* Paper finding: for a mixed split with no even labels, the odd characters take exactly `2^e`
  values, so the bound says `e ≤ c/8 + 2`. That is Statement L at `δ = 2` itself. The
  mixed-split route therefore reduces `δ = 2` to an equivalent problem rather than solving it.
  With the extra hypothesis that every even block has rank 8 and the even labels are independent
  modulo the odd span, the bound follows from L by arithmetic.
* Python search, not exhaustive: rank-4 actions on the first factor of `E8 ⊥ E8` reached at most
  `r = 9`, and the bound fails only at `r = 10`.
* Aristotle's environment changed on 2026-10-24. The previous project can no longer run, and new
  projects could not compile this Lean code there. This round was compiled only locally.

`lattice_core_L` is still the only original `sorry`. Local Lean v4.35 verification: the module builds
unchanged. `#print axioms` for `L_of_rankWeightedOddBoundTwo` lists only `propext`,
`Classical.choice`, `Quot.sound`.

## Campaign stopped (2026-10-24)

The campaign was paused and then stopped at the user's request. B905 is neither proved nor
refuted: `lattice_core_L` still carries its original `sorry`, and no counterexample was found.

* **Lean (v4.35, standard axioms only):** Statement L holds for toral deficiency `δ ≤ 1`
  (R64). It also holds for image rank `e ≤ 3`, and whenever `8(e − 1) ≤ c` (R59). It holds for
  `c ≤ 16` and on `D24⁺`, `E8³`, `E8 ⊕ D16⁺` (several of these use `E8RankBound` as a
  hypothesis), and for minus-rigid actions with `8t ≤ c` (R68). Any counterexample lies in the
  window of R68–R69; at `c = 24` that window has 154 points, the smallest being
  `(δ, e) = (2, 6)`.
* **Routes refuted or reduced at `δ = 2`:** induction on the image rank (R60–R61), the pair
  lemma and the sharpened class bound (R67), the half-projector Lagrangian (G1) (R72), a uniform
  lattice level (R73). The rank-weighted mixed-split bound is equivalent to L at `δ = 2` (R75).
  The missing ingredient is an image-rank bound at `δ ≥ 2` that handles exponent-4 glue between
  eigenlattices.
* **gpt-6-astra threads (not Lean-checked; reports in the sibling `K*` directories):**
  - c = 32: the lattice census is closed at `r ≤ 20` (K12, `K12_uniform_proof`), and the
    Barnes–Wall orbifold full rank is at most 20 (K14).
  - c = 40: the Barnes–Wall census excludes rank 26 (K13, K18), and the universal rows are
    bounded by 25 (K14).
  - A1-type VOAs reach exactly `5c/8` at c = 32 and c = 40 (K20).
  - c = 48–128: constructions attain exactly `5c/8`, and several exact maxima lie at or below
    it, including E8⊗E8 = 40 and D16⁺⊗E8 = 80 (K22).
  - c = 24, rank 16, integral bootstrap: 268 of 409 branches are excluded and 141 remain open
    (K21).
* **Lean verification:** Aristotle project `c157d505` stopped running after a sandbox update on
  2026-10-24, and new projects could not compile the code, so rounds from R75 on were checked
  locally only. `B905L_R74_QuarterTest` remains unverified on v4.35.
