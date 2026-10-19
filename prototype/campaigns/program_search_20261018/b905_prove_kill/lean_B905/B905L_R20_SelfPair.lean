import B905L_R20_Twisted
import B905L_R16_TraceExact
import B905L_R19_Cor

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 20 (part 2): the self-pairing bound on `E8`, except for one case

For a lifted action on a rank-8 Gram matrix (`≅ E8`), call a subspace `W ≤ F₂^r` an
**anomaly radical** if translating by elements of `W` never changes type zero
(`IsAnomalyRadical`). The self-pairing bound `r + dim W ≤ 10` (`SelfPairBound`) is what
`BlockPresL 2` needs (part 3).

Using the exact traces `trc ∈ {−8, 24}` (Round 16) and the twisted averages (part 1):

* `rank_le_eight_of_radical`: `W ≠ 0 ⇒ r ≤ 8` (integrality of a twisted average);
* `rank_le_five_of_radical`: `dim W ≥ 4 ⇒ r ≤ 5` (positivity of the twisted averages over
  the annihilator of `W`, and divisibility of `W`-periodic sums by `|W|`);
* `selfPair_or_exceptional`: `r + dim W ≤ 10`, or `(r, dim W) = (8, 3)`.
-/

open Matrix

namespace B905.LatticeL
namespace R20

open K11 R13 R16

/-- `W` is an **anomaly radical** of the lifted action: translating by `w ∈ W` does not change
type zero. -/
def IsAnomalyRadical {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) : Prop :=
  ∀ w ∈ W, ∀ x, TypeZero F (x + w) ↔ TypeZero F x

/-- **The self-pairing bound** on rank-8 Gram data: `r + dim W ≤ 10` for every anomaly
radical `W`. -/
def SelfPairBound : Prop :=
  ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)), IsAnomalyRadical F W →
      r + Module.finrank (ZMod 2) W ≤ 10

variable {r : ℕ}

/-! ### Character sums on `F₂^r` -/

lemma zmod2_one_of_ne {u : ZMod 2} (h : u ≠ 0) : u = 1 := by
  revert u; decide

lemma chi_single_self {i : Fin r} {w : Fin r → ZMod 2} (hw : w i ≠ 0) :
    chi (Pi.single i 1) w = -1 := by
  have : (Pi.single i (1 : ZMod 2) : Fin r → ZMod 2) ⬝ᵥ w = w i := by
    simp [dotProduct, Pi.single_apply]
  unfold chi
  rw [this, if_neg hw]

/-- A sum of a function negated by the translation by `a0` vanishes. -/
lemma sum_eq_zero_of_neg (f : (Fin r → ZMod 2) → ℤ) (a0 : Fin r → ZMod 2)
    (h : ∀ a, f (a + a0) = -f a) : ∑ a, f a = 0 := by
  have hs : ∑ a, f a = ∑ a, f (a + a0) := (Equiv.sum_comp (Equiv.addRight a0) f).symm
  simp only [h, Finset.sum_neg_distrib] at hs
  linarith

lemma sum_chi (l : Fin r → ZMod 2) : ∑ a, chi l a = if l = 0 then (2 ^ r : ℤ) else 0 := by
  split_ifs with hl
  · subst hl
    simp only [chi, zero_dotProduct, if_true, Finset.sum_const, Finset.card_univ,
      Fintype.card_fun, ZMod.card, Fintype.card_fin, nsmul_eq_mul, mul_one]
    push_cast; rfl
  · obtain ⟨i, hi⟩ : ∃ i, l i ≠ 0 := by
      by_contra h; push_neg at h; exact hl (funext h)
    apply sum_eq_zero_of_neg _ (Pi.single i 1)
    intro a
    have : chi l (Pi.single i 1) = -1 := by
      unfold chi
      have e : l ⬝ᵥ (Pi.single i (1 : ZMod 2)) = l i := by simp [dotProduct, Pi.single_apply]
      rw [e, if_neg hi]
    rw [chi_add, this]; ring

