import B905L_Milgram
import B905L_R10_Blocks

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 10 (part 1): `D* = ½M`, and K12's Milgram step `(Mod8)` proved

* `mem_dual_Dlat_iff`: the dual of `D` is `½M` (K11), with no type-zero hypothesis.
* `four_dvd_rank_of_projHyp`: a generic form of K12's Milgram step. If `e` is a rational
  `G`-orthogonal projector and `N ⊇ 2ℤ^c` is such that `eN` is even and every `y ∈ eℚ^c`
  pairing integrally with `N` has `2y ∈ eN` and `y² ∈ ℤ`, then `4 ∣ rank e`. The proof builds
  a basis of `eN`, its Gram matrix `H` and `A = 2H⁻¹`, and applies Milgram's formula
  (`B905.Milgram.four_dvd_rank_of_posDef`).
* `four_dvd_rank_eChar`, `charRankMod8_of_even`: for the character projectors `e_χ` and the
  lattice `D`, these hypotheses follow from `D* = ½M`, `M ⊆ D` and `4 ∣ v²` on `M`. Hence
  `CharRankMod8` holds whenever every nonzero element has type zero and `AllCharProjEven`
  holds; the hypothesis `(Mod8)` of the Round 9 route is now a theorem.
-/

open Matrix

namespace B905.LatticeL
namespace R10

open K11 R8

section Dual
variable {c r : ℕ}

lemma dotB_nondegenerate :
    (dotB : LinearMap.BilinForm (ZMod 2) (Fin c → ZMod 2)).Nondegenerate := by
  refine (LinearMap.IsRefl.nondegenerate_iff_separatingLeft dotB_isRefl).2 ?_
  intro m hm
  funext i
  have := hm (Pi.single i 1)
  rw [dotB_apply] at this
  rw [Finset.sum_eq_single i] at this
  · simpa using this
  · intro j _ hj; simp [hj]
  · intro h; exact absurd (Finset.mem_univ i) h

/-- Lift of a mod-2 vector to `{0,1}`-valued integer vector. -/
def liftZ (n : Fin c → ZMod 2) : Fin c → ℤ := fun i => ((n i).val : ℤ)

lemma cast_dot_liftZ (n : Fin c → ZMod 2) (u : Fin c → ℤ) :
    ((liftZ n ⬝ᵥ u : ℤ) : ZMod 2) = dotB n (fun i => ((u i : ℤ) : ZMod 2)) := by
  rw [dotB_apply]
  simp only [dotProduct, Int.cast_sum, Int.cast_mul, liftZ]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  congr 1
  simp

/-- **`D* = ½ M`** (K11). A rational vector `y` pairs integrally with the lattice `D` if and only
if `2y` is an integer vector in `M = {v : G v mod 2 ∈ τ(K)}`. No type-zero hypothesis is
needed. -/
theorem mem_dual_Dlat_iff (Γ : GramData c) (L : LiftedAction Γ.G r) (y : Fin c → ℚ) :
    (∀ x ∈ Dlat Γ L, ∃ z : ℤ, qbil Γ.G (qv x) y = z) ↔ ∃ v, InM Γ L v ∧ (2 : ℚ) • y = qv v := by
  constructor
  · intro hy
    -- `2y` is integral
    have h2e : ∀ i, (2 : ℤ) • (Pi.single i 1 : Fin c → ℤ) ∈ Dlat Γ L := by
      intro i v _
      rw [smul_dotProduct, smul_eq_mul]
      exact dvd_mul_right 2 _
    choose z hz using fun i => hy _ (h2e i)
    have hGy : qm Γ.G *ᵥ ((2 : ℚ) • y) = qv z := by
      funext i
      show (qm Γ.G *ᵥ ((2 : ℚ) • y)) i = ((z i : ℤ) : ℚ)
      rw [← hz i]
      unfold qbil
      rw [qv_smul, smul_dotProduct, Matrix.mulVec_smul, Pi.smul_apply]
      congr 1
      simp [qv, dotProduct, Pi.single_apply]
    set w := Γ.G.adjugate *ᵥ z with hw
    have hAG : qm Γ.G.adjugate * qm Γ.G = 1 := by
      rw [← qm_mul, Matrix.adjugate_mul, Γ.det_one, one_smul]
      simp
    have hwy : qv w = (2 : ℚ) • y := by
      rw [hw, qv_mulVec, ← hGy, Matrix.mulVec_mulVec, hAG, Matrix.one_mulVec]
    refine ⟨w, ?_, hwy.symm⟩
    -- pairing of `D` with `w` is even
    have heven : ∀ x ∈ Dlat Γ L, (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ w) := by
      intro x hx
      obtain ⟨k, hk⟩ := hy x hx
      refine ⟨k, ?_⟩
      have : ((x ⬝ᵥ (Γ.G *ᵥ w) : ℤ) : ℚ) = ((2 * k : ℤ) : ℚ) := by
        rw [← qbil_int, hwy]
        unfold qbil at hk ⊢
        rw [Matrix.mulVec_smul, dotProduct_smul, hk, smul_eq_mul]
        push_cast; ring
      exact_mod_cast this
    -- double orthogonal
    have hT := LinearMap.BilinForm.orthogonal_orthogonal dotB_nondegenerate dotB_isRefl
      (toralSub L)
    show rho2 Γ.G w ∈ toralSub L
    rw [← hT]
    intro n hn
    show dotB n (rho2 Γ.G w) = 0
    have hxD : liftZ n ∈ Dlat Γ L := by
      intro v hv
      apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
      rw [cast_dot_liftZ]
      have := hn _ hv
      change dotB _ n = 0 at this
      exact dotB_isRefl _ _ this
    have := (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).2 (heven _ hxD)
    rw [cast_dot_liftZ] at this
    exact this
  · rintro ⟨v, hv, hyv⟩ x hx
    obtain ⟨k, hk⟩ := hx v hv
    refine ⟨k, ?_⟩
    have hy : y = (1 / 2 : ℚ) • qv v := by rw [← hyv, smul_smul]; norm_num
    rw [hy]
    unfold qbil
    rw [Matrix.mulVec_smul, dotProduct_smul]
    have := qbil_int Γ.G x v
    unfold qbil at this
    rw [this, hk, smul_eq_mul]
    push_cast; ring

