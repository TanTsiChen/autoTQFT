import B905L_R73_Level4


/-!
# Round 74 (part 1): the quarter coupling

Setting as in R64–R73: a lifted action `L` all of whose nonzero elements have type zero, the
toral lattice `M = {x : redHom Γ x ∈ τ(K)}`, and for `S_g` and an `S_g`-fixed vector `p` the phase
bit `b_g(p) = bitOf (phase L g p)`. For `v ∈ M` every half-projection `p_g = (v + S_g v)/2` is
integral (R58 `toral_half_exists`).

R64's `coupling_M` says `⟨p_g, p_g⟩ + 2 b_g(p_g) ≡ 0 (mod 4)`, one element at a time. The type-zero
condition on a single toral coset gives nothing beyond this (R57's coset formula with
`u = 2 p_g` reduces to it). The level-4 phenomenon (R72's `LG`) sits one level higher, in the
*quarter projections* `π_{++} v = (1 + S_a)(1 + S_b) v / 4` of `M` for two commuting elements
`a`, `b`.

* **`quarter_norm_identity`** (pure algebra): with `y = p_a + S_b p_a = 2 π_{++} v`,
  `2 (⟨p_a,p_a⟩ + ⟨p_b,p_b⟩ + ⟨p_{a+b},p_{a+b}⟩) = ⟨y, y⟩ + 2 ⟨v, v⟩`.
* **`quarter_coupling`** (the mod-8 identity, target 1):
  `⟨y, y⟩ ≡ 4 (b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b}))  (mod 8)`.
  So the norm of the quarter projection `π_{++} v = y/2` is an integer whose parity is the
  **quarter bit** `B_v(a, b) = b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b})`, the polarisation of the
  function `g ↦ b_g(p_g)`.
* `quarter_coupling_minus`: the same holds for the other component `p_a − S_b p_a = 2 π_{+−} v`.
* `quarter_bit_odd`, `quarter_bit_even`: the bit-lemma form (analogue of R65
  `bit_one_of_congruent_pair`): `⟨y, y⟩ ≢ 0 (mod 8)` iff the quarter bit is odd.
* **`quarter_even_of_stable`**: if a half-projector-stable sublattice `N ⊆ ℤ^c` contains `v ∈ M`,
  the quarter bit of `v` is even for every pair `a, b`.
* **`level2_quarter_even`**: if a level-2 lattice exists (`R73.IsLevelLattice _ _ 2 N`), every
  quarter bit of `2λ` (`λ ∈ ℤ^c`) is even. Contrapositive (**`no_level2_of_quarter_odd`**): one
  odd quarter bit rules out level 2 entirely. This is the bit-level explanation of R72/R73's
  `LG_no_level2` (`B905L_R74_QuarterTest` checks that the quarter bit of `LG` is odd).
-/

open Matrix

namespace B905.LatticeL
namespace R74

open K11 R13 R39 R58 R63 R64

variable {c r : ℕ}

section Quarter

variable (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)

/-- The **quarter bit** `B = b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b})` (as an integer in `0..3`). -/
def qbit (a b : Fin r → ZMod 2) (pa pb pab : Fin c → ℤ) : ℤ :=
  bitOf (phase L a pa) + bitOf (phase L b pb) + bitOf (phase L (a + b) pab)

/-- Toral vectors are singular: `4 ∣ ⟨v, v⟩` for `v ∈ M` (`coupling_M` at `a = 0`). -/
lemma norm_toral_four (hT : ∀ a, a ≠ 0 → TypeZero F a) (v : Fin c → ℤ)
    (hv : redHom Γ v ∈ R39.toralSub L) : (4 : ℤ) ∣ v ⬝ᵥ (Γ.G *ᵥ v) := by
  have h := coupling_M Γ L F hT 0 v v hv (by rw [L.S_zero, Matrix.one_mulVec, two_smul])
  rwa [phase_zero_elem, R58.bitOf_zero', mul_zero, add_zero] at h

/-- `⟨x + S_g x, x + S_g x⟩ = 2⟨x, x⟩ + 2⟨x, S_g x⟩`. -/
lemma norm_add_S (g : Fin r → ZMod 2) (x : Fin c → ℤ) :
    (x + L.S g *ᵥ x) ⬝ᵥ (Γ.G *ᵥ (x + L.S g *ᵥ x)) =
      2 * (x ⬝ᵥ (Γ.G *ᵥ x)) + 2 * (x ⬝ᵥ (Γ.G *ᵥ (L.S g *ᵥ x))) := by
  simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
  rw [R57.inner_S_S Γ L g x x, R57.inner_comm Γ (L.S g *ᵥ x) x]
  ring

lemma norm_two_smul (x : Fin c → ℤ) :
    ((2 : ℤ) • x) ⬝ᵥ (Γ.G *ᵥ ((2 : ℤ) • x)) = 4 * (x ⬝ᵥ (Γ.G *ᵥ x)) := by
  rw [Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
  ring

lemma S_comm_mulVec (a b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    L.S a *ᵥ (L.S b *ᵥ x) = L.S b *ᵥ (L.S a *ᵥ x) := by
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, ← L.S_add, ← L.S_add, add_comm]

lemma S_add_mulVec (a b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    L.S (a + b) *ᵥ x = L.S a *ᵥ (L.S b *ᵥ x) := by
  rw [L.S_add, Matrix.mulVec_mulVec]

/-- **The quarter norm identity.** With `2 p_g = v + S_g v` (`g = a, b, a + b`) and
`y = p_a + S_b p_a`: `2 (⟨p_a,p_a⟩ + ⟨p_b,p_b⟩ + ⟨p_{a+b},p_{a+b}⟩) = ⟨y, y⟩ + 2 ⟨v, v⟩`. -/
theorem quarter_norm_identity (a b : Fin r → ZMod 2) (v pa pb pab : Fin c → ℤ)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    2 * (pa ⬝ᵥ (Γ.G *ᵥ pa) + pb ⬝ᵥ (Γ.G *ᵥ pb) + pab ⬝ᵥ (Γ.G *ᵥ pab)) =
      (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa)) + 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) := by
  set u := v + L.S a *ᵥ v with hu
  have h1 : 4 * (pa ⬝ᵥ (Γ.G *ᵥ pa)) = 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) +
      2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ v))) := by
    rw [← norm_two_smul Γ pa, ← ha, norm_add_S Γ L a v]
  have h2 : 4 * (pb ⬝ᵥ (Γ.G *ᵥ pb)) = 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) +
      2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v))) := by
    rw [← norm_two_smul Γ pb, ← hb, norm_add_S Γ L b v]
  have h3 : 4 * (pab ⬝ᵥ (Γ.G *ᵥ pab)) = 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) +
      2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S (a + b) *ᵥ v))) := by
    rw [← norm_two_smul Γ pab, ← hab, norm_add_S Γ L (a + b) v]
  -- `2 y = u + S_b u`
  have hy : (2 : ℤ) • (pa + L.S b *ᵥ pa) = u + L.S b *ᵥ u := by
    rw [smul_add, ← Matrix.mulVec_smul, ← ha]
  have hu2 : u ⬝ᵥ (Γ.G *ᵥ u) = 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) + 2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ v))) :=
    norm_add_S Γ L a v
  have hcross : u ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ u)) = 2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ v))) +
      2 * (v ⬝ᵥ (Γ.G *ᵥ (L.S (a + b) *ᵥ v))) := by
    rw [hu]
    simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
    rw [S_comm_mulVec Γ L b a v, R57.inner_S_S Γ L a v (L.S b *ᵥ v),
      R58.inner_S_swap Γ L a v (L.S b *ᵥ v), ← S_add_mulVec Γ L a b v]
    ring
  have h4 : 4 * ((pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa))) =
      2 * (u ⬝ᵥ (Γ.G *ᵥ u)) + 2 * (u ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ u))) := by
    rw [← norm_two_smul Γ, hy, norm_add_S Γ L b u]
  have : 4 * (2 * (pa ⬝ᵥ (Γ.G *ᵥ pa) + pb ⬝ᵥ (Γ.G *ᵥ pb) + pab ⬝ᵥ (Γ.G *ᵥ pab))) =
      4 * ((pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa)) + 2 * (v ⬝ᵥ (Γ.G *ᵥ v))) := by
    linear_combination 2 * h1 + 2 * h2 + 2 * h3 - h4 - 2 * hu2 - 2 * hcross
  linarith

