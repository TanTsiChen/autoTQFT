import B905L_R13_Roots
import B905L_R8

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 4): reflections, conjugacy of involutions of `E8`, roots in eigenlattices

* `reflM g`: the reflection `x ↦ x − (x, g) g` in a root `g` of `E8`; `wordM w` the product of
  the reflections in a list `w` of roots, with integral inverse `wordInv w`.
* `ConjE8 S S'`: `S' = Q S P` for an integral isometry `P` of `E8` with inverse `Q`.
* `NegRankLe S k`: every injective family of `(−1)`-eigenvectors of `S` has at most `k` members.
* `exists_neg_root`: an involutive isometry `S ≠ 1` of `E8` whose `(−1)`-eigenlattice has rank
  `≤ 4` has a root `δ` with `S δ = −δ` (Minkowski, using that this eigenlattice is
  `2`-elementary, so its determinant is at most `2^rank`).
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

/-! ### Bilinear helpers -/

lemma E8_symm' : E8ᵀ = E8 := E8Data.symm

lemma bil_symm (x y : Fin 8 → ℤ) : x ⬝ᵥ (E8 *ᵥ y) = y ⬝ᵥ (E8 *ᵥ x) := by
  rw [dotProduct_mulVec, ← mulVec_transpose, E8_symm', dotProduct_comm]

lemma mat_eq_of_bil (A B : Matrix (Fin 8) (Fin 8) ℤ)
    (h : ∀ x y : Fin 8 → ℤ, x ⬝ᵥ (A *ᵥ y) = x ⬝ᵥ (B *ᵥ y)) : A = B := by
  apply mat_eq_of_mulVec
  intro y
  funext i
  have := h (Pi.single i 1) y
  simpa [dotProduct, Pi.single_apply] using this

lemma bil_conj (P M : Matrix (Fin 8) (Fin 8) ℤ) (x y : Fin 8 → ℤ) :
    x ⬝ᵥ ((Pᵀ * M * P) *ᵥ y) = (P *ᵥ x) ⬝ᵥ (M *ᵥ (P *ᵥ y)) := by
  rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec x, vecMul_transpose]

/-! ### Reflections -/

/-- The reflection in `g`: `x ↦ x − (x, g) g`. -/
def reflM (g : Fin 8 → ℤ) : Matrix (Fin 8) (Fin 8) ℤ := 1 - vecMulVec g (E8 *ᵥ g)

lemma reflM_mulVec (g x : Fin 8 → ℤ) : reflM g *ᵥ x = x - (x ⬝ᵥ (E8 *ᵥ g)) • g := by
  rw [reflM, sub_mulVec, one_mulVec]
  congr 1
  funext i
  simp only [mulVec, vecMulVec_apply, dotProduct, Pi.smul_apply, smul_eq_mul, Finset.sum_mul,
    Finset.mul_sum]
  refine Finset.sum_congr rfl (fun j _ => Finset.sum_congr rfl (fun k _ => ?_))
  ring

lemma reflM_bil (g : Fin 8 → ℤ) (hg : g ⬝ᵥ (E8 *ᵥ g) = 2) (x y : Fin 8 → ℤ) :
    (reflM g *ᵥ x) ⬝ᵥ (E8 *ᵥ (reflM g *ᵥ y)) = x ⬝ᵥ (E8 *ᵥ y) := by
  rw [reflM_mulVec, reflM_mulVec]
  simp only [mulVec_sub, mulVec_smul, sub_dotProduct, dotProduct_sub, smul_dotProduct,
    dotProduct_smul, smul_eq_mul]
  rw [hg, bil_symm g y]
  ring

lemma reflM_isometry (g : Fin 8 → ℤ) (hg : g ⬝ᵥ (E8 *ᵥ g) = 2) :
    (reflM g)ᵀ * E8 * reflM g = E8 := by
  apply mat_eq_of_bil
  intro x y
  rw [bil_conj, reflM_bil g hg]

lemma reflM_mul_self (g : Fin 8 → ℤ) (hg : g ⬝ᵥ (E8 *ᵥ g) = 2) : reflM g * reflM g = 1 := by
  apply mat_eq_of_mulVec
  intro x
  rw [← mulVec_mulVec, one_mulVec, reflM_mulVec, reflM_mulVec g x]
  simp only [sub_dotProduct, smul_dotProduct, hg, smul_eq_mul]
  funext i
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
  ring

