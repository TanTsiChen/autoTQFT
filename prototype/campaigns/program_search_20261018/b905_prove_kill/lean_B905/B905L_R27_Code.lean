import B905L_R27_Frame

/-!
# Round 27: consolidated projective-representation / code obstruction module (former Round 25)

This module is the verbatim concatenation (in dependency order) of the former modules
* `B905L_R25_Proj`
* `B905L_R25_Code1`
* `B905L_R25_Mult`
* `B905L_R25_Quat`

Each part is wrapped in its own `section` so that its top-level `open`s stay local.
All statements and names are unchanged.
-/

/-! ## Part: former `B905L_R25_Proj.lean` -/

section

/-!
# Round 25 (part 1): projective representations of `F₂^r` with a `±1` cocycle

A family of complex matrices `ρ a` indexed by `a : F₂^r` with `ρ 0 = 1` and
`ρ a ρ b = (-1)^{Δ(a,b)} ρ(a+b)` (`IsProjRep`).  We derive:

* `ρ a ^ 2 = (-1)^{q(a)}` with `q(a) = Δ(a,a)`;
* `ρ a ρ b = (-1)^{ε(a,b)} ρ b ρ a` with `ε(a,b) = Δ(a,b) + Δ(b,a)`;
* `ε` is biadditive and `q(a+b) = q(a) + q(b) + ε(a,b)`;
* if `tr ρ a ≠ 0` then `ε(a, ·) = 0`.
-/

open Matrix

namespace B905.LatticeL
namespace R25

/-- `(-1)^u` in `ℂ`. -/
def sgnC (u : ZMod 2) : ℂ := if u = 0 then 1 else -1

lemma sgnC_zero : sgnC 0 = 1 := rfl

lemma sgnC_one : sgnC 1 = -1 := rfl

lemma sgnC_add (u v : ZMod 2) : sgnC (u + v) = sgnC u * sgnC v := by
  fin_cases u <;> fin_cases v <;> simp [sgnC] <;> decide

lemma sgnC_mul_self (u : ZMod 2) : sgnC u * sgnC u = 1 := by
  fin_cases u <;> simp [sgnC]

lemma sgnC_ne_zero (u : ZMod 2) : sgnC u ≠ 0 := by
  fin_cases u <;> simp [sgnC]

lemma sgnC_inj {u v : ZMod 2} (h : sgnC u = sgnC v) : u = v := by
  fin_cases u <;> fin_cases v <;> simp [sgnC] at h ⊢ <;> norm_num at h

lemma sgnC_eq_one_iff {u : ZMod 2} : sgnC u = 1 ↔ u = 0 :=
  ⟨fun h => sgnC_inj (h.trans sgnC_zero.symm), fun h => by rw [h, sgnC_zero]⟩

lemma add_self_vec {r : ℕ} (a : Fin r → ZMod 2) : a + a = 0 := by
  funext i; simp only [Pi.add_apply, Pi.zero_apply]; exact CharTwo.add_self_eq_zero (a i)

section Abstract

variable {n : Type*} [Fintype n] [DecidableEq n] [Nonempty n] {r : ℕ}

/-- A projective representation of `F₂^r` with `±1`-valued cocycle `(-1)^Δ`. -/
structure IsProjRep (ρ : (Fin r → ZMod 2) → Matrix n n ℂ)
    (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2) : Prop where
  zero : ρ 0 = 1
  mul : ∀ a b, ρ a * ρ b = sgnC (Δ a b) • ρ (a + b)

/-- The commutator pairing. -/
def epsD (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2) (a b : Fin r → ZMod 2) : ZMod 2 :=
  Δ a b + Δ b a

lemma epsD_comm (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2) (a b : Fin r → ZMod 2) :
    epsD Δ a b = epsD Δ b a := by
  unfold epsD; ring