/-- **The quarter coupling (mod-8 bit identity).** For `v ∈ M`, commuting `S_a`, `S_b`, the
half-projections `2 p_g = v + S_g v` and `y = p_a + S_b p_a = 2 π_{++} v`:
`⟨y, y⟩ ≡ 4 (b_a(p_a) + b_b(p_b) + b_{a+b}(p_{a+b}))  (mod 8)`. -/
theorem quarter_coupling (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    (8 : ℤ) ∣ (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa)) -
      4 * qbit Γ L a b pa pb pab := by
  obtain ⟨m1, h1⟩ := coupling_M Γ L F hT a v pa hv ha
  obtain ⟨m2, h2⟩ := coupling_M Γ L F hT b v pb hv hb
  obtain ⟨m3, h3⟩ := coupling_M Γ L F hT (a + b) v pab hv hab
  obtain ⟨m0, h0⟩ := norm_toral_four Γ L F hT v hv
  have key := quarter_norm_identity Γ L a b v pa pb pab ha hb hab
  unfold qbit
  exact ⟨m1 + m2 + m3 - m0 - (bitOf (phase L a pa) + bitOf (phase L b pb) +
    bitOf (phase L (a + b) pab)), by linear_combination 2 * h1 + 2 * h2 + 2 * h3 - key - 2 * h0⟩

