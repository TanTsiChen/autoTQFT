import B905L_R74_Quarter


/-!
# Round 74 (part 2): mixed-level (2-adic Jordan type) split lattices

R73 showed that no single level works for every action (`R73.no_uniform_level`: `LG` has no
level-2 lattice, `LT` no level-4 lattice). Here each character gets its own scale.

A **mixed-level split** of an action `a ↦ S a` on `(ℤ^c, G)` is a basis `W` (columns, `det W ≠ 0`)
of a full-rank sublattice, a labelling `lab j` of the columns by characters such that column `j`
is a `χ_{lab j}`-eigenvector, and a scale `q l ≠ 0` for every character, such that for every `l`
the Gram block of the columns labelled `l` is divisible by `q l` and the rescaled block
`blockGram l = (Wᵀ G W)|_l / q l` is unimodular (`det = 1`). Level 2 (R65) is `q ≡ 2`, level 4
(R73) is `q ≡ 4`. In Python (not verified here) `LG` has a mixed split with all pieces at scale 4
and `LT` one with all pieces at scale 2; an orthogonal sum of the two then has one with both
scales.

A character `l` is *even* if its rescaled block is even, *odd* otherwise.

* `mixed_determined`: `S a` is determined by the values `lab j · a`.
* `mixed_even_rank`: an even block has rank `≥ 8` and divisible by `8` (Milgram / Minkowski).
* **`card_range_le_mixed`** (the combined count): `|S(A)| ≤ 2^{|E|} · #(values of the odd
  characters)`, with `8 |E| ≤ c − n_O`, `n_O` = total rank of the odd blocks, `8 ∣ n_O`.
* **`L_of_mixed_split`**: Statement L (`8 r ≤ 5 c`) for a type-zero action with a mixed split
  whose odd characters take at most `2^{δ + n_O/8}` values (`δ = c/2 − k`). This is the
  rank-weighted odd count. It is additive under orthogonal sums, unlike R73's "odd span `≤ δ+1`"
  (which fails for sums; see the report).
* `L_of_mixed_split_deltaOne`: the R73-shaped corollary with the bound `2^{δ+1}`.
-/

open Matrix

namespace B905.LatticeL
namespace R74

open K11 R64 R65

variable {c r : ℕ}

