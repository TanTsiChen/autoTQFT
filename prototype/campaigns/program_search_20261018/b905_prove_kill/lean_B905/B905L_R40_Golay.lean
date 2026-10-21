import B905L_R39_A1
import B905L_R40_Core

/-!
# Round 40: the diagonal case on `N(A1²⁴)` — Golay instance and the model bound `r ≤ 15`

Instantiates the generic bound `finrank_le_finrank_Dsp_add` of `B905L_R40_Core.lean` with the
extended Golay code (minimum weight 8, `golay_minWeight`), and derives the model-level diagonal
bound `r ≤ 15`.

Model (see `B905L_R40_REPORT.md`): a diagonal elementary abelian group `A` is, after
conjugation, a subgroup of `Q₈²⁴ / C` (`C` = Golay code). Its image in `V4²⁴` is a subspace `X`,
its central part is `A₀ / C` with `C ≤ A₀ ≤ 𝔽₂²⁴`, and `r = dim X + dim A₀ - 12`. The elements
are the pairs `(x, μ x + a)` (`x ∈ X`, `a ∈ A₀`); the order-2 condition says `sv x ∈ C`, and the
type of `(x, m)` is `|sv x| / 4 + |m \ supp x|  (mod 2)` (`typ`).
-/

open Module Finset
open B905.LatticeL.R39

namespace B905.R40

/-- The Golay encoding map `cw` is linear. -/
def cwLin : (Fin 12 → ZMod 2) →ₗ[ZMod 2] (Fin 24 → ZMod 2) where
  toFun := cw
  map_add' v w := by
    funext i; simp only [cw, Pi.add_apply, mul_add, Finset.sum_add_distrib]
  map_smul' c v := by
    funext i
    simp only [cw, Pi.smul_apply, smul_eq_mul, RingHom.id_apply, Finset.mul_sum]
    exact Finset.sum_congr rfl fun j _ => by ring

/-- The extended binary Golay code `C ≤ 𝔽₂²⁴`. -/
def golayCode : Submodule (ZMod 2) (Fin 24 → ZMod 2) := LinearMap.range cwLin

lemma golay_systematic : ∀ i j : Fin 12,
    ((a1B (Fin.castAdd 12 i) (Fin.castAdd 12 j) : ℤ) : ZMod 2) = if i = j then 1 else 0 := by
  decide +kernel

lemma cw_castAdd (v : Fin 12 → ZMod 2) (i : Fin 12) : cw v (Fin.castAdd 12 i) = v i := by
  simp only [cw, golay_systematic, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq,
    Finset.mem_univ, if_true]

lemma cwLin_injective : Function.Injective cwLin := by
  intro v w h
  funext i
  have := congrFun h (Fin.castAdd 12 i)
  simpa [cwLin, cw_castAdd] using this

/-- `dim C = 12`. -/
lemma finrank_golayCode : finrank (ZMod 2) golayCode = 12 := by
  unfold golayCode
  rw [LinearMap.finrank_range_of_inj cwLin_injective, Module.finrank_fin_fun]

/-- Nonzero Golay codewords have weight at least 8. -/
lemma golayCode_wt {d : Fin 24 → ZMod 2} (hd : d ∈ golayCode) (h0 : d ≠ 0) : 8 ≤ wt d := by
  obtain ⟨v, rfl⟩ := hd
  have hv : v ≠ 0 := by rintro rfl; exact h0 (map_zero cwLin)
  exact golay_minWeight v hv

/-- **Diagonal bound, code form.** If all support vectors of `X ≤ V4²⁴` are Golay codewords, then
`dim X ≤ dim (span of the supports) + 3`. -/
theorem golay_diag_bound (X : Submodule (ZMod 2) (Fin 24 → V4))
    (hX : ∀ x ∈ X, sv x ∈ golayCode) :
    finrank (ZMod 2) X ≤ finrank (ZMod 2) (Dsp X) + 3 := by
  have hD : Dsp X ≤ golayCode := by
    apply Submodule.span_le.2
    rintro _ ⟨x, hx, rfl⟩
    exact hX x hx
  have h := finrank_le_finrank_Dsp_add X (w₀ := 8) (by norm_num)
    (fun d hd h0 => golayCode_wt (hD hd) h0)
  simpa using h