end Dual

section Generic
variable {c : ℕ}

/-- Hypotheses for the generic "projected 2-elementary lattice" argument: `e` is a rational
`G`-orthogonal projector, `N ⊆ ℤ^c` contains `2ℤ^c`, `q e` is integral on `ℤ^c` (through `f`),
the projection `eN` is even, and every `y ∈ eℚ^c` pairing integrally with `N` has `2y ∈ eN`
and `y² ∈ ℤ`. -/
structure ProjHyp (G : Matrix (Fin c) (Fin c) ℤ) (e : Matrix (Fin c) (Fin c) ℚ)
    (N : Submodule ℤ (Fin c → ℤ)) (f : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ)) (q : ℕ) : Prop where
  symm : Gᵀ = G
  posDef : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)
  idem : e * e = e
  selfAdj : eᵀ * qm G = qm G * e
  q_pos : 0 < q
  hf : ∀ x, e *ᵥ qv x = ((q : ℚ))⁻¹ • qv (f x)
  full : ∀ x : Fin c → ℤ, (2 : ℤ) • x ∈ N
  even : ∀ x ∈ N, ∃ m : ℤ, qbil G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m
  dual : ∀ y : Fin c → ℚ, e *ᵥ y = y → (∀ x ∈ N, ∃ z : ℤ, qbil G y (qv x) = z) →
    (∃ x ∈ N, (2 : ℚ) • y = e *ᵥ qv x) ∧ ∃ z : ℤ, qbil G y y = z

variable {G : Matrix (Fin c) (Fin c) ℤ} {e : Matrix (Fin c) (Fin c) ℚ}
  {N : Submodule ℤ (Fin c → ℤ)} {f : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ)} {q : ℕ}

lemma exists_nat_smul_eq_qv (u : Fin c → ℚ) : ∃ (n : ℕ) (z : Fin c → ℤ), 0 < n ∧
    (n : ℚ) • u = qv z := by
  refine ⟨∏ i, (u i).den, fun i => (((∏ j, (u j).den) / (u i).den : ℕ) : ℤ) * (u i).num,
    Finset.prod_pos (fun i _ => (u i).den_pos), ?_⟩
  funext i
  have hd : (u i).den ∣ ∏ j, (u j).den := Finset.dvd_prod_of_mem _ (Finset.mem_univ i)
  have hk : ((∏ j, (u j).den : ℕ) : ℚ) =
      (((∏ j, (u j).den) / (u i).den : ℕ) : ℚ) * ((u i).den : ℚ) := by
    rw [← Nat.cast_mul, Nat.div_mul_cancel hd]
  show ((∏ j, (u j).den : ℕ) : ℚ) * u i =
    (((((∏ j, (u j).den) / (u i).den : ℕ) : ℤ) * (u i).num : ℤ) : ℚ)
  rw [hk, mul_assoc, mul_comm ((u i).den : ℚ), Rat.mul_den_eq_num, Int.cast_mul,
    Int.cast_natCast]