/-- `⟨y, y⟩ ≡ 0 (mod 4)` for the quarter vector `y`. -/
lemma quarter_norm_four (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    (4 : ℤ) ∣ (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa)) := by
  obtain ⟨m, hm⟩ := quarter_coupling Γ L F hT a b v pa pb pab hv ha hb hab
  exact ⟨2 * m + qbit Γ L a b pa pb pab, by linear_combination hm⟩

/-- **The other quarter component.** With `y' = p_a − S_b p_a = 2 π_{+−} v`, also
`⟨y', y'⟩ ≡ 4 B (mod 8)`: all quarter components of `v` have the same norm parity. -/
theorem quarter_coupling_minus (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    (8 : ℤ) ∣ (pa - L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa - L.S b *ᵥ pa)) -
      4 * qbit Γ L a b pa pb pab := by
  obtain ⟨m, hm⟩ := quarter_coupling Γ L F hT a b v pa pb pab hv ha hb hab
  obtain ⟨m1, h1⟩ := coupling_M Γ L F hT a v pa hv ha
  -- parallelogram law: `⟨y,y⟩ + ⟨y',y'⟩ = 4⟨p_a,p_a⟩`
  have hpar : (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa)) +
      (pa - L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa - L.S b *ᵥ pa)) = 4 * (pa ⬝ᵥ (Γ.G *ᵥ pa)) := by
    simp only [Matrix.mulVec_add, Matrix.mulVec_sub, dotProduct_add, add_dotProduct,
      dotProduct_sub, sub_dotProduct]
    rw [R57.inner_S_S Γ L b pa pa]
    ring
  exact ⟨2 * m1 - bitOf (phase L a pa) - m - qbit Γ L a b pa pb pab,
    by linear_combination hpar + 4 * h1 - hm⟩

