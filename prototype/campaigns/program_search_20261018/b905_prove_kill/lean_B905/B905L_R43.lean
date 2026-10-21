import B905L_R41

open Module Finset Matrix
open B905.R40

namespace B905.R43

/-! ## Part 1: the diagonal model `Q₈ⁿ / C` for an arbitrary length `n` -/

section Generic
variable {n : ℕ}

/-- The model type of `(x, m)`: `|supp x| / 4 + |m \ supp x|  (mod 2)` (Round 40 `typ`, any
length). -/
def typN (x : Fin n → V4) (m : Fin n → ZMod 2) : ZMod 2 :=
  ((wt (sv x) / 4 : ℕ) : ZMod 2) + ∑ i, (1 + sv x i) * m i

/-- The cocycle of the section `(p, q) ↦ i^p j^q` of `Q₈ → V₄`:
`i^p j^q · i^p' j^q' = (-1)^{bet} i^{p+p'} j^{q+q'}`. -/
def bet (u v : V4) : ZMod 2 := u.1 * v.1 + u.2 * v.2 + u.2 * v.1

/-- Coordinatewise cocycle. -/
def betV (x y : Fin n → V4) : Fin n → ZMod 2 := fun i => bet (x i) (y i)

lemma typN_add (x : Fin n → V4) (m a : Fin n → ZMod 2) :
    typN x (m + a) = typN x m + (∑ i, a i + a ⬝ᵥ sv x) := by
  simp only [typN, Pi.add_apply, mul_add, Finset.sum_add_distrib, dotProduct, add_mul, one_mul]
  rw [show ∑ i, sv x i * a i = ∑ i, a i * sv x i from
    Finset.sum_congr rfl fun i _ => mul_comm _ _]
  ring

/-- Type zero of `(0, μ₀)`, `(0, μ₀ + a)`, `(x, μₓ)`, `(x, μₓ + a)` forces `a ⊥ sv x`. -/
lemma orth_of_typeZeroN (x : Fin n → V4) (μ0 μx a : Fin n → ZMod 2)
    (h00 : typN 0 μ0 = 0) (h0a : typN 0 (μ0 + a) = 0) (hx0 : typN x μx = 0)
    (hxa : typN x (μx + a) = 0) : a ⬝ᵥ sv x = 0 := by
  rw [typN_add] at h0a hxa
  rw [h00, zero_add, sv_zero, dotProduct_zero, add_zero] at h0a
  rw [hx0, zero_add, h0a, zero_add] at hxa
  exact hxa

/-- Type zero of the central elements forces `a ⊥ 1`. -/
lemma one_orth_of_typeZeroN (μ0 a : Fin n → ZMod 2) (h00 : typN 0 μ0 = 0)
    (h0a : typN 0 (μ0 + a) = 0) : a ⬝ᵥ (1 : Fin n → ZMod 2) = 0 := by
  rw [typN_add, h00, zero_add, sv_zero, dotProduct_zero, add_zero] at h0a
  simpa [dotProduct] using h0a

/-- **Generic model bound (support bound + central bound).**  Let `C` be a code all of whose
nonzero words have weight `≥ w₀ > 0`, and let `X ≤ V₄ⁿ`, `C ≤ A₀ ≤ 𝔽₂ⁿ` describe a diagonal
group with elements `(x, μ x + a)`, all of order dividing 2 (`sv x ∈ C`) and of type zero.
Then `dim X + dim A₀ ≤ n + n / w₀`. -/
theorem model_diag_finrank_le (C : Submodule (ZMod 2) (Fin n → ZMod 2)) {w₀ : ℕ} (hw0 : 0 < w₀)
    (hC : ∀ d ∈ C, d ≠ 0 → w₀ ≤ wt d)
    (X : Submodule (ZMod 2) (Fin n → V4)) (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2))
    (hord : ∀ x ∈ X, sv x ∈ C) (μ : (Fin n → V4) → (Fin n → ZMod 2))
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ n + n / w₀ := by
  have hD : Dsp X ≤ C := by
    apply Submodule.span_le.2
    rintro _ ⟨x, hx, rfl⟩
    exact hord x hx
  have h1 := finrank_le_finrank_Dsp_add X hw0 (fun d hd h0 => hC d (hD hd) h0)
  have hX : ∀ a ∈ A₀, ∀ x ∈ X, a ⬝ᵥ sv x = 0 := by
    intro a ha x hx
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    have hx0 := htyp x hx 0 A₀.zero_mem
    have hxa := htyp x hx a ha
    rw [add_zero] at h00 hx0
    exact orth_of_typeZeroN x (μ 0) (μ x) a h00 h0a hx0 hxa
  have h1' : ∀ a ∈ A₀, a ⬝ᵥ (1 : Fin n → ZMod 2) = 0 := by
    intro a ha
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    rw [add_zero] at h00
    exact one_orth_of_typeZeroN (μ 0) a h00 h0a
  have h2 := B905.R41.central_bound X A₀ ⊤ le_top hX h1'
  have h3 : finrank (ZMod 2) (Dsp X) ≤ finrank (ZMod 2) ↥(Dsp X ⊔
      Submodule.span (ZMod 2) {(1 : Fin n → ZMod 2)} ⊔ B905.R40.dotB.orthogonal ⊤) :=
    Submodule.finrank_mono (le_trans le_sup_left le_sup_left)
  simp only [Fintype.card_fin] at h1
  omega

