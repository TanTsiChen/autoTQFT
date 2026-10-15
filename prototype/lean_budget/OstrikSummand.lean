import CentreCharacters
import SharpForm

/-!
# The induced-unit summand of the conjugate dimension character

For a spherical realization of a rank-one extension with irrational `d = dim X`, the
conjugate dimension character `d' = κ - d` gives a simple object `V` of the centre
(Ostrik, *Pivotal fusion categories of rank 3*, Thms 2.5 and 2.13), characterized here by
its monodromy scalars: `s(V, W) / dim V = d'(F W)` for every `W`, where `d'(Y)` is the
conjugate dimension of `Y ∈ C`.

The proof uses only the characters of the centre:
* the conjugate dimension `ψ'` is an additive multiplicative function on the centre, hence a
  row of the invertible matrix of monodromy scalars (`CharRow.exists_row`);
* `S' S = (dim C)² · 1` at `V` and at the unit, with Galois conjugation of the second
  identity, gives `(dim V)² · (2N + κ d')² = (dim C)²`;
* `s(V, I 𝟙) = dim C · [F V : 𝟙] = ψ'(I 𝟙) dim V = (2N + κ d') dim V`.
Hence `[F V : 𝟙] = 1` and `N dim V = N + κ d`, so `N ∣ κ` (Dong–Schopieray Lemma 4.3 in the
spherical case) and `F V = 𝟙 + (κ/N) X`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Polynomial
open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- The integral part of the dimension of an object of the centre. -/
def Acf (X : ι) (T : Center E.C) : ℕ :=
  ∑ c ∈ univ.erase X, R.N X X c * finrank ℂ (E.S c ⟶ T.1)

/-- The multiplicity of `X` in an object of the centre. -/
def Bcf (X : ι) (T : Center E.C) : ℕ := finrank ℂ (E.S X ⟶ T.1)

/-- The conjugate dimension of an object of the centre. -/
def psiC (X : ι) (T : Center E.C) : ℂ :=
  (E.Acf X T : ℂ) + (E.Bcf X T : ℂ) * ((R.rankOneKappa X : ℂ) - E.dimS X)

theorem dZ_eq_AB (h : R.IsRankOneExtension X) (T : Center E.C) :
    E.dZ T = (E.Acf X T : ℂ) + (E.Bcf X T : ℂ) * E.dimS X := by
  rw [dZ, sc_dimR_eq_sum, ← Finset.sum_erase_add univ _ (Finset.mem_univ X), Acf, Bcf]
  push_cast
  congr 1
  · refine Finset.sum_congr rfl fun c hc => ?_
    rw [E.dimS_eq_coeff h c (Finset.ne_of_mem_erase hc)]
  · ring

variable {n : ℕ} {Zs : Fin n → Center E.C}

