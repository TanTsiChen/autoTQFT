import B905L_R14_Local

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 14 (part 4): additivity of the type-zero quantity over an orthogonal splitting

For an element `a` whose isometry preserves `ℤ^{n+m} = ℤ^n ⊥ ℤ^m`, choose bases `U_U`, `U_R` of
the fixed lattices of the two diagonal blocks of `S_a`, with the bits `b_U`, `b_R` of the phases
of `a` on them. Then (`typeZero_iff_blocks`)

  `TypeZero F a  ↔  (n − d_U + 2 b_Uᵀ H_U⁻¹ b_U) + (m − d_R + 2 b_Rᵀ H_R⁻¹ b_R) ∈ 8ℤ`,

for every choice of fixed-lattice data `F`: the anomaly of `a` is the sum of the two local
anomalies. (`blockMat_fixed_basis` shows that `blockMat U_U U_R` is a basis of the fixed lattice
of `S_a`, and `shiftNorm_blockMat` that the shifted norm is additive.)
-/

open Matrix

namespace B905.LatticeL
namespace R14

open K11 R8

variable {c r : ℕ}

/-- The phase on a family of fixed vectors whose bits are known on the basis vectors. -/
lemma phase_of_bits (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) {d : ℕ}
    (U : Matrix (Fin c) (Fin d) ℤ) (b : Fin d → ZMod 2) (hfix : (L.S a - 1) * U = 0)
    (hb : ∀ j, phase L a (fun i => U i j) = emb r (b j)) (y : Fin d → ℤ) :
    phase L a (U *ᵥ y) = 2 ^ r * (((y ⬝ᵥ fun j => ((b j).val : ℤ)) : ℤ) : ZMod (2 ^ (r + 1))) := by
  have hfv : ∀ y, L.S a *ᵥ (U *ᵥ y) = U *ᵥ y := fixed_mulVec _ _ hfix
  have := eq_of_same_polar (fun y => phase L a (U *ᵥ y))
    (fun y => 2 ^ r * (((y ⬝ᵥ fun j => ((b j).val : ℤ)) : ℤ) : ZMod (2 ^ (r + 1))))
    (fun y y' => ?_) (fun j => ?_)
  · exact congrFun this y
  · try simp only
    rw [Matrix.mulVec_add, phase_add Γ L, bilin_fixed_zero _ _ _ _ (hfv y) (hfv y'),
      add_dotProduct, Int.cast_add]
    ring
  · try simp only
    rw [mulVec_single_one_eq]
    have e : (Pi.single j 1 ⬝ᵥ fun j => ((b j).val : ℤ)) = ((b j).val : ℤ) := by
      simp [dotProduct, Pi.single_apply]
    rw [e, hb j]
    simp [emb]

/-- The converse of `typeZero_of_basis`: type zero gives the congruence in any basis whose bits
are read off from the phases. -/
theorem basis_congr_of_typeZero (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (b : Fin d → ZMod 2)
    (hfix : (L.S a - 1) * U = 0) (hspan : ∀ x, (L.S a - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec)
    (hb : ∀ j, phase L a (fun i => U i j) = emb r (b j)) (hT : TypeZero F a) :
    ∃ z : ℤ, ((c : ℚ) - (d : ℚ)) + 2 * shiftNorm Γ.G U b = 8 * z := by
  obtain ⟨k, hk⟩ := hT
  set γ : Fin d → ℤ := fun j => ((b j).val : ℤ) with hγ
  have hph := phase_of_bits Γ L a U b hfix hb
  have hchar := charVec_of_phase Γ L a U hfix hspan hinj γ hph
  have hbits : ∀ y y', F.U a *ᵥ y' = U *ᵥ y →
      (((y' ⬝ᵥ fun j => ((F.b a j).val : ℤ)) : ℤ) : ZMod 2) = ((y ⬝ᵥ γ : ℤ) : ZMod 2) := by
    intro y y' heq
    have h1 := phase_U Γ L F a y'
    rw [heq, hph] at h1
    exact ((half_mul_intCast_eq_iff _ _).1 h1).symm
  obtain ⟨k', hk'⟩ := typeZero_transfer Γ (L.S a) U (F.U a) hfix hspan hinj (F.U_fixed a)
    (F.U_spans a) (F.U_indep a) γ (F.b a) hchar hbits k hk
  refine ⟨k', ?_⟩
  have hq : (fun j => ((b j).val : ℚ)) = qv γ := by funext j; simp [qv, γ]
  unfold shiftNorm
  rw [hq]
  exact hk'

section Split

variable {n m : ℕ}

/-- The block-diagonal matrix of two fixed-lattice bases is a basis of the fixed lattice of a
block-diagonal matrix. -/
lemma blockMat_fixed_basis (S : Matrix (Fin (n + m)) (Fin (n + m)) ℤ)
    (hS : IsBlockDiag n m n m S) {dU dR : ℕ} (UU : Matrix (Fin n) (Fin dU) ℤ)
    (UR : Matrix (Fin m) (Fin dR) ℤ)
    (hfixU : (subU n m n m S - 1) * UU = 0)
    (hspanU : ∀ x, (subU n m n m S - 1) *ᵥ x = 0 → ∃ y, UU *ᵥ y = x)
    (hinjU : Function.Injective UU.mulVec)
    (hfixR : (subR n m n m S - 1) * UR = 0)
    (hspanR : ∀ x, (subR n m n m S - 1) *ᵥ x = 0 → ∃ y, UR *ᵥ y = x)
    (hinjR : Function.Injective UR.mulVec) :
    (S - 1) * blockMat UU UR = 0 ∧
    (∀ x, (S - 1) *ᵥ x = 0 → ∃ y, blockMat UU UR *ᵥ y = x) ∧
    Function.Injective (blockMat UU UR).mulVec := by
  have hUf : IsBlockDiag n m dU dR (blockMat UU UR) := isBlockDiag_blockMat _ _
  have hUfy : ∀ y : Fin (dU + dR) → ℤ, blockMat UU UR *ᵥ y =
      Fin.append (UU *ᵥ fun j => y (Fin.castAdd dR j)) (UR *ᵥ fun j => y (Fin.natAdd dU j)) := by
    intro y
    conv_lhs => rw [append_split y]
    rw [mulVec_append_of_blockDiag _ hUf, subU_blockMat, subR_blockMat]
  have hfU := fixed_mulVec _ _ hfixU
  have hfR := fixed_mulVec _ _ hfixR
  have hfixx : ∀ (M : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) x, (M - 1) *ᵥ x = 0 ↔ M *ᵥ x = x := by
    intro M x; rw [Matrix.sub_mulVec, Matrix.one_mulVec, sub_eq_zero]
  refine ⟨?_, ?_, ?_⟩
  · apply mat_eq_of_mulVec
    intro y
    rw [← Matrix.mulVec_mulVec, hUfy, Matrix.zero_mulVec, hfixx, mulVec_append_of_blockDiag _ hS,
      hfU, hfR]
  · intro x hx
    rw [hfixx, append_split x, mulVec_append_of_blockDiag _ hS] at hx
    obtain ⟨h1, h2⟩ := append_inj hx
    obtain ⟨y1, hy1⟩ := hspanU _ (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, h1, sub_self])
    obtain ⟨y2, hy2⟩ := hspanR _ (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, h2, sub_self])
    refine ⟨Fin.append y1 y2, ?_⟩
    rw [hUfy]
    simp only [Fin.append_left, Fin.append_right]
    rw [show (fun j => y1 j) = y1 from rfl, show (fun j => y2 j) = y2 from rfl, hy1, hy2]
    exact (append_split x).symm
  · intro y y' hyy
    have hyy' : blockMat UU UR *ᵥ y = blockMat UU UR *ᵥ y' := hyy
    rw [hUfy, hUfy] at hyy'
    obtain ⟨h1, h2⟩ := append_inj hyy'
    rw [append_split y, append_split y', hinjU h1, hinjR h2]

/-- **The shifted norm is additive** over a block-diagonal basis. -/
lemma shiftNorm_blockMat (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) {dU dR : ℕ}
    (UU : Matrix (Fin n) (Fin dU) ℤ) (UR : Matrix (Fin m) (Fin dR) ℤ)
    (hinjU : Function.Injective UU.mulVec) (hinjR : Function.Injective UR.mulVec)
    (bU : Fin dU → ZMod 2) (bR : Fin dR → ZMod 2) :
    shiftNorm Γ.G (blockMat UU UR) (Fin.append bU bR) =
      shiftNorm (gramU Γ hG).G UU bU + shiftNorm (gramR Γ hG).G UR bR := by
  have hUf : IsBlockDiag n m dU dR (blockMat UU UR) := isBlockDiag_blockMat _ _
  have hH : IsBlockDiag dU dR dU dR ((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR) :=
    (hUf.transpose.mul hG).mul hUf
  have hHU : subU dU dR dU dR ((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR) =
      UUᵀ * (gramU Γ hG).G * UU := by
    rw [subU_mul _ _ (hUf.transpose.mul hG), subU_mul _ _ hUf.transpose, subU_transpose,
      subU_blockMat]
    rfl
  have hHR : subR dU dR dU dR ((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR) =
      URᵀ * (gramR Γ hG).G * UR := by
    rw [subR_mul _ _ (hUf.transpose.mul hG), subR_mul _ _ hUf.transpose, subR_transpose,
      subR_blockMat]
    rfl
  have hinjf : Function.Injective (blockMat UU UR).mulVec := by
    have hUfy : ∀ y : Fin (dU + dR) → ℤ, blockMat UU UR *ᵥ y =
        Fin.append (UU *ᵥ fun j => y (Fin.castAdd dR j)) (UR *ᵥ fun j => y (Fin.natAdd dU j)) := by
      intro y
      conv_lhs => rw [append_split y]
      rw [mulVec_append_of_blockDiag _ hUf, subU_blockMat, subR_blockMat]
    intro y y' hyy
    have hyy' : blockMat UU UR *ᵥ y = blockMat UU UR *ᵥ y' := hyy
    rw [hUfy, hUfy] at hyy'
    obtain ⟨h1, h2⟩ := append_inj hyy'
    rw [append_split y, append_split y', hinjU h1, hinjR h2]
  set vU : Fin dU → ℚ := fun j => ((bU j).val : ℚ)
  set vR : Fin dR → ℚ := fun j => ((bR j).val : ℚ)
  set wU := (qm (UUᵀ * (gramU Γ hG).G * UU))⁻¹ *ᵥ vU with hwU
  set wR := (qm (URᵀ * (gramR Γ hG).G * UR))⁻¹ *ᵥ vR with hwR
  have hwU' : qm (UUᵀ * (gramU Γ hG).G * UU) *ᵥ wU = vU := by
    rw [hwU, Matrix.mulVec_mulVec,
      Matrix.mul_nonsing_inv _ (gram_det_unit (gramU Γ hG) UU hinjU), Matrix.one_mulVec]
  have hwR' : qm (URᵀ * (gramR Γ hG).G * UR) *ᵥ wR = vR := by
    rw [hwR, Matrix.mulVec_mulVec,
      Matrix.mul_nonsing_inv _ (gram_det_unit (gramR Γ hG) UR hinjR), Matrix.one_mulVec]
  have hv : (fun j => ((Fin.append bU bR j).val : ℚ)) = Fin.append vU vR := by
    funext k
    refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp [vU, vR]
  have hw : qm ((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR) *ᵥ Fin.append wU wR =
      Fin.append vU vR := by
    rw [qmulVec_append_of_blockDiag _ hH, hHU, hHR, hwU', hwR']
  have hQ := inv_quad_of_mulVec _ (gram_det_unit Γ _ hinjf) _ _ hw
  unfold shiftNorm
  rw [hv]
  rw [show ((((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR).map (Int.cast : ℤ → ℚ))⁻¹ *ᵥ
      Fin.append vU vR) = (qm ((blockMat UU UR)ᵀ * Γ.G * blockMat UU UR))⁻¹ *ᵥ
      Fin.append vU vR from rfl, hQ]
  simp only [dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right]
  rfl

/-- **Additivity of the anomaly.** For a block-preserving element `a` of a lifted action on
`ℤ^n ⊥ ℤ^m`, with local fixed-lattice bases and local bits read off from the phases of `a`, the
type-zero congruence of `a` (in any `FixedData`) is equivalent to the congruence for the *sum*
of the two local type-zero quantities. -/
theorem typeZero_iff_blocks (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (a : Fin r → ZMod 2)
    (hS : IsBlockDiag n m n m (L.S a)) {dU dR : ℕ} (UU : Matrix (Fin n) (Fin dU) ℤ)
    (UR : Matrix (Fin m) (Fin dR) ℤ) (bU : Fin dU → ZMod 2) (bR : Fin dR → ZMod 2)
    (hfixU : (subU n m n m (L.S a) - 1) * UU = 0)
    (hspanU : ∀ x, (subU n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UU *ᵥ y = x)
    (hinjU : Function.Injective UU.mulVec)
    (hbU : ∀ j, phase L a (Fin.append (fun i => UU i j) 0) = emb r (bU j))
    (hfixR : (subR n m n m (L.S a) - 1) * UR = 0)
    (hspanR : ∀ x, (subR n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UR *ᵥ y = x)
    (hinjR : Function.Injective UR.mulVec)
    (hbR : ∀ j, phase L a (Fin.append 0 (fun i => UR i j)) = emb r (bR j)) :
    TypeZero F a ↔ ∃ z : ℤ,
      (((n : ℚ) - dU) + 2 * shiftNorm (subU n m n m Γ.G) UU bU) +
        (((m : ℚ) - dR) + 2 * shiftNorm (subR n m n m Γ.G) UR bR) = 8 * z := by
  obtain ⟨hfix, hspan, hinj⟩ := blockMat_fixed_basis (L.S a) hS UU UR hfixU hspanU hinjU
    hfixR hspanR hinjR
  have hb : ∀ j, phase L a (fun i => blockMat UU UR i j) = emb r (Fin.append bU bR j) := by
    intro j
    refine Fin.addCases (fun j => ?_) (fun j => ?_) j
    · have hcol : (fun i => blockMat UU UR i (Fin.castAdd dR j)) =
          Fin.append (fun i => UU i j) (0 : Fin m → ℤ) := by
        funext k
        refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp
      rw [hcol, hbU j, Fin.append_left]
    · have hcol : (fun i => blockMat UU UR i (Fin.natAdd dU j)) =
          Fin.append (0 : Fin n → ℤ) (fun i => UR i j) := by
        funext k
        refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp
      rw [hcol, hbR j, Fin.append_right]
  have hsum : ((((n + m : ℕ) : ℚ) - ((dU + dR : ℕ) : ℚ)) +
      2 * shiftNorm Γ.G (blockMat UU UR) (Fin.append bU bR)) =
      (((n : ℚ) - dU) + 2 * shiftNorm (subU n m n m Γ.G) UU bU) +
        (((m : ℚ) - dR) + 2 * shiftNorm (subR n m n m Γ.G) UR bR) := by
    rw [shiftNorm_blockMat Γ hG UU UR hinjU hinjR bU bR]
    push_cast
    show _ = ((n : ℚ) - dU + 2 * shiftNorm (gramU Γ hG).G UU bU) +
      ((m : ℚ) - dR + 2 * shiftNorm (gramR Γ hG).G UR bR)
    ring
  constructor
  · intro hT
    obtain ⟨z, hz⟩ := basis_congr_of_typeZero Γ L F a _ _ hfix hspan hinj hb hT
    exact ⟨z, by rw [← hsum]; exact hz⟩
  · rintro ⟨z, hz⟩
    exact typeZero_of_basis Γ L F a _ _ hfix hspan hinj hb ⟨z, by rw [hsum]; exact hz⟩

end Split

end R14
end B905.LatticeL
