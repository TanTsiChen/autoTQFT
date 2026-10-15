import ThirdRotationCat
import PRotationArith

/-!
# The `p`-th rotation for a spherical rank-one extension

* `finrank_S_tpow`: for a rank-one extension `X` (`X ⊗ X = ⊕_{c ≠ X} N_{XX}^c c ⊕ κ X`), the
  multiplicity of a simple `S l` in `X^{⊗ (n+1)}` is `U (n+1)` for `l = X` and `N_{XX}^l · U n`
  otherwise (`U` the Lucas-type sequence of `PRotationArith.lean`);
* `finrank_unit_tpow`: `dim Hom(𝟙, X^{⊗ (n+1)}) = U n`; for odd `p` and `κ = N k`,
  `dim Hom(𝟙, X^{⊗ p}) = N^{(p-1)/2} · blocks N k p` (`finrank_unit_tpow_prime`), the dimension
  count behind the `N^{(p-1)/2}`-dimensional Heisenberg blocks;
* `fsInd_traceFormP`: for every prime `p ≥ 5` with `p ∤ N (κ² + 4N)` the indicator `ν_p(X)`
  satisfies the `p`-th rotation trace form `TraceFormP p ε ζ (blocks N k p) ν_p(X)`, with `ε` the
  Euler-criterion sign of `N` mod `p`. Hence the `p`-th rotation argument produces no contradiction
  for `p ≥ 5` (in contrast to `p = 3`, where `blocks N k 3 = k` is too small when `N ≡ 2 (mod 3)`,
  `3 ∣ k`: `no_pointed_of_two`).
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

theorem sum_sq_erase (h : R.IsRankOneExtension X) :
    ∑ j ∈ Finset.univ.erase X, R.N X X j * R.N X j X = R.rankOneN X := by
  unfold FusionRingData.rankOneN
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [h.absorb_right_coeff j, sq]

/-- Multiplicities of the simples in `X^{⊗ (n+1)}`. -/
theorem finrank_S_tpow (h : R.IsRankOneExtension X) (n : ℕ) (l : ι) :
    finrank ℂ (E.S l ⟶ tpow (E.S X) (n + 1)) =
      if l = X then PRot.U (R.rankOneN X) (R.rankOneKappa X) (n + 1)
      else R.N X X l * PRot.U (R.rankOneN X) (R.rankOneKappa X) n := by
  induction n generalizing l with
  | zero =>
    show finrank ℂ (E.S l ⟶ E.S X ⊗ 𝟙_ E.C) = _
    rw [(Linear.homCongr ℂ (Iso.refl (E.S l)) (ρ_ (E.S X))).finrank_eq, E.finrank_S_S]
    by_cases hl : l = X
    · subst hl; simp [PRot.U]
    · simp [hl, PRot.U]
  | succ n ih =>
    show finrank ℂ (E.S l ⟶ E.S X ⊗ tpow (E.S X) (n + 1)) = _
    rw [E.finrank_S_tensor]
    have step : ∑ i, ∑ j, finrank ℂ (E.S i ⟶ E.S X) * finrank ℂ (E.S j ⟶ tpow (E.S X) (n + 1)) *
        R.N i j l = ∑ j, finrank ℂ (E.S j ⟶ tpow (E.S X) (n + 1)) * R.N X j l := by
      rw [Finset.sum_eq_single X]
      · simp [E.finrank_S_S]
      · intro b _ hb; simp [E.finrank_S_S, hb]
      · simp
    rw [step]
    simp only [ih]
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ X)]
    simp only [ite_true]
    have hrest : ∀ j ∈ Finset.univ.erase X,
        (if j = X then PRot.U (R.rankOneN X) (R.rankOneKappa X) (n + 1)
          else R.N X X j * PRot.U (R.rankOneN X) (R.rankOneKappa X) n) * R.N X j l =
        PRot.U (R.rankOneN X) (R.rankOneKappa X) n * (R.N X X j * R.N X j l) := by
      intro j hj
      rw [ite_eq_right (Finset.ne_of_mem_erase hj)]; ring
    rw [Finset.sum_congr rfl hrest, ← Finset.mul_sum]
    by_cases hl : l = X
    · rw [hl, sum_sq_erase h, ite_eq_left rfl]
      show _ = R.rankOneKappa X * _ + _ * _
      unfold FusionRingData.rankOneKappa; ring
    · have h0 : ∀ j ∈ Finset.univ.erase X, R.N X X j * R.N X j l = 0 := by
        intro j hj
        rw [h.absorb_right j (Finset.ne_of_mem_erase hj), ite_eq_right hl, mul_zero]
      rw [Finset.sum_eq_zero h0, ite_eq_right hl]
      ring