lemma reflM_fix (g x : Fin 8 → ℤ) (h : x ⬝ᵥ (E8 *ᵥ g) = 0) : reflM g *ᵥ x = x := by
  rw [reflM_mulVec, h, zero_smul, sub_zero]

lemma reflM_self (g : Fin 8 → ℤ) (hg : g ⬝ᵥ (E8 *ᵥ g) = 2) : reflM g *ᵥ g = -g := by
  rw [reflM_mulVec, hg]
  funext i
  simp only [Pi.sub_apply, Pi.smul_apply, smul_eq_mul, Pi.neg_apply]
  ring

/-! ### Words in reflections -/

/-- The product `s_{g₁} ⋯ s_{gₖ}`. -/
def wordM : List (Fin 8 → ℤ) → Matrix (Fin 8) (Fin 8) ℤ
  | [] => 1
  | g :: w => reflM g * wordM w

/-- The product `s_{gₖ} ⋯ s_{g₁}`. -/
def wordInv : List (Fin 8 → ℤ) → Matrix (Fin 8) (Fin 8) ℤ
  | [] => 1
  | g :: w => wordInv w * reflM g

lemma wordM_mul_inv : ∀ w : List (Fin 8 → ℤ), (∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2) →
    wordM w * wordInv w = 1
  | [], _ => by simp [wordM, wordInv]
  | g :: w, h => by
    have ih := wordM_mul_inv w (fun g' hg' => h g' (List.mem_cons_of_mem _ hg'))
    simp only [wordM, wordInv]
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc (wordM w), ih, Matrix.one_mul,
      reflM_mul_self g (h g List.mem_cons_self)]

lemma wordInv_mul : ∀ w : List (Fin 8 → ℤ), (∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2) →
    wordInv w * wordM w = 1
  | [], _ => by simp [wordM, wordInv]
  | g :: w, h => by
    have ih := wordInv_mul w (fun g' hg' => h g' (List.mem_cons_of_mem _ hg'))
    simp only [wordM, wordInv]
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc (reflM g), reflM_mul_self g (h g List.mem_cons_self),
      Matrix.one_mul, ih]

lemma wordM_isometry : ∀ w : List (Fin 8 → ℤ), (∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2) →
    (wordM w)ᵀ * E8 * wordM w = E8
  | [], _ => by simp [wordM]
  | g :: w, h => by
    have ih := wordM_isometry w (fun g' hg' => h g' (List.mem_cons_of_mem _ hg'))
    simp only [wordM]
    rw [transpose_mul]
    have : (wordM w)ᵀ * (reflM g)ᵀ * E8 * (reflM g * wordM w) =
        (wordM w)ᵀ * ((reflM g)ᵀ * E8 * reflM g) * wordM w := by
      simp only [Matrix.mul_assoc]
    rw [this, reflM_isometry g (h g List.mem_cons_self), ih]

lemma wordM_fix : ∀ (w : List (Fin 8 → ℤ)) (x : Fin 8 → ℤ),
    (∀ g ∈ w, x ⬝ᵥ (E8 *ᵥ g) = 0) → wordM w *ᵥ x = x
  | [], x, _ => by simp [wordM]
  | g :: w, x, h => by
    simp only [wordM]
    rw [← mulVec_mulVec, wordM_fix w x (fun g' hg' => h g' (List.mem_cons_of_mem _ hg')),
      reflM_fix g x (h g List.mem_cons_self)]

/-! ### Conjugacy -/

variable {Γ Γ' Γ'' : GramData 8}

/-- Composition of integral equivalences. -/
def IntEquiv.trans (E₁ : IntEquiv Γ.G Γ'.G) (E₂ : IntEquiv Γ'.G Γ''.G) : IntEquiv Γ.G Γ''.G where
  P := E₁.P * E₂.P
  Q := E₂.Q * E₁.Q
  PQ := by
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc E₂.P, E₂.PQ, Matrix.one_mul, E₁.PQ]
  QP := by
    rw [Matrix.mul_assoc, ← Matrix.mul_assoc E₁.Q, E₁.QP, Matrix.one_mul, E₂.QP]
  gram := by
    rw [transpose_mul]
    calc E₂.Pᵀ * E₁.Pᵀ * Γ.G * (E₁.P * E₂.P) = E₂.Pᵀ * (E₁.Pᵀ * Γ.G * E₁.P) * E₂.P := by
          simp only [Matrix.mul_assoc]
      _ = Γ''.G := by rw [E₁.gram, E₂.gram]