/-- **Quarter projections of `M` are integral and pair evenly.** For `v, w ∈ M` with
`2 p_a = v + S_a v`, `2 q_a = w + S_a w`, the quarter vectors `y_v = p_a + S_b p_a = 2 π_{++} v`
and `y_w = q_a + S_b q_a` satisfy `4 ∣ ⟨y_v, y_w⟩`, i.e. `⟨π_{++} v, π_{++} w⟩ ∈ ℤ`. So for two
commuting elements every component `π_{±±}(M)` is an integral lattice, and by
`quarter_coupling` its norm form is odd exactly when some quarter bit is odd. (This is the
`M`-side input for the existence of a level-4 piece on an image of rank 2.) -/
theorem quarter_integral (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v w pa qa : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (hw : redHom Γ w ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hqa : w + L.S a *ᵥ w = (2 : ℤ) • qa) :
    (4 : ℤ) ∣ (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (qa + L.S b *ᵥ qa)) := by
  have hw' : redHom Γ (L.S b *ᵥ w) ∈ R39.toralSub L := R64.S_mem_toral Γ L b w hw
  have h1 := R58.halfProj_toral_mem_dual Γ L F hT a v w pa hv hw ha
  have h2 := R58.halfProj_toral_mem_dual Γ L F hT a v (L.S b *ᵥ w) pa hv hw' ha
  have hpafix : L.S a *ᵥ pa = pa := R58.half_fixed Γ L a v pa ha
  -- `⟨p_a, q_a⟩ = ⟨p_a, w⟩`
  have e1 : 2 * (pa ⬝ᵥ (Γ.G *ᵥ qa)) = 2 * (pa ⬝ᵥ (Γ.G *ᵥ w)) := by
    have : pa ⬝ᵥ (Γ.G *ᵥ ((2 : ℤ) • qa)) = 2 * (pa ⬝ᵥ (Γ.G *ᵥ qa)) := by
      rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
    rw [← this, ← hqa, Matrix.mulVec_add, dotProduct_add, ← R58.inner_S_swap Γ L a pa w,
      hpafix]
    ring
  -- `⟨p_a, S_b q_a⟩ = ⟨p_a, S_b w⟩`
  have e2 : 2 * (pa ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ qa))) = 2 * (pa ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ w))) := by
    have : pa ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ ((2 : ℤ) • qa))) = 2 * (pa ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ qa))) := by
      rw [Matrix.mulVec_smul, Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
    rw [← this, ← hqa, Matrix.mulVec_add, S_comm_mulVec Γ L b a w, Matrix.mulVec_add,
      dotProduct_add, ← R58.inner_S_swap Γ L a pa (L.S b *ᵥ w), hpafix]
    ring
  have e3 : (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (qa + L.S b *ᵥ qa)) =
      2 * (pa ⬝ᵥ (Γ.G *ᵥ qa)) + 2 * (pa ⬝ᵥ (Γ.G *ᵥ (L.S b *ᵥ qa))) := by
    simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
    rw [R57.inner_S_S Γ L b pa qa, R58.inner_S_swap Γ L b pa qa]
    ring
  obtain ⟨t1, ht1⟩ := h1
  obtain ⟨t2, ht2⟩ := h2
  rw [e3, e1, e2, ht1, ht2]
  exact ⟨t1 + t2, by ring⟩

/-- **Quarter bit lemma, odd case** (the level-4 analogue of R65's
`bit_one_of_congruent_pair`): if the quarter vector has norm `≢ 0 (mod 8)` then the quarter bit
is odd. -/
theorem quarter_bit_odd (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab)
    (h8 : ¬ (8 : ℤ) ∣ (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa))) :
    ¬ (2 : ℤ) ∣ qbit Γ L a b pa pb pab := by
  rintro ⟨t, ht⟩
  obtain ⟨m, hm⟩ := quarter_coupling Γ L F hT a b v pa pb pab hv ha hb hab
  exact h8 ⟨m + t, by linear_combination hm + 4 * ht⟩

/-- **Quarter bit lemma, even case**: if the quarter vector has norm `≡ 0 (mod 8)` then the
quarter bit is even. -/
theorem quarter_bit_even (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab)
    (h8 : (8 : ℤ) ∣ (pa + L.S b *ᵥ pa) ⬝ᵥ (Γ.G *ᵥ (pa + L.S b *ᵥ pa))) :
    (2 : ℤ) ∣ qbit Γ L a b pa pb pab := by
  obtain ⟨m, hm⟩ := quarter_coupling Γ L F hT a b v pa pb pab hv ha hb hab
  obtain ⟨n, hn⟩ := h8
  exact ⟨n - m, by omega⟩

