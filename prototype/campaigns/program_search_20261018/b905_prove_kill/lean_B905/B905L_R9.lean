import B905L_R8_Example

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 9: part (C) of the remaining statement (R) — the rank-four case

`lattice_core_L_of_route` (Round 8) reduces Statement L to three hypotheses (A), (B), (C) at a
charge-minimal, rank-maximal counterexample. This file works on (C).

**What K12 says.** Assume all character projections `e_χ D` are even. Then
1. (Milgram) every character rank `n_χ = rank e_χ` is `0` or `4` modulo `8`;
2. a nonzero character of rank divisible by `8` is impossible (proper: projected cut; whole
   space: the image is `{±1}`);
3. if some rank is `≥ 12`, adding a second nonzero character gives a projector of rank
   `≥ 16`, divisible by `8`, with isometric image of size `≤ 4`, which the projected cut forbids;
4. so every nonzero character has rank exactly `4`; pairing these gives an even unimodular
   overlattice `⊥ E₈` of `D`, i.e. a transported vertex on `E₈^{c/8}`, and "K11's all-charge
   theorem for `E₈^{c/8}`" excludes it.

**What is proved here** (no `sorry`):
* steps 2 and 3 in full (`char_rank_not_pos_dvd_eight`, `pair_rank_not_ge_sixteen_dvd_eight`),
  from `ProjectedCutClaim` and `AllCharProjEven`;
* the combinatorial conclusion of step 4: given the mod-8 statement of step 1, every nonzero
  character has rank `4` (`allCharRankFour_of_mod8`);
* the refined route `lattice_core_L_of_route_four`: (C) may be replaced by (Mod8) together with
  the much narrower "rank-four case" (C₄);
* `rankFour_false_of_blockTransport`: (C₄) follows from Statement L for block lattices of
  rank-8 blocks (`LHoldsOnBlocks8`, stated for *any* blocks, so no uniqueness of `E₈` is needed)
  plus a transport statement (`RankFourBlockTransport`);
* the fully assembled `lattice_core_L_of_route_blocks`.

**Not proved / not available.** No theorem "Statement L for `E₈^t`" exists in `B905L.lean`,
nor in `K11_REPORT.tex` (see `B905L_STATUS.md`, Round 9). It is stated here as the hypothesis
`LHoldsOnBlocks8`.
-/

open Matrix

namespace B905.LatticeL
namespace R9

open K11 R8

variable {c r : ℕ}

/-! ### Linear algebra of rational idempotents -/

