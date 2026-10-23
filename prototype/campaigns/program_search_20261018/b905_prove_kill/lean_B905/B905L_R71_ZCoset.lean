import B905L_R70_Assembly
import B905L_R65_Stable
import B905L_R58_E8Example


/-!
# Round 71, front A: the `z`-coset coupling and the obstruction `β` at deficiency two

Setting: a type-zero lifted action (`∀ a ≠ 0, TypeZero F a`), toral lattice
`M = {x : redHom Γ x ∈ τ(K)}`. For `S_a` and a vector `p` fixed by `S_a` write

  `Q_a(p) = ⟨p, p⟩ + 2 b_a(p)`   (`b_a(p) = bitOf (phase L a p)`).

* `Qa_add_fixed`: on `Fix(S_a)`, `Q_a` is a quadratic refinement of `2⟨·,·⟩` modulo 4.
* **`coupling_pair`** (R64 `coupling_M`, polarised): if `v ≡ w (mod M)` and `π_a v = p`,
  `π_a w = q` are integral, then `4 ∣ Q_a(p) + Q_a(q) + 2⟨p, q⟩`.  Unlike `coupling_M` this
  needs only `v + w ∈ M`, not `v, w ∈ M`, so it sees every coset of `M`, in particular the
  singular class `z = y₀ + y₁`.
* `zcoset_mem`: for `x₀` in the class of `y₀` and `x₁` in the class of `y₁`, `x₀ − x₁` (and
  `x₀ + x₁`) lies in the `z`-coset.
* For an odd `S_a`-eigenvector `x` put `f_a(x) = 1 + b_a(x)` if `S_a x = x` and `f_a(x) = 0` if
  `S_a x = −x` (`fval`), and `π_a x = x` resp. `0` (`hpr`).
  - `class_value_congr`: if `x ≡ x' (mod M)` then `f_a(x) + f_a(x') + ⟨π_a x, π_a x'⟩ ≡ 0 (mod 2)`.
    If `⟨x, x'⟩` is even (e.g. both lie in a Lagrangian `preLat U`), `f_a` is a class function.
    This contains R65's `bit_one_of_congruent_pair` (case `S_a x = x`, `S_a x' = −x'`).
  - **`zcoset_bit_identity`**: for odd eigenvectors `x₀` (class `y₀`), `x₁` (class `y₁`) and any
    `w` of the `z`-coset with integral half-projection `q`,
    `4 ∣ 2 f_a(x₀) + 2 f_a(x₁) + 2⟨π_a x₀, π_a x₁⟩ + Q_a(q) + 2⟨π_a x₀ + π_a x₁, q⟩`;
    i.e. `f_a(z) = f_a(y₀) + f_a(y₁) + β_a(y₀, y₁)` with the cross term
    `β_a(y₀, y₁) = ⟨π_a x₀, x₁⟩ + ⟨π_a(x₀ + x₁), w⟩ (mod 2)`.
  - `zcoset_bit_identity_lagrangian`: when everything lies in a stable Lagrangian `preLat U`, all
    cross terms are even: `2 f_a(y₀) + 2 f_a(y₁) ≡ Q_a(π_a w) (mod 4)`, so `y ↦ f_a(y)` is
    **additive on `U/T`**.
* **(G2) for eigenvector generators**: `obstruction_eigen` (`4 ∣ ⟨v + S_a v, w⟩` whenever
  `S_a v = ±v` and `⟨v, w⟩` is even) and `stable_of_eigen_gens`: a Lagrangian `U = T ⊔ span{xᵢ}`
  generated over `T` by simultaneous eigenvectors is half-projector stable as soon as
  `π_a(M) ⊆ preLat U`. At `δ = 2`, `beta_zero_iff_eigen`: the single bit `β_a(y₀, y₁)` vanishes
  **iff** some `S_a`-eigenvector of `preLat U` lies outside `M` (i.e. in one of the classes
  `y₀`, `y₁`, `y₀ + y₁`).
