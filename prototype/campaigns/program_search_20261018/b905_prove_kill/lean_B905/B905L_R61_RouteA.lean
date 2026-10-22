import B905L_R60_Obstruction
import B905L_R59_Cases


/-!
# Round 61, route A: the dichotomy on the image code (`Λ^{−S_a}`-triviality vs. minus-rigidity)

Notation as in Round 60: `L` is a lifted action, `Λ⁻ = Λ^{−S_a} = minusLat L a`.

**The dichotomy** (`minus_dichotomy`). Exactly one of the following holds:

* **(i)** some image element `S_a ≠ 1` has some `S_b ≠ 1` acting trivially on `Λ^{−S_a}`.
  Then the image rank drops on **both** pieces of the split along `S_a`
  (`e₊ ≤ e − 1` and `e₋ ≤ e − 1`);
* **(ii)** the action is **minus-rigid** (`MinusRigid`): for every `S_a ≠ 1` the restriction map
  `image → Aut(Λ^{−S_a})` is injective (`minusRigid_iff_injective`), so `e₋ = e` for every `a`
  (`card_imgM_eq_of_minusRigid`).

**Code characterisation for sign-change images on a frame** (`SignFrame`). If the image acts by
signs on a family of linearly independent lattice vectors `f₁, …, f_n` spanning `Λ` up to finite
index, with sign code `w : F₂^r → F₂^n`, then

* `trivOnMinus_iff`: `S_b` is trivial on `Λ^{−S_a}` **iff** `supp w_a ∩ supp w_b = ∅`;
* `S_eq_one_iff`: `S_b = 1` iff `w_b = 0`; `w_add`: `w` is linear;
* `minusRigid_iff_intersecting`: minus-rigidity is exactly the condition that the code is
  **intersecting** (any two nonzero codewords have intersecting supports). (The relevant
  condition is disjointness of supports, not nesting.)
* `card_range_le_of_minusRigid`: for a minus-rigid frame action, `|image| ≤ 2^{wt(w_a)}` for every
  nonzero codeword `w_a` (an intersecting code embeds into every support).
* `L_of_minusRigid_frame`: hence Statement L holds for a minus-rigid frame action as soon as some
  nonzero codeword has weight `wt` with `8 (wt − 1) ≤ c`.

**The key test case** (`simplex_minusRigid_test`). `simplexAction` (Round 60) is a type-zero
minus-rigid action on `E₈` whose image has `e = 3`, so `8 (e − 1) = 16 > 8 = c`: minus-rigid images
do **not** satisfy `e ≤ c/8 + 1` in general, so case (ii) cannot be closed by `L_of_image_rank_le`
alone. Its explicit frame (`simplexFrame`, eight orthogonal roots, index `2`-divisible) and its code
(`simplexCode`, the `[7,3]` simplex code plus a zero coordinate) are checked by `decide +kernel`, and
minus-rigidity is derived a second time from the code (`simplex_minusRigid_via_code`).
-/

open Matrix

namespace B905.LatticeL
namespace R61

open K11 R60

variable {c r : ℕ}

/-! ### The dichotomy -/

section Dichotomy

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

/-- `S_b` acts trivially on `Λ^{−S_a}`. -/
def TrivOnMinus (a b : Fin r → ZMod 2) : Prop := ∀ x ∈ minusLat L a, L.S b *ᵥ x = x

/-- **Minus-rigidity**: no `S_b ≠ 1` acts trivially on any `Λ^{−S_a}` with `S_a ≠ 1`. -/
def MinusRigid : Prop := ∀ a b, L.S a ≠ 1 → L.S b ≠ 1 → ¬ TrivOnMinus L a b

theorem S_eq_of_mul_eq_one {a b : Fin r → ZMod 2} (h : L.S (a + b) = 1) : L.S a = L.S b := by
  rw [L.S_add] at h
  calc L.S a = L.S a * (L.S b * L.S b) := by rw [split_S_sq, Matrix.mul_one]
    _ = (L.S a * L.S b) * L.S b := by rw [Matrix.mul_assoc]
    _ = L.S b := by rw [h, Matrix.one_mul]

