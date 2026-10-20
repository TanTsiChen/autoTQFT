import Mathlib


/-!
# Round 34 (part 3): doubly-even self-dual binary codes of length 16

A doubly-even self-dual code of length `16` is encoded by its family of supports
`C : Finset (Finset (Fin 16))` (`DESD C`): `256` words, closed under symmetric difference,
all weights divisible by `4`, and every set meeting all words evenly is a word.

**Classification (`desd_classify`).** Either
* (`D16` type) there is a pairing of the coordinates, given by a permutation `σ`, such that the
  union of any two consecutive pairs `σ{2a, 2a+1, 2a+2, 2a+3}` is a word; or
* (`E8 ⊕ E8` type) there is an `8`-set `S` such that `T ∩ S` is a word for every word `T`
  (so the code splits along `S`).

Proof:
* every two coordinates are balanced (`64` words contain both), so `∑ (|T| choose 2) = 120 · 64`,
  and the weight distribution gives exactly `28` words of weight `4` (tetrads);
* the tetrads through a coordinate `i` pairwise meet exactly in `i` and one further point; such a
  family has at most `7` members, and has `7` members only if it is a *star* (all contain a common
  second point) or a *Fano plane*; since the `16` counts add up to `4 · 28 = 112`, the coordinate
  `0` lies in exactly `7` tetrads;
* a star gives the pairing; a Fano plane gives the `8`-set `S` (its union), and the words inside
  `S` are exactly the sets meeting all lines of the plane evenly.
-/

open Finset Module

namespace B905.LatticeL.R34

/-- A doubly-even self-dual binary code of length `16`, given by its supports. -/
structure DESD (C : Finset (Finset (Fin 16))) : Prop where
  card : C.card = 256
  sd : ∀ T ∈ C, ∀ T' ∈ C, symmDiff T T' ∈ C
  dbl : ∀ T ∈ C, 4 ∣ T.card
  dual : ∀ X : Finset (Fin 16), (∀ T ∈ C, Even (X ∩ T).card) → X ∈ C

lemma card_symmDiff' {α : Type*} [DecidableEq α] (s t : Finset α) :
    (symmDiff s t).card + 2 * (s ∩ t).card = s.card + t.card := by
  have e : symmDiff s t = (s ∪ t) \ (s ∩ t) := by
    ext a; simp only [mem_symmDiff, mem_sdiff, mem_union, mem_inter]; tauto
  rw [e, card_sdiff_of_subset (fun a ha => mem_union.2 (Or.inl (mem_inter.1 ha).1))]
  have h1 := card_union_add_card_inter s t
  have h2 : (s ∩ t).card ≤ (s ∪ t).card :=
    card_le_card (fun a ha => mem_union.2 (Or.inl (mem_inter.1 ha).1))
  omega

lemma symmDiff_symmDiff_cancel {α : Type*} [DecidableEq α] (s t : Finset α) :
    symmDiff (symmDiff s t) t = s := by
  ext a; simp only [mem_symmDiff]; tauto

/-! ### Self-dual codes have `2^(n/2)` words -/

theorem two_finrank_selfdual {n : ℕ} (W : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hW : ∀ v, v ∈ W ↔ ∀ w ∈ W, v ⬝ᵥ w = 0) : 2 * finrank (ZMod 2) W = n := by
  have h1 := Subspace.finrank_add_finrank_dualAnnihilator_eq W
  have h2 : W.dualAnnihilator = W.map (dotProductEquiv (ZMod 2) (Fin n)).toLinearMap := by
    ext φ
    rw [Submodule.mem_dualAnnihilator, Submodule.mem_map]
    constructor
    · intro h
      refine ⟨(dotProductEquiv (ZMod 2) (Fin n)).symm φ, ?_, by simp⟩
      rw [hW]
      intro w hw
      have e : (dotProductEquiv (ZMod 2) (Fin n)).symm φ ⬝ᵥ w = φ w := by
        conv_rhs => rw [← (dotProductEquiv (ZMod 2) (Fin n)).apply_symm_apply φ]
        rfl
      rw [e]; exact h w hw
    · rintro ⟨v, hv, rfl⟩ w hw
      simpa using (hW v).1 hv w hw
  rw [h2, LinearEquiv.finrank_map_eq, finrank_fin_fun] at h1
  omega

/-- Indicator vector of a set of coordinates. -/
def indV {n : ℕ} (T : Finset (Fin n)) : Fin n → ZMod 2 := fun i => if i ∈ T then 1 else 0

/-- Support of a binary vector. -/
def supV {n : ℕ} (v : Fin n → ZMod 2) : Finset (Fin n) := univ.filter (fun i => v i ≠ 0)

lemma zmod2_cases (a : ZMod 2) : a = 0 ∨ a = 1 := by revert a; decide

lemma supV_indV {n : ℕ} (T : Finset (Fin n)) : supV (indV T) = T := by
  ext i; by_cases h : i ∈ T <;> simp [supV, indV, h]

lemma indV_supV {n : ℕ} (v : Fin n → ZMod 2) : indV (supV v) = v := by
  funext i; rcases zmod2_cases (v i) with h | h <;> simp [supV, indV, h]

