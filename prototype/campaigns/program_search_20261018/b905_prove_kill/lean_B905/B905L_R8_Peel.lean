import B905L_R8

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 8 (continued): the peeling theorem
-/

open Matrix

namespace B905.LatticeL
namespace R8

open K11

variable {n m r : ℕ}

lemma inv_quad_of_mulVec {d : ℕ} (H : Matrix (Fin d) (Fin d) ℚ) (hu : IsUnit H.det)
    (v w : Fin d → ℚ) (hw : H *ᵥ w = v) : v ⬝ᵥ (H⁻¹ *ᵥ v) = v ⬝ᵥ w := by
  subst hw
  rw [Matrix.mulVec_mulVec, Matrix.nonsing_inv_mul _ hu, Matrix.one_mulVec]

/-- **Type zero passes to the second summand.** If the action is trivial on the first summand
`ℤ^n`, the type-zero congruence of `a` on `ℤ^{n+m}` implies the type-zero congruence of `a`
for the restricted action on `ℤ^m` (with any choice of fixed-lattice data there). -/
theorem blockR_typeZero (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (h : TrivOnU n m L) (F : FixedData L)
    (FR : FixedData (blockR Γ hG L h)) (a : Fin r → ZMod 2) (hT : TypeZero F a) :
    TypeZero FR a := by
  obtain ⟨k, hk⟩ := hT
  set d := FR.d a with hd
  set UR := FR.U a with hUR
  let Uf : Matrix (Fin (n + m)) (Fin (n + d)) ℤ := blockMat 1 UR
  have hUf : IsBlockDiag n m n d Uf := isBlockDiag_blockMat _ _
  let βZ : Fin d → ℤ := fun j => ((FR.b a j).val : ℤ)
  let γ : Fin (n + d) → ℤ := Fin.append 0 βZ
  have hUfy : ∀ y : Fin (n + d) → ℤ, Uf *ᵥ y =
      Fin.append (fun i => y (Fin.castAdd d i)) (UR *ᵥ fun j => y (Fin.natAdd n j)) := by
    intro y
    conv_lhs => rw [append_split y]
    rw [mulVec_append_of_blockDiag _ hUf, subU_blockMat, subR_blockMat, Matrix.one_mulVec]
  have hSx : ∀ (x1 : Fin n → ℤ) (x2 : Fin m → ℤ),
      L.S a *ᵥ Fin.append x1 x2 = Fin.append x1 ((blockR Γ hG L h).S a *ᵥ x2) := by
    intro x1 x2
    rw [mulVec_append_of_blockDiag _ (h.blk a), h.idU a, Matrix.one_mulVec]
    rfl
  have hfixR : ∀ y, (blockR Γ hG L h).S a *ᵥ (UR *ᵥ y) = UR *ᵥ y :=
    fixed_mulVec _ _ (FR.U_fixed a)
  have hfix : (L.S a - 1) * Uf = 0 := by
    apply mat_eq_of_mulVec
    intro y
    rw [← Matrix.mulVec_mulVec, hUfy, Matrix.sub_mulVec, hSx, hfixR, Matrix.one_mulVec,
      sub_self, Matrix.zero_mulVec]
  have hspan : ∀ x, (L.S a - 1) *ᵥ x = 0 → ∃ y, Uf *ᵥ y = x := by
    intro x hx
    rw [append_split x, Matrix.sub_mulVec, hSx, Matrix.one_mulVec, sub_eq_zero] at hx
    have h2 := (append_inj hx).2
    obtain ⟨y2, hy2⟩ := FR.U_spans a (fun j => x (Fin.natAdd n j))
      (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, h2, sub_self])
    refine ⟨Fin.append (fun i => x (Fin.castAdd m i)) y2, ?_⟩
    rw [hUfy]
    simp only [Fin.append_left, Fin.append_right]
    rw [show (fun j => y2 j) = y2 from rfl, hy2]
    exact (append_split x).symm
  have hinj : Function.Injective Uf.mulVec := by
    intro y y' hyy
    have hyy' : Uf *ᵥ y = Uf *ᵥ y' := hyy
    rw [hUfy, hUfy] at hyy'
    obtain ⟨h1, h2⟩ := append_inj hyy'
    have h3 := FR.U_indep a h2
    rw [append_split y, append_split y', h1]
    exact congrArg _ h3
  have hph : ∀ y, phase L a (Uf *ᵥ y) = 2 ^ r * (((y ⬝ᵥ γ : ℤ)) : ZMod (2 ^ (r + 1))) := by
    intro y
    have e1 : phase L a (Uf *ᵥ y) = phase (blockR Γ hG L h) a (UR *ᵥ fun j => y (Fin.natAdd n j)) := by
      rw [hUfy]
      unfold phase
      rw [Fbit_block hG (h.blk a) (h.idU a), Fin.sum_univ_add]
      simp only [h.tU, zero_mul, Finset.sum_const_zero, zero_add, Fin.append_right]
      rfl
    rw [e1, phase_U (gramR Γ hG) (blockR Γ hG L h) FR a]
    congr 2
    simp only [dotProduct, Fin.sum_univ_add, γ, Fin.append_left, Fin.append_right, Pi.zero_apply,
      mul_zero, Finset.sum_const_zero, zero_add]
    rfl
  have hchar := charVec_of_phase Γ L a Uf hfix hspan hinj γ hph
  have hbits : ∀ y y', F.U a *ᵥ y' = Uf *ᵥ y →
      (((y' ⬝ᵥ fun j => ((F.b a j).val : ℤ)) : ℤ) : ZMod 2) = ((y ⬝ᵥ γ : ℤ) : ZMod 2) := by
    intro y y' heq
    have h1 := phase_U Γ L F a y'
    rw [heq, hph] at h1
    exact ((half_mul_intCast_eq_iff _ _).1 h1).symm
  obtain ⟨k', hk'⟩ := typeZero_transfer Γ (L.S a) Uf (F.U a) hfix hspan hinj (F.U_fixed a)
    (F.U_spans a) (F.U_indep a) γ (F.b a) hchar hbits k hk
  -- the quadratic term
  have hH : IsBlockDiag n d n d (Ufᵀ * Γ.G * Uf) := (hUf.transpose.mul hG).mul hUf
  have hHR : subR n d n d (Ufᵀ * Γ.G * Uf) = URᵀ * (gramR Γ hG).G * UR := by
    rw [subR_mul _ _ (hUf.transpose.mul hG), subR_mul _ _ hUf.transpose, subR_transpose,
      subR_blockMat]
    rfl
  set wR : Fin d → ℚ := (qm (URᵀ * (gramR Γ hG).G * UR))⁻¹ *ᵥ qv βZ with hwR
  have hwR' : qm (URᵀ * (gramR Γ hG).G * UR) *ᵥ wR = qv βZ := by
    rw [hwR, Matrix.mulVec_mulVec,
      Matrix.mul_nonsing_inv _ (gram_det_unit (gramR Γ hG) UR (FR.U_indep a)), Matrix.one_mulVec]
  have hqγ : qv γ = Fin.append (0 : Fin n → ℚ) (qv βZ) := by
    funext k
    refine Fin.addCases (fun i => ?_) (fun i => ?_) k
    · simp [γ, qv]
    · simp [γ, qv]
  have hw : qm (Ufᵀ * Γ.G * Uf) *ᵥ Fin.append (0 : Fin n → ℚ) wR = qv γ := by
    rw [qmulVec_append_of_blockDiag _ hH, hHR, hwR', Matrix.mulVec_zero, hqγ]
  have hQ := inv_quad_of_mulVec _ (gram_det_unit Γ Uf hinj) _ _ hw
  have hQ2 : qv γ ⬝ᵥ Fin.append (0 : Fin n → ℚ) wR = qv βZ ⬝ᵥ wR := by
    rw [hqγ]
    simp only [dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right, Pi.zero_apply,
      mul_zero, Finset.sum_const_zero, zero_add]
  have hsn : shiftNorm (gramR Γ hG).G UR (FR.b a) = qv βZ ⬝ᵥ wR := by
    have hq : (fun j => ((FR.b a j).val : ℚ)) = qv βZ := by funext j; simp [qv, βZ]
    rw [shiftNorm, hq]
  refine ⟨k', ?_⟩
  show (m : ℚ) - (d : ℚ) + 2 * shiftNorm (gramR Γ hG).G UR (FR.b a) = 8 * k'
  rw [hsn]
  rw [hQ, hQ2] at hk'
  push_cast at hk'
  linarith

end R8
end B905.LatticeL

namespace B905.LatticeL
namespace R8

open K11

variable {n m r : ℕ}

/-- The subgroup `A_U ⊆ F₂^r` of elements acting trivially on the first summand: the isometry
is the identity on `ℤ^n` and the phases vanish on its basis vectors (so the lift is the
identity on the lattice VOA of the first summand). The **image rank on the first summand** is
`r_U = r − dim A_U`. -/
def trivU (n m : ℕ) {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | subU n m n m (L.S a) = 1 ∧ ∀ i, L.t a (Fin.castAdd m i) = 0}
  zero_mem' := ⟨by rw [L.S_zero, subU_one], fun i => by rw [L.t_zero]; rfl⟩
  add_mem' := by
    rintro a b ⟨haU, hat⟩ ⟨hbU, hbt⟩
    refine ⟨by rw [L.S_add, subU_mul _ _ (hS a), haU, hbU, Matrix.one_mul], fun i => ?_⟩
    have hcol : (fun k => L.S b k (Fin.castAdd m i)) =
        fun k => (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) k (Fin.castAdd m i) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · have := congrFun (congrFun hbU j) i
        simp only [subU, Matrix.of_apply] at this
        rw [this, Matrix.one_apply, Matrix.one_apply]
        simp only [Fin.castAdd_inj]
      · rw [(hS b).ru, Matrix.one_apply_ne]
        intro h; have := congrArg Fin.val h; simp at this; omega
    rw [L.cocycle, hcol, Fbit_basis, Fin.sum_univ_add]
    simp only [hat, hbt, zero_mul, Finset.sum_const_zero, zero_add, (hS b).ru, Int.cast_zero,
      mul_zero, ZMod.val_zero, Nat.cast_zero]
  smul_mem' := by
    rintro x a ⟨haU, hat⟩
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]
      exact ⟨by rw [L.S_zero, subU_one], fun i => by rw [L.t_zero]; rfl⟩
    · rw [one_smul]; exact ⟨haU, hat⟩

/-- **Peeling, exact form.** Let `Γ = ℤ^n ⊥ ℤ^m` (block-diagonal Gram matrix) carry a lifted
action satisfying all hypotheses of Statement L, with every isometry preserving both summands.
If Statement L holds at charge `m` (with `0 < m`, `8 ∣ m`), then the subgroup `A_U` acting
trivially on the first summand has `8 · dim A_U ≤ 5 m`.

Proof: restrict to `A_U` (renormalizing the phases, `restrictSub`), restrict the action to the
second summand (`blockR`), transfer the type-zero congruences (`blockR_typeZero`), choose
fixed-lattice data (`exists_fixedData`) and apply Statement L at charge `m`. -/
theorem peel_block (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (hm : 0 < m) (h8 : 8 ∣ m) (hL : LHoldsAt m) :
    8 * Module.finrank (ZMod 2) (trivU n m L hS) ≤ 5 * m := by
  classical
  set A := trivU n m L hS
  set r0 := Module.finrank (ZMod 2) A
  let bA : Module.Basis (Fin r0) (ZMod 2) A := Module.finBasisOfFinrankEq (ZMod 2) A rfl
  let ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2) :=
    A.subtype ∘ₗ bA.equivFun.symm.toLinearMap
  have hι : Function.Injective ι := by
    intro x y hxy
    exact bA.equivFun.symm.injective (Subtype.ext hxy)
  have hιA : ∀ a, ι a ∈ A := fun a => (bA.equivFun.symm a).2
  let L0 := restrictSub ι L hι
  let F0 := restrictSubFixed ι F hι
  have htriv : TrivOnU n m L0 := by
    refine ⟨fun a => hS (ι a), fun a => (hιA a).1, fun a i => ?_⟩
    show ((nZ ι L a (Fin.castAdd m i) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0
    have hS1 := (hιA a).1
    have ht0 : tZ L (ι a) (Fin.castAdd m i) = 0 := by
      simp only [tZ, (hιA a).2 i, ZMod.val_zero, Nat.cast_zero]
    have hv : vecMul (sigmaZ ι L) (L.S (ι a)) (Fin.castAdd m i) = sigmaZ ι L (Fin.castAdd m i) := by
      simp only [vecMul, dotProduct, Fin.sum_univ_add, (hS (ι a)).ru, mul_zero,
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
    have hnum : numZ ι L a (Fin.castAdd m i) = 0 := by
      simp only [numZ, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, ht0, hv, mul_zero, sub_self]
    simp only [nZ, hnum, Int.zero_ediv, Int.cast_zero]
  let LR := blockR Γ hG L0 htriv
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG) LR)
  have hTR : ∀ a, a ≠ 0 → TypeZero FR a := by
    intro a ha
    apply blockR_typeZero Γ hG L0 htriv F0 FR a
    exact (restrictSub_typeZero ι F hι a).2 (hT (ι a) (fun h => ha (hι (by rw [h, map_zero]))))
  have h2 := two_mul_rank_le (gramR Γ hG) LR FR hTR
  exact hL r0 hm h8 (by omega) (gramR Γ hG) LR FR hTR

/-- **Peeling, violation form (P).** In the situation of `peel_block`, write
`r_U = r − dim A_U` for the image rank of the action on the first summand. Then
`8 r ≤ 5 m + 8 r_U`. Hence, if the action violates Statement L (`5 (n + m) < 8 r`), then
`8 r_U ≥ 8 r − 5 m > 5 n`: with slack `s = r − 5(n+m)/8 > 0`, the image rank on the unimodular
summand is at least `5n/8 + s`. (The bound `r ≤ r_U + dim A_U` is an equality here, so this is
exactly the counting argument `r ≤ r_U + r_R` with `r_R ≤ 5m/8` supplied by induction.) -/
theorem peel_block_violation (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (hm : 0 < m) (h8 : 8 ∣ m) (hL : LHoldsAt m) :
    Module.finrank (ZMod 2) (trivU n m L hS) ≤ r ∧
    8 * r ≤ 5 * m + 8 * (r - Module.finrank (ZMod 2) (trivU n m L hS)) ∧
    (5 * (n + m) < 8 * r → 5 * n < 8 * (r - Module.finrank (ZMod 2) (trivU n m L hS))) := by
  have hP := peel_block Γ hG L F hT hS hm h8 hL
  have hle : Module.finrank (ZMod 2) (trivU n m L hS) ≤ r := by
    have := Submodule.finrank_le (trivU n m L hS)
    rwa [Module.finrank_fin_fun] at this
  refine ⟨hle, by omega, fun h => by omega⟩

end R8
end B905.LatticeL