lemma conjS_trans (E₁ : IntEquiv Γ.G Γ'.G) (E₂ : IntEquiv Γ'.G Γ''.G)
    (S : Matrix (Fin 8) (Fin 8) ℤ) : conjS (E₁.trans E₂) S = conjS E₂ (conjS E₁ S) := by
  simp only [conjS, IntEquiv.trans, Matrix.mul_assoc]

lemma conjS_symm (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin 8) (Fin 8) ℤ) :
    conjS E.symm (conjS E S) = S := by
  simp only [conjS, IntEquiv.symm, Matrix.mul_assoc]
  rw [E.PQ, Matrix.mul_one, ← Matrix.mul_assoc, E.PQ, Matrix.one_mul]

/-- `S'` is conjugate to `S` by an integral isometry of `E8`. -/
def ConjE8 (S S' : Matrix (Fin 8) (Fin 8) ℤ) : Prop :=
  ∃ E : IntEquiv E8Data.G E8Data.G, conjS E S = S'

lemma ConjE8.refl (S : Matrix (Fin 8) (Fin 8) ℤ) : ConjE8 S S :=
  ⟨⟨1, 1, by simp, by simp, by simp⟩, by simp [conjS]⟩

lemma ConjE8.symm {S S' : Matrix (Fin 8) (Fin 8) ℤ} (h : ConjE8 S S') : ConjE8 S' S := by
  obtain ⟨E, rfl⟩ := h
  exact ⟨E.symm, conjS_symm E S⟩

lemma ConjE8.trans {S S' S'' : Matrix (Fin 8) (Fin 8) ℤ} (h : ConjE8 S S') (h' : ConjE8 S' S'') :
    ConjE8 S S'' := by
  obtain ⟨E, rfl⟩ := h
  obtain ⟨E', rfl⟩ := h'
  exact ⟨E.trans E', conjS_trans E E' S⟩

lemma ConjE8.neg {S S' : Matrix (Fin 8) (Fin 8) ℤ} (h : ConjE8 S S') : ConjE8 (-S) (-S') := by
  obtain ⟨E, rfl⟩ := h
  exact ⟨E, by simp [conjS]⟩

/-- The integral equivalence given by a word of roots. -/
def wordEquiv (w : List (Fin 8 → ℤ)) (h : ∀ g ∈ w, g ⬝ᵥ (E8 *ᵥ g) = 2) :
    IntEquiv E8Data.G E8Data.G where
  P := wordM w
  Q := wordInv w
  PQ := wordM_mul_inv w h
  QP := wordInv_mul w h
  gram := wordM_isometry w h

/-! ### Involutions and the rank of the `(−1)`-eigenlattice -/

/-- An involutive isometry of `E8`. -/
def IsInvol (S : Matrix (Fin 8) (Fin 8) ℤ) : Prop := Sᵀ * E8 * S = E8 ∧ S * S = 1

/-- Every injective family of `(−1)`-eigenvectors of `S` has at most `k` members. -/
def NegRankLe (S : Matrix (Fin 8) (Fin 8) ℤ) (k : ℕ) : Prop :=
  ∀ (n : ℕ) (V : Matrix (Fin 8) (Fin n) ℤ), Function.Injective V.mulVec → S * V = -V → n ≤ k

lemma IsInvol.conj {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsInvol S) (E : IntEquiv E8Data.G E8Data.G) :
    IsInvol (conjS E S) :=
  ⟨conjS_isometry E S hS.1, by rw [← conjS_mul, hS.2, conjS_one]⟩

lemma IsInvol.neg {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsInvol S) : IsInvol (-S) :=
  ⟨by simp only [transpose_neg, Matrix.neg_mul, Matrix.mul_neg, neg_neg]; exact hS.1,
    by rw [neg_mul_neg]; exact hS.2⟩

lemma NegRankLe.conj {S : Matrix (Fin 8) (Fin 8) ℤ} {k : ℕ} (h : NegRankLe S k)
    (E : IntEquiv E8Data.G E8Data.G) : NegRankLe (conjS E S) k := by
  intro n V hV hSV
  refine h n (E.P * V) ?_ ?_
  · intro y y' hy
    apply hV
    have := congrArg (fun v => E.Q *ᵥ v) hy
    simpa only [mulVec_mulVec, ← Matrix.mul_assoc, E.QP, Matrix.one_mul] using this
  · have : S * E.P = E.P * conjS E S := (P_mul_conjS E S).symm
    rw [← Matrix.mul_assoc, this, Matrix.mul_assoc, hSV, Matrix.mul_neg]

lemma injective_le {k n : ℕ} (V : Matrix (Fin n) (Fin k) ℤ) (hV : Function.Injective V.mulVec) :
    k ≤ n := by
  have h := LinearMap.finrank_le_finrank_of_injective (f := V.mulVecLin) hV
  simpa using h

/-- One of `S`, `−S` has `(−1)`-eigenlattice of rank `≤ 4`. -/
lemma negRankLe_or (S : Matrix (Fin 8) (Fin 8) ℤ) : NegRankLe S 4 ∨ NegRankLe (-S) 4 := by
  by_contra hcon
  rw [not_or] at hcon
  obtain ⟨h1, h2⟩ := hcon
  simp only [NegRankLe, not_forall, not_le] at h1 h2
  obtain ⟨n, V, hV, hSV, hn⟩ := h1
  obtain ⟨m, V', hV', hSV', hm⟩ := h2
  let W : Matrix (Fin 8) (Fin (n + m)) ℤ := Matrix.of fun i j =>
    Fin.addCases (fun a => V i a) (fun b => V' i b) j
  have hW : ∀ y : Fin (n + m) → ℤ,
      W *ᵥ y = V *ᵥ (fun a => y (Fin.castAdd m a)) + V' *ᵥ (fun b => y (Fin.natAdd n b)) := by
    intro y
    funext i
    simp only [W, mulVec, dotProduct, Fin.sum_univ_add, of_apply, Fin.addCases_left,
      Fin.addCases_right, Pi.add_apply]
  have hSVv : ∀ z, S *ᵥ (V *ᵥ z) = -(V *ᵥ z) := by
    intro z; rw [mulVec_mulVec, hSV, neg_mulVec]
  have hSV'v : ∀ z, S *ᵥ (V' *ᵥ z) = V' *ᵥ z := by
    intro z
    have : (-S) *ᵥ (V' *ᵥ z) = -(V' *ᵥ z) := by rw [mulVec_mulVec, hSV', neg_mulVec]
    rw [neg_mulVec] at this
    exact neg_injective this
  have hinj : Function.Injective W.mulVec := by
    intro y y' hy
    rw [hW, hW] at hy
    set a := fun a => y (Fin.castAdd m a)
    set a' := fun a => y' (Fin.castAdd m a)
    set b := fun b => y (Fin.natAdd n b)
    set b' := fun b => y' (Fin.natAdd n b)
    have hS := congrArg (fun v => S *ᵥ v) hy
    simp only [mulVec_add, hSVv, hSV'v] at hS
    have e1 : V *ᵥ a = V *ᵥ a' := by
      have := congrArg₂ (· - ·) hy hS
      try simp only at this
      have h2 : (2 : ℤ) • (V *ᵥ a) = (2 : ℤ) • (V *ᵥ a') := by
        rw [two_smul, two_smul]
        calc V *ᵥ a + V *ᵥ a = V *ᵥ a + V' *ᵥ b - (-(V *ᵥ a) + V' *ᵥ b) := by abel
          _ = V *ᵥ a' + V' *ᵥ b' - (-(V *ᵥ a') + V' *ᵥ b') := this
          _ = V *ᵥ a' + V *ᵥ a' := by abel
      exact smul_right_injective _ (by norm_num) h2
    have e2 : V' *ᵥ b = V' *ᵥ b' := by
      rw [e1] at hy
      exact add_left_cancel hy
    have ha := hV e1
    have hb := hV' e2
    funext j
    refine Fin.addCases (fun x => ?_) (fun x => ?_) j
    · exact congrFun ha x
    · exact congrFun hb x
  have := injective_le W hinj
  omega

lemma negRankLe_mono {S T : Matrix (Fin 8) (Fin 8) ℤ} {k : ℕ} (h : NegRankLe S k)
    (hTS : ∀ x, T *ᵥ x = -x → S *ᵥ x = -x) : NegRankLe T k := by
  intro n V hV hTV
  refine h n V hV ?_
  apply mat_eq_of_mulVec
  intro y
  rw [← mulVec_mulVec, neg_mulVec, hTS]
  rw [mulVec_mulVec, hTV, neg_mulVec]

/-! ### Roots in the `(−1)`-eigenlattice -/

lemma sq_det_bound {n : ℕ} (H Z : Matrix (Fin n) (Fin n) ℤ) (hHZ : H * Z = (2 : ℤ) • 1) :
    H.det ≤ 2 ^ n := by
  have h := congrArg Matrix.det hHZ
  rw [det_mul, det_smul, det_one, mul_one, Fintype.card_fin] at h
  have hdvd : H.det ∣ 2 ^ n := ⟨Z.det, h.symm⟩
  exact Int.le_of_dvd (by positivity) hdvd

theorem exists_neg_root (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : IsInvol S) (hne : S ≠ 1)
    (hk : NegRankLe S 4) : ∃ δ : Fin 8 → ℤ, δ ⬝ᵥ (E8 *ᵥ δ) = 2 ∧ S *ᵥ δ = -δ := by
  obtain ⟨d, W, hfix, hspan, hinj⟩ := R8.exists_fixed_basis (-S)
  have hSW : S * W = -W := by
    have h := hfix
    rw [Matrix.sub_mul, Matrix.neg_mul, Matrix.one_mul, sub_eq_zero] at h
    rw [← neg_neg (S * W), h]
  have hd4 : d ≤ 4 := hk d W hinj hSW
  have hd1 : 1 ≤ d := by
    by_contra h0
    push_neg at h0
    have hd0 : d = 0 := by omega
    apply hne
    apply mat_eq_of_mulVec
    intro x
    obtain ⟨y, hy⟩ := hspan (x - S *ᵥ x) (by
      rw [sub_mulVec, one_mulVec, neg_mulVec, mulVec_sub, mulVec_mulVec, hS.2, one_mulVec]
      abel)
    have hy0 : y = 0 := by subst hd0; funext i; exact Fin.elim0 i
    rw [hy0, mulVec_zero] at hy
    rw [one_mulVec]
    exact (sub_eq_zero.1 hy.symm).symm
  set H := Wᵀ * E8 * W with hH
  obtain ⟨hHs, hHp, hHe⟩ := R12.gram_sub E8 E8Data.symm E8Data.posDef E8Data.evenDiag W hinj
  have hnegS : IsInvol (-S) := hS.neg
  have hcol : ∀ j : Fin d, ∃ y : Fin d → ℤ, H *ᵥ y = (2 : ℤ) • Pi.single j 1 := by
    intro j
    obtain ⟨x, hx⟩ := exists_dual_preimage E8Data (-S) W hfix hspan hinj (Pi.single j 1)
    obtain ⟨y, hy⟩ := exists_fixed_coords (-S) hnegS.2 W hspan x
    refine ⟨y, ?_⟩
    have := fixed_coords E8Data (-S) hnegS.1 hnegS.2 W hfix y x hy
    rw [hx] at this
    exact this
  choose y hy using hcol
  let Z : Matrix (Fin d) (Fin d) ℤ := Matrix.of fun i j => y j i
  have hHZ : H * Z = (2 : ℤ) • 1 := by
    ext i j
    have h := congrFun (hy j) i
    simp only [mulVec, dotProduct, Pi.smul_apply, smul_eq_mul] at h
    simp only [mul_apply, Z, of_apply, h, Matrix.smul_apply, one_apply, Pi.single_apply, smul_eq_mul]
  have hdet := sq_det_bound H Z hHZ
  have hvol := R12.vol_all d hd1 (by omega) (H.det : ℝ)
    (by exact_mod_cast hdet)
    (by
      have : (2 : ℤ) ^ d ≤ 2 ^ (8 - d) := pow_le_pow_right₀ (by norm_num) (by omega)
      exact_mod_cast hdet.trans this)
  obtain ⟨z, hz⟩ := R12.exists_root_of_vol (by omega) H hHs hHp hHe hvol
  refine ⟨W *ᵥ z, ?_, ?_⟩
  · rw [← hz, hH, ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec z, vecMul_transpose]
  · rw [mulVec_mulVec, hSW, neg_mulVec]

end R13
end B905.LatticeL
