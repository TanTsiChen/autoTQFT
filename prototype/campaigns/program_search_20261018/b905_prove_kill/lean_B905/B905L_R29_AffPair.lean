import B905L_R29_Induct
import B905L_R22_NoP53
import B905L_R28_E8E8


/-!
# Round 29: the affine-radical bound on one `E8` block

`AffPair8` (`B905L_R29_Induct`) asks `dim B + dim P ≤ 10` for every affine radical `(B, P)` of
the anomaly bit of a lifted action on a rank-8 Gram matrix.

* Restricting to `B` (`R8.restrictSub`) reduces it to `B = ⊤` (`affPair8_of_affTop8`).
* For `B = ⊤`, the anomaly bit is linear on `P`; its kernel `W` is an anomaly radical, and the
  self-pairing bound (now unconditional), `E8RankBound` and the rank lemmas of Round 20 leave
  only two cases with `r + dim P = 11`: `(r, dim P) = (7, 4)` and `(8, 3)`, with the anomaly bit
  not identically `0` on `P`.
* The case `(7, 4)` is impossible (`no_aff74`): with `ε̂(l) = ∑ χ_l(a) ε(a)`, the affine
  structure forces `ε̂(0) = 64` and supports `ε̂` on `0` and on the `8` characters of the
  annihilator of `W` that are odd on `P`; positivity of twisted averages gives `ε̂(l) ≥ −8`, the
  sum `∑ ε̂(l) = 2⁷ ε(0) = 0` then forces `ε̂ = −8` there, and Parseval
  `∑ ε̂(l)² = 2⁷ ε̂(0)` fails (`4608 ≠ 8192`).
* The case `(8, 3)` is the hypothesis `AffH83` (the affine analogue of `h83_target`).

Main result: `blockPresL_all_of_affH83 : E8RankBound → AffH83 → ∀ f, BlockPresL f`.
-/

open Matrix

namespace B905.LatticeL
namespace R29

open K11 R8 R13 R14 R20 Module

/-- **The affine `(8, 3)` hypothesis**: no lifted action of rank `8` on a rank-8 Gram matrix
has a 3-dimensional affine radical (with `B = ⊤`). Its linear case is `h83_target`. -/
def AffH83 : Prop :=
  ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAffRad (abit F) ⊤ P → finrank (ZMod 2) P ≠ 3

/-- The affine bound with `B = ⊤`. -/
def AffTop8 : Prop :=
  ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)), IsAffRad (abit F) ⊤ P →
      r + finrank (ZMod 2) P ≤ 10

variable {r : ℕ}

/-! ### Basic facts on the anomaly bit -/

