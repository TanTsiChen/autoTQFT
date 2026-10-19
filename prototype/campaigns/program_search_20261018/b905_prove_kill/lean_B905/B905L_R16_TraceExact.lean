import B905L_R13_E8L

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 16 (part 3): the exact weight-one trace of every element of a lifted action on `E8`

Round 13 proved `trc ≤ −4` for nonzero type-zero elements.  Here the same twelve models give the
exact values (`trc_eq_E8`): for `a ≠ 0`,
`trc(a) = −8` if `a` has type zero and `trc(a) = 24` otherwise.
These are the traces of the two involution classes of `E8(ℂ)` on its Lie algebra.

* `typeZero_model_iff`: the type-zero condition in a model basis, as an equivalence.
* `checkRepEx`: the finite check at a model, now for every characteristic bit vector.
* `trc_eq_of_model`, `trc_eq_E8`.
-/

open Matrix

namespace B905.LatticeL
namespace R16

open K11 R13

variable {c r : ℕ}

/-- **Type zero in the model basis, as an equivalence.** -/
theorem typeZero_model_iff (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (R : Matrix (Fin d) (Fin c) ℤ)
    (A : Matrix (Fin d) (Fin d) ℤ) (hfix : L.S a * U = U) (hRU : R * U = 1)
    (hspan : ∀ x, L.S a *ᵥ x = x → U *ᵥ (R *ᵥ x) = x)
    (hHA : (Uᵀ * Γ.G * U) * A = (2 : ℤ) • 1) (hAH : A * (Uᵀ * Γ.G * U) = (2 : ℤ) • 1)
    (hAs : Aᵀ = A) :
    (TypeZero F a ↔ (8 : ℤ) ∣ ((c : ℤ) - d) + betaOf L a U ⬝ᵥ (A *ᵥ betaOf L a U)) ∧
      ∀ z, (2 : ℤ) ∣ z ⬝ᵥ (A *ᵥ z) + betaOf L a U ⬝ᵥ (A *ᵥ z) := by
  set β := betaOf L a U with hβ
  set H := Uᵀ * Γ.G * U with hH
  have hUinj : Function.Injective U.mulVec := mat_inj_of_left U R hRU
  have hfixx : ∀ x, L.S a *ᵥ x = x ↔ (L.S a - 1) *ᵥ x = 0 := by
    intro x; rw [sub_mulVec, one_mulVec, sub_eq_zero]
  -- the characteristic property
  have hchar : ∀ z, (2 : ℤ) ∣ z ⬝ᵥ (A *ᵥ z) + β ⬝ᵥ (A *ᵥ z) := by
    have hcv := charVec_of_phase Γ L a U (by rw [Matrix.sub_mul, Matrix.one_mul, hfix, sub_self])
      (fun x hx => ⟨R *ᵥ x, hspan x ((hfixx x).2 hx)⟩) hUinj β
      (phase_fixedBasis Γ L a U hfix)
    intro z
    obtain ⟨y, hy, hdiv⟩ := hcv z
    have hy' : H *ᵥ y = (2 : ℤ) • z := hy
    have hyA : y = A *ᵥ z := by
      have h1 := congrArg (fun v => A *ᵥ v) hy'
      simp only [mulVec_mulVec, hAH, mulVec_smul, smul_mulVec, one_mulVec] at h1
      funext i
      have := congrFun h1 i
      simp only [Pi.smul_apply, smul_eq_mul] at this
      linarith
    rw [← hyA]
    exact hdiv
  refine ⟨?_, hchar⟩
  -- change of basis
  set d' := F.d a
  set U' := F.U a with hU'
  have hU'fix : ∀ y, L.S a *ᵥ (U' *ᵥ y) = U' *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [mulVec_mulVec]
    exact sub_eq_zero.1 h
  set W : Matrix (Fin d) (Fin d') ℤ := R * U' with hW
  have hUW : U * W = U' := by
    apply mat_eq_of_mulVec
    intro y
    rw [hW, ← mulVec_mulVec, ← mulVec_mulVec, hspan _ (hU'fix y)]
  have hcol : ∀ k : Fin d, ∃ y : Fin d' → ℤ, U' *ᵥ y = U *ᵥ Pi.single k 1 := by
    intro k
    apply F.U_spans a
    rw [← hfixx, mulVec_mulVec, hfix]
  choose yv hyv using hcol
  set V : Matrix (Fin d') (Fin d) ℤ := Matrix.of fun j k => yv k j with hV
  have hU'V : U' * V = U := by
    apply mat_eq_of_mulVec
    intro z
    have : V *ᵥ z = ∑ k, z k • yv k := by
      funext j; simp [hV, mulVec, dotProduct, Finset.sum_apply, mul_comm]
    rw [← mulVec_mulVec, this, mulVec_sum]
    have hz : z = ∑ k, z k • (Pi.single k 1 : Fin d → ℤ) := by
      funext j; simp [Finset.sum_apply, Pi.single_apply]
    conv_rhs => rw [hz, mulVec_sum]
    refine Finset.sum_congr rfl (fun k _ => ?_)
    rw [mulVec_smul, hyv k, mulVec_smul]
  have hWV : W * V = 1 := by
    rw [hW, Matrix.mul_assoc, hU'V, hRU]
  have hVW : V * W = 1 := by
    have h1 : U' * (V * W) = U' := by rw [← Matrix.mul_assoc, hU'V, hUW]
    apply mat_eq_of_mulVec
    intro y
    apply F.U_indep a
    show U' *ᵥ ((V * W) *ᵥ y) = U' *ᵥ ((1 : Matrix (Fin d') (Fin d') ℤ) *ᵥ y)
    rw [one_mulVec, mulVec_mulVec, h1]
  have hdd : d' = d := by
    have h1 := injective_le V (mat_inj_of_left V W hWV)
    have h2 := injective_le W (mat_inj_of_left W V hVW)
    omega
  -- the transported `A`
  set A' : Matrix (Fin d') (Fin d') ℤ := V * A * Vᵀ with hA'
  have hH' : R11.Hfix F a = Wᵀ * H * W := by
    show U'ᵀ * Γ.G * U' = _
    rw [← hUW, hH, transpose_mul]
    simp only [Matrix.mul_assoc]
  have hHA' : R11.Hfix F a * A' = (2 : ℤ) • 1 := by
    rw [hH', hA']
    calc Wᵀ * H * W * (V * A * Vᵀ) = Wᵀ * (H * ((W * V) * A)) * Vᵀ := by
          simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • (Wᵀ * Vᵀ) := by
          rw [hWV, Matrix.one_mul, hHA, Matrix.mul_smul, Matrix.mul_one, Matrix.smul_mul]
      _ = (2 : ℤ) • 1 := by rw [← transpose_mul, hVW, transpose_one]
  rw [R11.typeZero_iff_int Γ F a A' hHA']
  -- the bits in the two bases
  set b' := R11.bZ F a with hb'
  have hVb : ∀ k, β k = if (Vᵀ *ᵥ b') k % 2 = 0 then 0 else 1 := by
    intro k
    have e1 : U *ᵥ Pi.single k 1 = U' *ᵥ yv k := (hyv k).symm
    have e2 := phase_U Γ L F a (yv k)
    have e3 : (Vᵀ *ᵥ b') k = yv k ⬝ᵥ b' := by
      simp [hV, mulVec, dotProduct, transpose_apply, of_apply]
    show bitOf (phase L a (U *ᵥ Pi.single k 1)) = _
    rw [e1, e2, e3]
    exact bitOf_two_pow_mul _
  set m : Fin d → ℤ := fun k => ((Vᵀ *ᵥ b') k - β k) / 2 with hm
  have hVbm : Vᵀ *ᵥ b' = β + (2 : ℤ) • m := by
    funext k
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, hm]
    have := hVb k
    split_ifs at this with h <;> omega
  have hquad : b' ⬝ᵥ (A' *ᵥ b') = (Vᵀ *ᵥ b') ⬝ᵥ (A *ᵥ (Vᵀ *ᵥ b')) := by
    rw [hA', ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, ← mulVec_transpose]
  have hsym : ∀ u v, u ⬝ᵥ (A *ᵥ v) = v ⬝ᵥ (A *ᵥ u) := by
    intro u v
    rw [dotProduct_mulVec, ← mulVec_transpose, hAs, dotProduct_comm]
  have hexp : (β + (2 : ℤ) • m) ⬝ᵥ (A *ᵥ (β + (2 : ℤ) • m)) =
      β ⬝ᵥ (A *ᵥ β) + 4 * (m ⬝ᵥ (A *ᵥ m) + β ⬝ᵥ (A *ᵥ m)) := by
    simp only [mulVec_add, mulVec_smul, add_dotProduct, dotProduct_add, smul_dotProduct,
      dotProduct_smul, smul_eq_mul]
    rw [hsym m β]
    ring
  obtain ⟨q, hq⟩ := hchar m
  have hkey : b' ⬝ᵥ (A' *ᵥ b') = β ⬝ᵥ (A *ᵥ β) + 8 * q := by
    rw [hquad, hVbm, hexp, hq]; ring
  have hcd : ((c : ℤ) - (d' : ℤ)) = (c : ℤ) - d := by rw [hdd]
  rw [hkey, hcd]
  constructor
  · rintro ⟨k, hk⟩; exact ⟨k - q, by linarith⟩
  · rintro ⟨k, hk⟩; exact ⟨k + q, by linarith⟩

/-- The exact finite check at a model: for every characteristic, nontrivial bit vector `b`, the
trace is `−8` if `b` has type zero and `24` otherwise. -/
def checkRepEx (d : ℕ) (Al : List (List ℤ)) (ys : List ℕ) (tr : ℤ) (isId : Bool) : Bool :=
  (allBits d).all fun b =>
    !((List.range d).all fun i => ((Al.getD i []).getD i 0 + dotL (Al.getD i []) b) % 2 == 0) ||
    (isId && b.all (· == 0)) ||
    (tr + (ys.map (fun p => if dotL (unpackB d p) b % 2 == 0 then (1 : ℤ) else -1)).sum ==
      if ((8 : ℤ) - d + dotL b (Al.map (fun row => dotL row b))) % 8 == 0 then -8 else 24)

/-- **The exact trace at a model.** -/
theorem trc_eq_of_model (M : Model) (hM : M.Valid)
    (hMx : checkRepEx M.d M.Al M.ys M.tr M.isId = true) (L : LiftedAction E8Data.G r)
    (F : FixedData L) (a : Fin r → ZMod 2) (ha : a ≠ 0)
    (hS : L.S a = M.Smat) :
    (TypeZero F a → trc L rootE8 a = -8) ∧ (¬ TypeZero F a → trc L rootE8 a = 24) := by
  obtain ⟨hSU, hRU, hURS, hHA, hAH, hAs, htr, hId, hSl, hSrows, hRl, hRrows, hAl, hArows,
    hys, hchk⟩ := hM
  set U := M.Umat
  set R := M.Rmat
  set A := M.Amat
  have hfix : L.S a * U = U := by rw [hS]; exact hSU
  have hspan : ∀ x, L.S a *ᵥ x = x → U *ᵥ (R *ᵥ x) = x := by
    intro x hx
    have h1 := congrArg (fun Mx => Mx *ᵥ x) hURS
    simp only [← mulVec_mulVec, add_mulVec, one_mulVec] at h1
    rw [← hS, hx] at h1
    have h2 : U *ᵥ (R *ᵥ ((2 : ℤ) • x)) = (2 : ℤ) • x := by
      rw [two_smul]; exact h1
    rw [mulVec_smul, mulVec_smul] at h2
    exact smul_right_injective _ (by norm_num) h2
  obtain ⟨htzI, hchar⟩ := typeZero_model_iff E8Data L F a U R A hfix hRU hspan hHA hAH hAs
  set β := betaOf L a U with hβ
  set b := List.ofFn β with hb
  have hbits : b ∈ allBits M.d := by
    have := mem_allBits b (by
      intro v hv
      obtain ⟨j, rfl⟩ := (List.mem_ofFn' _ _).1 hv
      exact betaOf_cases L a U j)
    rwa [hb, List.length_ofFn] at this
  have hc := List.all_eq_true.1 hMx b hbits
  -- the characteristic condition holds
  have hAβ : List.ofFn (A *ᵥ β) = M.Al.map (fun row => dotL row b) :=
    ofFn_ofRows_mulVec M.Al hAl hArows β
  have hrowi : ∀ i : Fin M.d, (M.Al.getD i []).length = M.d := by
    intro i
    rw [List.getD_eq_getElem _ _ (by rw [hAl]; exact i.2)]
    exact hArows _ (List.getElem_mem _)
  have hcharL : ((List.range M.d).all fun i =>
      ((M.Al.getD i []).getD i 0 + dotL (M.Al.getD i []) b) % 2 == 0) = true := by
    rw [List.all_eq_true]
    intro i hi
    rw [List.mem_range] at hi
    have h2 := hchar (Pi.single ⟨i, hi⟩ 1)
    have e1 : Pi.single (⟨i, hi⟩ : Fin M.d) 1 ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) =
        (M.Al.getD i []).getD i 0 := by
      simp [A, Model.Amat, ofRows, mulVec, dotProduct, Pi.single_apply]
    have e2 : β ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) = dotL (M.Al.getD i []) b := by
      have : β ⬝ᵥ (A *ᵥ Pi.single ⟨i, hi⟩ 1) = (A *ᵥ β) ⟨i, hi⟩ := by
        rw [dotProduct_mulVec, ← mulVec_transpose, hAs]
        simp [mulVec, dotProduct, Pi.single_apply]
      rw [this]
      simp only [A, Model.Amat, mulVec, dotProduct, ofRows, of_apply]
      exact row_dot _ (hrowi ⟨i, hi⟩) β
    rw [e1, e2] at h2
    rw [beq_iff_eq]
    omega
  have hquad : dotL b (M.Al.map (fun row => dotL row b)) = β ⬝ᵥ (A *ᵥ β) := by
    rw [← hAβ, hb, dotL_ofFn_ofFn]
    rfl
  -- nontriviality
  have hnt : (M.isId && b.all (· == 0)) = false := by
    by_contra hcon
    rw [Bool.not_eq_false, Bool.and_eq_true] at hcon
    obtain ⟨h1, h2⟩ := hcon
    have hS1 : L.S a = 1 := by rw [hS]; exact hId h1
    have hβ0 : β = 0 := by
      funext j
      have := List.all_eq_true.1 h2 (β j) (List.mem_ofFn' _ _ |>.2 ⟨j, rfl⟩)
      simpa using this
    apply ha
    apply L.faithful a hS1
    funext i
    have hx : L.S a *ᵥ Pi.single i 1 = Pi.single i 1 := by rw [hS1, one_mulVec]
    have := phase_fixedBasis E8Data L a U hfix (R *ᵥ Pi.single i 1)
    rw [hspan _ hx, phase_single, ← hβ, hβ0, dotProduct_zero, Int.cast_zero, mul_zero] at this
    exact this
  rw [show (!((List.range M.d).all fun i =>
      ((M.Al.getD i []).getD i 0 + dotL (M.Al.getD i []) b) % 2 == 0)) = false by
      rw [hcharL]; rfl, hnt] at hc
  simp only [Bool.false_or] at hc
  replace hc := beq_iff_eq.1 hc
  -- the trace as a list sum
  have htrc : trc L rootE8 a = M.tr +
      (M.ys.map (fun p => if dotL (unpackB M.d p) b % 2 == 0 then (1 : ℤ) else -1)).sum := by
    unfold trc
    rw [hS, htr]
    refine congrArg (M.tr + ·) ?_
    unfold rootE8
    rw [List.sum_toFinset _ R0P_map_nodup, List.map_map]
    have hpt : ∀ n, (M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n)) ↔
        (M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n) = true := by
      intro n
      have key : M.Sl.map (fun row => dotL row (unpack 8 n)) =
          List.ofFn (M.Smat *ᵥ vec8 (unpack 8 n)) := by
        conv_lhs => rw [← ofFn_vec8_unpack n]
        exact (ofFn_ofRows_mulVec M.Sl hSl hSrows _).symm
      rw [beq_iff_eq]
      constructor
      · intro h; rw [key, h, ofFn_vec8_unpack]
      · intro h
        have h2 : List.ofFn (M.Smat *ᵥ vec8 (unpack 8 n)) = List.ofFn (vec8 (unpack 8 n)) := by
          rw [← key, h, ofFn_vec8_unpack]
        exact List.ofFn_injective h2
    have hval : ∀ n, M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n) →
        sgnZ (phase L a (vec8 (unpack 8 n))) =
          if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then 1 else -1 := by
      intro n hn
      have hx : L.S a *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n) := by rw [hS]; exact hn
      rw [← hspan _ hx, phase_fixedBasis E8Data L a U hfix, sgnZ_two_pow_mul]
      have e : (R *ᵥ vec8 (unpack 8 n)) ⬝ᵥ β =
          dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b := by
        have key : M.Rl.map (fun row => dotL row (unpack 8 n)) =
            List.ofFn (R *ᵥ vec8 (unpack 8 n)) := by
          conv_lhs => rw [← ofFn_vec8_unpack n]
          exact (ofFn_ofRows_mulVec M.Rl hRl hRrows _).symm
        rw [key, hb, dotL_ofFn_ofFn]
        rfl
      rw [e]
      by_cases h : dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 = 0
      · rw [if_pos h, if_pos (by rw [beq_iff_eq]; exact h)]
      · rw [if_neg h, if_neg (by rw [beq_iff_eq]; exact h)]
    have hfun : (fun n => (fun x => if M.Smat *ᵥ x = x then sgnZ (phase L a x) else 0)
        (vec8 (unpack 8 n))) = fun n =>
        if (M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n) = true then
          (if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then (1 : ℤ) else -1)
        else 0 := by
      funext n
      simp only
      by_cases h : M.Smat *ᵥ vec8 (unpack 8 n) = vec8 (unpack 8 n)
      · rw [if_pos h, if_pos ((hpt n).1 h), hval n h]
      · rw [if_neg h, if_neg (fun h' => h ((hpt n).2 h'))]
    rw [show ((fun x => if M.Smat *ᵥ x = x then sgnZ (phase L a x) else 0) ∘
        fun n => vec8 (unpack 8 n)) = _ from hfun]
    rw [sum_filter_map]
    have : ((R0P.filter (fun n => M.Sl.map (fun row => dotL row (unpack 8 n)) == unpack 8 n)).map
        (fun n => if dotL (M.Rl.map (fun row => dotL row (unpack 8 n))) b % 2 == 0 then (1 : ℤ)
          else -1)) =
        M.fixedCoords.map (fun y => if dotL y b % 2 == 0 then (1 : ℤ) else -1) := by
      rw [Model.fixedCoords, List.map_map]
      rfl
    rw [this, hys, List.map_map]
    rfl
  rw [htrc, hc]
  have hiff : TypeZero F a ↔
      (((8 : ℤ) - M.d + dotL b (M.Al.map (fun row => dotL row b))) % 8 == 0) = true := by
    rw [htzI, hquad, beq_iff_eq]
    have : ((8 : ℕ) : ℤ) = 8 := rfl
    rw [this]
    omega
  refine ⟨fun hT => by rw [if_pos (hiff.1 hT)], fun hT => by rw [if_neg (fun h => hT (hiff.2 h))]⟩


/-! ### The twelve exact checks -/

lemma model_C0_pos_ex : checkRepEx model_C0_pos.d model_C0_pos.Al model_C0_pos.ys model_C0_pos.tr
    model_C0_pos.isId = true := by
  decide +kernel

lemma model_C1_pos_ex : checkRepEx model_C1_pos.d model_C1_pos.Al model_C1_pos.ys model_C1_pos.tr
    model_C1_pos.isId = true := by
  decide +kernel

lemma model_C2_pos_ex : checkRepEx model_C2_pos.d model_C2_pos.Al model_C2_pos.ys model_C2_pos.tr
    model_C2_pos.isId = true := by
  decide +kernel

lemma model_C3_pos_ex : checkRepEx model_C3_pos.d model_C3_pos.Al model_C3_pos.ys model_C3_pos.tr
    model_C3_pos.isId = true := by
  decide +kernel

lemma model_C4a_pos_ex : checkRepEx model_C4a_pos.d model_C4a_pos.Al model_C4a_pos.ys model_C4a_pos.tr
    model_C4a_pos.isId = true := by
  decide +kernel

lemma model_C4b_pos_ex : checkRepEx model_C4b_pos.d model_C4b_pos.Al model_C4b_pos.ys model_C4b_pos.tr
    model_C4b_pos.isId = true := by
  decide +kernel

lemma model_C0_neg_ex : checkRepEx model_C0_neg.d model_C0_neg.Al model_C0_neg.ys model_C0_neg.tr
    model_C0_neg.isId = true := by
  decide +kernel

lemma model_C1_neg_ex : checkRepEx model_C1_neg.d model_C1_neg.Al model_C1_neg.ys model_C1_neg.tr
    model_C1_neg.isId = true := by
  decide +kernel

lemma model_C2_neg_ex : checkRepEx model_C2_neg.d model_C2_neg.Al model_C2_neg.ys model_C2_neg.tr
    model_C2_neg.isId = true := by
  decide +kernel

lemma model_C3_neg_ex : checkRepEx model_C3_neg.d model_C3_neg.Al model_C3_neg.ys model_C3_neg.tr
    model_C3_neg.isId = true := by
  decide +kernel

lemma model_C4a_neg_ex : checkRepEx model_C4a_neg.d model_C4a_neg.Al model_C4a_neg.ys model_C4a_neg.tr
    model_C4a_neg.isId = true := by
  decide +kernel

lemma model_C4b_neg_ex : checkRepEx model_C4b_neg.d model_C4b_neg.Al model_C4b_neg.ys model_C4b_neg.tr
    model_C4b_neg.isId = true := by
  decide +kernel

/-- The exact model values applied after transporting the action along `E`. -/
lemma trc_eq_via (L : LiftedAction E8Data.G r) (F : FixedData L) (a : Fin r → ZMod 2)
    (ha : a ≠ 0) (E : IntEquiv E8Data.G E8Data.G) (M : Model) (hM : M.Valid)
    (hMx : checkRepEx M.d M.Al M.ys M.tr M.isId = true) (hS : conjS E (L.S a) = M.Smat) :
    (TypeZero F a → trc L rootE8 a = -8) ∧ (¬ TypeZero F a → trc L rootE8 a = 24) := by
  rw [← trc_transport E L rootE8 rootE8 (rootE8_transport E) a]
  have h := trc_eq_of_model M hM hMx (transAction E L) (transFixed E F) a ha hS
  rw [transFixed_typeZero_iff E F a] at h
  exact h

/-- **The exact weight-one trace on `E8`.** For `a ≠ 0`: `trc(a) = −8` if `a` has type zero,
and `trc(a) = 24` otherwise. -/
theorem trc_eq_E8 (L : LiftedAction E8Data.G r) (F : FixedData L) (a : Fin r → ZMod 2)
    (ha : a ≠ 0) :
    (TypeZero F a → trc L rootE8 a = -8) ∧ (¬ TypeZero F a → trc L rootE8 a = 24) := by
  obtain ⟨C, hC, hconj⟩ := classify_invol (L.S a) (isInvol_of_action L a)
  simp only [finals, List.mem_cons, List.not_mem_nil, or_false] at hC
  rcases hconj with ⟨E, hE⟩ | ⟨E, hE⟩ <;>
  rcases hC with rfl | rfl | rfl | rfl | rfl | rfl
  · exact trc_eq_via L F a ha E _ model_C0_pos_valid model_C0_pos_ex
      (hE.trans model_C0_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C1_pos_valid model_C1_pos_ex
      (hE.trans model_C1_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C2_pos_valid model_C2_pos_ex
      (hE.trans model_C2_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C3_pos_valid model_C3_pos_ex
      (hE.trans model_C3_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C4a_pos_valid model_C4a_pos_ex
      (hE.trans model_C4a_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C4b_pos_valid model_C4b_pos_ex
      (hE.trans model_C4b_pos_S.symm)
  · exact trc_eq_via L F a ha E _ model_C0_neg_valid model_C0_neg_ex
      (hE.trans model_C0_neg_S.symm)
  · exact trc_eq_via L F a ha E _ model_C1_neg_valid model_C1_neg_ex
      (hE.trans model_C1_neg_S.symm)
  · exact trc_eq_via L F a ha E _ model_C2_neg_valid model_C2_neg_ex
      (hE.trans model_C2_neg_S.symm)
  · exact trc_eq_via L F a ha E _ model_C3_neg_valid model_C3_neg_ex
      (hE.trans model_C3_neg_S.symm)
  · exact trc_eq_via L F a ha E _ model_C4a_neg_valid model_C4a_neg_ex
      (hE.trans model_C4a_neg_S.symm)
  · exact trc_eq_via L F a ha E _ model_C4b_neg_valid model_C4b_neg_ex
      (hE.trans model_C4b_neg_S.symm)

end R16
end B905.LatticeL
