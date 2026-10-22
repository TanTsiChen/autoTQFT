import B905L_R58_E8Example


/-!
# Round 60 (part A): the eigen-split `Λ ⊇ Λ^{S_a} ⊕ Λ^{−S_a}` of a lifted action

For a lifted action `L` (any integral Gram matrix `G`) and an image element `a`, put
`Λ⁺ = Λ^{S_a} = {x : S_a x = x}` and `Λ⁻ = Λ^{−S_a} = {x : S_a x = −x}`.

* `split_S_comm`, `split_S_sq`: the `S_b` commute and are involutions.
* `S_mem_plusLat`, `S_mem_minusLat`: every `S_b` preserves `Λ⁺` and `Λ⁻`.
* `two_smul_split`: `2x = (x + S_a x) + (x − S_a x)` with the two summands in `Λ⁺`, `Λ⁻`;
  `plusLat_inf_minusLat`: `Λ⁺ ∩ Λ⁻ = 0`.  So `Λ / (Λ⁺ ⊕ Λ⁻)` has exponent `2`.
* **Image ranks of the restricted actions.**
  * `card_imgP_mul_two_le`: if `S_a ≠ 1`, the image of the group on `Λ⁺` has at most half as many
    elements as the image `{S_b}` on `Λ` (so `e₊ ≤ e − 1`).
  * `resM_mul_Sa`, `neg_mem_imgM`: on `Λ⁻`, `S_b S_a` restricts to `−(S_b|Λ⁻)`; the restricted
    image contains `−1`.  `card_imgM_le`: `e₋ ≤ e`.  `card_projM_mul_two_le`: the restricted image
    **modulo `±1`** has at most half as many elements (`e₋ − 1 ≤ e − 1` projectively).
  `card_imgM_mul_two_le_of_trivial`: the plain image rank on `Λ⁻` drops if some `S_b ≠ 1` acts
  trivially on `Λ⁻`.  In general it need **not** drop: see `B905L_R60_Obstruction.lean`.
* **Restricted lifted actions** (`PhaseAction`, `restrictAction`).  On any sublattice with a
  `ℤ`-basis `V` that is preserved by all `S_b` (e.g. `Λ⁺` with `V = F.U a`, or `Λ⁻`), the group
  acts by integral isometries `R_b` of `H = Vᵀ G V` with `V R_b = S_b V`, and the phase functions
  `φ'_b(y) = φ_b(V y)` satisfy the cocycle law `φ'_{b+b'}(y) = φ'_{b'}(y) + φ'_b(R_{b'} y)` and are
  quadratic with polar `2^r · yᵀ(Vᵀ D_b V) z`.  This is a lifted action of `F₂^r` in
  phase-function form, possibly non-faithful.
* `restrict_plus_self`: on `Λ⁺` the element `a` itself acts by `R_a = 1` with phase
  `φ'_a(y) = 2^r (y · b_a)`: it is the toral element with the bits `b_a`.
  `restrict_minus_self`: on `Λ⁻` it acts by `R_a = −1`.
* `typeZero_split_iff`: type zero of `a` says exactly that the conformal weight of the toral
  restriction to `Λ⁺` (`2·shiftNorm/16`) cancels the weight `(c − d_a)/16` of the `−1` on the moved
  part, modulo `½`.
-/

open Matrix

namespace B905.LatticeL
namespace R60

open K11

variable {c r : ℕ}

section Generic

/-- If an involution `σ` without fixed points preserves `T` and `f`, then every fibre of `f` on
`T` has at least two elements, so `2 · |f(T)| ≤ |T|`. -/
theorem two_mul_card_image_le {α β : Type*} [DecidableEq α] [DecidableEq β] (T : Finset α)
    (f : α → β) (σ : α → α) (hT : ∀ x ∈ T, σ x ∈ T) (hne : ∀ x ∈ T, σ x ≠ x)
    (hf : ∀ x ∈ T, f (σ x) = f x) : 2 * (T.image f).card ≤ T.card := by
  rw [Finset.card_eq_sum_card_image f T]
  have h2 : 2 * (T.image f).card = ∑ _y ∈ T.image f, 2 := by
    rw [Finset.sum_const, smul_eq_mul, mul_comm]
  rw [h2]
  apply Finset.sum_le_sum
  intro y hy
  obtain ⟨x, hx, rfl⟩ := Finset.mem_image.1 hy
  have hsub : ({x, σ x} : Finset α) ⊆ T.filter (fun z => f z = f x) := by
    intro z hz
    rw [Finset.mem_insert, Finset.mem_singleton] at hz
    rcases hz with rfl | rfl
    · exact Finset.mem_filter.2 ⟨hx, rfl⟩
    · exact Finset.mem_filter.2 ⟨hT x hx, hf x hx⟩
  calc 2 = ({x, σ x} : Finset α).card := (Finset.card_pair (hne x hx).symm).symm
    _ ≤ _ := Finset.card_le_card hsub

