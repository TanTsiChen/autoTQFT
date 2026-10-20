import B905L_R21_Reduce
import B905L_R9

/-!
# Round 23: the core configuration `NoP53` when the type-zero subgroup acts trivially

Let `L` be a lifted action of rank `5` on `E8` whose type-zero elements are exactly the vectors
`x` with `x 3 = x 4 = 0` (the configuration of `NoP53`), and write `U` for this subgroup.

**Theorem** (`noP53_of_toralU`): such an action cannot have `S_u = 1` for all `u ∈ U`.

Proof.
* The twisted averages of the root trace vanish on the three nonzero characters `l` that are
  trivial on `U`.  Since a twisted average is the sum of its (nonnegative) Cartan part and its
  (nonnegative) root part, the Cartan parts `∑_a χ_l(a) tr S_a` vanish, so the projections
  `P_l = ∑_a χ_l(a) S_a` (with `P_l² = 32 P_l`) are zero.
* If `S_u = 1` on `U`, then `∑_{l ⊥ U} P_l = 4 ∑_{u ∈ U} S_u = 32`, so `∑_a S_a = 32`,
  and hence every `S_a = 1`: the action is **toral**.
* For a toral action, `t_a = 32 v_a` with `v : F₂⁵ → F₂⁸` linear and injective, and the root
  trace is `trc(a) = 8 + ∑_{roots x} (-1)^{v_a · x} = −8 + 32 q(v_a)` (`a ≠ 0`), where `q` is the
  quadratic form of `E8/2E8`.  So `q(v_a) = 0` exactly on `U`.
* Then `T = v(U)` is totally singular, `v(F₂⁵) ⊆ T^⊥`, and `|T^⊥| = 32`, so `v(F₂⁵) = T^⊥`.  The
  Gauss sum of `q` over `T^⊥` equals `16` (since `∑_{x ∈ F₂⁸} (-1)^{q(x)} = 16`), whereas the
  pattern gives `8 − 24 = −16`.

As a consequence (`h83_of_toral_radical`), a rank-8 lifted action on a rank-8 lattice has no
3-dimensional anomaly radical `W` acting trivially on the lattice.
-/

open Matrix

namespace B905.LatticeL
namespace R23

open K11 R13 R16 R20 R21

/-! ### Linear algebra -/

