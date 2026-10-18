import B905L_R10_Mod8

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 10 (part 3): Statement L at `c = 8` from forced evenness alone; the route without (Mod8)

* `no_minimal_counterexample_eight_of_even`, `LHoldsAt_eight_of_even`: Statement L at charge `8`
  (a single even unimodular block of rank `8`) follows from `AllCharProjEven` at minimal
  counterexamples of charge `8`. No transport is needed at `c = 8`: the projected cut is
  vacuous, `(Mod8)` is now a theorem, and two characters of rank `4` give an isometric image of
  size at most `4`, while a minimal counterexample has more than `4`.
* `LHoldsOnBlocks8_one_of_LHoldsAt`: the block form of `t = 1`.
* `lattice_core_L_of_route_blocks'`: the Round 9 route with the hypothesis `(Mod8)` removed.
* `nine_add_le_five_mul_two_pow`, `orbit_sum_bound`: the orbit-count arithmetic of K11's
  `E₈^t` argument.
-/

open Matrix

namespace B905.LatticeL
namespace R10

open K11 R8 R9

/-- At charge `8` the projected-cut claim is vacuous (no rank `n` with `0 < n < 8`, `8 ∣ n`). -/
lemma projectedCutClaim_eight {r : ℕ} (Γ : GramData 8) (L : LiftedAction Γ.G r)
    (F : FixedData L) : ProjectedCutClaim Γ L F := by
  intro _ e _ _ _ _ h0 hlt hd
  exfalso
  omega

/-- **No minimal counterexample of charge `8` has all character projections even.** -/
theorem no_minimal_counterexample_eight_of_even {r : ℕ} {Γ : GramData 8}
    {L : LiftedAction Γ.G r} {F : FixedData L} (hmin : IsMinimalLCounterexample 8 r Γ L F)
    (hev : AllCharProjEven Γ L) : False := by
  have hT := hmin.1.2.2.2.1
  have hmod := charRankMod8_of_even Γ L F hT hev
  have h4 := allCharRankFour_of_mod8 Γ L F (projectedCutClaim_eight Γ L F) hmin hev hmod
  obtain ⟨l, hl⟩ : ∃ l, (eChar L l).rank ≠ 0 := by
    by_contra h
    push_neg at h
    have h0 : (∑ l, eChar L l) = 0 :=
      Finset.sum_eq_zero (fun l _ => eq_zero_of_rank_eq_zero _ (h l))
    rw [sum_eChar] at h0
    exact one_ne_zero h0
  have hl4 : (eChar L l).rank = 4 := (h4 l).resolve_left hl
  have hne1 : eChar L l ≠ 1 := by
    intro h1
    rw [h1, Matrix.rank_one] at hl4
    simp at hl4
  obtain ⟨m, hml, hm0⟩ : ∃ m, m ≠ l ∧ (eChar L m).rank ≠ 0 := by
    by_contra hall
    push_neg at hall
    apply hne1
    rw [← sum_eChar L, ← Finset.add_sum_erase _ _ (Finset.mem_univ l)]
    rw [Finset.sum_eq_zero (fun m hm => eq_zero_of_rank_eq_zero _
      (hall m (Finset.ne_of_mem_erase hm))), add_zero]
  have hm4 : (eChar L m).rank = 4 := (h4 m).resolve_left hm0
  have hlm := eChar_mul_eChar_of_ne L (Ne.symm hml)
  have hml' := eChar_mul_eChar_of_ne L hml
  have hrk := rank_add_of_orth (eChar L l) (eChar L m) (eChar_idem L l) (eChar_idem L m) hlm hml'
  have hidem : (eChar L l + eChar L m) * (eChar L l + eChar L m) = eChar L l + eChar L m := by
    rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, eChar_idem, eChar_idem, hlm, hml']
    simp
  have hone := eq_one_of_rank_eq _ hidem (by rw [hrk, hl4, hm4])
  have h1 := card_range_S_le_of_eq_one L _ hone
  have h2 := card_range_pair_le L l m
  have h3 := four_lt_card_image Γ L F hmin
  omega

/-- **Statement L at charge `8`, from forced evenness at charge `8` only.** -/
theorem LHoldsAt_eight_of_even
    (hB : ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample 8 r Γ L F → AllCharProjEven Γ L) : LHoldsAt 8 := by
  by_contra h8
  obtain ⟨c, r, Γ, L, F, hmin⟩ := exists_minimal_counterexample (fun hall => h8 (hall 8))
  have hc8 : c = 8 := by
    rcases lt_trichotomy c 8 with h | h | h
    · obtain ⟨⟨hc, ⟨k, hk⟩, -⟩, -⟩ := hmin
      omega
    · exact h
    · exact absurd (hmin.2.1 8 h) h8
  subst hc8
  exact no_minimal_counterexample_eight_of_even hmin (hB r Γ L F hmin)

/-- The block form of `t = 1`: `LHoldsOnBlocks8 1` follows from `LHoldsAt 8`. -/
theorem LHoldsOnBlocks8_one_of_LHoldsAt (h : LHoldsAt 8) : LHoldsOnBlocks8 1 := by
  intro r _ hr Γ _ L F hT
  exact h r (by norm_num) (by norm_num) hr Γ L F hT

/-- **The Round 9 route without `(Mod8)`.** Statement L follows from (A), (B), the rank-four
transport (T₄) and Statement L on block lattices of rank-8 blocks (E8); the former hypothesis
`(Mod8)` is discharged by `charRankMod8_of_even`. -/
theorem lattice_core_L_of_route_blocks'
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hT4 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L →
      RankFourBlockTransport c r)
    (hE8 : ∀ t, LHoldsOnBlocks8 t)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    8 * r ≤ 5 * c :=
  lattice_core_L_of_route_blocks hA hB
    (fun _ _ Γ L F hmin hev => charRankMod8_of_even Γ L F hmin.1.2.2.2.1 hev) hT4 hE8
    c r hc h8 hr Γ L F hT

/-! ### Orbit-count arithmetic (K11's `E₈^t` argument) -/

/-- `9 + s ≤ 5 · 2^s` for `s ≥ 1`. -/
theorem nine_add_le_five_mul_two_pow (s : ℕ) (hs : 1 ≤ s) : 9 + s ≤ 5 * 2 ^ s := by
  induction s with
  | zero => omega
  | succ n ih =>
    rcases Nat.eq_zero_or_pos n with rfl | hn
    · norm_num
    · have := ih hn
      rw [pow_succ]
      omega

/-- **Orbit count.** With `f` singleton orbits and nonsingleton orbits of sizes `2^{s_j}`
(`s_j ≥ 1`), so that `t = f + ∑ 2^{s_j}`, the bound `5 f + ∑ (9 + s_j)` is at most `5 t`. -/
theorem orbit_sum_bound {ι : Type*} (O : Finset ι) (s : ι → ℕ) (hs : ∀ j ∈ O, 1 ≤ s j)
    (f : ℕ) : 5 * f + ∑ j ∈ O, (9 + s j) ≤ 5 * (f + ∑ j ∈ O, 2 ^ s j) := by
  rw [mul_add, Finset.mul_sum]
  have := Finset.sum_le_sum (fun j hj => nine_add_le_five_mul_two_pow (s j) (hs j hj))
  omega

end R10
end B905.LatticeL
