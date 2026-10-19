import B905L_R14_Local

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 14 (part 2): projections to a summand, and Statement L for block-preserving actions on
`8 × 8` block lattices whose block projections are anomaly-free

* `projU`: for an action preserving `ℤ^{n+m} = ℤ^n ⊥ ℤ^m`, the action on the first summand, as a
  `LiftedAction` (faithfulness is supplied as a hypothesis).
* `projU_faithful_of_compl`: restricted to a complement of the subgroup acting trivially on the
  first summand (`restrictSub`), the projection is faithful.
* `rank_le_of_locallyTypeZero`: **block-preserving actions on a block lattice of rank-8 blocks
  (`IsBlockGram8`) all of whose block projections are anomaly-free satisfy `r ≤ 5t`.** No global
  type-zero hypothesis and no `FixedData` are needed.
* `LHoldsOnBlocks8_of_locallyTypeZero`: the same, in the form `8 r ≤ 5 (8 t)`.
-/

open Matrix

namespace B905.LatticeL
namespace R14

open K11 R8

/-! ### The projection to the first summand -/

section Proj

variable {n m r : ℕ}

/-- **The action on the first summand** of an action preserving `ℤ^n ⊥ ℤ^m`, given that it is
faithful there. -/
def projU (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subU n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.castAdd m i) = 0) → a = 0) :
    LiftedAction (gramU Γ hG).G r where
  S a := subU n m n m (L.S a)
  t a i := L.t a (Fin.castAdd m i)
  S_zero := by rw [L.S_zero, subU_one]
  t_zero := by funext i; rw [L.t_zero]; rfl
  isometry a := by
    show (subU n m n m (L.S a))ᵀ * subU n m n m Γ.G * subU n m n m (L.S a) = subU n m n m Γ.G
    rw [← subU_transpose, ← subU_mul _ _ (hS a).transpose,
      ← subU_mul _ _ ((hS a).transpose.mul hG), L.isometry]
  S_add a b := by rw [L.S_add, subU_mul _ _ (hS a)]
  cocycle a b i := by
    have hc := L.cocycle a b (Fin.castAdd m i)
    rw [Fin.sum_univ_add] at hc
    simp only [(hS b).ru, Int.cast_zero, mul_zero, Finset.sum_const_zero, add_zero] at hc
    rw [hc]
    have hcol : (fun k => L.S b k (Fin.castAdd m i)) =
        Fin.append (fun k => subU n m n m (L.S b) k i) (0 : Fin m → ℤ) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · simp only [Fin.append_left, subU, Matrix.of_apply]
      · simp only [Fin.append_right, Pi.zero_apply, (hS b).ru]
    rw [hcol, Fbit_appendU hG (hS a)]
    rfl
  faithful a hS1 ht := hfaith a hS1 (fun i => congrFun ht i)

lemma projU_phase (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subU n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.castAdd m i) = 0) → a = 0)
    (a : Fin r → ZMod 2) (x : Fin n → ℤ) :
    phase (projU Γ hG L hS hfaith) a x = phase L a (Fin.append x 0) := by
  rw [phase_appendU hG L a (hS a)]
  rfl

