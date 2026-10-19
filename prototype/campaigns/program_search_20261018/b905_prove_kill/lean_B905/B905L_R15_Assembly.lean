import B905L_R15_Moved

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 7): the general-`t` assembly

All results assume the single-block rank bound `E8RankBound`.

* `finrank_presMod_le`: the block-preserving subgroup has rank `≤ 9 · #(orbits)`.
* `rank_le_five_mul_of_moved`: if every block is moved by some element, `r ≤ 5 t`.
-/

open Matrix

namespace B905.LatticeL
namespace R15

open R13 R14 K11 R8

variable {t r : ℕ}

lemma one_of_cast {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j))
    (hb : IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2)
    (h1 : subU (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2 = 1)
    (k l : Fin (8 * t)) (hl : l.val < 8 * m) :
    M k l = (1 : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) k l := by
  have hl2 : Fin.cast h l = Fin.castAdd (8 * (t - m)) (⟨l.val, hl⟩ : Fin (8 * m)) := Fin.ext rfl
  have e : M k l = M2 (Fin.cast h k) (Fin.cast h l) := by rw [hM2]; rfl
  rw [e, hl2]
  by_cases hk : k.val < 8 * m
  · have hk2 : Fin.cast h k = Fin.castAdd (8 * (t - m)) (⟨k.val, hk⟩ : Fin (8 * m)) :=
      Fin.ext rfl
    rw [hk2]
    have := congrFun (congrFun h1 ⟨k.val, hk⟩) ⟨l.val, hl⟩
    simp only [subU, Matrix.of_apply] at this
    rw [this]
    simp only [Matrix.one_apply, Fin.ext_iff]
  · have hk' : k.val - 8 * m < 8 * (t - m) := by have := k.2; omega
    have hk2 : Fin.cast h k = Fin.natAdd (8 * m) (⟨k.val - 8 * m, hk'⟩ : Fin (8 * (t - m))) :=
      Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd]; omega)
    rw [hk2, hb.ru, Matrix.one_apply_ne]
    intro hkl; apply hk; rw [hkl]; exact hl

lemma zero_of_cast {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m)) {N : ℕ}
    {v : Fin (8 * t) → ZMod N} {v2 : Fin (8 * m + 8 * (t - m)) → ZMod N}
    (hv : ∀ i, v2 i = v (Fin.cast h.symm i)) (h0 : ∀ i, v2 (Fin.castAdd (8 * (t - m)) i) = 0)
    (k : Fin (8 * t)) (hk : k.val < 8 * m) : v k = 0 := by
  have := h0 ⟨k.val, hk⟩
  rw [hv] at this
  exact this