end Generic

section Split

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

theorem split_S_comm (a b : Fin r → ZMod 2) : L.S a * L.S b = L.S b * L.S a := by
  rw [← L.S_add, ← L.S_add, add_comm]

theorem split_S_sq (a : Fin r → ZMod 2) : L.S a * L.S a = 1 := by
  rw [← L.S_add, add_self_fun, L.S_zero]

theorem split_S_S (a : Fin r → ZMod 2) (x : Fin c → ℤ) : L.S a *ᵥ (L.S a *ᵥ x) = x := by
  rw [Matrix.mulVec_mulVec, split_S_sq, Matrix.one_mulVec]

/-- `Λ⁺ = Λ^{S_a}`. -/
def plusLat (a : Fin r → ZMod 2) : AddSubgroup (Fin c → ℤ) where
  carrier := {x | L.S a *ᵥ x = x}
  zero_mem' := Matrix.mulVec_zero _
  add_mem' := by
    intro x y hx hy
    simp only [Set.mem_setOf_eq] at *
    rw [Matrix.mulVec_add, hx, hy]
  neg_mem' := by
    intro x hx
    simp only [Set.mem_setOf_eq] at *
    rw [Matrix.mulVec_neg, hx]

/-- `Λ⁻ = Λ^{−S_a}`. -/
def minusLat (a : Fin r → ZMod 2) : AddSubgroup (Fin c → ℤ) where
  carrier := {x | L.S a *ᵥ x = -x}
  zero_mem' := by simp
  add_mem' := by
    intro x y hx hy
    simp only [Set.mem_setOf_eq] at *
    rw [Matrix.mulVec_add, hx, hy, neg_add]
  neg_mem' := by
    intro x hx
    simp only [Set.mem_setOf_eq] at *
    rw [Matrix.mulVec_neg, hx]

theorem mem_plusLat {a : Fin r → ZMod 2} {x : Fin c → ℤ} :
    x ∈ plusLat L a ↔ L.S a *ᵥ x = x := Iff.rfl

theorem mem_minusLat {a : Fin r → ZMod 2} {x : Fin c → ℤ} :
    x ∈ minusLat L a ↔ L.S a *ᵥ x = -x := Iff.rfl

theorem S_mem_plusLat (a b : Fin r → ZMod 2) {x : Fin c → ℤ} (hx : x ∈ plusLat L a) :
    L.S b *ᵥ x ∈ plusLat L a := by
  rw [mem_plusLat] at *
  rw [Matrix.mulVec_mulVec, split_S_comm, ← Matrix.mulVec_mulVec, hx]

theorem S_mem_minusLat (a b : Fin r → ZMod 2) {x : Fin c → ℤ} (hx : x ∈ minusLat L a) :
    L.S b *ᵥ x ∈ minusLat L a := by
  rw [mem_minusLat] at *
  rw [Matrix.mulVec_mulVec, split_S_comm, ← Matrix.mulVec_mulVec, hx, Matrix.mulVec_neg]

/-- **Glue exponent 2.** `2x = (x + S_a x) + (x − S_a x)` with `x + S_a x ∈ Λ⁺`,
`x − S_a x ∈ Λ⁻`. -/
theorem two_smul_split (a : Fin r → ZMod 2) (x : Fin c → ℤ) :
    (2 : ℤ) • x = (x + L.S a *ᵥ x) + (x - L.S a *ᵥ x) ∧
      x + L.S a *ᵥ x ∈ plusLat L a ∧ x - L.S a *ᵥ x ∈ minusLat L a := by
  refine ⟨by rw [two_smul]; abel, ?_, ?_⟩
  · rw [mem_plusLat, Matrix.mulVec_add, split_S_S, add_comm]
  · rw [mem_minusLat, Matrix.mulVec_sub, split_S_S, neg_sub]