/-- A square integer matrix with `P² = k P` (`k ≠ 0`) and trace zero vanishes. -/
lemma eq_zero_of_sq_trace {c : ℕ} (P : Matrix (Fin c) (Fin c) ℤ) (k : ℤ) (hk : k ≠ 0)
    (hsq : P * P = k • P) (htr : P.trace = 0) : P = 0 := by
  set e : Matrix (Fin c) (Fin c) ℚ := ((1 : ℚ) / k) • P.map (Int.castRingHom ℚ) with he
  have hkq : (k : ℚ) ≠ 0 := by exact_mod_cast hk
  have hmap : P.map (Int.castRingHom ℚ) * P.map (Int.castRingHom ℚ) =
      (k : ℚ) • P.map (Int.castRingHom ℚ) := by
    rw [← Matrix.map_mul, hsq]
    ext i j
    simp only [Matrix.map_apply, Matrix.smul_apply, smul_eq_mul, eq_intCast, Int.cast_mul]
  have hidem : e * e = e := by
    rw [he, Matrix.smul_mul, Matrix.mul_smul, hmap, smul_smul, smul_smul]
    congr 1
    field_simp
  have htr' : e.trace = 0 := by
    rw [he, Matrix.trace_smul]
    have : (P.map (Int.castRingHom ℚ)).trace = ((P.trace : ℤ) : ℚ) := by
      simp [Matrix.trace, Matrix.map_apply]
    rw [this, htr]
    simp
  have hrank := R9.rank_eq_trace_of_idem e hidem
  rw [htr'] at hrank
  have h0 : e = 0 := R9.eq_zero_of_rank_eq_zero e (by exact_mod_cast hrank)
  ext i j
  have := congrArg (fun M => M i j) h0
  simp only [he, Matrix.smul_apply, Matrix.map_apply, smul_eq_mul, Matrix.zero_apply] at this
  rcases mul_eq_zero.1 this with h | h
  · exfalso
    rw [one_div, inv_eq_zero] at h
    exact hkq h
  · simpa using h

/-! ### The twisted projections -/

section Proj

variable {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-- The twisted projection `P_l = ∑_a χ_l(a) S_a`. -/
def projL (L : LiftedAction G r) (l : Fin r → ZMod 2) : Matrix (Fin c) (Fin c) ℤ :=
  ∑ a, chi l a • L.S a

lemma projL_mul (L : LiftedAction G r) (l b : Fin r → ZMod 2) :
    projL L l * L.S b = chi l b • projL L l := by
  unfold projL
  rw [Finset.sum_mul, Finset.smul_sum]
  have e1 : ∀ a, (chi l a • L.S a) * L.S b = chi l a • L.S (a + b) := by
    intro a; rw [Matrix.smul_mul, L.S_add]
  simp only [e1]
  have e2 := Equiv.sum_comp (Equiv.addRight b) (fun a => chi l (a + b) • L.S a)
  simp only [Equiv.coe_addRight, vadd_self_zero, add_assoc, add_zero] at e2
  rw [e2]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [chi_add, smul_smul, mul_comm]

lemma projL_sq (L : LiftedAction G r) (l : Fin r → ZMod 2) :
    projL L l * projL L l = (2 ^ r : ℤ) • projL L l := by
  have e1 : projL L l * projL L l = ∑ b, chi l b • (projL L l * L.S b) := by
    conv_lhs => rw [projL]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun b _ => ?_)
    rw [Matrix.mul_smul]
    rfl
  rw [e1]
  simp only [projL_mul, smul_smul, chi_mul_self, one_smul]
  rw [Finset.sum_const, Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  rw [← Nat.cast_smul_eq_nsmul ℤ]
  push_cast
  rfl

lemma projL_trace (L : LiftedAction G r) (l : Fin r → ZMod 2) :
    (projL L l).trace = ∑ a, chi l a * (L.S a).trace := by
  unfold projL
  rw [Matrix.trace_sum]
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [Matrix.trace_smul, smul_eq_mul]

end Proj

/-- If a twisted average of a root-type trace vanishes, so does its Cartan part. -/
lemma cartan_zero_of_trc_zero {c r : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r)
    (R : Finset (Fin c → ℤ)) (l : Fin r → ZMod 2)
    (h : ∑ a, chi l a * trc L R a = 0) : ∑ a, chi l a * (L.S a).trace = 0 := by
  have e : ∑ a, chi l a * trc L R a =
      ∑ a, chi l a * (L.S a).trace + ∑ x ∈ R, stabSum L l x := by
    unfold trc stabSum
    simp only [mul_add, Finset.sum_add_distrib, Finset.mul_sum]
    congr 1
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun a _ => ?_))
    split_ifs <;> simp
  rw [e] at h
  obtain ⟨n, hn⟩ := sum_chi_trace L l
  have h1 : 0 ≤ ∑ x ∈ R, stabSum L l x :=
    Finset.sum_nonneg (fun x _ => stabSum_nonneg Γ L l x)
  have h2 : (0 : ℤ) ≤ 2 ^ r * (n : ℤ) := by positivity
  rw [hn] at h ⊢
  linarith

/-! ### The configuration of `NoP53` -/

lemma chi_zero_left {r : ℕ} (a : Fin r → ZMod 2) : chi 0 a = 1 := by
  unfold chi; simp

/-- The anomaly indicator of the `NoP53` pattern. -/
def e5 (a : Fin 5 → ZMod 2) : ℤ := if a 3 = 0 ∧ a 4 = 0 then 0 else 1

/-- The three nonzero characters trivial on `U`. -/
def lA : Fin 5 → ZMod 2 := ![0, 0, 0, 1, 0]
def lB : Fin 5 → ZMod 2 := ![0, 0, 0, 0, 1]
def lC : Fin 5 → ZMod 2 := ![0, 0, 0, 1, 1]

set_option maxRecDepth 200000 in
lemma sum_lA : ∑ a : Fin 5 → ZMod 2, chi lA a * e5 a = -8 := by decide +kernel
set_option maxRecDepth 200000 in
lemma sum_lB : ∑ a : Fin 5 → ZMod 2, chi lB a * e5 a = -8 := by decide +kernel
set_option maxRecDepth 200000 in
lemma sum_lC : ∑ a : Fin 5 → ZMod 2, chi lC a * e5 a = -8 := by decide +kernel

set_option maxRecDepth 200000 in
lemma chi_four (a : Fin 5 → ZMod 2) :
    chi 0 a + chi lA a + chi lB a + chi lC a = if a 3 = 0 ∧ a 4 = 0 then 4 else 0 := by
  revert a; decide +kernel

set_option maxRecDepth 200000 in
lemma sum_four : ∑ a : Fin 5 → ZMod 2, (if a 3 = 0 ∧ a 4 = 0 then (4 : ℤ) else 0) = 32 := by
  decide +kernel

