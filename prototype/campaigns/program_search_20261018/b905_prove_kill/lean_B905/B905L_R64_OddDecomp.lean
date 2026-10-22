import B905L_Milgram


/-!
# Round 64 (part 2): character decomposition of a half-projector-stable 2-self-dual lattice

K11's `card_range_pow_le_of_halfProj` treats a sublattice `N ⊆ ℤ^c` with `⟨N, N⟩ ⊆ 2ℤ`,
`⟨v, v⟩ ∈ 4ℤ` on `N`, `[ℤ^c : N]² = 2^c` and stable under all half-projectors `(1 + S_a)/2`:
then `N(1/2)` is *even* unimodular and splits into character pieces of rank `≥ 8`. Here the
norms are only assumed even, so `N(1/2)` is unimodular but possibly odd.

* `eight_dvd_rank_of_even_unimodular`: a positive definite even unimodular lattice has rank
  divisible by 8 (from Milgram's formula, `B905L_Milgram`).
* Unimodular (not necessarily even) versions of K11's character-basis lemmas (`cGram_posDef'`,
  `cGram_det_pos'`, `card_cIdx'`, `prod_det_cGram'`).
* **`halfProj_odd_decomp`**: the characters with a nonzero piece split as `E ⊔ O`; the action is
  determined by the values of the characters in `E ∪ O`; `8 |E| ≤ c`, and `8 |E| + 8 ≤ c` if
  `O ≠ ∅`; every `l ∈ O` has a vector `x ∈ N` in its eigenspace with `⟨x, x⟩ ≢ 0 (mod 4)`.
-/

open Matrix

namespace B905.LatticeL
namespace R64

open K11

variable {c r : ℕ}

/-! ### Even unimodular lattices have rank divisible by 8 -/

/-- **A positive definite even unimodular lattice has rank divisible by 8** (Milgram). -/
theorem eight_dvd_rank_of_even_unimodular {n : ℕ} (H : Matrix (Fin n) (Fin n) ℤ)
    (hsym : Hᵀ = H) (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H *ᵥ x))
    (heven : ∀ i, 2 ∣ H i i) (hdet : H.det = 1) : 8 ∣ n := by
  classical
  -- the inverse is even
  have hadjeven : ∀ i, 2 ∣ H.adjugate i i := by
    intro i
    have hHadj : H * H.adjugate = 1 := by rw [Matrix.mul_adjugate, hdet, one_smul]
    have h := int_quad_even H hsym heven (H.adjugate *ᵥ Pi.single i 1)
    rw [Matrix.mulVec_mulVec, hHadj, Matrix.one_mulVec, dotProduct_single, mul_one] at h
    simpa [Matrix.mulVec, dotProduct, Pi.single_apply] using h
  let P : B905.Disc.DualPair n :=
    { H := H
      A := (2 : ℤ) • H.adjugate
      H_symm := hsym
      H_even := heven
      HA := by rw [Matrix.mul_smul, Matrix.mul_adjugate, hdet, one_smul]
      A_even := fun i => ⟨H.adjugate i i, by simp⟩ }
  have hq : ∀ u, B905.Disc.qA P.A u = 0 := by
    intro u
    unfold B905.Disc.qA
    have h1 : ∀ i j, ((P.A i j : ℤ) : ZMod 2) = 0 := by
      intro i j
      show ((((2 : ℤ) • H.adjugate) i j : ℤ) : ZMod 2) = 0
      rw [Matrix.smul_apply, smul_eq_mul, Int.cast_mul]
      rw [show ((2 : ℤ) : ZMod 2) = 0 from rfl, zero_mul]
    have h2 : ∀ i, ((P.A i i / 2 : ℤ) : ZMod 2) = 0 := by
      intro i
      show (((((2 : ℤ) • H.adjugate) i i) / 2 : ℤ) : ZMod 2) = 0
      rw [Matrix.smul_apply, smul_eq_mul, Int.mul_ediv_cancel_left _ two_ne_zero]
      exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (hadjeven i)
    simp [h1, h2]
  have hg : 0 < B905.F2Quad.gauss (B905.Disc.qA P.A) := by
    unfold B905.F2Quad.gauss
    simp only [hq, B905.F2Quad.sgn_zero, Finset.sum_const, Finset.card_univ, nsmul_eq_mul,
      mul_one]
    exact_mod_cast Fintype.card_pos
  exact ((B905.Milgram.milgram_sign P hpos).2).1 hg