theorem plusLat_inf_minusLat (a : Fin r → ZMod 2) {x : Fin c → ℤ} (hp : x ∈ plusLat L a)
    (hm : x ∈ minusLat L a) : x = 0 := by
  rw [mem_plusLat] at hp
  rw [mem_minusLat, hp] at hm
  funext i
  have := congrFun hm i
  simp only [Pi.neg_apply, Pi.zero_apply] at this ⊢
  omega

/-! ### Image ranks of the restricted actions -/

/-- The restriction of `S_b` to `Λ⁺`. -/
def resP (a b : Fin r → ZMod 2) : plusLat L a → (Fin c → ℤ) := fun x => L.S b *ᵥ (x : Fin c → ℤ)

/-- The restriction of `S_b` to `Λ⁻`. -/
def resM (a b : Fin r → ZMod 2) : minusLat L a → (Fin c → ℤ) := fun x => L.S b *ᵥ (x : Fin c → ℤ)

open Classical in
/-- The image `{S_b}` of the group on `Λ` (its cardinality is `2^e`). -/
noncomputable def imgS : Finset (Matrix (Fin c) (Fin c) ℤ) := Finset.univ.image L.S

open Classical in
/-- The image of the group acting on `Λ⁺`. -/
noncomputable def imgP (a : Fin r → ZMod 2) : Finset (plusLat L a → (Fin c → ℤ)) :=
  Finset.univ.image (resP L a)

open Classical in
/-- The image of the group acting on `Λ⁻`. -/
noncomputable def imgM (a : Fin r → ZMod 2) : Finset (minusLat L a → (Fin c → ℤ)) :=
  Finset.univ.image (resM L a)

open Classical in
/-- The image of the group acting on `Λ⁻`, modulo `±1`. -/
noncomputable def projM (a : Fin r → ZMod 2) : Finset (Set (minusLat L a → (Fin c → ℤ))) :=
  Finset.univ.image (fun b => ({resM L a b, -resM L a b} : Set (minusLat L a → (Fin c → ℤ))))

theorem card_imgS : (imgS L).card = Nat.card (Set.range L.S) := by
  classical
  rw [imgS, Nat.card_eq_card_toFinset, Set.toFinset_range]

theorem S_mul_Sa_ne (a b : Fin r → ZMod 2) (ha : L.S a ≠ 1) : L.S b * L.S a ≠ L.S b := by
  intro h
  apply ha
  have := congrArg (fun M => L.S b * M) h
  try simp only at this
  rwa [← Matrix.mul_assoc, split_S_sq, Matrix.one_mul] at this

/-- **`e₊ ≤ e − 1`.** -/
theorem card_imgP_mul_two_le (a : Fin r → ZMod 2) (ha : L.S a ≠ 1) :
    2 * (imgP L a).card ≤ (imgS L).card := by
  classical
  let f : Matrix (Fin c) (Fin c) ℤ → (plusLat L a → (Fin c → ℤ)) :=
    fun M x => M *ᵥ (x : Fin c → ℤ)
  have himg : imgP L a = (imgS L).image f := by
    rw [imgP, imgS, Finset.image_image]
    rfl
  rw [himg]
  refine two_mul_card_image_le _ f (fun M => M * L.S a) ?_ ?_ ?_
  · intro M hM
    obtain ⟨b, -, rfl⟩ := Finset.mem_image.1 hM
    exact Finset.mem_image.2 ⟨b + a, Finset.mem_univ _, L.S_add b a⟩
  · intro M hM
    obtain ⟨b, -, rfl⟩ := Finset.mem_image.1 hM
    exact S_mul_Sa_ne L a b ha
  · intro M _
    funext x
    show (M * L.S a) *ᵥ (x : Fin c → ℤ) = M *ᵥ (x : Fin c → ℤ)
    rw [← Matrix.mulVec_mulVec, (mem_plusLat L).1 x.2]

theorem resM_mul_Sa (a b : Fin r → ZMod 2) (x : minusLat L a) :
    (L.S b * L.S a) *ᵥ (x : Fin c → ℤ) = -(resM L a b x) := by
  rw [← Matrix.mulVec_mulVec, (mem_minusLat L).1 x.2, Matrix.mulVec_neg]
  rfl

/-- On `Λ⁻` the restricted image contains `−1` (the restriction of `S_a`). -/
theorem neg_mem_imgM (a : Fin r → ZMod 2) :
    (fun x : minusLat L a => -(x : Fin c → ℤ)) ∈ imgM L a := by
  classical
  refine Finset.mem_image.2 ⟨a, Finset.mem_univ _, ?_⟩
  funext x
  exact (mem_minusLat L).1 x.2

