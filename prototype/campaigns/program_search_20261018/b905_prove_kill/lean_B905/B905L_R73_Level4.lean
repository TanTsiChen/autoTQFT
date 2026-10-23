import B905L_R73_Data


/-!
# Round 73 (part 2): the exponent-4 ("level 4") lattice — tests on `LG` and `LT`

A *level-`q` lattice* for an action `a ↦ S a` on `(ℤ^c, G)` is a sublattice `N ⊆ ℤ^c` with
`⟨N, N⟩ ⊆ qℤ`, `[ℤ^c : N]² = q^c` (`N(1/q)` unimodular) and `v + S_a v ∈ 2N` for `v ∈ N`
(`IsLevelLattice`). Level 2 is the R65–R72 notion (`N = preLat U` with `U` Lagrangian); level 4
is the exponent-4 replacement (`N = 2X`, `X` unimodular and character-split).

* `quarterClosure`: the literal "N₄" of the R73 task — the smallest lattice containing `M` and
  closed under `x ↦ (1 + S_{a₁})⋯(1 + S_{a_k}) x / 2^k` whenever this is integral.
  **`LG_quarterClosure_not_even`**: for `LG` it contains two vectors with odd inner product, so it
  is neither 2- nor 4-self-dual (`LG_quarterClosure_not_scaled`).
* **`LG_level4`**: `LG` has a level-4 lattice (explicit, `N = 2ℤ⁸` in standard coordinates),
  while **`LG_no_level2`** it has no level-2 lattice (R72 in this language).
* **`LT_no_level4`**: R69's tight example `LT` has **no** level-4 lattice at all (its eigenspaces
  are lines spanned by roots, of norm 2). R69/R72 note that `LT` has the level-2 frame lattice
  `A₁⁸`.

So neither uniform level works for all actions: `LG` kills level 2 and `LT` kills level 4.
-/

open Matrix

namespace B905.LatticeL
namespace R73

open K11 R13 R33 R39 R58 R63 R64

variable {c r : ℕ}

/-- A **level-`q` lattice** for `a ↦ S a`: `⟨N, N⟩ ⊆ qℤ`, `[ℤ^c : N]² = q^c` and
half-projector stability. These are exactly the hypotheses of `scaledProj_odd_decomp`. -/
def IsLevelLattice (G : Matrix (Fin c) (Fin c) ℤ) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (q : ℕ) (N : Submodule ℤ (Fin c → ℤ)) : Prop :=
  (∀ v ∈ N, ∀ w ∈ N, (q : ℤ) ∣ v ⬝ᵥ (G *ᵥ w)) ∧ Nat.card ((Fin c → ℤ) ⧸ N) ^ 2 = q ^ c ∧
    ∀ a, ∀ v ∈ N, ∃ w ∈ N, v + S a *ᵥ v = (2 : ℤ) • w

/-! ### The literal quarter-projection closure -/

/-- `(1 + S_{a₁}) ⋯ (1 + S_{a_k})`. -/
def onePlusProd {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l : List (Fin r → ZMod 2)) : Matrix (Fin c) (Fin c) ℤ :=
  (l.map (fun a => 1 + L.S a)).prod

/-- **The quarter-projection closure `N₄`**: the smallest sublattice containing the toral
lattice `M = {x | redHom x ∈ τ(K)}` and containing `y` whenever
`(1 + S_{a₁}) ⋯ (1 + S_{a_k}) x = 2^k y` for some `x` in it. -/
def quarterClosure (Γ : GramData c) (L : LiftedAction Γ.G r) : Submodule ℤ (Fin c → ℤ) :=
  sInf {N | (∀ x, redHom Γ x ∈ R39.toralSub L → x ∈ N) ∧
    ∀ (l : List (Fin r → ZMod 2)) (x y : Fin c → ℤ), x ∈ N →
      onePlusProd L l *ᵥ x = (2 ^ l.length : ℤ) • y → y ∈ N}

/-- `M ⊆ N₄`. -/
lemma toral_mem_quarterClosure (Γ : GramData c) (L : LiftedAction Γ.G r) (x : Fin c → ℤ)
    (hx : redHom Γ x ∈ R39.toralSub L) : x ∈ quarterClosure Γ L := by
  rw [quarterClosure, Submodule.mem_sInf]
  rintro N ⟨hM, -⟩
  exact hM x hx