lemma eps_eq_e5 {L : LiftedAction E8Data.G 5} {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) (a : Fin 5 → ZMod 2) : eps F a = e5 a := by
  unfold eps e5
  by_cases h : a 3 = 0 ∧ a 4 = 0
  · rw [if_pos ((hT a).2 h), if_pos h]
  · rw [if_neg (fun h' => h ((hT a).1 h')), if_neg h]

lemma trc_avg_zero {L : LiftedAction E8Data.G 5} {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) (l : Fin 5 → ZMod 2) (hl : l ≠ 0)
    (hs : ∑ a : Fin 5 → ZMod 2, chi l a * e5 a = -8) :
    ∑ a, chi l a * trc L rootE8 a = 0 := by
  rw [sum_chi_trc_E8, sum_chi, if_neg hl]
  have : ∀ a, chi l a * eps F a = chi l a * e5 a := fun a => by rw [eps_eq_e5 hT]
  rw [Finset.sum_congr rfl (fun a _ => this a), hs]
  norm_num

lemma projL_zero_of {L : LiftedAction E8Data.G 5} {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) (l : Fin 5 → ZMod 2) (hl : l ≠ 0)
    (hs : ∑ a : Fin 5 → ZMod 2, chi l a * e5 a = -8) : projL L l = 0 := by
  apply eq_zero_of_sq_trace _ (2 ^ 5) (by norm_num) (projL_sq L l)
  rw [projL_trace]
  exact cartan_zero_of_trc_zero E8Data L rootE8 l (trc_avg_zero hT l hl hs)

