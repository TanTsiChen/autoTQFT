import OddTwoPart
import GaloisExchange
import SqrtUnramified

/-!
# A Galois automorphism acting only on the pure-`X` part

Let `D` be even centre data with twist sharing for `m` (every simple with `a_Z ≠ 0` has
`θ_Z^m = 1`), and let `m ∣ j ∣ M`. Suppose `ν_j(X)` is a sum of `j`-th roots of unity (true for
the Frobenius–Schur indicators, `fsInd_eq_sum_roots`) and `dim X ∉ ℚ(ζ_j)`. Then there is
`u ≡ 1 (mod j)`, coprime to `M`, such that

`∑_{a_Z = 0} (θ_Z^j + θ_Z^{j u} − 2) b_Z² = −(κ² + 4N)`   (`pure_moment_conj`).

The automorphism `σ_u` fixes `ℚ(ζ_j)` (so it fixes `ν_j(X)` and every twist of a simple with
`a_Z ≠ 0` raised to the `j`), and exchanges `dim X` with `κ − dim X`. Applying it to `pure_moment`
and adding gives the identity.

Typical use: an odd prime `p ∣ s` with `p ∤ N`, `j = M / p^v` (`p^v ∥ M`); twist sharing holds
with `m = MK` (prime divisors of `N`), and `√s ∉ ℚ(ζ_j)` because `p` is unramified in `ℚ(ζ_j)`.
Then, with `T` the normalized trace of `ℚ(ζ_{p^v})`, the identity says that the pure-`X`
simples whose twist has nontrivial `p`-component carry
`∑_{a_Z = 0} (1 − T(θ_Z^j)) b_Z² = (κ² + 4N) / 2`.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- **The conjugate pure-`X` identity.** With twist sharing for `m`, `m ∣ j ∣ M`, `ν_j(X)` a sum
of `j`-th roots of unity and `dim X ∉ ℚ(ζ_M^{M/j})`, there is `u ≡ 1 (mod j)` coprime to `M` with
`∑_{a_Z = 0} (θ_Z^j + θ_Z^{j u} − 2) b_Z² = −(κ² + 4N)`. -/
theorem pure_moment_conj (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {m : ℕ}
    (hshare : ∀ z, D.a z ≠ 0 → D.θ z ^ m = 1) {j : ℕ} (hj : m ∣ j) (hjM : j ∣ D.M)
    (hνS : ∃ S : Multiset ℂ, (∀ z ∈ S, z ^ j = 1) ∧ D.ν j X = S.sum)
    (hd : E.dimS X ∉ IntermediateField.adjoin ℚ ({D.ζ ^ (D.M / j)} : Set ℂ)) :
    ∃ u : ℕ, Nat.Coprime u D.M ∧ u ≡ 1 [MOD j] ∧
      ∑ z ∈ univ.filter (fun z => D.a z = 0), (D.θ z ^ j + D.θ z ^ (j * u) - 2) * D.b z ^ 2 =
        -((R.rankOneKappa X : ℂ) ^ 2 + 4 * (R.rankOneN X : ℂ)) := by
  classical
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let : IsCyclotomicExtension {D.M} ℚ F := D.toCentreData.cyclotomic
  let : FiniteDimensional ℚ F := IsCyclotomicExtension.finiteDimensional {D.M} ℚ F
  let : IsGalois ℚ F := IsCyclotomicExtension.isGalois {D.M} ℚ F
  have hM0 : D.M ≠ 0 := NeZero.ne D.M
  have hj0 : j ≠ 0 := by rintro rfl; exact hM0 (Nat.eq_zero_of_zero_dvd hjM)
  let ζF : F := ⟨D.ζ, IntermediateField.mem_adjoin_simple_self ℚ D.ζ⟩
  have hζF : IsPrimitiveRoot ζF D.M :=
    D.hζ.of_map_of_injective (f := F.subtype) Subtype.val_injective
  let η : F := ζF ^ (D.M / j)
  let K' : IntermediateField ℚ F := IntermediateField.adjoin ℚ ({η} : Set F)
  let dF : F := ⟨E.dimS X, D.mem_d⟩
  have hdq : dF ^ 2 = (R.rankOneN X : F) + (R.rankOneKappa X : F) * dF := by
    apply Subtype.ext
    push_cast
    exact E.dimS_X_quadratic h
  -- `dim X ∉ K'`
  have hnot : dF ∉ K' := by
    intro hmem
    apply hd
    have h1 : (dF : ℂ) ∈ K'.map F.val := ⟨dF, hmem, rfl⟩
    rw [IntermediateField.adjoin_map, Set.image_singleton] at h1
    simpa [η, ζF] using h1
  obtain ⟨σ, hσK, hσd⟩ : ∃ σ ∈ K'.fixingSubgroup, σ dF ≠ dF := by
    by_contra hcon
    push Not at hcon
    apply hnot
    rw [← IsGalois.fixedField_fixingSubgroup K']
    exact (IntermediateField.mem_fixedField_iff _ _).mpr hcon
  have hσd' := aut_root_eq_other_root (R.rankOneN X) (R.rankOneKappa X) dF hdq σ hσd
  -- the exponent of `σ`
  set u : ℕ := (hζF.autToPow ℚ σ : ZMod D.M).val with hu
  have hσζ : σ ζF = ζF ^ u := (hζF.autToPow_spec ℚ σ).symm
  have hucop : Nat.Coprime u D.M := ZMod.val_coe_unit_coprime (hζF.autToPow ℚ σ)
  have hroot (x : F) (hx : x ^ D.M = 1) : σ x = x ^ u := by
    obtain ⟨i, _, hi⟩ := hζF.eq_pow_of_pow_eq_one hx
    rw [← hi, map_pow, hσζ, ← pow_mul, ← pow_mul, Nat.mul_comm u i]
  -- `u ≡ 1 (mod j)`
  have hση : σ η = η :=
    (IntermediateField.mem_fixingSubgroup_iff _ _).mp hσK η
      (IntermediateField.mem_adjoin_simple_self ℚ η)
  have hηM : η ^ D.M = 1 := by
    rw [← pow_mul, mul_comm, pow_mul, hζF.pow_eq_one, one_pow]
  have hc : D.M / j * j = D.M := Nat.div_mul_cancel hjM
  have hcpos : 0 < D.M / j :=
    Nat.div_pos (Nat.le_of_dvd (Nat.pos_of_ne_zero hM0) hjM) (Nat.pos_of_ne_zero hj0)
  have hu1 : u ≡ 1 [MOD j] := by
    have h1 : ζF ^ (D.M / j * (u % j)) = ζF ^ (D.M / j * 1) := by
      have hηu : η ^ u = η := by rw [← hroot η hηM, hση]
      have : ζF ^ (D.M / j * u) = ζF ^ (D.M / j * (u % j)) := by
        conv_lhs => rw [← Nat.mod_add_div u j]
        rw [mul_add, pow_add, show D.M / j * (j * (u / j)) = D.M * (u / j) by
          rw [← mul_assoc, hc], pow_mul ζF D.M (u / j), hζF.pow_eq_one, one_pow, mul_one]
      rw [← this, mul_one, pow_mul]
      exact hηu
    rcases Nat.lt_or_ge 1 j with hj1 | hj1
    · have hlt : D.M / j * (u % j) < D.M := by
        calc D.M / j * (u % j) < D.M / j * j :=
              Nat.mul_lt_mul_of_pos_left (Nat.mod_lt _ (by omega)) hcpos
          _ = D.M := hc
      have hlt1 : D.M / j * 1 < D.M := by
        calc D.M / j * 1 < D.M / j * j := Nat.mul_lt_mul_of_pos_left hj1 hcpos
          _ = D.M := hc
      have := hζF.pow_inj hlt hlt1 h1
      have hr : u % j = 1 := Nat.eq_of_mul_eq_mul_left hcpos (by rw [this])
      show u % j = 1 % j
      rw [hr, Nat.mod_eq_of_lt hj1]
    · have : j = 1 := by omega
      subst this
      exact Nat.modEq_one
  -- `σ` fixes `ν_j(X)`
  have hjM' : ∀ x : F, x ^ j = 1 → x ^ D.M = 1 := by
    intro x hx
    obtain ⟨t, ht⟩ := hjM
    rw [ht, pow_mul, hx, one_pow]
  have hfixroot : ∀ x : F, x ^ j = 1 → σ x = x := by
    intro x hx
    have hred : ∀ n, x ^ n = x ^ (n % j) := fun n => by
      conv_lhs => rw [← Nat.mod_add_div n j]
      rw [pow_add, pow_mul, hx, one_pow, mul_one]
    rw [hroot x (hjM' x hx), hred u, hu1, ← hred 1, pow_one]
  obtain ⟨S, hS, hνeq⟩ := hνS
  have hSfix : ∀ T : Multiset ℂ, (∀ z ∈ T, z ^ j = 1) →
      ∃ y : F, (y : ℂ) = T.sum ∧ σ y = y := by
    intro T
    induction T using Multiset.induction_on with
    | empty => intro _; exact ⟨0, by simp, map_zero σ⟩
    | cons a T ih =>
      intro hT
      obtain ⟨y, hy, hσy⟩ := ih fun z hz => hT z (Multiset.mem_cons_of_mem hz)
      have ha : a ^ j = 1 := hT a (Multiset.mem_cons_self a T)
      have haM : a ^ D.M = 1 := by
        obtain ⟨t, ht⟩ := hjM
        rw [ht, pow_mul, ha, one_pow]
      obtain ⟨i, -, hi⟩ := D.hζ.eq_pow_of_pow_eq_one haM
      have haF : ((ζF ^ i : F) : ℂ) = a := by rw [← hi]; rfl
      have haFj : (ζF ^ i) ^ j = 1 := Subtype.ext (by
        rw [IntermediateField.coe_pow, haF, ha]; rfl)
      refine ⟨ζF ^ i + y, ?_, by rw [map_add, hfixroot _ haFj, hσy]⟩
      rw [IntermediateField.coe_add, haF, hy, Multiset.sum_cons]
  obtain ⟨νF, hνF, hσν⟩ := hSfix S hS
  rw [← hνeq] at hνF
  -- the identity in `F`
  let θF : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  have hσθ (z : D.Z) : σ (θF z) = θF z ^ u := hroot _ (Subtype.ext (by
    rw [IntermediateField.coe_pow]; exact D.hθ z))
  let WF : F := ∑ z ∈ univ.filter (fun z => D.a z = 0),
    (θF z ^ j - 1) * (D.mult z X : F) ^ 2
  have hWF : (WF : ℂ) = ∑ z ∈ univ.filter (fun z => D.a z = 0),
      (D.θ z ^ j - 1) * D.b z ^ 2 := by
    simp only [WF]
    push_cast
    rfl
  have hσWF : (σ WF : ℂ) = ∑ z ∈ univ.filter (fun z => D.a z = 0),
      (D.θ z ^ (j * u) - 1) * D.b z ^ 2 := by
    simp only [WF, map_sum, map_mul, map_sub, map_pow, map_one, map_natCast, hσθ]
    push_cast
    refine sum_congr rfl fun z _ => ?_
    rw [← pow_mul, Nat.mul_comm u j]
    rfl
  have hid : (2 * dF - (R.rankOneKappa X : F)) * (νF - dF) = WF := by
    apply Subtype.ext
    rw [hWF, ← D.pure_moment h hirr hshare hj]
    have htwo : ((2 : F) : ℂ) = 2 := map_ofNat F.subtype 2
    push_cast
    rw [hνF, htwo]
  have hidσ := congrArg σ hid
  simp only [map_mul, map_sub, map_ofNat, map_natCast, hσd', hσν] at hidσ
  have hsum : WF + σ WF = -((R.rankOneKappa X : F) ^ 2 + 4 * (R.rankOneN X : F)) := by
    rw [← hidσ, ← hid]
    linear_combination (-4 : F) * hdq
  refine ⟨u, hucop, hu1, ?_⟩
  have hC := congrArg (fun x : F => (x : ℂ)) hsum
  simp only [IntermediateField.coe_add, hWF, hσWF] at hC
  push_cast at hC
  have e : ∑ z ∈ univ.filter (fun z => D.a z = 0),
      (D.θ z ^ j + D.θ z ^ (j * u) - 2) * D.b z ^ 2 =
      (∑ z ∈ univ.filter (fun z => D.a z = 0), (D.θ z ^ j - 1) * D.b z ^ 2) +
        ∑ z ∈ univ.filter (fun z => D.a z = 0), (D.θ z ^ (j * u) - 1) * D.b z ^ 2 := by
    rw [← sum_add_distrib]
    refine sum_congr rfl fun z _ => ?_
    ring
  have hfour : ((4 : F) : ℂ) = 4 := map_ofNat F.subtype 4
  rw [e, hC, hfour]

end CentreDataEven

namespace SphericalRealization

variable (E)

/-- **The `p`-part identity.** Let `p` be a prime dividing the squarefree part `s` of
`κ² + 4N` but not `N`. Then there is even centre data with the Frobenius–Schur indicators, and
`j ∣ M` with `p ∤ j` (the prime-to-`p` part of `M`) such that every centre simple with
`a_Z ≠ 0` has `θ_Z^j = 1` (twist sharing), and some `u ≡ 1 (mod j)` coprime to `M` with
`∑_{a_Z = 0} (θ_Z^j + θ_Z^{j u} − 2) b_Z² = −(κ² + 4N)`.
Here `θ_Z^j` runs over `p`-power roots of unity, and `θ_Z^{ju}` is its image under a Galois
automorphism fixing `ℚ(ζ_j)` and moving `√s`. -/
theorem exists_pPart_identity (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s)
    (p : ℕ) [hp : Fact p.Prime] (hps : p ∣ s) (hpN : ¬ p ∣ R.rankOneN X) :
    ∃ D : CentreDataEven E X, D.ν = E.fsInd ∧ D.s = s ∧
      ∃ j u : ℕ, j ∣ D.M ∧ ¬ p ∣ j ∧ (∀ z, D.a z ≠ 0 → D.θ z ^ j = 1) ∧
        Nat.Coprime u D.M ∧ u ≡ 1 [MOD j] ∧
        ∑ z ∈ Finset.univ.filter (fun z => D.a z = 0),
            (D.θ z ^ j + D.θ z ^ (j * u) - 2) * D.b z ^ 2 =
          -((R.rankOneKappa X : ℂ) ^ 2 + 4 * (R.rankOneN X : ℂ)) := by
  classical
  obtain ⟨D, hDν, hDs, -, MK, hMKM, hMKp, hθK, hshare⟩ :=
    E.centreDataEven_exists_share h hirrd hcs hs
  have hM0 : D.M ≠ 0 := NeZero.ne D.M
  set j := D.M / p ^ D.M.factorization p with hjdef
  have hjM : j ∣ D.M := Nat.ordCompl_dvd D.M p
  have hpj : ¬ p ∣ j := Nat.not_dvd_ordCompl hp.out hM0
  have hj0 : 0 < j := Nat.pos_of_ne_zero (fun h0 => hM0 (Nat.eq_zero_of_zero_dvd (h0 ▸ hjM)))
  have hpMK : ¬ p ∣ MK := fun hd => hpN (hMKp p hp.out hd)
  have hMKj : MK ∣ j := by
    have hcop : Nat.Coprime MK (p ^ D.M.factorization p) :=
      Nat.Coprime.pow_right _ (Nat.coprime_comm.mp ((Nat.Prime.coprime_iff_not_dvd hp.out).mpr hpMK))
    apply hcop.dvd_of_dvd_mul_left
    rw [Nat.ordProj_mul_ordCompl_eq_self]
    exact hMKM
  have hsh : ∀ z, D.a z ≠ 0 → D.θ z ^ MK = 1 := by
    intro z hz
    obtain ⟨y, hy⟩ := hshare z hz
    rw [hy, hθK y]
  have hshj : ∀ z, D.a z ≠ 0 → D.θ z ^ j = 1 := by
    intro z hz
    obtain ⟨t, ht⟩ := hMKj
    rw [ht, pow_mul, hsh z hz, one_pow]
  -- `ν_j(X)` is a sum of `j`-th roots of unity
  have hνS : ∃ S : Multiset ℂ, (∀ z ∈ S, z ^ j = 1) ∧ D.ν j X = S.sum := by
    obtain ⟨n, hn⟩ : ∃ n, j = n + 1 := ⟨j - 1, by omega⟩
    obtain ⟨S, hS, hsum⟩ := E.fsInd_eq_sum_roots n X
    exact ⟨S, by rw [hn]; exact hS, by rw [hDν, hn]; exact hsum⟩
  -- `dim X ∉ ℚ(ζ_j)`
  have hd : E.dimS X ∉ IntermediateField.adjoin ℚ ({D.ζ ^ (D.M / j)} : Set ℂ) := by
    intro hmem
    have hprim : IsPrimitiveRoot (D.ζ ^ (D.M / j)) j :=
      D.hζ.pow (Nat.pos_of_ne_zero hM0) (Nat.div_mul_cancel hjM).symm
    have hN0 : 0 < R.rankOneN X := h.one_le_rankOneN
    have hc0 : (c : ℂ) ≠ 0 := by
      have : c ≠ 0 := by
        rintro rfl
        simp at hcs
        omega
      exact_mod_cast this
    set K := IntermediateField.adjoin ℚ ({D.ζ ^ (D.M / j)} : Set ℂ)
    have hxK : (2 * E.dimS X - (R.rankOneKappa X : ℂ)) / c ∈ K :=
      K.div_mem (K.sub_mem (K.mul_mem (ofNat_mem K 2) hmem) (natCast_mem K _)) (natCast_mem K _)
    have hsq : ((2 * E.dimS X - (R.rankOneKappa X : ℂ)) / c) ^ 2 = ((s : ℤ) : ℂ) := by
      have hq := E.dimS_X_quadratic h
      have hcsC : ((R.rankOneKappa X : ℂ)) ^ 2 + 4 * (R.rankOneN X : ℂ) = (c : ℂ) ^ 2 * s := by
        exact_mod_cast hcs
      rw [div_pow, div_eq_iff (pow_ne_zero 2 hc0)]
      push_cast
      linear_combination 4 * hq + hcsC
    have hp2 : ¬ (p : ℤ) ^ 2 ∣ (s : ℤ) := by
      intro hdv
      have : p * p ∣ s := by
        rw [← pow_two]
        exact_mod_cast hdv
      exact hp.out.one_lt.ne' (Nat.isUnit_iff.mp (hs p this))
    exact not_sq_eq_of_mem_adjoin hj0 hprim p hpj (s : ℤ) (by exact_mod_cast hps) hp2 hxK hsq
  obtain ⟨u, hu, hu1, hid⟩ := D.pure_moment_conj h hirrd hshj dvd_rfl hjM hνS hd
  exact ⟨D, hDν, hDs, j, u, hjM, hpj, hshj, hu, hu1, hid⟩

end SphericalRealization

end AutoTQFT