/-- **Diagonal bound, linear form.** If all support vectors of `X` are Golay codewords and `A₀`
is orthogonal to all of them, then `dim X + dim A₀ ≤ 27`. -/
theorem golay_diag_finrank_add_le (X : Submodule (ZMod 2) (Fin 24 → V4))
    (hX : ∀ x ∈ X, sv x ∈ golayCode) (A₀ : Submodule (ZMod 2) (Fin 24 → ZMod 2))
    (hA : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 27 := by
  have h1 := golay_diag_bound X hX
  have h2 : A₀ ≤ Lsp X := fun a ha => mem_Lsp.2 (hA a ha)
  have h3 := Submodule.finrank_mono h2
  have h4 := finrank_Dsp_add_Lsp (X := X)
  simp only [Fintype.card_fin] at h4
  omega

/-- The type (mod 2) of a model element `(x, m)` of `Q₈²⁴ / C`:
`|supp x| / 4 + |m \ supp x|`. -/
def typ (x : Fin 24 → V4) (m : Fin 24 → ZMod 2) : ZMod 2 :=
  ((wt (sv x) / 4 : ℕ) : ZMod 2) + ∑ i, (1 + sv x i) * m i

lemma typ_add (x : Fin 24 → V4) (m a : Fin 24 → ZMod 2) :
    typ x (m + a) = typ x m + (∑ i, a i + a ⬝ᵥ sv x) := by
  simp only [typ, Pi.add_apply, mul_add, Finset.sum_add_distrib, dotProduct, add_mul, one_mul]
  rw [show ∑ i, sv x i * a i = ∑ i, a i * sv x i from
    Finset.sum_congr rfl fun i _ => mul_comm _ _]
  ring

/-- Type zero of all elements forces `A₀ ⊥ sv x`. -/
lemma orth_of_typeZero (x : Fin 24 → V4) (μ0 μx a : Fin 24 → ZMod 2)
    (h00 : typ 0 μ0 = 0) (h0a : typ 0 (μ0 + a) = 0) (hx0 : typ x μx = 0)
    (hxa : typ x (μx + a) = 0) : a ⬝ᵥ sv x = 0 := by
  rw [typ_add] at h0a hxa
  rw [h00, zero_add, sv_zero, dotProduct_zero, add_zero] at h0a
  rw [hx0, zero_add, h0a, zero_add] at hxa
  exact hxa

/-- **Model diagonal bound `r ≤ 15`.** Let `X ≤ V4²⁴` and `C ≤ A₀ ≤ 𝔽₂²⁴` describe a diagonal
elementary abelian group with elements `(x, μ x + a)` (`x ∈ X`, `a ∈ A₀`): every element has
order dividing 2 (`sv x ∈ C`) and type zero. Then `r = dim X + dim A₀ - dim C ≤ 15`. -/
theorem model_diag_rank_le_15 (X : Submodule (ZMod 2) (Fin 24 → V4))
    (A₀ : Submodule (ZMod 2) (Fin 24 → ZMod 2)) (hC : golayCode ≤ A₀)
    (hord : ∀ x ∈ X, sv x ∈ golayCode) (μ : (Fin 24 → V4) → (Fin 24 → ZMod 2))
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typ x (μ x + a) = 0) :
    finrank (ZMod 2) X + (finrank (ZMod 2) A₀ - finrank (ZMod 2) golayCode) ≤ 15 := by
  have hA : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0 := by
    intro a ha x hx
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    have hx0 := htyp x hx 0 A₀.zero_mem
    have hxa := htyp x hx a ha
    rw [add_zero] at h00 hx0
    exact orth_of_typeZero x (μ 0) (μ x) a h00 h0a hx0 hxa
  have h := golay_diag_finrank_add_le X hord A₀ hA
  have h2 := Submodule.finrank_mono hC
  rw [finrank_golayCode] at h2 ⊢
  omega


/-! ### Sharpness: the trio construction attains `r = 15` -/

/-- The block (octad) of each coordinate for the trio `O₀ ⊔ O₁ ⊔ O₂ = Fin 24`. -/
def blk : Fin 24 → Fin 3 :=
  ![0, 2, 1, 1, 2, 1, 1, 2, 2, 2, 2, 2, 0, 0, 1, 1, 1, 0, 0, 0, 1, 0, 2, 0]

/-- Golay messages of the three octads. -/
def trioMsg : Fin 3 → Fin 12 → ZMod 2 :=
  ![![1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], ![0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0],
    ![0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1]]

lemma trio_octads : ∀ j : Fin 3, ∀ i : Fin 24,
    cw (trioMsg j) i = if blk i = j then 1 else 0 := by decide +kernel

/-- Representatives of the blocks. -/
def blkRep : Fin 3 → Fin 24 := ![0, 2, 1]

lemma blk_rep : ∀ j : Fin 3, blk (blkRep j) = j := by decide

/-- Vectors constant on each octad of the trio. -/
def trioEmb : (Fin 3 → V4) →ₗ[ZMod 2] (Fin 24 → V4) where
  toFun u i := u (blk i)
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

/-- Sums over the three octads. -/
def trioChk : (Fin 24 → ZMod 2) →ₗ[ZMod 2] (Fin 3 → ZMod 2) where
  toFun a j := ∑ i ∈ univ.filter (fun i => blk i = j), a i
  map_add' a b := by funext j; simp [Finset.sum_add_distrib]
  map_smul' c a := by funext j; simp [Finset.mul_sum]