/-- Every half-projection `(1 + S_a) λ`, `λ ∈ ℤ^c`, lies in `N₄` (from `2λ ∈ 2ℤ^c ⊆ M`). -/
lemma halfProj_mem_quarterClosure (Γ : GramData c) (L : LiftedAction Γ.G r)
    (a : Fin r → ZMod 2) (lam : Fin c → ℤ) : (1 + L.S a) *ᵥ lam ∈ quarterClosure Γ L := by
  rw [quarterClosure, Submodule.mem_sInf]
  rintro N ⟨hM, hcl⟩
  refine hcl [a] ((2 : ℤ) • lam) _ (hM _ ?_) ?_
  · rw [redHom_two_smul]; exact (R39.toralSub L).zero_mem
  · show onePlusProd L [a] *ᵥ ((2 : ℤ) • lam) = (2 ^ [a].length : ℤ) • ((1 + L.S a) *ᵥ lam)
    rw [Matrix.mulVec_smul]
    simp [onePlusProd]

/-- **For `LG`, `N₄` is not even 2-integral**: it contains `(1 + S_a)λ` and `(1 + S_b)μ`,
whose inner product is odd (R72 `glue_pair_odd`). -/
theorem LG_quarterClosure_not_even :
    ¬ ∀ v ∈ quarterClosure E8Data R72G.LG, ∀ w ∈ quarterClosure E8Data R72G.LG,
      (2 : ℤ) ∣ v ⬝ᵥ (E8Data.G *ᵥ w) := fun h =>
  R72G.glue_pair_odd (h _ (halfProj_mem_quarterClosure E8Data R72G.LG ![0, 0, 1, 0] R72G.lamG)
    _ (halfProj_mem_quarterClosure E8Data R72G.LG ![0, 0, 0, 1] R72G.muG))

/-- Hence `N₄` of `LG` is not a level-`q` lattice for any even `q` (in particular it is not
"4-self-dual"). -/
theorem LG_quarterClosure_not_scaled (q : ℕ) (hq : 2 ∣ q) :
    ¬ IsLevelLattice E8Data.G R72G.LG.S q (quarterClosure E8Data R72G.LG) := by
  rintro ⟨h, -, -⟩
  apply LG_quarterClosure_not_even
  intro v hv w hw
  exact dvd_trans (by exact_mod_cast hq) (h v hv w hw)

/-! ### `LG` has a level-4 lattice but no level-2 lattice -/

/-- The level-4 lattice of `LG`: `N = WG4 ℤ⁸` (`= 2ℤ⁸` in standard coordinates). -/
def NG4 : Submodule ℤ (Fin 8 → ℤ) := LinearMap.range WG4.mulVecLin

lemma WG4_det : WG4.det = 256 := by
  rw [Matrix.det_of_lowerTriangular WG4 (fun i j h => WG4_lower i j h), WG4_diag_prod]

