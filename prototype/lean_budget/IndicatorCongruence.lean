import FSIndRoots

/-!
# Indicator congruences

For a primitive `n`-th root of unity `ζ`, every `n`-th root of unity is `≡ 1 (mod 1 − ζ)` in the
ring of algebraic integers. Since `ν_n(V) = Tr E_V^{(n)}` is the sum of the `α_n(V)` eigenvalues of
an endomorphism of order dividing `n` on `Hom(𝟙, V^{⊗ n})` (`fsInd_eq_sum_roots`), where
`α_n(V) = dim Hom(𝟙, V^{⊗ n})`:

* `fsInd_sub_finrank_eq_mul`: `ν_n(V) − α_n(V) = (1 − ζ_n) y` with `y` an algebraic integer.
* `prime_dvd_of_eq_one_sub_mul`: for `n = p^b` (`b ≥ 1`), `(1 − ζ_n)` meets `ℤ` in `pℤ`.
* `fsInd_congr_of_int`: consequently, if `ν_{p^b}(V)` is a rational integer `m`, then
  `p ∣ m − α_{p^b}(V)`.

(For `n` not a prime power, `1 − ζ_n` is a unit and the congruence is empty; for `n = p^b` with
`b ≥ 2` the correct modulus is `1 − ζ_{p^b}`, not `1 − ζ_p`.)
-/

namespace AutoTQFT

open Polynomial CategoryTheory MonoidalCategory

/-- An `n`-th root of unity is `≡ 1` modulo `1 − ζ` for a primitive `n`-th root `ζ`. -/
theorem root_sub_one_eq_mul {n : ℕ} (hn : 0 < n) {ζ z : ℂ} (hζ : IsPrimitiveRoot ζ n)
    (hz : z ^ n = 1) : ∃ g : ℂ, IsIntegral ℤ g ∧ z - 1 = (1 - ζ) * g := by
  have : NeZero n := ⟨hn.ne'⟩
  obtain ⟨i, -, rfl⟩ := hζ.eq_pow_of_pow_eq_one hz
  refine ⟨-∑ j ∈ Finset.range i, ζ ^ j, ?_, ?_⟩
  · exact IsIntegral.neg (IsIntegral.sum _ fun j _ => (hζ.isIntegral hn).pow j)
  · have := geom_sum_mul ζ i
    linear_combination (-1 : ℂ) * this

/-- A sum of `n`-th roots of unity is congruent to its number of terms modulo `1 − ζ`. -/
theorem multiset_sum_sub_card_eq_mul {n : ℕ} (hn : 0 < n) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ n)
    (S : Multiset ℂ) (hS : ∀ z ∈ S, z ^ n = 1) :
    ∃ y : ℂ, IsIntegral ℤ y ∧ S.sum - (Multiset.card S : ℂ) = (1 - ζ) * y := by
  induction S using Multiset.induction_on with
  | empty => exact ⟨0, isIntegral_zero, by simp⟩
  | cons a S ih =>
    obtain ⟨y, hy, hyS⟩ := ih fun z hz => hS z (Multiset.mem_cons_of_mem hz)
    obtain ⟨g, hg, hga⟩ := root_sub_one_eq_mul hn hζ (hS a (Multiset.mem_cons_self a S))
    refine ⟨g + y, hg.add hy, ?_⟩
    rw [Multiset.sum_cons, Multiset.card_cons]
    push_cast
    linear_combination hga + hyS

