import B905L_R67_PairData


/-!
# Round 67 (part 1): the general same-class pair lemma is false

R66 conjectured (from Python tests on four rank-24 realisations): *for a half-projector-stable
Lagrangian pre-lattice `P = preLat U`, if `a, b ∈ A` have restrictions to the same odd class group
that are distinct and nonzero, then `a`, `b`, `a + b` cannot all have type zero*; hence each odd
class group would contribute at most one image dimension.

`PairLemmaStatement` formalises the conjecture in its simplest instance: two odd vectors
`x, x' ∈ P` (norms `≢ 0 mod 4`, eigenvectors of every `S_g`) in the same class modulo
`M = {v : G v mod 2 ∈ τ(K)}`, and elements `a`, `b` with sign patterns `(−,+)` and `(+,−)` on
`(x, x')`. Even with **every** nonzero element of type zero, this is refuted
(`pairLemmaStatement_false`) by the explicit action `L4` of `F₂⁴` on `E₈` from
`B905L_R67_PairData`, with `U = Ufr` the reduction of an orthogonal frame `A₁⁸`.

In the example `c = 8`, `|K| = 4` (deficiency `δ = 2`), `P ⊇ M` (so (G1) and (G2) hold with
`Y = U/T`), and the class group of `x = r₀`, `x' = r₂` carries two independent characters:
`class span ≤ 1` fails already at `δ = 2`.
-/

open Matrix

namespace B905.LatticeL
namespace R67

open K11 R13 R33 R39 R58 R63 R64

/-! ### The statement -/

