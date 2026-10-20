import B905L_R20_Twisted
import B905L_R16_TraceExact
import B905L_R19_Core
import B905L_R14_Swap

/-!
# Round 21 (part 1): reduction of the exceptional case `(8, 3)` to a rank-5 configuration

Let `L` be a lifted action of rank `8` on `E8` with an anomaly radical `W` of dimension `3`.
Write `ε(a) ∈ {0, 1}` for the anomaly indicator and `ε̂(l) = ∑_a χ_l(a) ε(a)`.

* Positivity of the twisted averages gives `ε̂(l) ≥ −8` for `l ≠ 0` and `ε̂(0) ≥ 56`.
* For `l` in the annihilator of `W`, the `W`-periodicity of `ε` gives the inversion formula
  `∑_{l ∈ W°} (ε̂(l) + 8) χ_l(c) = 8 |W°| (ε(c) + [c ∈ W])`.  Since all coefficients
  `ε̂(l) + 8` are nonnegative, every anomalous `c` satisfies `χ_l(c) = 1` whenever
  `ε̂(l) + 8 > 0`; hence **anomalous elements are closed under addition modulo `W`**
  (`anomalous_add`).
* There are at least `56` anomalous elements, so there are anomalous `a, b` in different cosets
  of `W`.  On `U = W ⊕ ⟨a, b⟩` type zero is exactly membership in `W`.  Restricting to `U`
  (`R8.restrictSub`) gives a rank-5 lifted action on `E8` whose type-zero elements are exactly
  the vectors `x` with `x 3 = x 4 = 0`.

So the exceptional case reduces to `NoP53`: no such rank-5 configuration exists
(`h83_of_noP53`).
-/


open Matrix

namespace B905.LatticeL
namespace R21

open K11 R13 R16 R20

/-! ### Shared helpers (the same as in `B905L_R20_SelfPair`, which imports this file) -/

/-- `W` is an **anomaly radical** of the lifted action: translating by `w ∈ W` does not change
type zero. -/
def IsAnomalyRadical {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) : Prop :=
  ∀ w ∈ W, ∀ x, TypeZero F (x + w) ↔ TypeZero F x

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
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
  simp only [hneg, Finset.sum_neg_distrib] at hs
  linarith


