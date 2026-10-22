import B905L_R63_DefectOne
import B905L_Milgram


/-!
# Round 64 (part 1): the cocycle law, hyperbolicity of `M^♯/M`, and the covering lemma

Setting (deficiency one, cf. `B905L_R63_DefectOne`): `L` is a type-zero lifted action on an even
unimodular `(ℤ^c, G)`, `|K| = 2^k`, `c = 2k + 2`, `T = τ(K) ⊆ F₂^c`, `M = {x : G x mod 2 ∈ T}` and
`M^♯ = {y : ⟨y, M⟩ ⊆ 2ℤ}`, so that `X = M^♯/M ≅ F₂²`.

* `halfProj_cocycle` (step 1): `π_{a+b} = π_b + S_b π_a − S_b` for half-projectors, and
  `halfProj_class_cocycle`: hence `h_{a+b} ≡ h_b + S_b h_a (mod M)` on `M`.
* `redHom_S_toral`: every `S_b` fixes `G x mod 2` for `x ∈ M` (so `S_b M = M`).
* `defectOne_hyperbolic` (step 2): if `8 ∣ c`, `X` is hyperbolic: there are singular
  `y₁, y₂ ∈ M^♯` (`4 ∣ ⟨yᵢ, yᵢ⟩`) with `⟨y₁, y₂⟩` odd, and every `x ∈ M^♯` lies in one of the four
  classes `M, y₁ + M, y₂ + M, y₁ + y₂ + M`, and `y₁ + y₂` is nonsingular
  (`hyperbolic_F2`, `defectOne_X_hyperbolic`; via Milgram's formula, `B905L_Milgram`).
* `addSubgroup_union_two`, `addSubgroup_union_three` (step 3): a group is not the union of two
  proper subgroups, and if it is the union of three proper subgroups each has index 2.
-/

open Matrix

namespace B905.LatticeL
namespace R64

open K11 R63

variable {c r : ℕ}

/-! ### Step 1: the cocycle law for half-projectors -/

/-- **Cocycle law** `π_{a+b} = π_b + S_b π_a − S_b`: if `v + S_a v = 2 p_a` and `v + S_b v = 2 p_b`
then `v + S_{a+b} v = 2 (p_b + S_b p_a − S_b v)`. -/
theorem halfProj_cocycle {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (a b : Fin r → ZMod 2) (v pa pb : Fin c → ℤ) (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa)
    (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb) :
    v + L.S (a + b) *ᵥ v = (2 : ℤ) • (pb + L.S b *ᵥ pa - L.S b *ᵥ v) := by
  have hSab : L.S (a + b) = L.S b * L.S a := by rw [add_comm, L.S_add]
  have e : (2 : ℤ) • (L.S b *ᵥ pa) = L.S b *ᵥ v + L.S (a + b) *ᵥ v := by
    rw [← Matrix.mulVec_smul, ← ha, Matrix.mulVec_add, hSab, Matrix.mulVec_mulVec]
  rw [smul_sub, smul_add, ← hb, e, two_smul]
  abel

/-- Every `S_b` fixes the class `G x mod 2` of a vector `x ∈ M`. -/
lemma redHom_S_toral (Γ : GramData c) (L : LiftedAction Γ.G r) (b : Fin r → ZMod 2)
    (v : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L) :
    redHom Γ (L.S b *ᵥ v) = redHom Γ v := by
  obtain ⟨k, hk, hkv⟩ := (R39.mem_toralSub L _).1 hv
  have hfix := R15.toralVec_fixed L k b hk
  rw [hkv] at hfix
  funext i
  have h := congrFun hfix i
  rw [redHom_apply, Matrix.mulVec_mulVec, ← R58.S_transpose_G Γ L b, ← Matrix.mulVec_mulVec]
  rw [← h]
  simp only [vecMul, dotProduct, R15.redZ2, Matrix.map_apply, redHom_apply, Matrix.mulVec,
    Matrix.transpose_apply, Int.cast_sum, Int.cast_mul]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  rw [mul_comm]

/-- `S_b` maps `M` into `M`. -/
lemma S_mem_toral (Γ : GramData c) (L : LiftedAction Γ.G r) (b : Fin r → ZMod 2)
    (v : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L) :
    redHom Γ (L.S b *ᵥ v) ∈ R39.toralSub L := by
  rw [redHom_S_toral Γ L b v hv]; exact hv

/-- **The cocycle law on `M^♯/M`**: `h_{a+b}(v) ≡ h_b(v) + S_b h_a(v) (mod M)` for `v ∈ M`. -/
theorem halfProj_class_cocycle (Γ : GramData c) (L : LiftedAction Γ.G r)
    (a b : Fin r → ZMod 2) (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    redHom Γ (pab - pb - L.S b *ᵥ pa) ∈ R39.toralSub L := by
  have h := halfProj_cocycle L a b v pa pb ha hb
  rw [hab] at h
  have e := R58.vec_cancel_two h
  have : pab - pb - L.S b *ᵥ pa = - (L.S b *ᵥ v) := by rw [e]; abel
  rw [this, map_neg]
  exact (R39.toralSub L).neg_mem (S_mem_toral Γ L b v hv)

/-! ### Step 3: covering a group by subgroups -/

section Covering

variable {A : Type*} [AddCommGroup A]

/-- **A group is not the union of two proper subgroups.** -/
theorem addSubgroup_union_two (H₁ H₂ : AddSubgroup A) (h : ∀ x, x ∈ H₁ ∨ x ∈ H₂) :
    H₁ = ⊤ ∨ H₂ = ⊤ := by
  by_contra hne
  push_neg at hne
  obtain ⟨x, hx⟩ : ∃ x, x ∉ H₁ := by
    by_contra h'; push_neg at h'; exact hne.1 (eq_top_iff.2 fun y _ => h' y)
  obtain ⟨y, hy⟩ : ∃ y, y ∉ H₂ := by
    by_contra h'; push_neg at h'; exact hne.2 (eq_top_iff.2 fun z _ => h' z)
  have hx2 : x ∈ H₂ := (h x).resolve_left hx
  have hy1 : y ∈ H₁ := (h y).resolve_right hy
  rcases h (x + y) with h1 | h2
  · exact hx (by simpa using H₁.sub_mem h1 hy1)
  · exact hy (by simpa using H₂.sub_mem h2 hx2)

/-- The index-2 part of the three-subgroup covering lemma, for the third subgroup. -/
lemma index_two_of_union_three (H₁ H₂ H₃ : AddSubgroup A) (h : ∀ x, x ∈ H₁ ∨ x ∈ H₂ ∨ x ∈ H₃)
    (h₁ : H₁ ≠ ⊤) (h₂ : H₂ ≠ ⊤) (h₃ : H₃ ≠ ⊤) : H₃.index = 2 := by
  -- an element only in `H₁`, and an element only in `H₂`
  obtain ⟨x, hx1, hx2, hx3⟩ : ∃ x, x ∈ H₁ ∧ x ∉ H₂ ∧ x ∉ H₃ := by
    by_contra hc
    push_neg at hc
    rcases addSubgroup_union_two H₂ H₃ (fun z => by
      rcases h z with hz | hz | hz
      · by_cases hz2 : z ∈ H₂
        · exact Or.inl hz2
        · exact Or.inr (hc z hz hz2)
      · exact Or.inl hz
      · exact Or.inr hz) with e | e
    · exact h₂ e
    · exact h₃ e
  obtain ⟨y, hy2, hy1, hy3⟩ : ∃ y, y ∈ H₂ ∧ y ∉ H₁ ∧ y ∉ H₃ := by
    by_contra hc
    push_neg at hc
    rcases addSubgroup_union_two H₁ H₃ (fun z => by
      rcases h z with hz | hz | hz
      · exact Or.inl hz
      · by_cases hz1 : z ∈ H₁
        · exact Or.inl hz1
        · exact Or.inr (hc z hz hz1)
      · exact Or.inr hz) with e | e
    · exact h₁ e
    · exact h₃ e
  have hxy : x + y ∈ H₃ := by
    rcases h (x + y) with h1 | h2 | h3
    · exact absurd (by simpa using H₁.sub_mem h1 hx1) hy1
    · exact absurd (by simpa using H₂.sub_mem h2 hy2) hx2
    · exact h3
  -- elements of `H₂ ∖ H₁` outside `H₃`
  have caseA : ∀ g, g ∈ H₂ → g ∉ H₁ → g + x ∈ H₃ := by
    intro g hg2 hg1
    rcases h (g + x) with h1 | h2 | h3
    · exact absurd (by simpa using H₁.sub_mem h1 hx1) hg1
    · exact absurd (by simpa using H₂.sub_mem h2 hg2) hx2
    · exact h3
  -- elements of `H₁ ∖ H₂` outside `H₃`
  have caseB : ∀ g, g ∈ H₁ → g ∉ H₂ → g - x ∈ H₃ := by
    intro g hg1 hg2
    have hgy : g + y ∈ H₃ := by
      rcases h (g + y) with h1 | h2 | h3
      · exact absurd (by simpa using H₁.sub_mem h1 hg1) hy1
      · exact absurd (by simpa using H₂.sub_mem h2 hy2) hg2
      · exact h3
    have := H₃.sub_mem hgy hxy
    have e : g + y - (x + y) = g - x := by abel
    rwa [e] at this
  -- elements of `H₁ ∩ H₂` outside `H₃`
  have caseC : ∀ g, g ∈ H₁ → g ∈ H₂ → g ∉ H₃ → g + x ∈ H₃ := by
    intro g hg1 hg2 hg3
    by_contra hgx
    have hgx1 : g + x ∈ H₁ := H₁.add_mem hg1 hx1
    have hgx2 : g + x ∉ H₂ := fun h' => hx2 (by simpa using H₂.sub_mem h' hg2)
    have := caseB (g + x) hgx1 hgx2
    exact hg3 (by simpa using this)
  have h2x : x + x ∈ H₃ := by
    by_contra h2x
    have h2x1 : x + x ∈ H₁ := H₁.add_mem hx1 hx1
    by_cases h2x2 : x + x ∈ H₂
    · -- `x + x ∈ H₁ ∩ H₂`
      have hgy : x + x + y ∈ H₃ := by
        by_contra hgy
        have hgy2 : x + x + y ∈ H₂ := H₂.add_mem h2x2 hy2
        have hgy1 : x + x + y ∉ H₁ := fun h' => hy1 (by simpa using H₁.sub_mem h' h2x1)
        have := caseA _ hgy2 hgy1
        have e : x + x + y + x = (x + x) + (x + y) := by abel
        rw [e] at this
        exact h2x (by simpa using H₃.sub_mem this hxy)
      have := H₃.sub_mem hgy hxy
      have e : x + x + y - (x + y) = x := by abel
      rw [e] at this
      exact hx3 this
    · have := caseB _ h2x1 h2x2
      have e : x + x - x = x := by abel
      rw [e] at this
      exact hx3 this
  rw [AddSubgroup.index_eq_two_iff]
  refine ⟨x, fun g => ?_⟩
  by_cases hg : g ∈ H₃
  · refine Or.inr ⟨hg, fun h' => hx3 (by simpa using H₃.sub_mem h' hg)⟩
  · refine Or.inl ⟨?_, hg⟩
    rcases h g with hg1 | hg2 | hg3
    · by_cases hg2 : g ∈ H₂
      · exact caseC g hg1 hg2 hg
      · have := H₃.add_mem (caseB g hg1 hg2) h2x
        have e : g - x + (x + x) = g + x := by abel
        rwa [e] at this
    · by_cases hg1 : g ∈ H₁
      · exact caseC g hg1 hg2 hg
      · exact caseA g hg2 hg1
    · exact absurd hg3 hg

/-- **Three-subgroup covering lemma.** If a group is the union of three subgroups, then one of
them is the whole group, or each of them has index 2. -/
theorem addSubgroup_union_three (H₁ H₂ H₃ : AddSubgroup A)
    (h : ∀ x, x ∈ H₁ ∨ x ∈ H₂ ∨ x ∈ H₃) :
    H₁ = ⊤ ∨ H₂ = ⊤ ∨ H₃ = ⊤ ∨ (H₁.index = 2 ∧ H₂.index = 2 ∧ H₃.index = 2) := by
  by_cases h₁ : H₁ = ⊤
  · exact Or.inl h₁
  by_cases h₂ : H₂ = ⊤
  · exact Or.inr (Or.inl h₂)
  by_cases h₃ : H₃ = ⊤
  · exact Or.inr (Or.inr (Or.inl h₃))
  refine Or.inr (Or.inr (Or.inr ⟨?_, ?_, ?_⟩))
  · exact index_two_of_union_three H₂ H₃ H₁
      (fun x => by rcases h x with h' | h' | h' <;> tauto) h₂ h₃ h₁
  · exact index_two_of_union_three H₁ H₃ H₂
      (fun x => by rcases h x with h' | h' | h' <;> tauto) h₁ h₃ h₂
  · exact index_two_of_union_three H₁ H₂ H₃ h h₁ h₂ h₃

end Covering


/-! ### Step 2: hyperbolicity of `M^♯/M` in deficiency one -/

section Hyperbolic

open B905.F2Quad in
/-- The quadratic form on `F₂^c` with `q(G x mod 2) = ⟨x, x⟩/2 mod 2` (the discriminant form of
`Λ(2)`, i.e. the form `x ↦ ⟨x,x⟩/2` on `Λ/2Λ`). -/
noncomputable abbrev qF (Γ : GramData c) : (Fin c → ZMod 2) → ZMod 2 := B905.Disc.qA (Nadj Γ)

variable (Γ : GramData c)

/-- The inverse Gram matrix is even. -/
lemma Nadj_even (i : Fin c) : 2 ∣ Nadj Γ i i := by
  have h := R58.two_dvd_norm Γ (Nadj Γ *ᵥ Pi.single i 1)
  rw [Matrix.mulVec_mulVec, G_Nadj, Matrix.one_mulVec, dotProduct_single, mul_one] at h
  simpa [Matrix.mulVec, dotProduct, Pi.single_apply] using h

lemma qF_redHom (x : Fin c → ℤ) (n : ℤ) (hn : x ⬝ᵥ (Γ.G *ᵥ x) = 2 * n) :
    qF Γ (redHom Γ x) = (n : ZMod 2) := by
  have h1 := B905.Disc.cast_halfNorm (Nadj Γ) (Γ.G *ᵥ x)
  have h2 := B905.Disc.two_mul_halfNorm (Nadj Γ) (Nadj_symm Γ) (Nadj_even Γ) (Γ.G *ᵥ x)
  rw [← norm_eq_Nadj, hn] at h2
  have h3 : B905.Disc.halfNorm (Nadj Γ) (Γ.G *ᵥ x) = n := by linarith
  have h4 : B905.Disc.red (Γ.G *ᵥ x) = redHom Γ x := by
    funext i; rfl
  rw [h4, h3] at h1
  exact h1.symm

lemma qF_redHom_eq_zero_iff (x : Fin c → ℤ) :
    qF Γ (redHom Γ x) = 0 ↔ (4 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) := by
  obtain ⟨n, hn⟩ := R58.two_dvd_norm Γ x
  rw [qF_redHom Γ x n hn, ZMod.intCast_zmod_eq_zero_iff_dvd, hn]
  push_cast
  constructor <;> intro h <;> omega

lemma polar_qF (u v : Fin c → ZMod 2) : B905.F2Quad.polar (qF Γ) u v = bform Γ u v := by
  rw [B905.Disc.polar_qA_eq _ (Nadj_symm Γ) (Nadj_even Γ), bform_apply]
  simp only [dotProduct, Matrix.mulVec, Matrix.map_apply, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
  ring

lemma isQuad_qF : B905.F2Quad.IsQuad (qF Γ) := B905.Disc.isQuad_qA _

/-- **Milgram**: the Gauss sum of `q` on `Λ/2Λ` is positive when `8 ∣ c`. -/
theorem gauss_qF_pos (h8 : 8 ∣ c) : 0 < B905.F2Quad.gauss (qF Γ) := by
  let P : B905.Disc.DualPair c :=
    { H := (2 : ℤ) • Γ.G
      A := Nadj Γ
      H_symm := by rw [Matrix.transpose_smul, Γ.symm]
      H_even := fun i => ⟨Γ.G i i, by simp⟩
      HA := by rw [Matrix.smul_mul, G_Nadj]
      A_even := Nadj_even Γ }
  have hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (P.H *ᵥ x) := by
    intro x hx
    have := Γ.posDef x hx
    show 0 < x ⬝ᵥ (((2 : ℤ) • Γ.G) *ᵥ x)
    rw [Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul]
    omega
  exact ((B905.Milgram.milgram_sign P hpos).2).2 h8

lemma bform_self (u : Fin c → ZMod 2) : bform Γ u u = 0 := by
  rw [← polar_qF]
  unfold B905.F2Quad.polar
  have : u + u = 0 := by funext i; exact CharTwo.add_self_eq_zero (u i)
  rw [this, (isQuad_qF Γ).map_zero]
  have h2 : (2 : ZMod 2) = 0 := rfl
  linear_combination (-(qF Γ u)) * h2

lemma scard_eq_pow (W : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    B905.F2Quad.scard W.toAddSubgroup = 2 ^ Module.finrank (ZMod 2) W := by
  classical
  rw [← R39.card_submodule_zmod2 W, Nat.card_eq_fintype_card, Fintype.card_subtype]
  unfold B905.F2Quad.scard
  congr 1

lemma orth_qF_eq (W : Submodule (ZMod 2) (Fin c → ZMod 2)) :
    B905.F2Quad.orth (qF Γ) (isQuad_qF Γ) W.toAddSubgroup =
      ((bform Γ).orthogonal W).toAddSubgroup := by
  ext x
  rw [B905.F2Quad.mem_orth, Submodule.mem_toAddSubgroup,
    LinearMap.BilinForm.mem_orthogonal_iff]
  constructor
  · intro h y hy
    show bform Γ y x = 0
    rw [bform_symm, ← polar_qF]; exact h y hy
  · intro h y hy
    rw [polar_qF, bform_symm]; exact h y hy

variable (L : LiftedAction Γ.G r) (F : FixedData L)

lemma totSing_toral (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    B905.F2Quad.TotSing (qF Γ) (R39.toralSub L).toAddSubgroup := by
  intro u hu
  obtain ⟨x, rfl⟩ := redHom_surjective Γ u
  exact (qF_redHom_eq_zero_iff Γ x).2 ((toral_singular Γ L F hT).norm_dvd hu)

/-- In deficiency one there is a singular class in `M^♯ ∖ M` (`T` is not a maximal totally
singular subspace), by Milgram's formula. -/
lemma exists_singular_dual (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) :
    ∃ u, u ∈ (bform Γ).orthogonal (R39.toralSub L) ∧ qF Γ u = 0 ∧ u ∉ R39.toralSub L := by
  classical
  by_contra hcon
  push_neg at hcon
  have hms : B905.F2Quad.IsMaxSing (qF Γ) (isQuad_qF Γ) (R39.toralSub L).toAddSubgroup := by
    refine ⟨totSing_toral Γ L F hT, fun x hx hq0 => ?_⟩
    rw [orth_qF_eq, Submodule.mem_toAddSubgroup] at hx
    by_contra hxT
    exact hxT (hcon x hx hq0)
  have hg := B905.F2Quad.gauss_of_maxSing (isQuad_qF Γ) hms
  rw [orth_qF_eq, scard_eq_pow, scard_eq_pow, finrank_toralSub Γ L hk] at hg
  have hdim := finrank_add_finrank_orth Γ (R39.toralSub L)
  rw [finrank_toralSub Γ L hk] at hdim
  have hd : Module.finrank (ZMod 2) ((bform Γ).orthogonal (R39.toralSub L)) = k + 2 := by omega
  rw [hd] at hg
  have hpos := gauss_qF_pos Γ h8
  have e : (2 : ℤ) * ((2 ^ k : ℕ) : ℤ) - ((2 ^ (k + 2) : ℕ) : ℤ) = - 2 * 2 ^ k := by
    push_cast; ring
  rw [e] at hg
  have : (0 : ℤ) < 2 ^ k := by positivity
  linarith

/-- **Hyperbolicity of `M^♯/M` over `F₂`** (deficiency one, `8 ∣ c`): there are singular
`u₁, u₂ ∈ T^⊥` with `B(u₁, u₂) = 1`, and `T^⊥ = T ∪ (u₁ + T) ∪ (u₂ + T) ∪ (u₁ + u₂ + T)`. -/
theorem hyperbolic_F2 (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) :
    ∃ u₁ u₂ : Fin c → ZMod 2, u₁ ∈ (bform Γ).orthogonal (R39.toralSub L) ∧
      u₂ ∈ (bform Γ).orthogonal (R39.toralSub L) ∧ qF Γ u₁ = 0 ∧ qF Γ u₂ = 0 ∧
      bform Γ u₁ u₂ = 1 ∧
      ∀ w ∈ (bform Γ).orthogonal (R39.toralSub L), w ∈ R39.toralSub L ∨
        w + u₁ ∈ R39.toralSub L ∨ w + u₂ ∈ R39.toralSub L ∨ w + u₁ + u₂ ∈ R39.toralSub L := by
  set T := R39.toralSub L with hTdef
  set O := (bform Γ).orthogonal T with hOdef
  have hTs : Singular Γ T := toral_singular Γ L F hT
  have hTk : Module.finrank (ZMod 2) T = k := finrank_toralSub Γ L hk
  have hOk : Module.finrank (ZMod 2) O = k + 2 := by
    have h1 := finrank_add_finrank_orth Γ T
    rw [hTk, ← hOdef] at h1
    omega
  have hB := bform_symm Γ
  have memO : ∀ w, w ∈ O ↔ ∀ t ∈ T, bform Γ w t = 0 := by
    intro w
    rw [hOdef, LinearMap.BilinForm.mem_orthogonal_iff]
    constructor
    · intro h t ht; rw [hB]; exact h t ht
    · intro h t ht; show bform Γ t w = 0; rw [hB]; exact h t ht
  obtain ⟨u₁, hu₁O, hq₁, hu₁T⟩ := exists_singular_dual Γ L F h8 hT hk hc
  have hu₁T' := (memO u₁).1 hu₁O
  set T₁ := T ⊔ Submodule.span (ZMod 2) {u₁} with hT₁
  have hT₁k : Module.finrank (ZMod 2) T₁ = k + 1 := by rw [hT₁, finrank_sup_span T hu₁T, hTk]
  have hT₁iso := iso_sup_span (bform Γ) hB T (fun u hu w hw => hTs.bform_eq_zero hu hw) hu₁T'
    (bform_self Γ u₁)
  have hT₁le : T₁ ≤ (bform Γ).orthogonal T₁ := by
    intro w hw
    rw [LinearMap.BilinForm.mem_orthogonal_iff]
    intro u hu
    exact hT₁iso u hu w hw
  have hT₁orth : (bform Γ).orthogonal T₁ = T₁ := by
    symm
    apply Submodule.eq_of_le_of_finrank_eq hT₁le
    have := finrank_add_finrank_orth Γ T₁
    omega
  have hT₁O : T₁ ≤ O := by
    intro w hw
    rw [memO]
    intro t ht
    exact hT₁iso w hw t (Submodule.mem_sup_left ht)
  obtain ⟨z, hzO, hzT₁⟩ : ∃ z ∈ O, z ∉ T₁ := by
    by_contra hcon
    push_neg at hcon
    have := Submodule.finrank_mono (show O ≤ T₁ from hcon)
    omega
  have hzT := (memO z).1 hzO
  have hzu : bform Γ u₁ z = 1 := by
    rcases zmod2_cases' (bform Γ u₁ z) with h0 | h1
    · exfalso
      apply hzT₁
      rw [← hT₁orth, LinearMap.BilinForm.mem_orthogonal_iff]
      intro u hu
      show bform Γ u z = 0
      rw [hB]
      exact orth_sup_span (bform Γ) T hzT (by rw [hB]; exact h0) u hu
    · exact h1
  -- the second singular vector
  obtain ⟨u₂, hu₂O, hq₂, hu₁₂⟩ : ∃ u₂, u₂ ∈ O ∧ qF Γ u₂ = 0 ∧ bform Γ u₁ u₂ = 1 := by
    rcases zmod2_cases' (qF Γ z) with h0 | h1
    · exact ⟨z, hzO, h0, hzu⟩
    · refine ⟨z + u₁, O.add_mem hzO hu₁O, ?_, ?_⟩
      · rw [B905.F2Quad.q_add (qF Γ) z u₁, h1, hq₁, polar_qF, hB, hzu]; decide
      · rw [map_add, hzu, bform_self]; decide
  have hu₂T₁ : u₂ ∉ T₁ := by
    intro h
    have := hT₁iso u₁ (Submodule.mem_sup_right (Submodule.mem_span_singleton_self _)) u₂ h
    rw [hu₁₂] at this
    exact one_ne_zero this
  set W := T₁ ⊔ Submodule.span (ZMod 2) {u₂} with hW
  have hWk : Module.finrank (ZMod 2) W = k + 2 := by rw [hW, finrank_sup_span T₁ hu₂T₁, hT₁k]
  have hWO : W ≤ O := sup_le hT₁O (by
    rw [Submodule.span_le, Set.singleton_subset_iff]; exact hu₂O)
  have hWeq : W = O := Submodule.eq_of_le_of_finrank_eq hWO (by rw [hWk, hOk])
  refine ⟨u₁, u₂, hu₁O, hu₂O, hq₁, hq₂, hu₁₂, fun w hw => ?_⟩
  rw [← hWeq, hW, mem_sup_span_iff] at hw
  rcases hw with h | h
  · rw [hT₁, mem_sup_span_iff] at h
    rcases h with h | h
    · exact Or.inl h
    · exact Or.inr (Or.inl h)
  · rw [hT₁, mem_sup_span_iff] at h
    rcases h with h | h
    · exact Or.inr (Or.inr (Or.inl h))
    · refine Or.inr (Or.inr (Or.inr ?_))
      have e : w + u₂ + u₁ = w + u₁ + u₂ := by abel
      rwa [e] at h

/-- **`X = M^♯/M` is a hyperbolic plane** (deficiency one): with `u₁, u₂` as in `hyperbolic_F2`,
the three nonzero classes of `X` are `u₁, u₂` (singular, `q = 0`) and `u₃ = u₁ + u₂`
(nonsingular, `q = 1`); none of them lies in `T`. -/
theorem defectOne_X_hyperbolic (h8 : 8 ∣ c) (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ}
    (hk : Nat.card {a // L.S a = 1} = 2 ^ k) (hc : c = 2 * k + 2) :
    ∃ u₁ u₂ : Fin c → ZMod 2, u₁ ∈ (bform Γ).orthogonal (R39.toralSub L) ∧
      u₂ ∈ (bform Γ).orthogonal (R39.toralSub L) ∧
      qF Γ u₁ = 0 ∧ qF Γ u₂ = 0 ∧ qF Γ (u₁ + u₂) = 1 ∧
      u₁ ∉ R39.toralSub L ∧ u₂ ∉ R39.toralSub L ∧ u₁ + u₂ ∉ R39.toralSub L ∧
      ∀ w ∈ (bform Γ).orthogonal (R39.toralSub L), w ∈ R39.toralSub L ∨
        w + u₁ ∈ R39.toralSub L ∨ w + u₂ ∈ R39.toralSub L ∨ w + u₁ + u₂ ∈ R39.toralSub L := by
  obtain ⟨u₁, u₂, hu₁O, hu₂O, hq₁, hq₂, hb, hdec⟩ := hyperbolic_F2 Γ L F h8 hT hk hc
  have hTq := totSing_toral Γ L F hT
  have hq₃ : qF Γ (u₁ + u₂) = 1 := by
    rw [B905.F2Quad.q_add (qF Γ) u₁ u₂, hq₁, hq₂, polar_qF, hb]; decide
  have orthT : ∀ w ∈ (bform Γ).orthogonal (R39.toralSub L), ∀ t ∈ R39.toralSub L,
      bform Γ t w = 0 := fun w hw t ht => by
    rw [LinearMap.BilinForm.mem_orthogonal_iff] at hw; exact hw t ht
  refine ⟨u₁, u₂, hu₁O, hu₂O, hq₁, hq₂, hq₃, fun h => ?_, fun h => ?_, fun h => ?_, hdec⟩
  · have := orthT u₂ hu₂O u₁ h; rw [hb] at this; exact one_ne_zero this
  · have := orthT u₁ hu₁O u₂ h; rw [bform_symm, hb] at this; exact one_ne_zero this
  · have := hTq _ h; rw [hq₃] at this; exact one_ne_zero this

end Hyperbolic

end R64
end B905.LatticeL