/-- **The same-class pair lemma (R66 conjecture), simplest instance.** -/
def PairLemmaStatement : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    8 ∣ c → (∀ a, a ≠ 0 → TypeZero F a) →
    ∀ U : Submodule (ZMod 2) (Fin c → ZMod 2), (bform Γ).orthogonal U = U →
    (∀ a v, redHom Γ v ∈ U → ∃ p, redHom Γ p ∈ U ∧ v + L.S a *ᵥ v = (2 : ℤ) • p) →
    ∀ x x' : Fin c → ℤ, redHom Γ x ∈ U → redHom Γ x' ∈ U →
      ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) → ¬ (4 : ℤ) ∣ x' ⬝ᵥ (Γ.G *ᵥ x') →
      (∀ g, L.S g *ᵥ x = x ∨ L.S g *ᵥ x = -x) → (∀ g, L.S g *ᵥ x' = x' ∨ L.S g *ᵥ x' = -x') →
      redHom Γ (x + x') ∈ R39.toralSub L →
      ∀ a b, L.S a *ᵥ x = -x → L.S a *ᵥ x' = x' → L.S b *ᵥ x = x → L.S b *ᵥ x' = -x' → False

/-! ### Fixed-lattice data for `L4` -/

lemma S4_sub_one_mulVec (a : Fin 4 → ZMod 2) (x : Fin 8 → ℤ) (hx : (S4 a - 1) *ᵥ x = 0) :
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

/-- **Fixed-lattice data** for `L4`. -/
def F4 : FixedData L4 where
  d := dd
  U := UU
  U_fixed := UU_fixed
  U_spans := fun a x hx => ⟨LLm a *ᵥ x, S4_sub_one_mulVec a x hx⟩
  U_indep := fun a y z h => by
    have h' := congrArg (fun v => LLm a *ᵥ v) h
    simp only [Matrix.mulVec_mulVec, LLm_UU, Matrix.one_mulVec] at h'
    exact h'
  b := bb
  b_spec := bb_spec

/-! ### Type zero of every nonzero element -/

lemma sum_cols (a : Fin 4 → ZMod 2) (y : Fin (dd a) → ℤ) :
    UU a *ᵥ y = ∑ j, y j • (fun i => UU a i j) := by
  funext i
  simp [Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]

theorem L4_typeZero (F : FixedData L4) (a : Fin 4 → ZMod 2) (ha : a ≠ 0) : TypeZero F a := by
  refine typeZero_of_spanning_shift E8Data L4 F a (wTab a) (NTab a) (NTab_ne a) (wTab_fixed a)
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
    refine (S4_sub_one_mulVec a x ?_).symm
    rw [Matrix.sub_mulVec, Matrix.one_mulVec]
    exact sub_eq_zero.2 hx
  · intro e he
    have htr := S4_trace a
    have hS : (L4.S a).trace = (S4 a).trace := rfl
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

lemma redHom_e_add_S_mem (a : Fin 4 → ZMod 2) (j : Fin 8) :
    redHom E8Data (Pi.single j 1 + S4 a *ᵥ Pi.single j 1) ∈ Ufr := by
  have h : redHom E8Data (Pi.single j 1 + S4 a *ᵥ Pi.single j 1) =
      ∑ i, stabCoef a j i • frRed i := by
    rw [show (∑ i, stabCoef a j i • frRed i) = ∑ i, stabCoef a j i • frRedE i from rfl,
      ← stab_basis a j]
    rfl
  rw [h]
  exact Submodule.sum_mem _ (fun i _ => Submodule.smul_mem _ _ (frRed_mem i))

lemma redHom_add_S_mem (a : Fin 4 → ZMod 2) (w : Fin 8 → ℤ) :
    redHom E8Data (w + S4 a *ᵥ w) ∈ Ufr := by
  have hw : w = ∑ j, w j • (Pi.single j 1 : Fin 8 → ℤ) := by
    funext i; simp [Finset.sum_apply, Pi.single_apply]
  have e : w + S4 a *ᵥ w = ∑ j, w j • (Pi.single j 1 + S4 a *ᵥ Pi.single j 1) := by
    conv_lhs => rw [hw]
    rw [Matrix.mulVec_sum]
    simp only [Matrix.mulVec_smul, smul_add, Finset.sum_add_distrib]
  rw [e, map_sum]
  refine Submodule.sum_mem _ (fun j _ => ?_)
  rw [redHom_zsmul]
  exact Submodule.smul_mem _ _ (redHom_e_add_S_mem a j)

theorem Ufr_stable (a : Fin 4 → ZMod 2) (v : Fin 8 → ℤ) (hv : redHom E8Data v ∈ Ufr) :
    ∃ p, redHom E8Data p ∈ Ufr ∧ v + L4.S a *ᵥ v = (2 : ℤ) • p := by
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
  have hp0e : v0 + S4 a *ᵥ v0 = (2 : ℤ) • p0 := by
    rw [hv0, hp0, Matrix.mulVec_sum, ← Finset.sum_add_distrib, Finset.smul_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [Matrix.mulVec_smul, ← smul_add, frame_half a i, smul_comm]
  have hpf : ∀ i, redHom E8Data (pf a i) ∈ Ufr := by
    intro i
    unfold pf
    split_ifs
    · exact frRed_mem i
    · rw [map_zero]; exact Ufr.zero_mem
  refine ⟨p0 + (w + S4 a *ᵥ w), ?_, ?_⟩
  · rw [map_add]
    refine Ufr.add_mem ?_ (redHom_add_S_mem a w)
    rw [hp0, map_sum]
    exact Submodule.sum_mem _ (fun i _ => by rw [redHom_zsmul]; exact Ufr.smul_mem _ (hpf i))
  · have hv' : v = v0 + (2 : ℤ) • w := by rw [← hw]; abel
    show v + S4 a *ᵥ v = _
    rw [hv', Matrix.mulVec_add, Matrix.mulVec_smul, smul_add, ← hp0e]
    abel

/-! ### The refutation -/

theorem frame_odd (i : Fin 8) : ¬ (4 : ℤ) ∣ frameE8 i ⬝ᵥ (E8Data.G *ᵥ frameE8 i) := by
  rw [frame_norm_two]; decide

theorem x_add_x'_mem_M : redHom E8Data (frameE8 0 + frameE8 2) ∈ R39.toralSub L4 := by
  rw [R39.mem_toralSub]
  exact ⟨![0, 1, 0, 0], toral_x_x'.1, toral_x_x'.2⟩

/-- **The R66 same-class pair lemma is false.** In the explicit type-zero action `L4` of `F₂⁴` on
`E₈`, with the stable Lagrangian pre-lattice `A₁⁸`, the odd frame roots `x = r₀`, `x' = r₂` are
congruent modulo `M`, `a = (0,0,1,0)` negates `x` and fixes `x'`, and `b = (0,0,0,1)` fixes `x` and
negates `x'`, but every nonzero element (in particular `a`, `b`, `a + b`) has type zero. -/
theorem pairLemmaStatement_false : ¬ PairLemmaStatement := by
  intro h
  obtain ⟨h1, h2, h3, h4⟩ := signs_ab
  exact h 8 4 E8Data L4 F4 ⟨1, rfl⟩ (L4_typeZero F4) Ufr Ufr_lagrangian Ufr_stable
    (frameE8 0) (frameE8 2) (frRed_mem 0) (frRed_mem 2) (frame_odd 0) (frame_odd 2)
    (fun g => frame_eigen g 0) (fun g => frame_eigen g 2) x_add_x'_mem_M
    ![0, 0, 1, 0] ![0, 0, 0, 1] h1 h2 h3 h4

/-- **Explicit summary of the counterexample.** All nonzero elements of `L4` have type zero (for
every choice of fixed-lattice data); `U = Ufr` is Lagrangian and `preLat U` is half-projector
stable; the toral kernel has `4` elements (`k₁`, `k₂`, `k₁ + k₂`, `0`), so `c = 8`, `δ = 2`; the
odd roots `r₀`, `r₂` are congruent modulo `M`, and the four sign patterns of `(r₀, r₂)` are all
realised (`0`, `a`, `b`, `a + b`). -/
theorem pair_counterexample :
    (∀ F : FixedData L4, ∀ a, a ≠ 0 → TypeZero F a) ∧
    (bform E8Data).orthogonal Ufr = Ufr ∧
    (∀ a v, redHom E8Data v ∈ Ufr → ∃ p, redHom E8Data p ∈ Ufr ∧ v + L4.S a *ᵥ v = (2 : ℤ) • p) ∧
    redHom E8Data (frameE8 0 + frameE8 2) ∈ R39.toralSub L4 ∧
    frameE8 0 ⬝ᵥ (E8Data.G *ᵥ frameE8 0) = 2 ∧ frameE8 2 ⬝ᵥ (E8Data.G *ᵥ frameE8 2) = 2 ∧
    L4.S ![0, 0, 1, 0] *ᵥ frameE8 0 = - frameE8 0 ∧ L4.S ![0, 0, 1, 0] *ᵥ frameE8 2 = frameE8 2 ∧
    L4.S ![0, 0, 0, 1] *ᵥ frameE8 0 = frameE8 0 ∧ L4.S ![0, 0, 0, 1] *ᵥ frameE8 2 = - frameE8 2 :=
  ⟨L4_typeZero, Ufr_lagrangian, Ufr_stable, x_add_x'_mem_M, frame_norm_two 0, frame_norm_two 2,
    signs_ab.1, signs_ab.2.1, signs_ab.2.2.1, signs_ab.2.2.2⟩

end R67
end B905.LatticeL