/-- If `S_b` and `S_{b'}` agree on `Λ^{−S_a}`, then `S_{b+b'}` is trivial there. -/
theorem trivOnMinus_of_agree (a b b' : Fin r → ZMod 2)
    (h : ∀ x ∈ minusLat L a, L.S b *ᵥ x = L.S b' *ᵥ x) : TrivOnMinus L a (b + b') := by
  intro x hx
  have hy : L.S b' *ᵥ x ∈ minusLat L a := S_mem_minusLat L a b' hx
  rw [L.S_add, ← Matrix.mulVec_mulVec, h _ hy, split_S_S]

/-- Under minus-rigidity, the restriction to `Λ^{−S_a}` (`S_a ≠ 1`) is injective on the image. -/
theorem S_eq_of_agree (hR : MinusRigid L) {a : Fin r → ZMod 2} (ha : L.S a ≠ 1)
    (b b' : Fin r → ZMod 2) (h : ∀ x ∈ minusLat L a, L.S b *ᵥ x = L.S b' *ᵥ x) :
    L.S b = L.S b' := by
  apply S_eq_of_mul_eq_one L
  by_contra hne
  exact hR a (b + b') ha hne (trivOnMinus_of_agree L a b b' h)

/-- **Minus-rigidity = injectivity of every restriction map** `image → Aut(Λ^{−S_a})`. -/
theorem minusRigid_iff_injective : MinusRigid L ↔ ∀ a, L.S a ≠ 1 → ∀ b b',
    (∀ x ∈ minusLat L a, L.S b *ᵥ x = L.S b' *ᵥ x) → L.S b = L.S b' := by
  constructor
  · intro hR a ha b b' h
    exact S_eq_of_agree L hR ha b b' h
  · intro h a b ha hb htriv
    apply hb
    have := h a ha b 0 (fun x hx => by rw [htriv x hx, L.S_zero, Matrix.one_mulVec])
    rw [this, L.S_zero]

/-- **Case (ii): no drop on `Λ^{−S_a}`.** Under minus-rigidity, `|image on Λ^{−S_a}| = |image|`
for every `S_a ≠ 1`. -/
theorem card_imgM_eq_of_minusRigid (hR : MinusRigid L) {a : Fin r → ZMod 2} (ha : L.S a ≠ 1) :
    (imgM L a).card = (imgS L).card := by
  classical
  let f : Matrix (Fin c) (Fin c) ℤ → (minusLat L a → (Fin c → ℤ)) :=
    fun M x => M *ᵥ (x : Fin c → ℤ)
  have himg : imgM L a = (imgS L).image f := by
    rw [imgM, imgS, Finset.image_image]
    rfl
  rw [himg]
  apply Finset.card_image_of_injOn
  intro M hM M' hM' hMM
  obtain ⟨b, -, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hM)
  obtain ⟨b', -, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hM')
  exact S_eq_of_agree L hR ha b b' (fun x hx => congrFun hMM ⟨x, hx⟩)

/-- **The dichotomy.** Either (i) for some `S_a ≠ 1` some `S_b ≠ 1` is trivial on `Λ^{−S_a}`, and
then the image rank drops on both pieces (`e₊ ≤ e − 1`, `e₋ ≤ e − 1`); or (ii) the action is
minus-rigid, the restriction to every `Λ^{−S_a}` is injective (`e₋ = e`) and only the image
modulo `±1` drops. -/
theorem minus_dichotomy :
    (∃ a b, L.S a ≠ 1 ∧ L.S b ≠ 1 ∧ TrivOnMinus L a b ∧
        2 * (imgP L a).card ≤ (imgS L).card ∧ 2 * (imgM L a).card ≤ (imgS L).card) ∨
      (MinusRigid L ∧ ∀ a, L.S a ≠ 1 →
        (imgM L a).card = (imgS L).card ∧ 2 * (projM L a).card ≤ (imgS L).card) := by
  by_cases hR : MinusRigid L
  · exact Or.inr ⟨hR, fun a ha => ⟨card_imgM_eq_of_minusRigid L hR ha,
      card_projM_mul_two_le L a ha⟩⟩
  · left
    simp only [MinusRigid, not_forall, not_not] at hR
    obtain ⟨a, b, ha, hb, htriv⟩ := hR
    exact ⟨a, b, ha, hb, htriv, card_imgP_mul_two_le L a ha,
      card_imgM_mul_two_le_of_trivial L a b hb htriv⟩