/-! ### The anomaly indicator and the twisted averages on `E8` -/

/-- `0` for type zero, `1` otherwise. -/
noncomputable def eps {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : ℤ := by
  classical exact if TypeZero F a then 0 else 1

lemma eps_cases {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : eps F a = 0 ∨ eps F a = 1 := by
  unfold eps; split_ifs <;> simp

lemma eps_eq_zero_iff {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : eps F a = 0 ↔ TypeZero F a := by
  unfold eps; split_ifs with h <;> simp [h]

lemma eps_zero (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L) : eps F 0 = 0 :=
  (eps_eq_zero_iff F 0).2 (typeZero_zero Γ L F)

/-- The exact trace on `E8`, uniformly in `a`. -/
lemma trc_formula (L : LiftedAction E8Data.G r) (F : FixedData L) (a : Fin r → ZMod 2) :
    trc L rootE8 a = -8 + 32 * eps F a + if a = 0 then 256 else 0 := by
  by_cases ha : a = 0
  · subst ha
    rw [trc_zero, rootE8_card, eps_zero E8Data L F, if_pos rfl]
    norm_num
  · rw [if_neg ha]
    have h := trc_eq_E8 L F a ha
    unfold eps
    split_ifs with hT
    · rw [h.1 hT]; norm_num
    · rw [h.2 hT]; norm_num

/-- The twisted average of the trace on `E8` in terms of the anomaly indicator. -/
lemma sum_chi_trc_E8 (L : LiftedAction E8Data.G r) (F : FixedData L) (l : Fin r → ZMod 2) :
    ∑ a, chi l a * trc L rootE8 a =
      256 - 8 * (∑ a, chi l a) + 32 * ∑ a, chi l a * eps F a := by
  have e : ∀ a, chi l a * trc L rootE8 a =
      -8 * chi l a + 32 * (chi l a * eps F a) + (if a = 0 then (256 : ℤ) else 0) := by
    intro a
    rw [trc_formula]
    split_ifs with h
    · subst h; rw [chi_zero]; ring
    · ring
  rw [Finset.sum_congr rfl (fun a _ => e a), Finset.sum_add_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Finset.mul_sum, Finset.sum_ite_eq' Finset.univ (0 : Fin r → ZMod 2),
    if_pos (Finset.mem_univ _)]
  ring

lemma rootE8_stable (L : LiftedAction E8Data.G r) (a : Fin r → ZMod 2) (x : Fin 8 → ℤ)
    (hx : x ∈ rootE8) : L.S a *ᵥ x ∈ rootE8 := by
  rw [mem_rootE8] at hx ⊢
  have h : (L.S a *ᵥ x) ⬝ᵥ (E8 *ᵥ (L.S a *ᵥ x)) = x ⬝ᵥ (E8 *ᵥ x) := by
    rw [← bil_conj]
    exact congrArg (fun M => x ⬝ᵥ (M *ᵥ x)) (L.isometry a)
  rw [h, hx]

/-! ### `W ≠ 0 ⇒ r ≤ 8` -/

lemma eps_add_of_radical {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    {F : FixedData L} {W : Submodule (ZMod 2) (Fin r → ZMod 2)} (hW : IsAnomalyRadical F W)
    {w : Fin r → ZMod 2} (hw : w ∈ W) (x : Fin r → ZMod 2) : eps F (x + w) = eps F x := by
  unfold eps
  have := hW w hw x
  by_cases h : TypeZero F x
  · rw [if_pos (this.2 h), if_pos h]
  · rw [if_neg (fun h' => h (this.1 h')), if_neg h]

/-- **An anomaly radical `W ≠ 0` forces `r ≤ 8`** on `E8`. -/
theorem rank_le_eight_of_radical_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) (hne : W ≠ ⊥) :
    r ≤ 8 := by
  obtain ⟨w0, hw0, hw0ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hne
  obtain ⟨i, hi⟩ : ∃ i, w0 i ≠ 0 := by
    by_contra h; push_neg at h; exact hw0ne (funext h)
  set l : Fin r → ZMod 2 := Pi.single i 1 with hl
  have hl0 : l ≠ 0 := by
    intro h
    have := congrFun h i
    simp [hl] at this
  have hS : ∑ a, chi l a * eps F a = 0 := by
    apply sum_eq_zero_of_neg _ w0
    intro a
    rw [chi_add, chi_single_self hi, eps_add_of_radical hW hw0 a]
    ring
  have hdvd := two_pow_dvd_sum_chi_trc E8Data L rootE8 (rootE8_stable L) l
  rw [sum_chi_trc_E8, hS, sum_chi, if_neg hl0] at hdvd
  norm_num at hdvd
  have h256 : ((2 : ℤ) ^ r) ∣ (2 : ℤ) ^ 8 := by norm_num; exact hdvd
  have h' : (2 ^ r : ℕ) ∣ 2 ^ 8 := by exact_mod_cast h256
  exact (Nat.pow_dvd_pow_iff_le_right (by norm_num)).1 h'

/-! ### `dim W ≥ 4 ⇒ r ≤ 5` -/

/-- A `W`-periodic function has a sum divisible by `|W|`. -/
lemma card_dvd_sum_of_periodic (W : Submodule (ZMod 2) (Fin r → ZMod 2))
    (g : (Fin r → ZMod 2) → ℤ) (hg : ∀ w ∈ W, ∀ a, g (a + w) = g a) :
    (2 ^ Module.finrank (ZMod 2) W : ℤ) ∣ ∑ a, g a := by
  classical
  obtain ⟨C, hC⟩ := Submodule.exists_isCompl W
  set e := Submodule.prodEquivOfIsCompl C W hC.symm with he
  have h1 : ∑ a, g a = ∑ p : C × W, g (e p) :=
    (Fintype.sum_equiv e.toEquiv _ _ (fun _ => rfl)).symm
  have h2 : ∀ p : C × W, g (e p) = g p.1 := by
    intro p
    rw [he, Submodule.coe_prodEquivOfIsCompl']
    exact hg p.2 p.2.2 p.1
  rw [h1, Fintype.sum_prod_type]
  simp only [h2, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  have hcard : (Fintype.card W : ℤ) = 2 ^ Module.finrank (ZMod 2) W := by
    have := R15.card_submodule W
    rw [Nat.card_eq_fintype_card] at this
    exact_mod_cast this
  rw [Finset.sum_congr rfl (fun c _ => by rw [hcard])]
  rw [← Finset.mul_sum]
  exact Dvd.intro _ rfl

/-- Separation by a character of the annihilator. -/
lemma exists_annihilator_chi (W : Submodule (ZMod 2) (Fin r → ZMod 2)) {a : Fin r → ZMod 2}
    (ha : a ∉ W) : ∃ l, (∀ w ∈ W, l ⬝ᵥ w = 0) ∧ l ⬝ᵥ a ≠ 0 := by
  classical
  obtain ⟨φ, hφa, hφp⟩ := Submodule.exists_dual_map_eq_bot_of_notMem ha inferInstance
  have hφ0 : ∀ y ∈ W, φ y = 0 := by
    intro y hy
    have : φ y ∈ Submodule.map φ W := ⟨y, hy, rfl⟩
    rw [hφp] at this
    exact this
  set l : Fin r → ZMod 2 := fun i => φ (fun j => if i = j then 1 else 0) with hl
  have hφl : ∀ v, φ v = l ⬝ᵥ v := by
    intro v
    rw [LinearMap.pi_apply_eq_sum_univ φ v, dotProduct]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [smul_eq_mul, mul_comm]
  refine ⟨l, fun w hw => ?_, ?_⟩
  · rw [← hφl]; exact hφ0 w hw
  · rw [← hφl]; exact hφa

/-- The annihilator of `W` (for the dot product). -/
noncomputable def annih (W : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    Finset (Fin r → ZMod 2) := by
  classical exact Finset.univ.filter (fun l => ∀ w ∈ W, l ⬝ᵥ w = 0)

lemma mem_annih (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (l : Fin r → ZMod 2) :
    l ∈ annih W ↔ ∀ w ∈ W, l ⬝ᵥ w = 0 := by
  unfold annih; simp

/-- Orthogonality over the annihilator. -/
lemma sum_annih_chi_of_not_mem (W : Submodule (ZMod 2) (Fin r → ZMod 2)) {a : Fin r → ZMod 2}
    (ha : a ∉ W) : ∑ l ∈ annih W, chi l a = 0 := by
  classical
  obtain ⟨l0, hl0W, hl0a⟩ := exists_annihilator_chi W ha
  have hmem : ∀ l, l ∈ annih W ↔ l + l0 ∈ annih W := by
    intro l
    simp only [mem_annih, add_dotProduct]
    constructor
    · intro h w hw; rw [h w hw, hl0W w hw, add_zero]
    · intro h w hw; have := h w hw; rwa [hl0W w hw, add_zero] at this
  have hchi : chi l0 a = -1 := by unfold chi; rw [if_neg hl0a]
  have hneg : ∀ l, chi (l + l0) a = -chi l a := by
    intro l
    unfold chi
    rw [add_dotProduct]
    rcases zmod2_eq_zero_or_one (l ⬝ᵥ a) with h1 | h1 <;>
      rcases zmod2_eq_zero_or_one (l0 ⬝ᵥ a) with h2 | h2
    all_goals first
      | exact absurd h2 hl0a
      | (rw [h1, h2]; decide)
  have hs : ∑ l ∈ annih W, chi l a = ∑ l ∈ annih W, chi (l + l0) a := by
    refine Finset.sum_nbij' (fun l => l + l0) (fun l => l + l0) ?_ ?_ ?_ ?_ ?_
    · intro l hl; exact (hmem l).1 hl
    · intro l hl; exact (hmem l).1 hl
    · intro l _; (try simp only); rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; (try simp only); rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; (try simp only); rw [add_assoc, vadd_self_zero, add_zero]
  simp only [hneg, Finset.sum_neg_distrib] at hs
  linarith

/-- **An anomaly radical of dimension `≥ 4` forces `r ≤ 5`** on `E8`. -/
theorem rank_le_five_of_radical_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W)
    (h4 : 4 ≤ Module.finrank (ZMod 2) W) : r ≤ 5 := by
  classical
  set Sh : (Fin r → ZMod 2) → ℤ := fun l => ∑ a, chi l a * eps F a with hSh
  -- every nontrivial annihilator character has `Sh l ≥ 0`
  have hpos : ∀ l ∈ annih W, 0 ≤ Sh l := by
    intro l hl
    by_cases hl0 : l = 0
    · subst hl0
      simp only [hSh, chi, zero_dotProduct, if_true, one_mul]
      exact Finset.sum_nonneg (fun a _ => by rcases eps_cases F a with h | h <;> simp [h])
    have hnn := sum_chi_trc_nonneg E8Data L rootE8 l
    rw [sum_chi_trc_E8, sum_chi, if_neg hl0] at hnn
    have hge : -8 ≤ Sh l := by simp only [hSh]; linarith
    have hdvd : (16 : ℤ) ∣ Sh l := by
      have h1 := card_dvd_sum_of_periodic W (fun a => chi l a * eps F a) (by
        intro w hw a
        try simp only
        rw [eps_add_of_radical hW hw a, chi_add]
        have : chi l w = 1 := by unfold chi; rw [if_pos ((mem_annih W l).1 hl w hw)]
        rw [this, mul_one])
      have h2 : (16 : ℤ) ∣ 2 ^ Module.finrank (ZMod 2) W := by
        have : (2 : ℤ) ^ 4 ∣ 2 ^ Module.finrank (ZMod 2) W := pow_dvd_pow 2 h4
        norm_num at this; exact this
      exact dvd_trans h2 h1
    obtain ⟨k, hk⟩ := hdvd
    have : 0 ≤ k := by
      by_contra hneg
      push_neg at hneg
      have : k ≤ -1 := by omega
      linarith
    rw [hk]; positivity
  -- the sum over the annihilator vanishes
  have hsum0 : ∑ l ∈ annih W, Sh l = 0 := by
    simp only [hSh]
    rw [Finset.sum_comm]
    apply Finset.sum_eq_zero
    intro a _
    by_cases ha : a ∈ W
    · have : eps F a = 0 := by
        have := eps_add_of_radical hW ha 0
        rw [zero_add, eps_zero E8Data L F] at this
        exact this
      simp [this]
    · rw [← Finset.sum_mul, sum_annih_chi_of_not_mem W ha, zero_mul]
  have hall := (Finset.sum_eq_zero_iff_of_nonneg hpos).1 hsum0
  have h0 : Sh 0 = 0 := hall 0 ((mem_annih W 0).2 (fun w _ => zero_dotProduct w))
  simp only [hSh, chi, zero_dotProduct, if_true, one_mul] at h0
  have hzero : ∀ a, eps F a = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg (fun a _ => by
      rcases eps_cases F a with h | h <;> simp [h])).1 h0 |>
    fun h a => h a (Finset.mem_univ a)
  exact rank_le_five_E8 L F (fun a _ => (eps_eq_zero_iff F a).1 (hzero a))

/-! ### Transport to an arbitrary rank-8 Gram matrix -/

lemma radical_transport {Γ Γ' : GramData 8} (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) :
    IsAnomalyRadical (transFixed E F) W := by
  intro w hw x
  rw [transFixed_typeZero_iff, transFixed_typeZero_iff]
  exact hW w hw x

/-- The self-pairing dichotomy on any rank-8 Gram matrix. -/
theorem selfPair_or_exceptional (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) :
    r + Module.finrank (ZMod 2) W ≤ 10 ∨ (r = 8 ∧ Module.finrank (ZMod 2) W = 3) := by
  obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP
  set L' := transAction E L
  set F' := transFixed E F
  have hW' := radical_transport E F W hW
  have h9 : r ≤ 9 := R19.rank_le_nine_E8 Γ L
  have hWr : Module.finrank (ZMod 2) W ≤ r := by
    have := Submodule.finrank_le W
    rwa [Module.finrank_fin_fun] at this
  by_cases hW0 : W = ⊥
  · left
    rw [hW0, finrank_bot]; omega
  have h8 := rank_le_eight_of_radical_E8 L' F' W hW' hW0
  by_cases h4 : 4 ≤ Module.finrank (ZMod 2) W
  · left
    have h5 := rank_le_five_of_radical_E8 L' F' W hW' h4
    omega
  · have h1 : 1 ≤ Module.finrank (ZMod 2) W := by
      rw [Nat.one_le_iff_ne_zero]
      intro h
      exact hW0 (Submodule.finrank_eq_zero.1 h)
    omega

/-- **The self-pairing bound reduces to one configuration**: it holds as soon as no lifted
action of rank `8` on a rank-8 Gram matrix has an anomaly radical of dimension `3`. -/
theorem selfPairBound_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : SelfPairBound := by
  intro r Γ L F W hW
  rcases selfPair_or_exceptional Γ L F W hW with h | ⟨hr, hd⟩
  · exact h
  · subst hr
    exact absurd hd (h83 Γ L F W hW)

end R20
end B905.LatticeL
