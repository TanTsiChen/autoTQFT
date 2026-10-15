import M2Automorphism
import Mathlib.GroupTheory.GroupAction.Quotient
import Mathlib.GroupTheory.SpecificGroups.Cyclic
import Mathlib.Algebra.Algebra.Pi

/-!
# Group actions on `M₂(ℂ)ᵐ` with scalar invariants

`false_of_M2_blocks` : let a finite group `G` of order `4m` act on `P = M₂(ℂ)ᵐ` by algebra
automorphisms with only scalar invariants.  If every subgroup of order four of `G` is cyclic, this
is impossible.

Proof: automorphisms permute the central idempotents `E_i` (`aut_single`); the invariants force
the action on blocks to be transitive, so the stabilizer `H` of block `0` has order `4`.  A
generator `t` of `H` restricts to an automorphism `τ` of `M₂(ℂ)` with `τ⁴ = id` whose fixed points
are scalars (average over `G`), contradicting `M2Aut.false_of_aut4`.
-/

noncomputable section

namespace AutoTQFT

namespace M2Blocks

open M2Aut

/-- `M₂(ℂ)ᵐ`. -/
abbrev PM (m : ℕ) := Fin m → M2

variable {m : ℕ}

/-- The central idempotent of block `i`. -/
def E (i : Fin m) : PM m := Pi.single i 1

theorem E_mul (i : Fin m) (z : PM m) : E i * z = Pi.single i (z i) := by
  funext j
  by_cases h : j = i
  · subst h; simp [E]
  · simp [E, h]

theorem mul_E (i : Fin m) (z : PM m) : z * E i = Pi.single i (z i) := by
  funext j
  by_cases h : j = i
  · subst h; simp [E]
  · simp [E, h]

theorem E_apply (i j : Fin m) : E i j = if j = i then 1 else 0 := by
  simp [E, Pi.single_apply]

theorem E_injective : Function.Injective (E (m := m)) := by
  intro i j h
  have := congrFun h i
  by_contra hne
  simp [E_apply, hne] at this

theorem E_ne_zero (i : Fin m) : E i ≠ 0 := by
  intro h
  have := congrFun h i
  simp [E_apply] at this

theorem sum_E : ∑ i, E (m := m) i = 1 := by
  funext j
  simp [Finset.sum_apply, E_apply]

/-- Central elements of `M₂(ℂ)ᵐ` are tuples of scalars. -/
theorem central_apply (z : PM m) (hz : ∀ y, z * y = y * z) (j : Fin m) :
    ∃ s : ℂ, z j = s • 1 := by
  apply scalar_of_commute
  intro y
  have := congrFun (hz (Pi.single j y)) j
  simpa using this