lemma blockR_phase (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (h : TrivOnU n m L) (a : Fin r → ZMod 2) (y : Fin m → ℤ) :
    phase (blockR Γ hG L h) a y = phase L a (Fin.append 0 y) := by
  rw [phase_appendR hG L a (h.blk a)]
  rfl

variable {r0 : ℕ}

/-- The renormalized numerator on the first summand when `S_{ι a}` is the identity there. -/
lemma numZ_castAdd {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (a : Fin r0 → ZMod 2) (hS : IsBlockDiag n m n m (L.S (ι a)))
    (hS1 : subU n m n m (L.S (ι a)) = 1) (i : Fin n) :
    numZ ι L a (Fin.castAdd m i) = 2 ^ r0 * tZ L (ι a) (Fin.castAdd m i) := by
  have hv : vecMul (sigmaZ ι L) (L.S (ι a)) (Fin.castAdd m i) =
      sigmaZ ι L (Fin.castAdd m i) := by
    simp only [vecMul, dotProduct, Fin.sum_univ_add, hS.ru, mul_zero,
      Finset.sum_const_zero, add_zero]
    rw [Finset.sum_eq_single i]
    · have := congrFun (congrFun hS1 i) i
      simp only [subU, Matrix.of_apply, Matrix.one_apply_eq] at this
      rw [this, mul_one]
    · intro j _ hj
      have := congrFun (congrFun hS1 j) i
      simp only [subU, Matrix.of_apply, Matrix.one_apply_ne hj] at this
      rw [this, mul_zero]
    · intro h; exact absurd (Finset.mem_univ i) h
  simp only [numZ, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, hv, sub_self, sub_zero]

/-- On a complement of the subgroup acting trivially on the first summand, the renormalized
action is faithful on the first summand. -/
lemma projU_faithful_of_compl {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (hι : Function.Injective ι) (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hC : ∀ a, ι a ∈ trivU n m L hS → ι a = 0) (a : Fin r0 → ZMod 2)
    (hS1 : subU n m n m ((restrictSub ι L hι).S a) = 1)
    (ht : ∀ i, (restrictSub ι L hι).t a (Fin.castAdd m i) = 0) : a = 0 := by
  apply hι
  rw [map_zero]
  apply hC a
  refine ⟨hS1, fun i => ?_⟩
  have hti := ht i
  change ((nZ ι L a (Fin.castAdd m i) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 at hti
  have hn := two_pow_mul_nZ ι L a (Fin.castAdd m i)
  rw [numZ_castAdd ι L a (hS (ι a)) hS1] at hn
  obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).1 hti
  rw [← cast_tZ]
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).2
  refine ⟨k, ?_⟩
  have hpos : (2 ^ r0 : ℤ) ≠ 0 := by positivity
  apply mul_left_cancel₀ hpos
  rw [← hn, hk]
  push_cast
  ring

end Proj

/-! ### Blocks of size 8 -/

section Blocks8

/-- The coordinates of the `i`-th block of size 8 in `Fin (8 t)`. -/
def blockEmb (t : ℕ) (i : Fin t) : Fin 8 → Fin (8 * t) :=
  fun p => ⟨8 * i.val + p.val, by have := i.2; have := p.2; omega⟩

lemma blockEmb_injective (t : ℕ) (i : Fin t) : Function.Injective (blockEmb t i) := by
  intro p q h
  have := congrArg Fin.val h
  simp only [blockEmb] at this
  exact Fin.ext (by omega)

lemma embV_apply_eq {c k : ℕ} (κ : Fin k → Fin c) (hκ : Function.Injective κ) (y : Fin k → ℤ)
    (q : Fin k) : embV κ y (κ q) = y q := by
  unfold embV
  rw [Finset.sum_eq_single q]
  · rw [if_pos rfl]
  · intro p _ hp
    rw [if_neg (fun h => hp (hκ h))]
  · intro h; exact absurd (Finset.mem_univ q) h

lemma embV_apply_ne {c k : ℕ} (κ : Fin k → Fin c) (y : Fin k → ℤ) (i : Fin c)
    (hi : ∀ p, κ p ≠ i) : embV κ y i = 0 := by
  unfold embV
  exact Finset.sum_eq_zero (fun p _ => if_neg (hi p))

lemma blockEmb_div (t : ℕ) (i : Fin t) (p : Fin 8) : (blockEmb t i p).val / 8 = i.val := by
  simp only [blockEmb]
  have := p.2
  omega

lemma mem_block_iff (t : ℕ) (i : Fin t) (k : Fin (8 * t)) :
    (∃ p, blockEmb t i p = k) ↔ k.val / 8 = i.val := by
  constructor
  · rintro ⟨p, rfl⟩; exact blockEmb_div t i p
  · intro h
    refine ⟨⟨k.val - 8 * i.val, by omega⟩, Fin.ext ?_⟩
    simp only [blockEmb]
    omega

/-- A block-diagonal matrix maps vectors supported on block `i` to vectors supported on block
`i`, acting there by its diagonal block. -/
lemma mulVec_embV {t : ℕ} (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) (hS : R9.IsBlockGram8 S)
    (i : Fin t) (y : Fin 8 → ℤ) :
    S *ᵥ embV (blockEmb t i) y = embV (blockEmb t i) (blockOf S (blockEmb t i) *ᵥ y) := by
  funext k
  have hL : (S *ᵥ embV (blockEmb t i) y) k = ∑ p, S k (blockEmb t i p) * y p := by
    simp only [mulVec, dotProduct, embV, Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun p _ => ?_)
    rw [Finset.sum_eq_single (blockEmb t i p)]
    · rw [if_pos rfl]
    · intro l _ hl; rw [if_neg (fun h => hl h.symm), mul_zero]
    · intro h; exact absurd (Finset.mem_univ _) h
  rw [hL]
  by_cases hk : k.val / 8 = i.val
  · obtain ⟨q, rfl⟩ := (mem_block_iff t i k).2 hk
    rw [embV_apply_eq _ (blockEmb_injective t i)]
    simp only [mulVec, dotProduct, blockOf, Matrix.of_apply]
  · rw [embV_apply_ne _ _ _ (fun p hp => hk ((mem_block_iff t i k).1 ⟨p, hp⟩))]
    refine Finset.sum_eq_zero (fun p _ => ?_)
    rw [hS k _ (by rw [blockEmb_div]; exact hk), zero_mul]

lemma embV_fixed {t : ℕ} (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) (hS : R9.IsBlockGram8 S)
    (i : Fin t) (y : Fin 8 → ℤ) (hy : blockOf S (blockEmb t i) *ᵥ y = y) :
    S *ᵥ embV (blockEmb t i) y = embV (blockEmb t i) y := by
  rw [mulVec_embV S hS, hy]

lemma embV_last (t : ℕ) (y : Fin 8 → ℤ) :
    (embV (blockEmb (t + 1) (Fin.last t)) y : Fin (8 * t + 8) → ℤ) =
      Fin.append (0 : Fin (8 * t) → ℤ) y := by
  funext k
  refine Fin.addCases (fun j => ?_) (fun j => ?_) k
  · rw [Fin.append_left, Pi.zero_apply]
    apply embV_apply_ne
    intro p hp
    have := congrArg Fin.val hp
    simp only [blockEmb, Fin.val_last, Fin.val_castAdd] at this
    have := j.2
    omega
  · rw [Fin.append_right]
    have : (Fin.natAdd (8 * t) j : Fin (8 * t + 8)) = blockEmb (t + 1) (Fin.last t) j := by
      apply Fin.ext
      simp only [blockEmb, Fin.val_last, Fin.val_natAdd]
    rw [this, embV_apply_eq _ (blockEmb_injective _ _)]

lemma embV_castSucc (t : ℕ) (i : Fin t) (y : Fin 8 → ℤ) :
    (embV (blockEmb (t + 1) i.castSucc) y : Fin (8 * t + 8) → ℤ) =
      Fin.append (embV (blockEmb t i) y) (0 : Fin 8 → ℤ) := by
  funext k
  refine Fin.addCases (fun j => ?_) (fun j => ?_) k
  · rw [Fin.append_left]
    by_cases hj : j.val / 8 = i.val
    · obtain ⟨q, rfl⟩ := (mem_block_iff t i j).2 hj
      have : (Fin.castAdd 8 (blockEmb t i q) : Fin (8 * t + 8)) = blockEmb (t + 1) i.castSucc q := by
        apply Fin.ext
        simp only [blockEmb, Fin.val_castAdd, Fin.val_castSucc]
      rw [this, embV_apply_eq _ (blockEmb_injective _ _), embV_apply_eq _ (blockEmb_injective _ _)]
    · rw [embV_apply_ne _ _ _ (fun p hp => hj ((mem_block_iff t i j).1 ⟨p, hp⟩))]
      apply embV_apply_ne
      intro p hp
      have := congrArg Fin.val hp
      simp only [blockEmb, Fin.val_castAdd, Fin.val_castSucc] at this
      have := p.2
      apply hj
      omega
  · rw [Fin.append_right, Pi.zero_apply]
    apply embV_apply_ne
    intro p hp
    have := congrArg Fin.val hp
    simp only [blockEmb, Fin.val_natAdd, Fin.val_castSucc] at this
    have := i.2
    have := p.2
    omega

lemma isBlockDiag_of_blockGram8 {t : ℕ} (M : Matrix (Fin (8 * t + 8)) (Fin (8 * t + 8)) ℤ)
    (h : R9.IsBlockGram8 (t := t + 1) M) : IsBlockDiag (8 * t) 8 (8 * t) 8 M where
  ur i j := h _ _ (by
    simp only [Fin.val_castAdd, Fin.val_natAdd]
    have := i.2; have := j.2
    omega)
  ru i j := h _ _ (by
    simp only [Fin.val_castAdd, Fin.val_natAdd]
    have := i.2; have := j.2
    omega)

lemma blockGram8_subU {t : ℕ} (M : Matrix (Fin (8 * t + 8)) (Fin (8 * t + 8)) ℤ)
    (h : R9.IsBlockGram8 (t := t + 1) M) : R9.IsBlockGram8 (t := t) (subU (8 * t) 8 (8 * t) 8 M) :=
  fun i j hij => h _ _ (by simpa only [Fin.val_castAdd] using hij)

end Blocks8

/-! ### The main theorem -/

lemma rank_zero_of_dim_zero {r : ℕ} {G : Matrix (Fin (8 * 0)) (Fin (8 * 0)) ℤ}
    (L : LiftedAction G r) : r = 0 := by
  by_contra hr
  have hr' : 0 < r := Nat.pos_of_ne_zero hr
  set a : Fin r → ZMod 2 := Pi.single ⟨0, hr'⟩ 1
  have h0 : a = 0 := L.faithful a (by ext i; exact absurd i.2 (by omega))
    (by funext i; exact absurd i.2 (by omega))
  have := congrFun h0 ⟨0, hr'⟩
  simp [a] at this

/-- **Statement L for block-preserving actions with anomaly-free block projections.** Let `G`
be a block lattice of `t` blocks of rank 8 (`IsBlockGram8`; each block is then even, unimodular
and positive definite, hence `≅ E₈`, but this is not needed here), and let a lifted action of
`F₂^r` preserve every block. If every element has type zero on every block
(`LocalTypeZero`), then `r ≤ 5 t`. -/
theorem rank_le_of_locallyTypeZero : ∀ (t r : ℕ) (Γ : GramData (8 * t)) (_ : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (_ : ∀ a, R9.IsBlockGram8 (L.S a))
    (_ : ∀ a (i : Fin t), LocalTypeZero L a (blockEmb t i)), r ≤ 5 * t := by
  intro t
  induction t with
  | zero =>
    intro r Γ _ L _ _
    have := rank_zero_of_dim_zero L
    omega
  | succ t ih =>
    intro r Γ hG L hS hloc
    classical
    have hG' : IsBlockDiag (8 * t) 8 (8 * t) 8 Γ.G := isBlockDiag_of_blockGram8 Γ.G hG
    have hSb : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L.S a) :=
      fun a => isBlockDiag_of_blockGram8 (L.S a) (hS a)
    set K := trivU (8 * t) 8 L hSb with hK
    obtain ⟨C, hKC⟩ := K.exists_isCompl
    have hdim := Submodule.finrank_add_eq_of_isCompl hKC
    rw [Module.finrank_fin_fun] at hdim
    -- the part acting trivially on the first `t` blocks
    set k0 := Module.finrank (ZMod 2) K
    let bK : Module.Basis (Fin k0) (ZMod 2) K := Module.finBasisOfFinrankEq (ZMod 2) K rfl
    let ιK : (Fin k0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
      K.subtype ∘ₗ bK.equivFun.symm.toLinearMap
    have hιK : Function.Injective ιK := by
      intro x y hxy
      exact bK.equivFun.symm.injective (Subtype.ext hxy)
    have hιKm : ∀ a, ιK a ∈ K := fun a => (bK.equivFun.symm a).2
    let L0 := restrictSub ιK L hιK
    have htriv : TrivOnU (8 * t) 8 L0 := by
      refine ⟨fun a => hSb (ιK a), fun a => (hιKm a).1, fun a i => ?_⟩
      show ((nZ ιK L a (Fin.castAdd 8 i) : ℤ) : ZMod (2 ^ (k0 + 1))) = 0
      have ht0 : tZ L (ιK a) (Fin.castAdd 8 i) = 0 := by
        simp only [tZ, (hιKm a).2 i, ZMod.val_zero, Nat.cast_zero]
      have hnum : numZ ιK L a (Fin.castAdd 8 i) = 0 := by
        rw [numZ_castAdd ιK L a (hSb (ιK a)) (hιKm a).1, ht0, mul_zero]
      simp only [nZ, hnum, Int.zero_ediv, Int.cast_zero]
    let LR := blockR Γ hG' L0 htriv
    let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG') LR)
    have hTR : ∀ a, a ≠ 0 → TypeZero FR a := by
      intro a _
      obtain ⟨d, U, b, hfix, hspan, hinj, hb, hz⟩ := hloc (ιK a) (Fin.last t)
      refine typeZero_of_basis (gramR Γ hG') LR FR a U b hfix hspan hinj (fun j => ?_) hz
      rw [blockR_phase]
      have hcol : Fin.append (0 : Fin (8 * t) → ℤ) (fun i => U i j) =
          embV (blockEmb (t + 1) (Fin.last t)) (fun p => U p j) := (embV_last t _).symm
      rw [hcol]
      apply restrictSub_phase_fixed ιK L hιK a _ _ _ (hb j)
      apply embV_fixed _ (hS (ιK a))
      have := fixed_mulVec _ U hfix (Pi.single j 1)
      rwa [mulVec_single_one_eq] at this
    have hk0 : k0 ≤ 5 := R13.rank_le_five_of_gramData8 (gramR Γ hG') LR FR hTR
    -- the projection to the first `t` blocks
    set r0 := Module.finrank (ZMod 2) C
    let bC : Module.Basis (Fin r0) (ZMod 2) C := Module.finBasisOfFinrankEq (ZMod 2) C rfl
    let ιC : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
      C.subtype ∘ₗ bC.equivFun.symm.toLinearMap
    have hιC : Function.Injective ιC := by
      intro x y hxy
      exact bC.equivFun.symm.injective (Subtype.ext hxy)
    have hιCm : ∀ a, ιC a ∈ C := fun a => (bC.equivFun.symm a).2
    have hCK : ∀ a, ιC a ∈ K → ιC a = 0 := by
      intro a ha
      have : ιC a ∈ K ⊓ C := ⟨ha, hιCm a⟩
      rw [hKC.inf_eq_bot] at this
      exact this
    let L1 := restrictSub ιC L hιC
    have hS1 : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L1.S a) := fun a => hSb (ιC a)
    let LU := projU Γ hG' L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK)
    have hr0 : r0 ≤ 5 * t := by
      refine ih r0 (gramU Γ hG') (blockGram8_subU Γ.G hG) LU
        (fun a => blockGram8_subU (L.S (ιC a)) (hS (ιC a))) (fun a i => ?_)
      obtain ⟨d, U, b, hfix, hspan, hinj, hb, hz⟩ := hloc (ιC a) i.castSucc
      refine ⟨d, U, b, hfix, hspan, hinj, fun j => ?_, hz⟩
      rw [projU_phase]
      have hcol : Fin.append (embV (blockEmb t i) (fun p => U p j)) (0 : Fin 8 → ℤ) =
          embV (blockEmb (t + 1) i.castSucc) (fun p => U p j) := (embV_castSucc t i _).symm
      rw [hcol]
      apply restrictSub_phase_fixed ιC L hιC a _ _ _ (hb j)
      apply embV_fixed _ (hS (ιC a))
      have := fixed_mulVec _ U hfix (Pi.single j 1)
      rwa [mulVec_single_one_eq] at this
    omega

/-- **`LHoldsOnBlocks8`-form of `rank_le_of_locallyTypeZero`**: for block-preserving actions on a
block lattice of rank-8 blocks whose block projections are anomaly-free, `8 r ≤ 5 (8 t)`. -/
theorem LHoldsOnBlocks8_of_locallyTypeZero (t r : ℕ) (Γ : GramData (8 * t))
    (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (hS : ∀ a, R9.IsBlockGram8 (L.S a))
    (hloc : ∀ a (i : Fin t), LocalTypeZero L a (blockEmb t i)) : 8 * r ≤ 5 * (8 * t) := by
  have := rank_le_of_locallyTypeZero t r Γ hG L hS hloc
  omega

/-- **One exceptional block.** In the situation of `rank_le_of_locallyTypeZero` with `t + 1`
blocks, assume all hypotheses of Statement L (type zero for every nonzero element) and that
every element has type zero on each of the first `t` blocks; nothing is assumed about the
projection to the last block. Then `r ≤ 5 (t + 1)`. For `t = 1`: a block-preserving action on two
rank-8 blocks satisfies Statement L as soon as one block projection is anomaly-free. -/
theorem rank_le_of_locallyTypeZero_butLast (t r : ℕ) (Γ : GramData (8 * (t + 1)))
    (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hS : ∀ a, R9.IsBlockGram8 (L.S a))
    (hloc : ∀ a (i : Fin t), LocalTypeZero L a (blockEmb (t + 1) i.castSucc)) :
    r ≤ 5 * (t + 1) := by
  classical
  have hG' : IsBlockDiag (8 * t) 8 (8 * t) 8 Γ.G := isBlockDiag_of_blockGram8 Γ.G hG
  have hSb : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L.S a) :=
    fun a => isBlockDiag_of_blockGram8 (L.S a) (hS a)
  set K := trivU (8 * t) 8 L hSb with hK
  obtain ⟨C, hKC⟩ := K.exists_isCompl
  have hdim := Submodule.finrank_add_eq_of_isCompl hKC
  rw [Module.finrank_fin_fun] at hdim
  -- the part acting trivially on the first `t` blocks: global type zero suffices
  set k0 := Module.finrank (ZMod 2) K
  let bK : Module.Basis (Fin k0) (ZMod 2) K := Module.finBasisOfFinrankEq (ZMod 2) K rfl
  let ιK : (Fin k0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    K.subtype ∘ₗ bK.equivFun.symm.toLinearMap
  have hιK : Function.Injective ιK := by
    intro x y hxy
    exact bK.equivFun.symm.injective (Subtype.ext hxy)
  have hιKm : ∀ a, ιK a ∈ K := fun a => (bK.equivFun.symm a).2
  let L0 := restrictSub ιK L hιK
  let F0 := restrictSubFixed ιK F hιK
  have htriv : TrivOnU (8 * t) 8 L0 := by
    refine ⟨fun a => hSb (ιK a), fun a => (hιKm a).1, fun a i => ?_⟩
    show ((nZ ιK L a (Fin.castAdd 8 i) : ℤ) : ZMod (2 ^ (k0 + 1))) = 0
    have ht0 : tZ L (ιK a) (Fin.castAdd 8 i) = 0 := by
      simp only [tZ, (hιKm a).2 i, ZMod.val_zero, Nat.cast_zero]
    have hnum : numZ ιK L a (Fin.castAdd 8 i) = 0 := by
      rw [numZ_castAdd ιK L a (hSb (ιK a)) (hιKm a).1, ht0, mul_zero]
    simp only [nZ, hnum, Int.zero_ediv, Int.cast_zero]
  let LR := blockR Γ hG' L0 htriv
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG') LR)
  have hTR : ∀ a, a ≠ 0 → TypeZero FR a := by
    intro a ha
    apply blockR_typeZero Γ hG' L0 htriv F0 FR a
    exact (restrictSub_typeZero ιK F hιK a).2
      (hT (ιK a) (fun h => ha (hιK (by rw [h, map_zero]))))
  have hk0 : k0 ≤ 5 := R13.rank_le_five_of_gramData8 (gramR Γ hG') LR FR hTR
  -- the projection to the first `t` blocks: anomaly-free on every block
  set r0 := Module.finrank (ZMod 2) C
  let bC : Module.Basis (Fin r0) (ZMod 2) C := Module.finBasisOfFinrankEq (ZMod 2) C rfl
  let ιC : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    C.subtype ∘ₗ bC.equivFun.symm.toLinearMap
  have hιC : Function.Injective ιC := by
    intro x y hxy
    exact bC.equivFun.symm.injective (Subtype.ext hxy)
  have hιCm : ∀ a, ιC a ∈ C := fun a => (bC.equivFun.symm a).2
  have hCK : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ K ⊓ C := ⟨ha, hιCm a⟩
    rw [hKC.inf_eq_bot] at this
    exact this
  let L1 := restrictSub ιC L hιC
  have hS1 : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L1.S a) := fun a => hSb (ιC a)
  let LU := projU Γ hG' L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK)
  have hr0 : r0 ≤ 5 * t := by
    refine rank_le_of_locallyTypeZero t r0 (gramU Γ hG') (blockGram8_subU Γ.G hG) LU
      (fun a => blockGram8_subU (L.S (ιC a)) (hS (ιC a))) (fun a i => ?_)
    obtain ⟨d, U, b, hfix, hspan, hinj, hb, hz⟩ := hloc (ιC a) i
    refine ⟨d, U, b, hfix, hspan, hinj, fun j => ?_, hz⟩
    rw [projU_phase]
    have hcol : Fin.append (embV (blockEmb t i) (fun p => U p j)) (0 : Fin 8 → ℤ) =
        embV (blockEmb (t + 1) i.castSucc) (fun p => U p j) := (embV_castSucc t i _).symm
    rw [hcol]
    apply restrictSub_phase_fixed ιC L hιC a _ _ _ (hb j)
    apply embV_fixed _ (hS (ιC a))
    have := fixed_mulVec _ U hfix (Pi.single j 1)
    rwa [mulVec_single_one_eq] at this
  omega

/-- **Two blocks.** A block-preserving action on a lattice `Λ₁ ⊥ Λ₂` of two rank-8 blocks
satisfying all hypotheses of Statement L, whose projection to the first block is anomaly-free,
satisfies `8 r ≤ 5 · 16`. -/
theorem LHoldsOnBlocks8_two_of_firstBlock (r : ℕ) (Γ : GramData (8 * 2))
    (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hS : ∀ a, R9.IsBlockGram8 (L.S a))
    (h1 : ∀ a, LocalTypeZero L a (blockEmb 2 0)) : 8 * r ≤ 5 * (8 * 2) := by
  have := rank_le_of_locallyTypeZero_butLast 1 r Γ hG L F hT hS (fun a i => by
    have hi : i = 0 := Subsingleton.elim _ _
    subst hi
    exact h1 a)
  omega

end R14
end B905.LatticeL