/-- **`e₋ ≤ e`.** -/
theorem card_imgM_le (a : Fin r → ZMod 2) : (imgM L a).card ≤ (imgS L).card := by
  classical
  have himg : imgM L a = (imgS L).image (fun M (x : minusLat L a) => M *ᵥ (x : Fin c → ℤ)) := by
    rw [imgM, imgS, Finset.image_image]
    rfl
  rw [himg]
  exact Finset.card_image_le

/-- **Projective drop on `Λ⁻`**: modulo `±1` the restricted image has at most `2^{e−1}`
elements. -/
theorem card_projM_mul_two_le (a : Fin r → ZMod 2) (ha : L.S a ≠ 1) :
    2 * (projM L a).card ≤ (imgS L).card := by
  classical
  let f : Matrix (Fin c) (Fin c) ℤ → Set (minusLat L a → (Fin c → ℤ)) :=
    fun M => {fun x : minusLat L a => M *ᵥ (x : Fin c → ℤ),
      -(fun x : minusLat L a => M *ᵥ (x : Fin c → ℤ))}
  have himg : projM L a = (imgS L).image f := by
    rw [projM, imgS, Finset.image_image]
    rfl
  rw [himg]
  refine two_mul_card_image_le _ f (fun M => M * L.S a) ?_ ?_ ?_
  · intro M hM
    obtain ⟨b, -, rfl⟩ := Finset.mem_image.1 hM
    exact Finset.mem_image.2 ⟨b + a, Finset.mem_univ _, L.S_add b a⟩
  · intro M hM
    obtain ⟨b, -, rfl⟩ := Finset.mem_image.1 hM
    exact S_mul_Sa_ne L a b ha
  · intro M _
    have e : (fun x : minusLat L a => (M * L.S a) *ᵥ (x : Fin c → ℤ)) =
        -(fun x : minusLat L a => M *ᵥ (x : Fin c → ℤ)) := by
      funext x
      rw [← Matrix.mulVec_mulVec, (mem_minusLat L).1 x.2, Matrix.mulVec_neg]
      rfl
    simp only [f]
    rw [e, neg_neg, Set.pair_comm]

/-- **When the image rank does drop on `Λ⁻`**: if some `b` with `S_b ≠ 1` acts trivially on
`Λ⁻ = Λ^{−S_a}`, then `2 · |image on Λ⁻| ≤ |image on Λ|`, i.e. `e₋ ≤ e − 1`. -/
theorem card_imgM_mul_two_le_of_trivial (a b : Fin r → ZMod 2) (hb : L.S b ≠ 1)
    (htriv : ∀ x ∈ minusLat L a, L.S b *ᵥ x = x) :
    2 * (imgM L a).card ≤ (imgS L).card := by
  classical
  let f : Matrix (Fin c) (Fin c) ℤ → (minusLat L a → (Fin c → ℤ)) :=
    fun M x => M *ᵥ (x : Fin c → ℤ)
  have himg : imgM L a = (imgS L).image f := by
    rw [imgM, imgS, Finset.image_image]
    rfl
  rw [himg]
  refine two_mul_card_image_le _ f (fun M => M * L.S b) ?_ ?_ ?_
  · intro M hM
    obtain ⟨b', -, rfl⟩ := Finset.mem_image.1 hM
    exact Finset.mem_image.2 ⟨b' + b, Finset.mem_univ _, L.S_add b' b⟩
  · intro M hM
    obtain ⟨b', -, rfl⟩ := Finset.mem_image.1 hM
    exact S_mul_Sa_ne L b b' hb
  · intro M _
    funext x
    show (M * L.S b) *ᵥ (x : Fin c → ℤ) = M *ᵥ (x : Fin c → ℤ)
    rw [← Matrix.mulVec_mulVec, htriv x x.2]

end Split

/-! ### Restricted lifted actions in phase-function form -/