/-- **The block-preserving subgroup has rank `≤ 9 · #(orbits)`.** It acts faithfully on the
orbit-representative blocks, block by block. -/
theorem finrank_presMod_le (hB : E8RankBound) (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) : Module.finrank (ZMod 2) (presMod L) ≤ 9 * (repF hG L).card := by
  classical
  set X := repF hG L
  set m := X.card with hm
  have hmt : m ≤ t := by simpa using Finset.card_le_univ X
  obtain ⟨π, hπ⟩ := exists_prefix_perm X
  obtain ⟨L1, F1, hL1S, -⟩ :=
    exists_perm_transport Γ (blockPermFin π) L (Classical.choice (exists_fixedData Γ L))
  have hG1 : R9.IsBlockGram8 (permGram Γ (blockPermFin π)).G := isBlockGram8_submatrix π hG
  have h : 8 * t = 8 * m + 8 * (t - m) := by omega
  obtain ⟨Γ3, L3, F3, hΓ3, hL3S, hL3t, -⟩ := exists_cast h (permGram Γ (blockPermFin π)) L1 F1
  have hG3 : IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) Γ3.G :=
    isBlockDiag_of_cast h hΓ3 hG1
  set P := presMod L
  set p := Module.finrank (ZMod 2) P
  let bP : Module.Basis (Fin p) (ZMod 2) P := Module.finBasisOfFinrankEq (ZMod 2) P rfl
  let ι : (Fin p → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    P.subtype ∘ₗ bP.equivFun.symm.toLinearMap
  have hι : Function.Injective ι := fun x y hxy =>
    bP.equivFun.symm.injective (Subtype.ext hxy)
  have hιm : ∀ a, R9.IsBlockGram8 (L.S (ι a)) := fun a => (bP.equivFun.symm a).2
  have hS1 : ∀ a, R9.IsBlockGram8 (L1.S (ι a)) := fun a => by
    rw [hL1S]; exact isBlockGram8_submatrix π (hιm a)
  let L4 := restrictSub ι L3 hι
  have hS4 : ∀ a, IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) (L4.S a) :=
    fun a => isBlockDiag_of_cast h (hL3S (ι a)) (hS1 a)
  have hfaith : ∀ a, subU _ _ _ _ (L4.S a) = 1 →
      (∀ i, L4.t a (Fin.castAdd (8 * (t - m)) i) = 0) → a = 0 := by
    intro a hU ht
    have ht3 : ∀ i, L3.t (ι a) (Fin.castAdd (8 * (t - m)) i) = 0 :=
      fun i => t_zero_of_restrict ι L3 hι a (hS4 a) hU i (ht i)
    apply hι
    rw [map_zero]
    refine eq_zero_of_triv_on hG1 L1 (fun i => i.val < m) ?_ (ι a) ?_ ?_
    · intro j
      obtain ⟨i0, hi0, g, hg⟩ := exists_rep hG L (π j)
      refine ⟨π.symm i0, ?_, g, ?_⟩
      · show (π.symm i0).val < m
        rw [← hπ, Equiv.apply_symm_apply]; exact hi0
      · rw [hL1S, mapsBlock_submatrix_iff, Equiv.apply_symm_apply, ← sig_eq_iff hG]; exact hg
    · intro k l hl
      have hl' : l.val / 8 < m := hl
      exact one_of_cast h (hL3S (ι a)) (hS4 a) hU k l (by omega)
    · intro k hk
      have hk' : k.val / 8 < m := hk
      exact zero_of_cast h (hL3t (ι a)) ht3 k (by omega)
  let LU := projU Γ3 hG3 L4 hS4 hfaith
  exact rank_le_nine_mul_of_pres hB m p (gramU Γ3 hG3) (blockGram8_subU_of_cast h hΓ3 hG1) LU
    (fun a => blockGram8_subU_of_cast h (hL3S (ι a)) (hS1 a))

lemma two_pow_nine_mul_le {x : ℕ} (hx : 2 ≤ x) : 2 ^ 9 * x ≤ 2 ^ (5 * x) := by
  induction x, hx using Nat.le_induction with
  | base => norm_num
  | succ n hn ih =>
    rw [show 5 * (n + 1) = 5 * n + 5 by ring, pow_add]
    have : 0 < 2 ^ (5 * n) := by positivity
    nlinarith [ih]

/-- **Actions moving every block: `r ≤ 5 t`** (from `E8RankBound`; no type-zero hypothesis).
Counting: `2^r ≤ |P| · ∏ |orbit|`, `|P| ≤ 2^{9 · #orbits}`, and `2^9 x ≤ 2^{5x}` for `x ≥ 2`. -/
theorem rank_le_five_mul_of_moved (hB : E8RankBound) (Γ : GramData (8 * t))
    (hG : R9.IsBlockGram8 Γ.G) (L : LiftedAction Γ.G r) (hmov : ∀ i, ∃ a, sig hG L a i ≠ i) :
    r ≤ 5 * t := by
  classical
  have h1 := card_le_pres_mul_orbits hG L
  rw [card_presF] at h1
  have hp := finrank_presMod_le hB Γ hG L
  have horb : ∀ i, 2 ≤ (orbF hG L i).card := by
    intro i
    obtain ⟨a, ha⟩ := hmov i
    apply Finset.one_lt_card.2
    exact ⟨i, (mem_orbF hG L i i).2 ⟨0, sig_zero hG L i⟩, sig hG L a i,
      (mem_orbF hG L i _).2 ⟨a, rfl⟩, fun h => ha h.symm⟩
  have h2 : 2 ^ r ≤ 2 ^ (5 * t) := by
    calc 2 ^ r ≤ 2 ^ (9 * (repF hG L).card) * ∏ i ∈ repF hG L, (orbF hG L i).card :=
          h1.trans (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by norm_num) hp))
      _ = ∏ i ∈ repF hG L, 2 ^ 9 * (orbF hG L i).card := by
          rw [Finset.prod_mul_distrib, Finset.prod_const, ← pow_mul, mul_comm 9]
      _ ≤ ∏ i ∈ repF hG L, 2 ^ (5 * (orbF hG L i).card) :=
          Finset.prod_le_prod₀ (fun _ _ => Nat.zero_le _) (fun i _ => two_pow_nine_mul_le (horb i))
      _ = 2 ^ (5 * t) := by rw [Finset.prod_pow_eq_pow_sum, ← Finset.mul_sum, sum_orbits]
  exact (Nat.pow_le_pow_iff_right (by norm_num)).1 h2

