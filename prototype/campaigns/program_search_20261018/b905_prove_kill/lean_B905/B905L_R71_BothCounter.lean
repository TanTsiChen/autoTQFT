import B905L_R71_BothData
import B905L_R71_Assembly


/-!
# Round 71, front A: both odd classes can span two dimensions

R70's δ = 2 assembly `L_of_defect_le_two_of_not_both_span` assumes that the two odd classes of the
stable Lagrangian do **not** both span two dimensions. This file shows that this can fail.

Take the explicit type-zero action `LB` of `F₂⁵` on `E₈` (`B905L_R71_BothData`). Its characters on
the frame pieces `{r₀,r₁}`, `{r₂,r₃}`, `{r₄,r₅}`, `{r₆,r₇}` are `l_a`, `l_b`, `l_c` and
`l_a + l_b + l_c`. We take the stable Lagrangian `A₁⁸`. Then:
* `c = 8`, `k = 2`, `δ = 2`, `|S(A)| ≥ 8` (`r = 5`, `8 r = 5 c`);
* the odd vectors of `A₁⁸` lie in two classes, those of `r₀` and `r₄`;
* **both** classes span two dimensions (`LB_class0_spansTwo`, `LB_class1_spansTwo`).

So the statement "at δ = 2 the two odd classes do not both span 2" is false
(`notBothSpan_false`). The four characters of the two classes span only three dimensions,
consistent with `R71.OddSpanLeThree` (`LB_oddSpanLeThree`, see `B905L_R71_Assembly`).
-/

open Matrix

namespace B905.LatticeL
namespace R71B

open K11 R13 R33 R39 R58 R63 R64

/-! ### Fixed-lattice data for `LB` -/

lemma SB_sub_one_mulVec (a : Fin 5 → ZMod 2) (x : Fin 8 → ℤ) (hx : (SB a - 1) *ᵥ x = 0) :
    UU a *ᵥ (LLm a *ᵥ x) = x := by
  have h := congrArg (fun M => M *ᵥ x) (K_ident a)
  simp only [Matrix.smul_mulVec, ← Matrix.mulVec_mulVec, hx, Matrix.mulVec_zero] at h
  rw [Matrix.sub_mulVec, Matrix.one_mulVec] at h
  have h2 : x - (UU a * LLm a) *ᵥ x = 0 := by
    funext i
    have := congrFun h i
    simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at this ⊢
    omega
  rw [← Matrix.mulVec_mulVec] at h2
  exact (sub_eq_zero.1 h2).symm

/-- **Fixed-lattice data** for `LB`. -/
def FB : FixedData LB where
  d := dd
  U := UU
  U_fixed := UU_fixed
  U_spans := fun a x hx => ⟨LLm a *ᵥ x, SB_sub_one_mulVec a x hx⟩
  U_indep := fun a y z h => by
    have h' := congrArg (fun v => LLm a *ᵥ v) h
    simp only [Matrix.mulVec_mulVec, LLm_UU, Matrix.one_mulVec] at h'
    exact h'
  b := bb
  b_spec := bb_spec

/-! ### Type zero of every nonzero element -/

lemma sum_cols (a : Fin 5 → ZMod 2) (y : Fin (dd a) → ℤ) :
    UU a *ᵥ y = ∑ j, y j • (fun i => UU a i j) := by
  funext i
  simp [Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]

