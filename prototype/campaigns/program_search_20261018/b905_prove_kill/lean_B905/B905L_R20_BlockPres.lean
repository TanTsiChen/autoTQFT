import B905L_R20_SelfPair
import B905L_R14_Additive
import B905L_R14_Product

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 20 (part 3): `BlockPresL 2` from the self-pairing bound

Let a lifted action preserve both blocks of `ℤ^8 ⊥ ℤ^8` and satisfy all hypotheses of
Statement L. Write `K_U` (`trivU`) and `K_R` (`trivR`) for the subgroups acting trivially on
the first and on the second block.

* Project to the first block, restricted to a complement `C ⊇ K_R` of `K_U`. By additivity of
  the anomaly (`typeZero_iff_blocks`) and global type zero, translating by `K_R` does not change
  the anomaly of the projection: `K_R` is an anomaly radical of the projected action
  (`half_U`). The self-pairing bound gives `r − dim K_U + dim K_R ≤ 10`.
* Symmetrically (`half_R`), `r − dim K_R + dim K_U ≤ 10`.
* Adding: `r ≤ 10` (`blockPresL_two_of_selfPair`).

With part 2, `BlockPresL 2`, and hence Statement L on `E8 ⊥ E8` (`LHoldsOnBlocks8 2`), reduces
to excluding a single configuration on `E8`: a lifted action of rank 8 with an anomaly radical
of dimension 3 (`blockPresL_two_of_no_exceptional`, `LHoldsOnBlocks8_two_of_no_exceptional`).
-/

open Matrix

namespace B905.LatticeL
namespace R20

open K11 R8 R13 R14

/-! ### The subgroup acting trivially on the second summand, and the projection to it -/

section Proj

variable {n m r r0 : ℕ}

/-- The subgroup of elements acting trivially on the second summand. -/
def trivR (n m : ℕ) {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | subR n m n m (L.S a) = 1 ∧ ∀ i, L.t a (Fin.natAdd n i) = 0}
  zero_mem' := ⟨by rw [L.S_zero, subR_one], fun i => by rw [L.t_zero]; rfl⟩
  add_mem' := by
    rintro a b ⟨haR, hat⟩ ⟨hbR, hbt⟩
    refine ⟨by rw [L.S_add, subR_mul _ _ (hS a), haR, hbR, Matrix.one_mul], fun i => ?_⟩
    have hcol : (fun k => L.S b k (Fin.natAdd n i)) =
        fun k => (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) k (Fin.natAdd n i) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · rw [(hS b).ur, Matrix.one_apply_ne]
        intro h; have := congrArg Fin.val h; simp at this; omega
      · have := congrFun (congrFun hbR j) i
        simp only [subR, Matrix.of_apply] at this
        rw [this, Matrix.one_apply, Matrix.one_apply]
        simp only [Fin.natAdd_inj]
    rw [L.cocycle, hcol, Fbit_basis, Fin.sum_univ_add]
    simp only [hat, hbt, zero_mul, Finset.sum_const_zero, add_zero, (hS b).ur,
      Int.cast_zero, mul_zero, ZMod.val_zero, Nat.cast_zero]
  smul_mem' := by
    rintro x a ⟨haR, hat⟩
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]
      exact ⟨by rw [L.S_zero, subR_one], fun i => by rw [L.t_zero]; rfl⟩
    · rw [one_smul]; exact ⟨haR, hat⟩

/-- **The action on the second summand** of an action preserving `ℤ^n ⊥ ℤ^m`, given that it is
faithful there. -/
def projR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subR n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.natAdd n i) = 0) → a = 0) :
    LiftedAction (gramR Γ hG).G r where
  S a := subR n m n m (L.S a)
  t a i := L.t a (Fin.natAdd n i)
  S_zero := by rw [L.S_zero, subR_one]
  t_zero := by funext i; rw [L.t_zero]; rfl
  isometry a := by
    show (subR n m n m (L.S a))ᵀ * subR n m n m Γ.G * subR n m n m (L.S a) = subR n m n m Γ.G
    rw [← subR_transpose, ← subR_mul _ _ (hS a).transpose,
      ← subR_mul _ _ ((hS a).transpose.mul hG), L.isometry]
  S_add a b := by rw [L.S_add, subR_mul _ _ (hS a)]
  cocycle a b i := by
    have hc := L.cocycle a b (Fin.natAdd n i)
    rw [Fin.sum_univ_add] at hc
    simp only [(hS b).ur, Int.cast_zero, mul_zero, Finset.sum_const_zero, zero_add] at hc
    rw [hc]
    have hcol : (fun k => L.S b k (Fin.natAdd n i)) =
        Fin.append (0 : Fin n → ℤ) (fun k => subR n m n m (L.S b) k i) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · simp only [Fin.append_left, Pi.zero_apply, (hS b).ur]
      · simp only [Fin.append_right, subR, Matrix.of_apply]
    rw [hcol, Fbit_appendR hG (hS a)]
    rfl
  faithful a hS1 ht := hfaith a hS1 (fun i => congrFun ht i)