theorem Acf_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    E.Acf X T = ∑ m, finrank ℂ (T ⟶ Zs m) * E.Acf X (Zs m) := by
  simp only [Acf, E.finrank_S_additive hsimple hirr hcomplete T, Finset.mul_sum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun c _ => Finset.sum_congr rfl fun m _ => ?_
  ring

theorem Bcf_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    E.Bcf X T = ∑ m, finrank ℂ (T ⟶ Zs m) * E.Bcf X (Zs m) :=
  E.finrank_S_additive hsimple hirr hcomplete T X

theorem psiC_additive (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (T : Center E.C) :
    E.psiC X T = ∑ m, (finrank ℂ (T ⟶ Zs m) : ℂ) * E.psiC X (Zs m) := by
  simp only [psiC, E.Acf_additive hsimple hirr hcomplete T,
    E.Bcf_additive hsimple hirr hcomplete T, Nat.cast_sum, Nat.cast_mul, Finset.sum_mul,
    ← Finset.sum_add_distrib]
  refine Finset.sum_congr rfl fun m _ => ?_
  ring

theorem psiC_tensor (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (T T' : Center E.C) :
    E.psiC X (T ⊗ T') = E.psiC X T * E.psiC X T' := by
  set p : ℤ[X] := (C (E.Acf X (T ⊗ T') : ℤ) + C (E.Bcf X (T ⊗ T') : ℤ) * Polynomial.X) -
    (C (E.Acf X T : ℤ) + C (E.Bcf X T : ℤ) * Polynomial.X) *
      (C (E.Acf X T' : ℤ) + C (E.Bcf X T' : ℤ) * Polynomial.X)
  have hp : aeval (E.dimS X) p = 0 := by
    simp only [p, map_sub, map_mul, QuadConj.aeval_lin]
    have := E.dZ_tensor T T'
    rw [E.dZ_eq_AB h, E.dZ_eq_AB h, E.dZ_eq_AB h] at this
    push_cast
    linear_combination this
  have := QuadConj.aeval_conj (E.dimS_X_quadratic h) hirrd p hp
  simp only [p, map_sub, map_mul, QuadConj.aeval_lin] at this
  simp only [psiC]
  push_cast at this
  linear_combination this

/-- For the unit label, `s(Z_u, T) = dim T`. -/
theorem sE_unitLabel (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) (u : Fin n)
    (hu : Nonempty (Zs u ≅ 𝟙_ (Center E.C))) (T : Center E.C) :
    E.sE (Zs u) T = E.dZ T := by
  have hfd := E.centre_hom_finiteDimensional
  obtain ⟨e⟩ := hu
  have h1 : ∀ m, E.sE (Zs u) (Zs m) = E.dZ (Zs m) := by
    intro m
    have h2 := E.sE_additive hsimple hirr hcomplete (Zs m) (𝟙_ (Center E.C)) (hsimple m)
    have h3 : ∀ m', (finrank ℂ (𝟙_ (Center E.C) ⟶ Zs m') : ℂ) = if m' = u then 1 else 0 := by
      intro m'
      rw [(Linear.homCongr ℂ e.symm (Iso.refl (Zs m'))).finrank_eq,
        E.finrank_hom_simple_list hsimple hirr]
      split_ifs with h4 h5 h5 <;> simp_all
    simp only [h3, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ,
      ite_true] at h2
    rw [E.sE_symm, ← h2, E.sE_symm, sE_unit_left]
  rw [E.sE_eq_om _ _ (hsimple u), E.om_additive hsimple hirr hcomplete _ _ (hsimple u),
    E.dZ_additive hsimple hirr hcomplete T, Finset.sum_mul]
  refine Finset.sum_congr rfl fun m _ => ?_
  rw [mul_assoc, ← E.sE_eq_om _ _ (hsimple u), h1]

/-- **The induced-unit summand of the conjugate character** (Ostrik): a simple object of the
centre whose monodromy scalars are the conjugate dimensions, with unit multiplicity one and
dimension `1 + (κ/N) d`. -/
theorem exists_conj_summand (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    ∃ k : Fin n, finrank ℂ (E.S R.unit ⟶ (Zs k).1) = 1 ∧
      (R.rankOneN X : ℂ) * E.dZ (Zs k) =
        (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X ∧
      ∀ T, E.om (Zs k) T = E.psiC X T := by
  have hfd := E.centre_hom_finiteDimensional
  set d := E.dimS X with hd
  set N := R.rankOneN X with hN
  set κ := R.rankOneKappa X with hκ
  set D := ∑ i, E.dimS i ^ 2 with hDdef
  have hd2 : d ^ 2 = N + κ * d := E.dimS_X_quadratic h
  have hD : D = 2 * N + κ * d := by
    rw [hDdef, E.dimS_sq_sum_rankOne h, hd2]; ring
  have hD0 : D ≠ 0 := E.globalDim_ne_zero'
  have hN0 : (N : ℂ) ≠ 0 := by
    have := h.one_le_rankOneN
    exact_mod_cast (show N ≠ 0 by omega)
  set f' : ℂ := 2 * N + κ * (κ - d) with hf'
  have hf'0 : f' ≠ 0 := by
    intro h0
    have := E.globalDim_mul_conj h
    rw [← hDdef, ← hf', h0, mul_zero] at this
    have h5 : (N * (κ ^ 2 + 4 * N) : ℕ) ≠ 0 := by
      have := h.one_le_rankOneN
      positivity
    exact h5 (by exact_mod_cast this.symm)
  -- the conjugate dimension of `I 𝟙`
  obtain ⟨a2, ha2⟩ : ∃ a : ℤ, a = 2 * N := ⟨_, rfl⟩
  have ha2' : (a2 : ℂ) = 2 * N := by rw [ha2]; push_cast; ring
  have hψI : E.psiC X (E.ind.obj (𝟙_ E.C)) = f' := by
    set T := E.ind.obj (𝟙_ E.C)
    set p : ℤ[X] := (C (E.Acf X T : ℤ) + C (E.Bcf X T : ℤ) * Polynomial.X) -
      (C a2 + C (κ : ℤ) * Polynomial.X)
    have hp : aeval d p = 0 := by
      simp only [p, map_sub, QuadConj.aeval_lin]
      have := E.dZ_ind_unit
      rw [E.dZ_eq_AB h, ← hDdef, hD] at this
      rw [ha2']
      push_cast
      linear_combination this
    have := QuadConj.aeval_conj hd2 hirrd p hp
    simp only [p, map_sub, QuadConj.aeval_lin] at this
    simp only [psiC, hf']
    rw [ha2'] at this
    push_cast at this
    linear_combination this
  -- the character row
  have hψadd := E.psiC_additive (X := X) hsimple hirr hcomplete
  obtain ⟨k, hk⟩ := CharRow.exists_row (Matrix.of fun k l => E.om (Zs k) (Zs l))
    (E.om_det_ne_zero hsimple hirr hcomplete)
    (fun a b m => (finrank ℂ (Zs a ⊗ Zs b ⟶ Zs m) : ℂ))
    (fun k a b => by
      simp only [Matrix.of_apply]
      rw [← E.om_tensor _ _ _ (hsimple k), E.om_additive hsimple hirr hcomplete _ _ (hsimple k)])
    (fun a => E.psiC X (Zs a))
    (fun a b => by rw [← E.psiC_tensor h hirrd, hψadd])
    (by
      by_contra hall
      push Not at hall
      apply hf'0
      rw [← hψI, hψadd]
      simp [hall])
  simp only [Matrix.of_apply] at hk
  have hkT : ∀ T, E.om (Zs k) T = E.psiC X T := by
    intro T
    rw [E.om_additive hsimple hirr hcomplete _ _ (hsimple k), hψadd T]
    simp only [hk]
  set dk := E.dZ (Zs k) with hdk
  have hsk : ∀ T, E.sE (Zs k) T = E.psiC X T * dk := by
    intro T
    rw [E.sE_eq_om _ _ (hsimple k), hkT]
  -- `S' S` at `k`
  have hSk := E.sum_sE_dual_sE hsimple hirr hcomplete k
  have hSk' : dk ^ 2 * ∑ l, E.psiC X (ᘁ(Zs l)) * E.psiC X (Zs l) = D ^ 2 := by
    rw [← hSk, Finset.mul_sum]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [hsk, E.sE_symm (Zs l), hsk]
    ring
  -- `S' S` at the unit, conjugated
  obtain ⟨u, ⟨eu⟩⟩ := hcomplete _ E.centre_unit_simple
  have hsu := E.sE_unitLabel hsimple hirr hcomplete u ⟨eu.symm⟩
  have hSu := E.sum_sE_dual_sE hsimple hirr hcomplete u
  have hSu' : ∑ l, E.dZ (ᘁ(Zs l)) * E.dZ (Zs l) = D ^ 2 := by
    rw [← hSu]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [hsu, E.sE_symm (Zs l), hsu]
  have hconj : ∑ l, E.psiC X (ᘁ(Zs l)) * E.psiC X (Zs l) = f' ^ 2 := by
    set p : ℤ[X] := (∑ l, (C (E.Acf X (ᘁ(Zs l)) : ℤ) + C (E.Bcf X (ᘁ(Zs l)) : ℤ) *
        Polynomial.X) * (C (E.Acf X (Zs l) : ℤ) + C (E.Bcf X (Zs l) : ℤ) * Polynomial.X)) -
      (C a2 + C (κ : ℤ) * Polynomial.X) ^ 2
    have hp : aeval d p = 0 := by
      simp only [p, map_sub, map_sum, map_mul, map_pow, QuadConj.aeval_lin]
      simp only [E.dZ_eq_AB h, hD] at hSu'
      rw [ha2']
      push_cast
      linear_combination hSu'
    have := QuadConj.aeval_conj hd2 hirrd p hp
    simp only [p, map_sub, map_sum, map_mul, map_pow, QuadConj.aeval_lin] at this
    simp only [psiC, hf']
    rw [ha2'] at this
    push_cast at this
    linear_combination this
  rw [hconj] at hSk'
  -- `s(V, I 𝟙)`
  have hI := E.sE_ind_unit (Zs k)
  rw [hsk, hψI, ← hDdef] at hI
  set m := finrank ℂ (E.S R.unit ⟶ (Zs k).1) with hm
  have hm2 : (m : ℂ) ^ 2 = 1 := by
    have : D ^ 2 * (m : ℂ) ^ 2 = D ^ 2 := by
      linear_combination (-(f' * dk + D * (m : ℂ))) * hI + hSk'
    exact (mul_eq_left₀ (pow_ne_zero 2 hD0)).mp this
  have hm1 : m = 1 := by
    have : (m : ℂ) = 1 := by
      have h3 : ((m : ℂ) - 1) * ((m : ℂ) + 1) = 0 := by linear_combination hm2
      rcases mul_eq_zero.mp h3 with h4 | h4
      · linear_combination h4
      · exfalso
        have : (m : ℂ) + 1 ≠ 0 := by exact_mod_cast Nat.succ_ne_zero m
        exact this h4
    exact_mod_cast this
  refine ⟨k, hm1, ?_, hkT⟩
  rw [hm1, Nat.cast_one, mul_one] at hI
  -- `f' dk = D`, so `N dk = N + κ d`
  have hprod : (N + κ * d) * f' = N * D := by
    rw [hf', hD]
    linear_combination (-(κ : ℂ) ^ 2) * hd2
  apply mul_right_cancel₀ hf'0
  rw [hprod, mul_assoc, ← hI]
  ring

end SphericalRealization

end AutoTQFT