/-- The image `X` of the trio group in `V4²⁴` (dimension 6). -/
def trioX : Submodule (ZMod 2) (Fin 24 → V4) := LinearMap.range trioEmb

/-- The central part `A₀` of the trio group (dimension 21). -/
def trioA : Submodule (ZMod 2) (Fin 24 → ZMod 2) := LinearMap.ker trioChk

lemma finrank_trioX : finrank (ZMod 2) trioX = 6 := by
  have hinj : Function.Injective trioEmb := by
    intro u w h
    funext j
    have := congrFun h (blkRep j)
    simpa [trioEmb, blk_rep] using this
  unfold trioX
  rw [LinearMap.finrank_range_of_inj hinj, Module.finrank_pi_fintype]
  simp

lemma finrank_trioA : finrank (ZMod 2) trioA = 21 := by
  have hsurj : Function.Surjective trioChk := by
    intro t
    refine ⟨fun i => if i = blkRep (blk i) then t (blk i) else 0, ?_⟩
    funext j
    simp only [trioChk, LinearMap.coe_mk, AddHom.coe_mk]
    rw [Finset.sum_eq_single (blkRep j)]
    · simp [blk_rep]
    · intro i hi hne
      simp only [mem_filter, mem_univ, true_and] at hi
      subst hi
      simp [hne]
    · intro h; exact absurd (by simp [blk_rep]) h
  have h := LinearMap.finrank_range_add_finrank_ker trioChk
  rw [LinearMap.range_eq_top.2 hsurj, finrank_top, Module.finrank_fin_fun,
    Module.finrank_fin_fun] at h
  unfold trioA
  omega

lemma trio_sv (u : Fin 3 → V4) :
    sv (trioEmb u) = ∑ j, qv (u j) • cw (trioMsg j) := by
  funext i
  simp only [sv, trioEmb, LinearMap.coe_mk, AddHom.coe_mk, Finset.sum_apply, Pi.smul_apply,
    trio_octads, smul_eq_mul, mul_ite, mul_one, mul_zero]
  rw [Finset.sum_ite_eq]; simp

lemma trio_golay_le : golayCode ≤ trioA := by
  have h : trioChk ∘ₗ cwLin = 0 := by
    apply LinearMap.pi_ext
    intro k x
    revert k x
    decide +kernel
  rintro _ ⟨v, rfl⟩
  show trioChk (cwLin v) = 0
  rw [← LinearMap.comp_apply, h, LinearMap.zero_apply]

lemma trio_wt : ∀ u : Fin 3 → V4, ((wt (sv (trioEmb u)) / 4 : ℕ) : ZMod 2) = 0 := by
  decide +kernel

lemma trio_typ (u : Fin 3 → V4) {a : Fin 24 → ZMod 2} (ha : a ∈ trioA) :
    typ (trioEmb u) a = 0 := by
  have ha' : ∀ j, ∑ i ∈ univ.filter (fun i => blk i = j), a i = 0 := fun j => congrFun ha j
  unfold typ
  rw [trio_wt, zero_add, ← Finset.sum_fiberwise univ blk]
  refine Finset.sum_eq_zero fun j _ => ?_
  have : ∀ i ∈ univ.filter (fun i => blk i = j),
      (1 + sv (trioEmb u) i) * a i = (1 + qv (u j)) * a i := by
    intro i hi
    simp only [mem_filter, mem_univ, true_and] at hi
    simp [sv, trioEmb, hi]
  rw [Finset.sum_congr rfl this, ← Finset.mul_sum, ha' j, mul_zero]

/-- **Sharpness of the model diagonal bound.** The trio construction (three disjoint octads)
satisfies all hypotheses of `model_diag_rank_le_15` with `r = 6 + 21 - 12 = 15`. -/
theorem model_diag_trio_sharp :
    golayCode ≤ trioA ∧ (∀ x ∈ trioX, sv x ∈ golayCode) ∧
    (∀ x ∈ trioX, ∀ a ∈ trioA, typ x ((0 : (Fin 24 → V4) → Fin 24 → ZMod 2) x + a) = 0) ∧
    finrank (ZMod 2) trioX + (finrank (ZMod 2) trioA - finrank (ZMod 2) golayCode) = 15 := by
  refine ⟨trio_golay_le, ?_, ?_, ?_⟩
  · rintro _ ⟨u, rfl⟩
    rw [trio_sv]
    exact Submodule.sum_mem _ fun j _ => Submodule.smul_mem _ _ ⟨trioMsg j, rfl⟩
  · rintro _ ⟨u, rfl⟩ a ha
    rw [Pi.zero_apply, zero_add]
    exact trio_typ u ha
  · rw [finrank_trioX, finrank_trioA, finrank_golayCode]

end B905.R40