lemma abit_eq_zero_iff {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : abit F a = 0 ↔ TypeZero F a := by
  unfold abit
  by_cases h : TypeZero F a
  · simp [h]
  · simp only [h, if_false, iff_false]; decide

lemma abit_cases {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : abit F a = 0 ∨ abit F a = 1 := by
  unfold abit; split_ifs <;> simp

lemma eps_eq_of_abit_eq {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) {a b : Fin r → ZMod 2} (h : abit F a = abit F b) :
    R21.eps F a = R21.eps F b := by
  unfold abit at h; unfold R21.eps
  by_cases ha : TypeZero F a <;> by_cases hb : TypeZero F b <;>
    simp only [ha, hb, if_true, if_false] at h ⊢ <;> revert h <;> decide

lemma eps_eq_of_abit_add_one {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) {a b : Fin r → ZMod 2} (h : abit F a = abit F b + 1) :
    R21.eps F a = 1 - R21.eps F b := by
  unfold abit at h; unfold R21.eps
  by_cases ha : TypeZero F a <;> by_cases hb : TypeZero F b <;>
    simp only [ha, hb, if_true, if_false] at h ⊢ <;> revert h <;> decide

/-- Type zero does not depend on the choice of fixed data. -/
lemma typeZero_iff_of_fixedData {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F F' : FixedData L) (a : Fin r → ZMod 2) : TypeZero F a ↔ TypeZero F' a := by
  constructor
  · intro h
    exact basis_congr_of_typeZero Γ L F a (F'.U a) (F'.b a) (F'.U_fixed a) (F'.U_spans a)
      (F'.U_indep a) (phase_U_emb Γ L F' a) h
  · intro h
    exact basis_congr_of_typeZero Γ L F' a (F.U a) (F.b a) (F.U_fixed a) (F.U_spans a)
      (F.U_indep a) (phase_U_emb Γ L F a) h

lemma abit_trans {Γ Γ' : GramData 8} (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r}
    (F : FixedData L) : abit (transFixed E F) = abit F := by
  funext a
  unfold abit
  by_cases h : TypeZero F a
  · rw [if_pos ((transFixed_typeZero_iff E F a).2 h), if_pos h]
  · rw [if_neg (fun h' => h ((transFixed_typeZero_iff E F a).1 h')), if_neg h]

/-! ### Reduction to `B = ⊤` -/

theorem affPair8_of_affTop8 (h : AffTop8) : AffPair8 := by
  intro r Γ L F B P hr
  obtain ⟨ι, hι, hrange⟩ := exists_basis_map B
  have hιB : ∀ y, ι y ∈ B := fun y => by
    have := LinearMap.mem_range_self ι y
    rwa [hrange] at this
  set L' := restrictSub ι L hι
  set F' := restrictSubFixed ι F hι
  have habit : ∀ y, abit F' y = abit F (ι y) := fun y => rfl
  have hr' : IsAffRad (abit F') ⊤ (P.comap ι) := by
    refine ⟨le_top, fun x _ p hp => ?_⟩
    rw [habit, habit, habit, map_add]
    exact hr.2 _ (hιB x) _ hp
  have hb := h _ Γ L' F' _ hr'
  have hP : finrank (ZMod 2) (P.comap ι) = finrank (ZMod 2) P :=
    finrank_comap_of_le ι hι P (by rw [hrange]; exact hr.1)
  rw [inf_bot_eq, finrank_bot]
  omega

/-! ### The kernel of the anomaly bit on an affine radical -/

/-- The anomaly bit is additive on an affine radical with `B = ⊤`. -/
lemma abit_add_of_affRad {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    {F : FixedData L} {P : Submodule (ZMod 2) (Fin r → ZMod 2)} (hr : IsAffRad (abit F) ⊤ P)
    (x : Fin r → ZMod 2) {p : Fin r → ZMod 2} (hp : p ∈ P) :
    abit F (x + p) = abit F x + abit F p := hr.2 x trivial p hp

/-- The kernel of the anomaly bit on `P`. -/
def kerSub {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P) :
    Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {p | p ∈ P ∧ abit F p = 0}
  zero_mem' := ⟨P.zero_mem, abit_zero Γ L F⟩
  add_mem' := by
    rintro a b ⟨ha, ha0⟩ ⟨hb, hb0⟩
    exact ⟨P.add_mem ha hb, by rw [abit_add_of_affRad hr a hb, ha0, hb0, add_zero]⟩
  smul_mem' := by
    rintro x a ⟨ha, ha0⟩
    rcases zmod2_eq_zero_or_one x with rfl | rfl
    · rw [zero_smul]; exact ⟨P.zero_mem, abit_zero Γ L F⟩
    · rw [one_smul]; exact ⟨ha, ha0⟩

lemma kerSub_radical {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P) :
    IsAnomalyRadical F (kerSub Γ L F P hr) := by
  intro w ⟨hw, hw0⟩ x
  rw [← abit_eq_zero_iff, ← abit_eq_zero_iff, abit_add_of_affRad hr x hw, hw0, add_zero]

lemma kerSub_le {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P) :
    kerSub Γ L F P hr ≤ P := fun _ h => h.1

lemma kerSub_eq_of_all {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P)
    (h : ∀ p ∈ P, abit F p = 0) : kerSub Γ L F P hr = P :=
  le_antisymm (kerSub_le Γ L F P hr) (fun p hp => ⟨hp, h p hp⟩)

/-- If the anomaly bit is not identically `0` on `P`, the kernel has codimension `1`. -/
lemma finrank_kerSub {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P)
    {p0 : Fin r → ZMod 2} (hp0 : p0 ∈ P) (h1 : abit F p0 = 1) :
    finrank (ZMod 2) (kerSub Γ L F P hr) + 1 = finrank (ZMod 2) P := by
  set W := kerSub Γ L F P hr
  have hp0W : p0 ∉ W := fun h => by
    have := h.2; rw [h1] at this; exact absurd this (by decide)
  have hlt : W < P := lt_of_le_of_ne (kerSub_le Γ L F P hr) (fun h => hp0W (h ▸ hp0))
  have h1' := Submodule.finrank_lt_finrank_of_lt hlt
  have hne : p0 ≠ 0 := fun h => by
    rw [h, abit_zero Γ L F] at h1; exact absurd h1 (by decide)
  have hle : P ≤ W ⊔ Submodule.span (ZMod 2) {p0} := by
    intro p hp
    rcases abit_cases F p with h0 | h0
    · exact Submodule.mem_sup_left ⟨hp, h0⟩
    · have hpp : p + p0 ∈ W := ⟨P.add_mem hp hp0, by
        rw [abit_add_of_affRad hr p hp0, h0, h1]; decide⟩
      have : p = (p + p0) - p0 := by abel
      rw [this]
      exact Submodule.sub_mem _ (Submodule.mem_sup_left hpp)
        (Submodule.mem_sup_right (Submodule.mem_span_singleton_self p0))
  have h2 := fr_mono hle
  have h3 := fr_sup W (Submodule.span (ZMod 2) {p0})
  rw [finrank_span_singleton hne] at h3
  omega

/-! ### The case `(7, 4)` is impossible -/

section No74

variable {L : LiftedAction E8Data.G r} (F : FixedData L)

lemma vadd_self_zero' (a : Fin r → ZMod 2) : a + a = 0 := by
  funext i; simp only [Pi.add_apply, Pi.zero_apply]; exact char_two_add_self (a i)

lemma sum_chi_left (a : Fin r → ZMod 2) :
    ∑ l, R20.chi l a = if a = 0 then (2 ^ r : ℤ) else 0 := by
  have e : ∀ l, R20.chi l a = R20.chi a l := by
    intro l; unfold R20.chi; rw [dotProduct_comm]
  simp only [e]
  exact R21.sum_chi a

lemma chi_mul_self (l a : Fin r → ZMod 2) : R20.chi l a * R20.chi l a = 1 := by
  rcases R20.chi_cases l a with h | h <;> rw [h] <;> norm_num

lemma sum_epsHat_eq (hz : R21.eps F 0 = 0) : ∑ l, R21.epsHat F l = 0 := by
  unfold R21.epsHat
  rw [Finset.sum_comm]
  simp only [← Finset.sum_mul, sum_chi_left]
  rw [Finset.sum_eq_single (0 : Fin r → ZMod 2)]
  · rw [if_pos rfl, hz, mul_zero]
  · intro a _ ha; rw [if_neg ha, zero_mul]
  · intro h; exact absurd (Finset.mem_univ _) h

lemma eps_sq (a : Fin r → ZMod 2) : R21.eps F a * R21.eps F a = R21.eps F a := by
  rcases R21.eps_cases F a with h | h <;> rw [h] <;> norm_num

/-- Parseval. -/
lemma sum_epsHat_sq : ∑ l, R21.epsHat F l ^ 2 = 2 ^ r * R21.epsHat F 0 := by
  unfold R21.epsHat
  have e : ∀ l, (∑ a, R20.chi l a * R21.eps F a) ^ 2 =
      ∑ a, ∑ b, R21.eps F a * R21.eps F b * R20.chi l (a + b) := by
    intro l
    rw [sq, Finset.sum_mul_sum]
    refine Finset.sum_congr rfl (fun a _ => Finset.sum_congr rfl (fun b _ => ?_))
    rw [R20.chi_add]; ring
  simp only [e]
  rw [Finset.sum_comm]
  have e2 : ∀ a, ∑ l, ∑ b, R21.eps F a * R21.eps F b * R20.chi l (a + b) =
      2 ^ r * R21.eps F a := by
    intro a
    rw [Finset.sum_comm]
    simp only [← Finset.mul_sum, sum_chi_left]
    rw [Finset.sum_eq_single a]
    · rw [if_pos (vadd_self_zero' a), eps_sq]; ring
    · intro b _ hb
      rw [if_neg]; · ring
      intro h; apply hb
      have : b = a + (a + b) := by rw [← add_assoc, vadd_self_zero' a, zero_add]
      rw [this, h, add_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  simp only [e2, ← Finset.mul_sum]
  congr 1
  refine Finset.sum_congr rfl (fun a _ => ?_)
  rw [R20.chi, zero_dotProduct, if_pos rfl, one_mul]

lemma sum_card_univ_eq : ∑ _a : Fin r → ZMod 2, (1 : ℤ) = 2 ^ r := by
  simp [Finset.sum_const, Finset.card_univ, ZMod.card]

/-- The annihilator of `W` has `2^r / |W|` elements. -/
lemma card_annih_mul (W : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    ((R21.annih W).card : ℤ) * 2 ^ finrank (ZMod 2) W = 2 ^ r := by
  classical
  have h1 : ∑ a, ∑ l ∈ R21.annih W, R20.chi l a =
      ((R21.annih W).card : ℤ) * 2 ^ finrank (ZMod 2) W := by
    simp only [R21.sum_annih_chi]
    rw [← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul, mul_comm]
    congr 1
    have := R21.card_filter_add_mem W 0
    simp only [add_zero] at this
    rw [this, R15.card_submodule]
    push_cast; rfl
  have h2 : ∑ a, ∑ l ∈ R21.annih W, R20.chi l a = 2 ^ r := by
    rw [Finset.sum_comm]
    simp only [R21.sum_chi]
    rw [Finset.sum_ite_eq' (R21.annih W) (0 : Fin r → ZMod 2), if_pos (R21.zero_mem_annih W)]
  rw [← h1, h2]

/-- **The case `(7, 4)` is impossible.** -/
theorem no_aff74 (L : LiftedAction E8Data.G 7) (F : FixedData L)
    (P : Submodule (ZMod 2) (Fin 7 → ZMod 2)) (hr : IsAffRad (abit F) ⊤ P)
    (hP : finrank (ZMod 2) P = 4) {p0 : Fin 7 → ZMod 2} (hp0 : p0 ∈ P)
    (h1 : abit F p0 = 1) : False := by
  classical
  set W := kerSub E8Data L F P hr with hWdef
  have hWdim : finrank (ZMod 2) W = 3 := by
    have := finrank_kerSub E8Data L F P hr hp0 h1; rw [← hWdef] at this; omega
  have he0 : R21.eps F 0 = 0 := R21.eps_zero E8Data L F
  have hshift : ∀ a, R21.eps F (a + p0) = 1 - R21.eps F a := fun a =>
    eps_eq_of_abit_add_one F (by rw [abit_add_of_affRad hr a hp0, h1])
  have hper : ∀ w ∈ W, ∀ a, R21.eps F (a + w) = R21.eps F a := fun w hw a =>
    eps_eq_of_abit_eq F (by rw [abit_add_of_affRad hr a hw.1, hw.2, add_zero])
  set S := R21.epsHat F with hS
  -- `ε̂(0) = 64`
  have hS0 : S 0 = 64 := by
    have e1 : S 0 = ∑ a, R21.eps F a := by
      simp only [hS, R21.epsHat, R20.chi, zero_dotProduct, if_true, one_mul]
    have e2 : ∑ a, R21.eps F a = ∑ a, R21.eps F (a + p0) :=
      (Equiv.sum_comp (Equiv.addRight p0) (R21.eps F)).symm
    simp only [hshift, Finset.sum_sub_distrib] at e2
    have e3 := sum_card_univ_eq (r := 7)
    rw [e3] at e2
    rw [e1]; norm_num at e2 ⊢; linarith
  -- support of `ε̂`
  have hE2 : ∀ l, l ∉ R21.annih W → S l = 0 := by
    intro l hl
    rw [R21.mem_annih] at hl
    push_neg at hl
    obtain ⟨w, hw, hlw⟩ := hl
    apply R21.sum_eq_zero_of_neg _ w
    intro a
    rw [R20.chi_add, hper w hw a]
    have : R20.chi l w = -1 := by unfold R20.chi; rw [if_neg hlw]
    rw [this]; ring
  have hE3 : ∀ l, l ≠ 0 → l ⬝ᵥ p0 = 0 → S l = 0 := by
    intro l hl0 hlp
    have e1 : S l = ∑ a, R20.chi l (a + p0) * R21.eps F (a + p0) :=
      (Equiv.sum_comp (Equiv.addRight p0) (fun a => R20.chi l a * R21.eps F a)).symm
    have hc : R20.chi l p0 = 1 := by unfold R20.chi; rw [if_pos hlp]
    simp only [R20.chi_add, hc, mul_one, hshift, mul_sub, mul_one, Finset.sum_sub_distrib,
      R21.sum_chi, if_neg hl0] at e1
    have : S l = ∑ a, R20.chi l a * R21.eps F a := rfl
    linarith
  have hE4 := sum_epsHat_eq F he0
  have hE5 := sum_epsHat_sq F
  -- counting
  have hN : ((R21.annih W).card : ℤ) = 16 := by
    have := card_annih_mul W
    rw [hWdim] at this
    norm_num at this
    linarith
  set T := (R21.annih W).filter (fun l => l ⬝ᵥ p0 ≠ 0) with hT
  have hp0W : p0 ∉ W := fun h => by
    have := h.2; rw [h1] at this; exact absurd this (by decide)
  have hTcard : (T.card : ℤ) = 8 := by
    have h0 := R21.sum_annih_chi_of_not_mem W hp0W
    have e : ∀ l, R20.chi l p0 = if l ⬝ᵥ p0 ≠ 0 then -1 else 1 := by
      intro l; unfold R20.chi; by_cases h : l ⬝ᵥ p0 = 0 <;> simp [h]
    simp only [e] at h0
    rw [Finset.sum_ite, Finset.sum_const, Finset.sum_const] at h0
    have hc := Finset.card_filter_add_card_filter_not
      (s := R21.annih W) (fun l => l ⬝ᵥ p0 ≠ 0)
    simp only [nsmul_eq_mul, mul_neg, mul_one] at h0
    have hc' : ((T.card : ℕ) : ℤ) + (((R21.annih W).filter
        (fun l => ¬ (l ⬝ᵥ p0 ≠ 0))).card : ℤ) = 16 := by
      rw [← hN]; exact_mod_cast hc
    rw [hT]
    linarith
  have h0T : (0 : Fin 7 → ZMod 2) ∉ T := by
    rw [hT, Finset.mem_filter]; intro h; exact h.2 (zero_dotProduct p0)
  have hsupp : ∀ l, l ∉ insert 0 T → S l = 0 := by
    intro l hl
    rw [Finset.mem_insert, not_or] at hl
    by_contra hne
    apply hl.2
    rw [hT, Finset.mem_filter]
    refine ⟨?_, fun h => hne (hE3 l hl.1 h)⟩
    by_contra hla; exact hne (hE2 l hla)
  have hsplit : ∀ g : ℤ → ℤ, g 0 = 0 → ∑ l, g (S l) = g 64 + ∑ l ∈ T, g (S l) := by
    intro g hg
    rw [← Finset.sum_subset (Finset.subset_univ (insert 0 T)) (fun l _ hl => by
      rw [hsupp l hl, hg]), Finset.sum_insert h0T, hS0]
  have hsum := hsplit id rfl
  simp only [id] at hsum
  rw [hE4] at hsum
  have hge : ∀ l ∈ T, 0 ≤ S l + 8 := by
    intro l hl
    have := R21.epsHat_ge F l
    linarith
  have hsum8 : ∑ l ∈ T, (S l + 8) = 0 := by
    rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul, hTcard]; linarith
  have hall := (Finset.sum_eq_zero_iff_of_nonneg hge).1 hsum8
  have hsq := hsplit (fun x => x ^ 2) (by norm_num)
  have hS0' : R21.epsHat F 0 = 64 := hS0
  rw [hE5, hS0'] at hsq
  have : ∑ l ∈ T, S l ^ 2 = ∑ l ∈ T, (64 : ℤ) := by
    refine Finset.sum_congr rfl (fun l hl => ?_)
    have : S l = -8 := by linarith [hall l hl]
    rw [this]; norm_num
  rw [this, Finset.sum_const, nsmul_eq_mul, hTcard] at hsq
  norm_num at hsq

end No74

/-! ### The affine bound on one block -/

/-- **The affine bound with `B = ⊤`**, from `E8RankBound` and the affine `(8, 3)` hypothesis. -/
theorem affTop8_of_affH83 (hE8 : R14.E8RankBound) (hA : AffH83) : AffTop8 := by
  intro r Γ L F P hr
  have hSP : SelfPairBound :=
    R28.selfPairBound
  set W := kerSub Γ L F P hr with hWdef
  have hWr : IsAnomalyRadical F W := kerSub_radical Γ L F P hr
  have hsp := hSP r Γ L F W hWr
  by_cases hall : ∀ p ∈ P, abit F p = 0
  · rw [hWdef, kerSub_eq_of_all Γ L F P hr hall] at hsp; exact hsp
  push_neg at hall
  obtain ⟨p0, hp0, hne⟩ := hall
  have h1 : abit F p0 = 1 := (abit_cases F p0).resolve_left hne
  have hdim := finrank_kerSub Γ L F P hr hp0 h1
  rw [← hWdef] at hdim
  obtain ⟨Pm, hPm, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet Pm hdet hPm
  have hW' : IsAnomalyRadical (transFixed E F) W := radical_transport E F W hWr
  have habit' : abit (transFixed E F) = abit F := abit_trans E F
  have h9 : r ≤ 9 := hE8 r Γ ⟨L⟩
  have hPr : finrank (ZMod 2) P ≤ r := by
    have := Submodule.finrank_le P
    rwa [Module.finrank_fin_fun] at this
  by_contra hgt
  push_neg at hgt
  by_cases hW0 : W = ⊥
  · rw [hW0, finrank_bot] at hdim; omega
  have h8 := rank_le_eight_of_radical_E8 (transAction E L) (transFixed E F) W hW' hW0
  by_cases h4 : 4 ≤ finrank (ZMod 2) W
  · have h5 := rank_le_five_of_radical_E8 (transAction E L) (transFixed E F) W hW' h4
    omega
  by_cases hw2 : finrank (ZMod 2) W = 2
  · have hr8 : r = 8 := by omega
    subst hr8
    exact hA Γ L F P hr (by omega)
  · have hr7 : r = 7 := by omega
    subst hr7
    refine no_aff74 (transAction E L) (transFixed E F) P ?_ (by omega) hp0 (by rw [habit']; exact h1)
    rw [habit']; exact hr

/-- **The affine-radical bound on one block**, from `E8RankBound` and `AffH83`. -/
theorem affPair8_of_affH83 (hE8 : R14.E8RankBound) (hA : AffH83) : AffPair8 :=
  affPair8_of_affTop8 (affTop8_of_affH83 hE8 hA)

/-- **`BlockPresL f` for every `f`**, from `E8RankBound` and the affine `(8, 3)` hypothesis. -/
theorem blockPresL_all_of_affH83 (hE8 : R14.E8RankBound) (hA : AffH83) (f : ℕ) :
    R15.BlockPresL f :=
  blockPresL_of_affPair8 (affPair8_of_affH83 hE8 hA) f

end R29
end B905.LatticeL

/-- **Unconditional reduction (local verification).** With the verified `R19.e8RankBound`,
the block-preserving case of Statement L on any number of `E8` blocks follows from `AffH83`. -/
theorem B905.LatticeL.R29.blockPresL_all_of_affH83' (hA : B905.LatticeL.R29.AffH83) (f : ℕ) :
    B905.LatticeL.R15.BlockPresL f :=
  B905.LatticeL.R29.blockPresL_all_of_affH83 B905.LatticeL.R19.e8RankBound hA f