/-! ### The general assembly: moved blocks and fixed blocks -/

lemma isBlockDiag_of_cast_of_zero {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j))
    (hur : ∀ k l : Fin (8 * t), k.val < 8 * m → 8 * m ≤ l.val → M k l = 0)
    (hru : ∀ k l : Fin (8 * t), 8 * m ≤ k.val → l.val < 8 * m → M k l = 0) :
    IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2 where
  ur i j := by
    rw [hM2]
    apply hur
    · rw [val_cast_castAdd h]; exact i.2
    · rw [val_cast_natAdd h]; omega
  ru i j := by
    rw [hM2]
    apply hru
    · rw [val_cast_natAdd h]; omega
    · rw [val_cast_castAdd h]; exact i.2

lemma mapsBlock_of_cast_one {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j))
    (hb : IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2)
    (h1 : subU (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2 = 1)
    (j : Fin t) (hj : j.val < m) : MapsBlock M j j := by
  intro k l hl hk
  have hl' : l.val / 8 = j.val := congrArg Fin.val hl
  rw [one_of_cast h hM2 hb h1 k l (by omega), Matrix.one_apply_ne]
  intro e; rw [e] at hk; exact hk hl

lemma mapsBlock_of_cast_subU {m : ℕ} (h : 8 * t = 8 * m + 8 * (t - m))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}
    {M2 : Matrix (Fin (8 * m + 8 * (t - m))) (Fin (8 * m + 8 * (t - m))) ℤ}
    (hM2 : ∀ i j, M2 i j = M (Fin.cast h.symm i) (Fin.cast h.symm j))
    (hb : IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2) (i : Fin m)
    (hi : MapsBlock (subU (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) M2) i i)
    (j : Fin t) (hj : j.val = i.val) : MapsBlock M j j := by
  intro k l hl hk
  have hl' : l.val / 8 = i.val := by rw [← hj]; exact congrArg Fin.val hl
  have hlt : l.val < 8 * m := by have := i.2; omega
  have e : M k l = M2 (Fin.cast h k) (Fin.cast h l) := by rw [hM2]; rfl
  rw [e, show Fin.cast h l = Fin.castAdd (8 * (t - m)) (⟨l.val, hlt⟩ : Fin (8 * m)) from
    Fin.ext rfl]
  by_cases hk' : k.val < 8 * m
  · rw [show Fin.cast h k = Fin.castAdd (8 * (t - m)) (⟨k.val, hk'⟩ : Fin (8 * m)) from
      Fin.ext rfl]
    refine hi ⟨k.val, hk'⟩ ⟨l.val, hlt⟩ (Fin.ext hl') (fun h' => hk (Fin.ext ?_))
    have := congrArg Fin.val h'
    simp only [blk] at this ⊢
    omega
  · have hk2 : k.val - 8 * m < 8 * (t - m) := by have := k.2; omega
    rw [show Fin.cast h k = Fin.natAdd (8 * m) (⟨k.val - 8 * m, hk2⟩ : Fin (8 * (t - m))) from
      Fin.ext (by simp only [Fin.val_cast, Fin.val_natAdd]; omega)]
    exact hb.ru _ _

/-- The block-preserving case of Statement L on `f` rank-8 blocks, in the form `r ≤ 5 f`. -/
def BlockPresL (f : ℕ) : Prop :=
  ∀ (r : ℕ) (Γ : GramData (8 * f)), R9.IsBlockGram8 Γ.G →
    ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) →
      (∀ a, R9.IsBlockGram8 (L.S a)) → r ≤ 5 * f