/-- **`LG` has a level-4 lattice.** -/
theorem LG_level4 : IsLevelLattice E8Data.G R72G.LG.S 4 NG4 := by
  refine ⟨?_, ?_, ?_⟩
  · rintro _ ⟨y, rfl⟩ _ ⟨z, rfl⟩
    simp only [Matrix.mulVecLin_apply]
    rw [← bilin_conj, WG4_gram, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
    exact_mod_cast dvd_mul_right 4 _
  · rw [NG4, card_quot_range_mulVec WG4 (by rw [WG4_det]; norm_num), WG4_det]
    norm_num
  · rintro a _ ⟨y, rfl⟩
    refine ⟨WG4 *ᵥ (BG4 a *ᵥ y), ⟨BG4 a *ᵥ y, rfl⟩, ?_⟩
    simp only [Matrix.mulVecLin_apply]
    have e : WG4 *ᵥ y + R72G.LG.S a *ᵥ (WG4 *ᵥ y) = ((1 + R72G.SG a) * WG4) *ᵥ y := by
      rw [← Matrix.mulVec_mulVec, Matrix.add_mulVec, Matrix.one_mulVec]
      rfl
    rw [e, BG4_spec, Matrix.smul_mulVec, Matrix.mulVec_mulVec]

/-- **`LG` has no level-2 lattice** (R72's `LG_no_halfProj_stable`, for arbitrary sublattices):
a level-2 lattice contains `2ℤ⁸` (`smul_mem_of_scaled_unimodular`), so stability forces
`(1 + S_b)(1 + S_a)λ ∈ 2ℤ⁸`, contradicting `glue_odd`. -/
theorem LG_no_level2 (N : Submodule ℤ (Fin 8 → ℤ)) :
    ¬ IsLevelLattice E8Data.G R72G.LG.S 2 N := by
  rintro ⟨hN, hidx, hproj⟩
  have h2 := smul_mem_of_scaled_unimodular E8Data 2 (by norm_num) N hN hidx R72G.lamG
  have h2' : (2 : ℤ) • R72G.lamG ∈ N := by exact_mod_cast h2
  obtain ⟨p, hp, hpe⟩ := hproj ![0, 0, 1, 0] _ h2'
  have hp' := R72G.half_of_two_smul _ _ _ hpe
  obtain ⟨q, -, hqe⟩ := hproj ![0, 0, 0, 1] p hp
  apply R72G.glue_odd
  have e : (1 + R72G.SG ![0, 0, 0, 1]) *ᵥ ((1 + R72G.SG ![0, 0, 1, 0]) *ᵥ R72G.lamG) =
      (2 : ℤ) • q := by
    rw [← hp', Matrix.add_mulVec, Matrix.one_mulVec]
    exact hqe
  rw [e]
  exact ⟨q 1, by simp⟩

/-! ### `LT` has no level-4 lattice -/

lemma charSign_mul_self (l a : Fin r → ZMod 2) : charSign l a * charSign l a = 1 := by
  unfold charSign; split_ifs <;> norm_num

/-- A factor `1 + χ_l(e) S(e)` doubles a `χ_l`-eigenvector. -/
lemma factor_mulVec (l e : Fin 5 → ZMod 2) (x : Fin 8 → ℤ)
    (hx : ∀ a, R69.ST a *ᵥ x = charSign l a • x) :
    (1 + charSign l e • R69.ST e) *ᵥ x = (2 : ℤ) • x := by
  rw [Matrix.add_mulVec, Matrix.one_mulVec, Matrix.smul_mulVec, hx, smul_smul,
    charSign_mul_self, one_smul, two_smul]

lemma PT_mulVec (l : Fin 5 → ZMod 2) (x : Fin 8 → ℤ)
    (hx : ∀ a, R69.ST a *ᵥ x = charSign l a • x) : PT l *ᵥ x = (32 : ℤ) • x := by
  simp only [PT, ← Matrix.mulVec_mulVec, factor_mulVec l _ x hx, Matrix.mulVec_smul, smul_smul]
  norm_num

lemma sq_mod_sixteen_ne_eight (n : ℤ) : n ^ 2 % 16 ≠ 8 := by
  have h : n ^ 2 % 16 = (n % 16) ^ 2 % 16 := by rw [pow_two, pow_two, Int.mul_emod]
  rw [h]
  have h0 : 0 ≤ n % 16 := Int.emod_nonneg _ (by norm_num)
  have h1 : n % 16 < 16 := Int.emod_lt_of_pos _ (by norm_num)
  generalize n % 16 = m at h0 h1
  interval_cases m <;> norm_num

/-- **Eigenvectors of `LT` with norm divisible by 4 have norm divisible by 8.** Every
eigenspace is `ℚ v` with `v` a root (or zero), so `2x = n v` and `4⟨x, x⟩ = 2n²`. -/
lemma LT_eigen_norm (l : Fin 5 → ZMod 2) (x : Fin 8 → ℤ)
    (hx : ∀ a, R69.ST a *ᵥ x = charSign l a • x) (h4 : (4 : ℤ) ∣ x ⬝ᵥ (E8Data.G *ᵥ x)) :
    (8 : ℤ) ∣ x ⬝ᵥ (E8Data.G *ᵥ x) := by
  have h32 := PT_mulVec l x hx
  rw [PT_eq] at h32
  have h2x : (2 : ℤ) • x = ((E8Data.G *ᵥ vT4 l) ⬝ᵥ x) • vT4 l := by
    generalize E8Data.G *ᵥ vT4 l = w at h32 ⊢
    funext i
    have hi := congrFun h32 i
    have e : ((Matrix.of fun i j => 16 * vT4 l i * w j) *ᵥ x) i =
        16 * ((w ⬝ᵥ x) * vT4 l i) := by
      simp only [Matrix.mulVec, dotProduct, Matrix.of_apply]
      rw [Finset.sum_mul, Finset.mul_sum]
      exact Finset.sum_congr rfl (fun j _ => by ring)
    rw [e] at hi
    simp only [Pi.smul_apply, smul_eq_mul] at hi ⊢
    linarith
  generalize (E8Data.G *ᵥ vT4 l) ⬝ᵥ x = n at h2x
  have hnorm : 4 * (x ⬝ᵥ (E8Data.G *ᵥ x)) = n ^ 2 * (vT4 l ⬝ᵥ (E8Data.G *ᵥ vT4 l)) := by
    have e1 : ((2 : ℤ) • x) ⬝ᵥ (E8Data.G *ᵥ ((2 : ℤ) • x)) = 4 * (x ⬝ᵥ (E8Data.G *ᵥ x)) := by
      rw [Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
      ring
    rw [← e1, h2x, Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul,
      smul_eq_mul]
    ring
  rcases vT4_norm l with h | h
  · rw [h] at hnorm
    obtain ⟨t, ht⟩ := h4
    have hs := sq_mod_sixteen_ne_eight n
    generalize n ^ 2 = s at hnorm hs
    refine ⟨t / 2, ?_⟩
    omega
  · rw [h] at hnorm
    simp at hnorm
    rw [hnorm]
    exact dvd_zero _

/-- **R69's tight example `LT` has no level-4 lattice.** By the scale-4 decomposition, odd
characters would need eigenvectors of norm `≡ 4 (mod 8)` (impossible by `LT_eigen_norm`), so
the action would be determined by at most one even character, but `|S(A)| = 32`. -/
theorem LT_no_level4 (N : Submodule ℤ (Fin 8 → ℤ)) :
    ¬ IsLevelLattice E8Data.G R69.LT.S 4 N := by
  rintro ⟨hN, hidx, hproj⟩
  obtain ⟨E, O, -, hdet, hE8, -, hOx⟩ := scaledProj_odd_decomp E8Data R69.LT.S R69.LT.isometry
    R69.LT.S_zero R69.LT.S_add (by norm_num) 4 (by norm_num) N hN hidx hproj
  have hO : ∀ l ∈ O, False := by
    intro l hl
    obtain ⟨x, hxN, hxe, hx8⟩ := hOx l hl
    exact hx8 (by
      have := LT_eigen_norm l x hxe (hN x hxN x hxN)
      exact_mod_cast this)
  have hE1 : ∀ l ∈ E, ∀ l' ∈ E, l = l' := Finset.card_le_one.1 (by omega)
  -- find a nonzero `a` killed by every character of `E`
  obtain ⟨a, ha0, haE⟩ : ∃ a : Fin 5 → ZMod 2, a ≠ 0 ∧ ∀ l ∈ E, l ⬝ᵥ a = 0 := by
    obtain ⟨n0, n1, n01⟩ := eT_ne_zero
    by_cases hE : E.Nonempty
    · obtain ⟨l0, hl0⟩ := hE
      rcases R70.zmod2_cases (l0 ⬝ᵥ eT 0) with h0 | h0
      · exact ⟨eT 0, n0, fun l hl => by rw [hE1 l hl l0 hl0]; exact h0⟩
      rcases R70.zmod2_cases (l0 ⬝ᵥ eT 1) with h1 | h1
      · exact ⟨eT 1, n1, fun l hl => by rw [hE1 l hl l0 hl0]; exact h1⟩
      refine ⟨eT 0 + eT 1, n01, fun l hl => ?_⟩
      rw [hE1 l hl l0 hl0, dotProduct_add, h0, h1]
      decide
    · rw [Finset.not_nonempty_iff_eq_empty] at hE
      exact ⟨eT 0, n0, fun l hl => by rw [hE] at hl; exact absurd hl (Finset.notMem_empty _)⟩
  have hS := hdet a 0 (fun l hl => by rw [haE l hl, dotProduct_zero])
    (fun l hl => (hO l hl).elim)
  exact ha0 (R69.ST_injective a 0 hS)

/-! ### No uniform level -/

/-- **Uniform level `q`**: every type-zero lifted action (with `8 ∣ c`) on an even unimodular
lattice admits a level-`q` lattice. -/
def UniformLevel (q : ℕ) : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L), 8 ∣ c →
    (∀ a, a ≠ 0 → TypeZero F a) → ∃ N, IsLevelLattice Γ.G L.S q N

/-- **Neither level 2 nor level 4 works uniformly**: `LG` (R72) has no level-2 lattice and
`LT` (R69) has no level-4 lattice; both are type-zero actions on `E₈`. -/
theorem no_uniform_level : ¬ UniformLevel 2 ∧ ¬ UniformLevel 4 := by
  refine ⟨fun h => ?_, fun h => ?_⟩
  · obtain ⟨N, hN⟩ := h 8 4 E8Data R72G.LG R72G.FG (by norm_num) (R72G.LG_typeZero R72G.FG)
    exact LG_no_level2 N hN
  · obtain ⟨N, hN⟩ := h 8 5 E8Data R69.LT R69.FT (by norm_num) (R69.LT_typeZero R69.FT)
    exact LT_no_level4 N hN

end R73
end B905.LatticeL