/-- The rescaled Gram block of the columns labelled `l`. -/
def blockGram (G W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
    (q : (Fin r → ZMod 2) → ℕ) (l : Fin r → ZMod 2) :
    Matrix {j // lab j = l} {j // lab j = l} ℤ :=
  Matrix.of fun i j => (Wᵀ * G * W) i.1 j.1 / q l

/-- **Mixed-level split data** for `a ↦ S a` on `(ℤ^c, G)`. -/
structure IsMixedSplit (G : Matrix (Fin c) (Fin c) ℤ)
    (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (W : Matrix (Fin c) (Fin c) ℤ)
    (lab : Fin c → (Fin r → ZMod 2)) (q : (Fin r → ZMod 2) → ℕ) : Prop where
  q_ne : ∀ l, q l ≠ 0
  det_ne : W.det ≠ 0
  eig : ∀ a j, S a *ᵥ (fun i => W i j) = charSign (lab j) a • (fun i => W i j)
  dvd : ∀ i j, lab i = lab j → (q (lab i) : ℤ) ∣ (Wᵀ * G * W) i j
  unimod : ∀ l, (blockGram G W lab q l).det = 1

/-- The even characters of a mixed split (labels with an even rescaled block). -/
noncomputable def evenLabels (G W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
    (q : (Fin r → ZMod 2) → ℕ) : Finset (Fin r → ZMod 2) := by
  classical
  exact Finset.univ.filter (fun l => (∃ j, lab j = l) ∧ ∀ i, 2 ∣ blockGram G W lab q l i i)

/-- The odd characters of a mixed split. -/
noncomputable def oddLabels (G W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
    (q : (Fin r → ZMod 2) → ℕ) : Finset (Fin r → ZMod 2) := by
  classical
  exact Finset.univ.filter (fun l => (∃ j, lab j = l) ∧ ¬ ∀ i, 2 ∣ blockGram G W lab q l i i)

/-- The total rank `n_O` of the odd blocks. -/
noncomputable def oddRank (G W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
    (q : (Fin r → ZMod 2) → ℕ) : ℕ := by
  classical
  exact (Finset.univ.filter (fun j => lab j ∈ oddLabels G W lab q)).card

section General

variable {G : Matrix (Fin c) (Fin c) ℤ} {S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ}
  {W : Matrix (Fin c) (Fin c) ℤ} {lab : Fin c → (Fin r → ZMod 2)} {q : (Fin r → ZMod 2) → ℕ}

lemma mulVec_injective_of_det_ne (hdet : W.det ≠ 0) : Function.Injective W.mulVec := by
  intro y z h
  have h2 : W.adjugate *ᵥ (W *ᵥ y) = W.adjugate *ᵥ (W *ᵥ z) := by rw [h]
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.adjugate_mul, Matrix.smul_mulVec,
    Matrix.smul_mulVec, Matrix.one_mulVec, Matrix.one_mulVec] at h2
  exact smul_right_injective _ hdet h2

lemma cancel_right_of_det_ne (hdet : W.det ≠ 0) (X Y : Matrix (Fin c) (Fin c) ℤ)
    (h : X * W = Y * W) : X = Y := by
  have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
  rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
    Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
  exact smul_right_injective _ hdet h2

lemma S_mul_W (D : IsMixedSplit G S W lab q) (a : Fin r → ZMod 2) :
    S a * W = Matrix.of fun i j => charSign (lab j) a * W i j := by
  ext i j
  have h := congrFun (D.eig a j) i
  simp only [Matrix.mulVec, dotProduct, Pi.smul_apply, smul_eq_mul] at h
  simp only [Matrix.mul_apply, Matrix.of_apply]
  exact h

/-- **`S a` is determined by the values of the labels.** -/
theorem mixed_determined (D : IsMixedSplit G S W lab q) (a b : Fin r → ZMod 2)
    (h : ∀ j, lab j ⬝ᵥ a = lab j ⬝ᵥ b) : S a = S b := by
  apply cancel_right_of_det_ne D.det_ne
  rw [S_mul_W D, S_mul_W D]
  ext i j
  simp only [Matrix.of_apply, charSign, h j]

lemma blockGram_symm (hG : Gᵀ = G) (l : Fin r → ZMod 2) :
    (blockGram G W lab q l)ᵀ = blockGram G W lab q l := by
  ext i j
  simp only [blockGram, Matrix.transpose_apply, Matrix.of_apply]
  have h : (Wᵀ * G * W)ᵀ = Wᵀ * G * W := by
    rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, hG,
      Matrix.mul_assoc]
  have hij := congrFun (congrFun h i.1) j.1
  rw [Matrix.transpose_apply] at hij
  rw [hij]

/-- The inclusion of the coordinates labelled `l`. -/
def incl (lab : Fin c → (Fin r → ZMod 2)) (l : Fin r → ZMod 2) :
    Matrix (Fin c) {j // lab j = l} ℤ :=
  Matrix.of fun i j => if i = j.1 then 1 else 0

lemma incl_mulVec_apply (l : Fin r → ZMod 2) (x : {j // lab j = l} → ℤ) (j : {j // lab j = l}) :
    (incl lab l *ᵥ x) j.1 = x j := by
  simp only [incl, Matrix.mulVec, dotProduct, Matrix.of_apply, ite_mul, one_mul, zero_mul]
  rw [Finset.sum_eq_single j]
  · simp
  · intro b _ hb
    rw [if_neg]
    intro h
    exact hb (Subtype.ext h.symm)
  · intro h; exact absurd (Finset.mem_univ j) h

lemma incl_conj (M : Matrix (Fin c) (Fin c) ℤ) (l : Fin r → ZMod 2) :
    (incl lab l)ᵀ * M * incl lab l = M.submatrix Subtype.val Subtype.val := by
  ext i j
  simp [incl, Matrix.mul_apply, Matrix.transpose_apply, Matrix.of_apply,
    Matrix.submatrix_apply]

lemma bilin_rect {m : Type*} [Fintype m] (A : Matrix (Fin c) m ℤ) (M : Matrix (Fin c) (Fin c) ℤ)
    (x : m → ℤ) : x ⬝ᵥ ((Aᵀ * M * A) *ᵥ x) = (A *ᵥ x) ⬝ᵥ (M *ᵥ (A *ᵥ x)) := by
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
    Matrix.vecMul_transpose]

lemma submatrix_eq_smul_blockGram (D : IsMixedSplit G S W lab q) (l : Fin r → ZMod 2) :
    (Wᵀ * G * W).submatrix Subtype.val Subtype.val =
      ((q l : ℕ) : ℤ) • blockGram G W lab q l := by
  ext i j
  simp only [Matrix.submatrix_apply, Matrix.smul_apply, blockGram, Matrix.of_apply, smul_eq_mul]
  have hd := D.dvd i.1 j.1 (i.2.trans j.2.symm)
  rw [i.2] at hd
  exact (Int.mul_ediv_cancel' hd).symm

lemma blockGram_posDef (D : IsMixedSplit G S W lab q)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (l : Fin r → ZMod 2)
    (x : {j // lab j = l} → ℤ) (hx : x ≠ 0) : 0 < x ⬝ᵥ (blockGram G W lab q l *ᵥ x) := by
  set y := incl lab l *ᵥ x with hy
  have hy0 : y ≠ 0 := by
    intro h
    apply hx
    funext j
    have := incl_mulVec_apply (lab := lab) l x j
    rw [← hy, h] at this
    simpa using this.symm
  have hWy : W *ᵥ y ≠ 0 := by
    intro h
    apply hy0
    apply mulVec_injective_of_det_ne D.det_ne
    rw [h, Matrix.mulVec_zero]
  have hp := hpos _ hWy
  rw [← bilin_conj] at hp
  have e : y ⬝ᵥ ((Wᵀ * G * W) *ᵥ y) =
      ((q l : ℕ) : ℤ) * (x ⬝ᵥ (blockGram G W lab q l *ᵥ x)) := by
    rw [hy, ← bilin_rect, incl_conj, submatrix_eq_smul_blockGram D,
      Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
  rw [e] at hp
  have hq : (0 : ℤ) < ((q l : ℕ) : ℤ) := by exact_mod_cast Nat.pos_of_ne_zero (D.q_ne l)
  by_contra hneg
  push_neg at hneg
  nlinarith

/-- **Even blocks have rank `≥ 8` and divisible by `8`.** -/
theorem mixed_even_rank (D : IsMixedSplit G S W lab q) (hG : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (l : Fin r → ZMod 2)
    (hne : ∃ j, lab j = l) (hev : ∀ i, 2 ∣ blockGram G W lab q l i i) :
    8 ≤ Fintype.card {j // lab j = l} ∧ 8 ∣ Fintype.card {j // lab j = l} := by
  classical
  set n := Fintype.card {j // lab j = l}
  let e : {j // lab j = l} ≃ Fin n := Fintype.equivFin _
  let H : Matrix (Fin n) (Fin n) ℤ := (blockGram G W lab q l).submatrix e.symm e.symm
  have hsym : Hᵀ = H := by
    simp only [H, Matrix.transpose_submatrix, blockGram_symm hG]
  have hposH : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x) := by
    intro x hx
    have hx' : (fun j => x (e j)) ≠ 0 := by
      intro h; apply hx; funext i
      have := congrFun h (e.symm i)
      simpa using this
    have := blockGram_posDef D hpos l (fun j => x (e j)) hx'
    convert this using 1
    simp only [H, dotProduct, Matrix.mulVec, Matrix.submatrix_apply]
    rw [← e.symm.sum_comp]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    congr 1
    · simp
    · rw [← e.symm.sum_comp]
      simp
  have hevH : ∀ i, 2 ∣ H i i := fun i => hev (e.symm i)
  have hdetH : H.det = 1 := by
    simp only [H, Matrix.det_submatrix_equiv_self]
    exact D.unimod l
  have hn : 0 < n := by
    obtain ⟨j, hj⟩ := hne
    exact Fintype.card_pos_iff.2 ⟨⟨j, hj⟩⟩
  exact ⟨even_unimodular_rank_ge_eight H hsym hposH hevH hdetH hn,
    eight_dvd_rank_of_even_unimodular H hsym hposH hevH hdetH⟩

end General

/-- **The combined count for a mixed split.** `|S(A)| ≤ 2^{|E|} · #(values of the odd
characters)`, `8 |E| + n_O ≤ c` and `8 ∣ n_O` (when `8 ∣ c`). -/
theorem card_range_le_mixed (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2)) (q : (Fin r → ZMod 2) → ℕ)
    (D : IsMixedSplit Γ.G S W lab q) (h8 : 8 ∣ c) :
    Nat.card (Set.range S) ≤ 2 ^ (evenLabels Γ.G W lab q).card *
      Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : oddLabels Γ.G W lab q) =>
        (l : Fin r → ZMod 2) ⬝ᵥ a)) ∧
    8 * (evenLabels Γ.G W lab q).card + oddRank Γ.G W lab q ≤ c ∧
    8 ∣ oddRank Γ.G W lab q := by
  classical
  set E := evenLabels Γ.G W lab q with hE
  set O := oddLabels Γ.G W lab q with hO
  have hmemE : ∀ l, l ∈ E ↔ (∃ j, lab j = l) ∧ ∀ i, 2 ∣ blockGram Γ.G W lab q l i i := by
    intro l; simp [hE, evenLabels]
  have hmemO : ∀ l, l ∈ O ↔ (∃ j, lab j = l) ∧ ¬ ∀ i, 2 ∣ blockGram Γ.G W lab q l i i := by
    intro l; simp [hO, oddLabels]
  have hEO : ∀ j, lab j ∈ E ∨ lab j ∈ O := by
    intro j
    by_cases hev : ∀ i, 2 ∣ blockGram Γ.G W lab q (lab j) i i
    · exact Or.inl ((hmemE _).2 ⟨⟨j, rfl⟩, hev⟩)
    · exact Or.inr ((hmemO _).2 ⟨⟨j, rfl⟩, hev⟩)
  have hEnO : ∀ l, l ∈ E → l ∉ O := by
    intro l h1 h2; exact ((hmemO l).1 h2).2 ((hmemE l).1 h1).2
  -- counting
  let fE : (Fin r → ZMod 2) → (E → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  let fO : (Fin r → ZMod 2) → (O → ZMod 2) := fun a l => (l : Fin r → ZMod 2) ⬝ᵥ a
  have hcount := card_range_le_mul S fE fO (fun a b h1 h2 => mixed_determined D a b (fun j => by
    rcases hEO j with h | h
    · exact congrFun h1 ⟨lab j, h⟩
    · exact congrFun h2 ⟨lab j, h⟩))
  have hfE : Nat.card (Set.range fE) ≤ 2 ^ E.card := R73.card_range_dot_le_pow E
  -- ranks
  let nl : (Fin r → ZMod 2) → ℕ := fun l => (Finset.univ.filter (fun j => lab j = l)).card
  have hnl : ∀ l, nl l = Fintype.card {j // lab j = l} := by
    intro l; simp only [nl]; rw [Fintype.card_subtype]
  have hEr : ∀ l ∈ E, 8 ≤ nl l ∧ 8 ∣ nl l := by
    intro l hl
    rw [hnl]
    exact mixed_even_rank D Γ.symm Γ.posDef l ((hmemE l).1 hl).1 ((hmemE l).1 hl).2
  have hsumE : ∑ l ∈ E, nl l = (Finset.univ.filter (fun j => lab j ∈ E)).card := by
    simp only [nl]
    rw [Finset.card_eq_sum_card_fiberwise (f := lab) (t := E) (fun j hj => by simpa using hj)]
    refine Finset.sum_congr rfl (fun l hl => ?_)
    congr 1
    ext j; simp only [Finset.mem_filter, Finset.mem_univ, true_and]
    constructor
    · intro h; exact ⟨by rw [h]; exact hl, h⟩
    · intro h; exact h.2
  have hsplit : (Finset.univ.filter (fun j => lab j ∈ E)).card + oddRank Γ.G W lab q = c := by
    have h := Finset.card_filter_add_card_filter_not (s := (Finset.univ : Finset (Fin c)))
      (fun j => lab j ∈ E)
    rw [Finset.card_univ, Fintype.card_fin] at h
    have hodd' : oddRank Γ.G W lab q =
        (Finset.univ.filter (fun j => ¬ lab j ∈ E)).card := by
      unfold oddRank
      congr 1
      ext j
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, ← hO]
      constructor
      · intro h1 h2; exact hEnO _ h2 h1
      · intro h1; rcases hEO j with h | h
        · exact absurd h h1
        · exact h
    omega
  have hE8 : 8 * E.card ≤ ∑ l ∈ E, nl l := by
    rw [mul_comm, ← smul_eq_mul, ← Finset.sum_const]
    exact Finset.sum_le_sum (fun l hl => (hEr l hl).1)
  have hEdvd : 8 ∣ ∑ l ∈ E, nl l := Finset.dvd_sum (fun l hl => (hEr l hl).2)
  refine ⟨le_trans hcount (Nat.mul_le_mul_right _ hfE), by omega, ?_⟩
  rw [hsumE] at hEdvd
  have : oddRank Γ.G W lab q = c - (Finset.univ.filter (fun j => lab j ∈ E)).card := by omega
  rw [this]
  exact Nat.dvd_sub h8 hEdvd

/-- **Statement L from a mixed-level split with the rank-weighted odd count.** Let `L` be type
zero with `|K| = 2^k` and let `(W, lab, q)` be a mixed-level split. If the odd characters take at
most `2^{δ + n_O/8}` values (`δ = c/2 − k`, `n_O` the total rank of the odd blocks), then
`8 r ≤ 5 c`. -/
theorem L_of_mixed_split (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (W : Matrix (Fin c) (Fin c) ℤ)
    (lab : Fin c → (Fin r → ZMod 2)) (q : (Fin r → ZMod 2) → ℕ)
    (D : IsMixedSplit Γ.G L.S W lab q)
    (hodd : Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : oddLabels Γ.G W lab q) =>
        (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 2 ^ (c / 2 - k + oddRank Γ.G W lab q / 8)) :
    8 * r ≤ 5 * c := by
  obtain ⟨hcnt, hrk, hdvd⟩ := card_range_le_mixed Γ L.S W lab q D h8
  apply L_of_image_le_deficiency h8 Γ L F hT hk
    (e := (evenLabels Γ.G W lab q).card + (c / 2 - k + oddRank Γ.G W lab q / 8))
  · calc Nat.card (Set.range L.S) ≤ 2 ^ (evenLabels Γ.G W lab q).card *
          2 ^ (c / 2 - k + oddRank Γ.G W lab q / 8) := le_trans hcnt (Nat.mul_le_mul_left _ hodd)
      _ = _ := by rw [← pow_add]
  · obtain ⟨u, hu⟩ := hdvd
    obtain ⟨v, hv⟩ := h8
    have : oddRank Γ.G W lab q / 8 = u := by omega
    omega

/-- **The `δ + 1` form** (R73's shape): if the odd characters take at most `2^{δ+1}` values then
`8 r ≤ 5 c` (since `n_O ≥ 8` as soon as there is an odd character). -/
theorem L_of_mixed_split_deltaOne (h8 : 8 ∣ c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (W : Matrix (Fin c) (Fin c) ℤ)
    (lab : Fin c → (Fin r → ZMod 2)) (q : (Fin r → ZMod 2) → ℕ)
    (D : IsMixedSplit Γ.G L.S W lab q)
    (hodd : Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : oddLabels Γ.G W lab q) =>
        (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 2 ^ (c / 2 - k + 1)) :
    8 * r ≤ 5 * c := by
  classical
  obtain ⟨-, -, hdvd⟩ := card_range_le_mixed Γ L.S W lab q D h8
  by_cases hO : (oddLabels Γ.G W lab q).Nonempty
  · apply L_of_mixed_split h8 Γ L F hT hk W lab q D
    refine le_trans hodd (Nat.pow_le_pow_right (by norm_num) ?_)
    have hpos : 0 < oddRank Γ.G W lab q := by
      obtain ⟨l, hl⟩ := hO
      have hl' := hl
      simp only [oddLabels, Finset.mem_filter, Finset.mem_univ, true_and] at hl'
      obtain ⟨j, hj⟩ := hl'.1
      unfold oddRank
      exact Finset.card_pos.2 ⟨j, by simp [hj, hl]⟩
    obtain ⟨u, hu⟩ := hdvd
    have : 1 ≤ oddRank Γ.G W lab q / 8 := by omega
    omega
  · apply L_of_mixed_split h8 Γ L F hT hk W lab q D
    rw [Finset.not_nonempty_iff_eq_empty] at hO
    have h1 : Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : oddLabels Γ.G W lab q) =>
        (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 1 := by
      have := R73.card_range_dot_le_pow (r := r) (oddLabels Γ.G W lab q)
      rw [hO] at this ⊢
      simpa using this
    exact le_trans h1 (Nat.one_le_two_pow)

end R74
end B905.LatticeL
