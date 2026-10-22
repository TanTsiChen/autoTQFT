import B905L_R58_E8Example


/-!
# Round 59 (part 1): cross terms between half-projections, and the `F₂` structure

Notation: `⟨x, y⟩ = xᵀ G y`; for a toral element `k` (`S_k = 1`) with lattice vector `v`
(`G v = τ_k`) and any element `a`, the half-projection is `p_a = (v + S_a v)/2`
(`R58.toral_half_exists`).

* **`cross_identity`** (pure algebra, no type-zero input): for any `a, b`,
  `2 ⟨p_a, p_b⟩ = ⟨p_a, p_a⟩ + ⟨p_b, p_b⟩ + ⟨p_{a+b}, p_{a+b}⟩ − ⟨v, v⟩`.
* **`cross_term_congr`**: if `a, b, a+b, k, k+a, k+b, k+a+b` have type zero then
  `⟨p_a, p_b⟩ ≡ b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b}) (mod 2)`
  (`R58.typeZero_coset_iff` applied three times, plus type zero of `k`).
* **`half_add_mod`**: `k ↦ p_a(k)` is additive modulo `(1 + S_a)Λ`.
* **`two_dvd_inner_of_image`, `image_of_two_dvd_inner`**: for a fixed vector `x`,
  `x ∈ (1 + S_a)Λ ⟺ ⟨x, y⟩ ∈ 2ℤ` for every fixed `y`.  So the form `⟨·,·⟩ mod 2` is well
  defined and **nondegenerate** on `V_a = Λ^{S_a} / (1 + S_a)Λ`.
-/

open Matrix

namespace B905.LatticeL
namespace R59

open K11 R13 R15 R16 R20 R21 R33 R39 R57 R58

variable {c r : ℕ}

/-! ### The cross identity -/

/-- `4 ⟨p, q⟩ = ⟨2p, 2q⟩`. -/
lemma inner_two_smul (Γ : GramData c) (p q : Fin c → ℤ) :
    ((2 : ℤ) • p) ⬝ᵥ (Γ.G *ᵥ ((2 : ℤ) • q)) = 4 * (p ⬝ᵥ (Γ.G *ᵥ q)) := by
  rw [Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]; ring

/-- `⟨v + S_a v, v + S_b v⟩ = ⟨v,v⟩ + ⟨v,S_a v⟩ + ⟨v,S_b v⟩ + ⟨v, S_{a+b} v⟩`. -/
lemma inner_sum_pair (Γ : GramData c) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (v : Fin c → ℤ) :
    (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v + L.S b *ᵥ v)) =
      v ⬝ᵥ (Γ.G *ᵥ v) + v ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ v)) + v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) +
        v ⬝ᵥ (Γ.G *ᵥ (L.S (a + b) *ᵥ v)) := by
  have h1 : (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ v) = v ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ v)) := inner_S_swap Γ L a v v
  have h2 : (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v)) = v ⬝ᵥ (Γ.G *ᵥ (L.S (a + b) *ᵥ v)) := by
    rw [inner_S_swap Γ L a v (L.S b *ᵥ v), L.S_add, ← Matrix.mulVec_mulVec]
  simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
  rw [h1, h2]
  ring