lemma qbil_mulVec_mulVec (G : Matrix (Fin c) (Fin c) ℤ) {m : ℕ} (B : Matrix (Fin c) (Fin m) ℚ)
    (v w : Fin m → ℚ) : qbil G (B *ᵥ v) (B *ᵥ w) = v ⬝ᵥ ((Bᵀ * qm G * B) *ᵥ w) := by
  unfold qbil
  rw [Matrix.dotProduct_mulVec, Matrix.vecMul_mulVec, ← Matrix.mulVec_mulVec,
    ← Matrix.dotProduct_mulVec, Matrix.mulVec_mulVec]


lemma qbil_mulVec_mulVec' (G : Matrix (Fin c) (Fin c) ℤ) {m m' : ℕ} (A : Matrix (Fin c) (Fin m) ℚ)
    (B : Matrix (Fin c) (Fin m') ℚ) (v : Fin m → ℚ) (w : Fin m' → ℚ) :
    qbil G (A *ᵥ v) (B *ᵥ w) = v ⬝ᵥ ((Aᵀ * qm G * B) *ᵥ w) := by
  unfold qbil
  rw [Matrix.dotProduct_mulVec, Matrix.vecMul_mulVec, ← Matrix.mulVec_mulVec,
    ← Matrix.dotProduct_mulVec, Matrix.mulVec_mulVec]

lemma qbil_proj_swap (hP : ProjHyp G e N f q) (y u : Fin c → ℚ) :
    qbil G (e *ᵥ y) u = qbil G y (e *ᵥ u) := by
  unfold qbil
  calc (e *ᵥ y) ⬝ᵥ (qm G *ᵥ u) = (y ᵥ* eᵀ) ⬝ᵥ (qm G *ᵥ u) := by rw [Matrix.vecMul_transpose]
    _ = y ⬝ᵥ (eᵀ *ᵥ (qm G *ᵥ u)) := (Matrix.dotProduct_mulVec _ _ _).symm
    _ = y ⬝ᵥ (qm G *ᵥ (e *ᵥ u)) := by
      rw [Matrix.mulVec_mulVec, hP.selfAdj, ← Matrix.mulVec_mulVec]

section Basis
variable (N f)

/-- A `ℤ`-basis of `q · eN = f(N) ⊆ ℤ^c`. -/
noncomputable def pBasis : Σ n, Module.Basis (Fin n) ℤ (N.map f) :=
  Submodule.basisOfPid (Pi.basisFun ℤ (Fin c)) (N.map f)

/-- The rank of `eN`. -/
noncomputable def pm : ℕ := (pBasis N f).1

/-- The integral basis vectors of `f(N)`. -/
noncomputable def pvec (i : Fin (pm N f)) : Fin c → ℤ := ((pBasis N f).2 i : Fin c → ℤ)

variable (q) in
/-- The basis of `eN`, as the columns of a rational matrix. -/
noncomputable def Bq : Matrix (Fin c) (Fin (pm N f)) ℚ :=
  Matrix.of fun k i => ((q : ℚ))⁻¹ * (pvec N f i k : ℚ)

end Basis

lemma pvec_mem (i : Fin (pm N f)) : pvec N f i ∈ N.map f := ((pBasis N f).2 i).2

lemma Bq_mulVec_single (i : Fin (pm N f)) :
    Bq N f q *ᵥ Pi.single i 1 = ((q : ℚ))⁻¹ • qv (pvec N f i) := by
  funext k
  simp [Bq, Matrix.mulVec, dotProduct, Pi.single_apply, qv]

lemma Bq_col (hP : ProjHyp G e N f q) (i : Fin (pm N f)) :
    ∃ x ∈ N, Bq N f q *ᵥ Pi.single i 1 = e *ᵥ qv x := by
  obtain ⟨x, hx, hfx⟩ := Submodule.mem_map.1 (pvec_mem (N := N) (f := f) i)
  exact ⟨x, hx, by rw [Bq_mulVec_single, hP.hf, hfx]⟩

/-- Coordinates of `f x` in the basis. -/
noncomputable def coordZ {x : Fin c → ℤ} (hx : x ∈ N) : Fin (pm N f) → ℤ :=
  fun i => (pBasis N f).2.repr ⟨f x, Submodule.mem_map_of_mem hx⟩ i

lemma f_eq_sum {x : Fin c → ℤ} (hx : x ∈ N) :
    f x = ∑ i, coordZ (N := N) (f := f) hx i • pvec N f i := by
  have h := (pBasis N f).2.sum_repr ⟨f x, Submodule.mem_map_of_mem hx⟩
  have h' := congrArg Subtype.val h
  rw [Submodule.coe_sum] at h'
  simp only [Submodule.coe_smul] at h'
  exact h'.symm

lemma proj_eq_Bq (hP : ProjHyp G e N f q) {x : Fin c → ℤ} (hx : x ∈ N) :
    e *ᵥ qv x = Bq N f q *ᵥ (fun i => ((coordZ (N := N) (f := f) hx i : ℤ) : ℚ)) := by
  rw [hP.hf, f_eq_sum hx]
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, qv, Finset.sum_apply, Matrix.mulVec, dotProduct, Bq,
    Matrix.of_apply, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring


lemma e_mul_Bq (hP : ProjHyp G e N f q) : e * Bq N f q = Bq N f q := by
  ext k i
  obtain ⟨x, _, hx⟩ := Bq_col hP i
  have h1 : (e * Bq N f q) *ᵥ Pi.single i 1 = Bq N f q *ᵥ Pi.single i 1 := by
    rw [← Matrix.mulVec_mulVec, hx, Matrix.mulVec_mulVec, hP.idem]
  have := congrFun h1 k
  simpa [Matrix.mulVec, dotProduct, Pi.single_apply] using this

/-- The rational Gram matrix of the basis of `eN`. -/
noncomputable def Hq (G : Matrix (Fin c) (Fin c) ℤ) (N : Submodule ℤ (Fin c → ℤ))
    (f : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ)) (q : ℕ) : Matrix (Fin (pm N f)) (Fin (pm N f)) ℚ :=
  (Bq N f q)ᵀ * qm G * Bq N f q