/-- **If `U` acts trivially, the whole action is toral.** -/
theorem toral_of_toralU {L : LiftedAction E8Data.G 5} {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0))
    (hU : ∀ x : Fin 5 → ZMod 2, x 3 = 0 → x 4 = 0 → L.S x = 1) (b : Fin 5 → ZMod 2) :
    L.S b = 1 := by
  have hA := projL_zero_of hT lA (by decide) sum_lA
  have hB := projL_zero_of hT lB (by decide) sum_lB
  have hC := projL_zero_of hT lC (by decide) sum_lC
  have hsum : projL L 0 + projL L lA + projL L lB + projL L lC =
      ∑ a : Fin 5 → ZMod 2, (if a 3 = 0 ∧ a 4 = 0 then (4 : ℤ) else 0) • L.S a := by
    unfold projL
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [← add_smul, ← add_smul, ← add_smul, chi_four]
  have hsum2 : ∑ a : Fin 5 → ZMod 2, (if a 3 = 0 ∧ a 4 = 0 then (4 : ℤ) else 0) • L.S a =
      (32 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
    have e : ∀ a : Fin 5 → ZMod 2, (if a 3 = 0 ∧ a 4 = 0 then (4 : ℤ) else 0) • L.S a =
        (if a 3 = 0 ∧ a 4 = 0 then (4 : ℤ) else 0) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
      intro a
      split_ifs with h
      · rw [hU a h.1 h.2]
      · simp
    rw [Finset.sum_congr rfl (fun a _ => e a), ← Finset.sum_smul, sum_four]
  rw [hA, hB, hC, add_zero, add_zero, add_zero, hsum2] at hsum
  have hb := projL_mul L 0 b
  rw [hsum, chi_zero_left, one_smul, Matrix.smul_mul, Matrix.one_mul] at hb
  ext i j
  have := congrArg (fun M => M i j) hb
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  linarith

/-! ### The toral case -/

/-- The quadratic form of `E8/2E8` on the dual coordinates: `q(v) = vᵀ E8⁻¹ v / 2 (mod 2)`. -/
def qf (v : Fin 8 → ZMod 2) : ZMod 2 :=
  v 2 + v 3 + v 6 + v 7 + v 0 * v 1 + v 0 * v 2 + v 1 * v 3 + v 1 * v 5 + v 1 * v 7 +
    v 4 * v 5 + v 4 * v 7 + v 6 * v 7

/-- Its polar form. -/
def bf (v w : Fin 8 → ZMod 2) : ZMod 2 :=
  (v 0 * w 1 + v 1 * w 0) + (v 0 * w 2 + v 2 * w 0) + (v 1 * w 3 + v 3 * w 1) +
    (v 1 * w 5 + v 5 * w 1) + (v 1 * w 7 + v 7 * w 1) + (v 4 * w 5 + v 5 * w 4) +
    (v 4 * w 7 + v 7 * w 4) + (v 6 * w 7 + v 7 * w 6)

lemma qf_add (v w : Fin 8 → ZMod 2) : qf (v + w) = qf v + qf w + bf v w := by
  simp only [qf, bf, Pi.add_apply]
  ring

lemma bf_add_left (v v' w : Fin 8 → ZMod 2) : bf (v + v') w = bf v w + bf v' w := by
  simp only [bf, Pi.add_apply]
  ring

lemma bf_add_right (v w w' : Fin 8 → ZMod 2) : bf v (w + w') = bf v w + bf v w' := by
  simp only [bf, Pi.add_apply]
  ring

lemma qf_zero : qf 0 = 0 := by decide

/-- The sign `(-1)^z`. -/
def sgn2 (z : ZMod 2) : ℤ := if z = 0 then 1 else -1

lemma sgn2_add (y z : ZMod 2) : sgn2 (y + z) = sgn2 y * sgn2 z := by
  revert y z; decide

/-- The roots of `E8` as a list. -/
def rootL : List (Fin 8 → ℤ) := R0P.map (fun n => vec8 (unpack 8 n))

/-- The sign sum `∑_{roots x} (-1)^{v · x}`. -/
def NfL (v : Fin 8 → ZMod 2) : ℤ :=
  (rootL.map fun x => sgn2 (∑ i, v i * ((x i : ℤ) : ZMod 2))).sum

set_option maxRecDepth 200000 in
/-- The root sign sums: `∑_{roots x} (-1)^{v · x} = −16 + 32 q(v)` for `v ≠ 0`. -/
theorem nf_formula : ∀ v : Fin 8 → ZMod 2, v ≠ 0 → NfL v = if qf v = 0 then -16 else 16 := by
  decide +kernel

set_option maxRecDepth 200000 in
theorem gauss0 : ∑ v : Fin 8 → ZMod 2, sgn2 (qf v) = 16 := by decide +kernel

set_option maxRecDepth 200000 in
lemma bf_nondeg : ∀ t : Fin 8 → ZMod 2, t ≠ 0 → ∃ i : Fin 8, bf (Pi.single i 1) t ≠ 0 := by
  decide +kernel

lemma sum_sgn2_bf_ne (t : Fin 8 → ZMod 2) (ht : t ≠ 0) :
    ∑ x : Fin 8 → ZMod 2, sgn2 (bf x t) = 0 := by
  obtain ⟨i, hi⟩ := bf_nondeg t ht
  apply sum_eq_zero_of_neg _ (Pi.single i 1)
  intro x
  rw [bf_add_left, sgn2_add, zmod2_one_of_ne hi]
  simp [sgn2]

lemma gauss_t (t : Fin 8 → ZMod 2) :
    ∑ x : Fin 8 → ZMod 2, sgn2 (qf x + bf x t) = 16 * sgn2 (qf t) := by
  have e : ∀ x, qf x + bf x t = qf (x + t) + qf t := by
    intro x
    rw [qf_add]
    have : qf t + qf t = 0 := CharTwo.add_self_eq_zero _
    linear_combination (-1 : ZMod 2) * this
  simp only [e, sgn2_add]
  rw [← Finset.sum_mul]
  have h2 := Equiv.sum_comp (Equiv.addRight t) (fun x => sgn2 (qf x))
  simp only [Equiv.coe_addRight] at h2
  rw [h2, gauss0]

set_option maxRecDepth 200000 in
lemma sum_pattern : ∑ a : Fin 5 → ZMod 2, (if a 3 = 0 ∧ a 4 = 0 then (1 : ℤ) else -1) = -16 := by
  decide +kernel

/-! #### Toral actions -/

section Toral

variable {L : LiftedAction E8Data.G 5}

lemma t_add (hS : ∀ a, L.S a = 1) (a b : Fin 5 → ZMod 2) : L.t (a + b) = L.t a + L.t b := by
  funext i
  have h := L.cocycle a b i
  rw [hS a, Fbit_one, hS b] at h
  simp only [Matrix.one_apply, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero, Int.cast_ite,
    Int.cast_one, Int.cast_zero, mul_ite, mul_one, Finset.sum_ite_eq', Finset.mem_univ,
    if_true] at h
  rw [h, Pi.add_apply]
  exact add_comm _ _

lemma t_double (hS : ∀ a, L.S a = 1) (a : Fin 5 → ZMod 2) (i : Fin 8) : 2 * L.t a i = 0 := by
  have h := congrFun (t_add hS a a) i
  rw [vadd_self_zero, L.t_zero] at h
  simp only [Pi.zero_apply, Pi.add_apply] at h
  rw [two_mul]
  exact h.symm

/-- The bit vector of a toral element: `t_a = 32 v_a`. -/
def vb (L : LiftedAction E8Data.G 5) (a : Fin 5 → ZMod 2) : Fin 8 → ZMod 2 :=
  fun i => if L.t a i = 0 then 0 else 1

lemma t_cases (hS : ∀ a, L.S a = 1) (a : Fin 5 → ZMod 2) (i : Fin 8) :
    L.t a i = 0 ∨ L.t a i = 2 ^ 5 :=
  two_torsion_cases _ (t_double hS a i)

lemma two5_ne : (2 ^ 5 : ZMod (2 ^ (5 + 1))) ≠ 0 := by decide

lemma two5_add : (2 ^ 5 : ZMod (2 ^ (5 + 1))) + 2 ^ 5 = 0 := by decide

lemma t_eq_vb (hS : ∀ a, L.S a = 1) (a : Fin 5 → ZMod 2) (i : Fin 8) :
    L.t a i = 2 ^ 5 * ((((vb L a i).val : ℕ) : ℤ) : ZMod (2 ^ (5 + 1))) := by
  unfold vb
  rcases t_cases hS a i with h | h
  · rw [if_pos h, h]; simp
  · rw [if_neg (by rw [h]; exact two5_ne), h]
    have : (1 : ZMod 2).val = 1 := rfl
    rw [this]; simp

lemma vb_zero : vb L 0 = 0 := by
  funext i
  simp [vb, L.t_zero]

lemma vb_add (hS : ∀ a, L.S a = 1) (a b : Fin 5 → ZMod 2) : vb L (a + b) = vb L a + vb L b := by
  funext i
  have h := congrFun (t_add hS a b) i
  simp only [Pi.add_apply] at h
  simp only [vb, Pi.add_apply]
  rcases t_cases hS a i with ha | ha <;> rcases t_cases hS b i with hb | hb <;>
    rw [ha, hb] at h <;> rw [h, ha, hb]
  · simp
  · simp
  · simp
  · rw [two5_add, if_pos rfl, if_neg two5_ne]; decide

lemma vb_eq_zero (hS : ∀ a, L.S a = 1) {a : Fin 5 → ZMod 2} (h : vb L a = 0) : a = 0 := by
  apply L.faithful a (hS a)
  funext i
  rw [t_eq_vb hS a i, congrFun h i]
  simp

lemma vb_inj (hS : ∀ a, L.S a = 1) : Function.Injective (vb L) := by
  intro a b h
  have h2 : vb L (a + b) = 0 := by rw [vb_add hS, h, CharTwo.add_self_eq_zero]
  have h3 := vb_eq_zero hS h2
  funext i
  have := congrFun h3 i
  simp only [Pi.add_apply, Pi.zero_apply] at this
  linear_combination this - CharTwo.add_self_eq_zero (b i)

lemma phase_toral (hS : ∀ a, L.S a = 1) (a : Fin 5 → ZMod 2) (x : Fin 8 → ℤ) :
    sgnZ (phase L a x) = sgn2 (∑ i, vb L a i * ((x i : ℤ) : ZMod 2)) := by
  have hp : phase L a x =
      2 ^ 5 * (((∑ i, (((vb L a i).val : ℕ) : ℤ) * x i : ℤ)) : ZMod (2 ^ (5 + 1))) := by
    unfold phase
    rw [hS a, Fbit_one, emb_zero, add_zero]
    simp only [t_eq_vb hS a, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl (fun i _ => by ring)
  rw [hp]
  unfold sgnZ sgn2
  have key := half_mul_intCast_eq_iff (r := 5) (∑ i, (((vb L a i).val : ℕ) : ℤ) * x i) 0
  simp only [Int.cast_zero, mul_zero] at key
  have e2 : (((∑ i, (((vb L a i).val : ℕ) : ℤ) * x i : ℤ)) : ZMod 2) =
      ∑ i, vb L a i * ((x i : ℤ) : ZMod 2) := by
    push_cast
    simp
  by_cases h : (∑ i, vb L a i * ((x i : ℤ) : ZMod 2)) = 0
  · rw [if_pos h, if_pos (key.2 (by rw [e2, h]))]
  · rw [if_neg h, if_neg (fun h' => h (by rw [← e2]; exact key.1 h'))]

set_option maxRecDepth 200000 in
lemma rootL_nodup : rootL.Nodup := by decide +kernel

lemma rootE8_eq : rootE8 = rootL.toFinset := rfl

lemma trc_toral (hS : ∀ a, L.S a = 1) (a : Fin 5 → ZMod 2) :
    trc L rootE8 a = 8 + NfL (vb L a) := by
  unfold trc
  rw [hS a]
  have e : ∀ x ∈ rootE8, (if (1 : Matrix (Fin 8) (Fin 8) ℤ) *ᵥ x = x then
      sgnZ (phase L a x) else 0) = sgn2 (∑ i, vb L a i * ((x i : ℤ) : ZMod 2)) := by
    intro x _
    rw [Matrix.one_mulVec, if_pos rfl, phase_toral hS]
  rw [Finset.sum_congr rfl e, rootE8_eq, List.sum_toFinset _ rootL_nodup]
  simp only [Matrix.trace_one, Fintype.card_fin]
  rfl

lemma qf_vb (hS : ∀ a, L.S a = 1) {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) (a : Fin 5 → ZMod 2) :
    qf (vb L a) = 0 ↔ (a 3 = 0 ∧ a 4 = 0) := by
  by_cases ha : a = 0
  · subst ha
    rw [vb_zero, qf_zero]
    simp
  · have h1 := trc_toral hS a
    rw [trc_formula L F a, if_neg ha, eps_eq_e5 hT] at h1
    have hv : vb L a ≠ 0 := fun h => ha (vb_eq_zero hS h)
    rw [nf_formula _ hv] at h1
    unfold e5 at h1
    by_cases hq : qf (vb L a) = 0 <;> by_cases hu : (a 3 = 0 ∧ a 4 = 0) <;>
      simp only [hq, hu, if_true, if_false, true_iff, not_true, false_iff,
        iff_false] at h1 ⊢ <;> trivial

end Toral

/-- The embedding `F₂³ → U`. -/
def iota3 (c : Fin 3 → ZMod 2) : Fin 5 → ZMod 2 := ![c 0, c 1, c 2, 0, 0]

lemma iota3_add (c c' : Fin 3 → ZMod 2) : iota3 (c + c') = iota3 c + iota3 c' := by
  funext i
  fin_cases i <;> simp [iota3]

lemma iota3_zero : iota3 0 = 0 := by
  funext i
  fin_cases i <;> simp [iota3]

lemma iota3_inj {c : Fin 3 → ZMod 2} (h : iota3 c = 0) : c = 0 := by
  funext i
  have := congrFun h (Fin.castLE (by norm_num) i)
  fin_cases i <;> simpa [iota3] using this

theorem noP53_of_toral {L : LiftedAction E8Data.G 5} {F : FixedData L}
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) (hS : ∀ a, L.S a = 1) : False := by
  classical
  set v := vb L with hv
  have hq := qf_vb hS hT
  have hqU : ∀ c, qf (v (iota3 c)) = 0 := fun c => (hq _).2 ⟨rfl, rfl⟩
  -- orthogonality to `T = v(U)`
  have horth : ∀ a c, bf (v a) (v (iota3 c)) = 0 := by
    intro a c
    have e1 : qf (v (a + iota3 c)) = qf (v a) := by
      have hiff : qf (v (a + iota3 c)) = 0 ↔ qf (v a) = 0 := by
        rw [hq, hq]
        simp [iota3]
      rcases zmod2_eq_zero_or_one (qf (v a)) with h | h
      · rw [h]; exact hiff.2 h
      · rw [h]
        rcases zmod2_eq_zero_or_one (qf (v (a + iota3 c))) with h' | h'
        · exfalso; rw [hiff.1 h'] at h; exact zero_ne_one h
        · exact h'
    have e2 := qf_add (v a) (v (iota3 c))
    rw [← vb_add hS, e1, hqU] at e2
    linear_combination -e2
  -- the inner character sums over `U`
  set Tp := Finset.univ.filter (fun x : Fin 8 → ZMod 2 => ∀ c, bf x (v (iota3 c)) = 0) with hTp
  have hbfadd : ∀ x c c', bf x (v (iota3 (c + c'))) = bf x (v (iota3 c)) + bf x (v (iota3 c')) := by
    intro x c c'
    rw [iota3_add, hv, vb_add hS, bf_add_right]
  have hin : ∀ x, ∑ c : Fin 3 → ZMod 2, sgn2 (bf x (v (iota3 c))) = if x ∈ Tp then 8 else 0 := by
    intro x
    by_cases hx : x ∈ Tp
    · rw [if_pos hx]
      have hx' := (Finset.mem_filter.1 hx).2
      simp only [hx', sgn2, if_true, Finset.sum_const, Finset.card_univ, Fintype.card_fun,
        ZMod.card, Fintype.card_fin]
      rfl
    · rw [if_neg hx]
      have : ¬ ∀ c, bf x (v (iota3 c)) = 0 := fun h => hx (Finset.mem_filter.2 ⟨Finset.mem_univ _, h⟩)
      push_neg at this
      obtain ⟨c0, hc0⟩ := this
      apply sum_eq_zero_of_neg _ c0
      intro c
      rw [hbfadd, sgn2_add, zmod2_one_of_ne hc0]
      simp [sgn2]
  -- the Gauss sum over `T^⊥`
  have hA : ∑ x : Fin 8 → ZMod 2, ∑ c : Fin 3 → ZMod 2, sgn2 (qf x) * sgn2 (bf x (v (iota3 c))) =
      8 * ∑ x ∈ Tp, sgn2 (qf x) := by
    simp only [← Finset.mul_sum, hin, mul_ite, mul_zero]
    rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.mul_sum]
    refine Finset.sum_congr ?_ (fun x _ => by ring)
    rw [hTp]
    ext x; simp
  have hA' : ∑ x : Fin 8 → ZMod 2, ∑ c : Fin 3 → ZMod 2, sgn2 (qf x) * sgn2 (bf x (v (iota3 c))) =
      128 := by
    rw [Finset.sum_comm]
    simp only [← sgn2_add, gauss_t, hqU]
    simp [sgn2]
  -- the size of `T^⊥`
  have hB : ∑ x : Fin 8 → ZMod 2, ∑ c : Fin 3 → ZMod 2, sgn2 (bf x (v (iota3 c))) =
      8 * (Tp.card : ℤ) := by
    simp only [hin]
    rw [Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, nsmul_eq_mul,
      Finset.filter_mem_eq_inter, Finset.univ_inter]
    ring
  have hB' : ∑ x : Fin 8 → ZMod 2, ∑ c : Fin 3 → ZMod 2, sgn2 (bf x (v (iota3 c))) = 256 := by
    rw [Finset.sum_comm, Finset.sum_eq_single (0 : Fin 3 → ZMod 2)]
    · rw [iota3_zero, hv, vb_zero]
      have : ∀ x : Fin 8 → ZMod 2, bf x 0 = 0 := by intro x; simp [bf]
      simp only [this, sgn2, if_true, Finset.sum_const, Finset.card_univ, Fintype.card_fun,
        ZMod.card, Fintype.card_fin]
      rfl
    · intro c _ hc
      apply sum_sgn2_bf_ne
      intro h0
      exact hc (iota3_inj (vb_eq_zero hS h0))
    · intro h; exact absurd (Finset.mem_univ _) h
  have hcard : Tp.card = 32 := by
    have := hB.symm.trans hB'
    omega
  -- `v(F₂⁵) = T^⊥`
  have hsub : Finset.univ.image v ⊆ Tp := by
    intro x hx
    obtain ⟨a, _, rfl⟩ := Finset.mem_image.1 hx
    exact Finset.mem_filter.2 ⟨Finset.mem_univ _, horth a⟩
  have himcard : (Finset.univ.image v).card = 32 := by
    rw [Finset.card_image_of_injective _ (vb_inj hS)]
    simp
  have heq : Finset.univ.image v = Tp :=
    Finset.eq_of_subset_of_card_le hsub (by rw [hcard, himcard])
  have hV : ∑ x ∈ Tp, sgn2 (qf x) = -16 := by
    rw [← heq, Finset.sum_image (fun a _ b _ h => vb_inj hS h)]
    rw [← sum_pattern]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    unfold sgn2
    by_cases hu : a 3 = 0 ∧ a 4 = 0
    · rw [if_pos ((hq a).2 hu), if_pos hu]
    · rw [if_neg (fun h => hu ((hq a).1 h)), if_neg hu]
  rw [hA, hV] at hA'
  norm_num at hA'

/-- **`NoP53` holds when the type-zero subgroup `U = {x | x 3 = x 4 = 0}` acts trivially on
the lattice.** -/
theorem noP53_of_toralU (L : LiftedAction E8Data.G 5) (F : FixedData L)
    (hT : ∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0))
    (hU : ∀ x : Fin 5 → ZMod 2, x 3 = 0 → x 4 = 0 → L.S x = 1) : False :=
  noP53_of_toral hT (toral_of_toralU hT hU)