-/

open Matrix

namespace B905.LatticeL
namespace R71

open K11 R61 R63 R64 R65 R68 R70

variable {c r : ℕ}

section ZCoset

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- `Q_a(p) = ⟨p, p⟩ + 2 b_a(p)`. -/
def Qa (a : Fin r → ZMod 2) (p : Fin c → ℤ) : ℤ :=
  p ⬝ᵥ (Γ.G *ᵥ p) + 2 * R13.bitOf (phase L a p)

lemma norm_add (p q : Fin c → ℤ) :
    (p + q) ⬝ᵥ (Γ.G *ᵥ (p + q)) =
      p ⬝ᵥ (Γ.G *ᵥ p) + q ⬝ᵥ (Γ.G *ᵥ q) + 2 * (p ⬝ᵥ (Γ.G *ᵥ q)) := by
  have hc := R57.inner_comm Γ q p
  simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
  rw [hc]; ring

/-- On `Fix(S_a)`, `Q_a` is a quadratic refinement of `2⟨·,·⟩` modulo 4. -/
lemma Qa_add_fixed (a : Fin r → ZMod 2) (p q : Fin c → ℤ) (hp : L.S a *ᵥ p = p)
    (hq : L.S a *ᵥ q = q) :
    (4 : ℤ) ∣ Qa Γ L a (p + q) - Qa Γ L a p - Qa Γ L a q - 2 * (p ⬝ᵥ (Γ.G *ᵥ q)) := by
  obtain ⟨j, hj⟩ := R58.bitOf_phase_add_fixed Γ L a p q hp hq
  unfold Qa
  rw [norm_add]
  exact ⟨j, by linear_combination 2 * hj⟩

/-- **The polarised coupling.** If `v + w ∈ M`, `v + S_a v = 2p` and `w + S_a w = 2q`, then
`4 ∣ Q_a(p) + Q_a(q) + 2⟨p, q⟩`. -/
theorem coupling_pair (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (v w p q : Fin c → ℤ) (hvw : redHom Γ (v + w) ∈ R39.toralSub L)
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) (hq : w + L.S a *ᵥ w = (2 : ℤ) • q) :
    (4 : ℤ) ∣ Qa Γ L a p + Qa Γ L a q + 2 * (p ⬝ᵥ (Γ.G *ᵥ q)) := by
  have hpq : (v + w) + L.S a *ᵥ (v + w) = (2 : ℤ) • (p + q) := by
    rw [Matrix.mulVec_add, smul_add, ← hp, ← hq]; abel
  have h1 := coupling_M Γ L F hT a (v + w) (p + q) hvw hpq
  have h2 := Qa_add_fixed Γ L a p q (R58.half_fixed Γ L a v p hp) (R58.half_fixed Γ L a w q hq)
  have e : Qa Γ L a p + Qa Γ L a q + 2 * (p ⬝ᵥ (Γ.G *ᵥ q)) =
      (Qa Γ L a (p + q)) -
        (Qa Γ L a (p + q) - Qa Γ L a p - Qa Γ L a q - 2 * (p ⬝ᵥ (Γ.G *ᵥ q))) := by ring
  rw [e]
  exact dvd_sub h1 h2

/-- **The `z`-coset.** If `x₀ + y₀ ∈ M` and `x₁ + y₁ ∈ M` then `x₀ − x₁ + (y₀ + y₁) ∈ M`:
the difference of a class-`y₀` and a class-`y₁` vector lies in the coset of `z = y₀ + y₁`. -/
lemma zcoset_mem (x0 x1 y0 y1 : Fin c → ℤ) (h0 : redHom Γ (x0 + y0) ∈ R39.toralSub L)
    (h1 : redHom Γ (x1 + y1) ∈ R39.toralSub L) :
    redHom Γ (x0 - x1 + (y0 + y1)) ∈ R39.toralSub L := by
  have e : x0 - x1 + (y0 + y1) = (x0 + y0) + (x1 + y1) - (2 : ℤ) • x1 := by
    rw [two_smul]; abel
  rw [e, map_sub, map_add, redHom_two_smul, sub_zero]
  exact (R39.toralSub L).add_mem h0 h1