/-- **Complementary pairs need weight `≡ 0 (mod 8)`.**  In a type-zero diagonal group (group law
`μ (x + y) ≡ μ x + μ y + betV x y (mod A₀)`), if `x`, `y`, `x + y` all have the same support `w`
and `4 ∣ |w|`, then `8 ∣ |w|`. -/
theorem eight_dvd_of_complementary (X : Submodule (ZMod 2) (Fin n → V4))
    (A₀ : Submodule (ZMod 2) (Fin n → ZMod 2)) (μ : (Fin n → V4) → (Fin n → ZMod 2))
    (hμ : ∀ x ∈ X, ∀ y ∈ X, μ (x + y) - μ x - μ y - betV x y ∈ A₀)
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0)
    {x y : Fin n → V4} (hx : x ∈ X) (hy : y ∈ X) (hxy : sv x = sv y) (hxy' : sv (x + y) = sv x)
    (h4 : 4 ∣ wt (sv x)) : 8 ∣ wt (sv x) := by
  set w := sv x with hw
  obtain ⟨a, ha, hae⟩ : ∃ a ∈ A₀, μ (x + y) = μ x + μ y + betV x y + a :=
    ⟨_, hμ x hx y hy, by abel⟩
  have hX : ∀ a ∈ A₀, ∀ z ∈ X, a ⬝ᵥ sv z = 0 := by
    intro a ha z hz
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    have hx0 := htyp z hz 0 A₀.zero_mem
    have hxa := htyp z hz a ha
    rw [add_zero] at h00 hx0
    exact orth_of_typeZeroN z (μ 0) (μ z) a h00 h0a hx0 hxa
  have h1 : a ⬝ᵥ (1 : Fin n → ZMod 2) = 0 := by
    have h00 := htyp 0 X.zero_mem 0 A₀.zero_mem
    have h0a := htyp 0 X.zero_mem a ha
    rw [add_zero] at h00
    exact one_orth_of_typeZeroN (μ 0) a h00 h0a
  have hA : ∑ i, (1 + w i) * a i = 0 := by
    have h2 := hX a ha (x + y) (X.add_mem hx hy)
    rw [hxy'] at h2
    have : ∑ i, (1 + w i) * a i = a ⬝ᵥ (1 : Fin n → ZMod 2) + a ⬝ᵥ w := by
      simp only [dotProduct, Pi.one_apply, mul_one, ← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [this, h1, h2, add_zero]
  have hB : ∑ i, (1 + w i) * betV x y i = 0 := by
    refine Finset.sum_eq_zero fun i _ => ?_
    have key : ∀ u v : V4, (1 + qv u) * bet u v = 0 := by decide
    exact key (x i) (y i)
  have tx := htyp x hx 0 A₀.zero_mem
  have ty := htyp y hy 0 A₀.zero_mem
  have txy := htyp (x + y) (X.add_mem hx hy) 0 A₀.zero_mem
  rw [add_zero] at tx ty txy
  rw [hae] at txy
  unfold typN at tx ty txy
  rw [hxy'] at txy
  rw [← hxy] at ty
  simp only [Pi.add_apply, mul_add, Finset.sum_add_distrib] at txy
  rw [hA, hB, add_zero, add_zero] at txy
  have hsum : ((wt w / 4 : ℕ) : ZMod 2) = 0 := by
    have e : ((wt w / 4 : ℕ) : ZMod 2) =
        (((wt w / 4 : ℕ) : ZMod 2) + ∑ i, (1 + w i) * μ x i) +
        (((wt w / 4 : ℕ) : ZMod 2) + ∑ i, (1 + w i) * μ y i) +
        (((wt w / 4 : ℕ) : ZMod 2) + (∑ i, (1 + w i) * μ x i + ∑ i, (1 + w i) * μ y i)) := by
      have two : ∀ z : ZMod 2, z + z = 0 := by decide
      have : ((wt w / 4 : ℕ) : ZMod 2) + ((wt w / 4 : ℕ) : ZMod 2) = 0 := two _
      linear_combination (exp := 1) (-1 : ZMod 2) * this - (two (∑ i, (1 + w i) * μ x i)) -
        (two (∑ i, (1 + w i) * μ y i))
    rw [e, tx, ty, txy]; simp
  rw [ZMod.natCast_eq_zero_iff_even] at hsum
  obtain ⟨k, hk⟩ := h4
  rw [hk, Nat.mul_div_cancel_left _ (by norm_num)] at hsum
  obtain ⟨j, hj⟩ := hsum
  exact ⟨j, by omega⟩

/-- **Length 32, minimum weight 4** (the frame codes of `L1`, `L2`, `L3`):
`dim X + dim A₀ ≤ 40`, i.e. the crude model bound `r = dim X + dim A₀ - 16 ≤ 24`. -/
theorem model_diag_finrank_le_32 (C : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hC : ∀ d ∈ C, d ≠ 0 → 4 ≤ wt d)
    (X : Submodule (ZMod 2) (Fin 32 → V4)) (A₀ : Submodule (ZMod 2) (Fin 32 → ZMod 2))
    (hord : ∀ x ∈ X, sv x ∈ C) (μ : (Fin 32 → V4) → (Fin 32 → ZMod 2))
    (htyp : ∀ x ∈ X, ∀ a ∈ A₀, typN x (μ x + a) = 0) :
    finrank (ZMod 2) X + finrank (ZMod 2) A₀ ≤ 40 :=
  model_diag_finrank_le C (by norm_num) hC X A₀ hord μ htyp

end Generic

/-! ## Part 2: the type function is not quadratic

In the model `Q₈ⁿ`, elements are pairs `(x, m)` with product
`(x, m) · (y, m') = (x + y, m + m' + betV x y)`.  We exhibit three
elements of `Q₈³²` (whose supports lie in the `L1` frame code — checked by the accompanying
script, not in Lean) whose type vanishes on every generator and
every pair product but equals `1` on the triple product: type zero can **not** be certified by
checking generators and pairs only. -/

section Witness

/-- Element of `V₄³²` from two bitmasks. -/
def vOfBits (a b : ℕ) : Fin 32 → V4 :=
  fun i => (if a.testBit i then 1 else 0, if b.testBit i then 1 else 0)

/-- Element of `𝔽₂³²` from a bitmask. -/
def mOfBits (m : ℕ) : Fin 32 → ZMod 2 := fun i => if m.testBit i then 1 else 0

/-- The product in the model. -/
def qmul (g h : (Fin 32 → V4) × (Fin 32 → ZMod 2)) : (Fin 32 → V4) × (Fin 32 → ZMod 2) :=
  (g.1 + h.1, g.2 + h.2 + betV g.1 h.1)

def wg1 : (Fin 32 → V4) × (Fin 32 → ZMod 2) := (vOfBits 0x941000 0xe82000, mOfBits 0x810)
def wg2 : (Fin 32 → V4) × (Fin 32 → ZMod 2) := (vOfBits 0x3d 0xc016, mOfBits 0x4400020)
def wg3 : (Fin 32 → V4) × (Fin 32 → ZMod 2) := (vOfBits 0x4009c 0x800e8, mOfBits 0x22000201)

/-- Type of a model element. -/
def tyQ (g : (Fin 32 → V4) × (Fin 32 → ZMod 2)) : ZMod 2 := typN g.1 g.2

theorem tyQ_wg1 : tyQ wg1 = 0 := by decide +kernel
theorem tyQ_wg2 : tyQ wg2 = 0 := by decide +kernel
theorem tyQ_wg3 : tyQ wg3 = 0 := by decide +kernel
theorem tyQ_wg12 : tyQ (qmul wg1 wg2) = 0 := by decide +kernel
theorem tyQ_wg13 : tyQ (qmul wg1 wg3) = 0 := by decide +kernel
theorem tyQ_wg23 : tyQ (qmul wg2 wg3) = 0 := by decide +kernel
theorem tyQ_wg123 : tyQ (qmul (qmul wg1 wg2) wg3) = 1 := by decide +kernel

/-- **The type function is not determined by generators and pairs.** -/
theorem type_not_quadratic :
    ∃ g₁ g₂ g₃ : (Fin 32 → V4) × (Fin 32 → ZMod 2),
      tyQ g₁ = 0 ∧ tyQ g₂ = 0 ∧ tyQ g₃ = 0 ∧ tyQ (qmul g₁ g₂) = 0 ∧ tyQ (qmul g₁ g₃) = 0 ∧
      tyQ (qmul g₂ g₃) = 0 ∧ tyQ (qmul (qmul g₁ g₂) g₃) = 1 :=
  ⟨wg1, wg2, wg3, tyQ_wg1, tyQ_wg2, tyQ_wg3, tyQ_wg12, tyQ_wg13, tyQ_wg23, tyQ_wg123⟩

end Witness

end B905.R43