variable {ρ : (Fin r → ZMod 2) → Matrix n n ℂ} {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

lemma one_ne_zero_mat : (1 : Matrix n n ℂ) ≠ 0 := one_ne_zero

lemma smul_one_inj {u v : ZMod 2} (h : sgnC u • (1 : Matrix n n ℂ) = sgnC v • 1) : u = v := by
  apply sgnC_inj
  obtain ⟨i⟩ := (inferInstance : Nonempty n)
  have := congrFun (congrFun h i) i
  simpa using this

namespace IsProjRep

variable (hρ : IsProjRep ρ Δ)
include hρ

lemma sq (a : Fin r → ZMod 2) : ρ a * ρ a = sgnC (Δ a a) • 1 := by
  rw [hρ.mul, add_self_vec, hρ.zero]

lemma ne_zero (a : Fin r → ZMod 2) : ρ a ≠ 0 := by
  intro h
  have := hρ.sq a
  rw [h, zero_mul] at this
  have h1 := congrArg (fun M => sgnC (Δ a a) • M) this
  simp only [smul_zero, smul_smul, sgnC_mul_self, one_smul] at h1
  exact one_ne_zero_mat h1.symm

lemma mul_comm' (a b : Fin r → ZMod 2) : ρ a * ρ b = sgnC (epsD Δ a b) • (ρ b * ρ a) := by
  rw [hρ.mul a b, hρ.mul b a, smul_smul, epsD, sgnC_add, add_comm b a, mul_assoc, sgnC_mul_self,
    mul_one]

/-- `ρ a · M = 0 → M = 0`. -/
lemma cancel_left (a : Fin r → ZMod 2) {M : Matrix n n ℂ} (h : ρ a * M = 0) : M = 0 := by
  have : ρ a * (ρ a * M) = sgnC (Δ a a) • M := by rw [← Matrix.mul_assoc, hρ.sq, smul_one_mul]
  rw [h, Matrix.mul_zero] at this
  have h1 := congrArg (fun N => sgnC (Δ a a) • N) this
  simpa [smul_smul, sgnC_mul_self] using h1.symm

lemma smul_cancel {u v : ZMod 2} {M : Matrix n n ℂ} (hM : M ≠ 0) (h : sgnC u • M = sgnC v • M) :
    u = v := by
  by_contra hne
  have huv : sgnC u = - sgnC v := by
    fin_cases u <;> fin_cases v <;> simp_all [sgnC]
  rw [huv, neg_smul, neg_eq_iff_add_eq_zero, ← add_smul, ← two_mul] at h
  rcases smul_eq_zero.1 h with h' | h'
  · exact sgnC_ne_zero v (by simpa using h')
  · exact hM h'

lemma mul_ne_zero' (a b : Fin r → ZMod 2) : ρ a * ρ b ≠ 0 := by
  rw [hρ.mul]
  intro h
  rcases smul_eq_zero.1 h with h' | h'
  · exact sgnC_ne_zero _ h'
  · exact hρ.ne_zero _ h'

/-- `q(a + b) = q(a) + q(b) + ε(a,b)`. -/
lemma q_add (a b : Fin r → ZMod 2) :
    Δ (a + b) (a + b) = Δ a a + Δ b b + epsD Δ a b := by
  have e1 : (ρ a * ρ b) * (ρ a * ρ b) = sgnC (Δ (a + b) (a + b)) • 1 := by
    rw [hρ.mul a b, smul_mul_smul_comm, sgnC_mul_self, one_smul, hρ.sq]
  have e2 : (ρ a * ρ b) * (ρ a * ρ b) = sgnC (Δ a a + Δ b b + epsD Δ a b) • 1 := by
    calc (ρ a * ρ b) * (ρ a * ρ b) = ρ a * (ρ b * ρ a) * ρ b := by
          simp only [Matrix.mul_assoc]
      _ = ρ a * (sgnC (epsD Δ b a) • (ρ a * ρ b)) * ρ b := by rw [hρ.mul_comm' b a]
      _ = sgnC (epsD Δ b a) • ((ρ a * ρ a) * (ρ b * ρ b)) := by
          rw [Matrix.mul_smul, Matrix.smul_mul]; simp only [Matrix.mul_assoc]
      _ = _ := by
          rw [hρ.sq, hρ.sq, smul_one_mul, smul_smul, smul_smul, epsD_comm, ← sgnC_add,
            ← sgnC_add]
          congr 2; ring
  exact smul_one_inj (e1.symm.trans e2)

/-- `ε(a, b + c) = ε(a,b) + ε(a,c)`. -/
lemma epsD_add_right (a b c : Fin r → ZMod 2) :
    epsD Δ a (b + c) = epsD Δ a b + epsD Δ a c := by
  have hne : ρ (b + c) * ρ a ≠ 0 := hρ.mul_ne_zero' _ _
  apply hρ.smul_cancel hne
  have e1 : ρ a * ρ (b + c) = sgnC (epsD Δ a (b + c)) • (ρ (b + c) * ρ a) := hρ.mul_comm' _ _
  have e2 : ρ a * (ρ b * ρ c) = sgnC (epsD Δ a b + epsD Δ a c) • ((ρ b * ρ c) * ρ a) := by
    calc ρ a * (ρ b * ρ c) = (ρ a * ρ b) * ρ c := by rw [Matrix.mul_assoc]
      _ = sgnC (epsD Δ a b) • (ρ b * (ρ a * ρ c)) := by
          rw [hρ.mul_comm' a b, Matrix.smul_mul, Matrix.mul_assoc]
      _ = sgnC (epsD Δ a b) • (ρ b * (sgnC (epsD Δ a c) • (ρ c * ρ a))) := by
          rw [hρ.mul_comm' a c]
      _ = _ := by
          rw [Matrix.mul_smul, smul_smul, ← sgnC_add, Matrix.mul_assoc]
  rw [hρ.mul b c, Matrix.mul_smul, Matrix.smul_mul, smul_smul, mul_comm (sgnC _), ← smul_smul]
    at e2
  rw [← e1]
  exact smul_right_injective _ (sgnC_ne_zero (Δ b c)) e2

lemma epsD_add_left (a b c : Fin r → ZMod 2) :
    epsD Δ (a + b) c = epsD Δ a c + epsD Δ b c := by
  rw [epsD_comm, hρ.epsD_add_right, epsD_comm Δ c a, epsD_comm Δ c b]

lemma epsD_zero_right (a : Fin r → ZMod 2) : epsD Δ a 0 = 0 := by
  have h := hρ.epsD_add_right a 0 0
  rw [add_zero] at h
  have : epsD Δ a 0 + epsD Δ a 0 = 0 := CharTwo.add_self_eq_zero _
  rw [← h] at this
  -- `x = x + x` gives `x = 0`
  have h2 : epsD Δ a 0 = epsD Δ a 0 + epsD Δ a 0 := h
  rw [CharTwo.add_self_eq_zero] at h2
  exact h2

/-- **Nonzero trace forces centrality.** -/
lemma epsD_eq_zero_of_trace (a b : Fin r → ZMod 2) (htr : (ρ a).trace ≠ 0) : epsD Δ a b = 0 := by
  have e1 : (ρ b * ρ a * ρ b).trace = sgnC (Δ b b) * (ρ a).trace := by
    rw [Matrix.trace_mul_comm, ← Matrix.mul_assoc, hρ.sq, smul_one_mul, Matrix.trace_smul,
      smul_eq_mul]
  have e2 : (ρ b * ρ a * ρ b).trace = sgnC (epsD Δ b a) * (sgnC (Δ b b) * (ρ a).trace) := by
    rw [hρ.mul_comm' b a, Matrix.smul_mul, Matrix.trace_smul, Matrix.mul_assoc, hρ.sq,
      Matrix.mul_smul, Matrix.mul_one, Matrix.trace_smul, smul_eq_mul, smul_eq_mul]
  rw [e1] at e2
  have hne : sgnC (Δ b b) * (ρ a).trace ≠ 0 := mul_ne_zero (sgnC_ne_zero _) htr
  have h1 : sgnC (epsD Δ b a) = 1 :=
    mul_right_cancel₀ hne (e2.symm.trans (one_mul _).symm)
  rw [epsD_comm]
  exact sgnC_eq_one_iff.1 h1

end IsProjRep

end Abstract

end R25
end B905.LatticeL

end

/-! ## Part: former `B905L_R25_Code1.lean` -/

section

/-!
# Round 25 (part 2): the `code1` lemma

There is no `16`-dimensional representation of `F₂⁴` whose character is `16` at `0`, vanishes on
the three nonzero vectors of `Ū = {x | x 2 = x 3 = 0}`, and is `±8` on the twelve vectors outside
`Ū`: some multiplicity `(1/16) ∑_x χ_l(x) T(x)` fails to be a natural number.

The proof is a kernel-checked enumeration of the `2^12` sign patterns (`code1_check`).
-/

namespace B905.LatticeL
namespace R25

open R20

/-! ### The finite check -/

/-- `allB k f`: `f` holds on every Boolean list of length `k`. -/
def allB : ℕ → (List Bool → Bool) → Bool
  | 0, f => f []
  | k + 1, f => allB k (fun l => f (true :: l)) && allB k (fun l => f (false :: l))

lemma allB_spec : ∀ (k : ℕ) (f : List Bool → Bool), allB k f = true →
    ∀ l : List Bool, l.length = k → f l = true
  | 0, f, h, l, hl => by
    rw [List.length_eq_zero_iff] at hl; subst hl; exact h
  | k + 1, f, h, l, hl => by
    obtain ⟨b, l', rfl⟩ : ∃ b l', l = b :: l' := by
      cases l with
      | nil => simp at hl
      | cons b l' => exact ⟨b, l', rfl⟩
    simp only [allB, Bool.and_eq_true] at h
    simp only [List.length_cons, add_left_inj] at hl
    cases b
    · exact allB_spec k (fun l => f (false :: l)) h.2 l' hl
    · exact allB_spec k (fun l => f (true :: l)) h.1 l' hl

/-- Parity of the low four bits. -/
def parity4 (y : ℕ) : Bool := (y.testBit 0 ^^ y.testBit 1) ^^ (y.testBit 2 ^^ y.testBit 3)

/-- The character table of `F₂⁴` in bit encoding. -/
def chiN (l x : ℕ) : ℤ := if parity4 (l &&& x) then -1 else 1

/-- The trace pattern with sign list `b` (entry `x - 4` gives the sign at `x ≥ 4`). -/
def Tb (b : List Bool) (x : ℕ) : ℤ :=
  if x = 0 then 16 else if x < 4 then 0 else if b.getD (x - 4) false then 8 else -8

/-- The multiplicity numerator. -/
def mN (b : List Bool) (l : ℕ) : ℤ :=
  ((List.finRange 16).map (fun j : Fin 16 => chiN l j * Tb b j)).sum

/-- Some multiplicity fails. -/
def code1Bad (b : List Bool) : Bool :=
  (List.finRange 16).any (fun l : Fin 16 => mN b l % 16 != 0 || decide (mN b l < 0))

set_option maxRecDepth 100000 in
theorem code1_check : allB 12 code1Bad = true := by decide +kernel

/-! ### Bridging to functions on `F₂⁴` -/

/-- Bit decoding `Fin 16 → F₂⁴`. -/
def decF (j : Fin 16) : Fin 4 → ZMod 2 := fun i => if j.val.testBit i then 1 else 0

lemma decF_bij : Function.Bijective decF := by decide

lemma chi_decF : ∀ l j : Fin 16, chi (decF l) (decF j) = chiN l j := by decide

lemma decF_zero_iff : ∀ j : Fin 16, decF j = 0 ↔ j.val = 0 := by decide

lemma decF_U : ∀ j : Fin 16, (decF j 2 = 0 ∧ decF j 3 = 0) ↔ j.val < 4 := by decide

/-- **`code1`.** -/
theorem code1 (T : (Fin 4 → ZMod 2) → ℤ) (h0 : T 0 = 16)
    (hU : ∀ x, x ≠ 0 → x 2 = 0 → x 3 = 0 → T x = 0)
    (hO : ∀ x, ¬ (x 2 = 0 ∧ x 3 = 0) → T x = 8 ∨ T x = -8)
    (hm : ∀ l, ∃ m : ℕ, ∑ x, chi l x * T x = 16 * m) : False := by
  set b : List Bool := (List.range 12).map (fun k => decide (T (decF ⟨(k + 4) % 16,
    Nat.mod_lt _ (by norm_num)⟩) = 8)) with hb
  have hlen : b.length = 12 := by simp [hb]
  have hT : ∀ j : Fin 16, T (decF j) = Tb b j := by
    intro j
    unfold Tb
    by_cases hj0 : j.val = 0
    · rw [if_pos hj0, (decF_zero_iff j).2 hj0, h0]
    · rw [if_neg hj0]
      by_cases hj4 : j.val < 4
      · rw [if_pos hj4]
        exact hU _ (fun h => hj0 ((decF_zero_iff j).1 h)) ((decF_U j).2 hj4).1
          ((decF_U j).2 hj4).2
      · rw [if_neg hj4]
        have hget : b.getD (j.val - 4) false = decide (T (decF j) = 8) := by
          rw [hb, List.getD_eq_getElem?_getD, List.getElem?_map, List.getElem?_range (by omega)]
          simp only [Option.map_some, Option.getD_some]
          congr 3
          exact congrArg decF (Fin.ext (by simp only; omega))
        rw [hget]
        rcases hO (decF j) (fun h => hj4 ((decF_U j).1 h)) with h | h
        · rw [h]; simp
        · rw [h]; simp
  have hbad := allB_spec 12 code1Bad code1_check b hlen
  unfold code1Bad at hbad
  rw [List.any_eq_true] at hbad
  obtain ⟨l, -, hl⟩ := hbad
  obtain ⟨m, hm'⟩ := hm (decF l)
  have hsum : ∑ x, chi (decF l) x * T x = mN b l := by
    rw [← (Equiv.ofBijective decF decF_bij).sum_comp]
    simp only [Equiv.ofBijective_apply, chi_decF, hT]
    unfold mN
    rw [Fin.sum_univ_def]
  rw [hsum] at hm'
  rw [hm'] at hl
  simp only [Bool.or_eq_true, bne_iff_ne, ne_eq, decide_eq_true_eq] at hl
  rcases hl with h | h
  · apply h; simp
  · have : (0 : ℤ) ≤ 16 * m := by positivity
    exact absurd this (not_le.2 h)

end R25
end B905.LatticeL

end

/-! ## Part: former `B905L_R25_Mult.lean` -/

section

/-!
# Round 25 (part 3): multiplicities of genuine representations and `code1` for projective ones

* `rank_eq_trace_idem_C`: for an idempotent complex matrix, rank = trace.
* `mult_nat`: for a genuine representation `π` of `F₂^s` on `ℂ^n`, every multiplicity
  numerator `∑_x χ_l(x) tr π(x)` is `2^s` times a natural number.
* `pw`: the ordered product of a family of commuting involutions, a genuine representation.
* `pw_eq_sign`: for `M i = ρ(h i)` (`ρ` projective), `pw x = ± ρ(∑ x_i h_i)`.
* `code1_proj`: the `code1` obstruction for projective representations.
-/

open Matrix

namespace B905.LatticeL
namespace R25

open R20

variable {n : Type*} [Fintype n] [DecidableEq n]

/-! ### Idempotents -/

theorem rank_eq_trace_idem_C (e : Matrix n n ℂ) (he : e * e = e) : (e.rank : ℂ) = e.trace := by
  have hp : LinearMap.IsProj (LinearMap.range e.mulVecLin) e.mulVecLin := by
    refine ⟨fun x => LinearMap.mem_range_self _ x, ?_⟩
    rintro _ ⟨y, rfl⟩
    simp [Matrix.mulVec_mulVec, he]
  have := hp.trace
  rw [LinearMap.trace_eq_matrix_trace ℂ (Pi.basisFun ℂ n)] at this
  rw [Matrix.rank, ← this, LinearMap.toMatrix_eq_toMatrix']
  congr 1
  exact LinearMap.toMatrix'_toLin' e

/-! ### Multiplicities of genuine representations -/

lemma chi_add_right_mul {s : ℕ} (l x z : Fin s → ZMod 2) :
    chi l x * chi l (z + x) = chi l z := by
  rw [chi_add, mul_comm (chi l z), ← mul_assoc, chi_mul_self, one_mul]

theorem mult_nat {s : ℕ} (π : (Fin s → ZMod 2) → Matrix n n ℂ)
    (hπ : ∀ x y, π (x + y) = π x * π y) (l : Fin s → ZMod 2) :
    ∃ m : ℕ, ∑ x, (chi l x : ℂ) * (π x).trace = 2 ^ s * m := by
  set Q : Matrix n n ℂ := ∑ x, (chi l x : ℂ) • π x with hQ
  have hcard : (Fintype.card (Fin s → ZMod 2) : ℂ) = 2 ^ s := by
    simp [ZMod.card]
  have hQQ : Q * Q = (2 ^ s : ℂ) • Q := by
    rw [hQ, Finset.sum_mul_sum]
    have e : ∀ x, ∑ y, ((chi l x : ℂ) • π x) * ((chi l y : ℂ) • π y) =
        ∑ z, (chi l z : ℂ) • π z := by
      intro x
      refine Fintype.sum_equiv (Equiv.addRight x) _ _ (fun y => ?_)
      rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← hπ]
      show _ = (chi l (y + x) : ℂ) • π (y + x)
      rw [add_comm y x, chi_add]
      push_cast; rfl
    rw [Finset.sum_congr rfl (fun x _ => e x), Finset.sum_const, Finset.card_univ,
      ← Nat.cast_smul_eq_nsmul ℂ, hcard]
  set P : Matrix n n ℂ := ((2 : ℂ) ^ s)⁻¹ • Q with hP
  have h2 : (2 : ℂ) ^ s ≠ 0 := pow_ne_zero _ two_ne_zero
  have hPP : P * P = P := by
    rw [hP, Matrix.smul_mul, Matrix.mul_smul, hQQ, smul_smul, smul_smul]
    congr 1
    field_simp
  have hr := rank_eq_trace_idem_C P hPP
  refine ⟨P.rank, ?_⟩
  rw [hr, hP, Matrix.trace_smul, hQ, Matrix.trace_sum, smul_eq_mul, ← mul_assoc,
    mul_inv_cancel₀ h2, one_mul]
  simp [Matrix.trace_smul]

/-! ### Ordered products of commuting involutions -/

section PW

variable {s : ℕ} (M : Fin s → Matrix n n ℂ)

/-- The factor `M_i^u`. -/
def fac (i : Fin s) (u : ZMod 2) : Matrix n n ℂ := if u = 0 then 1 else M i

variable {M}

lemma fac_commute (hc : ∀ i j, M i * M j = M j * M i) (i j : Fin s) (u v : ZMod 2) :
    Commute (fac M i u) (fac M j v) := by
  unfold fac
  split_ifs
  · exact Commute.one_left _
  · exact Commute.one_left _
  · exact Commute.one_right _
  · exact hc i j

lemma fac_add (hsq : ∀ i, M i * M i = 1) (i : Fin s) (u v : ZMod 2) :
    fac M i (u + v) = fac M i u * fac M i v := by
  unfold fac
  have h11 : (1 : ZMod 2) + 1 = 0 := rfl
  fin_cases u <;> fin_cases v <;> simp [hsq, h11]

/-- The ordered product `∏_i M_i^{x_i}`. -/
noncomputable def pw (hc : ∀ i j, M i * M j = M j * M i) (x : Fin s → ZMod 2) : Matrix n n ℂ :=
  Finset.univ.noncommProd (fun i => fac M i (x i))
    (fun i _ j _ _ => fac_commute hc i j (x i) (x j))

lemma pw_add (hc : ∀ i j, M i * M j = M j * M i) (hsq : ∀ i, M i * M i = 1)
    (x y : Fin s → ZMod 2) : pw hc (x + y) = pw hc x * pw hc y := by
  unfold pw
  rw [← Finset.noncommProd_mul_distrib (fun i => fac M i (x i)) (fun i => fac M i (y i))
    _ _ (fun i _ j _ _ => fac_commute hc i j (y i) (x j))]
  exact Finset.noncommProd_congr rfl (fun i _ => by simp only [Pi.add_apply, Pi.mul_apply,
    fac_add hsq]) _

end PW

/-! ### Relation with a projective representation -/

section Sign

variable [Nonempty n] {r s : ℕ} {ρ : (Fin r → ZMod 2) → Matrix n n ℂ}
  {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

/-- `∑_i x_i h_i`. -/
def lc (h : Fin s → Fin r → ZMod 2) (x : Fin s → ZMod 2) : Fin r → ZMod 2 := ∑ i, x i • h i

lemma prod_eq_sign (hρ : IsProjRep ρ Δ) (h : Fin s → Fin r → ZMod 2) (x : Fin s → ZMod 2)
    (S : Finset (Fin s))
    (comm : (S : Set (Fin s)).Pairwise (Function.onFun Commute (fun i => fac (ρ ∘ h) i (x i)))) :
    ∃ c : ZMod 2, S.noncommProd (fun i => fac (ρ ∘ h) i (x i)) comm =
      sgnC c • ρ (∑ i ∈ S, x i • h i) := by
  induction S using Finset.induction_on with
  | empty => exact ⟨0, by rw [Finset.noncommProd_empty, Finset.sum_empty, hρ.zero, sgnC_zero,
      one_smul]⟩
  | insert a S ha ih =>
    obtain ⟨c, hc⟩ := ih (comm.mono (by simp))
    rw [Finset.noncommProd_insert_of_notMem _ _ _ _ ha, hc, Finset.sum_insert ha]
    unfold fac
    rcases R20.zmod2_eq_zero_or_one (x a) with h0 | h1
    · refine ⟨c, ?_⟩
      rw [if_pos h0, h0, zero_smul, zero_add, Matrix.one_mul]
    · refine ⟨c + Δ (h a) (∑ i ∈ S, x i • h i), ?_⟩
      rw [if_neg (by rw [h1]; decide), h1, one_smul, Function.comp_apply, Matrix.mul_smul,
        hρ.mul, smul_smul, sgnC_add]

lemma pw_eq_sign (hρ : IsProjRep ρ Δ) (h : Fin s → Fin r → ZMod 2)
    (hc : ∀ i j, (ρ ∘ h) i * (ρ ∘ h) j = (ρ ∘ h) j * (ρ ∘ h) i) (x : Fin s → ZMod 2) :
    ∃ c : ZMod 2, pw hc x = sgnC c • ρ (lc h x) :=
  prod_eq_sign hρ h x Finset.univ _

/-- **`code1` for projective representations.**  If `h 0, …, h 3` have pairwise commuting
involutive lifts (`ε = q = 0`) and the traces of `ρ` on `∑ x_i h_i` are `16` at `0`, `0` on
`Ū∖0` and `±8` elsewhere, contradiction. -/
theorem code1_proj (hn : Fintype.card n = 16) (hρ : IsProjRep ρ Δ) (h : Fin 4 → Fin r → ZMod 2)
    (hε : ∀ i j, epsD Δ (h i) (h j) = 0) (hq : ∀ i, Δ (h i) (h i) = 0)
    (t : (Fin 4 → ZMod 2) → ℤ) (ht : ∀ x, (ρ (lc h x)).trace = t x)
    (hU : ∀ x, x ≠ 0 → x 2 = 0 → x 3 = 0 → t x = 0)
    (hO : ∀ x, ¬ (x 2 = 0 ∧ x 3 = 0) → t x = 8 ∨ t x = -8) : False := by
  have hc : ∀ i j, (ρ ∘ h) i * (ρ ∘ h) j = (ρ ∘ h) j * (ρ ∘ h) i := by
    intro i j
    simp only [Function.comp_apply]
    rw [hρ.mul_comm' (h i) (h j), hε, sgnC_zero, one_smul]
  have hsq : ∀ i, (ρ ∘ h) i * (ρ ∘ h) i = 1 := by
    intro i
    simp only [Function.comp_apply]
    rw [hρ.sq, hq, sgnC_zero, one_smul]
  choose c hcx using pw_eq_sign hρ h hc
  -- the signed traces
  set T : (Fin 4 → ZMod 2) → ℤ := fun x => (if c x = 0 then 1 else -1) * t x with hT
  have hTtr : ∀ x, (pw hc x).trace = (T x : ℂ) := by
    intro x
    rw [hcx, Matrix.trace_smul, ht, smul_eq_mul]
    simp only [hT, sgnC]
    split_ifs <;> push_cast <;> ring
  have hpw0 : pw hc 0 = 1 := by
    have h1 := pw_add hc hsq 0 0
    rw [add_zero] at h1
    have hl : lc h 0 = 0 := by simp [lc]
    rw [hcx 0, hl, hρ.zero, smul_mul_smul_comm, Matrix.one_mul, sgnC_mul_self, one_smul] at h1
    rw [hcx 0, hl, hρ.zero]; exact h1
  apply code1 T
  · have := hTtr 0
    rw [hpw0, Matrix.trace_one, hn] at this
    exact_mod_cast this.symm
  · intro x hx h2 h3
    simp only [hT, hU x hx h2 h3, mul_zero]
  · intro x hx
    rcases hO x hx with h8 | h8 <;> simp only [hT, h8] <;> split_ifs <;> norm_num
  · intro l
    obtain ⟨m, hm⟩ := mult_nat (pw hc) (pw_add hc hsq) l
    refine ⟨m, ?_⟩
    simp only [hTtr] at hm
    exact_mod_cast hm

end Sign

end R25
end B905.LatticeL

end

/-! ## Part: former `B905L_R25_Quat.lean` -/

section

/-!
# Round 25 (part 4): the quaternion obstruction

Let `ρ` be a projective representation of `F₂^r` on `ℂ^16` by matrices that are orthogonal for
a symmetric involutive form `G` (`ρ(a)ᵀ G ρ(a) = G`).  Suppose `h 0, h 1, h 2` have commuting
involutive lifts on which the traces vanish away from `0` (so the isotypic pieces of the
corresponding genuine representation of `F₂³` are `2`-dimensional), and `j, k` centralise them with
`ρ(j)² = ρ(k)² = -1` and `ρ(j) ρ(k) = -ρ(k) ρ(j)`.  Then the trivial isotypic piece `W` (of
dimension `2`) would contain four pairwise `G`-orthogonal vectors `v, Jv, Kv, JKv` of the same
nonzero norm — impossible.
-/

open Matrix

namespace B905.LatticeL
namespace R25

open R20

variable {n : Type*} [Fintype n] [DecidableEq n]

/-- The bilinear form `v ⬝ G w`. -/
noncomputable def bil (G : Matrix n n ℂ) (v w : n → ℂ) : ℂ := v ⬝ᵥ (G *ᵥ w)

lemma bil_mulVec (G A C : Matrix n n ℂ) (v w : n → ℂ) :
    bil G (A *ᵥ v) (C *ᵥ w) = bil (Aᵀ * G * C) v w := by
  unfold bil
  rw [← Matrix.vecMul_transpose, ← Matrix.dotProduct_mulVec, Matrix.mulVec_mulVec,
    Matrix.mulVec_mulVec, Matrix.mul_assoc]

lemma bil_mulVec_right (G C : Matrix n n ℂ) (v w : n → ℂ) :
    bil G v (C *ᵥ w) = bil (G * C) v w := by
  unfold bil; rw [Matrix.mulVec_mulVec]

lemma bil_symm {G : Matrix n n ℂ} (hG : Gᵀ = G) (v w : n → ℂ) : bil G v w = bil G w v := by
  unfold bil
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hG, dotProduct_comm]

lemma bil_smul_right (G : Matrix n n ℂ) (v w : n → ℂ) (c : ℂ) :
    bil G v (c • w) = c * bil G v w := by
  unfold bil; rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]

lemma bil_add_right (G : Matrix n n ℂ) (u v w : n → ℂ) :
    bil G u (v + w) = bil G u v + bil G u w := by
  unfold bil; rw [Matrix.mulVec_add, dotProduct_add]

lemma bil_sum_right {ι : Type*} (s : Finset ι) (G : Matrix n n ℂ) (u : n → ℂ) (f : ι → n → ℂ) :
    bil G u (∑ i ∈ s, f i) = ∑ i ∈ s, bil G u (f i) := by
  unfold bil; rw [Matrix.mulVec_sum, dotProduct_sum]

lemma bil_single (G : Matrix n n ℂ) (i j : n) :
    bil G (Pi.single i 1) (Pi.single j 1) = G i j := by
  unfold bil
  rw [Matrix.mulVec_single_one, single_dotProduct, one_mul]
  rfl

/-- An orthogonal complex structure is isotropic on every line. -/
lemma bil_anti {G A : Matrix n n ℂ} (hG : Gᵀ = G) (hA : Aᵀ * G * A = G) (hA2 : A * A = -1)
    (v : n → ℂ) : bil G v (A *ᵥ v) = 0 := by
  have e1 : bil G (A *ᵥ v) (A *ᵥ (A *ᵥ v)) = bil G v (A *ᵥ v) := by rw [bil_mulVec, hA]
  have e2 : A *ᵥ (A *ᵥ v) = -v := by rw [Matrix.mulVec_mulVec, hA2, Matrix.neg_mulVec,
    Matrix.one_mulVec]
  rw [e2] at e1
  have e3 : bil G (A *ᵥ v) (-v) = - bil G v (A *ᵥ v) := by
    rw [bil_symm hG]; unfold bil; rw [neg_dotProduct]
  rw [e3] at e1
  have : (2 : ℂ) * bil G v (A *ᵥ v) = 0 := by linear_combination -e1
  rcases mul_eq_zero.1 this with h | h
  · norm_num at h
  · exact h

lemma transpose_G_of {G A : Matrix n n ℂ} (hA : Aᵀ * G * A = G) (hA2 : A * A = -1) :
    Aᵀ * G = -(G * A) := by
  calc Aᵀ * G = Aᵀ * G * (A * -A) := by rw [Matrix.mul_neg, hA2, neg_neg, Matrix.mul_one]
    _ = Aᵀ * G * A * -A := by rw [Matrix.mul_assoc (Aᵀ * G)]
    _ = -(G * A) := by rw [hA, Matrix.mul_neg]

/-! ### The projection onto the trivial isotypic piece -/

/-- `P = 2^{-s} ∑_x π(x)`. -/
noncomputable def projT {s : ℕ} (π : (Fin s → ZMod 2) → Matrix n n ℂ) : Matrix n n ℂ :=
  ((2 : ℂ) ^ s)⁻¹ • ∑ x, π x

lemma projT_idem {s : ℕ} (π : (Fin s → ZMod 2) → Matrix n n ℂ)
    (hπ : ∀ x y, π (x + y) = π x * π y) : projT π * projT π = projT π := by
  have hcard : (Fintype.card (Fin s → ZMod 2) : ℂ) = 2 ^ s := by simp [ZMod.card]
  have hQQ : (∑ x, π x) * (∑ x, π x) = (2 ^ s : ℂ) • ∑ x, π x := by
    rw [Finset.sum_mul_sum]
    have e : ∀ x, ∑ y, π x * π y = ∑ z, π z := by
      intro x
      exact Fintype.sum_equiv (Equiv.addLeft x) _ _ (fun y => (hπ x y).symm)
    rw [Finset.sum_congr rfl (fun x _ => e x), Finset.sum_const, Finset.card_univ,
      ← Nat.cast_smul_eq_nsmul ℂ, hcard]
  have h2 : (2 : ℂ) ^ s ≠ 0 := pow_ne_zero _ two_ne_zero
  unfold projT
  rw [Matrix.smul_mul, Matrix.mul_smul, hQQ, smul_smul, smul_smul]
  congr 1
  field_simp

/-! ### The obstruction -/

variable [Nonempty n] {r : ℕ} {ρ : (Fin r → ZMod 2) → Matrix n n ℂ}
  {Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2}

lemma epsD_lc (hρ : IsProjRep ρ Δ) {s : ℕ} (a : Fin r → ZMod 2) (h : Fin s → Fin r → ZMod 2)
    (ha : ∀ i, epsD Δ a (h i) = 0) (x : Fin s → ZMod 2) : epsD Δ a (lc h x) = 0 := by
  unfold lc
  induction (Finset.univ : Finset (Fin s)) using Finset.induction_on with
  | empty => rw [Finset.sum_empty]; exact hρ.epsD_zero_right a
  | insert i S hi ih =>
    rw [Finset.sum_insert hi, hρ.epsD_add_right, ih, add_zero]
    rcases R20.zmod2_eq_zero_or_one (x i) with h0 | h1
    · rw [h0, zero_smul]; exact hρ.epsD_zero_right a
    · rw [h1, one_smul]; exact ha i

theorem quat_obstruction (hn : Fintype.card n = 16) (hρ : IsProjRep ρ Δ) (G : Matrix n n ℂ)
    (hGt : Gᵀ = G) (hGG : G * G = 1) (hiso : ∀ a, (ρ a)ᵀ * G * ρ a = G)
    (h : Fin 3 → Fin r → ZMod 2) (hε : ∀ i i', epsD Δ (h i) (h i') = 0)
    (hq : ∀ i, Δ (h i) (h i) = 0) (htr : ∀ x, x ≠ 0 → (ρ (lc h x)).trace = 0)
    (j k : Fin r → ZMod 2) (hj : Δ j j = 1) (hk : Δ k k = 1) (hjk : epsD Δ j k = 1)
    (hjh : ∀ i, epsD Δ j (h i) = 0) (hkh : ∀ i, epsD Δ k (h i) = 0) : False := by
  -- the genuine representation of `F₂³`
  have hc : ∀ i i', (ρ ∘ h) i * (ρ ∘ h) i' = (ρ ∘ h) i' * (ρ ∘ h) i := by
    intro i i'
    simp only [Function.comp_apply]
    rw [hρ.mul_comm' (h i) (h i'), hε, sgnC_zero, one_smul]
  have hsq : ∀ i, (ρ ∘ h) i * (ρ ∘ h) i = 1 := by
    intro i
    simp only [Function.comp_apply]
    rw [hρ.sq, hq, sgnC_zero, one_smul]
  choose c hcx using pw_eq_sign hρ h hc
  set π := pw hc with hπdef
  have hπ : ∀ x y, π (x + y) = π x * π y := pw_add hc hsq
  have hπ0 : π 0 = 1 := by
    have h1 := hπ 0 0
    rw [add_zero] at h1
    have hl : lc h 0 = 0 := by simp [lc]
    rw [hcx 0, hl, hρ.zero, smul_mul_smul_comm, Matrix.one_mul, sgnC_mul_self, one_smul] at h1
    rw [hcx 0, hl, hρ.zero]; exact h1
  have hπ2 : ∀ x, π x * π x = 1 := by
    intro x; rw [← hπ, add_self_vec, hπ0]
  have hπG : ∀ x, (π x)ᵀ * G = G * π x := by
    intro x
    have h1 : (π x)ᵀ * G * π x = G := by
      rw [hcx]
      simp only [Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul,
        sgnC_mul_self, one_smul, hiso]
    calc (π x)ᵀ * G = (π x)ᵀ * G * (π x * π x) := by rw [hπ2, Matrix.mul_one]
      _ = G * π x := by rw [← Matrix.mul_assoc, h1]
  have hπtr : ∀ x, x ≠ 0 → (π x).trace = 0 := by
    intro x hx; rw [hcx, Matrix.trace_smul, htr x hx, smul_zero]
  -- the projection
  set P := projT π with hP
  have hPP : P * P = P := projT_idem π hπ
  have hPtr : P.trace = 2 := by
    rw [hP, projT, Matrix.trace_smul, Matrix.trace_sum,
      Finset.sum_eq_single (0 : Fin 3 → ZMod 2) (fun x _ hx => hπtr x hx) (by simp), hπ0,
      Matrix.trace_one, hn, smul_eq_mul]
    norm_num
  have hrank : (P.rank : ℂ) = 2 := by rw [rank_eq_trace_idem_C P hPP, hPtr]
  have hPG : Pᵀ * G = G * P := by
    rw [hP, projT, Matrix.transpose_smul, Matrix.transpose_sum, Matrix.smul_mul, Matrix.mul_smul,
      Finset.sum_mul, Finset.mul_sum]
    congr 1
    exact Finset.sum_congr rfl (fun x _ => hπG x)
  -- the quaternion units
  set J := ρ j with hJ
  set K := ρ k with hK
  have hJ2 : J * J = -1 := by rw [hJ, hρ.sq, hj, sgnC_one, neg_one_smul]
  have hK2 : K * K = -1 := by rw [hK, hρ.sq, hk, sgnC_one, neg_one_smul]
  have hJK : J * K = -(K * J) := by rw [hJ, hK, hρ.mul_comm' j k, hjk, sgnC_one, neg_one_smul]
  have hJP : J * P = P * J := by
    have : ∀ x, J * π x = π x * J := by
      intro x
      rw [hcx, Matrix.mul_smul, Matrix.smul_mul, hJ, hρ.mul_comm' j, epsD_lc hρ j h hjh,
        sgnC_zero, one_smul]
    rw [hP, projT, Matrix.mul_smul, Matrix.smul_mul, Finset.mul_sum, Finset.sum_mul]
    congr 1
    exact Finset.sum_congr rfl (fun x _ => this x)
  have hKP : K * P = P * K := by
    have : ∀ x, K * π x = π x * K := by
      intro x
      rw [hcx, Matrix.mul_smul, Matrix.smul_mul, hK, hρ.mul_comm' k, epsD_lc hρ k h hkh,
        sgnC_zero, one_smul]
    rw [hP, projT, Matrix.mul_smul, Matrix.smul_mul, Finset.mul_sum, Finset.sum_mul]
    congr 1
    exact Finset.sum_congr rfl (fun x _ => this x)
  have hJi : Jᵀ * G * J = G := hiso j
  have hKi : Kᵀ * G * K = G := hiso k
  have hJKi : (J * K)ᵀ * G * (J * K) = G := by
    rw [Matrix.transpose_mul]
    calc Kᵀ * Jᵀ * G * (J * K) = Kᵀ * (Jᵀ * G * J) * K := by simp only [Matrix.mul_assoc]
      _ = G := by rw [hJi, hKi]
  have hJK2 : (J * K) * (J * K) = -1 := by
    calc (J * K) * (J * K) = J * (K * J) * K := by simp only [Matrix.mul_assoc]
      _ = -((J * J) * (K * K)) := by
          rw [show K * J = -(J * K) by rw [hJK, neg_neg]]
          simp only [Matrix.mul_neg, Matrix.neg_mul, Matrix.mul_assoc]
      _ = -1 := by rw [hJ2, hK2]; simp
  have hJG := transpose_G_of hJi hJ2
  have hKG := transpose_G_of hKi hK2
  -- a vector of nonzero norm in the range of `P`
  obtain ⟨w, hw⟩ : ∃ w, bil G (P *ᵥ w) (P *ᵥ w) ≠ 0 := by
    by_contra hall
    push_neg at hall
    have hpol : ∀ w w', bil G (P *ᵥ w) (P *ᵥ w') = 0 := by
      intro w w'
      have h1 := hall (w + w')
      rw [Matrix.mulVec_add] at h1
      unfold bil at h1 ⊢
      rw [Matrix.mulVec_add, add_dotProduct, dotProduct_add, dotProduct_add] at h1
      have h2 := hall w
      have h3 := hall w'
      unfold bil at h2 h3
      have hs := bil_symm hGt (P *ᵥ w') (P *ᵥ w)
      unfold bil at hs
      rw [hs, h2, h3] at h1
      have : (2 : ℂ) * ((P *ᵥ w) ⬝ᵥ (G *ᵥ (P *ᵥ w'))) = 0 := by linear_combination h1
      rcases mul_eq_zero.1 this with h | h
      · norm_num at h
      · exact h
    have hGP : G * P = 0 := by
      ext i i'
      have h1 := hpol (Pi.single i 1) (Pi.single i' 1)
      rw [bil_mulVec, hPG, Matrix.mul_assoc, hPP, bil_single] at h1
      exact h1
    have hP0 : P = 0 := by rw [← Matrix.one_mul P, ← hGG, Matrix.mul_assoc, hGP, Matrix.mul_zero]
    rw [hP0, Matrix.trace_zero] at hPtr
    norm_num at hPtr
  set v := P *ᵥ w with hv
  set β := bil G v v with hβ
  -- the four vectors
  let u : Fin 4 → n → ℂ := ![v, J *ᵥ v, K *ᵥ v, (J * K) *ᵥ v]
  have hu_range : ∀ i, u i ∈ LinearMap.range P.mulVecLin := by
    intro i
    fin_cases i
    · exact ⟨w, rfl⟩
    · exact ⟨J *ᵥ w, by simp only [Matrix.mulVecLin_apply, u, hv, Matrix.cons_val_one,
        Matrix.cons_val_zero, Matrix.mulVec_mulVec, hJP]; rfl⟩
    · exact ⟨K *ᵥ w, by simp only [Matrix.mulVecLin_apply, u, hv, Matrix.mulVec_mulVec, hKP]; rfl⟩
    · refine ⟨(J * K) *ᵥ w, ?_⟩
      simp only [Matrix.mulVecLin_apply, u, hv, Matrix.mulVec_mulVec]
      show (P * (J * K)) *ᵥ w = (J * K * P) *ᵥ w
      rw [← Matrix.mul_assoc, ← hJP, Matrix.mul_assoc, ← hKP, ← Matrix.mul_assoc]
  -- the Gram matrix
  have g01 : bil G v (J *ᵥ v) = 0 := bil_anti hGt hJi hJ2 v
  have g02 : bil G v (K *ᵥ v) = 0 := bil_anti hGt hKi hK2 v
  have g03 : bil G v ((J * K) *ᵥ v) = 0 := bil_anti hGt hJKi hJK2 v
  have g11 : bil G (J *ᵥ v) (J *ᵥ v) = β := by rw [bil_mulVec, hJi]
  have g22 : bil G (K *ᵥ v) (K *ᵥ v) = β := by rw [bil_mulVec, hKi]
  have g33 : bil G ((J * K) *ᵥ v) ((J * K) *ᵥ v) = β := by rw [bil_mulVec, hJKi]
  have g12 : bil G (J *ᵥ v) (K *ᵥ v) = 0 := by
    rw [bil_mulVec, hJG, Matrix.neg_mul, Matrix.mul_assoc]
    unfold bil at g03 ⊢
    rw [Matrix.neg_mulVec, dotProduct_neg, ← Matrix.mulVec_mulVec, g03, neg_zero]
  have g13 : bil G (J *ᵥ v) ((J * K) *ᵥ v) = 0 := by
    rw [bil_mulVec, ← Matrix.mul_assoc, hJi]
    unfold bil at g02 ⊢
    rw [← Matrix.mulVec_mulVec, g02]
  have g23 : bil G (K *ᵥ v) ((J * K) *ᵥ v) = 0 := by
    rw [bil_mulVec, hKG]
    have e : -(G * K) * (J * K) = -(G * J) := by
      calc -(G * K) * (J * K) = -(G * (K * J) * K) := by
            simp only [Matrix.neg_mul, Matrix.mul_assoc]
        _ = G * (J * (K * K)) := by
            rw [show K * J = -(J * K) by rw [hJK, neg_neg]]
            simp only [Matrix.mul_neg, Matrix.neg_mul, neg_neg, Matrix.mul_assoc]
        _ = -(G * J) := by rw [hK2]; simp
    rw [e]
    unfold bil at g01 ⊢
    rw [Matrix.neg_mulVec, dotProduct_neg, ← Matrix.mulVec_mulVec, g01, neg_zero]
  have gram : ∀ a b : Fin 4, bil G (u a) (u b) = if a = b then β else 0 := by
    intro a b
    fin_cases a <;> fin_cases b <;>
      simp [u, g01, g02, g03, g11, g22, g33, g12, g13, g23, bil_symm hGt (J *ᵥ v) v,
        bil_symm hGt (K *ᵥ v) v, bil_symm hGt ((J * K) *ᵥ v) v,
        bil_symm hGt (K *ᵥ v) (J *ᵥ v), bil_symm hGt ((J * K) *ᵥ v) (J *ᵥ v),
        bil_symm hGt ((J * K) *ᵥ v) (K *ᵥ v), hβ]
  have hli : LinearIndependent ℂ u := by
    rw [Fintype.linearIndependent_iff]
    intro g hg a
    have h1 := congrArg (bil G (u a)) hg
    rw [bil_sum_right] at h1
    simp only [bil_smul_right, gram, mul_ite, mul_zero, Finset.sum_ite_eq, Finset.mem_univ,
      if_true] at h1
    have h0 : bil G (u a) 0 = 0 := by unfold bil; simp
    rw [h0] at h1
    exact (mul_eq_zero.1 h1).resolve_right hw
  have hspan : Submodule.span ℂ (Set.range u) ≤ LinearMap.range P.mulVecLin := by
    rw [Submodule.span_le]
    rintro _ ⟨i, rfl⟩
    exact hu_range i
  have h4 := Submodule.finrank_mono hspan
  rw [finrank_span_eq_card hli, Fintype.card_fin] at h4
  have h2 : P.rank = 2 := by exact_mod_cast hrank
  rw [Matrix.rank] at h2
  omega

end R25
end B905.LatticeL

end
