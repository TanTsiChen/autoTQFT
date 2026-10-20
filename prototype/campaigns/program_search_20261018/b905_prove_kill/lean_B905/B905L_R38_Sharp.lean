import B905L_R37_MultiScalar

/-!
# Round 38 (part 1): the multi-scalar code bound is sharp

`R37.code_boundK` gives `r ≤ 5N/16 + dim K` for an abstract projective representation with the
code-bound trace hypotheses, where `K = scalarSub hρ` is the sign kernel.  Here we show that the
loss `+ dim K` **cannot be removed** from the abstract statement, and in fact that the bound is
attained for `N = 32` and **every** value of `dim K`.

The example is the Heisenberg (Pauli) representation of `F₂^10 = F₂^5 × F₂^5` on
`ℂ^{F₂^5} ≅ ℂ^32`, `ρ(x, z) = X^x Z^z`, pulled back along the projection
`F₂^{10+k} → F₂^10`:

* `(ρ a) v w = [v = w + x(a)] · (-1)^{z(a)·w}`, with cocycle `Δ(a, b) = z(a)·x(b)`;
* `ρ(a)ᵀ ρ(a) = 1` (so `G = 1`);
* `tr ρ(a) = 32` if `x(a) = z(a) = 0` and `0` otherwise, hence always divisible by 16;
* the scalar elements are exactly the `a` with `x(a) = z(a) = 0`, a `k`-dimensional subspace.

So `r = 10 + k = 5·32/16 + dim K` (`code_boundK_sharp`), and the uniform bound `r ≤ 5N/16`
fails (`not_uniform_code_bound`).  Any removal of the `dim K` loss must therefore use more than
the frame representation: for lattice applications, information on how the sign kernel acts on
the lattice (its type-zero condition), not only on the frame.
-/

open Matrix

namespace B905.LatticeL
namespace R38

open R20 R21 R25 R33 R35 R37

/-- The Pauli index space `F₂^5` (32 points). -/
abbrev P5 := Fin 5 → ZMod 2

section Heis

variable (k : ℕ)

/-- The `X`-part of `a ∈ F₂^{10+k}`: coordinates `0..4`. -/
def xpart (a : Fin (10 + k) → ZMod 2) : P5 := fun i => a ⟨i.val, by omega⟩

/-- The `Z`-part of `a ∈ F₂^{10+k}`: coordinates `5..9`. -/
def zpart (a : Fin (10 + k) → ZMod 2) : P5 := fun i => a ⟨i.val + 5, by omega⟩

/-- The tail of `a ∈ F₂^{10+k}`: coordinates `10..9+k`. -/
def tpart (a : Fin (10 + k) → ZMod 2) : Fin k → ZMod 2 := fun j => a ⟨j.val + 10, by omega⟩

lemma xpart_add (a b : Fin (10 + k) → ZMod 2) : xpart k (a + b) = xpart k a + xpart k b := rfl
lemma zpart_add (a b : Fin (10 + k) → ZMod 2) : zpart k (a + b) = zpart k a + zpart k b := rfl
lemma xpart_zero : xpart k 0 = 0 := rfl
lemma zpart_zero : zpart k 0 = 0 := rfl

/-- The Heisenberg representation `ρ(a) = X^{x(a)} Z^{z(a)}` on `ℂ^{F₂^5}`. -/
noncomputable def heis (a : Fin (10 + k) → ZMod 2) : Matrix P5 P5 ℂ :=
  fun v w => if v = w + xpart k a then sgnC (zpart k a ⬝ᵥ w) else 0

/-- Its cocycle `Δ(a, b) = z(a)·x(b)`. -/
def heisD (a b : Fin (10 + k) → ZMod 2) : ZMod 2 := zpart k a ⬝ᵥ xpart k b