/-- For an idempotent rational matrix, rank equals trace. -/
theorem rank_eq_trace_of_idem (e : Matrix (Fin c) (Fin c) ℚ) (he : e * e = e) :
    (e.rank : ℚ) = e.trace := by
  have hp : LinearMap.IsProj (LinearMap.range e.mulVecLin) e.mulVecLin := by
    refine ⟨fun x => LinearMap.mem_range_self _ x, ?_⟩
    rintro _ ⟨y, rfl⟩
    simp [Matrix.mulVec_mulVec, he]
  have := hp.trace
  rw [LinearMap.trace_eq_matrix_trace ℚ (Pi.basisFun ℚ (Fin c))] at this
  rw [Matrix.rank, ← this, LinearMap.toMatrix_eq_toMatrix']
  congr 1
  exact LinearMap.toMatrix'_toLin' e

theorem eq_zero_of_rank_eq_zero (e : Matrix (Fin c) (Fin c) ℚ) (h : e.rank = 0) : e = 0 := by
  rw [Matrix.rank, Submodule.finrank_eq_zero, LinearMap.range_eq_bot] at h
  ext i j
  have := congrFun (congrArg (fun f => f (Pi.single j 1)) h) i
  simpa [Matrix.mulVec_single] using this

/-- An idempotent of full rank is the identity. -/
theorem eq_one_of_rank_eq (e : Matrix (Fin c) (Fin c) ℚ) (he : e * e = e) (h : e.rank = c) :
    e = 1 := by
  have h1 : (1 - e) * (1 - e) = 1 - e := by
    rw [Matrix.sub_mul, Matrix.mul_sub, Matrix.mul_sub, he]; simp
  have h2 := rank_eq_trace_of_idem (1 - e) h1
  rw [Matrix.trace_sub, Matrix.trace_one, ← rank_eq_trace_of_idem e he, h] at h2
  simp at h2
  have := eq_zero_of_rank_eq_zero _ h2
  exact (sub_eq_zero.1 this).symm

theorem rank_add_of_orth (e f : Matrix (Fin c) (Fin c) ℚ) (he : e * e = e) (hf : f * f = f)
    (hef : e * f = 0) (hfe : f * e = 0) : (e + f).rank = e.rank + f.rank := by
  have hs : (e + f) * (e + f) = e + f := by
    rw [Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, he, hf, hef, hfe]; simp
  have h := rank_eq_trace_of_idem (e + f) hs
  rw [Matrix.trace_add, ← rank_eq_trace_of_idem e he, ← rank_eq_trace_of_idem f hf] at h
  exact_mod_cast h

/-! ### The character projectors are orthogonal and sum to the identity -/

lemma sum_charSign_left (l : Fin r → ZMod 2) :
    ∑ a, charSign l a = if l = 0 then (2 ^ r : ℤ) else 0 := by
  rw [← sum_charSign l]
  exact Finset.sum_congr rfl (fun a _ => charSign_comm _ _)

theorem eChar_mul_eChar_of_ne {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    {l m : Fin r → ZMod 2} (hlm : l ≠ m) : eChar L l * eChar L m = 0 := by
  have hne : l + m ≠ 0 := by
    intro h
    apply hlm
    have := congrArg (· + m) h
    simpa [add_assoc, add_self_fun] using this
  rw [show eChar L m = ((2 : ℚ) ^ r)⁻¹ • ∑ a, ((charSign m a : ℤ) : ℚ) • qm (L.S a) from rfl,
    Matrix.mul_smul, Matrix.mul_sum]
  simp only [Matrix.mul_smul, eChar_mul_S, smul_smul]
  rw [← Finset.sum_smul]
  have hs : ∑ a, ((charSign m a : ℤ) : ℚ) * ((charSign l a : ℤ) : ℚ) = 0 := by
    have : ∀ a, ((charSign m a : ℤ) : ℚ) * ((charSign l a : ℤ) : ℚ) =
        ((charSign (l + m) a : ℤ) : ℚ) := fun a => by
      rw [← charSign_mul_left, Int.cast_mul, mul_comm]
    simp only [this]
    have h2 := sum_charSign_left (l + m)
    rw [if_neg hne] at h2
    exact_mod_cast h2
  rw [hs, zero_smul, smul_zero]

theorem sum_eChar {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    ∑ l, eChar L l = 1 := by
  unfold eChar
  rw [← Finset.smul_sum, Finset.sum_comm]
  simp only [← Finset.sum_smul]
  have h : ∀ a : Fin r → ZMod 2, (∑ l, ((charSign l a : ℤ) : ℚ)) =
      ((if a = 0 then (2 ^ r : ℤ) else 0 : ℤ) : ℚ) := fun a => by
    rw [← sum_charSign a, Int.cast_sum]
  simp only [h]
  rw [Finset.sum_eq_single (0 : Fin r → ZMod 2)]
  · rw [if_pos rfl, L.S_zero]
    push_cast
    rw [smul_smul, inv_mul_cancel₀ (by positivity), one_smul]
    ext i j
    simp [Matrix.one_apply]
  · intro a _ ha
    rw [if_neg ha]; simp
  · intro h0; exact absurd (Finset.mem_univ _) h0

/-! ### Whole-space projectors force a small image -/

lemma qm_injective : Function.Injective (fun M : Matrix (Fin c) (Fin c) ℤ => qm M) := by
  intro M N h
  ext i j
  have := congrFun (congrFun h i) j
  simpa using this

theorem card_range_S_le_of_eq_one {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (e : Matrix (Fin c) (Fin c) ℚ) (he : e = 1) :
    Nat.card (Set.range L.S) ≤ Nat.card (Set.range fun a => qm (L.S a) * e) := by
  subst he
  have h1 : (Set.range fun a => qm (L.S a) * (1 : Matrix (Fin c) (Fin c) ℚ)) =
      (fun M : Matrix (Fin c) (Fin c) ℤ => qm M) '' Set.range L.S := by
    ext X; simp
  rw [h1, Nat.card_image_of_injective qm_injective]

/-- At a minimal counterexample the isometric image is larger than `4`. -/
theorem four_lt_card_image (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hmin : IsMinimalLCounterexample c r Γ L F) : 4 < Nat.card (Set.range L.S) := by
  have h := (minimal_counterexample_structure hmin).2.1
  obtain ⟨⟨hc, ⟨k, hk⟩, -, -, -⟩, -, -⟩ := hmin
  have hk1 : 1 ≤ c / 8 := by subst hk; omega
  calc 4 = 2 ^ 2 := by norm_num
    _ ≤ 2 ^ (c / 8 + 1) := Nat.pow_le_pow_right (by norm_num) (by omega)
    _ < _ := h

/-! ### Character projectors and their pairs -/

lemma card_range_pair_le {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l m : Fin r → ZMod 2) :
    Nat.card (Set.range fun a => qm (L.S a) * (eChar L l + eChar L m)) ≤ 4 := by
  classical
  set T : Finset (Matrix (Fin c) (Fin c) ℚ) :=
    {eChar L l + eChar L m, eChar L l - eChar L m, -eChar L l + eChar L m,
      -eChar L l - eChar L m} with hT
  have hsub : (Set.range fun a => qm (L.S a) * (eChar L l + eChar L m)) ⊆ (T : Set _) := by
    rintro _ ⟨a, rfl⟩
    simp only [Matrix.mul_add, S_mul_eChar, hT, Finset.coe_insert, Finset.coe_singleton]
    unfold charSign
    split_ifs <;> simp [sub_eq_add_neg]
  calc Nat.card (Set.range fun a => qm (L.S a) * (eChar L l + eChar L m))
      ≤ Nat.card (T : Set (Matrix (Fin c) (Fin c) ℚ)) := Nat.card_mono (Finset.finite_toSet T) hsub
    _ = T.card := Nat.card_eq_card_toFinset _ |>.trans (by simp)
    _ ≤ 4 := Finset.card_le_four

lemma qbil_add_add (G : Matrix (Fin c) (Fin c) ℤ) (u v : Fin c → ℚ) :
    qbil G (u + v) (u + v) = qbil G u u + qbil G v v + (qbil G u v + qbil G v u) := by
  unfold qbil
  simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
  ring

lemma qbil_eChar_cross (Γ : GramData c) (L : LiftedAction Γ.G r) {l m : Fin r → ZMod 2}
    (hlm : l ≠ m) (x : Fin c → ℚ) : qbil Γ.G (eChar L l *ᵥ x) (eChar L m *ᵥ x) = 0 := by
  have hadj := eChar_transpose Γ L l
  rw [qbil_proj_left Γ.G _ hadj, Matrix.mulVec_mulVec, eChar_mul_eChar_of_ne L hlm]
  unfold qbil
  simp

/-- **Step 2 of K12's rank-four argument.** At a minimal counterexample with the projected cut
and all character projections even, no character projector has positive rank divisible by `8`
(the proper case is `no_proper_char_rank_div_eight`; the whole-space case gives image `≤ 2`). -/
theorem char_rank_not_pos_dvd_eight (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hPC : ProjectedCutClaim Γ L F) (hmin : IsMinimalLCounterexample c r Γ L F)
    (hev : AllCharProjEven Γ L) (l : Fin r → ZMod 2) :
    ¬ (0 < (eChar L l).rank ∧ 8 ∣ (eChar L l).rank) := by
  rintro ⟨h0, h8⟩
  have hle : (eChar L l).rank ≤ c := by
    have := Matrix.rank_le_width (eChar L l); simpa using this
  rcases lt_or_eq_of_le hle with hlt | heq
  · exact no_proper_char_rank_div_eight Γ L F hPC hmin hev l ⟨h0, hlt, h8⟩
  · have h1 := eq_one_of_rank_eq _ (eChar_idem L l) heq
    have h2 := card_range_S_le_of_eq_one L _ h1
    have h3 := card_range_S_eChar_le L l
    have h4 := four_lt_card_image Γ L F hmin
    omega

/-- **Step 3 of K12's rank-four argument.** For two distinct characters, the projector
`e_l + e_m` cannot have rank `≥ 16` divisible by `8`: its isometric image has at most `4`
elements, so the projected cut would give `n + 8r ≤ 5c + 16`; in the whole-space case the
image of `S` itself has at most `4` elements. -/
theorem pair_rank_not_ge_sixteen_dvd_eight (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hPC : ProjectedCutClaim Γ L F) (hmin : IsMinimalLCounterexample c r Γ L F)
    (hev : AllCharProjEven Γ L) {l m : Fin r → ZMod 2} (hlm : l ≠ m) :
    ¬ (16 ≤ (eChar L l + eChar L m).rank ∧ 8 ∣ (eChar L l + eChar L m).rank) := by
  rintro ⟨h16, h8⟩
  set e := eChar L l + eChar L m with he_def
  have hidem : e * e = e := by
    rw [he_def, Matrix.add_mul, Matrix.mul_add, Matrix.mul_add, eChar_idem, eChar_idem,
      eChar_mul_eChar_of_ne L hlm, eChar_mul_eChar_of_ne L (Ne.symm hlm)]
    simp
  have hle : e.rank ≤ c := by
    have := Matrix.rank_le_width e; simpa using this
  have hcard : Nat.card (Set.range fun a => qm (L.S a) * e) ≤ 4 := card_range_pair_le L l m
  rcases lt_or_eq_of_le hle with hlt | heq
  · have hadj : eᵀ * qm Γ.G = qm Γ.G * e := by
      rw [he_def, Matrix.transpose_add, Matrix.add_mul, Matrix.mul_add, eChar_transpose,
        eChar_transpose]
    have hcomm : ∀ a, e * qm (L.S a) = qm (L.S a) * e := fun a => by
      rw [he_def, Matrix.add_mul, Matrix.mul_add, eChar_comm, eChar_comm]
    have heven : ∀ x ∈ Dlat Γ L, ∃ k : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * k := by
      intro x hx
      obtain ⟨k1, hk1⟩ := eChar_even Γ L hev l x hx
      obtain ⟨k2, hk2⟩ := eChar_even Γ L hev m x hx
      refine ⟨k1 + k2, ?_⟩
      rw [he_def, Matrix.add_mulVec, qbil_add_add, hk1, hk2, qbil_eChar_cross Γ L hlm,
        qbil_eChar_cross Γ L (Ne.symm hlm)]
      push_cast; ring
    have h := hPC hmin e hidem hadj hcomm heven (by omega) hlt h8
    have h2 : 2 ^ (e.rank + 8 * r) ≤ 2 ^ (5 * c + 16) := by
      calc 2 ^ (e.rank + 8 * r) ≤ 2 ^ (5 * c) *
            Nat.card (Set.range fun a => qm (L.S a) * e) ^ 8 := h
        _ ≤ 2 ^ (5 * c) * 4 ^ 8 := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left hcard 8)
        _ = 2 ^ (5 * c + 16) := by rw [pow_add]; norm_num
    have h3 := (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h2
    obtain ⟨⟨-, ⟨k, hk⟩, -, -, hv⟩, -, -⟩ := hmin
    subst hk
    omega
  · have h1 := eq_one_of_rank_eq _ hidem heq
    have h2 := card_range_S_le_of_eq_one L _ h1
    have h4 := four_lt_card_image Γ L F hmin
    omega

/-! ### From the mod-8 statement to "all nonzero characters have rank four" -/

/-- K12's Milgram step at a minimal counterexample (stated, not proved here): every character
rank is `0` or `4` modulo `8`. -/
def CharRankMod8 {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) : Prop :=
  ∀ l, (eChar L l).rank % 8 = 0 ∨ (eChar L l).rank % 8 = 4

/-- The rank-four case: every character projector has rank `0` or `4`. -/
def AllCharRankFour {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) : Prop :=
  ∀ l, (eChar L l).rank = 0 ∨ (eChar L l).rank = 4

/-- **Steps 2–3 assembled.** At a minimal counterexample with the projected cut, all character
projections even and the mod-8 statement, every character projector has rank `0` or `4`. -/
theorem allCharRankFour_of_mod8 (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hPC : ProjectedCutClaim Γ L F) (hmin : IsMinimalLCounterexample c r Γ L F)
    (hev : AllCharProjEven Γ L) (hmod : CharRankMod8 L) : AllCharRankFour L := by
  have h8c : 8 ∣ c := hmin.1.2.1
  have hdiv := char_rank_not_pos_dvd_eight Γ L F hPC hmin hev
  -- every nonzero character has rank `≡ 4 (mod 8)`
  have h4 : ∀ l, (eChar L l).rank ≠ 0 → (eChar L l).rank % 8 = 4 := by
    intro l hl
    rcases hmod l with h | h
    · exact absurd ⟨Nat.pos_of_ne_zero hl, Nat.dvd_of_mod_eq_zero h⟩ (hdiv l)
    · exact h
  intro l
  by_cases hl0 : (eChar L l).rank = 0
  · exact Or.inl hl0
  right
  have hl4 := h4 l hl0
  by_contra hne
  have h12 : 12 ≤ (eChar L l).rank := by omega
  -- `e_l ≠ 1`, so another character is nonzero
  have hne1 : eChar L l ≠ 1 := by
    intro h1
    have : (eChar L l).rank = c := by rw [h1, Matrix.rank_one]; simp
    obtain ⟨k, hk⟩ := h8c
    omega
  obtain ⟨m, hml, hm0⟩ : ∃ m, m ≠ l ∧ (eChar L m).rank ≠ 0 := by
    by_contra hall
    push_neg at hall
    apply hne1
    rw [← sum_eChar L, ← Finset.add_sum_erase _ _ (Finset.mem_univ l)]
    rw [Finset.sum_eq_zero (fun m hm => eq_zero_of_rank_eq_zero _
      (hall m (Finset.ne_of_mem_erase hm))), add_zero]
  have hm4 := h4 m hm0
  have hrk := rank_add_of_orth (eChar L l) (eChar L m) (eChar_idem L l) (eChar_idem L m)
    (eChar_mul_eChar_of_ne L (Ne.symm hml)) (eChar_mul_eChar_of_ne L hml)
  apply pair_rank_not_ge_sixteen_dvd_eight Γ L F hPC hmin hev (Ne.symm hml)
  rw [hrk]
  refine ⟨by omega, ?_⟩
  omega

/-! ### The refined route -/

/-- **Refined route.** Statement L (exactly as in `lattice_core_L`) follows from (A) and (B) of
Round 8 together with
* (Mod8) K12's Milgram step `CharRankMod8` at minimal counterexamples with all character
  projections even, and
* (C₄) the rank-four case is impossible: no minimal counterexample has all character
  projections even and all character ranks in `{0, 4}`.

This replaces Round 8's (C) by the narrower (Mod8) ∧ (C₄). -/
theorem lattice_core_L_of_route_four
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hMod8 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → CharRankMod8 L)
    (hC4 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L → False)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    8 * r ≤ 5 * c := by
  apply lattice_core_L_of_route hA hB _ c r hc h8 hr Γ L F hT
  intro c r Γ L F hmin hev _
  have hPC := projectedCutClaim_of_transportTor Γ L F (hA c r Γ L F)
  exact hC4 c r Γ L F hmin hev
    (allCharRankFour_of_mod8 Γ L F hPC hmin hev (hMod8 c r Γ L F hmin hev))

/-! ### The rank-four case from Statement L on block lattices of rank-8 blocks -/

/-- `G` (of size `8t`) is block diagonal with `t` diagonal blocks of size `8`. For a
`GramData`, each diagonal block is then an even positive definite integral rank-8 form; no
identification of the blocks with `E₈` is required. -/
def IsBlockGram8 {t : ℕ} (G : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) : Prop :=
  ∀ i j : Fin (8 * t), i.val / 8 ≠ j.val / 8 → G i j = 0

/-- **Statement L on block lattices of rank-8 blocks** (the role of "K11's all-charge theorem
for `E₈^{c/8}`" in K12). It is *not* proved anywhere in this project and does not appear in
`K11_REPORT.tex`; it is used only as a hypothesis. -/
def LHoldsOnBlocks8 (t : ℕ) : Prop :=
  ∀ r : ℕ, 0 < t → r ≤ 2 * (8 * t) → ∀ (Γ : GramData (8 * t)), IsBlockGram8 Γ.G →
    ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) →
      8 * r ≤ 5 * (8 * t)

/-- The transport statement of K12's last step: the counterexample's group rank `r` is realized
by an anomaly-free action on a block lattice of rank-8 blocks of the same rank `c = 8t`. -/
def RankFourBlockTransport (c r : ℕ) : Prop :=
  ∃ t : ℕ, c = 8 * t ∧ ∃ (Γ' : GramData (8 * t)), IsBlockGram8 Γ'.G ∧
    ∃ (L' : LiftedAction Γ'.G r) (F' : FixedData L'), ∀ a, a ≠ 0 → TypeZero F' a

/-- (C₄) for a single counterexample, from Statement L on rank-8 block lattices and the
transport statement. -/
theorem rankFour_false_of_blockTransport (hE8 : ∀ t, LHoldsOnBlocks8 t)
    {Γ : GramData c} {L : LiftedAction Γ.G r} {F : FixedData L}
    (hmin : IsMinimalLCounterexample c r Γ L F) (hT : RankFourBlockTransport c r) : False := by
  obtain ⟨⟨hc, -, hr, -, hv⟩, -, -⟩ := hmin
  obtain ⟨t, rfl, Γ', hblk, L', F', hT'⟩ := hT
  have := hE8 t r (by omega) hr Γ' hblk L' F' hT'
  omega

/-- **The fully assembled route.** Statement L follows from (A), (B), (Mod8), the transport in
the rank-four case (T₄), and Statement L for block lattices of rank-8 blocks (E8). -/
theorem lattice_core_L_of_route_blocks
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hMod8 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → CharRankMod8 L)
    (hT4 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L →
      RankFourBlockTransport c r)
    (hE8 : ∀ t, LHoldsOnBlocks8 t)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    8 * r ≤ 5 * c :=
  lattice_core_L_of_route_four hA hB hMod8
    (fun c r Γ L F hmin hev h4 =>
      rankFour_false_of_blockTransport hE8 hmin (hT4 c r Γ L F hmin hev h4))
    c r hc h8 hr Γ L F hT

end R9
end B905.LatticeL