/-- **Automorphisms permute the central idempotents.** -/
theorem aut_single (φ : PM m ≃ₐ[ℂ] PM m) (i : Fin m) : ∃ j, φ (E i) = E j := by
  classical
  -- `φ (E k)` is central, with scalar components in `{0, 1}`
  have hcen : ∀ k, ∀ y, φ (E k) * y = y * φ (E k) := by
    intro k y
    obtain ⟨y', rfl⟩ := φ.surjective y
    rw [← map_mul, ← map_mul, E_mul, mul_E]
  have hcomp : ∀ k j, φ (E k) j = 0 ∨ φ (E k) j = 1 := by
    intro k j
    obtain ⟨s, hs⟩ := central_apply _ (hcen k) j
    have hid : φ (E k) * φ (E k) = φ (E k) := by
      rw [← map_mul, E_mul]; congr 1; simp [E]
    have := congrFun hid j
    rw [Pi.mul_apply, hs, smul_mul_smul_comm, one_mul] at this
    have h00 := congrFun (congrFun this 0) 0
    simp only [Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one] at h00
    have : s * (s - 1) = 0 := by linear_combination h00
    rcases mul_eq_zero.1 this with h | h
    · left; rw [hs, h, zero_smul]
    · right; rw [hs, sub_eq_zero.1 h, one_smul]
  -- disjointness and covering
  have hdisj : ∀ k k' j, k ≠ k' → φ (E k) j = 1 → φ (E k') j = 0 := by
    intro k k' j hkk' h1
    have : φ (E k) * φ (E k') = 0 := by
      rw [← map_mul, E_mul]
      simp [E_apply, hkk']
    have := congrFun this j
    rw [Pi.mul_apply, h1, one_mul] at this
    exact this
  have hne : ∀ k, ∃ j, φ (E k) j = 1 := by
    intro k
    by_contra hcon
    push Not at hcon
    apply E_ne_zero k
    apply φ.injective
    rw [map_zero]
    funext j
    exact (hcomp k j).resolve_right (hcon j)
  choose f hf using hne
  have hfinj : Function.Injective f := by
    intro k k' h
    by_contra hkk'
    have := hdisj k k' (f k) hkk' (hf k)
    rw [h, hf k'] at this
    exact one_ne_zero this
  have hfsurj := Finite.surjective_of_injective hfinj
  refine ⟨f i, ?_⟩
  funext j
  rw [E_apply]
  split_ifs with hj
  · subst hj; exact hf i
  · obtain ⟨k, rfl⟩ := hfsurj j
    have hki : k ≠ i := fun h => hj (h ▸ rfl)
    exact (hcomp i (f k)).resolve_right (fun h1 => by
      have := hdisj i k (f k) (Ne.symm hki) h1
      rw [hf k] at this
      exact one_ne_zero this)

/-- The block permutation induced by an automorphism. -/
def perm (φ : PM m ≃ₐ[ℂ] PM m) (i : Fin m) : Fin m := (aut_single φ i).choose

theorem perm_spec (φ : PM m ≃ₐ[ℂ] PM m) (i : Fin m) : φ (E i) = E (perm φ i) :=
  (aut_single φ i).choose_spec

/-- `σ` maps a block-`i` element to a block-`perm σ i` element. -/
theorem aut_single_apply (φ : PM m ≃ₐ[ℂ] PM m) (i : Fin m) (y : M2) (j : Fin m)
    (hj : j ≠ perm φ i) : φ (Pi.single i y) j = 0 := by
  have : Pi.single i y = E i * Pi.single i y := by rw [E_mul]; simp
  rw [this, map_mul, perm_spec, E_mul]
  simp [hj]

variable {G : Type} [Group G] [Fintype G]

/-- **No action of a group with cyclic order-four subgroups on `M₂(ℂ)ᵐ` (`|G| = 4m`) by algebra
automorphisms has only scalar invariants.** -/
theorem false_of_M2_blocks (σ : G →* (PM m ≃ₐ[ℂ] PM m))
    (hfix : ∀ x : PM m, (∀ g, σ g x = x) → ∃ s : ℂ, x = s • 1)
    (hcard : Fintype.card G = 4 * m)
    (hcyc : ∀ H : Subgroup G, Nat.card H = 4 → IsCyclic H) : False := by
  classical
  have hm : 0 < m := by
    have := Fintype.card_pos (α := G)
    omega
  let i0 : Fin m := ⟨0, hm⟩
  -- the action on blocks
  have hperm_mul : ∀ g h i, perm (σ (g * h)) i = perm (σ g) (perm (σ h) i) := by
    intro g h i
    apply E_injective
    rw [← perm_spec, ← perm_spec, ← perm_spec, map_mul, AlgEquiv.mul_apply]
  have hperm_one : ∀ i, perm (σ 1) i = i := by
    intro i
    apply E_injective
    rw [← perm_spec, map_one, AlgEquiv.one_apply]
  let act : MulAction G (Fin m) :=
    { smul := fun g i => perm (σ g) i
      one_smul := hperm_one
      mul_smul := hperm_mul }
  have hsmul : ∀ (g : G) i, g • i = perm (σ g) i := fun _ _ => rfl
  -- transitivity
  have htrans : ∀ j : Fin m, j ∈ MulAction.orbit G i0 := by
    let O := Finset.univ.filter (fun j => j ∈ MulAction.orbit G i0)
    let x : PM m := ∑ j ∈ O, E j
    have hx : ∀ g, σ g x = x := by
      intro g
      simp only [x, map_sum, perm_spec]
      refine Finset.sum_nbij' (fun j => perm (σ g) j) (fun j => perm (σ g⁻¹) j) ?_ ?_ ?_ ?_ ?_
      · intro j hj
        simp only [O, Finset.mem_filter, Finset.mem_univ, true_and] at hj ⊢
        rw [← hsmul]; exact MulAction.mem_orbit_of_mem_orbit g hj
      · intro j hj
        simp only [O, Finset.mem_filter, Finset.mem_univ, true_and] at hj ⊢
        rw [← hsmul]; exact MulAction.mem_orbit_of_mem_orbit g⁻¹ hj
      · intro j _
        rw [← hsmul, ← hsmul, inv_smul_smul]
      · intro j _
        rw [← hsmul, ← hsmul, smul_inv_smul]
      · intro j _; rfl
    obtain ⟨s, hs⟩ := hfix x hx
    have hxj : ∀ j, x j = if j ∈ MulAction.orbit G i0 then 1 else 0 := by
      intro j
      simp only [x, O, Finset.sum_apply, E_apply]
      rw [Finset.sum_ite_eq]
      simp
    have h0 : s • (1 : M2) = 1 := by
      have := hxj i0
      rw [hs] at this
      simpa [MulAction.mem_orbit_self] using this
    intro j
    have hj := hxj j
    rw [hs, Pi.smul_apply, Pi.one_apply, h0] at hj
    by_contra hnot
    simp [hnot] at hj
  -- the stabilizer has order four
  let H := MulAction.stabilizer G i0
  have hH : Nat.card H = 4 := by
    have h1 := MulAction.card_orbit_mul_card_stabilizer_eq_card_group G i0
    have h2 : Fintype.card (MulAction.orbit G i0) = m := by
      rw [Fintype.card_congr (Equiv.subtypeUnivEquiv htrans), Fintype.card_fin]
    rw [h2, hcard] at h1
    rw [Nat.card_eq_fintype_card]
    have : m * Fintype.card H = m * 4 := by rw [h1]; ring
    exact Nat.eq_of_mul_eq_mul_left hm this
  -- a generator of the cyclic stabilizer
  obtain ⟨t, ht⟩ := (hcyc H hH).exists_generator
  have ht4 : t ^ 4 = 1 := by
    have hc : Fintype.card H = 4 := by rw [← Nat.card_eq_fintype_card]; exact hH
    rw [← hc]
    exact pow_card_eq_one
  have hmemH : ∀ g : G, g ∈ H ↔ perm (σ g) i0 = i0 := fun g => MulAction.mem_stabilizer_iff
  have hblock : ∀ g ∈ H, ∀ y : M2,
      σ g (Pi.single i0 y) = Pi.single i0 ((σ g (Pi.single i0 y)) i0) := by
    intro g hg y
    funext j
    by_cases hj : j = i0
    · subst hj; simp
    · rw [Pi.single_eq_of_ne hj]
      exact aut_single_apply _ _ _ _ (by rw [(hmemH g).1 hg]; exact hj)
  set tt : G := (t : G) with htt
  have httH : tt ∈ H := t.2
  have htt4 : tt ^ 4 = 1 := by rw [htt, ← Subgroup.coe_pow, ht4]; rfl
  -- the restriction `τ` of `σ tt` to block `0`
  let τ : M2 →ₐ[ℂ] M2 :=
    { toFun := fun y => (σ tt (Pi.single i0 y)) i0
      map_one' := by
        change (σ tt (E i0)) i0 = 1
        rw [perm_spec, (hmemH tt).1 httH, E_apply]; simp
      map_mul' := fun y z => by
        rw [Pi.single_mul, map_mul, Pi.mul_apply]
      map_zero' := by simp
      map_add' := fun y z => by rw [Pi.single_add, map_add, Pi.add_apply]
      commutes' := fun c => by
        rw [Algebra.algebraMap_eq_smul_one, Pi.single_smul, map_smul]
        change (c • σ tt (E i0)) i0 = c • 1
        rw [perm_spec, (hmemH tt).1 httH, Pi.smul_apply, E_apply]; simp }
  have hτ : ∀ y, τ y = (σ tt (Pi.single i0 y)) i0 := fun _ => rfl
  have hpowH : ∀ n : ℕ, tt ^ n ∈ H := fun n => H.pow_mem httH n
  have hiter : ∀ n : ℕ, ∀ y, τ^[n] y = (σ (tt ^ n) (Pi.single i0 y)) i0 := by
    intro n
    induction n with
    | zero => intro y; simp
    | succ n ih =>
      intro y
      rw [Function.iterate_succ_apply', ih, hτ, ← hblock _ (hpowH n), ← AlgEquiv.mul_apply,
        ← map_mul, ← pow_succ']
  have h4 : ∀ y, τ (τ (τ (τ y))) = y := by
    intro y
    have := hiter 4 y
    rw [show τ^[4] y = τ (τ (τ (τ y))) from rfl] at this
    rw [this, htt4, map_one, AlgEquiv.one_apply, Pi.single_eq_same]
  -- fixed points of `τ` are scalars
  have hfixτ : ∀ y, τ y = y → ∃ s : ℂ, y = s • 1 := by
    intro y hy
    have hf1 : σ tt (Pi.single i0 y) = Pi.single i0 y := by
      rw [hblock tt httH y]; exact congrArg _ hy
    have hfinv : (σ tt)⁻¹ (Pi.single i0 y) = Pi.single i0 y := by
      conv_lhs => rw [← hf1]
      rw [← AlgEquiv.mul_apply, inv_mul_cancel, AlgEquiv.one_apply]
    have hzp : ∀ k : ℤ, (σ tt ^ k) (Pi.single i0 y) = Pi.single i0 y := by
      intro k
      induction k using Int.induction_on with
      | zero => simp
      | succ k ih => rw [zpow_add_one, AlgEquiv.mul_apply, hf1, ih]
      | pred k ih => rw [zpow_sub_one, AlgEquiv.mul_apply, hfinv, ih]
    have hHfix : ∀ g ∈ H, σ g (Pi.single i0 y) = Pi.single i0 y := by
      intro g hg
      obtain ⟨k, hk⟩ := Subgroup.mem_zpowers_iff.1 (ht ⟨g, hg⟩)
      have : g = tt ^ k := by rw [htt, ← Subgroup.coe_zpow, hk]
      rw [this, map_zpow, hzp]
    let S : PM m := ∑ g, σ g (Pi.single i0 y)
    have hS : ∀ h, σ h S = S := by
      intro h
      simp only [S, map_sum, ← AlgEquiv.mul_apply, ← map_mul]
      exact Fintype.sum_bijective (h * ·) (Group.mulLeft_bijective h) _ _ (fun _ => rfl)
    obtain ⟨s, hs⟩ := hfix S hS
    have hS0 : S i0 = (4 : ℂ) • y := by
      simp only [S, Finset.sum_apply]
      have : ∀ g, (σ g (Pi.single i0 y)) i0 = if g ∈ H then y else 0 := by
        intro g
        split_ifs with hg
        · rw [hHfix g hg, Pi.single_eq_same]
        · exact aut_single_apply _ _ _ _ (fun h => hg ((hmemH g).2 h.symm))
      simp only [this]
      rw [Finset.sum_ite, Finset.sum_const, Finset.sum_const_zero, add_zero,
        ← Fintype.card_subtype, ← Nat.card_eq_fintype_card]
      change Nat.card H • y = _
      rw [hH, ← Nat.cast_smul_eq_nsmul ℂ]
      norm_num
    refine ⟨s / 4, ?_⟩
    have h1 : (4 : ℂ) • y = s • 1 := by rw [← hS0, hs]; rfl
    calc y = (4 : ℂ)⁻¹ • ((4 : ℂ) • y) := by
          rw [smul_smul, inv_mul_cancel₀ (by norm_num), one_smul]
      _ = (s / 4) • 1 := by rw [h1, smul_smul, div_eq_inv_mul]
  exact false_of_aut4 τ h4 hfixτ

end M2Blocks

end AutoTQFT
