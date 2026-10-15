import InductionGram

/-!
# The induction Gram matrix of a rank-one extension (route eq. (1), (2))

`gramRHS c e = ∑_i ∑_m N_{c i}^m N_{i* m}^e = [F I(S_c) : S_e]` (`gram_list`). For a rank-one
extension `X ⊗ X = ∑_{c ∈ K} d_c c + κ X`, with `A^K_{c,e} = ∑_{i ∈ K} [i* ⊗ c ⊗ i : e]`:

* `gramRHS_KK`: `gramRHS c e = A^K_{c,e} + d_c d_e` for `c, e ∈ K`;
* `gramRHS_KX`: `gramRHS c X = κ d_c` for `c ∈ K`;
* `gramRHS_XX`: `gramRHS X X = 2N + κ²`;
* `AK_of_comm`: for a commutative pointed `K` (`K₀(K) = ℤ[G]`, `G` abelian),
  `A^K_{c,e} = N δ_{c e}`; hence `gramRHS c e = N δ_{c e} + 1` (`gramRHS_pointed_comm`).

`CentreDataEven.IsGram D` says that the multiplicities `D.mult z c = [F Z : S_c]` satisfy the
Gram identity; `gram_KK`, `gram_KX`, `gram_XX`, `gram_pointed_comm` and `sum_a_le_pointed_comm`
(`∑_Z a_Z ≤ N (N + 1)`, route eq. (3)) are its consequences.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι]

namespace FusionRingData

variable (R : FusionRingData ι)

/-- `[F I(S_c) : S_e]` computed in the fusion ring: `∑_i ∑_m N_{c i}^m N_{i* m}^e`. -/
def gramRHS (c e : ι) : ℕ := ∑ i, ∑ m, R.N c i m * R.N (R.dual i) m e

/-- `A^K_{c,e} = ∑_{i ≠ X} ∑_m N_{c i}^m N_{i* m}^e = ∑_{i ∈ K} [i* ⊗ c ⊗ i : e]`. -/
def AK (X c e : ι) : ℕ := ∑ i ∈ univ.erase X, ∑ m, R.N c i m * R.N (R.dual i) m e

end FusionRingData

namespace FusionRingData.IsRankOneExtension

variable {R : FusionRingData ι} {X : ι} (h : R.IsRankOneExtension X)

include h

omit h in
theorem rankOneN_eq_card (hpt : ∀ c, c ≠ X → R.N X X c = 1) :
    R.rankOneN X = (univ.erase X).card := by
  rw [FusionRingData.rankOneN, Finset.card_eq_sum_ones]
  exact Finset.sum_congr rfl fun c hc => by rw [hpt c (Finset.ne_of_mem_erase hc)]; norm_num

theorem N_K_K_X {c i : ι} (hc : c ≠ X) (hi : i ≠ X) : R.N c i X = 0 :=
  h.isSubring_compl.N_eq_zero_of_not_mem hc hi (fun h' => h' rfl)

theorem dual_ne {i : ι} (hi : i ≠ X) : R.dual i ≠ X := fun hd => hi ((h.dual_eq_X_iff i).1 hd)

theorem coeff_dual (c : ι) : R.N X X (R.dual c) = R.N X X c := by
  rw [R.dual_anti_mult X X c, h.self_dual]

theorem gramRHS_split (c e : ι) :
    R.gramRHS c e = R.AK X c e + ∑ m, R.N c X m * R.N X m e := by
  rw [FusionRingData.gramRHS, FusionRingData.AK,
    ← Finset.sum_erase_add univ _ (mem_univ X), h.self_dual]

/-- **`[F I(c) : e] = A^K_{c,e} + d_c d_e`** for `c, e ∈ K`. -/
theorem gramRHS_KK {c : ι} (hc : c ≠ X) (e : ι) :
    R.gramRHS c e = R.AK X c e + R.N X X c * R.N X X e := by
  rw [h.gramRHS_split, Finset.sum_eq_single X]
  · rw [h.absorb_left c hc X, if_pos rfl]
  · intro m _ hm
    rw [h.absorb_left c hc m, if_neg hm, zero_mul]
  · simp

/-- **`[F I(c) : X] = κ d_c`** for `c ∈ K`. -/
theorem gramRHS_KX {c : ι} (hc : c ≠ X) :
    R.gramRHS c X = R.rankOneKappa X * R.N X X c := by
  rw [h.gramRHS_split]
  have hAK : R.AK X c X = 0 := by
    refine Finset.sum_eq_zero fun i hi => Finset.sum_eq_zero fun m _ => ?_
    have hiX := Finset.ne_of_mem_erase hi
    by_cases hm : m = X
    · subst hm; rw [h.N_K_K_X hc hiX, zero_mul]
    · rw [h.N_K_K_X (h.dual_ne hiX) hm, mul_zero]
  rw [hAK, zero_add, Finset.sum_eq_single X]
  · rw [h.absorb_left_coeff c, FusionRingData.rankOneKappa, mul_comm]
  · intro m _ hm
    rw [h.absorb_left c hc m, if_neg hm, zero_mul]
  · simp