/-- A (possibly non-faithful) **lifted action of `F₂^r` in phase-function form** on the lattice
with Gram matrix `H`: integral isometries `R_a` forming a representation, and phase functions
`φ_a : ℤ^m → ℤ/2^{r+1}` which are quadratic with polar `2^r · yᵀ B_a z` and satisfy the cocycle
law `φ_{a+b}(y) = φ_b(y) + φ_a(R_b y)`. -/
structure PhaseAction {m : ℕ} (H : Matrix (Fin m) (Fin m) ℤ) (r : ℕ) where
  R : (Fin r → ZMod 2) → Matrix (Fin m) (Fin m) ℤ
  φ : (Fin r → ZMod 2) → (Fin m → ℤ) → ZMod (2 ^ (r + 1))
  B : (Fin r → ZMod 2) → Matrix (Fin m) (Fin m) ℤ
  R_zero : R 0 = 1
  R_add : ∀ a b, R (a + b) = R a * R b
  isometry : ∀ a, (R a)ᵀ * H * R a = H
  φ_zero : ∀ y, φ 0 y = 0
  φ_polar : ∀ a y z, φ a (y + z) = φ a y + φ a z + 2 ^ r * (((y ⬝ᵥ (B a *ᵥ z) : ℤ)) :
    ZMod (2 ^ (r + 1)))
  cocycle : ∀ a b y, φ (a + b) y = φ b y + φ a (R b *ᵥ y)

section Restrict

/-- Hypotheses on a basis `V` of an `S`-invariant sublattice. -/
structure InvBasis {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (m : ℕ) where
  V : Matrix (Fin c) (Fin m) ℤ
  inv : ∀ b (y : Fin m → ℤ), ∃ y', V *ᵥ y' = L.S b *ᵥ (V *ᵥ y)
  indep : Function.Injective V.mulVec

variable {Γ : GramData c} {L : LiftedAction Γ.G r}

/-- The restricted matrix `R_b`, defined by `V R_b = S_b V`. -/
noncomputable def resMat {m : ℕ} (W : InvBasis L m) (b : Fin r → ZMod 2) :
    Matrix (Fin m) (Fin m) ℤ :=
  Matrix.of fun i j => (W.inv b (Pi.single j 1)).choose i

theorem V_resMat {m : ℕ} (W : InvBasis L m) (b : Fin r → ZMod 2) :
    W.V * resMat W b = L.S b * W.V := by
  ext i j
  have h := congrFun (W.inv b (Pi.single j 1)).choose_spec i
  have e1 : (W.V * resMat W b) i j = (W.V *ᵥ (W.inv b (Pi.single j 1)).choose) i := by
    simp only [Matrix.mul_apply, Matrix.mulVec, dotProduct, resMat, Matrix.of_apply]
  have e2 : (L.S b * W.V) i j = (L.S b *ᵥ (W.V *ᵥ Pi.single j 1)) i := by
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_single_one]; rfl
  rw [e1, e2, h]

theorem V_resMat_vec {m : ℕ} (W : InvBasis L m) (b : Fin r → ZMod 2) (y : Fin m → ℤ) :
    W.V *ᵥ (resMat W b *ᵥ y) = L.S b *ᵥ (W.V *ᵥ y) := by
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, V_resMat]

theorem resMat_eq_of {m : ℕ} (W : InvBasis L m) (M N : Matrix (Fin m) (Fin m) ℤ)
    (h : W.V * M = W.V * N) : M = N := by
  ext i j
  have : W.V *ᵥ (M *ᵥ Pi.single j 1) = W.V *ᵥ (N *ᵥ Pi.single j 1) := by
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, h]
  have := congrFun (W.indep this) i
  rwa [Matrix.mulVec_single_one, Matrix.mulVec_single_one] at this

/-- **The restricted lifted action** on an invariant sublattice with basis `V`: Gram matrix
`H = Vᵀ G V`, matrices `R_b` with `V R_b = S_b V`, phases `φ'_b(y) = φ_b(V y)`. -/
noncomputable def restrictAction {m : ℕ} (W : InvBasis L m) :
    PhaseAction (W.Vᵀ * Γ.G * W.V) r where
  R := resMat W
  φ := fun b y => phase L b (W.V *ᵥ y)
  B := fun b => W.Vᵀ * Dmat Γ.G (L.S b) * W.V
  R_zero := by
    apply resMat_eq_of W
    rw [V_resMat, L.S_zero, Matrix.one_mul, Matrix.mul_one]
  R_add := by
    intro a b
    apply resMat_eq_of W
    rw [V_resMat, L.S_add, ← Matrix.mul_assoc, Matrix.mul_assoc (L.S a), ← V_resMat W b,
      ← Matrix.mul_assoc, ← V_resMat W a, Matrix.mul_assoc]
  isometry := by
    intro a
    have h := L.isometry a
    calc (resMat W a)ᵀ * (W.Vᵀ * Γ.G * W.V) * resMat W a
        = (W.V * resMat W a)ᵀ * Γ.G * (W.V * resMat W a) := by
          rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = W.Vᵀ * ((L.S a)ᵀ * Γ.G * L.S a) * W.V := by
          rw [V_resMat, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = W.Vᵀ * Γ.G * W.V := by rw [h, Matrix.mul_assoc]
  φ_zero := by
    intro y
    exact phase_zero_elem L _
  φ_polar := by
    intro a y z
    have key : (W.V *ᵥ y) ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ (W.V *ᵥ z)) =
        y ⬝ᵥ ((W.Vᵀ * Dmat Γ.G (L.S a) * W.V) *ᵥ z) := by
      rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec y W.Vᵀ,
        Matrix.vecMul_transpose]
    rw [Matrix.mulVec_add, phase_add Γ L, key]
  cocycle := by
    intro a b y
    show phase L (a + b) (W.V *ᵥ y) = phase L b (W.V *ᵥ y) + phase L a (W.V *ᵥ (resMat W b *ᵥ y))
    rw [phase_cocycle Γ L a b, V_resMat_vec]