lemma Hq_apply (i j : Fin (pm N f)) :
    Hq G N f q i j = qbil G (Bq N f q *ᵥ Pi.single i 1) (Bq N f q *ᵥ Pi.single j 1) := by
  rw [qbil_mulVec_mulVec']
  simp [Hq, Matrix.mulVec, dotProduct, Pi.single_apply]

lemma Hq_int (hP : ProjHyp G e N f q) (i j : Fin (pm N f)) : ∃ z : ℤ, Hq G N f q i j = z := by
  obtain ⟨x, hx, hxe⟩ := Bq_col hP i
  obtain ⟨y, hy, hye⟩ := Bq_col hP j
  obtain ⟨m1, h1⟩ := hP.even x hx
  obtain ⟨m2, h2⟩ := hP.even y hy
  obtain ⟨m3, h3⟩ := hP.even (x + y) (N.add_mem hx hy)
  refine ⟨m3 - m1 - m2, ?_⟩
  rw [Hq_apply, hxe, hye]
  have hadd := R9.qbil_add_add G (e *ᵥ qv x) (e *ᵥ qv y)
  rw [qbil_symm G hP.symm (e *ᵥ qv y) (e *ᵥ qv x), ← Matrix.mulVec_add, ← qv_add, h1, h2,
    h3] at hadd
  push_cast
  linarith

/-- The integral Gram matrix `H` of `eN`. -/
noncomputable def Hz (hP : ProjHyp G e N f q) : Matrix (Fin (pm N f)) (Fin (pm N f)) ℤ :=
  Matrix.of fun i j => (Hq_int hP i j).choose

lemma qm_Hz (hP : ProjHyp G e N f q) : qm (Hz hP) = Hq G N f q := by
  ext i j
  simp only [Hz, Matrix.map_apply, Matrix.of_apply]
  exact (Hq_int hP i j).choose_spec.symm

lemma Bq_mulVec_qv (w : Fin (pm N f) → ℤ) :
    Bq N f q *ᵥ qv w = ((q : ℚ))⁻¹ • qv (∑ i, w i • pvec N f i) := by
  funext k
  simp only [Bq, Matrix.mulVec, dotProduct, Matrix.of_apply, qv, Pi.smul_apply, smul_eq_mul,
    Finset.sum_apply, Int.cast_sum, Int.cast_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  ring

lemma sum_pvec_ne_zero {w : Fin (pm N f) → ℤ} (hw : w ≠ 0) : ∑ i, w i • pvec N f i ≠ 0 := by
  intro h
  apply hw
  have hli := (pBasis N f).2.linearIndependent
  have h' : ∑ i, w i • (pBasis N f).2 i = 0 := by
    apply Subtype.ext
    rw [Submodule.coe_sum]
    simp only [Submodule.coe_smul, Submodule.coe_zero]
    exact h
  funext i
  exact Fintype.linearIndependent_iff.1 hli w h' i

lemma Hz_posDef (hP : ProjHyp G e N f q) (w : Fin (pm N f) → ℤ) (hw : w ≠ 0) :
    0 < w ⬝ᵥ (Hz hP *ᵥ w) := by
  have hz := hP.posDef _ (sum_pvec_ne_zero hw)
  have key : ((w ⬝ᵥ (Hz hP *ᵥ w) : ℤ) : ℚ) = ((q : ℚ))⁻¹ ^ 2 *
      (((∑ i, w i • pvec N f i) ⬝ᵥ (G *ᵥ ∑ i, w i • pvec N f i) : ℤ) : ℚ) := by
    rw [qv_dot, qv_mulVec, qm_Hz, Hq, ← qbil_mulVec_mulVec, Bq_mulVec_qv, ← qbil_int]
    unfold qbil
    rw [Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul, smul_smul, smul_eq_mul]
    ring
  have hq : (0 : ℚ) < ((q : ℚ))⁻¹ ^ 2 := by
    have : (0 : ℚ) < q := by exact_mod_cast hP.q_pos
    positivity
  have : (0 : ℚ) < ((w ⬝ᵥ (Hz hP *ᵥ w) : ℤ) : ℚ) := by
    rw [key]; exact mul_pos hq (by exact_mod_cast hz)
  exact_mod_cast this

lemma Hz_det_ne_zero (hP : ProjHyp G e N f q) : (Hz hP).det ≠ 0 := by
  intro h
  obtain ⟨v, hv, hHv⟩ := Matrix.exists_mulVec_eq_zero_iff.2 h
  have := Hz_posDef hP v hv
  rw [hHv, dotProduct_zero] at this
  exact lt_irrefl _ this

lemma Hq_isUnit_det (hP : ProjHyp G e N f q) : IsUnit (Hq G N f q).det := by
  rw [← qm_Hz hP, qm_det]
  exact isUnit_iff_ne_zero.2 (by exact_mod_cast Hz_det_ne_zero hP)


lemma qm_G_transpose (hP : ProjHyp G e N f q) : (qm G)ᵀ = qm G := by
  rw [← qm_transpose, hP.symm]

lemma Hq_transpose (hP : ProjHyp G e N f q) : (Hq G N f q)ᵀ = Hq G N f q := by
  unfold Hq
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, qm_G_transpose hP,
    Matrix.mul_assoc]

lemma Hz_symm (hP : ProjHyp G e N f q) : (Hz hP)ᵀ = Hz hP := by
  ext i j
  have := congrFun (congrFun (Hq_transpose hP) i) j
  rw [← qm_Hz hP] at this
  simp only [Matrix.transpose_apply, Matrix.map_apply] at this ⊢
  exact_mod_cast this

lemma Hz_even (hP : ProjHyp G e N f q) (i : Fin (pm N f)) : 2 ∣ Hz hP i i := by
  obtain ⟨x, hx, hxe⟩ := Bq_col hP i
  obtain ⟨m1, h1⟩ := hP.even x hx
  refine ⟨m1, ?_⟩
  have h := congrFun (congrFun (qm_Hz hP) i) i
  rw [Hq_apply, hxe, h1] at h
  simp only [Matrix.map_apply] at h
  exact_mod_cast h

/-- The dual basis, as the columns of `Y = B H⁻¹`. -/
noncomputable def Yq (G : Matrix (Fin c) (Fin c) ℤ) (N : Submodule ℤ (Fin c → ℤ))
    (f : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ)) (q : ℕ) : Matrix (Fin c) (Fin (pm N f)) ℚ :=
  Bq N f q * (Hq G N f q)⁻¹

