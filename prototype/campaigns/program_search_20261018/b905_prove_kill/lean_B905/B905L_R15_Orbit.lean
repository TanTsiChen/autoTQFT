import B905L_R15_Perm

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 5): block permutations of a lifted action, orbits, and the conjugation argument

For a block lattice `Γ` of `t` blocks of rank 8 (`IsBlockGram8`):

* `MapsBlock S i j`: the columns of block `i` of `S` are supported in block `j`; every isometry maps
  each block into a unique block (`exists_mapsBlock`, `mapsBlock_unique`).
* `sig L a`: the block permutation of the element `a`; `sig_add`: it is a homomorphism.
* `triv_transfer` (**conjugation argument**): if `a` acts trivially (isometry and phases) on
  block `i` and `g` maps block `j` to block `i`, then `a` acts trivially on block `j`.
* `card_le_pres_mul_orbits`: `2^r ≤ |P| · ∏_{i ∈ Rep} |orbit i|`, where `P` is the subgroup of
  block-preserving elements and `Rep` a set of orbit representatives.
-/

open Matrix

namespace B905.LatticeL
namespace R15

open R13 K11

variable {r t : ℕ}

/-- The columns of block `i` of `S` are supported in block `j`. -/
def MapsBlock (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) (i j : Fin t) : Prop :=
  ∀ k l, blk l = i → blk k ≠ j → S k l = 0