lemma heis_mul (a b : Fin (10 + k) → ZMod 2) :
    heis k a * heis k b = sgnC (heisD k a b) • heis k (a + b) := by
  ext v u
  simp only [heis, heisD, Matrix.mul_apply, Matrix.smul_apply, smul_eq_mul]
  rw [Finset.sum_eq_single (u + xpart k b)]
  · by_cases h : v = u + xpart k (a + b)
    · have h' : v = u + xpart k b + xpart k a := by rw [h, xpart_add]; abel
      rw [if_pos h', if_pos rfl, if_pos h, zpart_add, dotProduct_add, add_dotProduct, sgnC_add,
        sgnC_add]
      ring
    · have h' : ¬ v = u + xpart k b + xpart k a := by
        rw [add_assoc, add_comm (xpart k b), ← xpart_add]; exact h
      rw [if_neg h', if_neg h, zero_mul, mul_zero]
  · intro w _ hw
    rw [if_neg hw, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma heis_zero : heis k 0 = 1 := by
  ext v w
  simp only [heis, xpart_zero, zpart_zero, add_zero, zero_dotProduct, sgnC_zero, Matrix.one_apply]

theorem heis_isProjRep : IsProjRep (heis k) (heisD k) := ⟨heis_zero k, heis_mul k⟩

lemma heis_orth (a : Fin (10 + k) → ZMod 2) : (heis k a)ᵀ * 1 * heis k a = 1 := by
  rw [Matrix.mul_one]
  ext w u
  simp only [heis, Matrix.mul_apply, Matrix.transpose_apply, Matrix.one_apply]
  rw [Finset.sum_eq_single (u + xpart k a)]
  · rw [if_pos rfl]
    by_cases h : w = u
    · subst h; rw [if_pos rfl, if_pos rfl, sgnC_mul_self]
    · have h' : ¬ u + xpart k a = w + xpart k a := fun e => h (add_right_cancel e).symm
      rw [if_neg h', zero_mul, if_neg h]
  · intro v _ hv
    rw [if_neg hv, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma sgnC_eq_chi (z w : P5) : sgnC (z ⬝ᵥ w) = ((R20.chi z w : ℤ) : ℂ) := by
  unfold sgnC R20.chi
  split_ifs <;> simp

lemma sum_sgnC (z : P5) : ∑ w : P5, sgnC (z ⬝ᵥ w) = if z = 0 then 32 else 0 := by
  simp_rw [sgnC_eq_chi]
  rw [← Int.cast_sum, R21.sum_chi]
  split_ifs <;> norm_num

lemma heis_trace (a : Fin (10 + k) → ZMod 2) :
    (heis k a).trace = if xpart k a = 0 ∧ zpart k a = 0 then 32 else 0 := by
  unfold Matrix.trace
  simp only [Matrix.diag, heis]
  by_cases hx : xpart k a = 0
  · simp only [hx, add_zero, if_true, true_and]
    exact sum_sgnC _
  · have : ∀ w : P5, ¬ w = w + xpart k a := fun w e => hx (by
      have := congrArg (fun t => t - w) e
      simpa using this.symm)
    simp only [this, if_false, Finset.sum_const_zero, hx, false_and]

lemma heis_trace_dvd (a : Fin (10 + k) → ZMod 2) :
    ∃ t : ℤ, (heis k a).trace = t ∧ 16 ∣ t := by
  rw [heis_trace]
  split_ifs
  · exact ⟨32, by norm_num, by norm_num⟩
  · exact ⟨0, by norm_num, dvd_zero _⟩

/-- The scalar elements of the Heisenberg representation are those with `x = z = 0`. -/
lemma heis_scalar {a : Fin (10 + k) → ZMod 2} {c : ℂ} (h : heis k a = c • 1) :
    xpart k a = 0 ∧ zpart k a = 0 := by
  have hx : xpart k a = 0 := by
    by_contra hx
    have h1 : heis k a (xpart k a) 0 = (c • (1 : Matrix P5 P5 ℂ)) (xpart k a) 0 := by rw [h]
    have e1 : heis k a (xpart k a) 0 = 1 := by simp [heis, sgnC_zero]
    have e2 : (c • (1 : Matrix P5 P5 ℂ)) (xpart k a) 0 = 0 := by simp [hx]
    rw [e1, e2] at h1
    exact one_ne_zero h1
  refine ⟨hx, ?_⟩
  have hc : c = 1 := by
    have h1 := congrFun (congrFun h 0) 0
    simp only [heis, hx, add_zero, if_true, dotProduct_zero, sgnC_zero, Matrix.smul_apply,
      Matrix.one_apply, smul_eq_mul, mul_one] at h1
    exact h1.symm
  funext i
  have h1 := congrFun (congrFun h (Pi.single i 1)) (Pi.single i 1)
  simp only [heis, hx, add_zero, if_true, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul,
    mul_one, hc, dotProduct_single, mul_one] at h1
  exact sgnC_eq_one_iff.mp h1

/-- The sign kernel of the Heisenberg representation has dimension exactly `k`. -/
theorem heis_finrank_scalarSub :
    Module.finrank (ZMod 2) (scalarSub (heis_isProjRep k)) = k := by
  classical
  apply le_antisymm
  · let g : scalarSub (heis_isProjRep k) →ₗ[ZMod 2] (Fin k → ZMod 2) :=
      { toFun := fun a => tpart k a.1
        map_add' := fun _ _ => rfl
        map_smul' := fun _ _ => rfl }
    have hinj : Function.Injective g := by
      rintro ⟨a, ha⟩ ⟨b, hb⟩ hab
      have hab' : tpart k a = tpart k b := hab
      clear hab
      obtain ⟨-, c, hc⟩ := ha
      obtain ⟨-, c', hc'⟩ := hb
      obtain ⟨hxa, hza⟩ := heis_scalar k hc
      obtain ⟨hxb, hzb⟩ := heis_scalar k hc'
      apply Subtype.ext
      show a = b
      funext i
      by_cases h1 : i.val < 5
      · have := congrFun hxa ⟨i.val, h1⟩
        have := congrFun hxb ⟨i.val, h1⟩
        simp only [xpart, Pi.zero_apply] at *
        rw [show i = ⟨i.val, by omega⟩ from rfl]
        simp_all
      by_cases h2 : i.val < 10
      · have e1 := congrFun hza ⟨i.val - 5, by omega⟩
        have e2 := congrFun hzb ⟨i.val - 5, by omega⟩
        simp only [zpart, Pi.zero_apply] at e1 e2
        have hi : (⟨i.val - 5 + 5, by omega⟩ : Fin (10 + k)) = i := Fin.ext (by simp; omega)
        rw [hi] at e1 e2
        rw [e1, e2]
      · have e := congrFun hab' ⟨i.val - 10, by omega⟩
        simp only [tpart] at e
        have hi : (⟨i.val - 10 + 10, by omega⟩ : Fin (10 + k)) = i := Fin.ext (by simp; omega)
        rw [hi] at e
        exact e
    exact (LinearMap.finrank_le_finrank_of_injective hinj).trans (by simp)
  · have := code_boundK (heis_isProjRep k) (n := P5) (Nn := 32) (by simp) (by norm_num)
      (by norm_num) 1 (by simp) (heis_orth k) (fun a _ _ => heis_trace_dvd k a)
    omega

/-- **Sharpness of `R37.code_boundK`.**  For every `k` there is a projective representation of
`F₂^{10+k}` on `ℂ^32` satisfying all hypotheses of `code_boundK` (symmetric form `G = 1`,
traces divisible by 16), whose sign kernel has dimension exactly `k`, and for which
`r = 10 + k = 5·32/16 + dim K`.  So the loss `+ dim K` in `code_boundK` is optimal. -/
theorem code_boundK_sharp (k : ℕ) :
    ∃ (ρ : (Fin (10 + k) → ZMod 2) → Matrix P5 P5 ℂ)
      (Δ : (Fin (10 + k) → ZMod 2) → (Fin (10 + k) → ZMod 2) → ZMod 2)
      (hρ : IsProjRep ρ Δ),
      (∀ a, (ρ a)ᵀ * 1 * ρ a = 1) ∧
      (∀ a, ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t) ∧
      Module.finrank (ZMod 2) (scalarSub hρ) = k ∧
      10 + k = 5 * Fintype.card P5 / 16 + Module.finrank (ZMod 2) (scalarSub hρ) := by
  refine ⟨heis k, heisD k, heis_isProjRep k, heis_orth k, heis_trace_dvd k,
    heis_finrank_scalarSub k, ?_⟩
  rw [heis_finrank_scalarSub]
  simp

end Heis

/-- **The `dim K` loss cannot be removed in general.**  The statement "every projective
representation with the hypotheses of `code_boundK` satisfies `r ≤ 5N/16`" is false
(already for `N = 32`, `r = 11`). -/
theorem not_uniform_code_bound :
    ¬ ∀ (r : ℕ) (ρ : (Fin r → ZMod 2) → Matrix P5 P5 ℂ)
      (Δ : (Fin r → ZMod 2) → (Fin r → ZMod 2) → ZMod 2), IsProjRep ρ Δ →
      ∀ G : Matrix P5 P5 ℂ, G * G = 1 → (∀ a, (ρ a)ᵀ * G * ρ a = G) →
      (∀ a, a ≠ 0 → Δ a a = 0 → ∃ t : ℤ, (ρ a).trace = t ∧ 16 ∣ t) →
      r ≤ 5 * Fintype.card P5 / 16 := by
  intro h
  have := h (10 + 1) (heis 1) (heisD 1) (heis_isProjRep 1) 1 (by simp) (heis_orth 1)
    (fun a _ _ => heis_trace_dvd 1 a)
  simp at this

end R38
end B905.LatticeL