lemma BqT_G_Yq (hP : ProjHyp G e N f q) : (Bq N f q)ᵀ * qm G * Yq G N f q = 1 := by
  unfold Yq
  rw [← Matrix.mul_assoc]
  exact Matrix.mul_nonsing_inv _ (Hq_isUnit_det hP)

lemma YqT_G_Bq (hP : ProjHyp G e N f q) : (Yq G N f q)ᵀ * qm G * Bq N f q = 1 := by
  have h := congrArg Matrix.transpose (BqT_G_Yq hP)
  rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, qm_G_transpose hP,
    Matrix.transpose_one, ← Matrix.mul_assoc] at h
  exact h

lemma e_mul_Yq (hP : ProjHyp G e N f q) : e * Yq G N f q = Yq G N f q := by
  unfold Yq; rw [← Matrix.mul_assoc, e_mul_Bq hP]

lemma ycol_pair (hP : ProjHyp G e N f q) (j : Fin (pm N f)) {x : Fin c → ℤ} (hx : x ∈ N) :
    qbil G (Yq G N f q *ᵥ Pi.single j 1) (qv x) = (coordZ (N := N) (f := f) hx j : ℚ) := by
  have he : e *ᵥ (Yq G N f q *ᵥ Pi.single j 1) = Yq G N f q *ᵥ Pi.single j 1 := by
    rw [Matrix.mulVec_mulVec, e_mul_Yq hP]
  rw [← he, qbil_proj_swap hP, proj_eq_Bq hP hx, qbil_mulVec_mulVec', YqT_G_Bq hP,
    Matrix.one_mulVec, single_one_dotProduct]