theorem exists_mapsBlock (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) (hiso : Sᵀ * Γ.G * S = Γ.G) (i : Fin t) :
    ∃ j, MapsBlock S i j := by
  obtain ⟨σ, hσ⟩ := R10.isometry_permutes_blocks hG hiso
  refine ⟨σ i, fun k l hl hk => ?_⟩
  have h := congrFun (congrFun (hσ i) k) l
  simp only [R10.blockProj, Matrix.mul_diagonal, Matrix.diagonal_mul] at h
  have hl' : l.val / 8 = i.val := congrArg Fin.val hl
  have hk' : ¬ k.val / 8 = (σ i).val := fun h' => hk (Fin.ext h')
  rw [if_pos hl', if_neg hk', mul_one, zero_mul] at h
  exact h

/-- A block of coordinates is nonempty: its first coordinate. -/
def blockStart (i : Fin t) : Fin (8 * t) := ⟨8 * i.val, by have := i.2; omega⟩

lemma blk_blockStart (i : Fin t) : blk (blockStart i) = i := by
  apply Fin.ext; simp only [blk, blockStart]; omega

theorem mapsBlock_unique {S X : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (hXS : X * S = 1)
    {i j j' : Fin t} (h : MapsBlock S i j) (h' : MapsBlock S i j') : j = j' := by
  by_contra hne
  set l := blockStart i
  have hcol : ∀ k, S k l = 0 := by
    intro k
    by_cases hk : blk k = j
    · exact h' k l (blk_blockStart i) (fun h2 => hne (hk.symm.trans h2))
    · exact h k l (blk_blockStart i) hk
  have := congrFun (congrFun hXS l) l
  rw [Matrix.mul_apply, Matrix.one_apply_eq] at this
  simp [hcol] at this

lemma mapsBlock_mul {S T : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} {i j k : Fin t}
    (hS : MapsBlock S i j) (hT : MapsBlock T j k) : MapsBlock (T * S) i k := by
  intro p l hl hp
  rw [Matrix.mul_apply]
  refine Finset.sum_eq_zero (fun m _ => ?_)
  by_cases hm : blk m = j
  · rw [hT p m hm hp, zero_mul]
  · rw [hS m l hl hm, mul_zero]

lemma mapsBlock_one (i : Fin t) : MapsBlock (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) i i := by
  intro k l hl hk
  rw [Matrix.one_apply_ne]
  intro h; rw [h] at hk; exact hk hl

lemma left_inv_of_action {G : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (L : LiftedAction G r)
    (a : Fin r → ZMod 2) : L.S a * L.S a = 1 := by
  rw [← L.S_add, add_self_fun, L.S_zero]

variable {Γ : GramData (8 * t)}

/-- The block permutation of an element. -/
noncomputable def sig (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (i : Fin t) : Fin t :=
  Classical.choose (exists_mapsBlock Γ hG (L.S a) (L.isometry a) i)

lemma sig_spec (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (i : Fin t) : MapsBlock (L.S a) i (sig hG L a i) :=
  Classical.choose_spec (exists_mapsBlock Γ hG (L.S a) (L.isometry a) i)

lemma sig_eq_iff (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (i j : Fin t) : sig hG L a i = j ↔ MapsBlock (L.S a) i j := by
  constructor
  · rintro rfl; exact sig_spec hG L a i
  · intro h
    exact mapsBlock_unique (left_inv_of_action L a) (sig_spec hG L a i) h

lemma sig_add (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (i : Fin t) : sig hG L (a + b) i = sig hG L a (sig hG L b i) := by
  rw [sig_eq_iff, L.S_add]
  exact mapsBlock_mul (sig_spec hG L b i) (sig_spec hG L a _)

lemma sig_zero (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (i : Fin t) :
    sig hG L 0 i = i := by
  rw [sig_eq_iff, L.S_zero]; exact mapsBlock_one i

lemma sig_invol (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (i : Fin t) : sig hG L a (sig hG L a i) = i := by
  rw [← sig_add, add_self_fun, sig_zero]

lemma sig_comm (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (i : Fin t) : sig hG L a (sig hG L b i) = sig hG L b (sig hG L a i) := by
  rw [← sig_add, ← sig_add, add_comm]

lemma blockGram8_iff_sig (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r)
    (a : Fin r → ZMod 2) : R9.IsBlockGram8 (L.S a) ↔ ∀ i, sig hG L a i = i := by
  constructor
  · intro h i
    rw [sig_eq_iff]
    intro k l hl hk
    rw [isBlockGram8_iff_blk] at h
    exact h k l (fun h' => hk (h'.trans hl))
  · intro h
    rw [isBlockGram8_iff_blk]
    intro k l hkl
    have := (sig_eq_iff hG L a (blk l) (blk l)).1 (h _)
    exact this k l rfl hkl

/-! ### The conjugation argument -/

/-- `Fbit` vanishes on vectors supported where `S` is the identity (columnwise). -/
lemma Fbit_of_fixed_support {c : ℕ} (G S : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ)
    (hx : ∀ p, x p ≠ 0 → ∀ u, S u p = (1 : Matrix (Fin c) (Fin c) ℤ) u p) : Fbit G S x = 0 := by
  unfold Fbit
  have h0 : (∑ i, ∑ j, if i < j then (lowerC G - Sᵀ * lowerC G * S) i j * x i * x j else 0 : ℤ)
      = 0 := by
    refine Finset.sum_eq_zero (fun p _ => Finset.sum_eq_zero (fun q _ => ?_))
    split_ifs
    · by_cases hp : x p = 0
      · rw [hp, mul_zero, zero_mul]
      by_cases hq : x q = 0
      · rw [hq, mul_zero]
      have hcp : ∀ u, S u p = (1 : Matrix (Fin c) (Fin c) ℤ) u p := hx p hp
      have hcq : ∀ u, S u q = (1 : Matrix (Fin c) (Fin c) ℤ) u q := hx q hq
      have : (Sᵀ * lowerC G * S) p q = lowerC G p q := by
        rw [Matrix.mul_apply]
        simp only [hcq, Matrix.mul_apply, transpose_apply, hcp]
        simp [Matrix.one_apply]
      rw [Matrix.sub_apply, this, sub_self, zero_mul, zero_mul]
    · rfl
  rw [h0, Int.cast_zero]

/-- **Conjugation argument.** -/
theorem triv_transfer {G : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (L : LiftedAction G r)
    (a g : Fin r → ZMod 2) (i j : Fin t)
    (hg : MapsBlock (L.S g) j i)
    (hcol : ∀ k l, blk l = i → L.S a k l = (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l)
    (ht : ∀ k, blk k = i → L.t a k = 0) :
    (∀ k l, blk l = j → L.S a k l = (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l) ∧
      (∀ k, blk k = j → L.t a k = 0) := by
  have hcomm : L.S g * L.S a = L.S a * L.S g := by rw [← L.S_add, ← L.S_add, add_comm]
  have hgg : L.S g * L.S g = 1 := left_inv_of_action L g
  have hAG : ∀ m l, blk l = j → (L.S a * L.S g) m l = L.S g m l := by
    intro m l hl
    have e : ∀ p, L.S a m p * L.S g p l = (1 : Matrix _ _ ℤ) m p * L.S g p l := by
      intro p
      by_cases hp : blk p = i
      · rw [hcol m p hp]
      · rw [hg p l hl hp, mul_zero, mul_zero]
    rw [Matrix.mul_apply, Finset.sum_congr rfl (fun p _ => e p), ← Matrix.mul_apply,
      Matrix.one_mul]
  have hS : ∀ k l, blk l = j → L.S a k l = (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l := by
    intro k l hl
    have e1 : L.S a = L.S g * (L.S a * L.S g) := by
      rw [← hcomm, ← Matrix.mul_assoc, hgg, Matrix.one_mul]
    rw [e1, Matrix.mul_apply]
    have e2 : ∀ m, L.S g k m * (L.S a * L.S g) m l = L.S g k m * L.S g m l := by
      intro m; rw [hAG m l hl]
    rw [Finset.sum_congr rfl (fun m _ => e2 m), ← Matrix.mul_apply, hgg]
  refine ⟨hS, fun k hk => ?_⟩
  have c1 := L.cocycle a g k
  have c2 := L.cocycle g a k
  rw [add_comm g a] at c2
  have hF1 : Fbit G (L.S a) (fun m => L.S g m k) = 0 := by
    apply Fbit_of_fixed_support
    intro p hp u
    have hpi : blk p = i := by
      by_contra hne
      exact hp (hg p k hk hne)
    exact hcol u p hpi
  have hsum1 : ∑ p, L.t a p * ((L.S g p k : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
    refine Finset.sum_eq_zero (fun p _ => ?_)
    by_cases hp : blk p = i
    · rw [ht p hp, zero_mul]
    · rw [hg p k hk hp, Int.cast_zero, mul_zero]
  have hcolk : (fun m => L.S a m k) = fun m => (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) m k :=
    funext (fun m => hS m k hk)
  have hsum2 : ∑ p, L.t g p * ((L.S a p k : ℤ) : ZMod (2 ^ (r + 1))) = L.t g k := by
    rw [show (fun p => L.t g p * ((L.S a p k : ℤ) : ZMod (2 ^ (r + 1)))) =
      fun p => L.t g p * (((1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) p k : ℤ) :
        ZMod (2 ^ (r + 1))) from funext (fun p => by rw [hS p k hk])]
    exact sum_mul_one_col _ k
  rw [hsum1, hF1] at c1
  rw [hsum2, hcolk, Fbit_basis] at c2
  simp only [ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero] at c1 c2
  have := c1.symm.trans c2
  calc L.t a k = L.t a k + L.t g k - L.t g k := by ring
    _ = 0 := by rw [← this]; ring


/-! ### Orbits and the counting bound -/

/-- The orbit of block `i`. -/
noncomputable def orbF (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (i : Fin t) :
    Finset (Fin t) :=
  Finset.univ.image (fun a => sig hG L a i)

/-- Orbit representatives: the blocks that are minimal in their orbit. -/
noncomputable def repF (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) : Finset (Fin t) :=
  Finset.univ.filter (fun i => ∀ a, i ≤ sig hG L a i)

/-- The block-preserving elements. -/
noncomputable def presF (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) :
    Finset (Fin r → ZMod 2) :=
  Finset.univ.filter (fun a => ∀ i, sig hG L a i = i)

lemma mem_orbF (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (i j : Fin t) :
    j ∈ orbF hG L i ↔ ∃ a, sig hG L a i = j := by
  simp [orbF]

lemma exists_rep (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (j : Fin t) :
    ∃ i ∈ repF hG L, ∃ a, sig hG L a i = j := by
  classical
  have hne : (orbF hG L j).Nonempty := ⟨j, (mem_orbF hG L j j).2 ⟨0, sig_zero hG L j⟩⟩
  obtain ⟨a0, ha0⟩ := (mem_orbF hG L j _).1 ((orbF hG L j).min'_mem hne)
  refine ⟨(orbF hG L j).min' hne, ?_, a0, ?_⟩
  · simp only [repF, Finset.mem_filter, Finset.mem_univ, true_and]
    intro b
    apply Finset.min'_le
    exact (mem_orbF hG L j _).2 ⟨b + a0, by rw [sig_add, ha0]⟩
  · rw [← ha0, sig_invol]

lemma rep_eq (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) {i i' : Fin t}
    (hi : i ∈ repF hG L) (hi' : i' ∈ repF hG L) (a : Fin r → ZMod 2) (h : sig hG L a i = i') :
    i = i' := by
  simp only [repF, Finset.mem_filter, Finset.mem_univ, true_and] at hi hi'
  have h1 := hi a
  have h2 := hi' a
  rw [h] at h1
  have h3 : sig hG L a i' = i := by rw [← h, sig_invol]
  rw [h3] at h2
  exact le_antisymm h1 h2

/-- **The orbits partition the blocks.** -/
theorem sum_orbits (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) :
    ∑ i ∈ repF hG L, (orbF hG L i).card = t := by
  classical
  have hU : (repF hG L).biUnion (orbF hG L) = Finset.univ := by
    apply Finset.eq_univ_of_forall
    intro j
    obtain ⟨i, hi, a, ha⟩ := exists_rep hG L j
    exact Finset.mem_biUnion.2 ⟨i, hi, (mem_orbF hG L i j).2 ⟨a, ha⟩⟩
  have hD : ((repF hG L) : Set (Fin t)).PairwiseDisjoint (orbF hG L) := by
    intro i hi i' hi' hne
    rw [Function.onFun, Finset.disjoint_left]
    intro j hj hj'
    obtain ⟨a, ha⟩ := (mem_orbF hG L i j).1 hj
    obtain ⟨b, hb⟩ := (mem_orbF hG L i' j).1 hj'
    apply hne
    apply rep_eq hG L hi hi' (b + a)
    rw [sig_add, ha, ← hb, sig_invol]
  have := Finset.card_biUnion hD
  rw [hU, Finset.card_univ, Fintype.card_fin] at this
  exact this.symm

/-- **Counting bound**: `2^r ≤ |P| · ∏_{i ∈ Rep} |orbit i|`. -/
theorem card_le_pres_mul_orbits (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) :
    2 ^ r ≤ (presF hG L).card * ∏ i ∈ repF hG L, (orbF hG L i).card := by
  classical
  set Φ : (Fin r → ZMod 2) → ((repF hG L) → Fin t) := fun a i => sig hG L a i with hΦ
  have hcard : (Finset.univ : Finset (Fin r → ZMod 2)).card = 2 ^ r := by
    rw [Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have h1 : (Finset.univ : Finset (Fin r → ZMod 2)).card ≤
      (presF hG L).card * (Finset.univ.image Φ).card := by
    apply Finset.card_le_mul_card_image
    intro φ hφ
    obtain ⟨a0, _, rfl⟩ := Finset.mem_image.1 hφ
    have hsub : Finset.univ.filter (fun a => Φ a = Φ a0) ⊆
        (presF hG L).image (fun p => a0 + p) := by
      intro a ha
      simp only [Finset.mem_filter, Finset.mem_univ, true_and] at ha
      refine Finset.mem_image.2 ⟨a0 + a, ?_, by rw [← add_assoc, add_self_fun, zero_add]⟩
      simp only [presF, Finset.mem_filter, Finset.mem_univ, true_and]
      intro j
      obtain ⟨i, hi, b, hb⟩ := exists_rep hG L j
      have hai : sig hG L a i = sig hG L a0 i := congrFun ha ⟨i, hi⟩
      have hfix : sig hG L (a0 + a) i = i := by rw [sig_add, hai, sig_invol]
      rw [← hb, sig_comm, hfix]
    exact (Finset.card_le_card hsub).trans Finset.card_image_le
  have h2 : Finset.univ.image Φ ⊆ Fintype.piFinset (fun i : repF hG L => orbF hG L i) := by
    intro φ hφ
    obtain ⟨a, _, rfl⟩ := Finset.mem_image.1 hφ
    rw [Fintype.mem_piFinset]
    intro i
    exact (mem_orbF hG L i _).2 ⟨a, rfl⟩
  have h3 := Finset.card_le_card h2
  rw [Fintype.card_piFinset, Finset.prod_coe_sort (repF hG L) (fun i => (orbF hG L i).card)] at h3
  rw [← hcard]
  exact h1.trans (Nat.mul_le_mul_left _ h3)

end R15
end B905.LatticeL