theorem LB_typeZero (F : FixedData LB) (a : Fin 5 → ZMod 2) (ha : a ≠ 0) : TypeZero F a := by
  refine typeZero_of_spanning_shift E8Data LB F a (wTab a) (NTab a) (NTab_ne a) (wTab_fixed a)
    (fun j i => UU a i j) (fun j => ⟨?_, wTab_cong a j⟩) ?_ ?_
  · have h := congrArg (fun M => M *ᵥ (Pi.single j 1 : Fin (dd a) → ℤ)) (UU_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    have e : UU a *ᵥ (Pi.single j 1 : Fin (dd a) → ℤ) = fun i => UU a i j := by
      funext i; simp [Matrix.mulVec, dotProduct, Pi.single_apply]
    rw [← Matrix.mulVec_mulVec, e] at h
    exact sub_eq_zero.1 h
  · intro x hx
    refine ⟨LLm a *ᵥ x, ?_⟩
    rw [← sum_cols]
    refine (SB_sub_one_mulVec a x ?_).symm
    rw [Matrix.sub_mulVec, Matrix.one_mulVec]
    exact sub_eq_zero.2 hx
  · intro e he
    have htr := SB_trace a
    have hS : (LB.S a).trace = (SB a).trace := rfl
    rw [hS, htr] at he
    have he' : e = (dd a : ℤ) := by push_cast at he; omega
    rw [he']
    exact wTab_div a ha

/-! ### The Lagrangian pre-lattice `P = A₁⁸` -/

/-- The reductions `G r_i mod 2` of the frame roots. -/
def frRed (i : Fin 8) : Fin 8 → ZMod 2 := redHom E8Data (frameE8 i)

lemma frRed_eq (i : Fin 8) : frRed i = frRedE i := rfl

/-- `U = span{G r_i mod 2}`, so that `preLat U = A₁⁸ + 2E₈ = A₁⁸`. -/
noncomputable def Ufr : Submodule (ZMod 2) (Fin 8 → ZMod 2) :=
  Submodule.span (ZMod 2) (Set.range frRed)

lemma frRed_mem (i : Fin 8) : frRed i ∈ Ufr := Submodule.subset_span ⟨i, rfl⟩

lemma Ufr_le_orth : Ufr ≤ (bform E8Data).orthogonal Ufr := by
  rw [Ufr, Submodule.span_le]
  rintro _ ⟨i, rfl⟩
  rw [SetLike.mem_coe, LinearMap.BilinForm.mem_orthogonal_iff]
  intro n hn
  induction hn using Submodule.span_induction with
  | mem x hx =>
    obtain ⟨j, rfl⟩ := hx
    show bform E8Data (frRed j) (frRed i) = 0
    rw [frRed, frRed, ← cast_dot_eq_bform]
    exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (frame_pair_even j i)
  | zero => show bform E8Data 0 (frRed i) = 0; simp
  | add x y _ _ hx hy =>
    show bform E8Data (x + y) (frRed i) = 0
    rw [map_add, LinearMap.add_apply, show bform E8Data x (frRed i) = 0 from hx,
      show bform E8Data y (frRed i) = 0 from hy, add_zero]
  | smul s x _ hx =>
    show bform E8Data (s • x) (frRed i) = 0
    rw [map_smul, LinearMap.smul_apply, show bform E8Data x (frRed i) = 0 from hx, smul_zero]

lemma four_le_finrank_Ufr : 4 ≤ Module.finrank (ZMod 2) Ufr := by
  let v : Fin 4 → Fin 8 → ZMod 2 := ![frRed 0, frRed 1, frRed 2, frRed 4]
  have hli : LinearIndependent (ZMod 2) v := by
    rw [Fintype.linearIndependent_iff]
    intro g hg
    have h := frRed_indep g (by
      rw [Fin.sum_univ_four] at hg
      simpa [v, frRed_eq] using hg)
    intro i
    rw [h]; rfl
  have h1 := finrank_span_eq_card hli
  rw [Fintype.card_fin] at h1
  have hle : Submodule.span (ZMod 2) (Set.range v) ≤ Ufr := by
    rw [Submodule.span_le]
    rintro _ ⟨i, rfl⟩
    fin_cases i <;> exact frRed_mem _
  have := Submodule.finrank_mono hle
  omega

theorem Ufr_lagrangian : (bform E8Data).orthogonal Ufr = Ufr := by
  have hsum := finrank_add_finrank_orth E8Data Ufr
  have hle := Ufr_le_orth
  have hmono := Submodule.finrank_mono hle
  have h4 := four_le_finrank_Ufr
  exact (Submodule.eq_of_le_of_finrank_eq hle (by omega)).symm

/-! ### Half-projector stability of `P` -/

lemma redHom_e_add_S_mem (a : Fin 5 → ZMod 2) (j : Fin 8) :
    redHom E8Data (Pi.single j 1 + SB a *ᵥ Pi.single j 1) ∈ Ufr := by
  have h : redHom E8Data (Pi.single j 1 + SB a *ᵥ Pi.single j 1) =
      ∑ i, stabCoef a j i • frRed i := by
    rw [show (∑ i, stabCoef a j i • frRed i) = ∑ i, stabCoef a j i • frRedE i from rfl,
      ← stab_basis a j]
    rfl
  rw [h]
  exact Submodule.sum_mem _ (fun i _ => Submodule.smul_mem _ _ (frRed_mem i))

lemma redHom_add_S_mem (a : Fin 5 → ZMod 2) (w : Fin 8 → ℤ) :
    redHom E8Data (w + SB a *ᵥ w) ∈ Ufr := by
  have hw : w = ∑ j, w j • (Pi.single j 1 : Fin 8 → ℤ) := by
    funext i; simp [Finset.sum_apply, Pi.single_apply]
  have e : w + SB a *ᵥ w = ∑ j, w j • (Pi.single j 1 + SB a *ᵥ Pi.single j 1) := by
    conv_lhs => rw [hw]
    rw [Matrix.mulVec_sum]
    simp only [Matrix.mulVec_smul, smul_add, Finset.sum_add_distrib]
  rw [e, map_sum]
  refine Submodule.sum_mem _ (fun j _ => ?_)
  rw [redHom_zsmul]
  exact Submodule.smul_mem _ _ (redHom_e_add_S_mem a j)

theorem Ufr_stable (a : Fin 5 → ZMod 2) (v : Fin 8 → ℤ) (hv : redHom E8Data v ∈ Ufr) :
    ∃ p, redHom E8Data p ∈ Ufr ∧ v + LB.S a *ᵥ v = (2 : ℤ) • p := by
  obtain ⟨g, hg⟩ := (Submodule.mem_span_range_iff_exists_fun (ZMod 2)).1 hv
  set v0 : Fin 8 → ℤ := ∑ i, ((g i).val : ℤ) • frameE8 i with hv0
  have hred0 : redHom E8Data v0 = ∑ i, g i • frRed i := by
    rw [hv0, map_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [redHom_zsmul, frRed]
    congr 1
    simp
  have hdiff : redHom E8Data (v - v0) = 0 := by rw [map_sub, hred0, hg, sub_self]
  obtain ⟨w, hw⟩ := eq_two_smul_of_redHom_zero E8Data _ hdiff
  set p0 : Fin 8 → ℤ := ∑ i, ((g i).val : ℤ) • pf a i with hp0
  have hp0e : v0 + SB a *ᵥ v0 = (2 : ℤ) • p0 := by
    rw [hv0, hp0, Matrix.mulVec_sum, ← Finset.sum_add_distrib, Finset.smul_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Matrix.mulVec_smul, ← smul_add, frame_half a i, smul_comm]
  have hpf : ∀ i, redHom E8Data (pf a i) ∈ Ufr := by
    intro i
    unfold pf
    split_ifs
    · exact frRed_mem i
    · rw [map_zero]; exact Ufr.zero_mem
  refine ⟨p0 + (w + SB a *ᵥ w), ?_, ?_⟩
  · rw [map_add]
    refine Ufr.add_mem ?_ (redHom_add_S_mem a w)
    rw [hp0, map_sum]
    exact Submodule.sum_mem _ (fun i _ => by rw [redHom_zsmul]; exact Ufr.smul_mem _ (hpf i))
  · have hv' : v = v0 + (2 : ℤ) • w := by rw [← hw]; abel
    show v + SB a *ᵥ v = _
    rw [hv', Matrix.mulVec_add, Matrix.mulVec_smul, smul_add, ← hp0e]
    abel

/-! ### Two odd classes, eight image elements -/

lemma redHom_v0 (g : Fin 8 → ZMod 2) : redHom E8Data (v0 g) = ∑ i, g i • frRed i := by
  rw [v0, map_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [redHom_zsmul, frRed]
  congr 1
  simp

lemma norm_add_two_smul (v w : Fin 8 → ℤ) :
    (v + (2 : ℤ) • w) ⬝ᵥ (E8Data.G *ᵥ (v + (2 : ℤ) • w)) =
      v ⬝ᵥ (E8Data.G *ᵥ v) + 4 * (v ⬝ᵥ (E8Data.G *ᵥ w) + w ⬝ᵥ (E8Data.G *ᵥ w)) := by
  have hc := R33.dot_G_comm E8Data w v
  simp only [Matrix.mulVec_add, Matrix.mulVec_smul, add_dotProduct, dotProduct_add,
    smul_dotProduct, dotProduct_smul, smul_eq_mul]
  rw [hc]
  ring

/-- The odd vectors of `A₁⁸` lie in the two classes of `r₀` and `r₄` modulo `M`. -/
theorem two_classes (x : Fin 8 → ℤ) (hx : redHom E8Data x ∈ Ufr)
    (h4 : ¬ (4 : ℤ) ∣ x ⬝ᵥ (E8Data.G *ᵥ x)) :
    ∃ i : Fin 2, redHom E8Data (x + ![frameE8 0, frameE8 4] i) ∈ R39.toralSub LB := by
  obtain ⟨g, hg⟩ := (Submodule.mem_span_range_iff_exists_fun (ZMod 2)).1 hx
  have hdiff : redHom E8Data (x - v0 g) = 0 := by rw [map_sub, redHom_v0, hg, sub_self]
  obtain ⟨w, hw⟩ := eq_two_smul_of_redHom_zero E8Data _ hdiff
  have hxv : x = v0 g + (2 : ℤ) • w := by rw [← hw]; abel
  have h4' : ¬ (4 : ℤ) ∣ v0 g ⬝ᵥ (E8Data.G *ᵥ v0 g) := by
    intro h
    apply h4
    rw [hxv, norm_add_two_smul]
    exact dvd_add h (dvd_mul_right _ _)
  have hred : ∀ y : Fin 8 → ℤ, redHom E8Data (x + y) = redHom E8Data (v0 g + y) := by
    intro y
    rw [hxv, show v0 g + (2 : ℤ) • w + y = (v0 g + y) + (2 : ℤ) • w by abel, map_add,
      redHom_two_smul, add_zero]
  rcases cls_cover g h4' with ⟨k, hk1, hk2⟩ | ⟨k, hk1, hk2⟩
  · refine ⟨0, ?_⟩
    rw [R39.mem_toralSub]
    exact ⟨k, hk1, by rw [hred]; exact hk2⟩
  · refine ⟨1, ?_⟩
    rw [R39.mem_toralSub]
    exact ⟨k, hk1, by rw [hred]; exact hk2⟩

theorem eight_le_card_image : 8 ≤ Nat.card (Set.range LB.S) := by
  haveI : Finite (Set.range LB.S) := (Set.finite_range _).to_subtype
  let f : Fin 8 → Set.range LB.S := fun i => ⟨SB (emb8 i), emb8 i, rfl⟩
  have hf : Function.Injective f := by
    intro i i' h
    exact SB_emb8_injective (congrArg Subtype.val h)
  have := Nat.card_le_card_of_injective f hf
  simpa using this

/-- The toral kernel has `4 = 2²` elements (`k = 2`, so `δ = c/2 − k = 2`). -/
theorem LB_kernel_card : Nat.card {a // LB.S a = 1} = 2 ^ 2 := by
  change Nat.card {a // SB a = 1} = 2 ^ 2
  rw [Nat.card_eq_fintype_card, Fintype.card_subtype]
  decide +kernel

/-! ### Both classes span two dimensions -/

lemma frame_classVec_mem (i : Fin 8) : redHom E8Data (frameE8 i) ∈ Ufr := frRed_mem i

lemma frame_odd (i : Fin 8) : ¬ (4 : ℤ) ∣ frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 i) := by
  rw [frame_norm i]; decide

lemma toral_of_cls {v : Fin 8 → ℤ}
    (h : ∃ k, SB k = 1 ∧ toralVecE k = fun m => (((E8Data.G *ᵥ v) m : ℤ) : ZMod 2)) :
    redHom E8Data v ∈ R39.toralSub LB := by
  obtain ⟨k, hk1, hk2⟩ := h
  rw [R39.mem_toralSub]
  exact ⟨k, hk1, hk2⟩

lemma self_cls (i : Fin 8) : redHom E8Data (frameE8 i + frameE8 i) ∈ R39.toralSub LB := by
  rw [← two_smul ℤ, redHom_two_smul]
  exact (R39.toralSub LB).zero_mem

lemma classVec_frame (i j : Fin 8)
    (hij : redHom E8Data (frameE8 i + frameE8 j) ∈ R39.toralSub LB) :
    R70.ClassVec E8Data LB Ufr (frameE8 j) (frameE8 i) :=
  ⟨frame_classVec_mem i, frame_odd i, fun g => frame_eigen g i, hij⟩

/-- **The class of `r₀` spans two dimensions**: `r₀` and `r₂` lie in it, `b = e₃` fixes `r₀` and
negates `r₂`, and `a = e₂` negates `r₀`. -/
theorem LB_class0_spansTwo : R70.ClassSpansTwo E8Data LB Ufr (frameE8 0) :=
  ⟨frameE8 0, frameE8 2, ![0, 0, 0, 1, 0], ![0, 0, 1, 0, 0],
    classVec_frame 0 0 (self_cls 0), classVec_frame 2 0 (toral_of_cls cls_r2),
    b_r0, b_r2, a_r0⟩

/-- **The class of `r₄` spans two dimensions**: `r₄` and `r₆` lie in it, `a = e₂` fixes `r₄` and
negates `r₆`, and `c = e₄` negates `r₄`. -/
theorem LB_class1_spansTwo : R70.ClassSpansTwo E8Data LB Ufr (frameE8 4) :=
  ⟨frameE8 4, frameE8 6, ![0, 0, 1, 0, 0], ![0, 0, 0, 0, 1],
    classVec_frame 4 4 (self_cls 4), classVec_frame 6 4 (toral_of_cls cls_r6),
    a_r4, a_r6, c_r4⟩

/-- `S(a)` depends only on `a₂, a₃, a₄`. -/
lemma SB_dep : ∀ a : Fin 5 → ZMod 2, a 2 = 0 → a 3 = 0 → a 4 = 0 → SB a = 1 := by
  decide +kernel

/-- **The odd characters of `LB` span three dimensions** (`g = e₂, e₃, e₄`). -/
theorem LB_oddSpanLeThree : R71.OddSpanLeThree E8Data LB Ufr := by
  refine ⟨![Pi.single 2 1, Pi.single 3 1, Pi.single 4 1], ?_⟩
  intro x _ _ _ a ha
  have h2 := ha 0
  have h3 := ha 1
  have h4 := ha 2
  simp only [Matrix.cons_val_zero, Matrix.cons_val_one, Matrix.cons_val_two,
    Matrix.head_cons, Matrix.tail_cons, single_dotProduct, one_mul] at h2 h3 h4
  show SB a *ᵥ x = x
  rw [SB_dep a h2 h3 h4, Matrix.one_mulVec]

/-! ### The refutation -/

/-- **R70's δ = 2 class hypothesis, as a general statement**: in every type-zero action of
deficiency two, for every stable Lagrangian whose odd vectors lie in two classes `y 0`, `y 1`,
the two classes do not both span two dimensions. -/
def NotBothSpan : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    (∀ a, a ≠ 0 → TypeZero F a) → ∀ k : ℕ, Nat.card {a // L.S a = 1} = 2 ^ k →
    c / 2 - k = 2 →
    ∀ (U : Submodule (ZMod 2) (Fin c → ZMod 2)) (y : Fin 2 → Fin c → ℤ),
    (bform Γ).orthogonal U = U →
    (∀ a v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) →
    (∀ x, redHom Γ x ∈ U → ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) →
      ∃ i, redHom Γ (x + y i) ∈ R39.toralSub L) →
    ¬ (R70.ClassSpansTwo Γ L U (y 0) ∧ R70.ClassSpansTwo Γ L U (y 1))

/-- **Both odd classes can span two dimensions at δ = 2.** The type-zero action `LB` of `F₂⁵`
on `E₈` (deficiency 2, stable Lagrangian `A₁⁸`, two odd classes) has both classes spanning two
dimensions. So R70's hypothesis "not both span 2" cannot be proved in general. -/
theorem notBothSpan_false : ¬ NotBothSpan := by
  intro h
  exact h 8 5 E8Data LB FB (LB_typeZero FB) 2 LB_kernel_card rfl Ufr ![frameE8 0, frameE8 4]
    Ufr_lagrangian Ufr_stable two_classes ⟨LB_class0_spansTwo, LB_class1_spansTwo⟩

/-- **Summary of the example.** Every nonzero element of `LB` has type zero; `|K| = 4`
(`δ = 2`); `A₁⁸` is a stable Lagrangian with odd classes `r₀`, `r₄`; both classes span two
dimensions; the odd characters span three dimensions; `|S(A)| ≥ 8`. -/
theorem both_span_example :
    (∀ F : FixedData LB, ∀ a, a ≠ 0 → TypeZero F a) ∧
    Nat.card {a // LB.S a = 1} = 2 ^ 2 ∧
    (bform E8Data).orthogonal Ufr = Ufr ∧
    (∀ a v, redHom E8Data v ∈ Ufr → ∃ p, redHom E8Data p ∈ Ufr ∧ v + LB.S a *ᵥ v = (2 : ℤ) • p) ∧
    (∀ x, redHom E8Data x ∈ Ufr → ¬ (4 : ℤ) ∣ x ⬝ᵥ (E8Data.G *ᵥ x) →
      ∃ i : Fin 2, redHom E8Data (x + ![frameE8 0, frameE8 4] i) ∈ R39.toralSub LB) ∧
    R70.ClassSpansTwo E8Data LB Ufr (frameE8 0) ∧ R70.ClassSpansTwo E8Data LB Ufr (frameE8 4) ∧
    R71.OddSpanLeThree E8Data LB Ufr ∧
    8 ≤ Nat.card (Set.range LB.S) :=
  ⟨LB_typeZero, LB_kernel_card, Ufr_lagrangian, Ufr_stable, two_classes, LB_class0_spansTwo,
    LB_class1_spansTwo, LB_oddSpanLeThree, eight_le_card_image⟩

end R71B
end B905.LatticeL