lemma dual_col (hP : ProjHyp G e N f q) (j : Fin (pm N f)) :
    (∃ x ∈ N, (2 : ℚ) • (Yq G N f q *ᵥ Pi.single j 1) = e *ᵥ qv x) ∧
      ∃ z : ℤ, qbil G (Yq G N f q *ᵥ Pi.single j 1) (Yq G N f q *ᵥ Pi.single j 1) = z := by
  apply hP.dual
  · rw [Matrix.mulVec_mulVec, e_mul_Yq hP]
  · intro x hx
    exact ⟨_, ycol_pair hP j hx⟩

/-- The integral matrix `A = 2 H⁻¹`. -/
noncomputable def Az (hP : ProjHyp G e N f q) : Matrix (Fin (pm N f)) (Fin (pm N f)) ℤ :=
  Matrix.of fun k j => coordZ (N := N) (f := f) ((dual_col hP j).1.choose_spec.1) k

lemma two_Yq (hP : ProjHyp G e N f q) : (2 : ℚ) • Yq G N f q = Bq N f q * qm (Az hP) := by
  ext k j
  have h := (dual_col hP j).1.choose_spec.2
  rw [proj_eq_Bq hP (dual_col hP j).1.choose_spec.1] at h
  have := congrFun h k
  simp only [Pi.smul_apply, smul_eq_mul, Matrix.mulVec, dotProduct, Pi.single_apply,
    mul_ite, mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true] at this
  simp only [Matrix.smul_apply, smul_eq_mul, Matrix.mul_apply, Matrix.map_apply, Az,
    Matrix.of_apply]
  rw [this]

lemma Hq_mul_qmAz (hP : ProjHyp G e N f q) : Hq G N f q * qm (Az hP) = (2 : ℚ) • 1 := by
  rw [Hq, Matrix.mul_assoc, ← two_Yq hP, Matrix.mul_smul, BqT_G_Yq hP]

lemma Hz_mul_Az (hP : ProjHyp G e N f q) : Hz hP * Az hP = (2 : ℤ) • 1 := by
  have h : qm (Hz hP * Az hP) = (2 : ℚ) • 1 := by rw [qm_mul, qm_Hz, Hq_mul_qmAz hP]
  ext i j
  have := congrFun (congrFun h i) j
  simp only [Matrix.map_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul] at this ⊢
  split_ifs at this ⊢ <;> exact_mod_cast this

