import B905L_R65_Lagrangian


/-!
# Round 65 (part 2): when is a Lagrangian overlattice of `M` half-projector stable?

Let `U ⊆ F₂^c` with `U^⊥ = U` (so `preLat U` is 2-self-dual) and suppose all half-projection
classes of `M` lie in `U` (`π_a(M) ⊆ preLat U`). For `δ = 1` this already forces stability
(R64, `lineSub_stable_even`). For `δ ≥ 2` it does not in general: the obstruction is the form
`β_a(v, w) = ⟨v + S_a v, w⟩ / 2 (mod 2)` on `preLat U / M ≅ U/T`, which is symmetric
(`obstruction_symm`), vanishes as soon as one argument lies in `M` (`four_dvd_of_left_mem_M`)
and on the diagonal (`four_dvd_self`), so it is an alternating form on `U/T`.

* `stable_iff_four_dvd`: `preLat U` is `π_a`-stable iff `4 ∣ ⟨v + S_a v, w⟩` on `preLat U`.
* **`stable_of_gens`**: if `U = T ⊔ span{y_i}`, the classes of `M` lie in `U` and
  `4 ∣ ⟨y_i + S_a y_i, y_j⟩` for all `i, j`, then `preLat U` is `π_a`-stable.
* **`L_of_lagrangian_gens`**: Statement L in that situation, given at most `j` odd classes with
  `2 j ≤ δ + 1`.
-/

open Matrix

namespace B905.LatticeL
namespace R65

open K11 R63 R64

variable {c r : ℕ}

section Stable

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- The obstruction pairing is symmetric: `⟨v + S v, w⟩ = ⟨w + S w, v⟩`. -/
lemma obstruction_symm (a : Fin r → ZMod 2) (v w : Fin c → ℤ) :
    (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) = (w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ v) := by
  rw [add_dotProduct, add_dotProduct, R58.inner_S_swap Γ L a w v,
    R57.inner_comm Γ w (L.S a *ᵥ v), R57.inner_comm Γ w v]