lemma projR_phase (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subR n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.natAdd n i) = 0) → a = 0)
    (a : Fin r → ZMod 2) (y : Fin m → ℤ) :
    phase (projR Γ hG L hS hfaith) a y = phase L a (Fin.append 0 y) := by
  rw [phase_appendR hG L a (hS a)]
  rfl

lemma numZ_natAdd {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (a : Fin r0 → ZMod 2) (hS : IsBlockDiag n m n m (L.S (ι a)))
    (hS1 : subR n m n m (L.S (ι a)) = 1) (i : Fin m) :
    numZ ι L a (Fin.natAdd n i) = 2 ^ r0 * tZ L (ι a) (Fin.natAdd n i) := by
  have hv : vecMul (sigmaZ ι L) (L.S (ι a)) (Fin.natAdd n i) =
      sigmaZ ι L (Fin.natAdd n i) := by
    simp only [vecMul, dotProduct, Fin.sum_univ_add, hS.ur, mul_zero,
      Finset.sum_const_zero, zero_add]
    rw [Finset.sum_eq_single i]
    · have := congrFun (congrFun hS1 i) i
      simp only [subR, Matrix.of_apply, Matrix.one_apply_eq] at this
      rw [this, mul_one]
    · intro j _ hj
      have := congrFun (congrFun hS1 j) i
      simp only [subR, Matrix.of_apply, Matrix.one_apply_ne hj] at this
      rw [this, mul_zero]
    · intro h; exact absurd (Finset.mem_univ i) h
  simp only [numZ, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, hv, sub_self, sub_zero]

/-- On a complement of the subgroup acting trivially on the second summand, the renormalized
action is faithful on the second summand. -/
lemma projR_faithful_of_compl {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (hι : Function.Injective ι) (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hC : ∀ a, ι a ∈ trivR n m L hS → ι a = 0) (a : Fin r0 → ZMod 2)
    (hS1 : subR n m n m ((restrictSub ι L hι).S a) = 1)
    (ht : ∀ i, (restrictSub ι L hι).t a (Fin.natAdd n i) = 0) : a = 0 := by
  apply hι
  rw [map_zero]
  apply hC a
  refine ⟨hS1, fun i => ?_⟩
  have hti := ht i
  change ((nZ ι L a (Fin.natAdd n i) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 at hti
  have hn := two_pow_mul_nZ ι L a (Fin.natAdd n i)
  rw [numZ_natAdd ι L a (hS (ι a)) hS1] at hn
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

/-! ### Bits on fixed vectors -/

section Bits

variable {c n m r r0 : ℕ}

lemma emb_one' : emb r 1 = 2 ^ r := by
  unfold emb
  have : (1 : ZMod 2).val = 1 := rfl
  rw [this, Nat.cast_one, mul_one]

lemma emb_inj {β β' : ZMod 2} (h : emb r β = emb r β') : β = β' := by
  rcases zmod2_eq_zero_or_one β with rfl | rfl <;>
    rcases zmod2_eq_zero_or_one β' with rfl | rfl
  · rfl
  · exfalso; rw [emb_zero, emb_one'] at h; exact R13.two_pow_ne_zero h.symm
  · exfalso; rw [emb_zero, emb_one'] at h; exact R13.two_pow_ne_zero h
  · rfl

lemma phase_eq_emb_of_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (u : Fin c → ℤ) (hu : L.S a *ᵥ u = u) : ∃ β : ZMod 2, phase L a u = emb r β := by
  rcases phase_fixed_cases Γ L a u hu with h | h
  · exact ⟨0, by rw [h, emb_zero]⟩
  · exact ⟨1, by rw [h, emb_one']⟩

/-- Bits of the renormalized phases determine the original bits. -/
lemma bits_of_restrict (Γ : GramData c) (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
    (L : LiftedAction Γ.G r) (hι : Function.Injective ι) (a : Fin r0 → ZMod 2) (u : Fin c → ℤ)
    (hfix : L.S (ι a) *ᵥ u = u) (β : ZMod 2) (h : phase (restrictSub ι L hι) a u = emb r0 β) :
    phase L (ι a) u = emb r β := by
  obtain ⟨β', hβ'⟩ := phase_eq_emb_of_fixed Γ L (ι a) u hfix
  have h2 := restrictSub_phase_fixed ι L hι a u hfix β' hβ'
  rw [h] at h2
  rw [hβ', emb_inj h2.symm]

lemma phase_U_emb (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (j : Fin (F.d a)) :
    phase L a (fun i => F.U a i j) = emb r (F.b a j) := by
  unfold phase emb
  exact F.b_spec a j

lemma fixed_col {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) (j : Fin d) : S *ᵥ (fun i => U i j) = fun i => U i j := by
  have := fixed_mulVec S U hfix (Pi.single j 1)
  rwa [mulVec_single_one_eq] at this

end Bits

/-! ### Local data on the two summands -/

section Local

variable {n m r : ℕ}

lemma exists_dataR (Γ : GramData (n + m)) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (hS : IsBlockDiag n m n m (L.S a)) :
    ∃ (dR : ℕ) (UR : Matrix (Fin m) (Fin dR) ℤ) (bR : Fin dR → ZMod 2),
      (subR n m n m (L.S a) - 1) * UR = 0 ∧
      (∀ x, (subR n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UR *ᵥ y = x) ∧
      Function.Injective UR.mulVec ∧
      ∀ j, phase L a (Fin.append 0 (fun i => UR i j)) = emb r (bR j) := by
  obtain ⟨d, U, hfix, hspan, hinj⟩ := exists_fixed_basis (subR n m n m (L.S a))
  have hb : ∀ j, ∃ β : ZMod 2, phase L a (Fin.append 0 (fun i => U i j)) = emb r β := by
    intro j
    apply phase_eq_emb_of_fixed Γ L a
    rw [mulVec_append_of_blockDiag _ hS, Matrix.mulVec_zero, fixed_col _ U hfix j]
  choose bR hbR using hb
  exact ⟨d, U, bR, hfix, hspan, hinj, hbR⟩

lemma exists_dataU (Γ : GramData (n + m)) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (hS : IsBlockDiag n m n m (L.S a)) :
    ∃ (dU : ℕ) (UU : Matrix (Fin n) (Fin dU) ℤ) (bU : Fin dU → ZMod 2),
      (subU n m n m (L.S a) - 1) * UU = 0 ∧
      (∀ x, (subU n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UU *ᵥ y = x) ∧
      Function.Injective UU.mulVec ∧
      ∀ j, phase L a (Fin.append (fun i => UU i j) 0) = emb r (bU j) := by
  obtain ⟨d, U, hfix, hspan, hinj⟩ := exists_fixed_basis (subU n m n m (L.S a))
  have hb : ∀ j, ∃ β : ZMod 2, phase L a (Fin.append (fun i => U i j) 0) = emb r β := by
    intro j
    apply phase_eq_emb_of_fixed Γ L a
    rw [mulVec_append_of_blockDiag _ hS, Matrix.mulVec_zero, fixed_col _ U hfix j]
  choose bU hbU using hb
  exact ⟨d, U, bU, hfix, hspan, hinj, hbU⟩

lemma subR_add_trivR {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2) (hw : w ∈ trivR n m L hS) :
    subR n m n m (L.S (a + w)) = subR n m n m (L.S a) := by
  rw [L.S_add, subR_mul _ _ (hS a), hw.1, Matrix.mul_one]

lemma subU_add_trivU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2) (hw : w ∈ trivU n m L hS) :
    subU n m n m (L.S (a + w)) = subU n m n m (L.S a) := by
  rw [L.S_add, subU_mul _ _ (hS a), hw.1, Matrix.mul_one]

lemma phase_add_trivR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2)
    (hw : w ∈ trivR n m L hS) (y : Fin m → ℤ) :
    phase L (a + w) (Fin.append 0 y) = phase L a (Fin.append 0 y) := by
  rw [phase_cocycle Γ L a w, mulVec_append_of_blockDiag _ (hS w), Matrix.mulVec_zero, hw.1,
    Matrix.one_mulVec, phase_appendR hG L w (hS w), hw.1, Fbit_one, emb_zero]
  simp only [hw.2, zero_mul, Finset.sum_const_zero, zero_add, add_zero]

lemma phase_add_trivU (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2)
    (hw : w ∈ trivU n m L hS) (x : Fin n → ℤ) :
    phase L (a + w) (Fin.append x 0) = phase L a (Fin.append x 0) := by
  rw [phase_cocycle Γ L a w, mulVec_append_of_blockDiag _ (hS w), Matrix.mulVec_zero, hw.1,
    Matrix.one_mulVec, phase_appendU hG L w (hS w), hw.1, Fbit_one, emb_zero]
  simp only [hw.2, zero_mul, Finset.sum_const_zero, zero_add, add_zero]

lemma typeZero_all (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) : TypeZero F a := by
  by_cases ha : a = 0
  · subst ha; exact typeZero_zero Γ L F
  · exact hT a ha

lemma trivU_inf_trivR {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : trivR n m L hS ⊓ trivU n m L hS = ⊥ := by
  rw [eq_bot_iff]
  rintro a ⟨⟨hR1, hRt⟩, ⟨hU1, hUt⟩⟩
  apply L.faithful a (eq_one_of_blocks _ (hS a) hU1 hR1)
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k
  · exact hUt i
  · exact hRt i

lemma trivR_inf_trivU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : trivU n m L hS ⊓ trivR n m L hS = ⊥ := by
  rw [inf_comm]; exact trivU_inf_trivR L hS

end Local

/-! ### Linear algebra -/

section LinAlg

variable {r : ℕ}

lemma exists_compl_containing (K W : Submodule (ZMod 2) (Fin r → ZMod 2)) (h : W ⊓ K = ⊥) :
    ∃ C : Submodule (ZMod 2) (Fin r → ZMod 2), IsCompl C K ∧ W ≤ C := by
  obtain ⟨D, hD⟩ := Submodule.exists_isCompl (W ⊔ K)
  refine ⟨D ⊔ W, ⟨?_, ?_⟩, le_sup_right⟩
  · rw [disjoint_iff, eq_bot_iff]
    intro x ⟨hxC, hxK⟩
    obtain ⟨d, hd, w, hw, rfl⟩ := Submodule.mem_sup.1 hxC
    have hdWK : d ∈ W ⊔ K := by
      have : d = (d + w) - w := by abel
      rw [this]
      exact Submodule.sub_mem _ (Submodule.mem_sup_right hxK) (Submodule.mem_sup_left hw)
    have hd0 : d = 0 := by
      have : d ∈ D ⊓ (W ⊔ K) := ⟨hd, hdWK⟩
      rw [hD.symm.inf_eq_bot] at this
      exact this
    subst hd0
    rw [zero_add] at hxK ⊢
    have : w ∈ W ⊓ K := ⟨hw, hxK⟩
    rw [h] at this
    exact this
  · rw [codisjoint_iff, eq_top_iff]
    intro x _
    have hx : x ∈ D ⊔ (W ⊔ K) := by rw [hD.symm.sup_eq_top]; trivial
    have : D ⊔ (W ⊔ K) ≤ D ⊔ W ⊔ K := by
      rw [sup_assoc]
    exact this hx

/-- A basis map of a subspace. -/
lemma exists_basis_map (C : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    ∃ ι : (Fin (Module.finrank (ZMod 2) C) → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2),
      Function.Injective ι ∧ LinearMap.range ι = C := by
  let bC : Module.Basis (Fin (Module.finrank (ZMod 2) C)) (ZMod 2) C :=
    Module.finBasisOfFinrankEq (ZMod 2) C rfl
  refine ⟨C.subtype ∘ₗ bC.equivFun.symm.toLinearMap, ?_, ?_⟩
  · intro x y hxy
    exact bC.equivFun.symm.injective (Subtype.ext hxy)
  · rw [LinearMap.range_comp, LinearEquiv.range, Submodule.map_top, Submodule.range_subtype]

lemma finrank_comap_of_le {r0 : ℕ} (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
    (hι : Function.Injective ι) (W : Submodule (ZMod 2) (Fin r → ZMod 2))
    (hW : W ≤ LinearMap.range ι) :
    Module.finrank (ZMod 2) (W.comap ι) = Module.finrank (ZMod 2) W := by
  have h1 := LinearEquiv.finrank_eq (Submodule.equivMapOfInjective ι hι (W.comap ι))
  rw [h1, Submodule.map_comap_eq_of_le hW]

end LinAlg

/-! ### The two halves -/

variable {r : ℕ}

/-- **First half.** `r − dim K_U + dim K_R ≤ 10`, from the self-pairing bound on the first
block. -/
theorem half_U (hSP : SelfPairBound) (Γ : GramData (8 + 8)) (hG : IsBlockDiag 8 8 8 8 Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) :
    r + Module.finrank (ZMod 2) (trivR 8 8 L hSb) ≤
      10 + Module.finrank (ZMod 2) (trivU 8 8 L hSb) := by
  classical
  set K := trivU 8 8 L hSb with hK
  set W := trivR 8 8 L hSb with hW
  obtain ⟨C, hCK, hWC⟩ := exists_compl_containing K W (trivU_inf_trivR L hSb)
  have hdim := Submodule.finrank_add_eq_of_isCompl hCK
  rw [Module.finrank_fin_fun] at hdim
  obtain ⟨ιC, hιC, hrange⟩ := exists_basis_map C
  have hιCm : ∀ a, ιC a ∈ C := fun a => by
    have := LinearMap.mem_range_self ιC a
    rwa [hrange] at this
  have hCK' : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ C ⊓ K := ⟨hιCm a, ha⟩
    rw [hCK.inf_eq_bot] at this
    exact this
  let L1 := restrictSub ιC L hιC
  have hS1 : ∀ a, IsBlockDiag 8 8 8 8 (L1.S a) := fun a => hSb (ιC a)
  let LU := projU Γ hG L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK')
  let FU : FixedData LU := Classical.choice (exists_fixedData (gramU Γ hG) LU)
  set W' := W.comap ιC
  have hW'dim : Module.finrank (ZMod 2) W' = Module.finrank (ZMod 2) W :=
    finrank_comap_of_le ιC hιC W (by rw [hrange]; exact hWC)
  -- the local `U`-data of `ιC y`, read off from `FU`
  have hdataU : ∀ y j, phase L (ιC y) (Fin.append (fun i => FU.U y i j) 0) =
      emb r (FU.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιC L hιC y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιC y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append v (0 : Fin 8 → ℤ)) (fixed_col _ _ (FU.U_fixed y) j)
    · rw [← projU_phase Γ hG L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK')]
      exact phase_U_emb (gramU Γ hG) LU FU y j
  have hrad : IsAnomalyRadical FU W' := by
    intro w' hw' x
    have hw : ιC w' ∈ W := hw'
    set a := ιC x
    obtain ⟨dR, UR, bR, hfixR, hspanR, hinjR, hbR⟩ := exists_dataR Γ L a (hSb a)
    have hfixR' : (subR 8 8 8 8 (L.S (a + ιC w')) - 1) * UR = 0 := by
      rw [subR_add_trivR L hSb a _ hw]; exact hfixR
    have hspanR' : ∀ v, (subR 8 8 8 8 (L.S (a + ιC w')) - 1) *ᵥ v = 0 → ∃ y, UR *ᵥ y = v := by
      rw [subR_add_trivR L hSb a _ hw]; exact hspanR
    have hbR' : ∀ j, phase L (a + ιC w') (Fin.append 0 (fun i => UR i j)) = emb r (bR j) := by
      intro j; rw [phase_add_trivR Γ hG L hSb a _ hw]; exact hbR j
    have h1 := (typeZero_iff_blocks Γ hG L F a (hSb a) (FU.U x) UR (FU.b x) bR
      (FU.U_fixed x) (FU.U_spans x) (FU.U_indep x) (hdataU x) hfixR hspanR hinjR hbR).1
      (typeZero_all Γ L F hT a)
    have hxw : ιC (x + w') = a + ιC w' := map_add ιC x w'
    have h2 := (typeZero_iff_blocks Γ hG L F (a + ιC w') (hSb _) (FU.U (x + w')) UR
      (FU.b (x + w')) bR (by rw [← hxw]; exact FU.U_fixed (x + w'))
      (by rw [← hxw]; exact FU.U_spans (x + w')) (FU.U_indep (x + w'))
      (fun j => by rw [← hxw]; exact hdataU (x + w') j) hfixR' hspanR' hinjR hbR').1
      (typeZero_all Γ L F hT _)
    obtain ⟨z1, hz1⟩ := h1
    obtain ⟨z2, hz2⟩ := h2
    constructor
    · rintro ⟨k, hk⟩
      refine ⟨k - z2 + z1, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FU.d (x + w') : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U (x + w')) (FU.b (x + w')) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FU.d x : ℚ) + 2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U x) (FU.b x) =
        8 * ((k - z2 + z1 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
    · rintro ⟨k, hk⟩
      refine ⟨k - z1 + z2, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FU.d x : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U x) (FU.b x) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FU.d (x + w') : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U (x + w')) (FU.b (x + w')) =
        8 * ((k - z1 + z2 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
  have := hSP (Module.finrank (ZMod 2) C) (gramU Γ hG) LU FU W' hrad
  omega

/-- **Second half.** `r − dim K_R + dim K_U ≤ 10`, from the self-pairing bound on the second
block. -/
theorem half_R (hSP : SelfPairBound) (Γ : GramData (8 + 8)) (hG : IsBlockDiag 8 8 8 8 Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) :
    r + Module.finrank (ZMod 2) (trivU 8 8 L hSb) ≤
      10 + Module.finrank (ZMod 2) (trivR 8 8 L hSb) := by
  classical
  set K := trivR 8 8 L hSb with hK
  set W := trivU 8 8 L hSb with hW
  obtain ⟨C, hCK, hWC⟩ := exists_compl_containing K W (trivR_inf_trivU L hSb)
  have hdim := Submodule.finrank_add_eq_of_isCompl hCK
  rw [Module.finrank_fin_fun] at hdim
  obtain ⟨ιC, hιC, hrange⟩ := exists_basis_map C
  have hιCm : ∀ a, ιC a ∈ C := fun a => by
    have := LinearMap.mem_range_self ιC a
    rwa [hrange] at this
  have hCK' : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ C ⊓ K := ⟨hιCm a, ha⟩
    rw [hCK.inf_eq_bot] at this
    exact this
  let L1 := restrictSub ιC L hιC
  have hS1 : ∀ a, IsBlockDiag 8 8 8 8 (L1.S a) := fun a => hSb (ιC a)
  let LR := projR Γ hG L1 hS1 (projR_faithful_of_compl ιC L hιC hSb hCK')
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG) LR)
  set W' := W.comap ιC
  have hW'dim : Module.finrank (ZMod 2) W' = Module.finrank (ZMod 2) W :=
    finrank_comap_of_le ιC hιC W (by rw [hrange]; exact hWC)
  have hdataR : ∀ y j, phase L (ιC y) (Fin.append 0 (fun i => FR.U y i j)) =
      emb r (FR.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιC L hιC y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιC y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append (0 : Fin 8 → ℤ) v) (fixed_col _ _ (FR.U_fixed y) j)
    · rw [← projR_phase Γ hG L1 hS1 (projR_faithful_of_compl ιC L hιC hSb hCK')]
      exact phase_U_emb (gramR Γ hG) LR FR y j
  have hrad : IsAnomalyRadical FR W' := by
    intro w' hw' x
    have hw : ιC w' ∈ W := hw'
    set a := ιC x
    obtain ⟨dU, UU, bU, hfixU, hspanU, hinjU, hbU⟩ := exists_dataU Γ L a (hSb a)
    have hfixU' : (subU 8 8 8 8 (L.S (a + ιC w')) - 1) * UU = 0 := by
      rw [subU_add_trivU L hSb a _ hw]; exact hfixU
    have hspanU' : ∀ v, (subU 8 8 8 8 (L.S (a + ιC w')) - 1) *ᵥ v = 0 → ∃ y, UU *ᵥ y = v := by
      rw [subU_add_trivU L hSb a _ hw]; exact hspanU
    have hbU' : ∀ j, phase L (a + ιC w') (Fin.append (fun i => UU i j) 0) = emb r (bU j) := by
      intro j; rw [phase_add_trivU Γ hG L hSb a _ hw]; exact hbU j
    have h1 := (typeZero_iff_blocks Γ hG L F a (hSb a) UU (FR.U x) bU (FR.b x)
      hfixU hspanU hinjU hbU (FR.U_fixed x) (FR.U_spans x) (FR.U_indep x) (hdataR x)).1
      (typeZero_all Γ L F hT a)
    have hxw : ιC (x + w') = a + ιC w' := map_add ιC x w'
    have h2 := (typeZero_iff_blocks Γ hG L F (a + ιC w') (hSb _) UU (FR.U (x + w')) bU
      (FR.b (x + w')) hfixU' hspanU' hinjU hbU'
      (by rw [← hxw]; exact FR.U_fixed (x + w'))
      (by rw [← hxw]; exact FR.U_spans (x + w')) (FR.U_indep (x + w'))
      (fun j => by rw [← hxw]; exact hdataR (x + w') j)).1
      (typeZero_all Γ L F hT _)
    obtain ⟨z1, hz1⟩ := h1
    obtain ⟨z2, hz2⟩ := h2
    constructor
    · rintro ⟨k, hk⟩
      refine ⟨k - z2 + z1, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FR.d (x + w') : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U (x + w')) (FR.b (x + w')) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FR.d x : ℚ) + 2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U x) (FR.b x) =
        8 * ((k - z2 + z1 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
    · rintro ⟨k, hk⟩
      refine ⟨k - z1 + z2, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FR.d x : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U x) (FR.b x) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FR.d (x + w') : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U (x + w')) (FR.b (x + w')) =
        8 * ((k - z1 + z2 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
  have := hSP (Module.finrank (ZMod 2) C) (gramR Γ hG) LR FR W' hrad
  omega

/-- **Block-preserving actions on `E8 ⊥ E8`**: the self-pairing bound implies `r ≤ 10`. -/
theorem rank_le_ten_of_selfPair (hSP : SelfPairBound) (Γ : GramData (8 + 8))
    (hG : IsBlockDiag 8 8 8 8 Γ.G) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) : r ≤ 10 := by
  have h1 := half_U hSP Γ hG L F hT hSb
  have h2 := half_R hSP Γ hG L F hT hSb
  omega

/-- **`BlockPresL 2` follows from the self-pairing bound.** -/
theorem blockPresL_two_of_selfPair (hSP : SelfPairBound) : R15.BlockPresL 2 := by
  intro r Γ hG L F hT hS
  have hG' : IsBlockDiag (8 * 1) 8 (8 * 1) 8 Γ.G := isBlockDiag_of_blockGram8 (t := 1) Γ.G hG
  have hSb : ∀ a, IsBlockDiag (8 * 1) 8 (8 * 1) 8 (L.S a) :=
    fun a => isBlockDiag_of_blockGram8 (t := 1) (L.S a) (hS a)
  exact rank_le_ten_of_selfPair hSP Γ hG' L F hT hSb

/-- **`BlockPresL 2` reduces to one configuration on `E8`**: it holds unless some lifted action
of rank `8` on a rank-8 Gram matrix has an anomaly radical of dimension `3`. -/
theorem blockPresL_two_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : R15.BlockPresL 2 :=
  blockPresL_two_of_selfPair (selfPairBound_of_no_exceptional h83)

/-- **Statement L on `E8 ⊥ E8` reduces to the self-pairing bound.** -/
theorem LHoldsOnBlocks8_two_of_selfPair (hSP : SelfPairBound) : R9.LHoldsOnBlocks8 2 := by
  apply R19.LHoldsOnBlocks8_of_blockPres 2
  intro f hf
  interval_cases f
  · intro r Γ _ L _ _ _
    have := rank_zero_of_dim_zero L
    omega
  · intro r Γ hG L F hT _
    have := R13.rank_le_five_of_gramData8 Γ L F hT
    omega
  · exact blockPresL_two_of_selfPair hSP

/-- **Statement L on `E8 ⊥ E8` reduces to one configuration on `E8`.** -/
theorem LHoldsOnBlocks8_two_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : R9.LHoldsOnBlocks8 2 :=
  LHoldsOnBlocks8_two_of_selfPair (selfPairBound_of_no_exceptional h83)

end R20
end B905.LatticeL