/-! ### Character bases for a unimodular (possibly odd) Gram matrix -/

section Unimod

variable (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ) (G : Matrix (Fin c) (Fin c) ℤ)

lemma cGram_symm' (hsymm : Gᵀ = G) (l : Fin r → ZMod 2) : (cGram S G l)ᵀ = cGram S G l := by
  rw [cGram_eq, Matrix.transpose_mul, Matrix.transpose_mul, transpose_transpose, hsymm,
    Matrix.mul_assoc]

lemma cGram_posDef' (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (l : Fin r → ZMod 2) (y : Fin (cdim S l) → ℤ) (hy : y ≠ 0) :
    0 < y ⬝ᵥ (cGram S G l *ᵥ y) := by
  rw [cGram_quad]
  apply hpos
  intro h
  apply hy
  apply cvec_indep S l
  rw [← cP_mulVec]; exact h

lemma cGram_det_pos' (hsymm : Gᵀ = G) (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (l : Fin r → ZMod 2) : 0 < (cGram S G l).det :=
  int_posDef_det_pos _ (cGram_symm' S G hsymm l) (cGram_posDef' S G hpos l)

lemma cM_injective' (hsymm : Gᵀ = G) (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (g : cIdx S → ℤ) (hg : cM S *ᵥ g = 0) : g = 0 := by
  have hdet : ((cM S)ᵀ * G * cM S).det ≠ 0 := by
    rw [det_cM_gram S G hiso]
    exact (Finset.prod_pos (fun l _ => cGram_det_pos' S G hsymm hpos l)).ne'
  by_contra hne
  apply hdet
  apply Matrix.exists_mulVec_eq_zero_iff.1
  refine ⟨g, hne, ?_⟩
  rw [← Matrix.mulVec_mulVec, hg, Matrix.mulVec_zero]

lemma card_cIdx' (hsymm : Gᵀ = G) (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hiso : ∀ a, (S a)ᵀ * G * S a = G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) : Fintype.card (cIdx S) = c := by
  have hinj : Function.Injective (cM S).mulVecLin := by
    intro g h hgh
    have := cM_injective' S G hsymm hpos hiso (g - h)
    rw [Matrix.mulVec_sub] at this
    exact sub_eq_zero.1 (this (sub_eq_zero.2 hgh))
  apply le_antisymm
  · have := LinearMap.finrank_le_finrank_of_injective hinj
    simpa [Module.finrank_fintype_fun_eq_card] using this
  · let E := LinearEquiv.ofInjective _ hinj
    let f : (Fin c → ℤ) →ₗ[ℤ] LinearMap.range (cM S).mulVecLin :=
      LinearMap.codRestrict _ ((2 ^ r : ℤ) • LinearMap.id) (fun x => by
        rw [← charSum_eq_range S]
        exact two_pow_mem_charSum S hS0 hadd x)
    have hf : Function.Injective (E.symm.toLinearMap ∘ₗ f) := by
      intro x y hxy
      have h1 := E.symm.injective hxy
      have h2 := congrArg Subtype.val h1
      simp only [f, LinearMap.codRestrict_apply, LinearMap.smul_apply, LinearMap.id_apply] at h2
      exact smul_right_injective _ (by positivity : (2 ^ r : ℤ) ≠ 0) h2
    have := LinearMap.finrank_le_finrank_of_injective hf
    simpa [Module.finrank_fintype_fun_eq_card] using this

lemma prod_det_cGram' (hsymm : Gᵀ = G) (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x))
    (hdet1 : G.det = 1) (hiso : ∀ a, (S a)ᵀ * G * S a = G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) :
    ∏ l, (cGram S G l).det = ((Nat.card ((Fin c → ℤ) ⧸ charSum S) : ℕ) : ℤ) ^ 2 := by
  classical
  have hcard := card_cIdx' S G hsymm hpos hiso hS0 hadd
  let e : cIdx S ≃ Fin c := Fintype.equivFinOfCardEq hcard
  have hli : LinearIndependent ℤ (fun p : cIdx S => cvec S p.1 p.2) := by
    rw [Fintype.linearIndependent_iff]
    intro g hg p
    have := cM_injective' S G hsymm hpos hiso g (by rw [cM_mulVec]; exact hg)
    rw [this]; rfl
  have hspan : Submodule.span ℤ (Set.range (fun p : cIdx S => cvec S p.1 p.2)) = charSum S := by
    rw [charSum_eq_range S, Matrix.range_mulVecLin]
    rfl
  let bN : Module.Basis (cIdx S) ℤ (charSum S) :=
    (Module.Basis.span hli).map (LinearEquiv.ofEq _ _ hspan)
  have hbN : ∀ p, (bN p : Fin c → ℤ) = cvec S p.1 p.2 := by
    intro p
    simp [bN, Module.Basis.span_apply]
  let bE : Module.Basis (cIdx S) ℤ (Fin c → ℤ) := (Pi.basisFun ℤ (Fin c)).reindex e.symm
  have hidx := Submodule.natAbs_det_basis_change bE (charSum S) bN
  set Qm : Matrix (cIdx S) (cIdx S) ℤ := (cM S).submatrix e id with hQm
  have hQ : bE.det ((↑) ∘ bN) = Qm.det := by
    rw [Module.Basis.det_apply]
    congr 1
    ext p q
    simp [Module.Basis.toMatrix_apply, bE, hbN, hQm, cM]
  rw [← hidx, hQ, Int.natCast_natAbs, sq_abs, ← det_cM_gram S G hiso]
  have hG : (cM S)ᵀ * G * cM S = Qmᵀ * G.submatrix e e * Qm := by
    rw [hQm, Matrix.transpose_submatrix, Matrix.submatrix_mul_equiv,
      Matrix.submatrix_mul_equiv, Matrix.submatrix_id_id]
  rw [hG, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Matrix.det_submatrix_equiv_self,
    hdet1]
  ring

end Unimod


/-! ### The decomposition theorem -/

/-- **Character decomposition of a half-projector-stable 2-self-dual lattice.** Let
`a ↦ S a` be an isometric action of `F₂^r` on the even unimodular `(ℤ^c, G)`, `8 ∣ c`, and let
`N ⊆ ℤ^c` satisfy `⟨N, N⟩ ⊆ 2ℤ`, `[ℤ^c : N]² = 2^c` (so `N(1/2)` is unimodular) and be stable
under every half-projector `(1 + S_a)/2`. Then there are disjoint sets `E` ("even characters")
and `O` ("odd characters") of characters such that
* `S a` is determined by the values `l · a` for `l ∈ E ∪ O`;
* `8 |E| ≤ c`, and `8 |E| + 8 ≤ c` when `O` is nonempty (even pieces are even unimodular, hence
  of rank divisible by 8 and at least 8);
* every `l ∈ O` has an eigenvector `x ∈ N` (`S a x = χ_l(a) x`) with `⟨x, x⟩ ≢ 0 (mod 4)`. -/
theorem halfProj_odd_decomp (Γ : GramData c) (S : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ)
    (hiso : ∀ a, (S a)ᵀ * Γ.G * S a = Γ.G) (hS0 : S 0 = 1)
    (hadd : ∀ a b, S (a + b) = S a * S b) (h8 : 8 ∣ c) (N : Submodule ℤ (Fin c → ℤ))
    (hN2 : ∀ v ∈ N, ∀ w ∈ N, (2 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ w))
    (hidx : Nat.card ((Fin c → ℤ) ⧸ N) ^ 2 = 2 ^ c)
    (hproj : ∀ a, ∀ v ∈ N, ∃ w ∈ N, v + S a *ᵥ v = (2 : ℤ) • w) :
    ∃ E O : Finset (Fin r → ZMod 2), Disjoint E O ∧
      (∀ a b, (∀ l ∈ E, l ⬝ᵥ a = l ⬝ᵥ b) → (∀ l ∈ O, l ⬝ᵥ a = l ⬝ᵥ b) → S a = S b) ∧
      8 * E.card ≤ c ∧ (O.Nonempty → 8 * E.card + 8 ≤ c) ∧
      ∀ l ∈ O, ∃ x ∈ N, (∀ a, S a *ᵥ x = charSign l a • x) ∧ ¬ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) := by
  classical
  have hcard0 : Nat.card ((Fin c → ℤ) ⧸ N) ≠ 0 := by
    intro h
    rw [h] at hidx
    exact absurd hidx.symm (by positivity)
  obtain ⟨bN⟩ := exists_basis_fin_of_finite_index N hcard0
  let W : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (bN j : Fin c → ℤ) i
  have hWv : ∀ y, W *ᵥ y = ∑ j, y j • (bN j : Fin c → ℤ) := by
    intro y
    funext i
    simp [W, Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]
  have hWmem : ∀ y, W *ᵥ y ∈ N := by
    intro y
    rw [hWv]
    exact Submodule.sum_mem _ (fun j _ => Submodule.smul_mem _ _ (bN j).2)
  have hWrepr : ∀ m (hm : m ∈ N), W *ᵥ (bN.repr ⟨m, hm⟩) = m := by
    intro m hm
    rw [hWv]
    have h2 := congrArg Subtype.val (bN.sum_repr ⟨m, hm⟩)
    rw [Submodule.coe_sum] at h2
    simpa using h2
  have hWinj : Function.Injective W.mulVec := by
    intro y z hyz
    have h : ∑ j, (y - z) j • bN j = 0 := by
      apply Subtype.ext
      rw [Submodule.coe_sum]
      simp only [Submodule.coe_smul, Submodule.coe_zero]
      rw [← hWv, Matrix.mulVec_sub, hyz, sub_self]
    have := Fintype.linearIndependent_iff.1 bN.linearIndependent (y - z) h
    funext j
    exact sub_eq_zero.1 (this j)
  have hdetW : W.det ^ 2 = 2 ^ c := by
    have hidx' := Submodule.natAbs_det_basis_change (Pi.basisFun ℤ (Fin c)) N bN
    have hQ : (Pi.basisFun ℤ (Fin c)).det ((↑) ∘ bN) = W.det := by
      rw [Module.Basis.det_apply]
      exact congrArg Matrix.det (by ext i j; simp [Module.Basis.toMatrix_apply, W])
    rw [hQ] at hidx'
    have h3 : ((W.det.natAbs : ℕ) : ℤ) ^ 2 = ((2 ^ c : ℕ) : ℤ) := by
      rw [hidx', ← Nat.cast_pow, hidx]
    rw [Int.natCast_natAbs, sq_abs] at h3
    rw [h3, Nat.cast_pow, Nat.cast_ofNat]
  have hdet0 : W.det ≠ 0 := by
    intro h
    rw [h] at hdetW
    exact absurd hdetW (by rw [zero_pow two_ne_zero]; exact (by positivity : (0 : ℤ) < 2 ^ c).ne)
  have cancel2 : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, (2 : ℤ) • X = (2 : ℤ) • Y → X = Y :=
    fun X Y h => smul_right_injective _ (two_ne_zero) h
  -- the rescaled Gram matrix
  have hdiv : ∀ i j, (2 : ℤ) ∣ (Wᵀ * Γ.G * W) i j := by
    intro i j
    rw [entry_eq_bilin (Wᵀ * Γ.G * W), bilin_conj]
    exact hN2 _ (hWmem _) _ (hWmem _)
  let GN : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => (Wᵀ * Γ.G * W) i j / 2
  have hGN : (2 : ℤ) • GN = Wᵀ * Γ.G * W := by
    ext i j
    simp only [GN, Matrix.smul_apply, Matrix.of_apply, smul_eq_mul]
    exact Int.mul_ediv_cancel' (hdiv i j)
  have hGNsymm : GNᵀ = GN := by
    apply cancel2
    rw [← Matrix.transpose_smul, hGN, Matrix.transpose_mul, Matrix.transpose_mul,
      Matrix.transpose_transpose, Γ.symm, Matrix.mul_assoc]
  have hGNquad : ∀ x, 2 * (x ⬝ᵥ (GN *ᵥ x)) = (W *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (W *ᵥ x)) := by
    intro x
    rw [← bilin_conj, ← hGN, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
  have hGNpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (GN *ᵥ x) := by
    intro x hx
    have hWx : W *ᵥ x ≠ 0 := by
      intro h
      apply hx
      apply hWinj
      rw [h, Matrix.mulVec_zero]
    have := Γ.posDef _ hWx
    rw [← hGNquad] at this
    omega
  -- the conjugated action
  have hSmem : ∀ a, ∀ v ∈ N, S a *ᵥ v ∈ N := by
    intro a v hv
    obtain ⟨w, hw, hwe⟩ := hproj a v hv
    have : S a *ᵥ v = (2 : ℤ) • w - v := by rw [← hwe]; abel
    rw [this]
    exact N.sub_mem (N.smul_mem _ hw) hv
  let SN : (Fin r → ZMod 2) → Matrix (Fin c) (Fin c) ℤ := fun a =>
    Matrix.of fun i j => bN.repr ⟨S a *ᵥ (bN j : Fin c → ℤ), hSmem a _ (bN j).2⟩ i
  have hWSN : ∀ a, W * SN a = S a * W := by
    intro a
    ext i j
    have h := congrFun (hWrepr _ (hSmem a _ (bN j).2)) i
    exact h
  have hWcancel : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, W * X = W * Y → X = Y := by
    intro X Y h
    ext i j
    have : W *ᵥ (fun k => X k j) = W *ᵥ (fun k => Y k j) := by
      funext i'
      exact congrFun (congrFun h i') j
    exact congrFun (hWinj this) i
  have hWcancelR : ∀ X Y : Matrix (Fin c) (Fin c) ℤ, X * W = Y * W → X = Y := by
    intro X Y h
    have h2 : X * W * W.adjugate = Y * W * W.adjugate := by rw [h]
    rw [Matrix.mul_assoc, Matrix.mul_assoc, Matrix.mul_adjugate, Matrix.mul_smul,
      Matrix.mul_smul, Matrix.mul_one, Matrix.mul_one] at h2
    exact smul_right_injective _ hdet0 h2
  have hSN0 : SN 0 = 1 := hWcancel _ _ (by rw [hWSN, hS0, Matrix.one_mul, Matrix.mul_one])
  have hSNadd : ∀ a b, SN (a + b) = SN a * SN b := by
    intro a b
    apply hWcancel
    rw [hWSN, hadd, Matrix.mul_assoc, ← hWSN, ← Matrix.mul_assoc, ← hWSN, Matrix.mul_assoc]
  have hSNiso : ∀ a, (SN a)ᵀ * GN * SN a = GN := by
    intro a
    apply cancel2
    calc (2 : ℤ) • ((SN a)ᵀ * GN * SN a) = (SN a)ᵀ * ((2 : ℤ) • GN) * SN a := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (W * SN a)ᵀ * Γ.G * (W * SN a) := by
          rw [hGN, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (S a * W)ᵀ * Γ.G * (S a * W) := by rw [hWSN]
      _ = Wᵀ * ((S a)ᵀ * Γ.G * S a) * W := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = (2 : ℤ) • GN := by rw [hiso, hGN]
  have hiff : ∀ a b, SN a = SN b ↔ S a = S b := by
    intro a b
    constructor
    · intro h
      apply hWcancelR
      rw [← hWSN, ← hWSN, h]
    · intro h
      apply hWcancel
      rw [hWSN, hWSN, h]
  have hrange : Nat.card (Set.range S) = Nat.card (Set.range SN) := by
    let f : Set.range S → Set.range SN := fun X => ⟨SN (Classical.choose X.2), _, rfl⟩
    refine Nat.card_congr (Equiv.ofBijective f ⟨?_, ?_⟩)
    · intro X Y hXY
      have h := congrArg Subtype.val hXY
      simp only [f] at h
      rw [hiff, Classical.choose_spec X.2, Classical.choose_spec Y.2] at h
      exact Subtype.ext h
    · rintro ⟨_, a, rfl⟩
      refine ⟨⟨S a, a, rfl⟩, Subtype.ext ?_⟩
      simp only [f]
      rw [hiff]
      exact Classical.choose_spec (⟨a, rfl⟩ : ∃ b, S b = S a)
  have htop : charSum SN = ⊤ := by
    rw [eq_top_iff]
    intro y _
    apply mem_charSum_of_proj SN hSN0 hSNadd (0 : Fin r → ZMod 2)
    intro l _
    obtain ⟨m, hm, hme⟩ := charProj_mem_smul_of_halfProj S hS0 hadd N hproj l (W *ᵥ y)
      (hWmem y)
    refine ⟨bN.repr ⟨m, hm⟩, hWinj ?_⟩
    rw [Matrix.mulVec_smul, hWrepr, ← hme]
    unfold charProj
    rw [Matrix.mulVec_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.mulVec_smul, Matrix.mulVec_mulVec, hWSN, ← Matrix.mulVec_mulVec]
  have hGNdet1 : GN.det = 1 := by
    have h1 := congrArg Matrix.det hGN
    rw [Matrix.det_smul, Matrix.det_mul, Matrix.det_mul, Matrix.det_transpose, Γ.det_one,
      Fintype.card_fin, mul_one, ← sq, hdetW] at h1
    have h2 : (2 : ℤ) ^ c ≠ 0 := by positivity
    exact mul_left_cancel₀ h2 (h1.trans (mul_one _).symm)
  -- every character piece is unimodular
  have hdets : ∀ l, (cGram SN GN l).det = 1 := by
    have hprod := prod_det_cGram' SN GN hGNsymm hGNpos hGNdet1 hSNiso hSN0 hSNadd
    rw [htop] at hprod
    have h1 : Nat.card ((Fin c → ℤ) ⧸ (⊤ : Submodule ℤ (Fin c → ℤ))) = 1 := Nat.card_unique
    rw [h1] at hprod
    norm_num at hprod
    have hpos := fun l => cGram_det_pos' SN GN hGNsymm hGNpos l
    intro l
    rw [← Finset.mul_prod_erase Finset.univ _ (Finset.mem_univ l)] at hprod
    have hrest : (1 : ℤ) ≤ ∏ m ∈ Finset.univ.erase l, (cGram SN GN m).det :=
      Finset.prod_induction _ (fun x : ℤ => 1 ≤ x) (fun a b ha hb => by nlinarith) le_rfl
        (fun m _ => by have := hpos m; omega)
    have hl := hpos l
    nlinarith
  -- even and odd characters
  let Ev : (Fin r → ZMod 2) → Prop := fun l => ∀ j, 2 ∣ cGram SN GN l j j
  set E := Finset.univ.filter (fun l => cdim SN l ≠ 0 ∧ Ev l) with hEdef
  set O := Finset.univ.filter (fun l => cdim SN l ≠ 0 ∧ ¬ Ev l) with hOdef
  have hsum : ∑ l, cdim SN l = c := by
    have := card_cIdx' SN GN hGNsymm hGNpos hSNiso hSN0 hSNadd
    rw [Fintype.card_sigma] at this
    simpa using this
  have hEr : ∀ l ∈ E, 8 ≤ cdim SN l ∧ 8 ∣ cdim SN l := by
    intro l hl
    simp only [hEdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl
    exact ⟨even_unimodular_rank_ge_eight (cGram SN GN l) (cGram_symm' SN GN hGNsymm l)
      (cGram_posDef' SN GN hGNpos l) hl.2 (hdets l) (Nat.pos_of_ne_zero hl.1),
      eight_dvd_rank_of_even_unimodular (cGram SN GN l) (cGram_symm' SN GN hGNsymm l)
      (cGram_posDef' SN GN hGNpos l) hl.2 (hdets l)⟩
  have hE8 : 8 * E.card ≤ ∑ l ∈ E, cdim SN l := by
    rw [mul_comm, ← smul_eq_mul, ← Finset.sum_const]
    exact Finset.sum_le_sum (fun l hl => (hEr l hl).1)
  have hEle : ∑ l ∈ E, cdim SN l ≤ c :=
    le_trans (Finset.sum_le_sum_of_subset (Finset.subset_univ _)) hsum.le
  have hEdvd : 8 ∣ ∑ l ∈ E, cdim SN l := Finset.dvd_sum (fun l hl => (hEr l hl).2)
  refine ⟨E, O, ?_, ?_, le_trans hE8 hEle, ?_, ?_⟩
  · rw [Finset.disjoint_left]
    intro l h1 h2
    simp only [hEdef, hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at h1 h2
    exact h2.2 h1.2
  · intro a b hE hO
    have hab : SN (a + b) = 1 := by
      apply S_eq_one_of_support SN hSN0 hSNadd
      intro l hl
      have hd : cdim SN l ≠ 0 := fun h => hl ((charLattice_eq_bot_iff SN l).2 h)
      have hlab : l ⬝ᵥ a = l ⬝ᵥ b := by
        by_cases hev : Ev l
        · exact hE l (by simp [hEdef, hd, hev])
        · exact hO l (by simp [hOdef, hd, hev])
      rw [dotProduct_add, hlab]
      exact CharTwo.add_self_eq_zero _
    have hS1 : S (a + b) = 1 := by
      apply hWcancelR
      rw [← hWSN, hab, Matrix.mul_one, Matrix.one_mul]
    have hbb : b + b = 0 := by funext i; exact CharTwo.add_self_eq_zero (b i)
    have h2 : S b * S b = 1 := by rw [← hadd, hbb, hS0]
    calc S a = S a * (S b * S b) := by rw [h2, Matrix.mul_one]
      _ = S (a + b) * S b := by rw [hadd, Matrix.mul_assoc]
      _ = S b := by rw [hS1, Matrix.one_mul]
  · rintro ⟨l0, hl0⟩
    have hl0' := hl0
    simp only [hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl0'
    have hl0E : l0 ∉ E := by
      intro h
      simp only [hEdef, Finset.mem_filter, Finset.mem_univ, true_and] at h
      exact hl0'.2 h.2
    have h1 : cdim SN l0 + ∑ l ∈ E, cdim SN l ≤ c := by
      refine le_trans ?_ hsum.le
      rw [← Finset.add_sum_erase Finset.univ _ (Finset.mem_univ l0)]
      refine Nat.add_le_add_left (Finset.sum_le_sum_of_subset (fun l hl => ?_)) _
      rw [Finset.mem_erase]
      exact ⟨fun h => hl0E (h ▸ hl), Finset.mem_univ _⟩
    have h2 := Nat.pos_of_ne_zero hl0'.1
    obtain ⟨u, hu⟩ := hEdvd
    obtain ⟨v, hv⟩ := h8
    omega
  · intro l hl
    simp only [hOdef, Finset.mem_filter, Finset.mem_univ, true_and] at hl
    obtain ⟨j, hj⟩ : ∃ j, ¬ 2 ∣ cGram SN GN l j j := by
      by_contra h; push_neg at h; exact hl.2 h
    refine ⟨W *ᵥ cvec SN l j, hWmem _, fun a => ?_, ?_⟩
    · rw [Matrix.mulVec_mulVec, ← hWSN, ← Matrix.mulVec_mulVec, cvec_mem SN l j a,
        Matrix.mulVec_smul]
    · rw [← hGNquad]
      intro h4
      apply hj
      obtain ⟨q, hq⟩ := h4
      exact ⟨q, by simp only [cGram, Matrix.of_apply]; linarith⟩

end R64
end B905.LatticeL
