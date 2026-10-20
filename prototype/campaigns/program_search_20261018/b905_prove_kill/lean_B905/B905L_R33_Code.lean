import B905L_R33_TypeZero


/-!
# Round 33 (part 4): isotypic projectors, the Kronecker divisibility and the code bound

Abstract representation theory over `ℂ`:

* `projL`: the isotypic projectors of a genuine representation `π` of `F₂^m`
  (`projL_idem`, `pi_mul_projL`, `sum_projL`, `trace_pi_eq`).
* `kron_rank`: for a projective representation `ρ` of `F₂^r` and an idempotent `P` commuting with
  it, the averaged Kronecker square gives `2^r · rank E = ∑_a tr(ρ_a P) tr(P ρ_a⁻¹)`.
* `two_pow_dvd_of_sq`: `2^u ∣ N² → 2^⌈u/2⌉ ∣ N`.
-/

open Matrix Kronecker

namespace B905.LatticeL
namespace R33

open R20 R21 R25

/-! ### Isotypic projectors of a genuine representation -/

section Proj

variable {n : Type*} [Fintype n] [DecidableEq n] {m : ℕ}

/-- The isotypic projector `2^{-m} ∑_x χ_l(x) π(x)`. -/
noncomputable def projL (π : (Fin m → ZMod 2) → Matrix n n ℂ) (l : Fin m → ZMod 2) :
    Matrix n n ℂ :=
  ((2 : ℂ) ^ m)⁻¹ • ∑ x, (chi l x : ℂ) • π x

lemma chi_comm {s : ℕ} (l x : Fin s → ZMod 2) : chi l x = chi x l := by
  unfold chi; rw [dotProduct_comm]

lemma chi_sq_C {s : ℕ} (l x : Fin s → ZMod 2) : (chi l x : ℂ) * (chi l x : ℂ) = 1 := by
  have := chi_mul_self l x
  exact_mod_cast this

lemma card_vec (s : ℕ) : (Fintype.card (Fin s → ZMod 2) : ℂ) = 2 ^ s := by
  simp [ZMod.card]

variable {π : (Fin m → ZMod 2) → Matrix n n ℂ} (hπ : ∀ x y, π (x + y) = π x * π y)
include hπ

lemma pi_comm (x y : Fin m → ZMod 2) : π x * π y = π y * π x := by
  rw [← hπ, ← hπ, add_comm]

lemma pi_mul_projL (y l : Fin m → ZMod 2) : π y * projL π l = (chi l y : ℂ) • projL π l := by
  have key : π y * ∑ x, (chi l x : ℂ) • π x = (chi l y : ℂ) • ∑ x, (chi l x : ℂ) • π x := by
    rw [Finset.mul_sum, Finset.smul_sum]
    exact Fintype.sum_equiv (Equiv.addLeft y) _ _ (fun x => by
      simp only [Equiv.coe_addLeft]
      rw [Matrix.mul_smul, ← hπ, smul_smul, chi_add]
      congr 1
      push_cast
      linear_combination (-(chi l x : ℂ)) * chi_sq_C l y)
  unfold projL
  rw [Matrix.mul_smul, key, smul_comm (((2 : ℂ) ^ m)⁻¹) (chi l y : ℂ)]

lemma projL_comm (y l : Fin m → ZMod 2) : projL π l * π y = π y * projL π l := by
  unfold projL
  rw [Matrix.smul_mul, Matrix.mul_smul, Finset.sum_mul, Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun x _ => ?_)
  rw [Matrix.smul_mul, Matrix.mul_smul, pi_comm hπ]

lemma projL_idem (l : Fin m → ZMod 2) : projL π l * projL π l = projL π l := by
  have hdef : projL π l = ((2 : ℂ) ^ m)⁻¹ • ∑ x, (chi l x : ℂ) • π x := rfl
  have h2 : (2 : ℂ) ^ m ≠ 0 := pow_ne_zero _ two_ne_zero
  calc projL π l * projL π l
      = ((2 : ℂ) ^ m)⁻¹ • ∑ x, (chi l x : ℂ) • (π x * projL π l) := by
        rw [show projL π l * projL π l =
          (((2 : ℂ) ^ m)⁻¹ • ∑ x, (chi l x : ℂ) • π x) * projL π l from rfl]
        rw [Matrix.smul_mul, Finset.sum_mul]
        simp only [Matrix.smul_mul]
    _ = ((2 : ℂ) ^ m)⁻¹ • ∑ _x : Fin m → ZMod 2, projL π l := by
        congr 1
        refine Finset.sum_congr rfl (fun x _ => ?_)
        rw [pi_mul_projL hπ, smul_smul, chi_sq_C, one_smul]
    _ = projL π l := by
        rw [Finset.sum_const, Finset.card_univ, ← Nat.cast_smul_eq_nsmul ℂ, card_vec, smul_smul,
          inv_mul_cancel₀ h2, one_smul]