/-- **General-`t` assembly.** Statement L on `t` rank-8 blocks follows from the single-block
rank bound `E8RankBound` and the block-preserving case on `f ≤ t` blocks. The blocks moved by
some element are split off: the subgroup acting trivially on them acts block-preservingly
(with type zero) on the fixed blocks, and a complement acts on the moved blocks, moving each of
them, so `rank_le_five_mul_of_moved` applies. -/
theorem LHoldsOnBlocks8_of_rankBound (hB : E8RankBound) (t : ℕ)
    (hBP : ∀ f, f ≤ t → BlockPresL f) : R9.LHoldsOnBlocks8 t := by
  intro r _ _ Γ hG L F hT
  suffices hr : r ≤ 5 * t by omega
  classical
  set Mv : Finset (Fin t) := Finset.univ.filter (fun i => ∃ a, sig hG L a i ≠ i) with hMv
  have hmem : ∀ i, i ∈ Mv ↔ ∃ a, sig hG L a i ≠ i := fun i => by simp [hMv]
  have hfix : ∀ i, i ∉ Mv → ∀ a, sig hG L a i = i := fun i hi a => by
    by_contra hc; exact hi ((hmem i).2 ⟨a, hc⟩)
  have hsigM : ∀ a i, i ∈ Mv → sig hG L a i ∈ Mv := by
    intro a i hi
    by_contra hc
    have e := hfix _ hc a
    rw [sig_invol] at e
    rw [← e] at hc
    exact hc hi
  set m := Mv.card with hm
  have hmt : m ≤ t := by simpa using Finset.card_le_univ Mv
  obtain ⟨π, hπ⟩ := exists_prefix_perm Mv
  obtain ⟨L1, F1, hL1S, hT1⟩ := exists_perm_transport Γ (blockPermFin π) L F
  have hG1 : R9.IsBlockGram8 (permGram Γ (blockPermFin π)).G := isBlockGram8_submatrix π hG
  have h : 8 * t = 8 * m + 8 * (t - m) := by omega
  obtain ⟨Γ3, L3, F3, hΓ3, hL3S, hL3t, hT3⟩ := exists_cast h (permGram Γ (blockPermFin π)) L1 F1
  have hG3 : IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) Γ3.G :=
    isBlockDiag_of_cast h hΓ3 hG1
  have hent : ∀ a (k l : Fin (8 * t)), π (blk k) ≠ sig hG L a (π (blk l)) → L1.S a k l = 0 := by
    intro a k l hne
    rw [hL1S]
    exact sig_spec hG L a (π (blk l)) _ _ (blk_blockPermFin π l)
      (by rw [blk_blockPermFin]; exact hne)
  have hlt : ∀ k : Fin (8 * t), π (blk k) ∈ Mv ↔ k.val < 8 * m := by
    intro k
    rw [hπ]
    show k.val / 8 < m ↔ _
    omega
  have hS3 : ∀ a, IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) (L3.S a) := by
    intro a
    refine isBlockDiag_of_cast_of_zero h (hL3S a) (fun k l hk hl => hent a k l ?_)
      (fun k l hk hl => hent a k l ?_)
    · intro he
      have h1 : π (blk k) ∈ Mv := (hlt k).2 hk
      have h2 : π (blk l) ∉ Mv := fun h' => by have := (hlt l).1 h'; omega
      rw [he, hfix _ h2] at h1
      exact h2 h1
    · intro he
      have h1 : π (blk k) ∉ Mv := fun h' => by have := (hlt k).1 h'; omega
      have h2 : π (blk l) ∈ Mv := (hlt l).2 hl
      rw [he] at h1
      exact h1 (hsigM a _ h2)
  -- the subgroup acting trivially on the moved blocks
  set K := trivU (8 * m) (8 * (t - m)) L3 hS3 with hK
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
  let L0 := restrictSub ιK L3 hιK
  have htriv : TrivOnU (8 * m) (8 * (t - m)) L0 := by
    refine ⟨fun a => hS3 (ιK a), fun a => (hιKm a).1, fun a i => ?_⟩
    show ((nZ ιK L3 a (Fin.castAdd (8 * (t - m)) i) : ℤ) : ZMod (2 ^ (k0 + 1))) = 0
    have ht0 : tZ L3 (ιK a) (Fin.castAdd (8 * (t - m)) i) = 0 := by
      simp only [tZ, (hιKm a).2 i, ZMod.val_zero, Nat.cast_zero]
    have hnum : numZ ιK L3 a (Fin.castAdd (8 * (t - m)) i) = 0 := by
      rw [numZ_castAdd ιK L3 a (hS3 (ιK a)) (hιKm a).1, ht0, mul_zero]
    simp only [nZ, hnum, Int.zero_ediv, Int.cast_zero]
  have hGR : R9.IsBlockGram8 (t := t - m) (gramR Γ3 hG3).G :=
    blockGram8_subR_of_cast h hΓ3 (fun i j _ hij => hG1 i j hij)
  have hSR : ∀ a, R9.IsBlockGram8 (t := t - m) ((blockR Γ3 hG3 L0 htriv).S a) := by
    intro a
    refine blockGram8_subR_of_cast h (hL3S (ιK a)) (fun k l hk hkl => hent _ k l ?_)
    intro he
    have h1 : π (blk k) ∉ Mv := fun h' => by have := (hlt k).1 h'; omega
    by_cases h2 : π (blk l) ∈ Mv
    · rw [he] at h1; exact h1 (hsigM _ _ h2)
    · rw [hfix _ h2] at he
      exact hkl (congrArg Fin.val (π.injective he))
  have hk0 : k0 ≤ 5 * (t - m) := by
    let LR := blockR Γ3 hG3 L0 htriv
    let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ3 hG3) LR)
    refine hBP (t - m) (by omega) k0 (gramR Γ3 hG3) hGR LR FR (fun a ha => ?_) hSR
    apply blockR_typeZero Γ3 hG3 L0 htriv (restrictSubFixed ιK F3 hιK) FR a
    rw [restrictSub_typeZero, hT3, hT1]
    apply hT
    intro h0; apply ha; apply hιK; rw [h0, map_zero]
  -- a complement acts on the moved blocks
  set r0 := Module.finrank (ZMod 2) C
  let bC : Module.Basis (Fin r0) (ZMod 2) C := Module.finBasisOfFinrankEq (ZMod 2) C rfl
  let ιC : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    C.subtype ∘ₗ bC.equivFun.symm.toLinearMap
  have hιC : Function.Injective ιC := by
    intro x y hxy
    exact bC.equivFun.symm.injective (Subtype.ext hxy)
  have hCK : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ K ⊓ C := ⟨ha, (bC.equivFun.symm a).2⟩
    rw [hKC.inf_eq_bot] at this
    exact this
  let L1' := restrictSub ιC L3 hιC
  have hS1' : ∀ a, IsBlockDiag (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) (L1'.S a) :=
    fun a => hS3 (ιC a)
  let LU := projU Γ3 hG3 L1' hS1' (projU_faithful_of_compl ιC L3 hιC hS3 hCK)
  have hGU : R9.IsBlockGram8 (t := m) (gramU Γ3 hG3).G := blockGram8_subU_of_cast h hΓ3 hG1
  have hr0 : r0 ≤ 5 * m := by
    refine rank_le_five_mul_of_moved hB (gramU Γ3 hG3) hGU LU (fun i => ?_)
    set j : Fin t := ⟨i.val, by have := i.2; omega⟩ with hj
    have hjM : π j ∈ Mv := (hπ j).2 i.2
    obtain ⟨a0, ha0⟩ := (hmem _).1 hjM
    have hmemKC : a0 ∈ K ⊔ C := by rw [hKC.sup_eq_top]; exact Submodule.mem_top
    obtain ⟨y, hy, z, hz, hyz⟩ := Submodule.mem_sup.1 hmemKC
    have hyfix : sig hG L y (π j) = π j := by
      rw [sig_eq_iff, ← mapsBlock_submatrix_iff, ← hL1S]
      exact mapsBlock_of_cast_one h (hL3S y) (hS3 y) hy.1 j i.2
    have hzmov : sig hG L z (π j) ≠ π j := by
      rw [← hyz, add_comm, sig_add, hyfix] at ha0
      exact ha0
    refine ⟨bC.equivFun ⟨z, hz⟩, fun hc => hzmov ?_⟩
    have hιz : ιC (bC.equivFun ⟨z, hz⟩) = z := by
      simp only [ιC, LinearMap.coe_comp, Function.comp_apply, LinearEquiv.coe_toLinearMap,
        LinearEquiv.symm_apply_apply, Submodule.coe_subtype]
    have hM := (sig_eq_iff hGU LU _ i i).1 hc
    have hM' : MapsBlock (subU (8 * m) (8 * (t - m)) (8 * m) (8 * (t - m)) (L3.S z)) i i := by
      rw [← hιz]; exact hM
    rw [sig_eq_iff, ← mapsBlock_submatrix_iff, ← hL1S]
    exact mapsBlock_of_cast_subU h (hL3S z) (hS3 z) i hM' j rfl
  omega

end R15
end B905.LatticeL