lemma supV_add {n : ℕ} (v w : Fin n → ZMod 2) : supV (v + w) = symmDiff (supV v) (supV w) := by
  ext i
  simp only [supV, mem_filter, mem_univ, true_and, mem_symmDiff, Pi.add_apply]
  rcases zmod2_cases (v i) with h | h <;> rcases zmod2_cases (w i) with h' | h' <;>
    simp [h, h', show (1 : ZMod 2) + 1 = 0 from rfl]

lemma indV_dot {n : ℕ} (T T' : Finset (Fin n)) : indV T ⬝ᵥ indV T' = ((T ∩ T').card : ZMod 2) := by
  rw [dotProduct, card_eq_sum_ones, Nat.cast_sum, ← sum_filter_add_sum_filter_not univ (· ∈ T ∩ T')]
  rw [sum_eq_zero (s := univ.filter (fun i => ¬ i ∈ T ∩ T'))]
  · rw [add_zero, filter_mem_eq_inter, univ_inter]
    apply sum_congr rfl
    intro i hi
    rw [mem_inter] at hi
    simp [indV, hi.1, hi.2]
  · intro i hi
    rw [mem_filter, mem_inter] at hi
    by_cases h1 : i ∈ T <;> by_cases h2 : i ∈ T' <;> simp_all [indV]

theorem card_selfdual_code (C : Finset (Finset (Fin 16)))
    (sd : ∀ T ∈ C, ∀ T' ∈ C, symmDiff T T' ∈ C) (emp : (∅ : Finset (Fin 16)) ∈ C)
    (orth : ∀ T ∈ C, ∀ T' ∈ C, Even (T ∩ T').card)
    (dual : ∀ X : Finset (Fin 16), (∀ T ∈ C, Even (X ∩ T).card) → X ∈ C) : C.card = 256 := by
  classical
  let W : Submodule (ZMod 2) (Fin 16 → ZMod 2) :=
    { carrier := {v | supV v ∈ C}
      add_mem' := fun {v w} hv hw => by
        simp only [Set.mem_setOf_eq] at hv hw ⊢
        rw [supV_add]; exact sd _ hv _ hw
      zero_mem' := by
        simp only [Set.mem_setOf_eq]
        rw [show supV (0 : Fin 16 → ZMod 2) = ∅ by ext i; simp [supV]]; exact emp
      smul_mem' := fun c v hv => by
        simp only [Set.mem_setOf_eq] at hv ⊢
        rcases zmod2_cases c with rfl | rfl
        · rw [show supV ((0 : ZMod 2) • v) = ∅ by ext i; simp [supV]]; exact emp
        · simpa using hv }
  have hmem : ∀ v, v ∈ W ↔ supV v ∈ C := fun v => Iff.rfl
  have hW : ∀ v, v ∈ W ↔ ∀ w ∈ W, v ⬝ᵥ w = 0 := by
    intro v
    constructor
    · intro hv w hw
      rw [hmem] at hv hw
      rw [← indV_supV v, ← indV_supV w, indV_dot, ZMod.natCast_eq_zero_iff_even]
      exact orth _ hv _ hw
    · intro h
      rw [hmem]
      apply dual
      intro T hT
      have := h (indV T) (by rw [hmem, supV_indV]; exact hT)
      rwa [← indV_supV v, indV_dot, ZMod.natCast_eq_zero_iff_even] at this
  have hfr := two_finrank_selfdual W hW
  have hcard : Fintype.card W = 256 := by
    rw [card_eq_pow_finrank (K := ZMod 2), ZMod.card]
    rw [show finrank (ZMod 2) W = 8 by omega]; rfl
  rw [← hcard, Fintype.card_subtype]
  apply card_bij (fun T _ => indV T)
  · intro T hT; rw [mem_filter]; exact ⟨mem_univ _, by rw [hmem, supV_indV]; exact hT⟩
  · intro T₁ _ T₂ _ he
    have := congrArg supV he
    rwa [supV_indV, supV_indV] at this
  · intro v hv
    rw [mem_filter] at hv
    exact ⟨supV v, hv.2, indV_supV v⟩


variable {C : Finset (Finset (Fin 16))}

namespace DESD

lemma empty_mem (h : DESD C) : (∅ : Finset (Fin 16)) ∈ C :=
  h.dual ∅ (fun T _ => by simp)

lemma univ_mem (h : DESD C) : (univ : Finset (Fin 16)) ∈ C :=
  h.dual univ (fun T hT => by
    rw [univ_inter]
    obtain ⟨k, hk⟩ := h.dbl T hT
    exact ⟨2 * k, by omega⟩)

lemma inter_even (h : DESD C) {T T' : Finset (Fin 16)} (hT : T ∈ C) (hT' : T' ∈ C) :
    Even (T ∩ T').card := by
  have h1 := h.dbl _ (h.sd T hT T' hT')
  have h2 := h.dbl T hT
  have h3 := h.dbl T' hT'
  have := card_symmDiff' T T'
  obtain ⟨a, ha⟩ := h1; obtain ⟨b, hb⟩ := h2; obtain ⟨c, hc⟩ := h3
  exact ⟨b + c - a, by omega⟩

/-- A translation `T ↦ T ∆ U` by a word is a bijection of the code. -/
lemma card_filter_translate (h : DESD C) {U : Finset (Fin 16)} (hU : U ∈ C)
    (p q : Finset (Fin 16) → Prop) [DecidablePred p] [DecidablePred q]
    (hpq : ∀ T, p T ↔ q (symmDiff T U)) :
    (C.filter p).card = (C.filter q).card := by
  apply card_bij (fun T _ => symmDiff T U)
  · intro T hT
    rw [mem_filter] at hT ⊢
    exact ⟨h.sd T hT.1 U hU, (hpq T).1 hT.2⟩
  · intro T₁ _ T₂ _ he
    have := congrArg (fun X => symmDiff X U) he
    simpa only [symmDiff_symmDiff_cancel] using this
  · intro T' hT'
    rw [mem_filter] at hT'
    refine ⟨symmDiff T' U, ?_, symmDiff_symmDiff_cancel T' U⟩
    rw [mem_filter]
    refine ⟨h.sd T' hT'.1 U hU, ?_⟩
    rw [hpq, symmDiff_symmDiff_cancel]
    exact hT'.2

/-- Two coordinates are separated by some word. -/
lemma exists_sep (h : DESD C) {i j : Fin 16} (hij : i ≠ j) :
    ∃ T ∈ C, i ∈ T ∧ j ∉ T := by
  by_contra hno
  push_neg at hno
  by_cases hb : ∃ T ∈ C, j ∈ T ∧ i ∉ T
  · obtain ⟨Tb, hTb, hjb, hib⟩ := hb
    -- no word contains `i`
    have hnoi : ∀ T ∈ C, i ∉ T := by
      intro T hT hiT
      have hjT := hno T hT hiT
      have := hno _ (h.sd T hT Tb hTb) (by rw [mem_symmDiff]; exact Or.inl ⟨hiT, hib⟩)
      rw [mem_symmDiff] at this
      tauto
    have hmem := h.dual {i} (fun T hT => by
      rw [show ({i} : Finset (Fin 16)) ∩ T = ∅ by
        ext a; simp only [mem_inter, mem_singleton, notMem_empty, iff_false, not_and]
        intro ha; subst ha; exact hnoi T hT]
      simp)
    have := h.dbl _ hmem
    simp at this
  · push_neg at hb
    have hmem := h.dual {i, j} (fun T hT => by
      by_cases hiT : i ∈ T
      · have hjT := hno T hT hiT
        rw [show ({i, j} : Finset (Fin 16)) ∩ T = {i, j} by
          ext a; simp only [mem_inter, mem_insert, mem_singleton]
          constructor
          · tauto
          · rintro (rfl | rfl) <;> tauto]
        rw [card_pair hij]; exact even_two
      · have hjT : j ∉ T := fun hj => hiT (hb T hT hj)
        rw [show ({i, j} : Finset (Fin 16)) ∩ T = ∅ by
          ext a; simp only [mem_inter, mem_insert, mem_singleton, notMem_empty, iff_false]
          rintro ⟨rfl | rfl, h⟩ <;> contradiction]
        simp)
    have := h.dbl _ hmem
    rw [card_pair hij] at this
    norm_num at this

/-- **Balance**: exactly `64` words contain two given coordinates. -/
lemma card_pair_mem (h : DESD C) {i j : Fin 16} (hij : i ≠ j) :
    (C.filter (fun T => i ∈ T ∧ j ∈ T)).card = 64 := by
  obtain ⟨Ta, hTa, hia, hja⟩ := h.exists_sep hij
  obtain ⟨Tb, hTb, hjb, hib⟩ := h.exists_sep hij.symm
  have e10 : (C.filter (fun T => i ∉ T ∧ j ∉ T)).card = (C.filter (fun T => i ∈ T ∧ j ∉ T)).card :=
    h.card_filter_translate hTa _ _ (fun T => by simp only [mem_symmDiff]; tauto)
  have e01 : (C.filter (fun T => i ∉ T ∧ j ∉ T)).card = (C.filter (fun T => i ∉ T ∧ j ∈ T)).card :=
    h.card_filter_translate hTb _ _ (fun T => by simp only [mem_symmDiff]; tauto)
  have e11 : (C.filter (fun T => i ∉ T ∧ j ∉ T)).card = (C.filter (fun T => i ∈ T ∧ j ∈ T)).card :=
    h.card_filter_translate (h.sd Ta hTa Tb hTb) _ _ (fun T => by simp only [mem_symmDiff]; tauto)
  have hsplit : C.card = (C.filter (fun T => i ∈ T ∧ j ∈ T)).card +
      (C.filter (fun T => i ∈ T ∧ j ∉ T)).card + (C.filter (fun T => i ∉ T ∧ j ∈ T)).card +
      (C.filter (fun T => i ∉ T ∧ j ∉ T)).card := by
    rw [← card_filter_add_card_filter_not (s := C) (fun T => i ∈ T),
      ← card_filter_add_card_filter_not (s := C.filter (fun T => i ∈ T)) (fun T => j ∈ T),
      ← card_filter_add_card_filter_not (s := C.filter (fun T => ¬ i ∈ T)) (fun T => j ∈ T)]
    simp only [filter_filter]
    ring
  rw [h.card] at hsplit
  omega


/-- Double counting of pairs: `∑ (|T| choose 2) = 120 · 64`. -/
lemma sum_choose_two (h : DESD C) : ∑ T ∈ C, T.card.choose 2 = 7680 := by
  have e1 : ∀ T : Finset (Fin 16), T.card.choose 2 =
      ∑ p ∈ (univ : Finset (Fin 16)).powersetCard 2, if p ⊆ T then 1 else 0 := by
    intro T
    rw [sum_boole, ← card_powersetCard]
    congr 1
    ext p
    simp only [mem_powersetCard, mem_filter, subset_univ, true_and]
    tauto
  simp only [e1]
  rw [sum_comm]
  have e2 : ∀ p ∈ (univ : Finset (Fin 16)).powersetCard 2,
      (∑ T ∈ C, if p ⊆ T then 1 else 0) = 64 := by
    intro p hp
    rw [mem_powersetCard] at hp
    obtain ⟨i, j, hij, rfl⟩ := card_eq_two.1 hp.2
    rw [sum_boole, ← h.card_pair_mem hij]
    simp only [insert_subset_iff, singleton_subset_iff, Nat.cast_id]
  rw [sum_congr rfl e2, sum_const, card_powersetCard, card_univ, Fintype.card_fin]
  rfl

lemma card_symmDiff_univ (T : Finset (Fin 16)) : (symmDiff T univ).card = 16 - T.card := by
  have := card_symmDiff' T univ
  rw [inter_univ, card_univ, Fintype.card_fin] at this
  have := card_le_univ T
  rw [Fintype.card_fin] at this
  omega

/-- **There are exactly 28 tetrads.** -/
lemma card_tetrads (h : DESD C) : (C.filter (fun T => T.card = 4)).card = 28 := by
  have hw : ∀ T ∈ C, T.card = 0 ∨ T.card = 4 ∨ T.card = 8 ∨ T.card = 12 ∨ T.card = 16 := by
    intro T hT
    have h1 := h.dbl T hT
    have h2 := card_le_univ T
    rw [Fintype.card_fin] at h2
    omega
  have hid : ∀ T ∈ C, T.card.choose 2 + (22 * (if T.card = 4 then 1 else 0) +
      28 * (if T.card = 0 then 1 else 0)) =
      28 + (38 * (if T.card = 12 then 1 else 0) + 92 * (if T.card = 16 then 1 else 0)) := by
    intro T hT
    rcases hw T hT with h0 | h0 | h0 | h0 | h0 <;> rw [h0] <;> decide
  have hsum := sum_congr rfl hid
  rw [sum_add_distrib, sum_add_distrib, sum_add_distrib, sum_add_distrib, ← mul_sum, ← mul_sum,
    ← mul_sum, ← mul_sum, sum_boole, sum_boole, sum_boole, sum_boole, sum_const, h.card,
    h.sum_choose_two] at hsum
  have hA0 : (C.filter (fun T => T.card = 0)).card = 1 := by
    rw [card_eq_one]
    refine ⟨∅, ?_⟩
    ext T
    simp only [mem_filter, card_eq_zero, mem_singleton]
    constructor
    · exact fun h' => h'.2
    · rintro rfl; exact ⟨h.empty_mem, rfl⟩
  have hA16 : (C.filter (fun T => T.card = 16)).card = 1 := by
    rw [card_eq_one]
    refine ⟨univ, ?_⟩
    ext T
    simp only [mem_filter, mem_singleton]
    constructor
    · intro h'
      exact eq_univ_of_card T (by rw [h'.2, Fintype.card_fin])
    · rintro rfl; exact ⟨h.univ_mem, by simp⟩
  have hA12 : (C.filter (fun T => T.card = 12)).card = (C.filter (fun T => T.card = 4)).card :=
    h.card_filter_translate h.univ_mem _ _ (fun T => by
      rw [card_symmDiff_univ]
      have := card_le_univ T
      rw [Fintype.card_fin] at this
      omega)
  simp only [Nat.cast_id, smul_eq_mul] at hsum
  rw [hA0, hA16, hA12] at hsum
  omega

/-- Constructor without the cardinality field (it follows from self-duality). -/
lemma of_sd (sd : ∀ T ∈ C, ∀ T' ∈ C, symmDiff T T' ∈ C) (emp : (∅ : Finset (Fin 16)) ∈ C)
    (dbl : ∀ T ∈ C, 4 ∣ T.card)
    (dual : ∀ X : Finset (Fin 16), (∀ T ∈ C, Even (X ∩ T).card) → X ∈ C) : DESD C := by
  have orth : ∀ T ∈ C, ∀ T' ∈ C, Even (T ∩ T').card := by
    intro T hT T' hT'
    have h1 := dbl _ (sd T hT T' hT')
    have h2 := dbl T hT
    have h3 := dbl T' hT'
    have := card_symmDiff' T T'
    obtain ⟨a, ha⟩ := h1; obtain ⟨b, hb⟩ := h2; obtain ⟨c, hc⟩ := h3
    exact ⟨b + c - a, by omega⟩
  exact ⟨card_selfdual_code C sd emp orth dual, sd, dbl, dual⟩

end DESD

/-! ### Pencils of tetrads -/

/-- A chosen element of a (nonempty) set. -/
def pick (X : Finset (Fin 16)) : Fin 16 := if h : X.Nonempty then X.min' h else 0

lemma pick_mem {X : Finset (Fin 16)} (h : X.Nonempty) : pick X ∈ X := by
  unfold pick; rw [dif_pos h]; exact min'_mem _ _

/-- A *pencil* through `i`: `4`-sets containing `i`, any two meeting in exactly two points. -/
def IsPencil (F : Finset (Finset (Fin 16))) (i : Fin 16) : Prop :=
  (∀ A ∈ F, A.card = 4 ∧ i ∈ A) ∧ (∀ A ∈ F, ∀ B ∈ F, A ≠ B → (A ∩ B).card = 2)

lemma three_le_card {X : Finset (Fin 16)} {a b c : Fin 16} (ha : a ∈ X) (hb : b ∈ X) (hc : c ∈ X)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c) : 3 ≤ X.card := by
  have : ({a, b, c} : Finset (Fin 16)) ⊆ X := by
    intro x hx; simp only [mem_insert, mem_singleton] at hx; rcases hx with rfl | rfl | rfl <;> assumption
  have h3 : ({a, b, c} : Finset (Fin 16)).card = 3 := card_eq_three.2 ⟨a, b, c, hab, hac, hbc, rfl⟩
  exact h3 ▸ card_le_card this

/-- Lines of a pencil through `j ∉ A` inject into `A \ {i}`. -/
lemma pencil_inj {F : Finset (Finset (Fin 16))} {i j : Fin 16} (hF : IsPencil F i) (hji : j ≠ i)
    {A : Finset (Fin 16)} (hA : A ∈ F) (hjA : j ∉ A) :
    (∀ B ∈ F.filter (j ∈ ·), pick ((A ∩ B).erase i) ∈ A.erase i ∧
        pick ((A ∩ B).erase i) ∈ B) ∧
      Set.InjOn (fun B => pick ((A ∩ B).erase i)) (F.filter (j ∈ ·) : Set (Finset (Fin 16))) := by
  have hne : ∀ B ∈ F.filter (j ∈ ·), ((A ∩ B).erase i).Nonempty := by
    intro B hB
    rw [mem_filter] at hB
    have hAB : A ≠ B := fun h => hjA (h ▸ hB.2)
    have h2 := hF.2 A hA B hB.1 hAB
    rw [← card_pos, card_erase_of_mem (mem_inter.2 ⟨(hF.1 A hA).2, (hF.1 B hB.1).2⟩), h2]
    norm_num
  have hmem : ∀ B ∈ F.filter (j ∈ ·), pick ((A ∩ B).erase i) ∈ A.erase i ∧
      pick ((A ∩ B).erase i) ∈ B := by
    intro B hB
    have := pick_mem (hne B hB)
    rw [mem_erase, mem_inter] at this
    exact ⟨mem_erase.2 ⟨this.1, this.2.1⟩, this.2.2⟩
  refine ⟨hmem, ?_⟩
  intro B hB B' hB' he
  by_contra hBB
  simp only [coe_filter, Set.mem_setOf_eq] at hB hB'
  have m1 := hmem B (mem_filter.2 hB)
  have m2 := hmem B' (mem_filter.2 hB')
  try simp only at he
  rw [← he] at m2
  set x := pick ((A ∩ B).erase i)
  have h2 := hF.2 B hB.1 B' hB'.1 hBB
  have hxi : x ≠ i := (mem_erase.1 m1.1).1
  have hxj : x ≠ j := fun h => hjA (h ▸ (mem_erase.1 m1.1).2)
  have := three_le_card (X := B ∩ B') (mem_inter.2 ⟨(hF.1 B hB.1).2, (hF.1 B' hB'.1).2⟩)
    (mem_inter.2 ⟨hB.2, hB'.2⟩) (mem_inter.2 ⟨m1.2, m2.2⟩) hji.symm hxi.symm hxj.symm
  omega

lemma pencil_deg_le {F : Finset (Finset (Fin 16))} {i j : Fin 16} (hF : IsPencil F i) (hji : j ≠ i)
    {A : Finset (Fin 16)} (hA : A ∈ F) (hjA : j ∉ A) : (F.filter (j ∈ ·)).card ≤ 3 := by
  obtain ⟨hmem, hinj⟩ := pencil_inj hF hji hA hjA
  have := card_le_card_of_injOn _ (fun B hB => (hmem B hB).1) hinj
  rwa [card_erase_of_mem (hF.1 A hA).2, (hF.1 A hA).1] at this

lemma pencil_cover {F : Finset (Finset (Fin 16))} {i j : Fin 16} (hF : IsPencil F i) (hji : j ≠ i)
    {A : Finset (Fin 16)} (hA : A ∈ F) (hjA : j ∉ A) (h3 : (F.filter (j ∈ ·)).card = 3)
    {x : Fin 16} (hx : x ∈ A.erase i) : ∃ B ∈ F, j ∈ B ∧ x ∈ B := by
  obtain ⟨hmem, hinj⟩ := pencil_inj hF hji hA hjA
  have hsub : (F.filter (j ∈ ·)).image (fun B => pick ((A ∩ B).erase i)) ⊆ A.erase i := by
    intro y hy
    obtain ⟨B, hB, rfl⟩ := mem_image.1 hy
    exact (hmem B hB).1
  have heq := eq_of_subset_of_card_le hsub (by
    rw [card_image_of_injOn hinj, h3, card_erase_of_mem (hF.1 A hA).2, (hF.1 A hA).1])
  rw [← heq] at hx
  obtain ⟨B, hB, rfl⟩ := mem_image.1 hx
  exact ⟨B, (mem_filter.1 hB).1, (mem_filter.1 hB).2, (hmem B hB).2⟩

lemma pencil_star_or_low {F : Finset (Finset (Fin 16))} {i : Fin 16} (hF : IsPencil F i) :
    (∃ p, p ≠ i ∧ ∀ A ∈ F, p ∈ A) ∨ (∀ j, j ≠ i → (F.filter (j ∈ ·)).card ≤ 3) := by
  by_cases h : ∃ p, p ≠ i ∧ ∀ A ∈ F, p ∈ A
  · exact Or.inl h
  · right
    intro j hj
    push_neg at h
    obtain ⟨A, hA, hjA⟩ := h j hj
    exact pencil_deg_le hF hj hA hjA

lemma pencil_star_disj {F : Finset (Finset (Fin 16))} {i p : Fin 16} (hF : IsPencil F i)
    (hp : p ≠ i) (hpF : ∀ A ∈ F, p ∈ A) {A B : Finset (Fin 16)} (hA : A ∈ F) (hB : B ∈ F)
    (hAB : A ≠ B) : Disjoint ((A.erase i).erase p) ((B.erase i).erase p) := by
  rw [disjoint_left]
  intro x hxA hxB
  simp only [mem_erase] at hxA hxB
  have := three_le_card (X := A ∩ B) (mem_inter.2 ⟨(hF.1 A hA).2, (hF.1 B hB).2⟩)
    (mem_inter.2 ⟨hpF A hA, hpF B hB⟩) (mem_inter.2 ⟨hxA.2.2, hxB.2.2⟩) hp.symm
    (Ne.symm hxA.2.1) (Ne.symm hxA.1)
  have h2 := hF.2 A hA B hB hAB
  omega

lemma pencil_star_pair {F : Finset (Finset (Fin 16))} {i p : Fin 16} (hF : IsPencil F i)
    (hp : p ≠ i) (hpF : ∀ A ∈ F, p ∈ A) {A : Finset (Fin 16)} (hA : A ∈ F) :
    ((A.erase i).erase p).card = 2 := by
  rw [card_erase_of_mem (mem_erase.2 ⟨hp, hpF A hA⟩), card_erase_of_mem (hF.1 A hA).2,
    (hF.1 A hA).1]

lemma pencil_star_le {F : Finset (Finset (Fin 16))} {i p : Fin 16} (hF : IsPencil F i)
    (hp : p ≠ i) (hpF : ∀ A ∈ F, p ∈ A) : F.card ≤ 7 := by
  have hcard := card_biUnion (s := F) (t := fun A => (A.erase i).erase p)
    (fun A hA B hB hAB => pencil_star_disj hF hp hpF hA hB hAB)
  rw [sum_congr rfl (fun A hA => pencil_star_pair hF hp hpF hA), sum_const, smul_eq_mul] at hcard
  have hsub : F.biUnion (fun A => (A.erase i).erase p) ⊆ (univ.erase i).erase p := by
    intro x hx
    obtain ⟨A, -, hx⟩ := mem_biUnion.1 hx
    simp only [mem_erase] at hx ⊢
    exact ⟨hx.1, hx.2.1, mem_univ _⟩
  have := card_le_card hsub
  rw [card_erase_of_mem (mem_erase.2 ⟨hp, mem_univ _⟩), card_erase_of_mem (mem_univ _),
    card_univ, Fintype.card_fin] at this
  omega

lemma pencil_low_le {F : Finset (Finset (Fin 16))} {i : Fin 16} (hF : IsPencil F i)
    (hlow : ∀ j, j ≠ i → (F.filter (j ∈ ·)).card ≤ 3) {A : Finset (Fin 16)} (hA : A ∈ F) :
    F.card ≤ 7 ∧ (F.card = 7 → ∀ a ∈ A.erase i, (F.filter (a ∈ ·)).card = 3) := by
  have hsub : F.erase A ⊆ (A.erase i).biUnion (fun a => (F.filter (a ∈ ·)).erase A) := by
    intro B hB
    rw [mem_erase] at hB
    have h2 := hF.2 A hA B hB.2 (Ne.symm hB.1)
    have hne : ((A ∩ B).erase i).Nonempty := by
      rw [← card_pos, card_erase_of_mem (mem_inter.2 ⟨(hF.1 A hA).2, (hF.1 B hB.2).2⟩), h2]
      norm_num
    obtain ⟨a, ha⟩ := hne
    simp only [mem_erase, mem_inter] at ha
    exact mem_biUnion.2 ⟨a, mem_erase.2 ⟨ha.1, ha.2.1⟩,
      mem_erase.2 ⟨hB.1, mem_filter.2 ⟨hB.2, ha.2.2⟩⟩⟩
  have h1 := (card_le_card hsub).trans card_biUnion_le
  have hterm : ∀ a ∈ A.erase i, ((F.filter (a ∈ ·)).erase A).card ≤ 2 := by
    intro a ha
    have hAa : A ∈ F.filter (a ∈ ·) := mem_filter.2 ⟨hA, (mem_erase.1 ha).2⟩
    rw [card_erase_of_mem hAa]
    have := hlow a (mem_erase.1 ha).1
    omega
  have hcA : (A.erase i).card = 3 := by
    rw [card_erase_of_mem (hF.1 A hA).2, (hF.1 A hA).1]
  have h2 := sum_le_card_nsmul _ _ 2 hterm
  rw [hcA, smul_eq_mul] at h2
  rw [card_erase_of_mem hA] at h1
  refine ⟨by omega, fun h7 a ha => ?_⟩
  have hAa : A ∈ F.filter (a ∈ ·) := mem_filter.2 ⟨hA, (mem_erase.1 ha).2⟩
  by_contra hne
  have hlt : ((F.filter (a ∈ ·)).erase A).card ≤ 1 := by
    rw [card_erase_of_mem hAa]
    have := hlow a (mem_erase.1 ha).1
    omega
  rw [← add_sum_erase _ _ ha] at h1
  have h3 := sum_le_card_nsmul ((A.erase i).erase a) _ 2 (fun b hb => hterm b (mem_of_mem_erase hb))
  rw [card_erase_of_mem ha, hcA, smul_eq_mul] at h3
  omega

theorem pencil_le_seven {F : Finset (Finset (Fin 16))} {i : Fin 16} (hF : IsPencil F i) :
    F.card ≤ 7 := by
  rcases pencil_star_or_low hF with ⟨p, hp, hpF⟩ | hlow
  · exact pencil_star_le hF hp hpF
  · rcases F.eq_empty_or_nonempty with h | ⟨A, hA⟩
    · simp [h]
    · exact (pencil_low_le hF hlow hA).1

/-! ### The tetrads through a coordinate -/

lemma sum_card_filter_mem (s : Finset (Finset (Fin 16))) :
    ∑ i, (s.filter (i ∈ ·)).card = ∑ A ∈ s, A.card := by
  simp only [card_filter]
  rw [sum_comm]
  apply sum_congr rfl
  intro A _
  rw [sum_boole, filter_mem_eq_inter, univ_inter, Nat.cast_id]

namespace DESD

/-- The tetrads (words of weight `4`). -/
def tet (C : Finset (Finset (Fin 16))) : Finset (Finset (Fin 16)) := C.filter (fun T => T.card = 4)

lemma tet_pencil (h : DESD C) (i : Fin 16) : IsPencil ((tet C).filter (i ∈ ·)) i := by
  refine ⟨fun A hA => ?_, fun A hA B hB hAB => ?_⟩
  · simp only [tet, mem_filter] at hA
    exact ⟨hA.1.2, hA.2⟩
  · simp only [tet, mem_filter] at hA hB
    obtain ⟨k, hk⟩ := h.inter_even hA.1.1 hB.1.1
    have h1 : 1 ≤ (A ∩ B).card := card_pos.2 ⟨i, mem_inter.2 ⟨hA.2, hB.2⟩⟩
    have h4 : (A ∩ B).card ≤ 4 := hA.1.2 ▸ card_le_card inter_subset_left
    have hne4 : (A ∩ B).card ≠ 4 := by
      intro h4'
      have e1 := eq_of_subset_of_card_le (inter_subset_left (s₁ := A) (s₂ := B)) (by omega)
      have e2 := eq_of_subset_of_card_le (inter_subset_right (s₁ := A) (s₂ := B)) (by omega)
      exact hAB (e1.symm.trans e2)
    omega

lemma sum_tet (h : DESD C) : ∑ i, ((tet C).filter (i ∈ ·)).card = 112 := by
  rw [sum_card_filter_mem]
  have h4 : ∀ A ∈ tet C, A.card = 4 := fun A hA => (mem_filter.1 hA).2
  rw [sum_congr rfl h4, sum_const, smul_eq_mul]
  rw [show (tet C).card = 28 from h.card_tetrads]

/-- **Every coordinate lies in exactly `7` tetrads.** -/
lemma card_tet_pencil (h : DESD C) (i : Fin 16) : ((tet C).filter (i ∈ ·)).card = 7 := by
  have hle := fun j => pencil_le_seven (h.tet_pencil j)
  have hs := h.sum_tet
  rw [← add_sum_erase _ _ (mem_univ i)] at hs
  have h2 := sum_le_card_nsmul (univ.erase i) (fun j => ((tet C).filter (j ∈ ·)).card) 7
    (fun j _ => hle j)
  rw [card_erase_of_mem (mem_univ _), card_univ, Fintype.card_fin, smul_eq_mul] at h2
  have := hle i
  omega

end DESD

namespace DESD

/-- **The star case**: the tetrads through `0` all contain a second point `p`; then the pairs
`{0, p}` and `A \ {0, p}` (`A` a tetrad through `0`) partition the coordinates, and the union of
any two pairs is a word. -/
lemma star_pairs (h : DESD C) {p : Fin 16} (hp : p ≠ 0)
    (hpF : ∀ A ∈ (tet C).filter (0 ∈ ·), p ∈ A) :
    ∃ P : Fin 8 → Finset (Fin 16), (∀ k, (P k).card = 2) ∧
      (∀ k l, k ≠ l → Disjoint (P k) (P l)) ∧ ∀ k : Fin 7, P k.castSucc ∪ P k.succ ∈ C := by
  set F := (tet C).filter (0 ∈ ·) with hFdef
  have hF := h.tet_pencil 0
  have h7 : F.card = 7 := h.card_tet_pencil 0
  let L : Fin 7 → Finset (Fin 16) := fun k => (F.equivFin.symm (Fin.cast h7.symm k)).1
  have hLmem : ∀ k, L k ∈ F := fun k => (F.equivFin.symm (Fin.cast h7.symm k)).2
  have hLinj : Function.Injective L := by
    intro k l hkl
    have := Subtype.ext hkl
    have := F.equivFin.symm.injective this
    exact Fin.cast_injective _ this
  have hFC : ∀ A ∈ F, A ∈ C := fun A hA => (mem_filter.1 (mem_filter.1 hA).1).1
  let g : Finset (Fin 16) → Finset (Fin 16) := fun A => (A.erase 0).erase p
  have hg0 : ∀ A, 0 ∉ g A := fun A h0 => by simp [g] at h0
  have hgp : ∀ A, p ∉ g A := fun A h0 => by simp [g] at h0
  have memA : ∀ A ∈ F, ∀ x, x ∈ A ↔ x = 0 ∨ x = p ∨ x ∈ g A := by
    intro A hA x
    have h0A := (hF.1 A hA).2
    have hpA := hpF A hA
    simp only [g, mem_erase]
    constructor
    · intro hx; by_cases h0 : x = 0
      · exact Or.inl h0
      · by_cases h1 : x = p
        · exact Or.inr (Or.inl h1)
        · exact Or.inr (Or.inr ⟨h1, h0, hx⟩)
    · rintro (rfl | rfl | ⟨-, -, hx⟩) <;> assumption
  have hsd : ∀ k l, k ≠ l → g (L k) ∪ g (L l) = symmDiff (L k) (L l) := by
    intro k l hkl
    have hd := pencil_star_disj hF hp hpF (hLmem k) (hLmem l) (fun e => hkl (hLinj e))
    ext x
    rw [mem_union, mem_symmDiff, memA _ (hLmem k), memA _ (hLmem l)]
    have : x ∈ g (L k) → x ∉ g (L l) := fun hx => disjoint_left.1 hd hx
    constructor
    · rintro (hx | hx)
      · exact Or.inl ⟨Or.inr (Or.inr hx), fun h' => by
          rcases h' with rfl | rfl | h'
          · exact hg0 _ hx
          · exact hgp _ hx
          · exact this hx h'⟩
      · exact Or.inr ⟨Or.inr (Or.inr hx), fun h' => by
          rcases h' with rfl | rfl | h'
          · exact hg0 _ hx
          · exact hgp _ hx
          · exact this h' hx⟩
    · rintro (⟨hx, hx'⟩ | ⟨hx, hx'⟩)
      · rcases hx with rfl | rfl | hx
        · exact absurd (Or.inl rfl) hx'
        · exact absurd (Or.inr (Or.inl rfl)) hx'
        · exact Or.inl hx
      · rcases hx with rfl | rfl | hx
        · exact absurd (Or.inl rfl) hx'
        · exact absurd (Or.inr (Or.inl rfl)) hx'
        · exact Or.inr hx
  have hunion0 : ∀ k, {0, p} ∪ g (L k) = L k := by
    intro k
    ext x
    rw [mem_union, memA _ (hLmem k), mem_insert, mem_singleton, or_assoc]
  refine ⟨Fin.cons ({0, p} : Finset (Fin 16)) (fun k => g (L k)), ?_, ?_, ?_⟩
  · intro k
    refine Fin.cases ?_ (fun k => ?_) k
    · simp only [Fin.cons_zero]; exact card_pair hp.symm
    · simp only [Fin.cons_succ]; exact pencil_star_pair hF hp hpF (hLmem k)
  · intro k l hkl
    have h0g : ∀ m, Disjoint ({0, p} : Finset (Fin 16)) (g (L m)) := by
      intro m
      rw [disjoint_left]
      intro x hx
      simp only [mem_insert, mem_singleton] at hx
      rcases hx with rfl | rfl
      · exact hg0 _
      · exact hgp _
    induction k using Fin.cases with
    | zero =>
      induction l using Fin.cases with
      | zero => exact absurd rfl hkl
      | succ l => simp only [Fin.cons_zero, Fin.cons_succ]; exact h0g l
    | succ k =>
      induction l using Fin.cases with
      | zero => simp only [Fin.cons_zero, Fin.cons_succ]; exact (h0g k).symm
      | succ l =>
        simp only [Fin.cons_succ]
        exact pencil_star_disj hF hp hpF (hLmem k) (hLmem l)
          (fun e => hkl (congrArg Fin.succ (hLinj e)))
  · intro k
    induction k using Fin.cases with
    | zero =>
      rw [Fin.castSucc_zero, Fin.cons_zero, Fin.cons_succ, hunion0]
      exact hFC _ (hLmem 0)
    | succ k =>
      rw [← Fin.succ_castSucc, Fin.cons_succ, Fin.cons_succ, hsd _ _ (by
        intro e; have := congrArg Fin.val e; simp at this)]
      exact h.sd _ (hFC _ (hLmem _)) _ (hFC _ (hLmem _))

end DESD

lemma even_inter_symmDiff {X A B : Finset (Fin 16)} (hA : Even (X ∩ A).card)
    (hB : Even (X ∩ B).card) : Even (X ∩ symmDiff A B).card := by
  have e : X ∩ symmDiff A B = symmDiff (X ∩ A) (X ∩ B) := by
    ext x; simp only [mem_inter, mem_symmDiff]; tauto
  rw [e]
  have := card_symmDiff' (X ∩ A) (X ∩ B)
  obtain ⟨a, ha⟩ := hA; obtain ⟨b, hb⟩ := hB
  exact ⟨a + b - ((X ∩ A) ∩ (X ∩ B)).card, by omega⟩

lemma card_eq_one_of_inter {X A : Finset (Fin 16)} {u v : Fin 16} (hX : X = {u, v}) (huv : u ≠ v)
    (hu : u ∈ A) (hv : v ∉ A) : ¬ Even (X ∩ A).card := by
  have : X ∩ A = {u} := by
    ext x; rw [hX]; simp only [mem_inter, mem_insert, mem_singleton]
    constructor
    · rintro ⟨rfl | rfl, h⟩
      · rfl
      · exact absurd h hv
    · rintro rfl; exact ⟨Or.inl rfl, hu⟩
  rw [this, card_singleton]; decide

namespace DESD

/-- **The Fano case**: no second point is common to the tetrads through `0`. Then the union `S` of
these tetrads has `8` points and the code splits along `S`. -/
lemma fano_split (h : DESD C)
    (hlow : ∀ j, j ≠ 0 → (((tet C).filter (0 ∈ ·)).filter (j ∈ ·)).card ≤ 3) :
    ∃ S : Finset (Fin 16), S.card = 8 ∧ ∀ T ∈ C, T ∩ S ∈ C := by
  set F := (tet C).filter (0 ∈ ·) with hFdef
  have hF := h.tet_pencil 0
  have h7 : F.card = 7 := h.card_tet_pencil 0
  have hFC : ∀ A ∈ F, A ∈ C := fun A hA => (mem_filter.1 (mem_filter.1 hA).1).1
  have deg3 : ∀ u, u ≠ 0 → (∃ A ∈ F, u ∈ A) → (F.filter (u ∈ ·)).card = 3 := by
    rintro u hu ⟨A, hA, huA⟩
    exact (pencil_low_le hF hlow hA).2 h7 u (mem_erase.2 ⟨hu, huA⟩)
  have cover : ∀ u v, u ≠ 0 → v ≠ 0 → (∃ A ∈ F, u ∈ A) → (∃ A ∈ F, v ∈ A) →
      ∃ B ∈ F, u ∈ B ∧ v ∈ B := by
    rintro u v hu hv hu' ⟨A, hA, hvA⟩
    by_cases huA : u ∈ A
    · exact ⟨A, hA, huA, hvA⟩
    · exact pencil_cover hF hu hA huA (deg3 u hu hu') (mem_erase.2 ⟨hv, hvA⟩)
  have two_inter : ∀ A ∈ F, ∀ B ∈ F, A ≠ B → ∀ u v, u ≠ 0 → v ≠ 0 → u ≠ v → u ∈ A → u ∈ B →
      v ∈ A → v ∈ B → False := by
    intro A hA B hB hAB u v hu hv huv huA huB hvA hvB
    have := three_le_card (X := A ∩ B) (mem_inter.2 ⟨(hF.1 A hA).2, (hF.1 B hB).2⟩)
      (mem_inter.2 ⟨huA, huB⟩) (mem_inter.2 ⟨hvA, hvB⟩) (Ne.symm hu) (Ne.symm hv) huv
    have h2 := hF.2 A hA B hB hAB
    omega
  -- a point `u0 ≠ 0` and the three lines through it
  obtain ⟨A0, hA0⟩ : F.Nonempty := card_pos.1 (by omega)
  obtain ⟨u0, hu0⟩ : (A0.erase 0).Nonempty := by
    rw [← card_pos, card_erase_of_mem (hF.1 A0 hA0).2, (hF.1 A0 hA0).1]; norm_num
  have hu00 : u0 ≠ 0 := (mem_erase.1 hu0).1
  have hu0on : ∃ A ∈ F, u0 ∈ A := ⟨A0, hA0, (mem_erase.1 hu0).2⟩
  obtain ⟨L1, L2, L3, h12, h13, h23, hL⟩ := card_eq_three.1 (deg3 u0 hu00 hu0on)
  have hLi : ∀ B, B ∈ F.filter (u0 ∈ ·) ↔ B = L1 ∨ B = L2 ∨ B = L3 := by
    intro B; rw [hL]; simp only [mem_insert, mem_singleton]
  have hL1 := (hLi L1).2 (Or.inl rfl)
  have hL2 := (hLi L2).2 (Or.inr (Or.inl rfl))
  have hL3 := (hLi L3).2 (Or.inr (Or.inr rfl))
  rw [mem_filter] at hL1 hL2 hL3
  have h0L : ∀ B ∈ F, (0 : Fin 16) ∈ B := fun B hB => (hF.1 B hB).2
  set S := symmDiff (symmDiff L1 L2) L3 with hS
  have hSC : S ∈ C := h.sd _ (h.sd _ (hFC _ hL1.1) _ (hFC _ hL2.1)) _ (hFC _ hL3.1)
  -- every line lies in `S`
  have hlineS : ∀ A ∈ F, A ⊆ S := by
    intro A hA x hx
    by_cases hx0 : x = 0
    · subst hx0; simp [hS, mem_symmDiff, h0L _ hL1.1, h0L _ hL2.1, h0L _ hL3.1]
    by_cases hxu : x = u0
    · subst hxu; simp [hS, mem_symmDiff, hL1.2, hL2.2, hL3.2]
    obtain ⟨B, hB, huB, hxB⟩ := cover u0 x hu00 hx0 hu0on ⟨A, hA, hx⟩
    have hx1 := fun (hx1 : x ∈ L1) (hx2 : x ∈ L2) =>
      two_inter L1 hL1.1 L2 hL2.1 h12 u0 x hu00 hx0 (Ne.symm hxu) hL1.2 hL2.2 hx1 hx2
    have hx2 := fun (hx1 : x ∈ L1) (hx2 : x ∈ L3) =>
      two_inter L1 hL1.1 L3 hL3.1 h13 u0 x hu00 hx0 (Ne.symm hxu) hL1.2 hL3.2 hx1 hx2
    have hx3 := fun (hx1 : x ∈ L2) (hx2 : x ∈ L3) =>
      two_inter L2 hL2.1 L3 hL3.1 h23 u0 x hu00 hx0 (Ne.symm hxu) hL2.2 hL3.2 hx1 hx2
    rcases (hLi B).1 (mem_filter.2 ⟨hB, huB⟩) with rfl | rfl | rfl <;>
      simp only [hS, mem_symmDiff] <;> tauto
  have hSlines : ∀ x ∈ S, ∃ A ∈ F, x ∈ A := by
    intro x hx
    simp only [hS, mem_symmDiff] at hx
    rcases hx with ⟨⟨h1, -⟩ | ⟨h1, -⟩, -⟩ | ⟨h1, -⟩
    · exact ⟨L1, hL1.1, h1⟩
    · exact ⟨L2, hL2.1, h1⟩
    · exact ⟨L3, hL3.1, h1⟩
  have hS0 : (0 : Fin 16) ∈ S := hlineS L1 hL1.1 (h0L _ hL1.1)
  have hScard : S.card = 8 := by
    have e1 := card_symmDiff' L1 L2
    have e2 := card_symmDiff' (symmDiff L1 L2) L3
    have hi : (L1 ∩ L2).card = 2 := hF.2 _ hL1.1 _ hL2.1 h12
    have hi' : symmDiff L1 L2 ∩ L3 = ∅ := by
      ext x
      simp only [mem_inter, mem_symmDiff, notMem_empty, iff_false]
      intro hx
      have hx0 : x ≠ 0 := by
        rintro rfl; rcases hx.1 with ⟨-, h⟩ | ⟨-, h⟩
        · exact h (h0L _ hL2.1)
        · exact h (h0L _ hL1.1)
      have hxu : x ≠ u0 := by
        rintro rfl; rcases hx.1 with ⟨-, h⟩ | ⟨-, h⟩
        · exact h hL2.2
        · exact h hL1.2
      rcases hx.1 with ⟨h1, -⟩ | ⟨h1, -⟩
      · exact two_inter L1 hL1.1 L3 hL3.1 h13 u0 x hu00 hx0 (Ne.symm hxu) hL1.2 hL3.2 h1 hx.2
      · exact two_inter L2 hL2.1 L3 hL3.1 h23 u0 x hu00 hx0 (Ne.symm hxu) hL2.2 hL3.2 h1 hx.2
    rw [hi', card_empty] at e2
    rw [(hF.1 _ hL1.1).1, (hF.1 _ hL2.1).1] at e1
    rw [(hF.1 _ hL3.1).1] at e2
    rw [hS]; omega
  -- even sets inside `S`
  let Ev : Finset (Fin 16) → Prop := fun X => ∀ A ∈ F, Even (X ∩ A).card
  have evS : Ev S := fun A hA => h.inter_even hSC (hFC A hA)
  have ev_sd : ∀ X Y, Ev X → Ev Y → Ev (symmDiff X Y) := by
    intro X Y hX hY A hA
    have e : symmDiff X Y ∩ A = symmDiff (X ∩ A) (Y ∩ A) := by
      ext x; simp only [mem_inter, mem_symmDiff]; tauto
    rw [e]
    have := card_symmDiff' (X ∩ A) (Y ∩ A)
    obtain ⟨a, ha⟩ := hX A hA; obtain ⟨b, hb⟩ := hY A hA
    exact ⟨a + b - ((X ∩ A) ∩ (Y ∩ A)).card, by omega⟩
  have ev_card : ∀ X ⊆ S, Ev X → Even X.card := by
    intro X hX hev
    have := even_inter_symmDiff (even_inter_symmDiff (hev L1 hL1.1) (hev L2 hL2.1)) (hev L3 hL3.1)
    rwa [← hS, inter_eq_left.2 hX] at this
  have avoid : ∀ a b, a ≠ b → a ∈ S → b ∈ S → b ≠ 0 → ∃ A ∈ F, a ∈ A ∧ b ∉ A := by
    intro a b hab haS hbS hb
    by_cases ha : a = 0
    · subst ha
      have h3 := deg3 b hb (hSlines b hbS)
      have : (F.filter (b ∈ ·)).card < F.card := by omega
      obtain ⟨A, hA, hbA⟩ := exists_mem_notMem_of_card_lt_card this
      exact ⟨A, hA, h0L A hA, fun hbA' => hbA (mem_filter.2 ⟨hA, hbA'⟩)⟩
    · have h3 := deg3 a ha (hSlines a haS)
      have hle : ((F.filter (a ∈ ·)).filter (b ∈ ·)).card ≤ 1 := by
        rw [card_le_one]
        intro B hB B' hB'
        by_contra hne
        simp only [mem_filter] at hB hB'
        exact two_inter B hB.1.1 B' hB'.1.1 hne a b ha hb hab hB.1.2 hB'.1.2 hB.2 hB'.2
      have hsplit := card_filter_add_card_filter_not (s := F.filter (a ∈ ·)) (fun B => b ∈ B)
      obtain ⟨A, hA⟩ : ((F.filter (a ∈ ·)).filter (fun B => ¬ b ∈ B)).Nonempty :=
        card_pos.1 (by omega)
      simp only [mem_filter] at hA
      exact ⟨A, hA.1.1, hA.1.2, hA.2⟩
  have no2 : ∀ X ⊆ S, X.card = 2 → Ev X → False := by
    intro X hXS hX2 hev
    obtain ⟨u, v, huv, hX⟩ := card_eq_two.1 hX2
    have huS := hXS (hX ▸ mem_insert_self u {v})
    have hvS := hXS (hX ▸ mem_insert_of_mem (mem_singleton_self v))
    by_cases hv : v = 0
    · have hu : u ≠ 0 := fun hu => huv (hu.trans hv.symm)
      obtain ⟨A, hA, hvA, huA⟩ := avoid v u (Ne.symm huv) hvS huS hu
      exact card_eq_one_of_inter (hX.trans (pair_comm u v)) (Ne.symm huv) hvA huA (hev A hA)
    · obtain ⟨A, hA, huA, hvA⟩ := avoid u v huv huS hvS hv
      exact card_eq_one_of_inter hX huv huA hvA (hev A hA)
  have q4 : ∀ X ⊆ S, X.card = 4 → (0 : Fin 16) ∈ X → Ev X → X ∈ C := by
    intro X hXS hX4 hX0 hev
    obtain ⟨u, v, w, huv, huw, hvw, hX⟩ :=
      card_eq_three.1 (by rw [card_erase_of_mem hX0, hX4] : (X.erase 0).card = 3)
    have hu : u ∈ X.erase 0 := hX ▸ mem_insert_self _ _
    have hv : v ∈ X.erase 0 := hX ▸ mem_insert_of_mem (mem_insert_self _ _)
    rw [mem_erase] at hu hv
    obtain ⟨B, hB, huB, hvB⟩ := cover u v hu.1 hv.1 (hSlines u (hXS hu.2)) (hSlines v (hXS hv.2))
    have h3 := three_le_card (X := X ∩ B) (mem_inter.2 ⟨hX0, h0L B hB⟩) (mem_inter.2 ⟨hu.2, huB⟩)
      (mem_inter.2 ⟨hv.2, hvB⟩) (Ne.symm hu.1) (Ne.symm hv.1) huv
    have hle : (X ∩ B).card ≤ 4 := hX4 ▸ card_le_card inter_subset_left
    obtain ⟨k, hk⟩ := hev B hB
    have e1 := eq_of_subset_of_card_le (inter_subset_left (s₁ := X) (s₂ := B)) (by omega)
    have e2 := eq_of_subset_of_card_le (inter_subset_right (s₁ := X) (s₂ := B))
      (by rw [(hF.1 B hB).1]; omega)
    rw [← e1, e2]
    exact hFC B hB
  have hq : ∀ X ⊆ S, Ev X → X ∈ C := by
    intro X hXS hev
    have hle : X.card ≤ 8 := hScard ▸ card_le_card hXS
    obtain ⟨k, hk⟩ := ev_card X hXS hev
    have hYS : symmDiff S X ⊆ S := by
      intro x hx; rw [mem_symmDiff] at hx; rcases hx with ⟨hx, -⟩ | ⟨hx, -⟩
      · exact hx
      · exact hXS hx
    have hYcard : (symmDiff S X).card + 2 * X.card = 8 + X.card := by
      have := card_symmDiff' S X
      rwa [inter_eq_right.2 hXS, hScard] at this
    have hYev : Ev (symmDiff S X) := ev_sd S X evS hev
    have hback : symmDiff S (symmDiff S X) = X := by
      ext x; simp only [mem_symmDiff]; tauto
    have hcases : X.card = 0 ∨ X.card = 2 ∨ X.card = 4 ∨ X.card = 6 ∨ X.card = 8 := by omega
    rcases hcases with h0 | h2 | h4 | h6 | h8
    · rw [card_eq_zero.1 h0]; exact h.empty_mem
    · exact (no2 X hXS h2 hev).elim
    · by_cases hX0 : (0 : Fin 16) ∈ X
      · exact q4 X hXS h4 hX0 hev
      · have hY0 : (0 : Fin 16) ∈ symmDiff S X := mem_symmDiff.2 (Or.inl ⟨hS0, hX0⟩)
        have hY := q4 _ hYS (by omega) hY0 hYev
        rw [← hback]; exact h.sd _ hSC _ hY
    · exact (no2 _ hYS (by omega) hYev).elim
    · rw [eq_of_subset_of_card_le hXS (by omega)]; exact hSC
  refine ⟨S, hScard, fun T hT => hq _ inter_subset_right (fun A hA => ?_)⟩
  rw [inter_assoc, inter_eq_right.2 (hlineS A hA)]
  exact h.inter_even hT (hFC A hA)

/-- **Classification of doubly-even self-dual codes of length 16**: `d₁₆⁺` type (a pairing of
the coordinates whose consecutive unions are words) or `e₈ ⊕ e₈` type (a splitting `8`-set). -/
theorem desd_classify (h : DESD C) :
    (∃ P : Fin 8 → Finset (Fin 16), (∀ k, (P k).card = 2) ∧
      (∀ k l, k ≠ l → Disjoint (P k) (P l)) ∧ ∀ k : Fin 7, P k.castSucc ∪ P k.succ ∈ C) ∨
    (∃ S : Finset (Fin 16), S.card = 8 ∧ ∀ T ∈ C, T ∩ S ∈ C) := by
  rcases pencil_star_or_low (h.tet_pencil 0) with ⟨p, hp, hpF⟩ | hlow
  · exact Or.inl (h.star_pairs hp hpF)
  · exact Or.inr (h.fano_split hlow)

end DESD

end B905.LatticeL.R34