/-! ### Consequence for the exceptional case `(8, 3)` -/

theorem toral_radical_contra (L : LiftedAction E8Data.G 8) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (hW : IsAnomalyRadical F W)
    (hWt : ∀ w ∈ W, L.S w = 1) (h3 : Module.finrank (ZMod 2) W = 3) : False := by
  classical
  have h8 : Nat.card W = 8 := by rw [R15.card_submodule, h3]; norm_num
  obtain ⟨a, b, ha, hb, hab⟩ := exists_two_anomalous L F W h8
  have hab1 := anomalous_add F W hW h8 ha hb hab
  have hnot : ∀ {x}, eps F x = 1 → x ∉ W := by
    intro x hx hxW
    rw [eps_of_mem_radical L F hW hxW] at hx
    norm_num at hx
  -- a basis of `W`
  let β := Module.finBasisOfFinrankEq (ZMod 2) W h3
  let w : Fin 3 → (Fin 8 → ZMod 2) := fun i => (β i : Fin 8 → ZMod 2)
  have hwW : ∀ i, w i ∈ W := fun i => (β i).2
  set v := vec5 w a b
  set ι := emb5 v
  -- the `W`-part
  have hpart : ∀ x : Fin 5 → ZMod 2, x 0 • w 0 + x 1 • w 1 + x 2 • w 2 ∈ W := by
    intro x
    exact W.add_mem (W.add_mem (W.smul_mem _ (hwW 0)) (W.smul_mem _ (hwW 1)))
      (W.smul_mem _ (hwW 2))
  -- the `⟨a, b⟩`-part
  have heps : ∀ x : Fin 5 → ZMod 2,
      eps F (ι x) = eps F (x 3 • a + x 4 • b) := by
    intro x
    show eps F (emb5 (vec5 w a b) x) = _
    rw [emb5_split, add_comm]
    exact eps_add_of_radical hW (hpart x) _
  have hcase : ∀ x : Fin 5 → ZMod 2, (x 3 = 0 ∧ x 4 = 0) ∨ eps F (x 3 • a + x 4 • b) = 1 := by
    intro x
    rcases zmod2_eq_zero_or_one (x 3) with h3' | h3' <;>
      rcases zmod2_eq_zero_or_one (x 4) with h4' | h4'
    · left; exact ⟨h3', h4'⟩
    · right; rw [h3', h4']; simpa using hb
    · right; rw [h3', h4']; simpa using ha
    · right; rw [h3', h4']; simpa using hab1
  have htype : ∀ x : Fin 5 → ZMod 2, TypeZero F (ι x) ↔ (x 3 = 0 ∧ x 4 = 0) := by
    intro x
    rw [← eps_eq_zero_iff, heps]
    constructor
    · intro h0
      rcases hcase x with h | h
      · exact h
      · rw [h] at h0; norm_num at h0
    · rintro ⟨h3', h4'⟩
      rw [h3', h4', zero_smul, zero_smul, add_zero]
      exact eps_zero E8Data L F
  have hinj : Function.Injective ι := by
    rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
    intro x hx
    have hx' : (x 0 • w 0 + x 1 • w 1 + x 2 • w 2) + (x 3 • a + x 4 • b) = 0 := by
      have : emb5 (vec5 w a b) x = 0 := hx
      rwa [emb5_split] at this
    have hab0 : x 3 = 0 ∧ x 4 = 0 := by
      rcases hcase x with h | h
      · exact h
      · exfalso
        apply hnot h
        have : x 3 • a + x 4 • b = -(x 0 • w 0 + x 1 • w 1 + x 2 • w 2) := by
          rw [eq_neg_iff_add_eq_zero, add_comm]; exact hx'
        rw [this]
        exact W.neg_mem (hpart x)
    rw [hab0.1, hab0.2, zero_smul, zero_smul, add_zero, add_zero] at hx'
    -- linear independence of the basis of `W`
    have hli := β.linearIndependent
    have hsum : ∑ i : Fin 3, x (Fin.castLE (by norm_num) i) • β i = 0 := by
      apply Subtype.ext
      simp only [Fin.sum_univ_three, ZeroMemClass.coe_zero]
      exact hx'
    have hcoef := (Fintype.linearIndependent_iff.1 hli) _ hsum
    funext i
    fin_cases i
    · exact hcoef 0
    · exact hcoef 1
    · exact hcoef 2
    · exact hab0.1
    · exact hab0.2
  refine noP53_of_toralU (R8.restrictSub ι L hinj) (R8.restrictSubFixed ι F hinj)
    (fun x => (R8.restrictSub_typeZero ι F hinj x).trans (htype x)) ?_
  intro x hx3 hx4
  show L.S (ι x) = 1
  apply hWt
  show emb5 (vec5 w a b) x ∈ W
  rw [emb5_split, hx3, hx4, zero_smul, zero_smul, add_zero, add_zero]
  exact hpart x

/-- **A 3-dimensional anomaly radical cannot act trivially on the lattice.**  For a rank-8
lifted action on a rank-8 Gram matrix, an anomaly radical `W` of dimension `3` must contain an
element `w` with `S_w ≠ 1`. -/
theorem h83_of_toral_radical (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (hW : IsAnomalyRadical F W)
    (hWt : ∀ w ∈ W, L.S w = 1) : Module.finrank (ZMod 2) W ≠ 3 := by
  intro h3
  obtain ⟨P, hP', hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP'
  refine toral_radical_contra (transAction E L) (transFixed E F) W (radical_transport E F W hW)
    ?_ h3
  intro w hw
  show E.Q * L.S w * E.P = 1
  rw [hWt w hw, Matrix.mul_one, E.QP]

end R23
end B905.LatticeL