/-- **The cross identity.**  If `v + S_x v = 2 p_x` for `x = a, b, a + b`, then
`2 ⟨p_a, p_b⟩ = ⟨p_a,p_a⟩ + ⟨p_b,p_b⟩ + ⟨p_{a+b},p_{a+b}⟩ − ⟨v,v⟩`. -/
theorem cross_identity (Γ : GramData c) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa)
    (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb) (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    2 * (pa ⬝ᵥ (Γ.G *ᵥ pb)) = pa ⬝ᵥ (Γ.G *ᵥ pa) + pb ⬝ᵥ (Γ.G *ᵥ pb) +
      pab ⬝ᵥ (Γ.G *ᵥ pab) - v ⬝ᵥ (Γ.G *ᵥ v) := by
  have eab := inner_sum_pair Γ L a b v
  have eaa := inner_sum_pair Γ L a a v
  have ebb := inner_sum_pair Γ L b b v
  have exx := inner_sum_pair Γ L (a + b) (a + b) v
  rw [vadd_self_zero, L.S_zero, Matrix.one_mulVec] at eaa ebb exx
  rw [ha, hb, inner_two_smul] at eab
  rw [ha, inner_two_smul] at eaa
  rw [hb, inner_two_smul] at ebb
  rw [hab, inner_two_smul] at exx
  linarith

/-! ### The cross-term congruence -/

/-- Type zero of a toral element forces `4 ∣ ⟨v, v⟩`. -/
lemma four_dvd_norm_toral (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (hkT : TypeZero F k) :
    (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
  have hp : v + L.S 0 *ᵥ v = (2 : ℤ) • v := by rw [L.S_zero, Matrix.one_mulVec, two_smul]
  have h := (typeZero_coset_iff Γ L F 0 k hk v hv v hp (typeZero_zero Γ L F)).1
    (by rw [add_zero]; exact hkT)
  rw [phase_zero_elem, bitOf_zero', mul_zero, add_zero] at h
  exact h

/-- **The cross-term congruence.**  Let `k` be toral with lattice vector `v` and let
`p_x = (v + S_x v)/2` for `x = a, b, a + b`.  If `a, b, a + b, k, k + a, k + b, k + (a + b)` all
have type zero, then `⟨p_a, p_b⟩ ≡ b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b}) (mod 2)`. -/
theorem cross_term_congr (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a b k : Fin r → ZMod 2) (hk : L.S k = 1) (v pa pb pab : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i))
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab)
    (hTa : TypeZero F a) (hTb : TypeZero F b) (hTab : TypeZero F (a + b))
    (hTk : TypeZero F k) (hTka : TypeZero F (k + a)) (hTkb : TypeZero F (k + b))
    (hTkab : TypeZero F (k + (a + b))) :
    (2 : ℤ) ∣ pa ⬝ᵥ (Γ.G *ᵥ pb) -
      (bitOf (phase L a pa) + bitOf (phase L b pb) + bitOf (phase L (a + b) pab)) := by
  obtain ⟨m1, h1⟩ := (typeZero_coset_iff Γ L F a k hk v hv pa ha hTa).1 hTka
  obtain ⟨m2, h2⟩ := (typeZero_coset_iff Γ L F b k hk v hv pb hb hTb).1 hTkb
  obtain ⟨m3, h3⟩ := (typeZero_coset_iff Γ L F (a + b) k hk v hv pab hab hTab).1 hTkab
  obtain ⟨m0, h0⟩ := four_dvd_norm_toral Γ L F k hk v hv hTk
  have e := cross_identity Γ L a b v pa pb pab ha hb hab
  refine ⟨(m1 + m2 + m3 - m0) - (bitOf (phase L a pa) + bitOf (phase L b pb) +
    bitOf (phase L (a + b) pab)), ?_⟩
  linarith

/-- The cross-term congruence when every nonzero element has type zero. -/
theorem cross_term_congr_of_all (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b k : Fin r → ZMod 2) (hk : L.S k = 1)
    (v pa pb pab : Fin c → ℤ) (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i))
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    (2 : ℤ) ∣ pa ⬝ᵥ (Γ.G *ᵥ pb) -
      (bitOf (phase L a pa) + bitOf (phase L b pb) + bitOf (phase L (a + b) pab)) := by
  have hT' : ∀ x, TypeZero F x := fun x => by
    by_cases hx : x = 0
    · subst hx; exact typeZero_zero Γ L F
    · exact hT x hx
  exact cross_term_congr Γ L F a b k hk v pa pb pab hv ha hb hab (hT' _) (hT' _) (hT' _)
    (hT' _) (hT' _) (hT' _) (hT' _)

/-! ### Additivity modulo `(1 + S_a)Λ` -/

/-- **The half-projection is additive modulo `(1 + S_a)Λ`.**  If `k, k'` are toral with lattice
vectors `v, v'`, `v''` is the lattice vector of `k + k'`, and `p, p', p''` are the corresponding
half-projections for `a`, then `p'' = p + p' + (z + S_a z)` for some lattice vector `z`. -/
theorem half_add_mod (Γ : GramData c) (L : LiftedAction Γ.G r) (a k k' : Fin r → ZMod 2)
    (hk : L.S k = 1) (hk' : L.S k' = 1) (v v' v'' p p' p'' : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (hv' : Γ.G *ᵥ v' = fun i => topBit (L.t k' i))
    (hv'' : Γ.G *ᵥ v'' = fun i => topBit (L.t (k + k') i))
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) (hp' : v' + L.S a *ᵥ v' = (2 : ℤ) • p')
    (hp'' : v'' + L.S a *ᵥ v'' = (2 : ℤ) • p'') :
    ∃ z : Fin c → ℤ, p'' = p + p' + (z + L.S a *ᵥ z) := by
  obtain ⟨z, hz⟩ := toral_vec_add Γ L k k' hk hk' v v' v'' hv hv' hv''
  refine ⟨z, ?_⟩
  apply vec_cancel_two
  rw [← hp'', hz, smul_add, smul_add, ← hp, ← hp']
  simp only [Matrix.mulVec_add, Matrix.mulVec_smul, smul_add]
  abel

/-- The half-projection of a toral element is uniquely determined (no choice involved):
`G` is invertible, so `v` is determined by `τ_k`, and `p` by `v`. -/
lemma half_unique (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (v p q : Fin c → ℤ) (hp : v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hq : v + L.S a *ᵥ v = (2 : ℤ) • q) : p = q :=
  vec_cancel_two (hp.symm.trans hq)

/-! ### The form `⟨·,·⟩ mod 2` on `Λ^{S_a} / (1 + S_a)Λ` -/

/-- **Well-definedness**: a fixed vector pairs evenly with `(1 + S_a)Λ`. -/
theorem two_dvd_inner_of_image (Γ : GramData c) (L : LiftedAction Γ.G r)
    (a : Fin r → ZMod 2) (x z : Fin c → ℤ) (hx : L.S a *ᵥ x = x) :
    (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ (z + L.S a *ᵥ z)) := by
  have h : x ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ z)) = x ⬝ᵥ (Γ.G *ᵥ z) := by
    rw [← inner_S_swap Γ L a x z, hx]
  refine ⟨x ⬝ᵥ (Γ.G *ᵥ z), ?_⟩
  rw [Matrix.mulVec_add, dotProduct_add, h]; ring

/-- `(1 + S_a)Λ` consists of fixed vectors. -/
lemma image_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) (z : Fin c → ℤ) :
    L.S a *ᵥ (z + L.S a *ᵥ z) = z + L.S a *ᵥ z := by
  rw [Matrix.mulVec_add, Matrix.mulVec_mulVec, S_invol L a, Matrix.one_mulVec, add_comm]

/-- **Nondegeneracy**: a fixed vector that pairs evenly with every fixed vector lies in
`(1 + S_a)Λ`.  (Uses unimodularity of `G` and saturation of the fixed lattice.) -/
theorem image_of_two_dvd_inner (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (x : Fin c → ℤ) (hx : L.S a *ᵥ x = x)
    (h2 : ∀ y, L.S a *ᵥ y = y → (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ y)) :
    ∃ z : Fin c → ℤ, x = z + L.S a *ᵥ z := by
  have hSS : L.S a * L.S a = 1 := S_invol L a
  obtain ⟨ξ, rfl⟩ := F.U_spans a x (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx, sub_self])
  -- `Uᵀ G x = 2 z'`
  have hcol : ∀ j, (2 : ℤ) ∣ ((F.U a)ᵀ *ᵥ (Γ.G *ᵥ (F.U a *ᵥ ξ))) j := by
    intro j
    have hfixj : L.S a *ᵥ (F.U a *ᵥ Pi.single j 1) = F.U a *ᵥ Pi.single j 1 := by
      have h := congrArg (fun M => M *ᵥ (Pi.single j 1 : Fin (F.d a) → ℤ)) (F.U_fixed a)
      simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
      rw [Matrix.mulVec_mulVec]
      exact sub_eq_zero.1 h
    have h := h2 _ hfixj
    rw [inner_comm Γ] at h
    have e : (F.U a *ᵥ Pi.single j 1) ⬝ᵥ (Γ.G *ᵥ (F.U a *ᵥ ξ)) =
        ((F.U a)ᵀ *ᵥ (Γ.G *ᵥ (F.U a *ᵥ ξ))) j := by
      rw [mulVec_single_one_eq]
      simp [Matrix.mulVec, dotProduct, Matrix.transpose_apply]
    rw [e] at h
    exact h
  choose z' hz' using hcol
  obtain ⟨w, hw⟩ := exists_dual_preimage Γ (L.S a) (F.U a) (F.U_fixed a) (F.U_spans a)
    (F.U_indep a) z'
  obtain ⟨η, hη⟩ := exists_fixed_coords (L.S a) hSS (F.U a) (F.U_spans a) w
  have hc := fixed_coords Γ (L.S a) (L.isometry a) hSS (F.U a) (F.U_fixed a) η w hη
  rw [hw] at hc
  -- `H η = 2 z' = Uᵀ G U ξ = H ξ`
  have hH : R11.Hfix F a *ᵥ η = R11.Hfix F a *ᵥ ξ := by
    rw [hc]
    funext j
    rw [Pi.smul_apply, smul_eq_mul, ← hz' j, R11.Hfix, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec]
  obtain ⟨A, -, hAH, -, -, -⟩ := R11.exists_twoInv Γ L F a
  have h2η : (2 : ℤ) • η = (2 : ℤ) • ξ := by
    have := congrArg (fun y => A *ᵥ y) hH
    simp only [Matrix.mulVec_mulVec, hAH, Matrix.smul_mulVec, Matrix.one_mulVec] at this
    exact this
  have hηξ : η = ξ := vec_cancel_two h2η
  exact ⟨w, by rw [← hη, hηξ]⟩

end R59
end B905.LatticeL