/-- The sum `x₀ + x₁` also lies in the `z`-coset. -/
lemma zcoset_mem_add (x0 x1 y0 y1 : Fin c → ℤ) (h0 : redHom Γ (x0 + y0) ∈ R39.toralSub L)
    (h1 : redHom Γ (x1 + y1) ∈ R39.toralSub L) :
    redHom Γ (x0 + x1 + (y0 + y1)) ∈ R39.toralSub L := by
  have e : x0 + x1 + (y0 + y1) = (x0 + y0) + (x1 + y1) := by abel
  rw [e, map_add]
  exact (R39.toralSub L).add_mem h0 h1

/-- The half-projection `π_a x` of an `S_a`-eigenvector: `x` if `S_a x = x`, else `0`. -/
def hpr (a : Fin r → ZMod 2) (x : Fin c → ℤ) : Fin c → ℤ :=
  if L.S a *ᵥ x = x then x else 0

/-- The class value `f_a(x)`: `1 + b_a(x)` if `S_a x = x`, `0` otherwise. -/
def fval (a : Fin r → ZMod 2) (x : Fin c → ℤ) : ℤ :=
  if L.S a *ᵥ x = x then 1 + R13.bitOf (phase L a x) else 0

lemma hpr_spec (a : Fin r → ZMod 2) (x : Fin c → ℤ)
    (hx : L.S a *ᵥ x = x ∨ L.S a *ᵥ x = -x) :
    x + L.S a *ᵥ x = (2 : ℤ) • hpr Γ L a x := by
  unfold hpr
  split_ifs with h
  · rw [h, two_smul]
  · rcases hx with h' | h'
    · exact absurd h' h
    · rw [h', smul_zero]; abel

/-- `Q_a(π_a x) ≡ 2 f_a(x) (mod 4)` for an odd eigenvector `x`. -/
lemma Qa_hpr (a : Fin r → ZMod 2) (x : Fin c → ℤ) (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) :
    (4 : ℤ) ∣ Qa Γ L a (hpr Γ L a x) - 2 * fval Γ L a x := by
  unfold Qa hpr fval
  split_ifs with h
  · obtain ⟨m, hm⟩ := R58.two_dvd_norm Γ x
    rw [hm] at hx4 ⊢
    have hmo : ¬ (2 : ℤ) ∣ m := fun ⟨n, hn⟩ => hx4 ⟨n, by rw [hn]; ring⟩
    obtain ⟨n, hn⟩ : ∃ n, m = 2 * n + 1 := by
      rcases Int.emod_two_eq_zero_or_one m with h0 | h1
      · exact absurd (Int.dvd_of_emod_eq_zero h0) hmo
      · exact ⟨m / 2, by omega⟩
    exact ⟨n, by rw [hn]; ring⟩
  · rw [R58.phase_zero_vec' Γ L a, R58.bitOf_zero', mulVec_zero, dotProduct_zero]
    simp

/-- **Same-class relation.** If `x, x'` are odd `S_a`-eigenvectors with `x + x' ∈ M`, then
`f_a(x) + f_a(x') + ⟨π_a x, π_a x'⟩ ≡ 0 (mod 2)`. -/
theorem class_value_congr (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (x x' : Fin c → ℤ) (hxx' : redHom Γ (x + x') ∈ R39.toralSub L)
    (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) (hx'4 : ¬ (4 : ℤ) ∣ x' ⬝ᵥ (Γ.G *ᵥ x'))
    (hx : L.S a *ᵥ x = x ∨ L.S a *ᵥ x = -x) (hx' : L.S a *ᵥ x' = x' ∨ L.S a *ᵥ x' = -x') :
    (2 : ℤ) ∣ fval Γ L a x + fval Γ L a x' + hpr Γ L a x ⬝ᵥ (Γ.G *ᵥ hpr Γ L a x') := by
  have h := coupling_pair Γ L F hT a x x' _ _ hxx' (hpr_spec Γ L a x hx) (hpr_spec Γ L a x' hx')
  obtain ⟨m1, hm1⟩ := Qa_hpr Γ L a x hx4
  obtain ⟨m2, hm2⟩ := Qa_hpr Γ L a x' hx'4
  obtain ⟨m3, hm3⟩ := h
  exact ⟨m3 - m1 - m2, by linarith⟩

/-- If moreover `⟨x, x'⟩` is even (e.g. `x, x'` lie in a Lagrangian `preLat U`), then
`f_a(x) ≡ f_a(x') (mod 2)`: **`f_a` is a class function**. -/
theorem class_value_eq (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (x x' : Fin c → ℤ) (hxx' : redHom Γ (x + x') ∈ R39.toralSub L)
    (hx4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x)) (hx'4 : ¬ (4 : ℤ) ∣ x' ⬝ᵥ (Γ.G *ᵥ x'))
    (hx : L.S a *ᵥ x = x ∨ L.S a *ᵥ x = -x) (hx' : L.S a *ᵥ x' = x' ∨ L.S a *ᵥ x' = -x')
    (heven : (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x')) :
    (2 : ℤ) ∣ fval Γ L a x - fval Γ L a x' := by
  have h := class_value_congr Γ L F hT a x x' hxx' hx4 hx'4 hx hx'
  have h2 : (2 : ℤ) ∣ hpr Γ L a x ⬝ᵥ (Γ.G *ᵥ hpr Γ L a x') := by
    unfold hpr
    split_ifs <;> simp [heven]
  have e : fval Γ L a x - fval Γ L a x' = (fval Γ L a x + fval Γ L a x' +
      hpr Γ L a x ⬝ᵥ (Γ.G *ᵥ hpr Γ L a x')) - hpr Γ L a x ⬝ᵥ (Γ.G *ᵥ hpr Γ L a x') -
      2 * fval Γ L a x' := by ring
  rw [e]
  exact dvd_sub (dvd_sub h h2) (dvd_mul_right _ _)

/-- **The `z`-coset bit identity.** Let `x₀` (class `y₀`) and `x₁` (class `y₁`) be odd
`S_a`-eigenvectors and let `w` lie in the `z`-coset (`w + y₀ + y₁ ∈ M`) with
`w + S_a w = 2q`. Then
`4 ∣ 2 f_a(x₀) + 2 f_a(x₁) + 2⟨π_a x₀, π_a x₁⟩ + Q_a(q) + 2⟨π_a x₀ + π_a x₁, q⟩`. -/
theorem zcoset_bit_identity (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (x0 x1 y0 y1 w q : Fin c → ℤ)
    (h0 : redHom Γ (x0 + y0) ∈ R39.toralSub L) (h1 : redHom Γ (x1 + y1) ∈ R39.toralSub L)
    (hz : redHom Γ (w + (y0 + y1)) ∈ R39.toralSub L) (hq : w + L.S a *ᵥ w = (2 : ℤ) • q)
    (hx04 : ¬ (4 : ℤ) ∣ x0 ⬝ᵥ (Γ.G *ᵥ x0)) (hx14 : ¬ (4 : ℤ) ∣ x1 ⬝ᵥ (Γ.G *ᵥ x1))
    (hx0 : L.S a *ᵥ x0 = x0 ∨ L.S a *ᵥ x0 = -x0) (hx1 : L.S a *ᵥ x1 = x1 ∨ L.S a *ᵥ x1 = -x1) :
    (4 : ℤ) ∣ 2 * fval Γ L a x0 + 2 * fval Γ L a x1 +
      2 * (hpr Γ L a x0 ⬝ᵥ (Γ.G *ᵥ hpr Γ L a x1)) + Qa Γ L a q +
      2 * ((hpr Γ L a x0 + hpr Γ L a x1) ⬝ᵥ (Γ.G *ᵥ q)) := by
  have hv : (x0 + x1) + L.S a *ᵥ (x0 + x1) = (2 : ℤ) • (hpr Γ L a x0 + hpr Γ L a x1) := by
    rw [Matrix.mulVec_add, smul_add, ← hpr_spec Γ L a x0 hx0, ← hpr_spec Γ L a x1 hx1]; abel
  have hvw : redHom Γ ((x0 + x1) + w) ∈ R39.toralSub L := by
    have e : (x0 + x1) + w = (x0 + x1 + (y0 + y1)) + (w + (y0 + y1)) - (2 : ℤ) • (y0 + y1) := by
      rw [two_smul]; abel
    rw [e, map_sub, map_add, redHom_two_smul, sub_zero]
    exact (R39.toralSub L).add_mem (zcoset_mem_add Γ L x0 x1 y0 y1 h0 h1) hz
  have hc := coupling_pair Γ L F hT a _ w _ q hvw hv hq
  have hfix0 : L.S a *ᵥ hpr Γ L a x0 = hpr Γ L a x0 := R58.half_fixed Γ L a x0 _ (hpr_spec Γ L a x0 hx0)
  have hfix1 : L.S a *ᵥ hpr Γ L a x1 = hpr Γ L a x1 := R58.half_fixed Γ L a x1 _ (hpr_spec Γ L a x1 hx1)
  have hadd := Qa_add_fixed Γ L a _ _ hfix0 hfix1
  obtain ⟨m0, hm0⟩ := Qa_hpr Γ L a x0 hx04
  obtain ⟨m1, hm1⟩ := Qa_hpr Γ L a x1 hx14
  obtain ⟨m2, hm2⟩ := hadd
  obtain ⟨m3, hm3⟩ := hc
  exact ⟨m3 - m2 - m0 - m1, by linarith⟩

/-- In a Lagrangian `preLat U` all cross terms are even, so the identity becomes
`4 ∣ 2 f_a(x₀) + 2 f_a(x₁) + Q_a(π_a w)`: the class value `f_a` is **additive on `U/T`**
(`f_a(z) = f_a(y₀) + f_a(y₁)`), i.e. `β_a(y₀, y₁) = 0` in the bit identity. -/
theorem zcoset_bit_identity_lagrangian (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    (a : Fin r → ZMod 2) (x0 x1 y0 y1 w q : Fin c → ℤ)
    (hx0U : redHom Γ x0 ∈ U) (hx1U : redHom Γ x1 ∈ U) (hqU : redHom Γ q ∈ U)
    (h0 : redHom Γ (x0 + y0) ∈ R39.toralSub L) (h1 : redHom Γ (x1 + y1) ∈ R39.toralSub L)
    (hz : redHom Γ (w + (y0 + y1)) ∈ R39.toralSub L) (hq : w + L.S a *ᵥ w = (2 : ℤ) • q)
    (hx04 : ¬ (4 : ℤ) ∣ x0 ⬝ᵥ (Γ.G *ᵥ x0)) (hx14 : ¬ (4 : ℤ) ∣ x1 ⬝ᵥ (Γ.G *ᵥ x1))
    (hx0 : L.S a *ᵥ x0 = x0 ∨ L.S a *ᵥ x0 = -x0) (hx1 : L.S a *ᵥ x1 = x1 ∨ L.S a *ᵥ x1 = -x1) :
    (4 : ℤ) ∣ 2 * fval Γ L a x0 + 2 * fval Γ L a x1 + Qa Γ L a q := by
  have hiso : ∀ v v', redHom Γ v ∈ U → redHom Γ v' ∈ U → (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v') := by
    intro v v' hv hv'
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [cast_dot_eq_bform]
    have hw' : redHom Γ v' ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hv'
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
    exact hw' _ hv
  have hprU : ∀ x, redHom Γ x ∈ U → redHom Γ (hpr Γ L a x) ∈ U := by
    intro x hx
    unfold hpr; split_ifs
    · exact hx
    · rw [map_zero]; exact U.zero_mem
  have h := zcoset_bit_identity Γ L F hT a x0 x1 y0 y1 w q h0 h1 hz hq hx04 hx14 hx0 hx1
  obtain ⟨n1, hn1⟩ := hiso _ _ (hprU x0 hx0U) (hprU x1 hx1U)
  obtain ⟨n2, hn2⟩ := hiso _ _ (by rw [map_add]; exact U.add_mem (hprU x0 hx0U) (hprU x1 hx1U)) hqU
  rw [hn1, hn2] at h
  obtain ⟨m, hm⟩ := h
  exact ⟨m - n1 - n2, by linarith⟩

end ZCoset

/-! ### (G2): the alternating obstruction for eigenvector generators -/

section G2

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- The obstruction vanishes on an eigenvector: if `S_a v = ±v` and `⟨v, w⟩` is even, then
`4 ∣ ⟨v + S_a v, w⟩`. -/
lemma obstruction_eigen (a : Fin r → ZMod 2) (v w : Fin c → ℤ)
    (hv : L.S a *ᵥ v = v ∨ L.S a *ᵥ v = -v) (hvw : (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w)) :
    (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) := by
  rcases hv with h | h
  · rw [h, add_dotProduct]
    obtain ⟨m, hm⟩ := hvw
    exact ⟨m, by rw [hm]; ring⟩
  · rw [h, add_neg_cancel, zero_dotProduct]
    exact dvd_zero _

lemma two_dvd_of_mem (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (v w : Fin c → ℤ)
    (hv : redHom Γ v ∈ U) (hw : redHom Γ w ∈ U) : (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
  rw [cast_dot_eq_bform]
  have hw' : redHom Γ w ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hw
  rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
  exact hw' _ hv

/-- **(G2) for eigenvector generators.** Let `U^⊥ = U` with `U = T ⊔ span{G xᵢ mod 2}`, where
every `xᵢ` is a simultaneous eigenvector of `S(A)`, and suppose `π_a(M) ⊆ preLat U`. Then
`preLat U` is stable under `(1 + S_a)/2`. (Any deficiency; at `δ = 2` take the two odd class
representatives.) -/
theorem stable_of_eigen_gens (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) {m : ℕ} (x : Fin m → Fin c → ℤ)
    (hU : U = R39.toralSub L ⊔ Submodule.span (ZMod 2) (Set.range (fun i => redHom Γ (x i))))
    (heig : ∀ i g, L.S g *ᵥ x i = x i ∨ L.S g *ᵥ x i = -x i)
    (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) :
    ∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
  have hxU : ∀ i, redHom Γ (x i) ∈ U := fun i => by
    rw [hU]
    exact Submodule.mem_sup_right (Submodule.subset_span ⟨i, rfl⟩)
  refine stable_of_gens Γ L U hUorth x hU a hclass (fun i j => ?_)
  exact obstruction_eigen Γ L a (x i) (x j) (heig i a)
    (two_dvd_of_mem Γ U hUorth _ _ (hxU i) (hxU j))

/-- The obstruction depends only on the class modulo `M` of its left argument. -/
lemma obstruction_congr (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (v v' w : Fin c → ℤ) (hvv' : redHom Γ (v + v') ∈ R39.toralSub L) (hw : redHom Γ w ∈ U) :
    (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) + (v' + L.S a *ᵥ v') ⬝ᵥ (Γ.G *ᵥ w) := by
  have h := four_dvd_of_left_mem_M Γ L U hUorth a hclass (v + v') w hvv' hw
  have e : (v + v' + L.S a *ᵥ (v + v')) ⬝ᵥ (Γ.G *ᵥ w) =
      (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) + (v' + L.S a *ᵥ v') ⬝ᵥ (Γ.G *ᵥ w) := by
    rw [Matrix.mulVec_add, ← add_dotProduct]; congr 1; abel
  rwa [e] at h

/-- Membership in `T ⊔ span{G y₀, G y₁ mod 2}`, coordinatewise. -/
lemma mem_sup_two (y0 y1 : Fin c → ℤ) (v : Fin c → ℤ)
    (hv : redHom Γ v ∈ R39.toralSub L ⊔ Submodule.span (ZMod 2)
      (Set.range (fun i => redHom Γ (![y0, y1] i)))) :
    ∃ t ∈ R39.toralSub L, ∃ g0 g1 : ZMod 2,
      redHom Γ v = t + g0 • redHom Γ y0 + g1 • redHom Γ y1 := by
  obtain ⟨t, ht, s, hs, hts⟩ := Submodule.mem_sup.1 hv
  obtain ⟨g, rfl⟩ := (Submodule.mem_span_range_iff_exists_fun (ZMod 2)).1 hs
  refine ⟨t, ht, g 0, g 1, ?_⟩
  rw [← hts, Fin.sum_univ_two]
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one]
  abel

/-- **`β_a = 0` iff an eigenvector lies outside `M` (deficiency two).** Let `U^⊥ = U`,
`U = T ⊔ span{G y₀, G y₁ mod 2}` with `y₀ ∉ M`, and `π_a(M) ⊆ preLat U`. Then
`4 ∣ ⟨y₀ + S_a y₀, y₁⟩` (the single obstruction bit `β_a(y₀, y₁)` vanishes, equivalently
`preLat U` is `π_a`-stable) if and only if some `S_a`-eigenvector `v ∈ preLat U` lies outside `M`,
i.e. in one of the classes `y₀`, `y₁`, `y₀ + y₁`. -/
theorem beta_zero_iff_eigen (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (y0 y1 : Fin c → ℤ)
    (hU : U = R39.toralSub L ⊔ Submodule.span (ZMod 2)
      (Set.range (fun i => redHom Γ (![y0, y1] i))))
    (hy0 : redHom Γ y0 ∉ R39.toralSub L)
    (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) :
    (4 : ℤ) ∣ (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y1) ↔
      ∃ v, redHom Γ v ∈ U ∧ redHom Γ v ∉ R39.toralSub L ∧
        (L.S a *ᵥ v = v ∨ L.S a *ᵥ v = -v) := by
  have hyU : ∀ i, redHom Γ (![y0, y1] i) ∈ U := fun i => by
    rw [hU]
    exact Submodule.mem_sup_right (Submodule.subset_span ⟨i, rfl⟩)
  have hy0U : redHom Γ y0 ∈ U := hyU 0
  have hy1U : redHom Γ y1 ∈ U := hyU 1
  have hself := four_dvd_self Γ L U hUorth a hclass
  have hsymm := obstruction_symm Γ L a
  constructor
  · intro h4
    have hpair : ∀ i j, (4 : ℤ) ∣ (![y0, y1] i + L.S a *ᵥ ![y0, y1] i) ⬝ᵥ
        (Γ.G *ᵥ ![y0, y1] j) := by
      intro i j
      fin_cases i <;> fin_cases j
      · exact hself y0 hy0U
      · exact h4
      · show (4 : ℤ) ∣ (y1 + L.S a *ᵥ y1) ⬝ᵥ (Γ.G *ᵥ y0)
        rw [← hsymm]; exact h4
      · exact hself y1 hy1U
    have hst := stable_of_gens Γ L U hUorth ![y0, y1] hU a hclass hpair
    obtain ⟨p, hp, he⟩ := hst y0 hy0U
    have hpfix : L.S a *ᵥ p = p := R58.half_fixed Γ L a y0 p he
    by_cases hpT : redHom Γ p ∈ R39.toralSub L
    · refine ⟨p - y0, ?_, ?_, Or.inr ?_⟩
      · rw [map_sub]; exact U.sub_mem hp hy0U
      · intro hT'
        apply hy0
        have e : y0 = p - (p - y0) := by abel
        rw [e, map_sub]; exact (R39.toralSub L).sub_mem hpT hT'
      · have e : L.S a *ᵥ (p - y0) = p - L.S a *ᵥ y0 := by rw [Matrix.mulVec_sub, hpfix]
        rw [e]
        have : L.S a *ᵥ y0 = (2 : ℤ) • p - y0 := by rw [← he]; abel
        rw [this, two_smul]; abel
    · exact ⟨p, hp, hpT, Or.inl hpfix⟩
  · rintro ⟨v, hvU, hvT, hv⟩
    have hvU' := hvU
    rw [hU] at hvU'
    obtain ⟨t, ht, g0, g1, hvg⟩ := mem_sup_two Γ L y0 y1 v hvU'
    have hE : ∀ w, redHom Γ w ∈ U → (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) :=
      fun w hw => obstruction_eigen Γ L a v w hv (two_dvd_of_mem Γ U hUorth v w hvU hw)
    have h22 : ∀ u : Fin c → ZMod 2, u + u = 0 := R62.vec2_add_self
    rcases R70.zmod2_cases g0 with rfl | rfl <;> rcases R70.zmod2_cases g1 with rfl | rfl
    · exfalso; apply hvT; rw [hvg]; simpa using ht
    · -- `v ≡ y₁`
      have hc : redHom Γ (v + y1) ∈ R39.toralSub L := by
        rw [map_add, hvg]
        simp only [zero_smul, add_zero, one_smul]
        rw [add_assoc, h22, add_zero]; exact ht
      have h1 := obstruction_congr Γ L U hUorth a hclass v y1 y0 hc hy0U
      rw [hsymm y0 y1]
      have h2 := hE y0 hy0U
      have := dvd_sub h1 h2
      simpa using this
    · -- `v ≡ y₀`
      have hc : redHom Γ (v + y0) ∈ R39.toralSub L := by
        rw [map_add, hvg]
        simp only [zero_smul, add_zero, one_smul]
        rw [add_assoc, h22, add_zero]; exact ht
      have h1 := obstruction_congr Γ L U hUorth a hclass v y0 y1 hc hy1U
      have h2 := hE y1 hy1U
      have := dvd_sub h1 h2
      simpa using this
    · -- `v ≡ y₀ + y₁`
      have hc : redHom Γ (v + (y0 + y1)) ∈ R39.toralSub L := by
        rw [map_add, map_add, hvg]
        simp only [one_smul]
        have e : t + redHom Γ y0 + redHom Γ y1 + (redHom Γ y0 + redHom Γ y1) =
            t + (redHom Γ y0 + redHom Γ y0) + (redHom Γ y1 + redHom Γ y1) := by abel
        rw [e, h22, h22, add_zero, add_zero]; exact ht
      have h1 := obstruction_congr Γ L U hUorth a hclass v (y0 + y1) y0 hc hy0U
      have h2 := hE y0 hy0U
      have h3 := hself y0 hy0U
      have e : (y0 + y1 + L.S a *ᵥ (y0 + y1)) ⬝ᵥ (Γ.G *ᵥ y0) =
          (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y0) + (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y1) := by
        rw [hsymm y0 y1, Matrix.mulVec_add, ← add_dotProduct]; congr 1; abel
      rw [e] at h1
      have h4 := dvd_sub (dvd_sub h1 h2) h3
      have e2 : (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ y0) + ((y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y0) +
          (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y1)) - (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ y0) -
          (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y0) = (y0 + L.S a *ᵥ y0) ⬝ᵥ (Γ.G *ᵥ y1) := by ring
      rwa [e2] at h4

end G2

end R71
end B905.LatticeL