/-- `dim Hom(𝟙, X^{⊗ (n+1)}) = U n`. -/
theorem finrank_unit_tpow (h : R.IsRankOneExtension X) (n : ℕ) :
    finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) (n + 1)) =
      PRot.U (R.rankOneN X) (R.rankOneKappa X) n := by
  obtain ⟨u⟩ := E.unit_iso
  rw [← (Linear.homCongr ℂ u (Iso.refl _)).finrank_eq, E.finrank_S_tpow h,
    ite_eq_right h.ne_unit.symm]
  have : R.N X X R.unit = 1 := by rw [R.pairing, h.self_dual, ite_eq_left rfl]
  rw [this, one_mul]

/-- `dim Hom(𝟙, X^{⊗ p}) = N^{(p-1)/2} · blocks N k p` for odd `p` and `κ = N k`. -/
theorem finrank_unit_tpow_prime (h : R.IsRankOneExtension X) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (p : ℕ) (hp : p % 2 = 1) :
    finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) p) =
      R.rankOneN X ^ ((p - 1) / 2) * PRot.blocks (R.rankOneN X) k p := by
  have e : p = (p - 1) + 1 := by omega
  rw [e, E.finrank_unit_tpow h, Nat.add_sub_cancel, hk]
  exact PRot.U_pred_eq_blocks _ k p hp

/-- Euler's criterion dichotomy: `a^{(p-1)/2} ≡ ±1` for `p ∤ a`. -/
theorem euler_dichotomy (p : ℕ) [hp : Fact p.Prime] (a : ℤ) (ha : ¬ (p : ℤ) ∣ a) :
    (p : ℤ) ∣ a ^ ((p - 1) / 2) - 1 ∨ (p : ℤ) ∣ a ^ ((p - 1) / 2) + 1 := by
  rcases hp.out.eq_two_or_odd' with h2 | hodd
  · subst h2; left; simp
  · have ha' : (a : ZMod p) ≠ 0 := by
      rwa [Ne, ZMod.intCast_zmod_eq_zero_iff_dvd]
    have hsq : ((a : ZMod p) ^ ((p - 1) / 2)) ^ 2 = 1 := by
      rw [← pow_mul]
      obtain ⟨m, hm⟩ := hodd
      have : (p - 1) / 2 * 2 = p - 1 := by omega
      rw [this]; exact ZMod.pow_card_sub_one_eq_one ha'
    have hf : ((a : ZMod p) ^ ((p - 1) / 2) - 1) * ((a : ZMod p) ^ ((p - 1) / 2) + 1) = 0 := by
      linear_combination hsq
    rcases mul_eq_zero.mp hf with h1 | h1
    · left; rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]; push_cast; exact h1
    · right; rw [← ZMod.intCast_zmod_eq_zero_iff_dvd]; push_cast; exact h1


/-- **The `p`-th rotation constraint is satisfied for every prime `p ≥ 5`.** For a spherical
realization of a rank-one extension with irrational `d`, `κ = N k`, `N k² ≥ 2`, and a prime
`p ≥ 5` with `p ∤ N (κ² + 4N)`: the indicator `ν_p(X)` has the shape
`ν_p(X) = ε ∑_j m_j ζ^j` with natural `m_j`, `∑_j m_j = blocks N k p`
(`dim Hom(𝟙, X^{⊗ p}) = N^{(p-1)/2} · blocks N k p`), where `ε = ±1` is the Euler-criterion sign of
`N` mod `p`. This is exactly the conclusion of the `p`-th rotation (Heisenberg block) normal form,
so that normal form yields no exclusion for `p ≥ 5`. -/
theorem fsInd_traceFormP (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hNk : 2 ≤ R.rankOneN X * k ^ 2) (p : ℕ)
    [hp : Fact p.Prime] (hp5 : 5 ≤ p)
    (hpN : ¬ p ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)) (ε : ℤ)
    (hε : ε = 1 ∨ ε = -1) (hNε : (p : ℤ) ∣ (R.rankOneN X : ℤ) ^ ((p - 1) / 2) - ε)
    {ζ : ℂ} (hζ : IsPrimitiveRoot ζ p) :
    PRot.TraceFormP p ε ζ (PRot.blocks (R.rankOneN X) k p) (E.fsInd p X) := by
  have hpN' : ¬ p ∣ R.rankOneN X := fun hd => hpN (dvd_mul_of_dvd_left hd _)
  have hpΔ : ¬ (p : ℤ) ∣ ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) := by
    intro hd; exact hpN (dvd_mul_of_dvd_right (Int.natCast_dvd_natCast.mp hd) _)
  have hfs := E.fsInd_prime_X h hirr k hk p (by omega) hpN
  have hsat := PRot.traceFormP_satisfiable (R.rankOneN X) k p hp.out hp5 hNk hpN' ε hε hNε hζ
  have heq : ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) =
      ((R.rankOneN X * k : ℕ) : ℤ) ^ 2 + 4 * R.rankOneN X := by
    rw [hk]; push_cast; ring
  rcases euler_dichotomy p _ hpΔ with hd | hd
  · rw [hfs.1 hd]; rw [heq] at hd; exact hsat.1 hd
  · rw [hfs.2 hd]; rw [heq] at hd; exact hsat.2 hd

end SphericalRealization

end AutoTQFT