end Dichotomy

/-! ### Sign-change images on a frame -/

/-- The sign `(−1)^u` of `u ∈ F₂`. -/
def sgnZ (u : ZMod 2) : ℤ := if u = 0 then 1 else -1

theorem sgnZ_mul (u v : ZMod 2) : sgnZ (u + v) = sgnZ u * sgnZ v := by
  revert u v; decide

theorem sgnZ_inj {u v : ZMod 2} (h : sgnZ u = sgnZ v) : u = v := by
  revert u v; decide

theorem sgnZ_eq_one {u : ZMod 2} : sgnZ u = 1 ↔ u = 0 := by
  revert u; decide

/-- A **sign frame** for a lifted action: linearly independent lattice vectors `f i` spanning the
lattice up to finite index, on which every `S_b` acts by the sign `(−1)^{w_b(i)}`. The map `w` is
the **sign code** of the image. -/
structure SignFrame {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (n : ℕ) where
  f : Fin n → Fin c → ℤ
  w : (Fin r → ZMod 2) → Fin n → ZMod 2
  sign : ∀ b i, L.S b *ᵥ f i = sgnZ (w b i) • f i
  indep : ∀ l : Fin n → ℤ, ∑ i, l i • f i = 0 → l = 0
  span : ∀ x : Fin c → ℤ, ∃ N : ℤ, N ≠ 0 ∧ ∃ l : Fin n → ℤ, N • x = ∑ i, l i • f i

/-- A frame whose sign code has pairwise intersecting nonzero codewords. -/
def Intersecting {r n : ℕ} (w : (Fin r → ZMod 2) → Fin n → ZMod 2) : Prop :=
  ∀ a b, w a ≠ 0 → w b ≠ 0 → ∃ i, w a i ≠ 0 ∧ w b i ≠ 0

section Frame

variable {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} {n : ℕ} (Φ : SignFrame L n)

theorem SignFrame.f_ne_zero (i : Fin n) : Φ.f i ≠ 0 := by
  intro h
  have := Φ.indep (Pi.single i 1) (by
    rw [Finset.sum_eq_single i (fun j _ hj => by simp [hj]) (by simp)]
    simp [h])
  have := congrFun this i
  simp at this

theorem SignFrame.apply_sum (b : Fin r → ZMod 2) (l : Fin n → ℤ) :
    L.S b *ᵥ (∑ i, l i • Φ.f i) = ∑ i, (l i * sgnZ (Φ.w b i)) • Φ.f i := by
  rw [Matrix.mulVec_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [Matrix.mulVec_smul, Φ.sign, smul_smul]

theorem SignFrame.coeff_eq {l l' : Fin n → ℤ} (h : ∑ i, l i • Φ.f i = ∑ i, l' i • Φ.f i) :
    l = l' := by
  have := Φ.indep (l - l') (by
    simp only [Pi.sub_apply, sub_smul, Finset.sum_sub_distrib, h, sub_self])
  exact sub_eq_zero.1 this

theorem smul_cancel_vec {N : ℤ} (hN : N ≠ 0) {x y : Fin c → ℤ} (h : N • x = N • y) : x = y :=
  smul_right_injective (Fin c → ℤ) hN h

theorem smul_vec_cancel {f : Fin c → ℤ} (hf : f ≠ 0) {s t : ℤ} (h : s • f = t • f) : s = t :=
  smul_left_injective ℤ hf h

/-- **`S_b = 1` iff its codeword is zero.** -/
theorem SignFrame.S_eq_one_iff (b : Fin r → ZMod 2) : L.S b = 1 ↔ Φ.w b = 0 := by
  constructor
  · intro h
    funext i
    have := Φ.sign b i
    rw [h, Matrix.one_mulVec] at this
    have h1 : sgnZ (Φ.w b i) = 1 :=
      (smul_vec_cancel (Φ.f_ne_zero i) (by rw [one_smul]; exact this)).symm
    exact sgnZ_eq_one.1 h1
  · intro h
    have hx : ∀ x, L.S b *ᵥ x = x := by
      intro x
      obtain ⟨N, hN, l, hl⟩ := Φ.span x
      apply smul_cancel_vec hN
      rw [← Matrix.mulVec_smul, hl, Φ.apply_sum]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      rw [h, Pi.zero_apply, show sgnZ 0 = 1 from rfl, mul_one]
    ext i j
    have := congrFun (hx (Pi.single j 1)) i
    rw [Matrix.mulVec_single_one] at this
    simpa [Matrix.one_apply, Pi.single_apply, eq_comm] using this

/-- **The sign code is linear.** -/
theorem SignFrame.w_add (b b' : Fin r → ZMod 2) : Φ.w (b + b') = Φ.w b + Φ.w b' := by
  funext i
  have h1 := Φ.sign (b + b') i
  rw [L.S_add, ← Matrix.mulVec_mulVec, Φ.sign, Matrix.mulVec_smul, Φ.sign, smul_smul] at h1
  have h2 := smul_vec_cancel (Φ.f_ne_zero i) h1
  apply sgnZ_inj
  rw [Pi.add_apply, sgnZ_mul, ← h2, mul_comm]

theorem SignFrame.w_eq_of_S_eq {b b' : Fin r → ZMod 2} (h : L.S b = L.S b') : Φ.w b = Φ.w b' := by
  funext i
  have h1 := Φ.sign b i
  rw [h, Φ.sign] at h1
  exact sgnZ_inj (smul_vec_cancel (Φ.f_ne_zero i) h1).symm

/-- **Triviality on `Λ^{−S_a}` = disjoint supports.** -/
theorem SignFrame.trivOnMinus_iff (a b : Fin r → ZMod 2) :
    TrivOnMinus L a b ↔ ∀ i, Φ.w a i ≠ 0 → Φ.w b i = 0 := by
  constructor
  · intro h i hai
    have hmem : Φ.f i ∈ minusLat L a := by
      rw [mem_minusLat, Φ.sign, show sgnZ (Φ.w a i) = -1 by simp [sgnZ, hai], neg_one_smul]
    have h1 := h _ hmem
    rw [Φ.sign] at h1
    have h2 : sgnZ (Φ.w b i) = 1 :=
      smul_vec_cancel (Φ.f_ne_zero i) (by rw [one_smul]; exact h1)
    exact sgnZ_eq_one.1 h2
  · intro h x hx
    obtain ⟨N, hN, l, hl⟩ := Φ.span x
    rw [mem_minusLat] at hx
    have hneg : L.S a *ᵥ (N • x) = -(N • x) := by rw [Matrix.mulVec_smul, hx, smul_neg]
    rw [hl, Φ.apply_sum, ← Finset.sum_neg_distrib] at hneg
    have hc := Φ.coeff_eq (l := fun i => l i * sgnZ (Φ.w a i)) (l' := fun i => -l i)
      (by rw [hneg]; exact Finset.sum_congr rfl (fun i _ => by rw [neg_smul]))
    apply smul_cancel_vec hN
    rw [← Matrix.mulVec_smul, hl, Φ.apply_sum]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    have hci := congrFun hc i
    try simp only at hci
    by_cases hai : Φ.w a i = 0
    · rw [hai, show sgnZ 0 = 1 from rfl, mul_one] at hci
      have : l i = 0 := by omega
      rw [this, zero_mul]
    · rw [h i hai, show sgnZ 0 = 1 from rfl, mul_one]

/-- **Minus-rigidity = the sign code is intersecting.** -/
theorem SignFrame.minusRigid_iff_intersecting : MinusRigid L ↔ Intersecting Φ.w := by
  constructor
  · intro hR a b ha hb
    by_contra hcon
    push_neg at hcon
    exact hR a b (fun h => ha ((Φ.S_eq_one_iff a).1 h)) (fun h => hb ((Φ.S_eq_one_iff b).1 h))
      ((Φ.trivOnMinus_iff a b).2 hcon)
  · intro hI a b ha hb htriv
    obtain ⟨i, hai, hbi⟩ := hI a b (fun h => ha ((Φ.S_eq_one_iff a).2 h))
      (fun h => hb ((Φ.S_eq_one_iff b).2 h))
    exact hbi ((Φ.trivOnMinus_iff a b).1 htriv i hai)

/-- A factorisation bound for images of finite types. -/
theorem card_image_le_of_factor {α β γ : Type*} [Fintype α] [DecidableEq β] [DecidableEq γ]
    (S : α → β) (g : α → γ) (h : ∀ x y, g x = g y → S x = S y) :
    (Finset.univ.image S).card ≤ (Finset.univ.image g).card := by
  classical
  have e1 : Finset.univ.image S = (Finset.univ.image (fun x => (g x, S x))).image Prod.snd := by
    rw [Finset.image_image]; rfl
  have e2 : Finset.univ.image g = (Finset.univ.image (fun x => (g x, S x))).image Prod.fst := by
    rw [Finset.image_image]; rfl
  rw [e1, e2]
  refine Finset.card_image_le.trans (le_of_eq (Finset.card_image_of_injOn ?_).symm)
  intro p hp q hq hpq
  obtain ⟨x, -, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hp)
  obtain ⟨y, -, rfl⟩ := Finset.mem_image.1 (Finset.mem_coe.1 hq)
  simp only at hpq
  rw [hpq, h x y hpq]

/-- **An intersecting code embeds into every support**: for a minus-rigid frame action and every
nonzero codeword `w_a`, `|image| ≤ 2^{wt(w_a)}`. -/
theorem SignFrame.card_range_le_of_minusRigid (hR : MinusRigid L) {a : Fin r → ZMod 2}
    (ha : Φ.w a ≠ 0) :
    Nat.card (Set.range L.S) ≤ 2 ^ (Finset.univ.filter (fun i => Φ.w a i ≠ 0)).card := by
  classical
  have hSa : L.S a ≠ 1 := fun h => ha ((Φ.S_eq_one_iff a).1 h)
  let g : (Fin r → ZMod 2) → ({i // Φ.w a i ≠ 0} → ZMod 2) := fun b i => Φ.w b i
  have hfac : ∀ b b', g b = g b' → L.S b = L.S b' := by
    intro b b' hg
    apply S_eq_of_mul_eq_one L
    by_contra hne
    apply hR a (b + b') hSa hne
    rw [Φ.trivOnMinus_iff]
    intro i hai
    have := congrFun hg ⟨i, hai⟩
    simp only [g] at this
    rw [Φ.w_add, Pi.add_apply, this]
    exact CharTwo.add_self_eq_zero _
  rw [← card_imgS, imgS]
  refine (card_image_le_of_factor L.S g hfac).trans ?_
  refine (Finset.card_le_univ _).trans ?_
  rw [Fintype.card_fun, ZMod.card, Fintype.card_subtype]

/-- **Statement L for minus-rigid frame actions with a light codeword**: if some nonzero codeword
has weight `wt` with `8 (wt − 1) ≤ c`, then `8 r ≤ 5 c`. -/
theorem L_of_minusRigid_frame (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (Φ : SignFrame L n) (hR : MinusRigid L)
    (a : Fin r → ZMod 2) (ha : Φ.w a ≠ 0)
    (hwt : 8 * ((Finset.univ.filter (fun i => Φ.w a i ≠ 0)).card - 1) ≤ c) :
    8 * r ≤ 5 * c :=
  R59.L_of_image_rank_le _ h8 hwt Γ L F hT (Φ.card_range_le_of_minusRigid hR ha)

/-- Building a sign frame from integral matrices: rows `Fm` (the `f i`) and `P` with
`Fm P = N·1`, `P Fm = N·1`, `N ≠ 0`. -/
def SignFrame.ofMatrices (Fm : Matrix (Fin n) (Fin c) ℤ) (P : Matrix (Fin c) (Fin n) ℤ) (N : ℤ)
    (hN : N ≠ 0) (h1 : Fm * P = N • (1 : Matrix (Fin n) (Fin n) ℤ))
    (h2 : P * Fm = N • (1 : Matrix (Fin c) (Fin c) ℤ))
    (w : (Fin r → ZMod 2) → Fin n → ZMod 2)
    (hsign : ∀ b i, L.S b *ᵥ Fm i = sgnZ (w b i) • Fm i) : SignFrame L n where
  f := fun i => Fm i
  w := w
  sign := hsign
  indep := by
    intro l hl
    have hv : Matrix.vecMul l Fm = 0 := by
      rw [← hl]; funext j
      simp [Matrix.vecMul, dotProduct, Finset.sum_apply, mul_comm]
    have : Matrix.vecMul l (Fm * P) = 0 := by
      rw [← Matrix.vecMul_vecMul, hv, Matrix.zero_vecMul]
    rw [h1, Matrix.vecMul_smul, Matrix.vecMul_one] at this
    funext i
    have := congrFun this i
    simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply, mul_eq_zero] at this
    exact this.resolve_left hN
  span := by
    intro x
    refine ⟨N, hN, Matrix.vecMul x P, ?_⟩
    have : Matrix.vecMul (Matrix.vecMul x P) Fm = N • x := by
      rw [Matrix.vecMul_vecMul, h2, Matrix.vecMul_smul, Matrix.vecMul_one]
    rw [← this]; funext j
    simp [Matrix.vecMul, dotProduct, Finset.sum_apply, mul_comm]

end Frame

/-! ### The key test case: `simplexAction` -/

/-- Eight mutually orthogonal roots of `E₈` (rows, in the coordinates of `E8Data`). -/
def simplexFrameM : Matrix (Fin 8) (Fin 8) ℤ :=
  !![-2, -3, -4, -6, -5, -4, -3, -2;
    -2, -2, -3, -4, -3, -2, -1, 0;
    0, -1, -1, -2, -2, -2, -1, 0;
    0, -1, -1, -2, -1, 0, 0, 0;
    0, -1, 0, 0, 0, 0, 0, 0;
    0, 0, -1, 0, 0, 0, 0, 0;
    0, 0, 0, 0, -1, 0, 0, 0;
    0, 0, 0, 0, 0, 0, -1, 0]

/-- `2 ×` the inverse of `simplexFrameM`. -/
def simplexFrameP : Matrix (Fin 8) (Fin 8) ℤ :=
  !![0, -1, 1, 1, 0, 1, 0, 0;
    0, 0, 0, 0, -2, 0, 0, 0;
    0, 0, 0, 0, 0, -2, 0, 0;
    0, 0, 0, -1, 1, 1, 1, 0;
    0, 0, 0, 0, 0, 0, -2, 0;
    0, 0, -1, 1, 0, 0, 1, 1;
    0, 0, 0, 0, 0, 0, 0, -2;
    -1, 1, 1, 0, 0, 0, 0, 1]

/-- The sign code of `simplexAction` on the frame: the `[7,3]` simplex code plus a zero
coordinate. -/
def simplexCode (b : Fin 3 → ZMod 2) : Fin 8 → ZMod 2 := fun i =>
  b 2 * (![1, 0, 1, 1, 1, 0, 0, 0] : Fin 8 → ZMod 2) i +
    b 1 * (![0, 0, 1, 0, 1, 1, 0, 1] : Fin 8 → ZMod 2) i +
    b 0 * (![0, 0, 0, 1, 1, 1, 1, 0] : Fin 8 → ZMod 2) i

theorem simplexFrame_roots : ∀ i j, simplexFrameM i ⬝ᵥ (E8Data.G *ᵥ simplexFrameM j) =
    if i = j then 2 else 0 := by decide +kernel

theorem simplexFrame_h1 : simplexFrameM * simplexFrameP = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
  decide +kernel

theorem simplexFrame_h2 : simplexFrameP * simplexFrameM = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
  decide +kernel

theorem simplexFrame_sign : ∀ b i, simplexAction.S b *ᵥ simplexFrameM i =
    sgnZ (simplexCode b i) • simplexFrameM i := by
  show ∀ b i, S3 b *ᵥ simplexFrameM i = sgnZ (simplexCode b i) • simplexFrameM i
  decide +kernel

/-- The explicit sign frame of `simplexAction`. -/
def simplexFrame : SignFrame simplexAction 8 :=
  SignFrame.ofMatrices simplexFrameM simplexFrameP 2 (by norm_num) simplexFrame_h1 simplexFrame_h2
    simplexCode simplexFrame_sign

/-- The simplex code is intersecting, and every nonzero codeword has weight `4`. -/
theorem simplexCode_intersecting : Intersecting simplexCode := by
  unfold Intersecting; decide

theorem simplexCode_weight : ∀ a : Fin 3 → ZMod 2, a ≠ 0 →
    (Finset.univ.filter (fun i => simplexCode a i ≠ 0)).card = 4 := by decide

/-- Minus-rigidity of `simplexAction`, derived from the code (independently of Round 60's
separating vectors). -/
theorem simplex_minusRigid_via_code : MinusRigid simplexAction :=
  (simplexFrame.minusRigid_iff_intersecting).2 simplexCode_intersecting

theorem simplex_card_range : Nat.card (Set.range simplexAction.S) = 2 ^ 3 := by
  rw [← card_imgS, simplex_card_imgS]; norm_num

/-- **The key test case.** `simplexAction` on `E₈` is a minus-rigid lifted action in which every
nonzero element has type zero (for every fixed-lattice data), and whose image has `2^e = 8`
elements with `8 (e − 1) = 16 > c = 8`. So minus-rigid type-zero images need not satisfy
`e ≤ c/8 + 1`; the frame bound `e ≤ min wt = 4` is the one that holds. Statement L itself holds
here (`8 · 3 ≤ 40`). -/
theorem simplex_minusRigid_test :
    MinusRigid simplexAction ∧ (∀ (F : FixedData simplexAction) a, a ≠ 0 → TypeZero F a) ∧
      Nat.card (Set.range simplexAction.S) = 2 ^ 3 ∧ 8 < 8 * (3 - 1) ∧
      Nat.card (Set.range simplexAction.S) ≤ 2 ^ 4 ∧ 8 * 3 ≤ 5 * 8 := by
  refine ⟨simplex_minusRigid_via_code, fun F a ha => simplexAction_typeZero F a ha,
    simplex_card_range, by norm_num, ?_, by norm_num⟩
  have := simplexFrame.card_range_le_of_minusRigid simplex_minusRigid_via_code
    (a := ![0, 0, 1]) (by decide)
  rwa [show (Finset.univ.filter (fun i => simplexFrame.w ![0, 0, 1] i ≠ 0)).card = 4 from
    simplexCode_weight _ (by decide)] at this

/-- **Minus-rigidity does not bound the image rank by `c/8 + 1`**: there is a minus-rigid action
(even type zero, on `E₈`) with `|image| > 2^{c/8 + 1}`. -/
theorem minusRigid_not_image_bound :
    ¬ ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 3), MinusRigid L →
      Nat.card (Set.range L.S) ≤ 2 ^ (8 / 8 + 1) := by
  intro h
  have := h E8Data simplexAction simplex_minusRigid_via_code
  rw [simplex_card_range] at this
  norm_num at this

end R61
end B905.LatticeL