omit hπ in
lemma sum_projL (hπ0 : π 0 = 1) : ∑ l, projL π l = 1 := by
  have h2 : (2 : ℂ) ^ m ≠ 0 := pow_ne_zero _ two_ne_zero
  unfold projL
  rw [← Finset.smul_sum, Finset.sum_comm]
  simp only [← Finset.sum_smul]
  have e : ∀ x : Fin m → ZMod 2, (∑ l, (chi l x : ℂ)) = if x = 0 then (2 : ℂ) ^ m else 0 := by
    intro x
    have := R21.sum_chi x
    simp only [chi_comm _ x] at *
    rw [← Int.cast_sum, this]
    split_ifs <;> push_cast <;> rfl
  simp only [e, ite_smul, zero_smul, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  rw [hπ0, smul_smul, inv_mul_cancel₀ h2, one_smul]

lemma pi_eq_sum (hπ0 : π 0 = 1) (x : Fin m → ZMod 2) :
    π x = ∑ l, (chi l x : ℂ) • projL π l := by
  calc π x = π x * ∑ l, projL π l := by rw [sum_projL hπ0, Matrix.mul_one]
    _ = _ := by rw [Finset.mul_sum]; simp only [pi_mul_projL hπ]

lemma trace_pi_eq (hπ0 : π 0 = 1) (x : Fin m → ZMod 2) :
    (π x).trace = ∑ l, (chi l x : ℂ) * ((projL π l).rank : ℂ) := by
  rw [pi_eq_sum hπ hπ0 x, Matrix.trace_sum]
  refine Finset.sum_congr rfl (fun l _ => ?_)
  rw [Matrix.trace_smul, rank_eq_trace_idem_C _ (projL_idem hπ l), smul_eq_mul]

lemma sum_rank_projL (hπ0 : π 0 = 1) : ∑ l, ((projL π l).rank : ℂ) = Fintype.card n := by
  have := trace_pi_eq hπ hπ0 0
  rw [hπ0, Matrix.trace_one] at this
  rw [this]
  simp [chi_zero]

end Proj

lemma eq_zero_of_rank_zero {n : Type*} [Fintype n] [DecidableEq n] {P : Matrix n n ℂ}
    (h : P.rank = 0) : P = 0 := by
  rw [Matrix.rank, Submodule.finrank_eq_zero, LinearMap.range_eq_bot] at h
  ext i j
  have := congrFun (congrArg (fun f => f (Pi.single j 1)) h) i
  simpa [Matrix.mulVecLin_apply, mulVec_single_one] using this

/-! ### Number theory -/

lemma two_pow_dvd_of_sq {u N : ℕ} (h : 2 ^ u ∣ N ^ 2) : 2 ^ (u / 2 + u % 2) ∣ N := by
  rcases Nat.eq_zero_or_pos N with h0 | hN
  · rw [h0]; exact dvd_zero _
  · have hN' : N ≠ 0 := hN.ne'
    rw [Nat.prime_two.pow_dvd_iff_le_factorization (pow_ne_zero 2 hN'),
      Nat.factorization_pow] at h
    rw [Nat.prime_two.pow_dvd_iff_le_factorization hN']
    simp only [Finsupp.smul_apply, smul_eq_mul] at h
    omega

/-! ### The Kronecker square of a projective representation -/

section Kron

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

/-- The inverse `ρ(a)⁻¹ = (-1)^{q(a)} ρ(a)`. -/
noncomputable def minv (ρ : (Fin r → ZMod 2) → Matrix n n ℂ)
    (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2) (a : Fin r → ZMod 2) : Matrix n n ℂ :=
  sgnC (Δ a a) • ρ a

/-- The conjugation representation `ρ(a) ⊗ ρ(a)⁻ᵀ`. -/
noncomputable def kphi (ρ : (Fin r → ZMod 2) → Matrix n n ℂ)
    (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2) (a : Fin r → ZMod 2) :
    Matrix (n × n) (n × n) ℂ :=
  ρ a ⊗ₖ (minv ρ Δ a)ᵀ

omit [DecidableEq n] [Nonempty n] in
lemma minv_comm {P : Matrix n n ℂ} (hPc : ∀ a, ρ a * P = P * ρ a) (a : Fin r → ZMod 2) :
    minv ρ Δ a * P = P * minv ρ Δ a := by
  unfold minv; rw [Matrix.smul_mul, Matrix.mul_smul, hPc]

variable (hρ : IsProjRep ρ Δ)
include hρ

lemma minv_mul (a b : Fin r → ZMod 2) :
    minv ρ Δ b * minv ρ Δ a = sgnC (Δ a b) • minv ρ Δ (a + b) := by
  unfold minv
  rw [smul_mul_smul_comm, hρ.mul b a, smul_smul, smul_smul, hρ.q_add, add_comm b a]
  congr 1
  rw [← sgnC_add, ← sgnC_add, ← sgnC_add]
  congr 1
  unfold epsD
  generalize Δ a a = p1
  generalize Δ b b = p2
  generalize Δ a b = p3
  generalize Δ b a = p4
  revert p1 p2 p3 p4
  decide

lemma kphi_add (a b : Fin r → ZMod 2) : kphi ρ Δ (a + b) = kphi ρ Δ a * kphi ρ Δ b := by
  unfold kphi
  rw [← mul_kronecker_mul, ← Matrix.transpose_mul, minv_mul hρ, hρ.mul, Matrix.transpose_smul,
    smul_kronecker, kronecker_smul, smul_smul, sgnC_mul_self, one_smul]

/-- **The Kronecker rank identity.** -/
theorem kron_rank {P : Matrix n n ℂ} (hPP : P * P = P) (hPc : ∀ a, ρ a * P = P * ρ a) :
    ∃ k : ℕ, (k : ℂ) * 2 ^ r = ∑ a, (ρ a * P).trace * (P * minv ρ Δ a).trace := by
  set K : Matrix (n × n) (n × n) ℂ := P ⊗ₖ Pᵀ with hK
  have hKK : K * K = K := by
    rw [hK, ← mul_kronecker_mul, ← Matrix.transpose_mul, hPP]
  have hKc : ∀ a, kphi ρ Δ a * K = K * kphi ρ Δ a := by
    intro a
    unfold kphi
    rw [hK, ← mul_kronecker_mul, ← mul_kronecker_mul, ← Matrix.transpose_mul,
      ← Matrix.transpose_mul, hPc, minv_comm hPc]
  have h2 : (2 : ℂ) ^ r ≠ 0 := pow_ne_zero _ two_ne_zero
  set E : Matrix (n × n) (n × n) ℂ := ((2 : ℂ) ^ r)⁻¹ • ∑ a, kphi ρ Δ a * K with hE
  have hEE : E * E = E := by
    have hsum : ∀ a, ∑ b, (kphi ρ Δ a * K) * (kphi ρ Δ b * K) = ∑ c, kphi ρ Δ c * K := by
      intro a
      refine Fintype.sum_equiv (Equiv.addLeft a) _ _ (fun b => ?_)
      simp only [Equiv.coe_addLeft]
      rw [kphi_add hρ, Matrix.mul_assoc, ← Matrix.mul_assoc K, ← hKc, Matrix.mul_assoc,
        hKK, Matrix.mul_assoc]
    rw [hE, Matrix.smul_mul, Matrix.mul_smul, smul_smul, Finset.sum_mul_sum,
      Finset.sum_congr rfl (fun a _ => hsum a), Finset.sum_const, Finset.card_univ,
      ← Nat.cast_smul_eq_nsmul ℂ, card_vec, smul_smul]
    congr 1
    field_simp
  have hr := rank_eq_trace_idem_C E hEE
  refine ⟨E.rank, ?_⟩
  rw [hr, hE, Matrix.trace_smul, Matrix.trace_sum, smul_eq_mul, mul_comm, ← mul_assoc,
    mul_inv_cancel₀ h2, one_mul]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  unfold kphi
  rw [hK, ← mul_kronecker_mul, trace_kronecker, ← Matrix.transpose_mul, Matrix.trace_transpose]

end Kron

/-! ### The radical and the genuine part of a projective representation -/

section Bound

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

lemma q_zero (hρ : IsProjRep ρ Δ) : Δ 0 0 = 0 := by
  have h := hρ.sq 0
  rw [hρ.zero, Matrix.one_mul] at h
  apply smul_one_inj (n := n)
  rw [sgnC_zero, one_smul]; exact h.symm

lemma epsD_zero_left (hρ : IsProjRep ρ Δ) (b : Fin r → ZMod 2) : epsD Δ 0 b = 0 := by
  rw [epsD_comm, hρ.epsD_zero_right]

/-- The elements of the radical of the commutator pairing on which `q` vanishes. -/
def radQ (hρ : IsProjRep ρ Δ) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | Δ a a = 0 ∧ ∀ b, epsD Δ a b = 0}
  add_mem' := by
    rintro a b ⟨ha, ha'⟩ ⟨hb, hb'⟩
    refine ⟨?_, fun c => ?_⟩
    · rw [hρ.q_add, ha, hb, ha' b, add_zero, add_zero]
    · rw [hρ.epsD_add_left, ha', hb', add_zero]
  zero_mem' := ⟨q_zero hρ, epsD_zero_left hρ⟩
  smul_mem' := by
    rintro c a ha
    rcases zmod2_eq_zero_or_one c with h | h
    · rw [h, zero_smul]; exact ⟨q_zero hρ, epsD_zero_left hρ⟩
    · rw [h, one_smul]; exact ha

variable (hρ : IsProjRep ρ Δ)
include hρ

lemma mem_radQ {a : Fin r → ZMod 2} : a ∈ radQ hρ ↔ Δ a a = 0 ∧ ∀ b, epsD Δ a b = 0 :=
  Iff.rfl

/-- A basis of `radQ`. -/
noncomputable def hvec (i : Fin (Module.finrank (ZMod 2) (radQ hρ))) : Fin r → ZMod 2 :=
  (Module.finBasis (ZMod 2) (radQ hρ) i : Fin r → ZMod 2)

lemma lc_eq (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    lc (hvec hρ) x = ((Module.finBasis (ZMod 2) (radQ hρ)).equivFun.symm x : Fin r → ZMod 2) := by
  rw [Module.Basis.equivFun_symm_apply, Submodule.coe_sum]
  rfl

lemma lc_mem (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    lc (hvec hρ) x ∈ radQ hρ := by
  rw [lc_eq]; exact Submodule.coe_mem _

lemma lc_inj : Function.Injective (lc (hvec hρ)) := by
  intro x y h
  rw [lc_eq, lc_eq] at h
  exact (Module.finBasis (ZMod 2) (radQ hρ)).equivFun.symm.injective (Subtype.ext h)

lemma lc_surj {a : Fin r → ZMod 2} (ha : a ∈ radQ hρ) : ∃ x, lc (hvec hρ) x = a := by
  refine ⟨(Module.finBasis (ZMod 2) (radQ hρ)).equivFun ⟨a, ha⟩, ?_⟩
  rw [lc_eq, LinearEquiv.symm_apply_apply]

lemma lc_zero : lc (hvec hρ) 0 = 0 := by simp [lc]

lemma rho_comm_rad {a' : Fin r → ZMod 2} (ha' : a' ∈ radQ hρ) (a : Fin r → ZMod 2) :
    ρ a * ρ a' = ρ a' * ρ a := by
  rw [hρ.mul_comm' a a', epsD_comm, ha'.2 a, sgnC_zero, one_smul]

lemma hvec_comm : ∀ i j, (ρ ∘ hvec hρ) i * (ρ ∘ hvec hρ) j = (ρ ∘ hvec hρ) j * (ρ ∘ hvec hρ) i := by
  intro i j
  simp only [Function.comp_apply]
  exact rho_comm_rad hρ (Submodule.coe_mem _) _

lemma hvec_sq : ∀ i, (ρ ∘ hvec hρ) i * (ρ ∘ hvec hρ) i = 1 := by
  intro i
  simp only [Function.comp_apply]
  have hm : hvec hρ i ∈ radQ hρ := Submodule.coe_mem _
  rw [hρ.sq, hm.1, sgnC_zero, one_smul]

/-- The genuine representation of `radQ ≅ F₂^m`. -/
noncomputable def piR : (Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) → Matrix n n ℂ :=
  pw (hvec_comm hρ)

lemma piR_add (x y : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    piR hρ (x + y) = piR hρ x * piR hρ y := pw_add _ (hvec_sq hρ) x y

lemma piR_sign (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    ∃ c : ZMod 2, piR hρ x = sgnC c • ρ (lc (hvec hρ) x) :=
  pw_eq_sign hρ (hvec hρ) (hvec_comm hρ) x

lemma rho_eq_sign (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    ∃ c : ZMod 2, ρ (lc (hvec hρ) x) = sgnC c • piR hρ x := by
  obtain ⟨c, hc⟩ := piR_sign hρ x
  exact ⟨c, by rw [hc, smul_smul, sgnC_mul_self, one_smul]⟩

lemma piR_zero : piR hρ 0 = 1 := by
  obtain ⟨c, hc⟩ := piR_sign hρ 0
  have h1 := piR_add hρ 0 0
  rw [add_zero, hc, lc_zero, hρ.zero, smul_mul_smul_comm, Matrix.one_mul, sgnC_mul_self,
    one_smul] at h1
  rw [hc, lc_zero, hρ.zero]; exact h1

lemma rho_comm_piR (a : Fin r → ZMod 2) (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    ρ a * piR hρ x = piR hρ x * ρ a := by
  obtain ⟨c, hc⟩ := piR_sign hρ x
  rw [hc, Matrix.mul_smul, Matrix.smul_mul, rho_comm_rad hρ (lc_mem hρ x)]

lemma rho_comm_projL (a : Fin r → ZMod 2) (l : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    ρ a * projL (piR hρ) l = projL (piR hρ) l * ρ a := by
  unfold projL
  rw [Matrix.mul_smul, Matrix.smul_mul, Finset.mul_sum, Finset.sum_mul]
  congr 1
  refine Finset.sum_congr rfl (fun x _ => ?_)
  rw [Matrix.mul_smul, Matrix.smul_mul, rho_comm_piR]

lemma rho_minv (b : Fin r → ZMod 2) : ρ b * minv ρ Δ b = 1 := by
  unfold minv; rw [Matrix.mul_smul, hρ.sq, smul_smul, sgnC_mul_self, one_smul]

lemma minv_rho (b : Fin r → ZMod 2) : minv ρ Δ b * ρ b = 1 := by
  unfold minv; rw [Matrix.smul_mul, hρ.sq, smul_smul, sgnC_mul_self, one_smul]

/-- Anticommuting elements kill traces against central idempotents. -/
lemma trace_zero_of_eps {P : Matrix n n ℂ} (hPc : ∀ a, ρ a * P = P * ρ a)
    (a b : Fin r → ZMod 2) (hab : epsD Δ a b = 1) : (ρ a * P).trace = 0 := by
  have e1 : ρ b * ρ a = -(ρ a * ρ b) := by
    rw [hρ.mul_comm' b a, epsD_comm, hab, sgnC_one, neg_one_smul]
  have h : (ρ a * P).trace = -(ρ a * P).trace := by
    calc (ρ a * P).trace = (minv ρ Δ b * (ρ b * ρ a * P)).trace := by
          rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, minv_rho hρ, Matrix.one_mul]
      _ = (ρ b * ρ a * P * minv ρ Δ b).trace := Matrix.trace_mul_comm _ _
      _ = (ρ b * ρ a * minv ρ Δ b * P).trace := by
          rw [Matrix.mul_assoc (ρ b * ρ a) P, ← minv_comm hPc, ← Matrix.mul_assoc]
      _ = -(ρ a * P).trace := by
          rw [e1, Matrix.neg_mul, Matrix.neg_mul, Matrix.mul_assoc (ρ a) (ρ b), rho_minv hρ,
            Matrix.mul_one, Matrix.trace_neg]
  have h2 : (2 : ℂ) * (ρ a * P).trace = 0 := by linear_combination h
  rcases mul_eq_zero.1 h2 with h3 | h3
  · norm_num at h3
  · exact h3

lemma transpose_G (G : Matrix n n ℂ) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G) (a : Fin r → ZMod 2) :
    (ρ a)ᵀ * G = G * minv ρ Δ a := by
  calc (ρ a)ᵀ * G = (ρ a)ᵀ * G * (ρ a * minv ρ Δ a) := by rw [rho_minv hρ, Matrix.mul_one]
    _ = G * minv ρ Δ a := by rw [← Matrix.mul_assoc, hiso]

/-- Elements with `q = 1` kill traces against `G`-symmetric central idempotents. -/
lemma trace_zero_of_q (G : Matrix n n ℂ) (hG2 : G * G = 1)
    (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G) {P : Matrix n n ℂ} (hPG : Pᵀ * G = G * P)
    (a : Fin r → ZMod 2) (hq : Δ a a = 1) : (ρ a * P).trace = 0 := by
  have hT : (ρ a)ᵀ * G = -(G * ρ a) := by
    rw [transpose_G hρ G hiso, minv, hq, sgnC_one, neg_one_smul, Matrix.mul_neg]
  have h : (ρ a * P).trace = -(ρ a * P).trace := by
    calc (ρ a * P).trace = (Pᵀ * (ρ a)ᵀ).trace := by
          rw [← Matrix.transpose_mul, Matrix.trace_transpose]
      _ = (Pᵀ * ((ρ a)ᵀ * G) * G).trace := by
          rw [Matrix.mul_assoc, Matrix.mul_assoc, hG2, Matrix.mul_one]
      _ = -((Pᵀ * G) * (ρ a * G)).trace := by
          rw [hT, Matrix.mul_neg, Matrix.neg_mul, Matrix.trace_neg]
          simp only [Matrix.mul_assoc]
      _ = -(G * (P * ρ a * G)).trace := by
          rw [hPG]; simp only [Matrix.mul_assoc]
      _ = -(P * ρ a * G * G).trace := by rw [Matrix.trace_mul_comm G]
      _ = -(ρ a * P).trace := by
          rw [Matrix.mul_assoc, hG2, Matrix.mul_one, Matrix.trace_mul_comm]
  have h2 : (2 : ℂ) * (ρ a * P).trace = 0 := by linear_combination h
  rcases mul_eq_zero.1 h2 with h3 | h3
  · norm_num at h3
  · exact h3

end Bound

/-! ### The weighted code of a family of multiplicities -/

lemma div_gcd_dvd_of {d w : ℕ} (hd : d ∣ 32) (h : 8 ∣ d * w) : 8 / Nat.gcd 8 d ∣ w := by
  have hd32 : d ≤ 32 := Nat.le_of_dvd (by norm_num) hd
  interval_cases d <;> (try norm_num at hd) <;> (try norm_num) <;> omega

/-- **The code of a multiplicity function.**  Positions: `N l / d` copies of each character `l`;
the word of `(x, c)` is `l ↦ l·x + c`. -/
theorem code_exists {m : ℕ} (N : (Fin m → ZMod 2) → ℕ) {d : ℕ} (hd0 : 0 < d)
    (hd : ∀ l, d ∣ N l) (hsum : ∑ l, N l = 32) :
    ∃ Φ : ((Fin m → ZMod 2) × ZMod 2) →ₗ[ZMod 2] (Fin (32 / d) → ZMod 2),
      (∀ v, d * weight (Φ v) = ∑ l, N l * (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0)) ∧
      (∀ v, Φ v = 0 → ∀ l, N l ≠ 0 → l ⬝ᵥ v.1 + v.2 = 0) := by
  classical
  have hcard : Fintype.card (Σ l : (Fin m → ZMod 2), Fin (N l / d)) = 32 / d := by
    rw [Fintype.card_sigma]
    simp only [Fintype.card_fin]
    have h1 : d * ∑ l, N l / d = 32 := by
      rw [Finset.mul_sum, ← hsum]
      exact Finset.sum_congr rfl (fun l _ => Nat.mul_div_cancel' (hd l))
    rw [← h1, Nat.mul_div_cancel_left _ hd0]
  set e : Fin (32 / d) ≃ (Σ l : (Fin m → ZMod 2), Fin (N l / d)) :=
    (Fintype.equivFinOfCardEq hcard).symm with he
  let Φ : ((Fin m → ZMod 2) × ZMod 2) →ₗ[ZMod 2] (Fin (32 / d) → ZMod 2) :=
    { toFun := fun v p => (e p).1 ⬝ᵥ v.1 + v.2
      map_add' := by
        intro v w; funext p
        simp only [Prod.fst_add, Prod.snd_add, dotProduct_add, Pi.add_apply]; ring
      map_smul' := by
        intro c v; funext p
        simp only [Prod.smul_fst, Prod.smul_snd, dotProduct_smul, Pi.smul_apply, smul_eq_mul,
          RingHom.id_apply]; ring }
  refine ⟨Φ, fun v => ?_, fun v hv l hl => ?_⟩
  · have hw : weight (Φ v) = ∑ l, N l / d * (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) := by
      unfold weight
      rw [Finset.card_filter]
      rw [show (∑ p : Fin (32 / d), if Φ v p ≠ 0 then 1 else 0) =
          ∑ j : (Σ l : (Fin m → ZMod 2), Fin (N l / d)),
            (if j.1 ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) from
        Fintype.sum_equiv e _ _ (fun p => rfl)]
      rw [Fintype.sum_sigma]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rw [Fintype.sum_congr _ (fun _ => if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0) (fun y => rfl),
        Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul]
    rw [hw, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rw [← mul_assoc, Nat.mul_div_cancel' (hd l)]
  · have hpos : 0 < N l / d := Nat.div_pos (Nat.le_of_dvd (Nat.pos_of_ne_zero hl) (hd l)) hd0
    have := congrFun hv (e.symm ⟨l, ⟨0, hpos⟩⟩)
    simpa [Φ] using this

/-! ### The multiplicities of the radical are divisible by `2^⌈(r-m)/2⌉` -/

section Mult

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}
  (hρ : IsProjRep ρ Δ)
include hρ

lemma piR_G (G : Matrix n n ℂ) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    (piR hρ x)ᵀ * G = G * piR hρ x := by
  obtain ⟨c, hc⟩ := piR_sign hρ x
  rw [hc, Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, transpose_G hρ G hiso, minv,
    (lc_mem hρ x).1, sgnC_zero, one_smul]

lemma projL_G (G : Matrix n n ℂ) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (l : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    (projL (piR hρ) l)ᵀ * G = G * projL (piR hρ) l := by
  unfold projL
  rw [Matrix.transpose_smul, Matrix.transpose_sum, Matrix.smul_mul, Matrix.mul_smul,
    Finset.sum_mul, Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun x _ => ?_)
  rw [Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, piR_G hρ G hiso]

lemma trace_piR_projL (x l : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    (piR hρ x * projL (piR hρ) l).trace = (chi l x : ℂ) * ((projL (piR hρ) l).rank : ℂ) := by
  rw [pi_mul_projL (piR_add hρ), Matrix.trace_smul,
    rank_eq_trace_idem_C _ (projL_idem (piR_add hρ) l), smul_eq_mul]

lemma sum_trace_sq (G : Matrix n n ℂ) (hG2 : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (l : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    ∑ a, (ρ a * projL (piR hρ) l).trace * (projL (piR hρ) l * minv ρ Δ a).trace =
      2 ^ Module.finrank (ZMod 2) (radQ hρ) * ((projL (piR hρ) l).rank : ℂ) ^ 2 := by
  classical
  set P := projL (piR hρ) l with hP
  have hout : ∀ a, a ∉ radQ hρ → (ρ a * P).trace = 0 := by
    intro a ha
    by_cases hq : Δ a a = 0
    · have : ¬ ∀ b, epsD Δ a b = 0 := fun h => ha ⟨hq, h⟩
      push_neg at this
      obtain ⟨b, hb⟩ := this
      have hb1 : epsD Δ a b = 1 := by
        rcases zmod2_eq_zero_or_one (epsD Δ a b) with h | h
        · exact absurd h hb
        · exact h
      exact trace_zero_of_eps hρ (fun a => rho_comm_projL hρ a l) a b hb1
    · have hq1 : Δ a a = 1 := by
        rcases zmod2_eq_zero_or_one (Δ a a) with h | h
        · exact absurd h hq
        · exact h
      exact trace_zero_of_q hρ G hG2 hiso (projL_G hρ G hiso l) a hq1
  rw [← Finset.sum_subset (Finset.subset_univ (Finset.univ.image (lc (hvec hρ))))
    (fun a _ ha => by
      have ha' : a ∉ radQ hρ := by
        intro hm
        obtain ⟨x, hx⟩ := lc_surj hρ hm
        exact ha (Finset.mem_image.2 ⟨x, Finset.mem_univ _, hx⟩)
      rw [hout a ha', zero_mul])]
  rw [Finset.sum_image (fun x _ y _ h => lc_inj hρ h)]
  have hterm : ∀ x, (ρ (lc (hvec hρ) x) * P).trace * (P * minv ρ Δ (lc (hvec hρ) x)).trace =
      (P.rank : ℂ) ^ 2 := by
    intro x
    obtain ⟨c, hc⟩ := rho_eq_sign hρ x
    have hq := (lc_mem hρ x).1
    rw [minv, hq, sgnC_zero, one_smul, hc, Matrix.smul_mul, Matrix.mul_smul, Matrix.trace_smul,
      Matrix.trace_smul, Matrix.trace_mul_comm P, hP, trace_piR_projL, smul_eq_mul]
    have hs : sgnC c * sgnC c = 1 := sgnC_mul_self c
    have hχ := chi_sq_C l x
    linear_combination ((chi l x : ℂ) * ((projL (piR hρ) l).rank : ℂ)) ^ 2 * hs +
      ((projL (piR hρ) l).rank : ℂ) ^ 2 * hχ
  rw [Finset.sum_congr rfl (fun x _ => hterm x), Finset.sum_const, Finset.card_univ,
    ← Nat.cast_smul_eq_nsmul ℂ, card_vec, smul_eq_mul]

lemma finrank_radQ_le : Module.finrank (ZMod 2) (radQ hρ) ≤ r := by
  have := Submodule.finrank_le (radQ hρ)
  rwa [Module.finrank_fin_fun] at this

lemma rank_dvd (G : Matrix n n ℂ) (hG2 : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (l : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    2 ^ (r - Module.finrank (ZMod 2) (radQ hρ)) ∣ (projL (piR hρ) l).rank ^ 2 := by
  obtain ⟨k, hk⟩ := kron_rank hρ (projL_idem (piR_add hρ) l) (fun a => rho_comm_projL hρ a l)
  rw [sum_trace_sq hρ G hG2 hiso l] at hk
  have hk' : k * 2 ^ r = 2 ^ Module.finrank (ZMod 2) (radQ hρ) * (projL (piR hρ) l).rank ^ 2 := by
    exact_mod_cast hk
  have hM := finrank_radQ_le hρ
  have hp := pow_sub_mul_pow 2 hM
  refine ⟨k, ?_⟩
  apply Nat.eq_of_mul_eq_mul_right (pow_pos (by norm_num : 0 < 2)
    (Module.finrank (ZMod 2) (radQ hρ)))
  rw [mul_comm _ (2 ^ Module.finrank (ZMod 2) (radQ hρ)), ← hk', ← hp]
  ring

end Mult

/-! ### The code bound -/

lemma arith_r_le {r M u : ℕ} (h1 : M ≤ r) (h2 : u = r - M)
    (h3 : 2 * (u / 2) + u % 2 + (M + 1) ≤ 5 * 32 / 16 + 1) : r ≤ 10 := by
  omega

section CodeBound

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}
  {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}
  (hρ : IsProjRep ρ Δ)
include hρ

lemma sum_rank_nat (hn : Fintype.card n = 32) :
    ∑ l, (projL (piR hρ) l).rank = 32 := by
  have h := sum_rank_projL (piR_add hρ) (piR_zero hρ)
  rw [hn] at h
  exact_mod_cast h

lemma trace_piR_eq (hn : Fintype.card n = 32)
    (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    (piR hρ x).trace = (((32 : ℤ) - 2 * ((∑ l, (projL (piR hρ) l).rank *
      (if l ⬝ᵥ x ≠ 0 then 1 else 0) : ℕ) : ℤ) : ℤ) : ℂ) := by
  rw [trace_pi_eq (piR_add hρ) (piR_zero hρ)]
  have hchi : ∀ l, (chi l x : ℂ) * ((projL (piR hρ) l).rank : ℂ) =
      ((projL (piR hρ) l).rank : ℂ) - 2 * (((projL (piR hρ) l).rank *
        (if l ⬝ᵥ x ≠ 0 then 1 else 0) : ℕ) : ℂ) := by
    intro l
    unfold chi
    split_ifs with h1 h2 <;> first | exact absurd h1 h2 | push_cast <;> ring
  rw [Finset.sum_congr rfl (fun l _ => hchi l), Finset.sum_sub_distrib, ← Finset.mul_sum]
  have h := sum_rank_projL (piR_add hρ) (piR_zero hρ)
  rw [hn] at h
  rw [h]
  push_cast
  ring

lemma eight_dvd_S (hn : Fintype.card n = 32)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) :
    8 ∣ ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) := by
  by_cases hx : x = 0
  · subst hx
    simp
  have ha : lc (hvec hρ) x ≠ 0 := by
    intro h
    exact hx (lc_inj hρ (h.trans (lc_zero hρ).symm))
  obtain ⟨t, ht, h16⟩ := htr _ ha (lc_mem hρ x).1
  obtain ⟨c, hc⟩ := piR_sign hρ x
  have h1 := trace_piR_eq hρ hn x
  rw [hc, Matrix.trace_smul, ht, smul_eq_mul] at h1
  set S := ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0)
  rcases zmod2_eq_zero_or_one c with h | h
  · rw [h, sgnC_zero, one_mul] at h1
    have h2 : t = 32 - 2 * (S : ℤ) := by exact_mod_cast h1
    omega
  · rw [h, sgnC_one, neg_one_mul] at h1
    have h2 : -t = 32 - 2 * (S : ℤ) := by exact_mod_cast h1
    omega

lemma eight_dvd_weight (hn : Fintype.card n = 32)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t) {d : ℕ}
    {Φ : ((Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) × ZMod 2) →ₗ[ZMod 2]
      (Fin (32 / d) → ZMod 2)}
    (hΦ : ∀ v, d * weight (Φ v) = ∑ l, (projL (piR hρ) l).rank *
      (if l ⬝ᵥ v.1 + v.2 ≠ 0 then 1 else 0)) (v) : 8 ∣ d * weight (Φ v) := by
  rw [hΦ]
  obtain ⟨x, c⟩ := v
  have hS := eight_dvd_S hρ hn htr x
  rcases zmod2_eq_zero_or_one c with h | h
  · subst h; simpa using hS
  · subst h
    have hsum := sum_rank_nat hρ hn
    have e : ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x + 1 ≠ 0 then 1 else 0) +
        ∑ l, (projL (piR hρ) l).rank * (if l ⬝ᵥ x ≠ 0 then 1 else 0) = 32 := by
      rw [← Finset.sum_add_distrib, ← hsum]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rcases zmod2_eq_zero_or_one (l ⬝ᵥ x) with h | h <;> rw [h] <;>
        simp [show (1 : ZMod 2) + 1 = 0 by decide]
    simp only at e ⊢
    omega

lemma piR_scalar_of_ker (x : Fin (Module.finrank (ZMod 2) (radQ hρ)) → ZMod 2) (c : ZMod 2)
    (hk : ∀ l, (projL (piR hρ) l).rank ≠ 0 → l ⬝ᵥ x + c = 0) :
    piR hρ x = sgnC c • 1 := by
  rw [pi_eq_sum (piR_add hρ) (piR_zero hρ) x, ← sum_projL (π := piR hρ) (piR_zero hρ),
    Finset.smul_sum]
  refine Finset.sum_congr rfl (fun l _ => ?_)
  by_cases hl : (projL (piR hρ) l).rank = 0
  · rw [eq_zero_of_rank_zero hl, smul_zero, smul_zero]
  · have h1 := hk l hl
    have h2 : l ⬝ᵥ x = c := by
      rcases zmod2_eq_zero_or_one (l ⬝ᵥ x) with h | h <;>
        rcases zmod2_eq_zero_or_one c with h' | h' <;> rw [h, h'] at h1 ⊢ <;> revert h1 <;> decide
    have h3 : (chi l x : ℂ) = sgnC c := by
      unfold chi sgnC; rw [h2]; split_ifs <;> simp
    rw [h3]

/-- **The code bound.** A projective representation of `F₂^r` on a 32-dimensional space which
preserves a symmetric form `G`, has traces divisible by 16 on nonzero elements with `q = 0`,
has at most one nonzero scalar element, and has `q ≡ 0` whenever it has one, satisfies
`r ≤ 10`. -/
theorem code_bound (hn : Fintype.card n = 32) (G : Matrix n n ℂ) (hG2 : G * G = 1)
    (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (htr : ∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t)
    (hscal : ∀ a b (c c' : ℂ), a ≠ 0 → b ≠ 0 → ρ a = c • 1 → ρ b = c' • 1 → a = b)
    (hz : ∀ z (c : ℂ), z ≠ 0 → ρ z = c • 1 → ∀ a, Δ a a = 0) : r ≤ 10 := by
  classical
  set M := Module.finrank (ZMod 2) (radQ hρ) with hMdef
  have hsum := sum_rank_nat hρ hn
  have hMr := finrank_radQ_le hρ
  -- a kernel vector gives a scalar element
  have hkerscal : ∀ (x : Fin M → ZMod 2) (c : ZMod 2),
      (∀ l, (projL (piR hρ) l).rank ≠ 0 → l ⬝ᵥ x + c = 0) →
      (x = 0 → c = 0) ∧ (x ≠ 0 → lc (hvec hρ) x ≠ 0 ∧ ∃ c' : ℂ, ρ (lc (hvec hρ) x) = c' • 1) := by
    intro x c hk
    have hp := piR_scalar_of_ker hρ x c hk
    refine ⟨fun hx => ?_, fun hx => ⟨fun h => hx (lc_inj hρ (h.trans (lc_zero hρ).symm)), ?_⟩⟩
    · subst hx
      rw [piR_zero] at hp
      exact smul_one_inj (n := n) (u := c) (v := 0) (by rw [← hp, sgnC_zero, one_smul])
    · obtain ⟨c0, hc0⟩ := rho_eq_sign hρ x
      exact ⟨sgnC c0 * sgnC c, by rw [hc0, hp, smul_smul]⟩
  have hdom : Module.finrank (ZMod 2) ((Fin M → ZMod 2) × ZMod 2) = M + 1 := by
    rw [Module.finrank_prod, Module.finrank_fin_fun, Module.finrank_self]
  by_cases hS : ∃ z, ∃ c : ℂ, z ≠ 0 ∧ ρ z = c • 1
  · -- special case: `q ≡ 0`, the radical is everything
    obtain ⟨z, c, hz0, hzc⟩ := hS
    have hq0 := hz z c hz0 hzc
    have htop : radQ hρ = ⊤ := by
      rw [Submodule.eq_top_iff']
      intro a
      refine ⟨hq0 a, fun b => ?_⟩
      have := hρ.q_add a b
      rw [hq0, hq0, hq0, zero_add, zero_add] at this
      exact this.symm
    have hM : M = r := by
      rw [hMdef, htop, finrank_top, Module.finrank_fin_fun]
    obtain ⟨Φ, hΦ, hker⟩ := code_exists (fun l => (projL (piR hρ) l).rank) (d := 1)
      (by norm_num) (fun l => one_dvd _) hsum
    have hTE : TriplyEven (LinearMap.range Φ) := by
      rintro v ⟨w, rfl⟩
      simpa using eight_dvd_weight hρ hn htr hΦ w
    have hliu := liu_bound (LinearMap.range Φ) hTE
    have hrn := LinearMap.finrank_range_add_finrank_ker Φ
    rw [hdom] at hrn
    -- the kernel has dimension at most one
    have hk1 : Module.finrank (ZMod 2) (LinearMap.ker Φ) ≤ 1 := by
      by_cases hbot : LinearMap.ker Φ = ⊥
      · rw [hbot, finrank_bot]; omega
      obtain ⟨w0, hw0, hw0ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hbot
      have hle : LinearMap.ker Φ ≤ Submodule.span (ZMod 2) {w0} := by
        intro w hw
        by_cases hw' : w = 0
        · rw [hw']; exact Submodule.zero_mem _
        suffices w = w0 by rw [this]; exact Submodule.subset_span rfl
        obtain ⟨x, c⟩ := w
        obtain ⟨x0, c0⟩ := w0
        have k1 := hkerscal x c (hker _ hw)
        have k0 := hkerscal x0 c0 (hker _ hw0)
        have hx : x ≠ 0 := fun h => hw' (by rw [h, k1.1 h]; rfl)
        have hx0 : x0 ≠ 0 := fun h => hw0ne (by rw [h, k0.1 h]; rfl)
        obtain ⟨ha, c1, hc1⟩ := k1.2 hx
        obtain ⟨ha0, c2, hc2⟩ := k0.2 hx0
        have hxx : x = x0 := lc_inj hρ (hscal _ _ c1 c2 ha ha0 hc1 hc2)
        subst hxx
        have p1 := piR_scalar_of_ker hρ x c (hker _ hw)
        have p0 := piR_scalar_of_ker hρ x c0 (hker _ hw0)
        rw [smul_one_inj (n := n) (p1.symm.trans p0)]
      have := Submodule.finrank_mono hle
      have h2 := finrank_span_singleton (K := ZMod 2) hw0ne
      omega
    omega
  · -- generic case: the code map is injective
    push_neg at hS
    set u := r - M with hu
    set d := 2 ^ (u / 2 + u % 2) with hd
    have hdN : ∀ l, d ∣ (projL (piR hρ) l).rank := fun l =>
      two_pow_dvd_of_sq (rank_dvd hρ G hG2 hiso l)
    have hd0 : 0 < d := by rw [hd]; positivity
    have hd32 : d ∣ 32 := by
      rw [← hsum]; exact Finset.dvd_sum (fun l _ => hdN l)
    obtain ⟨Φ, hΦ, hker⟩ := code_exists (fun l => (projL (piR hρ) l).rank) hd0 hdN hsum
    have hinj : Function.Injective Φ := by
      rw [← LinearMap.ker_eq_bot, Submodule.eq_bot_iff]
      rintro ⟨x, c⟩ hw
      have k := hkerscal x c (hker _ hw)
      by_cases hx : x = 0
      · rw [hx, k.1 hx]; rfl
      · obtain ⟨ha, c1, hc1⟩ := k.2 hx
        exact absurd hc1 (hS _ c1 ha)
    have hfr := LinearMap.finrank_range_of_inj hinj
    rw [hdom] at hfr
    have hD : ∀ v ∈ LinearMap.range Φ, (8 / Nat.gcd 8 d) ∣ weight v := by
      rintro v ⟨w, rfl⟩
      exact div_gcd_dvd_of hd32 (eight_dvd_weight hρ hn htr hΦ w)
    have hb := B905.semispin_bound 32 (u / 2) (u % 2) d le_rfl (by norm_num)
      (Nat.le_of_lt_succ (Nat.mod_lt _ (by norm_num))) hd hd32 (LinearMap.range Φ) hD
    rw [hfr] at hb
    exact arith_r_le hMr hu hb

end CodeBound

end R33
end B905.LatticeL