/-- **Stable lattices see only even quarter bits.** If `N ⊆ ℤ^c` is half-projector stable and
contains `v ∈ M`, then for all `a, b` the quarter bit of `v` is even (the quarter vector
`y = 2 π_{++} v` lies in `2N ⊆ 2ℤ^c`, so `⟨y, y⟩ = 4⟨z, z⟩ ≡ 0 (mod 8)`). -/
theorem quarter_even_of_stable (hT : ∀ a, a ≠ 0 → TypeZero F a) (N : Submodule ℤ (Fin c → ℤ))
    (hproj : ∀ a, ∀ x ∈ N, ∃ w ∈ N, x + L.S a *ᵥ x = (2 : ℤ) • w) (a b : Fin r → ZMod 2)
    (v pa pb pab : Fin c → ℤ) (hv : redHom Γ v ∈ R39.toralSub L) (hvN : v ∈ N)
    (ha : v + L.S a *ᵥ v = (2 : ℤ) • pa) (hb : v + L.S b *ᵥ v = (2 : ℤ) • pb)
    (hab : v + L.S (a + b) *ᵥ v = (2 : ℤ) • pab) :
    (2 : ℤ) ∣ qbit Γ L a b pa pb pab := by
  apply quarter_bit_even Γ L F hT a b v pa pb pab hv ha hb hab
  obtain ⟨w, hwN, hwe⟩ := hproj a v hvN
  have hw : w = pa := R58.vec_cancel_two (hwe.symm.trans ha)
  subst hw
  obtain ⟨z, -, hze⟩ := hproj b w hwN
  rw [hze, norm_two_smul]
  obtain ⟨t, ht⟩ := R58.two_dvd_norm Γ z
  exact ⟨t, by rw [ht]; ring⟩

/-- **A level-2 lattice forces even quarter bits on `2ℤ^c`.** If `N` is a level-2 lattice
(`R73.IsLevelLattice _ _ 2 N`), then for every `λ ∈ ℤ^c` and all `a, b` the quarter bit of
`v = 2λ` (with `p_g = (1 + S_g) λ`) is even. -/
theorem level2_quarter_even (hT : ∀ a, a ≠ 0 → TypeZero F a) (N : Submodule ℤ (Fin c → ℤ))
    (hN : R73.IsLevelLattice Γ.G L.S 2 N) (a b : Fin r → ZMod 2) (lam : Fin c → ℤ) :
    (2 : ℤ) ∣ qbit Γ L a b (lam + L.S a *ᵥ lam) (lam + L.S b *ᵥ lam)
      (lam + L.S (a + b) *ᵥ lam) := by
  obtain ⟨hN2, hidx, hproj⟩ := hN
  have h2 : (2 : ℤ) • lam ∈ N := by
    have := R73.smul_mem_of_scaled_unimodular Γ 2 (by norm_num) N hN2 hidx lam
    exact_mod_cast this
  have hg : ∀ g, (2 : ℤ) • lam + L.S g *ᵥ ((2 : ℤ) • lam) = (2 : ℤ) • (lam + L.S g *ᵥ lam) := by
    intro g; rw [Matrix.mulVec_smul, smul_add]
  exact quarter_even_of_stable Γ L F hT N hproj a b ((2 : ℤ) • lam) _ _ _
    (by rw [redHom_two_smul]; exact (R39.toralSub L).zero_mem) h2 (hg a) (hg b) (hg (a + b))

/-- **One odd quarter bit rules out level 2.** -/
theorem no_level2_of_quarter_odd (hT : ∀ a, a ≠ 0 → TypeZero F a) (a b : Fin r → ZMod 2)
    (lam : Fin c → ℤ)
    (hodd : ¬ (2 : ℤ) ∣ qbit Γ L a b (lam + L.S a *ᵥ lam) (lam + L.S b *ᵥ lam)
      (lam + L.S (a + b) *ᵥ lam)) (N : Submodule ℤ (Fin c → ℤ)) :
    ¬ R73.IsLevelLattice Γ.G L.S 2 N :=
  fun hN => hodd (level2_quarter_even Γ L F hT N hN a b lam)

end Quarter

end R74
end B905.LatticeL