lemma radical_transport {Γ Γ' : GramData 8} (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) :
    IsAnomalyRadical (transFixed E F) W := by
  intro w hw x
  rw [transFixed_typeZero_iff, transFixed_typeZero_iff]
  exact hW w hw x
attribute [local instance] Classical.propDecidable



/-- **The core rank-5 configuration.** There is no lifted action of rank `5` on `E8` whose
type-zero elements are exactly the vectors `x` with `x 3 = 0` and `x 4 = 0`. -/
def NoP53 : Prop :=
  ∀ (L : LiftedAction E8Data.G 5) (F : FixedData L),
    (∀ x, TypeZero F x ↔ (x 3 = 0 ∧ x 4 = 0)) → False

variable {r : ℕ}

/-! ### Characters summed over the annihilator -/

lemma sum_annih_chi (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (x : Fin r → ZMod 2) :
    ∑ l ∈ annih W, chi l x = if x ∈ W then ((annih W).card : ℤ) else 0 := by
  split_ifs with hx
  · have : ∀ l ∈ annih W, chi l x = 1 := by
      intro l hl
      unfold chi
      rw [if_pos ((mem_annih W l).1 hl x hx)]
    rw [Finset.sum_congr rfl this, Finset.sum_const, nsmul_eq_mul, mul_one]
  · exact sum_annih_chi_of_not_mem W hx

lemma zero_mem_annih (W : Submodule (ZMod 2) (Fin r → ZMod 2)) : (0 : Fin r → ZMod 2) ∈ annih W :=
  (mem_annih W 0).2 (fun w _ => zero_dotProduct w)

lemma card_annih_pos (W : Submodule (ZMod 2) (Fin r → ZMod 2)) : 0 < (annih W).card :=
  Finset.card_pos.2 ⟨0, zero_mem_annih W⟩

lemma eps_nonneg {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : 0 ≤ eps F a := by
  rcases eps_cases F a with h | h <;> rw [h] <;> norm_num

lemma eps_le_one {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : eps F a ≤ 1 := by
  rcases eps_cases F a with h | h <;> rw [h] <;> norm_num

lemma eps_of_mem_radical (L : LiftedAction E8Data.G r) (F : FixedData L)
    {W : Submodule (ZMod 2) (Fin r → ZMod 2)} (hW : IsAnomalyRadical F W) {w : Fin r → ZMod 2}
    (hw : w ∈ W) : eps F w = 0 := by
  have := eps_add_of_radical hW hw 0
  rwa [zero_add, eps_zero E8Data L F] at this

/-- The number of `a` with `a + c ∈ W` is `|W|`. -/
lemma card_filter_add_mem (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (c : Fin r → ZMod 2) :
    (Finset.univ.filter (fun a => a + c ∈ W)).card = Nat.card W := by
  classical
  rw [Nat.card_eq_fintype_card, ← Fintype.card_coe]
  refine Fintype.card_congr
    { toFun := fun a => ⟨a.1 + c, (Finset.mem_filter.1 a.2).2⟩
      invFun := fun w => ⟨w.1 + c, Finset.mem_filter.2 ⟨Finset.mem_univ _, by
        rw [add_assoc, vadd_self_zero, add_zero]; exact w.2⟩⟩
      left_inv := fun a => by
        apply Subtype.ext; simp only; rw [add_assoc, vadd_self_zero, add_zero]
      right_inv := fun w => by
        apply Subtype.ext; simp only; rw [add_assoc, vadd_self_zero, add_zero] }

/-! ### Closure of the anomalous elements -/

section Closure

variable {L : LiftedAction E8Data.G r} (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2))

/-- The Fourier transform of the anomaly indicator. -/
noncomputable def epsHat (l : Fin r → ZMod 2) : ℤ := ∑ a, chi l a * eps F a

lemma epsHat_ge (l : Fin r → ZMod 2) : -8 ≤ epsHat F l := by
  by_cases hl : l = 0
  · subst hl
    have : 0 ≤ epsHat F 0 :=
      Finset.sum_nonneg (fun a _ => mul_nonneg (by rw [chi]; simp) (eps_nonneg F a))
    linarith
  · have hnn := sum_chi_trc_nonneg E8Data L rootE8 l
    rw [sum_chi_trc_E8, sum_chi, if_neg hl] at hnn
    unfold epsHat
    linarith

/-- The inversion formula over the annihilator. -/
lemma sum_annih_epsHat (hW : IsAnomalyRadical F W) (h8 : Nat.card W = 8)
    (c : Fin r → ZMod 2) :
    ∑ l ∈ annih W, (epsHat F l + 8) * chi l c =
      8 * (annih W).card * (eps F c + if c ∈ W then 1 else 0) := by
  classical
  have h1 : ∑ l ∈ annih W, epsHat F l * chi l c =
      (annih W).card * ∑ a, (if a + c ∈ W then eps F a else 0) := by
    unfold epsHat
    simp only [Finset.sum_mul]
    rw [Finset.sum_comm]
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    have e : ∑ l ∈ annih W, chi l a * eps F a * chi l c =
        eps F a * ∑ l ∈ annih W, chi l (a + c) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rw [chi_add]; ring
    rw [e, sum_annih_chi]
    split_ifs <;> ring
  have h2 : ∑ a, (if a + c ∈ W then eps F a else 0) = 8 * eps F c := by
    have e : ∀ a, (if a + c ∈ W then eps F a else 0) = if a + c ∈ W then eps F c else 0 := by
      intro a
      split_ifs with h
      · have := eps_add_of_radical hW h c
        rw [← add_assoc, add_comm c a, add_assoc, vadd_self_zero, add_zero] at this
        exact this
      · rfl
    rw [Finset.sum_congr rfl (fun a _ => e a), ← Finset.sum_filter, Finset.sum_const,
      card_filter_add_mem, h8]
    simp
  have h3 : ∑ l ∈ annih W, (8 : ℤ) * chi l c = 8 * (if c ∈ W then ((annih W).card : ℤ) else 0) := by
    rw [← Finset.mul_sum, sum_annih_chi]
  simp only [add_mul, Finset.sum_add_distrib]
  rw [h1, h2, h3]
  split_ifs <;> ring

/-- **Anomalous elements are closed under addition modulo the radical.** -/
theorem anomalous_add (hW : IsAnomalyRadical F W) (h8 : Nat.card W = 8)
    {a b : Fin r → ZMod 2} (ha : eps F a = 1) (hb : eps F b = 1) (hab : a + b ∉ W) :
    eps F (a + b) = 1 := by
  classical
  set N : ℤ := ((annih W).card : ℤ) with hN
  have hNpos : 0 < N := by rw [hN]; exact_mod_cast card_annih_pos W
  have hT0 : ∑ l ∈ annih W, (epsHat F l + 8) * chi l 0 = 8 * N := by
    rw [sum_annih_epsHat F W hW h8, eps_zero E8Data L F, if_pos W.zero_mem]; ring
  have hnot : ∀ {x}, eps F x = 1 → x ∉ W := by
    intro x hx hxW
    rw [eps_of_mem_radical L F hW hxW] at hx
    norm_num at hx
  -- every anomalous element has trivial character on the support of the coefficients
  have hsupp : ∀ x, eps F x = 1 → ∀ l ∈ annih W, (epsHat F l + 8) * chi l x = epsHat F l + 8 := by
    intro x hx
    have hTx := sum_annih_epsHat F W hW h8 x
    rw [hx, if_neg (hnot hx)] at hTx
    have hdiff : ∑ l ∈ annih W, (epsHat F l + 8) * (1 - chi l x) = 0 := by
      have e : ∑ l ∈ annih W, (epsHat F l + 8) * (1 - chi l x) =
          ∑ l ∈ annih W, (epsHat F l + 8) * chi l 0 - ∑ l ∈ annih W, (epsHat F l + 8) * chi l x := by
        rw [← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl (fun l _ => ?_)
        rw [chi_zero]; ring
      rw [e, hT0, hTx]; ring
    have hnn : ∀ l ∈ annih W, 0 ≤ (epsHat F l + 8) * (1 - chi l x) := by
      intro l _
      have h1 : 0 ≤ epsHat F l + 8 := by linarith [epsHat_ge F l]
      have h2 : 0 ≤ 1 - chi l x := by rcases chi_cases l x with h | h <;> rw [h] <;> norm_num
      exact mul_nonneg h1 h2
    intro l hl
    have := (Finset.sum_eq_zero_iff_of_nonneg hnn).1 hdiff l hl
    linarith
  have hTab : ∑ l ∈ annih W, (epsHat F l + 8) * chi l (a + b) = 8 * N := by
    rw [← hT0]
    refine Finset.sum_congr rfl (fun l hl => ?_)
    rw [chi_zero, mul_one, chi_add]
    have ea := hsupp a ha l hl
    have eb := hsupp b hb l hl
    calc (epsHat F l + 8) * (chi l a * chi l b) = ((epsHat F l + 8) * chi l a) * chi l b := by ring
      _ = (epsHat F l + 8) * chi l b := by rw [ea]
      _ = epsHat F l + 8 := eb
  rw [sum_annih_epsHat F W hW h8, if_neg hab, add_zero] at hTab
  have : 8 * N * (eps F (a + b) - 1) = 0 := by linarith
  rcases mul_eq_zero.1 this with h | h
  · exfalso; linarith
  · linarith

/-- There are at least `56` anomalous elements in rank `8`. -/
lemma epsHat_zero_ge (L : LiftedAction E8Data.G 8) (F : FixedData L) : 56 ≤ epsHat F 0 := by
  have hnn := sum_chi_trc_nonneg E8Data L rootE8 0
  rw [sum_chi_trc_E8, sum_chi, if_pos rfl] at hnn
  unfold epsHat
  norm_num at hnn ⊢
  linarith

lemma epsHat_zero_eq_card (F : FixedData L) :
    epsHat F 0 = ((Finset.univ.filter (fun a => eps F a = 1)).card : ℤ) := by
  classical
  unfold epsHat
  have e : ∀ a, chi 0 a * eps F a = if eps F a = 1 then 1 else 0 := by
    intro a
    rw [chi, zero_dotProduct, if_pos rfl, one_mul]
    rcases eps_cases F a with h | h <;> simp [h]
  rw [Finset.sum_congr rfl (fun a _ => e a), Finset.sum_boole]

end Closure

/-! ### Two anomalous elements in different cosets -/

lemma exists_two_anomalous (L : LiftedAction E8Data.G 8) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (h8 : Nat.card W = 8) :
    ∃ a b, eps F a = 1 ∧ eps F b = 1 ∧ a + b ∉ W := by
  classical
  set A := Finset.univ.filter (fun a : Fin 8 → ZMod 2 => eps F a = 1) with hA
  have hcard : 56 ≤ A.card := by
    have h1 := epsHat_zero_ge L F
    rw [epsHat_zero_eq_card] at h1
    exact_mod_cast h1
  obtain ⟨a, haA⟩ : A.Nonempty := Finset.card_pos.1 (by omega)
  have ha : eps F a = 1 := (Finset.mem_filter.1 haA).2
  set B := Finset.univ.filter (fun b : Fin 8 → ZMod 2 => b + a ∈ W) with hB
  have hBcard : B.card = 8 := by rw [hB, card_filter_add_mem, h8]
  have hlt : B.card < A.card := by omega
  obtain ⟨b, hbA, hbB⟩ := Finset.exists_mem_notMem_of_card_lt_card hlt
  refine ⟨a, b, ha, (Finset.mem_filter.1 hbA).2, ?_⟩
  intro hab
  apply hbB
  rw [hB, Finset.mem_filter]
  exact ⟨Finset.mem_univ _, by rwa [add_comm]⟩

/-! ### The restriction to `W ⊕ ⟨a, b⟩` -/

/-- The five vectors: a basis of `W`, then `a` and `b`. -/
def vec5 (w : Fin 3 → (Fin 8 → ZMod 2)) (a b : Fin 8 → ZMod 2) : Fin 5 → (Fin 8 → ZMod 2) :=
  ![w 0, w 1, w 2, a, b]

/-- The linear map `x ↦ ∑ x_i v_i`. -/
noncomputable def emb5 (v : Fin 5 → (Fin 8 → ZMod 2)) :
    (Fin 5 → ZMod 2) →ₗ[ZMod 2] (Fin 8 → ZMod 2) :=
  Fintype.linearCombination (ZMod 2) v

lemma emb5_apply (v : Fin 5 → (Fin 8 → ZMod 2)) (x : Fin 5 → ZMod 2) :
    emb5 v x = ∑ i, x i • v i := by
  simp [emb5, Fintype.linearCombination_apply]

lemma emb5_split (w : Fin 3 → (Fin 8 → ZMod 2)) (a b : Fin 8 → ZMod 2) (x : Fin 5 → ZMod 2) :
    emb5 (vec5 w a b) x = (x 0 • w 0 + x 1 • w 1 + x 2 • w 2) + (x 3 • a + x 4 • b) := by
  rw [emb5_apply, Fin.sum_univ_five]
  simp [vec5]
  abel

lemma zmod2_smul_cases (u : ZMod 2) (v : Fin 8 → ZMod 2) : u • v = 0 ∨ u • v = v := by
  rcases zmod2_eq_zero_or_one u with h | h <;> simp [h]

theorem noP53_contra (hP : NoP53) (L : LiftedAction E8Data.G 8) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (hW : IsAnomalyRadical F W)
    (h3 : Module.finrank (ZMod 2) W = 3) : False := by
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
  exact hP (R8.restrictSub ι L hinj) (R8.restrictSubFixed ι F hinj)
    (fun x => (R8.restrictSub_typeZero ι F hinj x).trans (htype x))

/-- **The exceptional case reduces to the rank-5 configuration.** -/
theorem h83_of_noP53 (hP : NoP53) (Γ : GramData 8) (L : LiftedAction Γ.G 8)
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (hW : IsAnomalyRadical F W) :
    Module.finrank (ZMod 2) W ≠ 3 := by
  intro h3
  obtain ⟨P, hP', hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP'
  exact noP53_contra hP (transAction E L) (transFixed E F) W (radical_transport E F W hW) h3

end R21
end B905.LatticeL