lemma Az_even (hP : ProjHyp G e N f q) (j : Fin (pm N f)) : 2 ∣ Az hP j j := by
  obtain ⟨z, hz⟩ := (dual_col hP j).2
  refine ⟨z, ?_⟩
  -- `(qm A)ᵀ H (qm A) = 2 (qm A)ᵀ` and `= (2Y)ᵀ G (2Y)`
  have h1 : (qm (Az hP))ᵀ * Hq G N f q * qm (Az hP) = (2 : ℚ) • (qm (Az hP))ᵀ := by
    rw [Matrix.mul_assoc, Hq_mul_qmAz hP, Matrix.mul_smul, Matrix.mul_one]
  have h2 : (qm (Az hP))ᵀ * Hq G N f q * qm (Az hP) =
      (4 : ℚ) • ((Yq G N f q)ᵀ * qm G * Yq G N f q) := by
    have e2 : (qm (Az hP))ᵀ * Hq G N f q * qm (Az hP) =
        (Bq N f q * qm (Az hP))ᵀ * qm G * (Bq N f q * qm (Az hP)) := by
      unfold Hq; rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
    rw [e2, ← two_Yq hP]
    simp only [Matrix.transpose_smul, Matrix.smul_mul, Matrix.mul_smul, smul_smul]
    norm_num
  have hjj := congrFun (congrFun (h1.symm.trans h2) j) j
  have hY : ((Yq G N f q)ᵀ * qm G * Yq G N f q) j j =
      qbil G (Yq G N f q *ᵥ Pi.single j 1) (Yq G N f q *ᵥ Pi.single j 1) := by
    rw [qbil_mulVec_mulVec']
    simp [Matrix.mulVec, dotProduct, Pi.single_apply]
  simp only [Matrix.smul_apply, Matrix.transpose_apply, Matrix.map_apply, smul_eq_mul] at hjj
  rw [hY, hz] at hjj
  have : ((Az hP j j : ℤ) : ℚ) = ((2 * z : ℤ) : ℚ) := by push_cast; linarith
  exact_mod_cast this

lemma Bq_injective (hP : ProjHyp G e N f q) : Function.Injective (Bq N f q).mulVecLin := by
  intro v w hvw
  have h : Bq N f q *ᵥ v = Bq N f q *ᵥ w := hvw
  have hH : Hq G N f q *ᵥ v = Hq G N f q *ᵥ w := by
    unfold Hq; rw [← Matrix.mulVec_mulVec, h, Matrix.mulVec_mulVec]
  have hinv : (Hq G N f q)⁻¹ * Hq G N f q = 1 := Matrix.nonsing_inv_mul _ (Hq_isUnit_det hP)
  calc v = ((Hq G N f q)⁻¹ * Hq G N f q) *ᵥ v := by rw [hinv, Matrix.one_mulVec]
    _ = ((Hq G N f q)⁻¹ * Hq G N f q) *ᵥ w := by rw [← Matrix.mulVec_mulVec, hH,
          Matrix.mulVec_mulVec]
    _ = w := by rw [hinv, Matrix.one_mulVec]

lemma range_e_eq (hP : ProjHyp G e N f q) :
    LinearMap.range e.mulVecLin = LinearMap.range (Bq N f q).mulVecLin := by
  apply le_antisymm
  · rintro _ ⟨u, rfl⟩
    obtain ⟨n, z, hn, hnz⟩ := exists_nat_smul_eq_qv u
    have h2z := hP.full z
    refine ⟨(((2 : ℚ) * n))⁻¹ • (fun i => ((coordZ (N := N) (f := f) h2z i : ℤ) : ℚ)), ?_⟩
    show Bq N f q *ᵥ _ = e *ᵥ u
    rw [Matrix.mulVec_smul, ← proj_eq_Bq hP h2z, qv_smul, ← hnz, Matrix.mulVec_smul,
      Matrix.mulVec_smul, smul_smul, smul_smul]
    have : (n : ℚ) ≠ 0 := by exact_mod_cast hn.ne'
    rw [show ((2 * (n : ℚ))⁻¹ * ((2 : ℤ) : ℚ) * (n : ℚ)) = 1 by push_cast; field_simp, one_smul]
  · rintro _ ⟨w, rfl⟩
    refine ⟨Bq N f q *ᵥ w, ?_⟩
    show e *ᵥ (Bq N f q *ᵥ w) = Bq N f q *ᵥ w
    rw [Matrix.mulVec_mulVec, e_mul_Bq hP]

lemma rank_e_eq (hP : ProjHyp G e N f q) : e.rank = pm N f := by
  unfold Matrix.rank
  rw [range_e_eq hP, LinearMap.finrank_range_of_inj (Bq_injective hP),
    Module.finrank_fintype_fun_eq_card, Fintype.card_fin]

/-- **Generic Milgram step.** Under `ProjHyp`, the rank of `e` is divisible by `4`: the lattice
`eN` is even, positive definite and 2-elementary with integral dual norms, so Milgram's formula
(`four_dvd_rank_of_posDef`) applies. -/
theorem four_dvd_rank_of_projHyp (hP : ProjHyp G e N f q) : 4 ∣ e.rank := by
  rw [rank_e_eq hP]
  exact B905.Milgram.four_dvd_rank_of_posDef
    ⟨Hz hP, Az hP, Hz_symm hP, Hz_even hP, Hz_mul_Az hP, Az_even hP⟩ (Hz_posDef hP)

end Generic

/-! ### Specialization: character projections of `D` -/

section Spec
variable {c r : ℕ}

/-- Norms on `M` are divisible by `4` (from type zero of the toral elements). -/
lemma M_norm_four (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {v : Fin c → ℤ} (hv : InM Γ L v) :
    (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
  obtain ⟨a, ha, hav⟩ := hv
  obtain ⟨w0, hw0, h4⟩ := tau2_qlift Γ L F hT a ha
  set N := Γ.G.adjugate with hNdef
  have hNsymm : Nᵀ = N := by
    have h := Matrix.adjugate_transpose Γ.G
    rw [Γ.symm] at h
    rw [hNdef]; exact h
  have hNG : N * Γ.G = 1 := by rw [hNdef, Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hdotN : (Γ.G *ᵥ v) ⬝ᵥ (N *ᵥ (Γ.G *ᵥ v)) = v ⬝ᵥ (Γ.G *ᵥ v) := by
    rw [Matrix.mulVec_mulVec, hNG, Matrix.one_mulVec, dotProduct_comm]
  have hm := quad_mod_four N hNsymm (Γ.G *ᵥ v) w0
    (fun i => ((hw0 i).trans (congrFun hav i)).symm)
  rw [hdotN] at hm
  have h4' : (4 : ℤ) ∣ w0 ⬝ᵥ (N *ᵥ w0) := h4
  omega

/-- `M ⊆ D`. -/
lemma M_sub_D (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {v : Fin c → ℤ} (hv : InM Γ L v) : v ∈ Dlat Γ L :=
  fun _ hw => M_pair_even Γ L F hT hv hw

/-- The unnormalized character projection as a `ℤ`-linear map. -/
noncomputable def charProjLin {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l : Fin r → ZMod 2) : (Fin c → ℤ) →ₗ[ℤ] (Fin c → ℤ) :=
  ∑ a, charSign l a • (L.S a).mulVecLin

lemma charProjLin_apply {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (l : Fin r → ZMod 2) (x : Fin c → ℤ) : charProjLin L l x = charProj L.S l x := by
  simp [charProjLin, charProj, LinearMap.sum_apply]

/-- The hypotheses of the generic Milgram step hold for `e_χ` and `D`. -/
theorem projHyp_eChar (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hev : AllCharProjEven Γ L) (l : Fin r → ZMod 2) :
    ProjHyp Γ.G (R8.eChar L l) (Dlat Γ L) (charProjLin L l) (2 ^ r) where
  symm := Γ.symm
  posDef := Γ.posDef
  idem := R8.eChar_idem L l
  selfAdj := R8.eChar_transpose Γ L l
  q_pos := by positivity
  hf := by
    intro x
    rw [R8.eChar_mulVec, charProjLin_apply]
    push_cast; rfl
  full := by
    intro x v _
    rw [smul_dotProduct, smul_eq_mul]
    exact dvd_mul_right 2 _
  even := fun x hx => R8.eChar_even Γ L hev l x hx
  dual := by
    intro y hy hpair
    obtain ⟨v, hv, hyv⟩ := (mem_dual_Dlat_iff Γ L y).1 (fun x hx => by
      obtain ⟨z, hz⟩ := hpair x hx
      exact ⟨z, by rw [qbil_symm Γ.G Γ.symm]; exact hz⟩)
    refine ⟨⟨v, M_sub_D Γ L F hT hv, ?_⟩, ?_⟩
    · rw [← hyv, Matrix.mulVec_smul, hy]
    · obtain ⟨k, hk⟩ := M_norm_four Γ L F hT hv
      refine ⟨k, ?_⟩
      have hy' : y = (1 / 2 : ℚ) • qv v := by rw [← hyv, smul_smul]; norm_num
      rw [hy']
      unfold qbil
      rw [Matrix.mulVec_smul, smul_dotProduct, dotProduct_smul]
      have := qbil_int Γ.G v v
      unfold qbil at this
      rw [this, hk, smul_eq_mul, smul_eq_mul]
      push_cast; ring

/-- **K12's Milgram step, proved.** If every nonzero element has type zero and all character
projections of `D` are even, then every character projector has rank divisible by `4`
(`rank e_χ ≡ 0` or `4 (mod 8)`). No minimal-counterexample hypothesis is needed. -/
theorem four_dvd_rank_eChar (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hev : AllCharProjEven Γ L) (l : Fin r → ZMod 2) :
    4 ∣ (R8.eChar L l).rank :=
  four_dvd_rank_of_projHyp (projHyp_eChar Γ L F hT hev l)

/-- `CharRankMod8` (the hypothesis `(Mod8)` of `lattice_core_L_of_route_four` /
`lattice_core_L_of_route_blocks`) holds whenever all character projections are even. -/
theorem charRankMod8_of_even (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hev : AllCharProjEven Γ L) : R9.CharRankMod8 L := by
  intro l
  obtain ⟨k, hk⟩ := four_dvd_rank_eChar Γ L F hT hev l
  rw [hk]
  omega

end Spec

end R10
end B905.LatticeL