/-- **`[F I(X) : X] = 2N + κ²`.** -/
theorem gramRHS_XX :
    R.gramRHS X X = 2 * R.rankOneN X + R.rankOneKappa X ^ 2 := by
  rw [h.gramRHS_split]
  have hAK : R.AK X X X = R.rankOneN X := by
    rw [FusionRingData.AK, FusionRingData.rankOneN]
    refine Finset.sum_congr rfl fun i hi => ?_
    have hiX := Finset.ne_of_mem_erase hi
    rw [Finset.sum_eq_single X]
    · rw [h.absorb_right_coeff i, h.absorb_left_coeff (R.dual i), h.coeff_dual, sq]
    · intro m _ hm
      rw [h.absorb_right i hiX m, if_neg hm, zero_mul]
    · simp
  have hX : ∑ m, R.N X X m * R.N X m X = R.rankOneN X + R.rankOneKappa X ^ 2 := by
    rw [← Finset.sum_erase_add univ _ (mem_univ X), FusionRingData.rankOneN,
      FusionRingData.rankOneKappa]
    congr 1
    · refine Finset.sum_congr rfl fun m _ => ?_
      rw [h.absorb_right_coeff m, sq]
    · rw [sq]
  rw [hAK, hX]
  ring

/-- **Abelian pointed `K`: `A^K_{c,e} = N δ_{c e}`.** Hypotheses: `K` commutative, and
`i* ⊗ i = 1` for `i ∈ K` (pointedness; see
`SphericalRealization.N_dual_self_of_pointed`). -/
theorem AK_of_comm (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m)
    (hinv : ∀ i, i ≠ X → ∀ m, R.N (R.dual i) i m = if m = R.unit then 1 else 0)
    {c e : ι} (hc : c ≠ X) :
    R.AK X c e = if c = e then R.rankOneN X else 0 := by
  have hterm : ∀ i ∈ univ.erase X,
      ∑ m, R.N c i m * R.N (R.dual i) m e = if c = e then 1 else 0 := by
    intro i hi
    have hiX := Finset.ne_of_mem_erase hi
    have h1 := R.assoc (R.dual i) c i e
    have h2 := R.assoc c (R.dual i) i e
    rw [← h1]
    simp only [hcomm (R.dual i) c _ (h.dual_ne hiX) hc]
    rw [h2]
    simp only [hinv i hiX, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', mem_univ, if_true]
    rw [R.unit_right]
  rw [FusionRingData.AK, Finset.sum_congr rfl hterm, Finset.sum_const, smul_eq_mul,
    ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]
  split_ifs <;> simp

/-- **Route eq. (2): `[F I(c) : e] = N δ_{c e} + 1`** for abelian pointed `K`. -/
theorem gramRHS_pointed_comm (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m)
    (hinv : ∀ i, i ≠ X → ∀ m, R.N (R.dual i) i m = if m = R.unit then 1 else 0)
    {c e : ι} (hc : c ≠ X) (he : e ≠ X) :
    R.gramRHS c e = (if c = e then R.rankOneN X else 0) + 1 := by
  rw [h.gramRHS_KK hc e, h.AK_of_comm hpt hcomm hinv hc, hpt c hc, hpt e he]

end FusionRingData.IsRankOneExtension

namespace SphericalRealization

variable {R : FusionRingData ι} {X : ι}

/-- In a spherical realization with pointed integral part, `i* ⊗ i = 1` for `i ∈ K`. -/
theorem N_dual_self_of_pointed (E : SphericalRealization R) (h : R.IsRankOneExtension X) (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (i : ι) (hi : i ≠ X) (m : ι) : R.N (R.dual i) i m = if m = R.unit then 1 else 0 := by
  have hdi := h.dual_ne hi
  have hmul := E.dimS_mul (R.dual i) i
  rw [E.dimS_eq_coeff h _ hdi, E.dimS_eq_coeff h _ hi, hpt _ hdi, hpt _ hi,
    ← Finset.sum_erase_add univ _ (mem_univ X), h.N_K_K_X hdi hi] at hmul
  have hsum : ∑ k ∈ univ.erase X, (R.N (R.dual i) i k : ℂ) * E.dimS k =
      ((∑ k ∈ univ.erase X, R.N (R.dual i) i k : ℕ) : ℂ) := by
    push_cast
    refine Finset.sum_congr rfl fun k hk => ?_
    rw [E.dimS_eq_coeff h _ (Finset.ne_of_mem_erase hk), hpt _ (Finset.ne_of_mem_erase hk)]
    simp
  rw [hsum] at hmul
  have hnat : ∑ k ∈ univ.erase X, R.N (R.dual i) i k = 1 := by
    have : ((∑ k ∈ univ.erase X, R.N (R.dual i) i k : ℕ) : ℂ) = 1 := by
      simpa using hmul.symm
    exact_mod_cast this
  have hu : R.N (R.dual i) i R.unit = 1 := by
    rw [R.pairing, R.dual_dual, if_pos rfl]
  have huX : R.unit ∈ univ.erase X := Finset.mem_erase.mpr ⟨h.ne_unit.symm, mem_univ _⟩
  rw [← Finset.add_sum_erase _ _ huX, hu] at hnat
  have hzero : ∀ k ∈ (univ.erase X).erase R.unit, R.N (R.dual i) i k = 0 :=
    Finset.sum_eq_zero_iff.mp (by omega)
  by_cases hm : m = R.unit
  · rw [if_pos hm, hm, hu]
  · rw [if_neg hm]
    by_cases hmX : m = X
    · rw [hmX, h.N_K_K_X hdi hi]
    · exact hzero m (Finset.mem_erase.mpr ⟨hm, Finset.mem_erase.mpr ⟨hmX, mem_univ _⟩⟩)

end SphericalRealization

namespace CentreDataEven

variable {R : FusionRingData ι} {E : SphericalRealization R} {X : ι} (D : CentreDataEven E X)

/-- The multiplicities `D.mult z c = [F Z : S_c]` satisfy the induction Gram identity
`∑_Z [F Z : c] [F Z : e] = [F I(S_c) : S_e]`. -/
def IsGram : Prop := ∀ c e, ∑ z, D.mult z c * D.mult z e = R.gramRHS c e

variable {D}

/-- `U^T U = A^K + d d^T` on `K`. -/
theorem gram_KK (hD : D.IsGram) (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) (e : ι) : ∑ z, D.mult z c * D.mult z e = R.AK X c e + R.N X X c * R.N X X e := by
  rw [hD, h.gramRHS_KK hc e]

/-- `U^T b = κ d`. -/
theorem gram_KX (hD : D.IsGram) (h : R.IsRankOneExtension X) {c : ι} (hc : c ≠ X) :
    ∑ z, D.mult z c * D.mult z X = R.rankOneKappa X * R.N X X c := by
  rw [hD, h.gramRHS_KX hc]

/-- `b^T b = 2N + κ²`. -/
theorem gram_XX (hD : D.IsGram) (h : R.IsRankOneExtension X) :
    ∑ z, D.mult z X * D.mult z X = 2 * R.rankOneN X + R.rankOneKappa X ^ 2 := by
  rw [hD, h.gramRHS_XX]

/-- **Route eq. (2)**: for abelian pointed `K`, `U^T U = N I + J`. -/
theorem gram_pointed_comm (hD : D.IsGram) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m) {c e : ι} (hc : c ≠ X)
    (he : e ≠ X) :
    ∑ z, D.mult z c * D.mult z e = (if c = e then R.rankOneN X else 0) + 1 := by
  rw [hD, h.gramRHS_pointed_comm hpt hcomm (SphericalRealization.N_dual_self_of_pointed E h hpt) hc he]

/-- **Route eq. (3)**: for abelian pointed `K`, `∑_Z a_Z ≤ N (N + 1)`, where
`a_Z = ∑_{c ∈ K} [F Z : c]`. -/
theorem sum_a_le_pointed_comm (hD : D.IsGram) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m) :
    ∑ z, ∑ c ∈ univ.erase X, D.mult z c ≤ R.rankOneN X * (R.rankOneN X + 1) := by
  calc ∑ z, ∑ c ∈ univ.erase X, D.mult z c
      ≤ ∑ z, ∑ c ∈ univ.erase X, D.mult z c * D.mult z c :=
        Finset.sum_le_sum fun z _ => Finset.sum_le_sum fun c _ => Nat.le_mul_self _
    _ = ∑ c ∈ univ.erase X, ∑ z, D.mult z c * D.mult z c := Finset.sum_comm
    _ = ∑ c ∈ univ.erase X, (R.rankOneN X + 1) := by
        refine Finset.sum_congr rfl fun c hc => ?_
        have hcX := Finset.ne_of_mem_erase hc
        rw [gram_pointed_comm hD h hpt hcomm hcX hcX, if_pos rfl]
    _ = R.rankOneN X * (R.rankOneN X + 1) := by
        rw [Finset.sum_const, smul_eq_mul, ← FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt]

end CentreDataEven

end AutoTQFT
