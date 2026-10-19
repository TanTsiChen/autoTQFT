import B905L_R15_Orbit

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 6): block lattices — the block-preserving bound `r ≤ 9 t`, and faithfulness
on orbit representatives

`rank_le_nine_mul_of_pres` assumes the single-block rank bound `E8RankBound` (not proved in
general; see `B905L_R15_E8Small.lean` and `B905L_R15_E8Sixteen.lean` for the cases proved).

* `rank_le_nine_mul_of_pres`: a block-preserving lifted action on `t` rank-8 blocks has `r ≤ 9 t`.
* `eq_zero_of_triv_on`: an element acting trivially on one block of every orbit is zero.
* `presMod`, `card_presF`: the subgroup of block-preserving elements.
* index bookkeeping for block permutations and for the cast `8t = 8m + 8(t − m)`.

The bound for actions in which every block is moved is in `B905L_R15_Assembly.lean`.
-/

open Matrix

namespace B905.LatticeL
namespace R15

open R13 R14 K11 R8

/-- **Block-preserving actions: `r ≤ 9 t`**, from the single-block bound. -/
theorem rank_le_nine_mul_of_pres (hB : E8RankBound) :
    ∀ (t r : ℕ) (Γ : GramData (8 * t)) (_ : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (_ : ∀ a, R9.IsBlockGram8 (L.S a)), r ≤ 9 * t := by
  intro t
  induction t with
  | zero =>
    intro r Γ _ L _
    have := rank_zero_of_dim_zero L
    omega
  | succ t ih =>
    intro r Γ hG L hS
    classical
    have hG' : IsBlockDiag (8 * t) 8 (8 * t) 8 Γ.G := isBlockDiag_of_blockGram8 Γ.G hG
    have hSb : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L.S a) :=
      fun a => isBlockDiag_of_blockGram8 (L.S a) (hS a)
    set K := trivU (8 * t) 8 L hSb with hK
    obtain ⟨C, hKC⟩ := K.exists_isCompl
    have hdim := Submodule.finrank_add_eq_of_isCompl hKC
    rw [Module.finrank_fin_fun] at hdim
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
    have hk0 : k0 ≤ 9 := hB k0 (gramR Γ hG') ⟨blockR Γ hG' L0 htriv⟩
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
    have hr0 : r0 ≤ 9 * t :=
      ih r0 (gramU Γ hG') (blockGram8_subU Γ.G hG) LU
        (fun a => blockGram8_subU (L.S (ιC a)) (hS (ιC a)))
    omega


/-! ### Faithfulness on orbit representatives -/

variable {t r : ℕ}

/-- If every block lies in the orbit of a block satisfying `X`, an element acting trivially on
the `X`-blocks is zero. -/
theorem eq_zero_of_triv_on {Γ : GramData (8 * t)} (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (X : Fin t → Prop)
    (hX : ∀ j, ∃ i, X i ∧ ∃ g, MapsBlock (L.S g) i j) (a : Fin r → ZMod 2)
    (hcol : ∀ k l, X (blk l) → L.S a k l = (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l)
    (ht : ∀ k, X (blk k) → L.t a k = 0) : a = 0 := by
  have hall : ∀ j : Fin t, (∀ k l, blk l = j → L.S a k l =
      (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l) ∧ (∀ k, blk k = j → L.t a k = 0) := by
    intro j
    obtain ⟨i, hi, g, hg⟩ := hX j
    have hsig : sig hG L g i = j := (sig_eq_iff hG L g i j).2 hg
    have hji : MapsBlock (L.S g) j i := by
      exact (sig_eq_iff hG L g j i).1 (by rw [← hsig, sig_invol])
    refine triv_transfer L a g i j hji (fun k l hl => hcol k l (hl ▸ hi))
      (fun k hk => ht k (hk ▸ hi))
  apply L.faithful a
  · ext k l
    exact (hall (blk l)).1 k l rfl
  · funext k
    exact (hall (blk k)).2 k rfl

/-- The subgroup of block-preserving elements. -/
def presMod {G : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (L : LiftedAction G r) :
    Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | R9.IsBlockGram8 (L.S a)}
  zero_mem' := by
    show R9.IsBlockGram8 (L.S 0)
    rw [L.S_zero]; exact blockGram8_one
  add_mem' := by
    intro a b ha hb
    show R9.IsBlockGram8 (L.S (a + b))
    rw [L.S_add]; exact blockGram8_mul ha hb
  smul_mem' := by
    intro x a ha
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]
      show R9.IsBlockGram8 (L.S 0)
      rw [L.S_zero]; exact blockGram8_one
    · rw [one_smul]; exact ha

lemma card_presF {Γ : GramData (8 * t)} (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) :
    (presF hG L).card = 2 ^ Module.finrank (ZMod 2) (presMod L) := by
  classical
  rw [← card_submodule, Nat.card_eq_fintype_card, ← Fintype.card_coe]
  apply Fintype.card_congr
  exact Equiv.subtypeEquivRight (fun a => by
    simp only [presF, Finset.mem_filter, Finset.mem_univ, true_and]
    exact (blockGram8_iff_sig hG L a).symm)

/-! ### Index bookkeeping for block permutations and casts -/

lemma blk_symm_blockPermFin (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) :
    blk ((blockPermFin π).symm k) = π.symm (blk k) := blk_blockMap π.symm k

lemma mapsBlock_submatrix_iff (π : Equiv.Perm (Fin t)) (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ)
    (i j : Fin t) :
    MapsBlock (S.submatrix (blockPermFin π) (blockPermFin π)) i j ↔ MapsBlock S (π i) (π j) := by
  constructor
  · intro h k l hl hk
    have := h ((blockPermFin π).symm k) ((blockPermFin π).symm l)
      (by rw [blk_symm_blockPermFin, hl, Equiv.symm_apply_apply])
      (by rw [blk_symm_blockPermFin]; intro h'; apply hk; rw [← h', Equiv.apply_symm_apply])
    simpa using this
  · intro h k l hl hk
    simp only [submatrix_apply]
    apply h
    · rw [blk_blockPermFin, hl]
    · rw [blk_blockPermFin]; exact fun h' => hk (π.injective h')

lemma blockGram8_submatrix_iff (π : Equiv.Perm (Fin t)) (S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) :
    R9.IsBlockGram8 (S.submatrix (blockPermFin π) (blockPermFin π)) ↔ R9.IsBlockGram8 S := by
  refine ⟨fun h => ?_, isBlockGram8_submatrix π⟩
  have := isBlockGram8_submatrix π.symm h
  have e : (S.submatrix (blockPermFin π) (blockPermFin π)).submatrix (blockPermFin π.symm)
      (blockPermFin π.symm) = S := by
    ext k l
    simp only [submatrix_apply]
    have hk : blockPermFin π (blockPermFin π.symm k) = k := (blockPermFin π).apply_symm_apply k
    have hl : blockPermFin π (blockPermFin π.symm l) = l := (blockPermFin π).apply_symm_apply l
    rw [hk, hl]
  rwa [e] at this

lemma val_cast_castAdd {a b c : ℕ} (h : c = a + b) (p : Fin a) :
    (Fin.cast h.symm (Fin.castAdd b p)).val = p.val := rfl

lemma val_cast_natAdd {a b c : ℕ} (h : c = a + b) (q : Fin b) :
    (Fin.cast h.symm (Fin.natAdd a q)).val = a + q.val := rfl

/-- A block-preserving matrix, recast to `Fin (8m + 8(t − m))`, is block diagonal. -/
lemma isBlockDiag_of_cast {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j)) (hM : R9.IsBlockGram8 M) :
    IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2 where
  ur i j := by
    rw [hM2]
    apply hM
    rw [val_cast_castAdd h, val_cast_natAdd h]
    have := i.2
    omega
  ru i j := by
    rw [hM2]
    apply hM
    rw [val_cast_castAdd h, val_cast_natAdd h]
    have := j.2
    omega

lemma blockGram8_subU_of_cast {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j)) (hM : R9.IsBlockGram8 M) :
    R9.IsBlockGram8 (t := m) (subU (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2) := by
  intro i j hij
  simp only [subU, Matrix.of_apply]
  rw [hM2]
  apply hM
  rw [val_cast_castAdd h, val_cast_castAdd h]
  exact hij

lemma blockGram8_subR_of_cast {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j))
    (hM : ∀ i j : Fin (8 * t), m ≤ i.val / 8 → i.val / 8 ≠ j.val / 8 → M i j = 0) :
    R9.IsBlockGram8 (t := t - m) (subR (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2) := by
  intro i j hij
  simp only [subR, Matrix.of_apply]
  rw [hM2]
  apply hM
  · rw [val_cast_natAdd h]; omega
  · rw [val_cast_natAdd h, val_cast_natAdd h]
    omega

/-- The phases of a renormalized restriction vanish on the first summand only if the original
phases do (for elements acting as the identity there). -/
lemma t_zero_of_restrict {n m r0 : ℕ} {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (hι : Function.Injective ι) (a : Fin r0 → ZMod 2) (hS : IsBlockDiag n m n m (L.S (ι a)))
    (hS1 : subU n m n m (L.S (ι a)) = 1) (i : Fin n)
    (ht : (restrictSub ι L hι).t a (Fin.castAdd m i) = 0) : L.t (ι a) (Fin.castAdd m i) = 0 := by
  change ((nZ ι L a (Fin.castAdd m i) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 at ht
  have hn := two_pow_mul_nZ ι L a (Fin.castAdd m i)
  rw [numZ_castAdd ι L a hS hS1] at hn
  obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).1 ht
  rw [← cast_tZ]
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).2
  refine ⟨k, ?_⟩
  have hpos : (2 ^ r0 : ℤ) ≠ 0 := by positivity
  apply mul_left_cancel₀ hpos
  rw [← hn, hk]
  push_cast
  ring

end R15
end B905.LatticeL