/-- **Stability criterion.** If `U^⊥ = U`, then `preLat U` is stable under `(1 + S_a)/2` iff
`4 ∣ ⟨v + S_a v, w⟩` for all `v, w ∈ preLat U`. -/
theorem stable_iff_four_dvd (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (a : Fin r → ZMod 2) :
    (∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) ↔
      ∀ v w, redHom Γ v ∈ U → redHom Γ w ∈ U →
        (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) := by
  have hiso : ∀ v w, redHom Γ v ∈ U → redHom Γ w ∈ U → (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w hv hw
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [cast_dot_eq_bform]
    have hw' : redHom Γ w ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
    exact hw' _ hv
  constructor
  · intro h v w hv hw
    obtain ⟨p, hp, he⟩ := h v hv
    obtain ⟨q, hq⟩ := hiso p w hp hw
    rw [he, smul_dotProduct, smul_eq_mul, hq]
    exact ⟨q, by ring⟩
  · intro h4 v hv
    have hred0 : redHom Γ (v + L.S a *ᵥ v) = 0 := by
      funext i
      have h := h4 v ((2 : ℤ) • Pi.single i 1) hv (by rw [redHom_two_smul]; exact U.zero_mem)
      rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, dot_single_eq] at h
      have h2 : (2 : ℤ) ∣ (Γ.G *ᵥ (v + L.S a *ᵥ v)) i := by
        obtain ⟨q, hq⟩ := h
        exact ⟨q, by linarith⟩
      rw [redHom_apply]
      exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h2
    obtain ⟨p, hp⟩ := eq_two_smul_of_redHom_zero Γ _ hred0
    refine ⟨p, ?_, hp⟩
    rw [← hUorth, LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    obtain ⟨x, rfl⟩ := redHom_surjective Γ u
    show bform Γ (redHom Γ x) (redHom Γ p) = 0
    rw [← cast_dot_eq_bform, ZMod.intCast_zmod_eq_zero_iff_dvd, dot_G_comm]
    obtain ⟨q, hq⟩ := h4 v x hv hu
    rw [hp, smul_dotProduct, smul_eq_mul] at hq
    exact ⟨q, by push_cast; linarith⟩

/-- If the half-projection of `v ∈ M` lies in `preLat U` (with `U ≤ U^⊥`), then
`4 ∣ ⟨v + S_a v, w⟩` for every `w ∈ preLat U`. -/
lemma four_dvd_of_left_mem_M (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (v w : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L) (hw : redHom Γ w ∈ U) :
    (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) := by
  obtain ⟨p, hp, he⟩ := hclass v hv
  have h2 : (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ w) := by
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [cast_dot_eq_bform]
    have hw' : redHom Γ w ∈ (bform Γ).orthogonal U := by rw [hUorth]; exact hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw'
    exact hw' _ hp
  obtain ⟨q, hq⟩ := h2
  rw [he, smul_dotProduct, smul_eq_mul, hq]
  exact ⟨q, by ring⟩

/-- If all half-projection classes of `M` lie in `U`, then `v + S_a v ∈ 2ℤ^c` for every
`v ∈ preLat U`. -/
lemma red_add_S_eq_zero (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (v : Fin c → ℤ) (hv : redHom Γ v ∈ U) : redHom Γ (v + L.S a *ᵥ v) = 0 := by
  funext i
  have hm : redHom Γ ((2 : ℤ) • Pi.single i (1 : ℤ)) ∈ R39.toralSub L := by
    rw [redHom_two_smul]; exact (R39.toralSub L).zero_mem
  have h := four_dvd_of_left_mem_M Γ L U hUorth a hclass _ v hm hv
  rw [obstruction_symm Γ L a, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul,
    dot_single_eq] at h
  have h2 : (2 : ℤ) ∣ (Γ.G *ᵥ (v + L.S a *ᵥ v)) i := by
    obtain ⟨q, hq⟩ := h
    exact ⟨q, by linarith⟩
  rw [redHom_apply]
  exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 h2

/-- The obstruction vanishes on the diagonal: `4 ∣ ⟨v + S_a v, v⟩` for `v ∈ preLat U`. -/
lemma four_dvd_self (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (v : Fin c → ℤ) (hv : redHom Γ v ∈ U) :
    (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ v) := by
  obtain ⟨p, hp⟩ := eq_two_smul_of_redHom_zero Γ _ (red_add_S_eq_zero Γ L U hUorth a hclass v hv)
  have hfix : L.S a *ᵥ p = p := R58.half_fixed Γ L a v p hp
  have hy' : v = (2 : ℤ) • p - L.S a *ᵥ v := by rw [← hp]; abel
  have e : p ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ v)) = p ⬝ᵥ (Γ.G *ᵥ v) := by
    rw [← R58.inner_S_swap Γ L a p v, hfix]
  have e2 : p ⬝ᵥ (Γ.G *ᵥ v) = 2 * (p ⬝ᵥ (Γ.G *ᵥ p)) - p ⬝ᵥ (Γ.G *ᵥ v) := by
    conv_lhs => rw [hy']
    rw [Matrix.mulVec_sub, dotProduct_sub, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul, e]
  obtain ⟨q, hq⟩ := R58.two_dvd_norm Γ p
  rw [hp, smul_dotProduct, smul_eq_mul]
  exact ⟨q, by linarith⟩

/-- Descent along `U = T ⊔ span{redHom y_i}`: a property of vectors that is closed under
addition, holds on `M` and on every `y_i`, holds on all of `preLat U`. -/
lemma descend_gens (U : Submodule (ZMod 2) (Fin c → ZMod 2)) {m : ℕ} (y : Fin m → Fin c → ℤ)
    (hU : U = R39.toralSub L ⊔ Submodule.span (ZMod 2) (Set.range (fun i => redHom Γ (y i))))
    (Q : AddSubgroup (Fin c → ℤ)) (hM : ∀ v, redHom Γ v ∈ R39.toralSub L → v ∈ Q)
    (hy : ∀ i, y i ∈ Q) : ∀ v, redHom Γ v ∈ U → v ∈ Q := by
  let W : Submodule (ZMod 2) (Fin c → ZMod 2) :=
    AddSubgroup.toZModSubmodule 2 (Q.map (redHom Γ))
  have hmemW : ∀ u, u ∈ W ↔ ∃ v ∈ Q, redHom Γ v = u := by
    intro u
    rw [← SetLike.mem_coe, AddSubgroup.coe_toZModSubmodule, SetLike.mem_coe,
      AddSubgroup.mem_map]
  have hUW : U ≤ W := by
    rw [hU]
    refine sup_le ?_ ?_
    · intro u hu
      obtain ⟨v, rfl⟩ := redHom_surjective Γ u
      exact (hmemW _).2 ⟨v, hM v hu, rfl⟩
    · rw [Submodule.span_le]
      rintro _ ⟨i, rfl⟩
      exact (hmemW _).2 ⟨y i, hy i, rfl⟩
  intro v hv
  obtain ⟨q, hq, hqv⟩ := (hmemW _).1 (hUW hv)
  have hd : redHom Γ (v - q) = 0 := by rw [map_sub, hqv, sub_self]
  obtain ⟨z, hz⟩ := eq_two_smul_of_redHom_zero Γ _ hd
  have hzQ : (2 : ℤ) • z ∈ Q := hM _ (by rw [redHom_two_smul]; exact (R39.toralSub L).zero_mem)
  have : v = q + (2 : ℤ) • z := by rw [← hz]; abel
  rw [this]
  exact Q.add_mem hq hzQ

/-- **Stability from generators.** Let `U^⊥ = U`, `U = T ⊔ span{redHom y_i}`, let the
half-projection classes of `M` lie in `U`, and let `4 ∣ ⟨y_i + S_a y_i, y_j⟩` for all `i, j`
(the alternating obstruction vanishes on the generators). Then `preLat U` is stable under
`(1 + S_a)/2`. -/
theorem stable_of_gens (U : Submodule (ZMod 2) (Fin c → ZMod 2))
    (hUorth : (bform Γ).orthogonal U = U) {m : ℕ} (y : Fin m → Fin c → ℤ)
    (hU : U = R39.toralSub L ⊔ Submodule.span (ZMod 2) (Set.range (fun i => redHom Γ (y i))))
    (a : Fin r → ZMod 2)
    (hclass : ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hpair : ∀ i j, (4 : ℤ) ∣ (y i + L.S a *ᵥ y i) ⬝ᵥ (Γ.G *ᵥ y j)) :
    ∀ v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p := by
  have hyU : ∀ i, redHom Γ (y i) ∈ U := fun i => by
    rw [hU]
    exact Submodule.mem_sup_right (Submodule.subset_span ⟨i, rfl⟩)
  have hTU : ∀ v, redHom Γ v ∈ R39.toralSub L → redHom Γ v ∈ U := fun v hv => by
    rw [hU]; exact Submodule.mem_sup_left hv
  -- the set of `v` pairing to `0 (mod 4)` with a fixed `w`
  let P : (Fin c → ℤ) → AddSubgroup (Fin c → ℤ) := fun w =>
    { carrier := {v | (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w)}
      add_mem' := by
        intro v v' hv hv'
        simp only [Set.mem_setOf_eq] at hv hv' ⊢
        have e : (v + v' + L.S a *ᵥ (v + v')) ⬝ᵥ (Γ.G *ᵥ w) =
            (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) + (v' + L.S a *ᵥ v') ⬝ᵥ (Γ.G *ᵥ w) := by
          rw [Matrix.mulVec_add, ← add_dotProduct]; congr 1; abel
        rw [e]; exact dvd_add hv hv'
      zero_mem' := by simp
      neg_mem' := by
        intro v hv
        simp only [Set.mem_setOf_eq] at hv ⊢
        have e : (-v + L.S a *ᵥ (-v)) ⬝ᵥ (Γ.G *ᵥ w) = -((v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w)) := by
          rw [Matrix.mulVec_neg, ← neg_add, neg_dotProduct]
        rw [e]; exact (dvd_neg).2 hv }
  have memP : ∀ v w, v ∈ P w ↔ (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) := fun _ _ => Iff.rfl
  -- step 1: each `y_i` pairs to `0 (mod 4)` with all of `preLat U`
  have step1 : ∀ i w, redHom Γ w ∈ U → (4 : ℤ) ∣ (y i + L.S a *ᵥ y i) ⬝ᵥ (Γ.G *ᵥ w) := by
    intro i
    -- the set of `w` with the property is a subgroup
    let Qi : AddSubgroup (Fin c → ℤ) :=
      { carrier := {w | (4 : ℤ) ∣ (w + L.S a *ᵥ w) ⬝ᵥ (Γ.G *ᵥ y i)}
        add_mem' := (P (y i)).add_mem'
        zero_mem' := (P (y i)).zero_mem'
        neg_mem' := (P (y i)).neg_mem' }
    have hQ := descend_gens Γ L U y hU Qi
      (fun v hv => four_dvd_of_left_mem_M Γ L U hUorth a hclass v (y i) hv (hyU i))
      (fun j => hpair j i)
    intro w hw
    rw [obstruction_symm]
    exact hQ w hw
  -- step 2: every `v ∈ preLat U` pairs to `0 (mod 4)` with all of `preLat U`
  have step2 : ∀ v w, redHom Γ v ∈ U → redHom Γ w ∈ U →
      (4 : ℤ) ∣ (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ w) := by
    intro v w hv hw
    exact descend_gens Γ L U y hU (P w)
      (fun v' hv' => four_dvd_of_left_mem_M Γ L U hUorth a hclass v' w hv' hw)
      (fun i => step1 i w hw) v hv
  exact (stable_iff_four_dvd Γ L U hUorth a).2 step2

end Stable

section Assembly

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- **Generalised line case, assembled.** Let `U = T ⊔ span{redHom y_i}` with `U^⊥ = U`, let
every half-projection class of `M` lie in `U`, let the alternating obstruction vanish on the
generators (`4 ∣ ⟨y_i + S_a y_i, y_j⟩` for all `a, i, j`), and let the vectors of `preLat U` with
norm `≢ 0 (mod 4)` lie in at most `j` classes modulo `M`, with `2 j ≤ δ + 1`. Then `8 r ≤ 5 c`. -/
theorem L_of_lagrangian_gens (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (hUorth : (bform Γ).orthogonal U = U)
    {m : ℕ} (yg : Fin m → Fin c → ℤ)
    (hU : U = R39.toralSub L ⊔ Submodule.span (ZMod 2) (Set.range (fun i => redHom Γ (yg i))))
    (hclass : ∀ a, ∀ v, redHom Γ v ∈ R39.toralSub L →
      ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p)
    (hpair : ∀ a i i', (4 : ℤ) ∣ (yg i + L.S a *ᵥ yg i) ⬝ᵥ (Γ.G *ᵥ yg i'))
    {j : ℕ} (y : Fin j → Fin c → ℤ)
    (hcls : ∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L)
    (hj : 2 * j ≤ c / 2 - k + 1) : 8 * r ≤ 5 * c :=
  L_of_lagrangian_classes Γ L F h8 hT hk U hUorth
    (fun a => stable_of_gens Γ L U hUorth yg hU a (hclass a) (hpair a)) y hcls hj

end Assembly

end R65
end B905.LatticeL