/-- On `Λ⁺` (basis `F.U a`), the element `a` itself acts by `R_a = 1` with phase
`φ'_a(y) = 2^r (y · b_a)`: it restricts to the toral element with the bits `b_a`. -/
theorem restrict_plus_self (F : FixedData L) (a : Fin r → ZMod 2) (W : InvBasis L (F.d a))
    (hW : W.V = F.U a) :
    (restrictAction W).R a = 1 ∧ ∀ y, (restrictAction W).φ a y =
      2 ^ r * (((y ⬝ᵥ (fun j => ((F.b a j).val : ℤ)) : ℤ)) : ZMod (2 ^ (r + 1))) := by
  refine ⟨?_, fun y => ?_⟩
  · apply resMat_eq_of W
    show W.V * resMat W a = W.V * 1
    rw [V_resMat, Matrix.mul_one, hW]
    have h := F.U_fixed a
    rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at h
    exact h
  · show phase L a (W.V *ᵥ y) = _
    rw [hW, phase_U Γ L F a y]

/-- On `Λ⁻` the element `a` itself acts by `R_a = −1`. -/
theorem restrict_minus_self {m : ℕ} (a : Fin r → ZMod 2) (W : InvBasis L m)
    (hW : ∀ y, W.V *ᵥ y ∈ minusLat L a) : (restrictAction W).R a = -1 := by
  apply resMat_eq_of W
  rw [show (restrictAction W).R a = resMat W a from rfl, V_resMat, Matrix.mul_neg,
    Matrix.mul_one]
  ext i j
  have h := congrFun (hW (Pi.single j 1)) i
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_single_one] at h
  rw [Matrix.mulVec_single_one] at h
  simpa [Matrix.col_apply] using h

/-- The fixed basis `F.U a` is an invariant basis (of `Λ⁺`). -/
theorem plus_invBasis (F : FixedData L) (a : Fin r → ZMod 2) :
    ∃ W : InvBasis L (F.d a), W.V = F.U a := by
  have hfix : ∀ y, F.U a *ᵥ y ∈ plusLat L a := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [mem_plusLat, Matrix.mulVec_mulVec]
    exact sub_eq_zero.1 h
  refine ⟨⟨F.U a, fun b y => ?_, F.U_indep a⟩, rfl⟩
  have hm := S_mem_plusLat L a b (hfix y)
  rw [mem_plusLat] at hm
  obtain ⟨y', hy'⟩ := F.U_spans a _ (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hm, sub_self])
  exact ⟨y', hy'⟩

/-- **Type zero of `a`, split along `Λ⁺ ⊕ Λ⁻`.**  `16 ρ_a = 2·shiftNorm + (c − d_a)`: the first
term is `16×` the weight of the toral restriction of `a` to `Λ⁺` (shift `½ H⁻¹ b_a`), the second
is `16×` the weight `(rank Λ⁻)/16` of the restriction `−1` on the moved part.  Type zero says
these cancel modulo `½`. -/
theorem typeZero_split_iff (F : FixedData L) (a : Fin r → ZMod 2) :
    TypeZero F a ↔ ∃ k : ℤ, 2 * shiftNorm Γ.G (F.U a) (F.b a) = 8 * k - ((c : ℚ) - F.d a) := by
  unfold TypeZero
  constructor
  · rintro ⟨k, hk⟩; exact ⟨k, by linarith⟩
  · rintro ⟨k, hk⟩; exact ⟨k, by linarith⟩

end Restrict

end R60
end B905.LatticeL