/-- The trace of an endomorphism of order dividing `n` is congruent to the dimension modulo
`1 − ζ`. -/
theorem trace_sub_finrank_eq_mul {V : Type*} [AddCommGroup V] [Module ℂ V]
    [FiniteDimensional ℂ V] (f : Module.End ℂ V) {n : ℕ} (hn : 0 < n) (hf : f ^ n = 1)
    {ζ : ℂ} (hζ : IsPrimitiveRoot ζ n) :
    ∃ y : ℂ, IsIntegral ℤ y ∧
      LinearMap.trace ℂ V f - (Module.finrank ℂ V : ℂ) = (1 - ζ) * y := by
  have hroots : ∀ z ∈ f.charpoly.roots, z ^ n = 1 := by
    intro z hz
    have hroot : f.charpoly.IsRoot z := (Polynomial.mem_roots'.mp hz).2
    have hev := (Module.End.hasEigenvalue_iff_isRoot_charpoly f z).mpr hroot
    obtain ⟨v, hv⟩ := hev.exists_hasEigenvector
    have hpow : ∀ k : ℕ, (f ^ k) v = z ^ k • v := by
      intro k
      induction k with
      | zero => simp
      | succ k ih =>
        rw [pow_succ', Module.End.mul_apply, ih, map_smul, hv.apply_eq_smul, smul_smul, pow_succ]
    have h1 := hpow n
    rw [hf, Module.End.one_apply] at h1
    have h2 : (z ^ n - 1) • v = 0 := by rw [sub_smul, ← h1, one_smul, sub_self]
    rcases smul_eq_zero.mp h2 with h | h
    · exact sub_eq_zero.mp h
    · exact absurd h hv.2
  have hcard : Multiset.card f.charpoly.roots = Module.finrank ℂ V := by
    rw [splits_iff_card_roots.mp (IsAlgClosed.splits _), LinearMap.charpoly_natDegree]
  rw [Module.End.trace_eq_sum_roots_charpoly_of_splits (IsAlgClosed.splits _), ← hcard]
  exact multiset_sum_sub_card_eq_mul hn hζ _ hroots

/-- **`(1 − ζ_{p^b}) ∩ ℤ = pℤ`.** If an integer `r` is `(1 − ζ) y` with `ζ` a primitive
`p^(b+1)`-th root of unity and `y` an algebraic integer, then `p ∣ r`. -/
theorem prime_dvd_of_eq_one_sub_mul (p : ℕ) [hp : Fact p.Prime] (b : ℕ) {ζ : ℂ}
    (hζ : IsPrimitiveRoot ζ (p ^ (b + 1))) (r : ℤ) {y : ℂ} (hy : IsIntegral ℤ y)
    (hr : (r : ℂ) = (1 - ζ) * y) : (p : ℤ) ∣ r := by
  classical
  by_contra hnd
  have hpZ : Prime (p : ℤ) := Nat.prime_iff_prime_int.mp hp.out
  have hcop : IsCoprime (p : ℤ) r := (Irreducible.coprime_iff_not_dvd hpZ.irreducible).mpr hnd
  obtain ⟨u, v, huv⟩ := hcop
  have hn : 0 < p ^ (b + 1) := pow_pos hp.out.pos _
  set P := primitiveRoots (p ^ (b + 1)) ℂ with hP
  have hζP : ζ ∈ P := (mem_primitiveRoots hn).mpr hζ
  -- `p = ∏_{μ primitive} (1 - μ)`
  have hprod : (p : ℂ) = ∏ μ ∈ P, (1 - μ) := by
    have h1 := Polynomial.eval_one_cyclotomic_prime_pow (R := ℂ) (p := p) b
    rw [Polynomial.cyclotomic_eq_prod_X_sub_primitiveRoots hζ, Polynomial.eval_prod] at h1
    rw [← h1, hP]
    simp
  -- `1 - ζ = (1 - μ) h_μ` for every primitive `μ`
  have hdiv : ∀ μ ∈ P, ∃ h : ℂ, IsIntegral ℤ h ∧ 1 - ζ = (1 - μ) * h := by
    intro μ hμ
    have hμ' : IsPrimitiveRoot μ (p ^ (b + 1)) := (mem_primitiveRoots hn).mp hμ
    obtain ⟨g, hg, hgz⟩ := root_sub_one_eq_mul hn hμ' hζ.pow_eq_one
    exact ⟨-g, hg.neg, by linear_combination -hgz⟩
  choose! h hhI hh using hdiv
  -- `1 = (1 - ζ) c`
  set w := ∏ μ ∈ P.erase ζ, (1 - μ) with hw
  have hpw : (p : ℂ) = (1 - ζ) * w := by rw [hprod, hw, Finset.mul_prod_erase P _ hζP]
  have hwI : IsIntegral ℤ w := IsIntegral.prod _ fun μ hμ => isIntegral_one.sub
    (((mem_primitiveRoots hn).mp (Finset.mem_of_mem_erase hμ)).isIntegral hn)
  set c := (u : ℂ) * w + (v : ℂ) * y with hc
  have hcI : IsIntegral ℤ c := ((isIntegral_algebraMap (x := u)).mul hwI).add
    ((isIntegral_algebraMap (x := v)).mul hy)
  have h1c : (1 : ℂ) = (1 - ζ) * c := by
    have := congrArg (fun x : ℤ => (x : ℂ)) huv
    push_cast at this
    rw [hc]
    linear_combination -this + (u : ℂ) * hpw + (v : ℂ) * hr
  -- `1 = (1 - ζ)^|P| c^|P| = p (∏ h_μ) c^|P|`
  have hpow : (1 : ℂ) = (p : ℂ) * ((∏ μ ∈ P, h μ) * c ^ P.card) := by
    have e1 : (1 : ℂ) = (1 - ζ) ^ P.card * c ^ P.card := by
      rw [← mul_pow, ← h1c, one_pow]
    have e2 : (1 - ζ) ^ P.card = ∏ μ ∈ P, ((1 - μ) * h μ) := by
      rw [← Finset.prod_const]
      exact Finset.prod_congr rfl fun μ hμ => hh μ hμ
    rw [e1, e2, Finset.prod_mul_distrib, ← hprod]
    ring
  have hinvI : IsIntegral ℤ ((1 / p : ℚ) : ℂ) := by
    have hp0 : (p : ℂ) ≠ 0 := by exact_mod_cast hp.out.ne_zero
    have : ((1 / p : ℚ) : ℂ) = (∏ μ ∈ P, h μ) * c ^ P.card := by
      push_cast
      field_simp
      linear_combination hpow
    rw [this]
    exact (IsIntegral.prod _ fun μ hμ => hhI μ hμ).mul (hcI.pow _)
  have hinvQ : IsIntegral ℤ (1 / p : ℚ) :=
    (isIntegral_algHom_iff ((algebraMap ℚ ℂ).toIntAlgHom)
      (algebraMap ℚ ℂ).injective).mp hinvI
  obtain ⟨z, hz⟩ := IsIntegrallyClosed.isIntegral_iff.mp hinvQ
  have hz' : (z : ℚ) * p = 1 := by
    rw [show ((algebraMap ℤ ℚ) z) = (z : ℚ) from rfl] at hz
    rw [hz]
    field_simp [hp.out.ne_zero]
  have hzp : z * (p : ℤ) = 1 := by exact_mod_cast hz'
  have := Int.eq_one_or_neg_one_of_mul_eq_one' hzp
  rcases this with ⟨-, h2⟩ | ⟨-, h2⟩
  · exact hp.out.one_lt.ne' (by exact_mod_cast h2)
  · have : (0 : ℤ) ≤ p := by positivity
    omega

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- **Indicator congruence.** `ν_{n+1}(i) ≡ α_{n+1}(i) (mod 1 − ζ)` for a primitive
`(n+1)`-th root of unity `ζ`, where `α_{n+1}(i) = dim Hom(𝟙, S_i^{⊗(n+1)})`. -/
theorem fsInd_sub_finrank_eq_mul (n : ℕ) (i : ι) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ (n + 1)) :
    ∃ y : ℂ, IsIntegral ℤ y ∧
      E.fsInd (n + 1) i - (Module.finrank ℂ (𝟙_ E.C ⟶ tpow (E.S i) (n + 1)) : ℂ) =
        (1 - ζ) * y :=
  trace_sub_finrank_eq_mul _ n.succ_pos (E.fsEndLinear_pow (E.S i) n) hζ

/-- **Indicator congruence at prime powers, integer form.** If `ν_{p^(b+1)}(i)` is a rational
integer `m`, then `p ∣ m − dim Hom(𝟙, S_i^{⊗ p^(b+1)})`. -/
theorem fsInd_congr_of_int (p : ℕ) [hp : Fact p.Prime] (b : ℕ) (i : ι) (m : ℤ)
    (hm : E.fsInd (p ^ (b + 1)) i = m) :
    (p : ℤ) ∣ m - (Module.finrank ℂ (𝟙_ E.C ⟶ tpow (E.S i) (p ^ (b + 1))) : ℤ) := by
  have hn : 0 < p ^ (b + 1) := pow_pos hp.out.pos _
  obtain ⟨n, hn'⟩ : ∃ n, p ^ (b + 1) = n + 1 := ⟨p ^ (b + 1) - 1, by omega⟩
  have hζ := Complex.isPrimitiveRoot_exp (p ^ (b + 1)) hn.ne'
  set ζ := Complex.exp (2 * Real.pi * Complex.I / (p ^ (b + 1) : ℕ))
  rw [hn'] at hζ
  obtain ⟨y, hy, hyeq⟩ := E.fsInd_sub_finrank_eq_mul n i hζ
  rw [← hn'] at hyeq hζ
  rw [hm] at hyeq
  exact prime_dvd_of_eq_one_sub_mul p b hζ _ hy (by push_cast; exact hyeq)

end SphericalRealization

end AutoTQFT
