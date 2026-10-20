import B905L_R23_ToralRadical

/-!
# Round 27: consolidated frame / spinor-phase / trace-formula module (former Round 24)

This module is the verbatim concatenation (in dependency order) of the former modules
* `B905L_R24_Frame`
* `B905L_R24_Omega`
* `B905L_R24_Tau`
* `B905L_R24_TauFormula`

Each part is wrapped in its own `section` so that its top-level `open`s stay local.
All statements and names are unchanged.
-/

/-! ## Part: former `B905L_R24_Frame.lean` -/

section

/-!
# Round 24 (part 1): `D8` coordinates for frame-monomial actions

Let `L` be a lifted action on `E8` all of whose matrices are frame-monomial, i.e. permute the
16 frame vectors `±fr j` (`fr j = 2e_j` of `D8 ⊂ E8`).  This file sets up the bookkeeping needed
to build the projective `16`-dimensional representation of `HSpin16` attached to the frame:

* the sublattice `D8 = {x | x 0 even}` and its basis `B8 = (2e₀, e₀+e₁, …, e₀+e₇)`;
* the standard (`ℝ^8`) coordinates `stdOf x = (dc x)/2` of a `D8` vector;
* the matrix `Sbm S` of a frame-monomial `S` in standard coordinates (a signed permutation);
* the comparison of the cocycle matrix `C = lowerC E8` with the frame cocycle
  `cf(X,Y) = ∑_{i>j} X_i Y_j` on `D8` (`gD`, `cocycle_compare`).
-/

open Matrix

namespace B905.LatticeL
namespace R24

open K11 R13 R16 R17 R18 R20 R21

variable {r : ℕ}

/-! ### Upper quadratic forms modulo 2 -/

/-- `∑_{i<j} E_ij y_i y_j (mod 2)`. -/
def quadUp {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (y : Fin n → ℤ) : ZMod 2 :=
  ((∑ i, ∑ j, if i < j then E i j * y i * y j else 0 : ℤ) : ZMod 2)

/-- A matrix that is symmetric with even diagonal modulo 2. -/
def SymEven {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) : Prop :=
  (∀ i j, ((E i j + E j i : ℤ) : ZMod 2) = 0) ∧ ∀ i, ((E i i : ℤ) : ZMod 2) = 0

/-- The antisymmetric integral matrix that agrees with `E` strictly above the diagonal. -/
def antiOf {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) : Matrix (Fin n) (Fin n) ℤ :=
  fun i j => if i < j then E i j else if j < i then -E j i else 0

lemma antiOf_antisymm {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (i j : Fin n) :
    antiOf E j i = -antiOf E i j := by
  unfold antiOf
  rcases lt_trichotomy i j with h | h | h
  · rw [if_neg (lt_asymm h), if_pos h, if_pos h]
  · subst h; simp
  · rw [if_pos h, if_neg (lt_asymm h), if_pos h]; ring

lemma quadUp_antiOf {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (y : Fin n → ℤ) :
    quadUp (antiOf E) y = quadUp E y := by
  unfold quadUp antiOf
  congr 1
  refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
  split_ifs <;> rfl

lemma zmod2_neg (z : ZMod 2) : -z = z := by
  fin_cases z <;> rfl

lemma bilin_antiOf {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (hE : SymEven E) (x y : Fin n → ℤ) :
    (((x ⬝ᵥ (antiOf E *ᵥ y)) : ℤ) : ZMod 2) = (((x ⬝ᵥ (E *ᵥ y)) : ℤ) : ZMod 2) := by
  simp only [dotProduct, mulVec, Finset.mul_sum, Int.cast_sum]
  refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
  unfold antiOf
  rcases lt_trichotomy i j with h | h | h
  · rw [if_pos h]
  · subst h
    rw [if_neg (lt_irrefl _), if_neg (lt_irrefl _)]
    push_cast
    rw [hE.2 i]
  · rw [if_neg (lt_asymm h), if_pos h]
    have h1 := hE.1 i j
    push_cast at h1 ⊢
    have h2 : (E j i : ZMod 2) = -(E i j : ZMod 2) := by linear_combination h1
    rw [h2]; ring

/-- Polarisation of an upper quadratic form with a symmetric-even matrix. -/
lemma quadUp_add {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (hE : SymEven E) (x y : Fin n → ℤ) :
    quadUp E (x + y) = quadUp E x + quadUp E y + (((x ⬝ᵥ (E *ᵥ y)) : ℤ) : ZMod 2) := by
  rw [← quadUp_antiOf E, ← quadUp_antiOf E x, ← quadUp_antiOf E y, ← bilin_antiOf E hE]
  unfold quadUp
  rw [upper_polar (antiOf E) (antiOf_antisymm E) x y]
  have h2 : ((2 : ℤ) : ZMod 2) = 0 := by decide
  push_cast
  rw [show ((2 : ℤ) : ZMod 2) = (2 : ZMod 2) by push_cast; rfl] at h2
  rw [h2, zero_mul, add_zero]

lemma quadUp_zero {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) : quadUp E 0 = 0 := by
  simp [quadUp]

/-! ### Constants -/

/-- The basis `(2e₀, e₀+e₁, …, e₀+e₇)` of `D8`, in the root basis of `E8`. -/
def B8 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![0, 0, 0, 0, 0, 0, 0, 2;
     1, 1, 1, 1, 1, 1, 1, 3;
     -1, 0, 0, 0, 0, 0, 0, 3;
     0, 0, 1, 1, 1, 1, 1, 5;
     0, 0, 0, 1, 1, 1, 1, 4;
     0, 0, 0, 0, 1, 1, 1, 3;
     0, 0, 0, 0, 0, 1, 1, 2;
     0, 0, 0, 0, 0, 0, 1, 1]

/-- The same basis in standard coordinates. -/
def M8 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![2, 1, 1, 1, 1, 1, 1, 1;
     0, 1, 0, 0, 0, 0, 0, 0;
     0, 0, 1, 0, 0, 0, 0, 0;
     0, 0, 0, 1, 0, 0, 0, 0;
     0, 0, 0, 0, 1, 0, 0, 0;
     0, 0, 0, 0, 0, 1, 0, 0;
     0, 0, 0, 0, 0, 0, 1, 0;
     0, 0, 0, 0, 0, 0, 0, 1]

/-- `2 B8⁻¹`. -/
def B8inv2 : Matrix (Fin 8) (Fin 8) ℤ :=
  !![3, 0, -2, 0, 0, 0, 0, 0;
     -1, 2, 2, -2, 0, 0, 0, 0;
     -1, 0, 0, 2, -2, 0, 0, 0;
     -1, 0, 0, 0, 2, -2, 0, 0;
     -1, 0, 0, 0, 0, 2, -2, 0;
     -1, 0, 0, 0, 0, 0, 2, -2;
     -1, 0, 0, 0, 0, 0, 0, 2;
     1, 0, 0, 0, 0, 0, 0, 0]

/-- The frame cocycle matrix `Low_{ij} = [i > j]`. -/
def Low : Matrix (Fin 8) (Fin 8) ℤ := fun i j => if j < i then 1 else 0

/-- The comparison matrix `B8ᵀ C B8 − M8ᵀ Low M8`. -/
def Gm : Matrix (Fin 8) (Fin 8) ℤ :=
  !![2, 1, 1, 1, 1, 1, 1, 2;
     -1, 0, 0, 0, 0, 0, 0, 2;
     -1, -2, 0, 0, 0, 0, 0, 1;
     -1, -2, -2, 0, 0, 0, 0, 0;
     -1, -2, -2, -2, 0, 0, 0, -1;
     -1, -2, -2, -2, -2, 0, 0, -2;
     -1, -2, -2, -2, -2, -2, 0, -3;
     -2, -4, -3, -2, -1, 0, 1, 0]

lemma dc_B8 : dc * B8 = (2 : ℤ) • M8 := by decide +kernel

lemma B8_B8inv2 : B8 * B8inv2 = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) := by decide +kernel

lemma Gm_eq : Gm = B8ᵀ * lowerC E8 * B8 - M8ᵀ * Low * M8 := by decide +kernel

lemma Gm_symEven : SymEven Gm := by
  constructor
  · intro i j; revert i j; decide
  · intro i; revert i; decide

lemma B8inv2_col (i k : Fin 8) (hk : k ≠ 0) : 2 ∣ B8inv2 i k := by
  revert i k; decide

lemma dc_col (i k : Fin 8) (hk : k ≠ 0) : 2 ∣ dc i k := by
  revert i k; decide


/-! ### Bilinear helpers -/

lemma bil_conj {n : ℕ} (A M : Matrix (Fin n) (Fin n) ℤ) (c c' : Fin n → ℤ) :
    (A *ᵥ c) ⬝ᵥ (M *ᵥ (A *ᵥ c')) = c ⬝ᵥ ((Aᵀ * M * A) *ᵥ c') := by
  rw [dotProduct_comm, dotProduct_mulVec, ← mulVec_transpose, dotProduct_comm,
    mulVec_mulVec, mulVec_mulVec]

lemma even_mulVec_of {M : Matrix (Fin 8) (Fin 8) ℤ} (hM : ∀ i k, k ≠ 0 → 2 ∣ M i k)
    {x : Fin 8 → ℤ} (hx : 2 ∣ x 0) (i : Fin 8) : 2 ∣ (M *ᵥ x) i := by
  simp only [mulVec, dotProduct]
  refine Finset.dvd_sum (fun k _ => ?_)
  by_cases hk : k = 0
  · subst hk; exact Dvd.dvd.mul_left hx _
  · exact Dvd.dvd.mul_right (hM i k hk) _

/-! ### `D8` coordinates -/

/-- `D8 = {x | x 0 even}` inside `E8` (root basis). -/
def IsD8 (x : Fin 8 → ℤ) : Prop := 2 ∣ x 0

/-- Coordinates of a `D8` vector in the basis `B8`. -/
def coordOf (x : Fin 8 → ℤ) : Fin 8 → ℤ := fun k => (B8inv2 *ᵥ x) k / 2

/-- Standard coordinates `(dc x)/2` of a `D8` vector. -/
def stdOf (x : Fin 8 → ℤ) : Fin 8 → ℤ := fun k => (dc *ᵥ x) k / 2

lemma isD8_add {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) : IsD8 (x + y) := by
  unfold IsD8 at *; simp only [Pi.add_apply]; exact dvd_add hx hy

lemma isD8_neg {x : Fin 8 → ℤ} (hx : IsD8 x) : IsD8 (-x) := by
  unfold IsD8 at *; simp only [Pi.neg_apply]; exact (dvd_neg).2 hx

lemma two_coordOf {x : Fin 8 → ℤ} (hx : IsD8 x) : (2 : ℤ) • coordOf x = B8inv2 *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, coordOf]
  exact Int.mul_ediv_cancel' (even_mulVec_of B8inv2_col hx k)

lemma two_stdOf {x : Fin 8 → ℤ} (hx : IsD8 x) : (2 : ℤ) • stdOf x = dc *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, stdOf]
  exact Int.mul_ediv_cancel' (even_mulVec_of dc_col hx k)

lemma smul_two_cancel {x y : Fin 8 → ℤ} (h : (2 : ℤ) • x = (2 : ℤ) • y) : x = y := by
  funext k
  have := congrFun h k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

lemma B8_coordOf {x : Fin 8 → ℤ} (hx : IsD8 x) : B8 *ᵥ coordOf x = x := by
  apply smul_two_cancel
  rw [← mulVec_smul, two_coordOf hx, mulVec_mulVec, B8_B8inv2, smul_mulVec, one_mulVec]

lemma M8_coordOf {x : Fin 8 → ℤ} (hx : IsD8 x) : M8 *ᵥ coordOf x = stdOf x := by
  apply smul_two_cancel
  rw [two_stdOf hx, ← mulVec_smul]
  calc M8 *ᵥ ((2 : ℤ) • coordOf x) = ((2 : ℤ) • M8) *ᵥ coordOf x := by
        rw [smul_mulVec, mulVec_smul]
    _ = dc *ᵥ (B8 *ᵥ coordOf x) := by rw [← dc_B8, mulVec_mulVec]
    _ = dc *ᵥ x := by rw [B8_coordOf hx]

lemma coordOf_add {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) :
    coordOf (x + y) = coordOf x + coordOf y := by
  apply smul_two_cancel
  rw [two_coordOf (isD8_add hx hy), smul_add, two_coordOf hx, two_coordOf hy, mulVec_add]

lemma stdOf_add {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) :
    stdOf (x + y) = stdOf x + stdOf y := by
  apply smul_two_cancel
  rw [two_stdOf (isD8_add hx hy), smul_add, two_stdOf hx, two_stdOf hy, mulVec_add]

lemma isD8_iff_dc (x : Fin 8 → ℤ) : IsD8 x ↔ ∀ k, 2 ∣ (dc *ᵥ x) k := by
  constructor
  · intro hx k; exact even_mulVec_of dc_col hx k
  · intro h
    have h7 := h 7
    have e : (dc *ᵥ x) 7 = x 0 := by
      simp [mulVec, dotProduct, dc, Fin.sum_univ_succ]
    rw [e] at h7; exact h7

/-! ### The cocycle comparison on `D8` -/

/-- The quadratic correction `g(x) = ∑_{i<j} Gm_ij c_i c_j` (`c = coordOf x`). -/
def gD (x : Fin 8 → ℤ) : ZMod 2 := quadUp Gm (coordOf x)

lemma gD_add {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) :
    gD (x + y) = gD x + gD y + (((coordOf x ⬝ᵥ (Gm *ᵥ coordOf y)) : ℤ) : ZMod 2) := by
  unfold gD
  rw [coordOf_add hx hy, quadUp_add Gm Gm_symEven]

lemma cocycle_compare_int {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) :
    x ⬝ᵥ (lowerC E8 *ᵥ y) =
      coordOf x ⬝ᵥ (Gm *ᵥ coordOf y) + stdOf x ⬝ᵥ (Low *ᵥ stdOf y) := by
  conv_lhs => rw [← B8_coordOf hx, ← B8_coordOf hy]
  rw [← M8_coordOf hx, ← M8_coordOf hy, bil_conj, bil_conj, Gm_eq, sub_mulVec, dotProduct_sub]
  ring

/-- **Cocycle comparison**: `x C y + δg(x,y) ≡ cf(stdOf x, stdOf y) (mod 2)` on `D8`. -/
lemma cocycle_compare {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) :
    (((x ⬝ᵥ (lowerC E8 *ᵥ y)) : ℤ) : ZMod 2) + (((coordOf x ⬝ᵥ (Gm *ᵥ coordOf y)) : ℤ) : ZMod 2) =
      (((stdOf x ⬝ᵥ (Low *ᵥ stdOf y)) : ℤ) : ZMod 2) := by
  rw [cocycle_compare_int hx hy]
  push_cast
  ring_nf
  have : (2 : ZMod 2) = 0 := by decide
  rw [this]; ring

/-! ### Frame-monomial matrices in standard coordinates -/

lemma dc_fr : ∀ k : Fin 8, dc *ᵥ fr k = fun i => if i = k then 4 else 0 := by decide +kernel

lemma fr_inj : ∀ j k : Fin 8, fr j = fr k → j = k := by decide +kernel

lemma fr_ne_neg : ∀ j k : Fin 8, fr j ≠ -fr k := by decide +kernel

open Classical in
/-- The permutation part of a frame-monomial matrix. -/
noncomputable def fperm (S : Matrix (Fin 8) (Fin 8) ℤ) (j : Fin 8) : Fin 8 :=
  if h : ∃ k, S *ᵥ fr j = fr k ∨ S *ᵥ fr j = -fr k then Classical.choose h else j

open Classical in
/-- The sign part of a frame-monomial matrix. -/
noncomputable def fsign (S : Matrix (Fin 8) (Fin 8) ℤ) (j : Fin 8) : ℤ :=
  if S *ᵥ fr j = fr (fperm S j) then 1 else -1

lemma fsign_cases (S : Matrix (Fin 8) (Fin 8) ℤ) (j : Fin 8) : fsign S j = 1 ∨ fsign S j = -1 := by
  unfold fsign; split_ifs <;> simp

lemma fsign_sq (S : Matrix (Fin 8) (Fin 8) ℤ) (j : Fin 8) : fsign S j * fsign S j = 1 := by
  rcases fsign_cases S j with h | h <;> rw [h] <;> norm_num

lemma S_fr {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (j : Fin 8) :
    S *ᵥ fr j = fsign S j • fr (fperm S j) := by
  have h := hS j
  have hp : fperm S j = Classical.choose h := by unfold fperm; rw [dif_pos h]
  have hc := Classical.choose_spec h
  rw [← hp] at hc
  unfold fsign
  split_ifs with h1
  · rw [one_smul, h1]
  · rcases hc with hc | hc
    · exact absurd hc h1
    · rw [hc, neg_one_smul]

/-- The matrix of a frame-monomial `S` in standard coordinates. -/
def Sbm (S : Matrix (Fin 8) (Fin 8) ℤ) : Matrix (Fin 8) (Fin 8) ℤ :=
  fun i j => (dc * S * dcL) i j / 4

lemma dcSdcL_apply (S : Matrix (Fin 8) (Fin 8) ℤ) (i j : Fin 8) :
    (dc * S * dcL) i j = (dc *ᵥ (S *ᵥ fr j)) i := by
  rw [mulVec_mulVec]; rfl

lemma dcSdcL_eq {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (i j : Fin 8) :
    (dc * S * dcL) i j = if i = fperm S j then 4 * fsign S j else 0 := by
  rw [dcSdcL_apply, S_fr hS, mulVec_smul, dc_fr]
  simp only [Pi.smul_apply, smul_eq_mul]
  split_ifs <;> ring

lemma Sbm_apply {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (i j : Fin 8) :
    Sbm S i j = if i = fperm S j then fsign S j else 0 := by
  unfold Sbm
  rw [dcSdcL_eq hS]
  split_ifs <;> omega

lemma dcSdcL_four {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) :
    dc * S * dcL = (4 : ℤ) • Sbm S := by
  ext i j
  rw [dcSdcL_eq hS, Matrix.smul_apply, Sbm_apply hS, smul_eq_mul]
  split_ifs <;> ring

lemma mul_dc_cancel {A B : Matrix (Fin 8) (Fin 8) ℤ} (h : A * dc = B * dc) : A = B := by
  apply smul_four_cancel
  have hA : A * dc * dcL = (4 : ℤ) • A := by
    rw [Matrix.mul_assoc, dc_mul_dcL, Matrix.mul_smul, Matrix.mul_one]
  have hB : B * dc * dcL = (4 : ℤ) • B := by
    rw [Matrix.mul_assoc, dc_mul_dcL, Matrix.mul_smul, Matrix.mul_one]
  rw [← hA, ← hB, h]

/-- `dc S = Sbm(S) dc` for frame-monomial `S`. -/
lemma dc_mul_S {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) :
    dc * S = Sbm S * dc := by
  apply smul_four_cancel
  calc (4 : ℤ) • (dc * S) = dc * S * (dcL * dc) := by
        rw [dcL_mul_dc, Matrix.mul_smul, Matrix.mul_one]
    _ = (dc * S * dcL) * dc := by rw [Matrix.mul_assoc (dc * S)]
    _ = (4 : ℤ) • (Sbm S * dc) := by rw [dcSdcL_four hS, Matrix.smul_mul]

lemma isFrameMonomial_one : IsFrameMonomial 1 := fun j => ⟨j, Or.inl (one_mulVec _)⟩

lemma Sbm_one : Sbm 1 = 1 := by
  apply mul_dc_cancel
  rw [← dc_mul_S isFrameMonomial_one, Matrix.mul_one, Matrix.one_mul]

lemma Sbm_mul {S T : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hT : IsFrameMonomial T)
    (hST : IsFrameMonomial (S * T)) : Sbm (S * T) = Sbm S * Sbm T := by
  apply mul_dc_cancel
  rw [← dc_mul_S hST, Matrix.mul_assoc, ← dc_mul_S hT, ← Matrix.mul_assoc, dc_mul_S hS,
    Matrix.mul_assoc]

lemma dc_mulVec_S {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (x : Fin 8 → ℤ) :
    dc *ᵥ (S *ᵥ x) = Sbm S *ᵥ (dc *ᵥ x) := by
  rw [mulVec_mulVec, dc_mul_S hS, ← mulVec_mulVec]

lemma isD8_S {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) {x : Fin 8 → ℤ}
    (hx : IsD8 x) : IsD8 (S *ᵥ x) := by
  rw [isD8_iff_dc] at hx ⊢
  intro k
  rw [dc_mulVec_S hS]
  simp only [mulVec, dotProduct]
  exact Finset.dvd_sum (fun j _ => Dvd.dvd.mul_left (hx j) _)

lemma stdOf_S {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) {x : Fin 8 → ℤ}
    (hx : IsD8 x) : stdOf (S *ᵥ x) = Sbm S *ᵥ stdOf x := by
  apply smul_two_cancel
  rw [two_stdOf (isD8_S hS hx), dc_mulVec_S hS, ← two_stdOf hx, mulVec_smul]

/-! ### Involutions -/

lemma fperm_invol {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hSS : S * S = 1)
    (j : Fin 8) : fperm S (fperm S j) = j ∧ fsign S (fperm S j) * fsign S j = 1 := by
  have h := congrArg (fun M => M *ᵥ fr j) hSS
  simp only [one_mulVec, ← mulVec_mulVec] at h
  rw [S_fr hS j, mulVec_smul, S_fr hS, smul_smul] at h
  rcases fsign_cases S (fperm S j) with h1 | h1 <;>
  rcases fsign_cases S j with h2 | h2 <;> rw [h1, h2] at h <;> norm_num at h
  · exact ⟨fr_inj _ _ h, by rw [h1, h2]; norm_num⟩
  · exact absurd (by rw [← h]; try simp) (fr_ne_neg j (fperm S (fperm S j)))
  · exact absurd (by rw [← h]; try simp) (fr_ne_neg j (fperm S (fperm S j)))
  · exact ⟨fr_inj _ _ h, by rw [h1, h2]; norm_num⟩

lemma fperm_inj {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hSS : S * S = 1) :
    Function.Injective (fperm S) := by
  intro i j h
  rw [← (fperm_invol hS hSS i).1, ← (fperm_invol hS hSS j).1, h]

/-! ### The twisted frame cocycle `Bt = Low - Sbmᵀ Low Sbm` -/

/-- The matrix of `cf(X,Y) - cf(SX,SY)` in standard coordinates. -/
def Bt (S : Matrix (Fin 8) (Fin 8) ℤ) : Matrix (Fin 8) (Fin 8) ℤ :=
  Low - (Sbm S)ᵀ * Low * Sbm S

lemma conjLow_apply {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (i j : Fin 8) :
    ((Sbm S)ᵀ * Low * Sbm S) i j = fsign S i * fsign S j * Low (fperm S i) (fperm S j) := by
  simp only [Matrix.mul_apply, Matrix.transpose_apply, Sbm_apply hS, ite_mul, zero_mul,
    mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  ring

lemma Low_add_ne : ∀ i j : Fin 8, i ≠ j → Low i j + Low j i = 1 := by decide

lemma Low_self : ∀ i : Fin 8, Low i i = 0 := by decide

lemma Bt_symEven {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hSS : S * S = 1) :
    SymEven (Bt S) := by
  constructor
  · intro i j
    simp only [Bt, Matrix.sub_apply, conjLow_apply hS]
    by_cases hij : i = j
    · subst hij; rw [Low_self, Low_self]; push_cast; ring_nf
    · have hp : fperm S i ≠ fperm S j := fun h => hij (fperm_inj hS hSS h)
      have e1 := Low_add_ne i j hij
      have e2 := Low_add_ne _ _ hp
      have e : Low i j - fsign S i * fsign S j * Low (fperm S i) (fperm S j) +
          (Low j i - fsign S j * fsign S i * Low (fperm S j) (fperm S i)) =
          1 - fsign S i * fsign S j := by linear_combination e1 - fsign S i * fsign S j * e2
      rw [e]
      rcases fsign_cases S i with h1 | h1 <;> rcases fsign_cases S j with h2 | h2 <;>
        rw [h1, h2] <;> decide
  · intro i
    simp only [Bt, Matrix.sub_apply, conjLow_apply hS, Low_self]
    try simp

end R24
end B905.LatticeL

end

/-! ## Part: former `B905L_R24_Omega.lean` -/

section

/-!
# Round 24 (part 2): the spinor phases `Ω` of a frame-monomial action

For a frame-monomial lifted action `L` on `E8` we change the cocycle on `D8` from `C = lowerC E8`
to the frame cocycle `cf(X,Y) = ∑_{i>j} X_i Y_j` (standard coordinates), obtaining the modified
phase `Pm a x = φ_a(x) + 2^r (g(x) + g(S_a x))` on `D8`, whose polarisation is
`2^r (cf(X,Y) - cf(S X, S Y))`.  This phase extends to a function `Qm a` on the whole weight
lattice `ℤ^8` (standard coordinates) with values in `ℤ/2^(r+2)`:
`Qm a X = ∑ X_i o_i + 2^(r+1) ∑_{i<j} Bt_ij X_i X_j`, with `Qm a (stdOf x) = 2 Pm a x` on `D8`
(`Qm_stdOf`).  On the frame `±e_k` these are the exponents of a monomial projective
representation `x_e ↦ ζ^{Qm a e} x_{S e}` of `F₂^r` on `ℂ^16`; the projectivity defect is
`Delta a b ∈ F₂` (`Qm_cocycle`).
-/

open Matrix

namespace B905.LatticeL
namespace R24

open K11 R13 R16 R17 R18 R20 R21

variable {r : ℕ}

lemma zmod2_two : (2 : ZMod 2) = 0 := by decide

/-! ### The modified phase on `D8` -/

section
variable (L : LiftedAction E8Data.G r)

/-- The phase in the frame cocycle convention (meaningful on `D8`). -/
def Pm (a : Fin r → ZMod 2) (x : Fin 8 → ℤ) : ZMod (2 ^ (r + 1)) :=
  phase L a x + emb r (gD x + gD (L.S a *ᵥ x))

/-- The base values of the extension. -/
def oo (a : Fin r → ZMod 2) (k : Fin 8) : ZMod (2 ^ (r + 1 + 1)) :=
  if k = 0 then (((Pm L a (fr 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1)))
  else K11.dbl r (Pm L a (fun i => B8 i k)) - (((Pm L a (fr 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) -
    emb (r + 1) (((Bt (L.S a) 0 k : ℤ)) : ZMod 2)

/-- The extended phase `Ω̂_a` on the weight lattice `ℤ^8` (standard coordinates). -/
def Qm (a : Fin r → ZMod 2) (X : Fin 8 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  ∑ i, ((X i : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo L a i + emb (r + 1) (quadUp (Bt (L.S a)) X)

end

variable {L : LiftedAction E8Data.G r}

lemma bil_Dmat (S : Matrix (Fin 8) (Fin 8) ℤ) (x y : Fin 8 → ℤ) :
    x ⬝ᵥ (Dmat E8Data.G S *ᵥ y) =
      x ⬝ᵥ (lowerC E8 *ᵥ y) - (S *ᵥ x) ⬝ᵥ (lowerC E8 *ᵥ (S *ᵥ y)) := by
  rw [bil_conj]
  show x ⬝ᵥ ((lowerC E8 - Sᵀ * lowerC E8 * S) *ᵥ y) = _
  rw [sub_mulVec, dotProduct_sub]

lemma bil_Bt (S : Matrix (Fin 8) (Fin 8) ℤ) (X Y : Fin 8 → ℤ) :
    X ⬝ᵥ (Bt S *ᵥ Y) = X ⬝ᵥ (Low *ᵥ Y) - (Sbm S *ᵥ X) ⬝ᵥ (Low *ᵥ (Sbm S *ᵥ Y)) := by
  rw [bil_conj, Bt, sub_mulVec, dotProduct_sub]

lemma Pm_add (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) {x y : Fin 8 → ℤ}
    (hx : IsD8 x) (hy : IsD8 y) :
    Pm L a (x + y) = Pm L a x + Pm L a y +
      emb r (((stdOf x ⬝ᵥ (Bt (L.S a) *ᵥ stdOf y)) : ℤ) : ZMod 2) := by
  have hSx := isD8_S (hL a) hx
  have hSy := isD8_S (hL a) hy
  have key : emb r (((stdOf x ⬝ᵥ (Bt (L.S a) *ᵥ stdOf y)) : ℤ) : ZMod 2) =
      emb r (((x ⬝ᵥ (Dmat E8Data.G (L.S a) *ᵥ y)) : ℤ) : ZMod 2) +
      emb r (((coordOf x ⬝ᵥ (Gm *ᵥ coordOf y)) : ℤ) : ZMod 2) +
      emb r (((coordOf (L.S a *ᵥ x) ⬝ᵥ (Gm *ᵥ coordOf (L.S a *ᵥ y))) : ℤ) : ZMod 2) := by
    rw [← emb_add, ← emb_add]
    congr 1
    have h1 := cocycle_compare hx hy
    have h2 := cocycle_compare hSx hSy
    rw [stdOf_S (hL a) hx, stdOf_S (hL a) hy] at h2
    rw [bil_Dmat, bil_Bt]
    push_cast at h1 h2 ⊢
    linear_combination (norm := skip) h1 - h2
    ring_nf
    simp only [zmod2_two, mul_zero, add_zero, sub_self, neg_zero]
  unfold Pm
  rw [phase_add E8Data L, mulVec_add, gD_add hx hy, gD_add hSx hSy, ← emb_intCast, key]
  simp only [emb_add]
  abel

/-! ### The extension `Qm` -/

lemma quadUp_single {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (k : Fin n) :
    quadUp E (Pi.single k 1) = 0 := by
  unfold quadUp
  have : ∀ i j : Fin n, (if i < j then E i j * (Pi.single k 1 : Fin n → ℤ) i *
      (Pi.single k 1 : Fin n → ℤ) j else 0) = 0 := by
    intro i j
    split_ifs with h
    · by_cases hi : i = k
      · have hj : j ≠ k := by rintro rfl; exact lt_irrefl _ (hi ▸ h)
        simp [Pi.single_apply, hj]
      · simp [Pi.single_apply, hi]
    · rfl
  rw [Finset.sum_eq_zero (fun i _ => Finset.sum_eq_zero (fun j _ => this i j))]
  simp

lemma symEven_self {n : ℕ} {E : Matrix (Fin n) (Fin n) ℤ} (hE : SymEven E) (X : Fin n → ℤ) :
    (((X ⬝ᵥ (E *ᵥ X)) : ℤ) : ZMod 2) = 0 := by
  have h := quadUp_add E hE X X
  have h2 : quadUp E (X + X) = 0 := by
    unfold quadUp
    have : ∀ i j : Fin n, (if i < j then E i j * (X + X) i * (X + X) j else 0 : ℤ) =
        2 * (if i < j then 2 * (E i j * X i * X j) else 0) := by
      intro i j; split_ifs
      · simp only [Pi.add_apply]; ring
      · ring
    simp only [this, ← Finset.mul_sum]
    push_cast
    rw [zmod2_two, zero_mul]
  rw [h2, CharTwo.add_self_eq_zero, zero_add] at h
  exact h.symm

lemma Qm_add (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) (X Y : Fin 8 → ℤ) :
    Qm L a (X + Y) = Qm L a X + Qm L a Y +
      emb (r + 1) (((X ⬝ᵥ (Bt (L.S a) *ᵥ Y)) : ℤ) : ZMod 2) := by
  unfold Qm
  rw [quadUp_add _ (Bt_symEven (hL a) (S_invol L a)), emb_add, emb_add]
  simp only [Pi.add_apply, Int.cast_add, add_mul, Finset.sum_add_distrib]
  abel

lemma Qm_single (a : Fin r → ZMod 2) (k : Fin 8) : Qm L a (Pi.single k 1) = oo L a k := by
  unfold Qm
  rw [quadUp_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma Qm_zero_vec (a : Fin r → ZMod 2) : Qm L a 0 = 0 := by
  unfold Qm; simp [quadUp_zero, emb_zero]

lemma Qm_neg (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) (X : Fin 8 → ℤ) :
    Qm L a (-X) = -Qm L a X := by
  have h := Qm_add hL a X (-X)
  rw [add_neg_cancel, Qm_zero_vec, mulVec_neg, dotProduct_neg, Int.cast_neg, zmod2_neg,
    symEven_self (Bt_symEven (hL a) (S_invol L a)), emb_zero, add_zero] at h
  linear_combination -h

lemma dbl_eq_two_val (z : ZMod (2 ^ (r + 1))) :
    K11.dbl r z = 2 * (((z.val : ℕ) : ZMod (2 ^ (r + 1 + 1)))) := by
  have hz : z = (((z.val : ℕ) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [Int.cast_natCast, ZMod.natCast_zmod_val]
  conv_lhs => rw [hz]
  rw [K11.dbl_intCast]; push_cast; ring

lemma B8_col0 : B8 *ᵥ Pi.single 0 1 = fr 0 := by decide +kernel

lemma M8_col0 : M8 *ᵥ Pi.single 0 1 = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma M8_col : ∀ k : Fin 8, k ≠ 0 → M8 *ᵥ Pi.single k 1 = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma B8_mulVec_zero (y : Fin 8 → ℤ) : (B8 *ᵥ y) 0 = 2 * y 7 := by
  simp [mulVec, dotProduct, B8, Fin.sum_univ_succ]

lemma isD8_B8 (y : Fin 8 → ℤ) : IsD8 (B8 *ᵥ y) := by
  unfold IsD8; rw [B8_mulVec_zero]; exact dvd_mul_right _ _

lemma stdOf_B8 (y : Fin 8 → ℤ) : stdOf (B8 *ᵥ y) = M8 *ᵥ y := by
  apply smul_two_cancel
  rw [two_stdOf (isD8_B8 y), mulVec_mulVec, dc_B8, smul_mulVec]

lemma Bt_diag_even (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) (k : Fin 8) :
    (((Bt (L.S a) k k : ℤ)) : ZMod 2) = 0 :=
  (Bt_symEven (hL a) (S_invol L a)).2 k

lemma single_bil (E : Matrix (Fin 8) (Fin 8) ℤ) (i j : Fin 8) :
    (Pi.single i 1 : Fin 8 → ℤ) ⬝ᵥ (E *ᵥ Pi.single j 1) = E i j := by
  simp [dotProduct, mulVec, Pi.single_apply]

/-- **The extension property**: on `D8`, `Qm a (stdOf x) = 2 Pm a x`. -/
theorem Qm_stdOf (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) {x : Fin 8 → ℤ}
    (hx : IsD8 x) : Qm L a (stdOf x) = K11.dbl r (Pm L a x) := by
  have key : (fun y => Qm L a (M8 *ᵥ y)) = (fun y => K11.dbl r (Pm L a (B8 *ᵥ y))) := by
    apply eq_of_same_polar
    · intro y y'
      rw [mulVec_add, mulVec_add, Qm_add hL, Pm_add hL a (isD8_B8 y) (isD8_B8 y'), map_add,
        map_add, K11.dbl_emb, stdOf_B8, stdOf_B8]
      abel
    · intro k
      by_cases hk : k = 0
      · subst hk
        rw [M8_col0, B8_col0, Qm_add hL, Qm_single, single_bil, Bt_diag_even hL, emb_zero,
          add_zero, dbl_eq_two_val, oo, if_pos rfl]
        ring
      · rw [M8_col k hk, Qm_add hL, Qm_single, Qm_single, single_bil, mulVec_single_one_eq, oo,
          oo, if_pos rfl, if_neg hk]
        ring
  have := congrFun key (coordOf x)
  simp only at this
  rwa [M8_coordOf hx, B8_coordOf hx] at this

/-! ### The projective cocycle -/

section
variable (L)

/-- The defect of `Qm` from being a cocycle. -/
def Dfun (a b : Fin r → ZMod 2) (X : Fin 8 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  Qm L (a + b) X - Qm L b X - Qm L a (Sbm (L.S b) *ᵥ X)

end

lemma Bt_mul (A B : Matrix (Fin 8) (Fin 8) ℤ) :
    Low - (A * B)ᵀ * Low * (A * B) = (Low - Bᵀ * Low * B) + Bᵀ * (Low - Aᵀ * Low * A) * B := by
  simp only [Matrix.transpose_mul, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  abel

lemma Sbm_add (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) :
    Sbm (L.S (a + b)) = Sbm (L.S a) * Sbm (L.S b) := by
  have h := Sbm_mul (hL a) (hL b) (by rw [← L.S_add]; exact hL (a + b))
  rw [← L.S_add] at h
  exact h

lemma Dfun_add (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) (X Y : Fin 8 → ℤ) :
    Dfun L a b (X + Y) = Dfun L a b X + Dfun L a b Y := by
  unfold Dfun
  rw [mulVec_add, Qm_add hL, Qm_add hL, Qm_add hL]
  have hint : X ⬝ᵥ (Bt (L.S (a + b)) *ᵥ Y) =
      X ⬝ᵥ (Bt (L.S b) *ᵥ Y) + (Sbm (L.S b) *ᵥ X) ⬝ᵥ (Bt (L.S a) *ᵥ (Sbm (L.S b) *ᵥ Y)) := by
    rw [bil_conj, ← dotProduct_add, ← add_mulVec]
    congr 2
    unfold Bt
    rw [Sbm_add hL, Bt_mul]
  rw [hint, Int.cast_add, emb_add]
  abel

lemma Pm_cocycle (a b : Fin r → ZMod 2) (x : Fin 8 → ℤ) :
    Pm L (a + b) x = Pm L b x + Pm L a (L.S b *ᵥ x) := by
  unfold Pm
  rw [phase_cocycle E8Data L a b x, L.S_add, ← mulVec_mulVec]
  simp only [emb_add]
  have := emb_self_add (r := r) (gD (L.S b *ᵥ x))
  linear_combination -this

lemma Dfun_D8 (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) {x : Fin 8 → ℤ}
    (hx : IsD8 x) : Dfun L a b (stdOf x) = 0 := by
  unfold Dfun
  rw [← stdOf_S (hL b) hx, Qm_stdOf hL _ hx, Qm_stdOf hL _ hx, Qm_stdOf hL _ (isD8_S (hL b) hx),
    Pm_cocycle, map_add]
  ring

lemma stdOf_fr0 : stdOf (fr 0) = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma stdOf_B8col : ∀ k : Fin 8, k ≠ 0 → stdOf (fun i => B8 i k) = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma isD8_fr (k : Fin 8) : IsD8 (fr k) := by
  revert k; unfold IsD8; decide

lemma isD8_B8col (k : Fin 8) : IsD8 (fun i => B8 i k) := by
  have := isD8_B8 (Pi.single k 1)
  rwa [mulVec_single_one_eq] at this

section
variable (L)

/-- The projectivity defect `Δ(a,b) ∈ F₂`. -/
noncomputable def Delta (a b : Fin r → ZMod 2) : ZMod 2 :=
  if Dfun L a b (Pi.single 0 1) = 0 then 0 else 1

end

lemma two_torsion_cases' (z : ZMod (2 ^ (r + 1 + 1))) (h : 2 * z = 0) :
    z = 0 ∨ z = emb (r + 1) 1 := by
  rcases R13.two_torsion_cases (r := r + 1) z h with h1 | h1
  · left; exact h1
  · right; rw [h1]; unfold emb; rw [show (1 : ZMod 2).val = 1 from rfl]; simp

lemma emb_one_ne : emb (r + 1) (1 : ZMod 2) ≠ 0 := by
  have h : emb (r + 1) (1 : ZMod 2) = 2 ^ (r + 1) := by
    unfold emb; rw [show (1 : ZMod 2).val = 1 from rfl]; simp
  rw [h]; exact R13.two_pow_ne_zero

lemma Dfun_e0 (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) :
    Dfun L a b (Pi.single 0 1) = emb (r + 1) (Delta L a b) := by
  have h2 : 2 * Dfun L a b (Pi.single 0 1) = 0 := by
    rw [two_mul, ← Dfun_add hL, ← stdOf_fr0, Dfun_D8 hL a b (isD8_fr 0)]
  unfold Delta
  split_ifs with h
  · rw [h, emb_zero]
  · rcases two_torsion_cases' _ h2 with h' | h'
    · exact absurd h' h
    · exact h'

lemma neg_of_two_torsion {z : ZMod (2 ^ (r + 1 + 1))} (h : 2 * z = 0) : -z = z := by
  linear_combination -h

lemma two_emb (u : ZMod 2) : 2 * emb (r + 1) u = 0 := by
  rw [two_mul, emb_self_add]

lemma Dfun_single (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) (k : Fin 8) :
    Dfun L a b (Pi.single k 1) = emb (r + 1) (Delta L a b) := by
  by_cases hk : k = 0
  · subst hk; exact Dfun_e0 hL a b
  · have h := Dfun_D8 hL a b (isD8_B8col k)
    rw [stdOf_B8col k hk, Dfun_add hL, Dfun_e0 hL] at h
    have : Dfun L a b (Pi.single k 1) = -emb (r + 1) (Delta L a b) := by
      linear_combination h
    rw [this, neg_of_two_torsion (two_emb _)]

lemma Dfun_neg (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) (X : Fin 8 → ℤ) :
    Dfun L a b (-X) = -Dfun L a b X := by
  have h := Dfun_add hL a b X (-X)
  have h0 : Dfun L a b 0 = 0 := by
    have := Dfun_add hL a b 0 0
    rw [add_zero] at this
    linear_combination -this
  rw [add_neg_cancel, h0] at h
  linear_combination -h

/-- A frame vector in standard coordinates: `±e_k`. -/
def IsFrameStd (X : Fin 8 → ℤ) : Prop := ∃ k, X = Pi.single k 1 ∨ X = -Pi.single k 1

lemma Dfun_frame (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) {X : Fin 8 → ℤ}
    (hX : IsFrameStd X) : Dfun L a b X = emb (r + 1) (Delta L a b) := by
  obtain ⟨k, rfl | rfl⟩ := hX
  · exact Dfun_single hL a b k
  · rw [Dfun_neg hL, Dfun_single hL, neg_of_two_torsion (two_emb _)]

/-- **Projective cocycle law** on the frame:
`Ω_{a+b}(X) = Ω_b(X) + Ω_a(S_b X) + 2^(r+1) Δ(a,b)`. -/
theorem Qm_cocycle (hL : ∀ a, IsFrameMonomial (L.S a)) (a b : Fin r → ZMod 2) {X : Fin 8 → ℤ}
    (hX : IsFrameStd X) :
    Qm L (a + b) X = Qm L b X + Qm L a (Sbm (L.S b) *ᵥ X) + emb (r + 1) (Delta L a b) := by
  have h := Dfun_frame hL a b hX
  unfold Dfun at h
  linear_combination h

/-! ### The identity element -/

lemma Pm_zero (x : Fin 8 → ℤ) : Pm L 0 x = 0 := by
  unfold Pm
  rw [phase_zero_elem, L.S_zero, one_mulVec, CharTwo.add_self_eq_zero, emb_zero, add_zero]

lemma Bt_one : Bt 1 = 0 := by
  unfold Bt; rw [Sbm_one]; simp

lemma oo_zero (k : Fin 8) : oo L 0 k = 0 := by
  unfold oo
  simp only [Pm_zero, ZMod.val_zero, Nat.cast_zero, map_zero, L.S_zero, Bt_one,
    Matrix.zero_apply, Int.cast_zero, emb_zero, sub_zero]
  split_ifs <;> rfl

lemma Qm_zero (X : Fin 8 → ℤ) : Qm L 0 X = 0 := by
  unfold Qm
  simp only [oo_zero, mul_zero, Finset.sum_const_zero, zero_add, L.S_zero, Bt_one]
  unfold quadUp
  simp [emb_zero]

end R24
end B905.LatticeL

end

/-! ## Part: former `B905L_R24_Tau.lean` -/

section

/-!
# Round 24 (part 3): the `so(16)` part of the trace

For a frame-monomial lifted action on `E8` the root trace splits as
`trc(a) = τ(a) + σ(a)`, where `τ(a) = tr S_a + ∑_{D8 roots x fixed} ±1` is the trace on
`so(16) = Λ²V` and `σ(a)` is the half-spin part (the 128 roots outside `D8`).

**`tau_formula`.**  With `q(a) = Δ(a,a)` (the square class of the spinor lift) and
`χ(a) = ∑_{k : S_a e_k = e_k} 2 sgn(Ω_a(e_k))` (the trace on `V = ℂ^16`):
* if `q(a) = 0` then `2 τ(a) = χ(a)² − 16`;
* if `q(a) = 1` then `τ(a) = 8`.
-/

open Matrix

namespace B905.LatticeL
namespace R24

open K11 R13 R16 R17 R18 R20 R21

variable {r : ℕ}

instance : DecidablePred IsD8 := fun x => inferInstanceAs (Decidable (2 ∣ x 0))

/-! ### The `D8` roots in standard coordinates -/

def bsgn (b : Bool) : ℤ := if b then -1 else 1

def rv (i j : Fin 8) (s t : ℤ) : Fin 8 → ℤ := t • (Pi.single i 1 + s • Pi.single j 1)

def rvI (p : Fin 8 × Fin 8 × Bool × Bool) : Fin 8 → ℤ := rv p.1 p.2.1 (bsgn p.2.2.1) (bsgn p.2.2.2)

def idx112 : Finset (Fin 8 × Fin 8 × Bool × Bool) := Finset.univ.filter (fun p => p.1 < p.2.1)

set_option maxRecDepth 100000 in
lemma D8roots_image : (rootE8.filter IsD8).image stdOf = idx112.image rvI := by decide +kernel

set_option maxRecDepth 100000 in
lemma idx112_card_image : (idx112.image rvI).card = idx112.card := by decide +kernel

lemma rvI_injOn : Set.InjOn rvI idx112 := Finset.card_image_iff.1 idx112_card_image

lemma stdOf_inj {x y : Fin 8 → ℤ} (hx : IsD8 x) (hy : IsD8 y) (h : stdOf x = stdOf y) : x = y := by
  have h1 : dc *ᵥ x = dc *ᵥ y := by rw [← two_stdOf hx, ← two_stdOf hy, h]
  have h2 : dcL *ᵥ (dc *ᵥ x) = dcL *ᵥ (dc *ᵥ y) := by rw [h1]
  rw [mulVec_mulVec, mulVec_mulVec, dcL_mul_dc, smul_mulVec, smul_mulVec, one_mulVec,
    one_mulVec] at h2
  funext k
  have := congrFun h2 k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

/-! ### Definitions -/

section
variable (L : LiftedAction E8Data.G r)

/-- The `so(16)` part of the trace: Cartan plus the fixed `D8` roots. -/
def tauD (a : Fin r → ZMod 2) : ℤ :=
  (L.S a).trace + ∑ x ∈ rootE8.filter IsD8, (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0)

/-- The half-spin part of the trace: the fixed roots outside `D8`. -/
def sigH (a : Fin r → ZMod 2) : ℤ :=
  ∑ x ∈ rootE8.filter (fun x => ¬ IsD8 x), (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0)

lemma trc_split (a : Fin r → ZMod 2) : trc L rootE8 a = tauD L a + sigH L a := by
  unfold trc tauD sigH
  rw [← Finset.sum_filter_add_sum_filter_not rootE8 IsD8]
  ring

/-- `S_a e_k = e_k`. -/
def FixPos (a : Fin r → ZMod 2) (k : Fin 8) : Prop :=
  fperm (L.S a) k = k ∧ fsign (L.S a) k = 1

open Classical in
/-- The trace of the spinor lift on `V = ℂ^16` (meaningful when `Δ(a,a) = 0`). -/
noncomputable def chiV (a : Fin r → ZMod 2) : ℤ :=
  ∑ k, if FixPos L a k then 2 * sgnZ (oo L a k) else 0

/-- The summand of the `D8` root sum in standard coordinates. -/
noncomputable def Gs (a : Fin r → ZMod 2) (X : Fin 8 → ℤ) : ℤ :=
  if Sbm (L.S a) *ᵥ X = X then sgnZ (Qm L a X) else 0

end

variable {L : LiftedAction E8Data.G r}

/-! ### From lattice roots to standard coordinates -/

lemma sgnZ_dbl (z : ZMod (2 ^ (r + 1))) : sgnZ (K11.dbl r z) = sgnZ z := by
  unfold sgnZ
  have : K11.dbl r z = 0 ↔ z = 0 := by
    constructor
    · intro h; exact K11.dbl_injective (h.trans (map_zero _).symm)
    · intro h; rw [h, map_zero]
  simp only [this]

lemma root_term (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) {x : Fin 8 → ℤ}
    (hx : IsD8 x) :
    (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) = Gs L a (stdOf x) := by
  unfold Gs
  rw [← stdOf_S (hL a) hx]
  by_cases h : L.S a *ᵥ x = x
  · rw [if_pos h, if_pos (by rw [h]), Qm_stdOf hL a hx, sgnZ_dbl]
    unfold Pm
    rw [h, CharTwo.add_self_eq_zero, emb_zero, add_zero]
  · rw [if_neg h, if_neg (fun h' => h (stdOf_inj (isD8_S (hL a) hx) hx h'))]

lemma rootsum_std (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) :
    ∑ x ∈ rootE8.filter IsD8, (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) =
      ∑ p ∈ idx112, Gs L a (rvI p) := by
  rw [Finset.sum_congr rfl (fun x hx => root_term hL a (Finset.mem_filter.1 hx).2)]
  rw [← Finset.sum_image (f := Gs L a) (fun x hx y hy h =>
    stdOf_inj (Finset.mem_filter.1 hx).2 (Finset.mem_filter.1 hy).2 h)]
  rw [D8roots_image, Finset.sum_image (fun p hp q hq h => rvI_injOn hp hq h)]

lemma sum_idx112 (F : Fin 8 × Fin 8 × Bool × Bool → ℤ) :
    ∑ p ∈ idx112, F p = ∑ i, ∑ j, if i < j then ∑ s, ∑ t, F (i, j, s, t) else 0 := by
  unfold idx112
  rw [Finset.sum_filter, Fintype.sum_prod_type]
  refine Finset.sum_congr rfl (fun i _ => ?_)
  rw [Fintype.sum_prod_type]
  refine Finset.sum_congr rfl (fun j _ => ?_)
  by_cases h : i < j
  · simp only [h, if_true]
    rw [Fintype.sum_prod_type]
  · simp [h]

end R24
end B905.LatticeL

end

/-! ## Part: former `B905L_R24_TauFormula.lean` -/

section

/-!
# Round 24 (part 4): proof of the `so(16)` trace formula

See `B905L_R24_Tau` for the statement.  Each `D8` root `±(e_i ± e_j)` is fixed by `S_a` only if
`i, j` are both fixed (with sign `+`) or form a 2-cycle of the signed permutation; the phases of
the fixed roots are read off from the spinor phases `Ω_a(e_i)` (`Qm_rv`, `Qm_R1`).
-/

open Matrix

namespace B905.LatticeL
namespace R24

open K11 R13 R16 R17 R18 R20 R21

variable {r : ℕ}

lemma emb_one_eq : emb (r + 1) (1 : ZMod 2) = 2 ^ (r + 1) := by
  unfold emb; rw [show (1 : ZMod 2).val = 1 from rfl]; simp

lemma Sbm_single {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (k : Fin 8) :
    Sbm S *ᵥ Pi.single k 1 = fsign S k • Pi.single (fperm S k) 1 := by
  funext i
  rw [mulVec_single_one_eq]
  show Sbm S i k = _
  rw [Sbm_apply hS]
  by_cases h : i = fperm S k
  · subst h; simp
  · simp [h]

lemma fsign_ne_zero (S : Matrix (Fin 8) (Fin 8) ℤ) (k : Fin 8) : fsign S k ≠ 0 := by
  rcases fsign_cases S k with h | h <;> rw [h] <;> norm_num

variable {L : LiftedAction E8Data.G r}

lemma quadUp_smul_single {n : ℕ} (E : Matrix (Fin n) (Fin n) ℤ) (k : Fin n) (t : ℤ) :
    quadUp E (t • Pi.single k 1) = 0 := by
  unfold quadUp
  have : ∀ i j : Fin n, (if i < j then E i j * (t • Pi.single k 1 : Fin n → ℤ) i *
      (t • Pi.single k 1 : Fin n → ℤ) j else 0) = 0 := by
    intro i j
    split_ifs with h
    · by_cases hi : i = k
      · have hj : j ≠ k := by rintro rfl; exact lt_irrefl _ (hi ▸ h)
        simp [Pi.single_apply, hj]
      · simp [Pi.single_apply, hi]
    · rfl
  rw [Finset.sum_eq_zero (fun i _ => Finset.sum_eq_zero (fun j _ => this i j))]
  simp

lemma Qm_smul_single (a : Fin r → ZMod 2) (k : Fin 8) (t : ℤ) :
    Qm L a (t • Pi.single k 1) = (t : ZMod (2 ^ (r + 1 + 1))) * oo L a k := by
  unfold Qm
  rw [quadUp_smul_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma isFrameStd_smul (k : Fin 8) {t : ℤ} (ht : t = 1 ∨ t = -1) :
    IsFrameStd (t • Pi.single k 1) := by
  rcases ht with rfl | rfl
  · exact ⟨k, Or.inl (one_smul _ _)⟩
  · exact ⟨k, Or.inr (neg_one_smul _ _)⟩

/-- `Ω_a(X) + Ω_a(S_a X) = 2^(r+1) q(a)`: the square of the spinor lift is `(-1)^{q(a)}`. -/
lemma Qm_R1 (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) {X : Fin 8 → ℤ}
    (hX : IsFrameStd X) :
    Qm L a X + Qm L a (Sbm (L.S a) *ᵥ X) = emb (r + 1) (Delta L a a) := by
  have h := Qm_cocycle hL a a hX
  rw [add_self_fun, Qm_zero] at h
  rw [← neg_of_two_torsion (two_emb (Delta L a a))]
  linear_combination -h

lemma rv_eq (i j : Fin 8) (s t : ℤ) :
    rv i j s t = t • Pi.single i 1 + (t * s) • Pi.single j 1 := by
  unfold rv; rw [smul_add, smul_smul]

lemma Sb_rv {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (i j : Fin 8) (s t : ℤ) :
    Sbm S *ᵥ rv i j s t =
      (t * fsign S i) • Pi.single (fperm S i) 1 + (t * s * fsign S j) • Pi.single (fperm S j) 1 := by
  rw [rv_eq, mulVec_add, mulVec_smul, mulVec_smul, Sbm_single hS, Sbm_single hS, smul_smul,
    smul_smul]

lemma smul_single_bil (E : Matrix (Fin 8) (Fin 8) ℤ) (i j : Fin 8) (t u : ℤ) :
    (t • Pi.single i 1 : Fin 8 → ℤ) ⬝ᵥ (E *ᵥ (u • Pi.single j 1)) = t * u * E i j := by
  rw [mulVec_smul, smul_dotProduct, dotProduct_smul, single_bil, smul_eq_mul, smul_eq_mul]
  ring

lemma Qm_rv (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2) (i j : Fin 8) (s t : ℤ) :
    Qm L a (rv i j s t) = (t : ZMod (2 ^ (r + 1 + 1))) * oo L a i +
      ((t * s : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo L a j +
      emb (r + 1) (((t * (t * s) * Bt (L.S a) i j : ℤ)) : ZMod 2) := by
  rw [rv_eq, Qm_add hL, Qm_smul_single, Qm_smul_single, smul_single_bil]

lemma Bt_apply {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (i j : Fin 8) :
    Bt S i j = Low i j - fsign S i * fsign S j * Low (fperm S i) (fperm S j) := by
  rw [Bt, Matrix.sub_apply, conjLow_apply hS]

lemma rv_apply_i (i j : Fin 8) (hij : i ≠ j) (s t : ℤ) : rv i j s t i = t := by
  simp [rv, hij]

lemma rv_apply_j (i j : Fin 8) (hij : i ≠ j) (s t : ℤ) : rv i j s t j = t * s := by
  simp [rv, hij.symm]

lemma rv_apply_other (i j m : Fin 8) (hi : m ≠ i) (hj : m ≠ j) (s t : ℤ) : rv i j s t m = 0 := by
  simp [rv, hi, hj]

lemma pm1_ne_zero {t : ℤ} (ht : t = 1 ∨ t = -1) : t ≠ 0 := by
  rcases ht with rfl | rfl <;> norm_num

lemma bsgn_cases (b : Bool) : bsgn b = 1 ∨ bsgn b = -1 := by
  cases b <;> simp [bsgn]

/-! ### Fixedness of the `D8` roots -/

section Fixed
variable {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) (hSS : S * S = 1)
include hS hSS

omit hSS in
lemma rv_fixed_A {i j : Fin 8} (hi : fperm S i = i) (hj : fperm S j = j) (fi : fsign S i = 1)
    (fj : fsign S j = 1) (s t : ℤ) : Sbm S *ᵥ rv i j s t = rv i j s t := by
  rw [Sb_rv hS, hi, hj, fi, fj, rv_eq, mul_one, mul_one]

omit hSS in
lemma rv_notfixed_A {i j : Fin 8} (hij : i ≠ j) (hi : fperm S i = i) (hj : fperm S j = j)
    (hf : ¬ (fsign S i = 1 ∧ fsign S j = 1)) {s t : ℤ} (hs : s = 1 ∨ s = -1)
    (ht : t = 1 ∨ t = -1) : Sbm S *ᵥ rv i j s t ≠ rv i j s t := by
  intro h
  rw [Sb_rv hS, hi, hj] at h
  by_cases fi : fsign S i = 1
  · have fj : fsign S j = -1 := by
      rcases fsign_cases S j with h' | h'
      · exact absurd ⟨fi, h'⟩ hf
      · exact h'
    have := congrFun h j
    rw [rv_apply_j i j hij] at this
    simp [hij.symm, fj] at this
    rcases hs with rfl | rfl <;> rcases ht with rfl | rfl <;> norm_num at this
  · have fi' : fsign S i = -1 := by
      rcases fsign_cases S i with h' | h'
      · exact absurd h' fi
      · exact h'
    have := congrFun h i
    rw [rv_apply_i i j hij] at this
    simp [hij, fi'] at this
    rcases ht with rfl | rfl <;> norm_num at this

lemma rv_B {i j : Fin 8} (hpi : fperm S i = j) {s t : ℤ} (hs : s = 1 ∨ s = -1) :
    Sbm S *ᵥ rv i j s t = (fsign S i * s) • rv i j s t := by
  have hpj : fperm S j = i := by rw [← hpi]; exact (fperm_invol hS hSS i).1
  have hf : fsign S j = fsign S i := by
    have h := (fperm_invol hS hSS i).2
    rw [hpi] at h
    calc fsign S j = fsign S j * (fsign S i * fsign S i) := by rw [fsign_sq]; ring
      _ = (fsign S j * fsign S i) * fsign S i := by ring
      _ = fsign S i := by rw [h]; ring
  rw [Sb_rv hS, hpi, hpj, hf, rv_eq, smul_add, smul_smul, smul_smul]
  have hs2 : s * s = 1 := by rcases hs with rfl | rfl <;> norm_num
  rw [add_comm]
  congr 1
  · congr 1; ring
  · congr 1
    rcases hs with rfl | rfl <;> ring

lemma rv_notfixed_C {i j : Fin 8} (hij : i ≠ j) (hA : ¬ (fperm S i = i ∧ fperm S j = j))
    (hB : fperm S i ≠ j) {s t : ℤ} (hs : s = 1 ∨ s = -1) (ht : t = 1 ∨ t = -1) :
    Sbm S *ᵥ rv i j s t ≠ rv i j s t := by
  intro h
  rw [Sb_rv hS] at h
  have hinj := fperm_inj hS hSS
  have hpp : fperm S i ≠ fperm S j := fun e => hij (hinj e)
  by_cases hi : fperm S i = i
  · have hj : fperm S j ≠ j := fun e => hA ⟨hi, e⟩
    have hji : fperm S j ≠ i := fun e => hpp (by rw [hi, e])
    have := congrFun h (fperm S j)
    rw [rv_apply_other i j _ hji hj] at this
    simp only [Pi.add_apply, Pi.smul_apply, Pi.single_apply, smul_eq_mul, if_neg hpp.symm,
      if_true, mul_zero, mul_one, zero_add] at this
    exact mul_ne_zero (mul_ne_zero (pm1_ne_zero ht) (pm1_ne_zero hs)) (fsign_ne_zero S j) this
  · have := congrFun h (fperm S i)
    rw [rv_apply_other i j _ hi hB] at this
    simp only [Pi.add_apply, Pi.smul_apply, Pi.single_apply, smul_eq_mul, if_neg hpp,
      if_true, mul_zero, mul_one, add_zero] at this
    exact mul_ne_zero (pm1_ne_zero ht) (fsign_ne_zero S i) this

end Fixed

/-! ### Values of the fixed roots -/

lemma sgnZ_neg' (z : ZMod (2 ^ (r + 1 + 1))) : sgnZ (-z) = sgnZ z := by
  unfold sgnZ; simp only [neg_eq_zero]

lemma sgnZ_add' {u v : ZMod (2 ^ (r + 1 + 1))} (hu : 2 * u = 0) (hv : 2 * v = 0) :
    sgnZ (u + v) = sgnZ u * sgnZ v := by
  apply R13.sgnZ_add (r := r + 1)
  · rcases two_torsion_cases' u hu with h | h
    · left; exact h
    · right; rw [h, emb_one_eq]
  · rcases two_torsion_cases' v hv with h | h
    · left; exact h
    · right; rw [h, emb_one_eq]

lemma sgnZ_emb (u : ZMod 2) : sgnZ (emb (r + 1) u) = if u = 0 then 1 else -1 := by
  unfold sgnZ
  fin_cases u
  · simp [emb_zero]
  · simp [emb_one_ne]


lemma pm_mul_two_torsion {t : ℤ} (ht : t = 1 ∨ t = -1) {u : ZMod (2 ^ (r + 1 + 1))}
    (hu : 2 * u = 0) : (t : ZMod (2 ^ (r + 1 + 1))) * u = u := by
  rcases ht with rfl | rfl
  · simp
  · push_cast; rw [neg_one_mul]; exact neg_of_two_torsion hu

lemma Low_sub_odd : ∀ i j : Fin 8, i ≠ j → (((Low i j - Low j i : ℤ)) : ZMod 2) = 1 := by decide

lemma pm_cast_two {t : ℤ} (ht : t = 1 ∨ t = -1) : ((t : ℤ) : ZMod 2) = 1 := by
  rcases ht with rfl | rfl <;> decide

/-! ### Pair sums -/

section Pairs
variable (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2)
include hL

lemma oo_two_of_fixed {k : Fin 8} (hk : fperm (L.S a) k = k) (fk : fsign (L.S a) k = 1) :
    2 * oo L a k = emb (r + 1) (Delta L a a) := by
  have h := Qm_R1 hL a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
  rw [Sbm_single (hL a), hk, fk, one_smul, Qm_single] at h
  rw [two_mul]; exact h

lemma pair_sum_A_fix {i j : Fin 8} (hi : fperm (L.S a) i = i)
    (hj : fperm (L.S a) j = j) (fi : fsign (L.S a) i = 1) (fj : fsign (L.S a) j = 1) :
    ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) =
      if Delta L a a = 0 then 4 * (sgnZ (oo L a i) * sgnZ (oo L a j)) else 0 := by
  have hBt : Bt (L.S a) i j = 0 := by rw [Bt_apply (hL a), hi, hj, fi, fj]; ring
  have hval : ∀ s t : Bool, Gs L a (rvI (i, j, s, t)) =
      sgnZ ((bsgn t : ZMod (2 ^ (r + 1 + 1))) * oo L a i +
        ((bsgn t * bsgn s : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo L a j) := by
    intro s t
    unfold Gs rvI
    rw [if_pos (rv_fixed_A (hL a) hi hj fi fj _ _), Qm_rv hL, hBt, mul_zero,
      Int.cast_zero, emb_zero, add_zero]
  simp only [hval]
  have h2i := oo_two_of_fixed hL a hi fi
  have h2j := oo_two_of_fixed hL a hj fj
  generalize oo L a i = u at h2i ⊢
  generalize oo L a j = v at h2j ⊢
  rcases zmod2_cases (Delta L a a) with hq | hq <;> rw [hq] at h2i h2j ⊢
  · rw [emb_zero] at h2i h2j
    rw [if_pos rfl]
    have hc : ∀ s t : Bool, sgnZ ((bsgn t : ZMod (2 ^ (r + 1 + 1))) * u +
        ((bsgn t * bsgn s : ℤ) : ZMod (2 ^ (r + 1 + 1))) * v) = sgnZ u * sgnZ v := by
      intro s t
      have h1 : (bsgn t * bsgn s = 1 ∨ bsgn t * bsgn s = -1) := by
        rcases bsgn_cases t with h | h <;> rcases bsgn_cases s with h' | h' <;> rw [h, h'] <;>
          norm_num
      rw [pm_mul_two_torsion (bsgn_cases t) h2i, pm_mul_two_torsion h1 h2j, sgnZ_add' h2i h2j]
    simp only [hc, Finset.sum_const, Finset.card_univ, Fintype.card_bool]
    ring
  · rw [if_neg (by decide)]
    simp only [Fintype.sum_bool, bsgn, if_true, Bool.false_eq_true, if_false]
    push_cast
    have e1 : sgnZ (-1 * u + 1 * v) = sgnZ (u + -1 * v) := by
      rw [← sgnZ_neg' (u + -1 * v)]; congr 1; ring
    have e2 : sgnZ (-1 * u + -1 * v) = sgnZ (u + v) := by
      rw [← sgnZ_neg' (u + v)]; congr 1; ring
    have e3 : sgnZ (1 * u + -1 * v) = sgnZ (u + -1 * v) := by congr 1; ring
    have e4 : sgnZ (1 * u + 1 * v) = sgnZ (u + v) := by congr 1; ring
    rw [e1, e2, e3, e4]
    have hw : 2 * (u + v) = 0 := by
      rw [mul_add, h2i, h2j, emb_self_add]
    have hv4 : 2 * (2 * v) = 0 := by rw [h2j, two_mul, emb_self_add]
    have hw' : u + -1 * v = (u + v) + emb (r + 1) 1 := by
      rw [← h2j]; linear_combination (-1 : ZMod (2 ^ (r + 1 + 1))) * hv4
    rw [hw']
    rcases two_torsion_cases' _ hw with h | h <;> rw [h]
    · simp [sgnZ, emb_one_ne]
    · rw [emb_self_add]; simp [sgnZ, emb_one_ne]

lemma pair_sum_A_nofix {i j : Fin 8} (hij : i ≠ j) (hi : fperm (L.S a) i = i)
    (hj : fperm (L.S a) j = j) (hf : ¬ (fsign (L.S a) i = 1 ∧ fsign (L.S a) j = 1)) :
    ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) = 0 := by
  refine Finset.sum_eq_zero (fun s _ => Finset.sum_eq_zero (fun t _ => ?_))
  unfold Gs rvI
  rw [if_neg (rv_notfixed_A (hL a) hij hi hj hf (bsgn_cases s) (bsgn_cases t))]

lemma pair_sum_C {i j : Fin 8} (hij : i ≠ j) (hA : ¬ (fperm (L.S a) i = i ∧ fperm (L.S a) j = j))
    (hB : fperm (L.S a) i ≠ j) :
    ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) = 0 := by
  refine Finset.sum_eq_zero (fun s _ => Finset.sum_eq_zero (fun t _ => ?_))
  unfold Gs rvI
  rw [if_neg (rv_notfixed_C (hL a) (S_invol L a) hij hA hB (bsgn_cases s) (bsgn_cases t))]

lemma pair_sum_B {i j : Fin 8} (hij : i ≠ j) (hpi : fperm (L.S a) i = j) :
    ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) = if Delta L a a = 0 then -2 else 2 := by
  have hS := hL a
  have hSS := S_invol L a
  have hpj : fperm (L.S a) j = i := by rw [← hpi]; exact (fperm_invol hS hSS i).1
  have hf : fsign (L.S a) j = fsign (L.S a) i := by
    have h := (fperm_invol hS hSS i).2
    rw [hpi] at h
    calc fsign (L.S a) j = fsign (L.S a) j * (fsign (L.S a) i * fsign (L.S a) i) := by
          rw [fsign_sq]; ring
      _ = (fsign (L.S a) j * fsign (L.S a) i) * fsign (L.S a) i := by ring
      _ = fsign (L.S a) i := by rw [h]; ring
  -- the value at a fixed root
  have hfixval : ∀ s t : ℤ, s = fsign (L.S a) i → (t = 1 ∨ t = -1) →
      Qm L a (rv i j s t) = emb (r + 1) (Delta L a a + 1) := by
    intro s t hs ht
    have hX : IsFrameStd (t • Pi.single i 1) := isFrameStd_smul i ht
    have hSX : Sbm (L.S a) *ᵥ (t • Pi.single i 1) = (t * s) • Pi.single j 1 := by
      rw [mulVec_smul, Sbm_single hS, hpi, smul_smul, hs]
    have hrv : rv i j s t = t • Pi.single i 1 + Sbm (L.S a) *ᵥ (t • Pi.single i 1) := by
      rw [hSX, rv_eq]
    rw [hrv, Qm_add hL, Qm_R1 hL a hX, hSX, smul_single_bil, Bt_apply hS, hpi, hpj, hf,
      fsign_sq, one_mul, emb_add]
    congr 2
    have hs' : s = 1 ∨ s = -1 := by rw [hs]; exact fsign_cases _ _
    push_cast
    rw [pm_cast_two ht, pm_cast_two hs']
    have := Low_sub_odd i j hij
    push_cast at this
    rw [this]; ring
  have hterm : ∀ s t : Bool, Gs L a (rvI (i, j, s, t)) =
      if bsgn s = fsign (L.S a) i then sgnZ (emb (r + 1) (Delta L a a + 1)) else 0 := by
    intro s t
    unfold Gs rvI
    simp only
    rw [rv_B hS hSS hpi (bsgn_cases s)]
    by_cases hs : bsgn s = fsign (L.S a) i
    · rw [if_pos hs]
      have h1 : fsign (L.S a) i * bsgn s = 1 := by rw [hs, fsign_sq]
      rw [h1, one_smul, if_pos rfl, hfixval _ _ hs (bsgn_cases t)]
    · rw [if_neg hs, if_neg]
      intro h
      have h1 : fsign (L.S a) i * bsgn s = -1 := by
        rcases fsign_cases (L.S a) i with h2 | h2 <;> rcases bsgn_cases s with h3 | h3 <;>
          simp_all
      rw [h1, neg_one_smul] at h
      have h2 := congrFun h i
      rw [Pi.neg_apply, rv_apply_i i j hij] at h2
      have := pm1_ne_zero (bsgn_cases t)
      omega
  simp only [hterm, Finset.sum_const, Finset.card_univ, Fintype.card_bool]
  rw [sgnZ_emb]
  rcases fsign_cases (L.S a) i with h | h <;>
  rcases zmod2_cases (Delta L a a) with hq | hq <;>
    simp [bsgn, h, hq] <;> decide

end Pairs

/-! ### Assembling the formula -/

lemma trace_Sbm {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) :
    S.trace = (Sbm S).trace := by
  have h1 : (dcL * (dc * S)).trace = (dc * S * dcL).trace := Matrix.trace_mul_comm _ _
  rw [← Matrix.mul_assoc, dcL_mul_dc, dcSdcL_four hS, Matrix.smul_mul, Matrix.one_mul,
    Matrix.trace_smul, Matrix.trace_smul, smul_eq_mul, smul_eq_mul] at h1
  omega

lemma trace_Sbm_eq {S : Matrix (Fin 8) (Fin 8) ℤ} (hS : IsFrameMonomial S) :
    (Sbm S).trace = ∑ k, if fperm S k = k then fsign S k else 0 := by
  unfold Matrix.trace
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [Matrix.diag_apply, Sbm_apply hS]
  by_cases h : fperm S k = k
  · rw [if_pos h.symm, if_pos h]
  · rw [if_neg (Ne.symm h), if_neg h]

lemma sum_lt_sym (f : Fin 8 → Fin 8 → ℤ) (hf : ∀ i j, f i j = f j i) :
    2 * ∑ i, ∑ j, (if i < j then f i j else 0) = ∑ i, ∑ j, f i j - ∑ i, f i i := by
  have h : ∀ i j, f i j = (if i < j then f i j else 0) + (if j < i then f j i else 0) +
      (if i = j then f i i else 0) := by
    intro i j
    rcases lt_trichotomy i j with h | rfl | h
    · simp [h, h.ne, not_lt.2 h.le]
    · simp
    · simp [h, h.ne', not_lt.2 h.le, hf i j]
  have e : ∑ i, ∑ j, f i j = ∑ i, ∑ j, (if i < j then f i j else 0) +
      ∑ i, ∑ j, (if j < i then f j i else 0) + ∑ i, f i i := by
    rw [Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => h i j))]
    simp only [Finset.sum_add_distrib, Finset.sum_ite_eq, Finset.mem_univ, if_true]
  rw [e, Finset.sum_comm (f := fun i j => if j < i then f j i else 0)]
  ring

section Assemble
variable (L) in
open Classical in
/-- `η_k = sgn Ω_a(e_k)` if `S_a e_k = e_k`, else `0`. -/
noncomputable def etaV (a : Fin r → ZMod 2) (k : Fin 8) : ℤ :=
  if FixPos L a k then sgnZ (oo L a k) else 0

variable (L) in
open Classical in
/-- Indicator of the `2`-cycle `{i, j}` of the signed permutation. -/
noncomputable def cpair (a : Fin r → ZMod 2) (i j : Fin 8) : ℤ :=
  if fperm (L.S a) i = j ∧ i ≠ j then 1 else 0

variable (hL : ∀ a, IsFrameMonomial (L.S a)) (a : Fin r → ZMod 2)
include hL

lemma pair_val {i j : Fin 8} (hij : i ≠ j) :
    ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) =
      if Delta L a a = 0 then 4 * (etaV L a i * etaV L a j) - 2 * cpair L a i j
      else 2 * cpair L a i j := by
  by_cases hB : fperm (L.S a) i = j
  · have hi : ¬ FixPos L a i := fun h => hij (h.1.symm.trans hB)
    rw [pair_sum_B hL a hij hB]
    simp [etaV, cpair, hi, hB, hij]
  · have hc : cpair L a i j = 0 := by simp [cpair, hB]
    rw [hc]
    by_cases hA : fperm (L.S a) i = i ∧ fperm (L.S a) j = j
    · by_cases hf : fsign (L.S a) i = 1 ∧ fsign (L.S a) j = 1
      · rw [pair_sum_A_fix hL a hA.1 hA.2 hf.1 hf.2]
        have h1 : FixPos L a i := ⟨hA.1, hf.1⟩
        have h2 : FixPos L a j := ⟨hA.2, hf.2⟩
        simp [etaV, h1, h2]
      · rw [pair_sum_A_nofix hL a hij hA.1 hA.2 hf]
        have : etaV L a i * etaV L a j = 0 := by
          by_cases h1 : FixPos L a i
          · have h2 : ¬ FixPos L a j := fun h2 => hf ⟨h1.2, h2.2⟩
            simp [etaV, h2]
          · simp [etaV, h1]
        simp [this]
    · rw [pair_sum_C hL a hij hA hB]
      have : etaV L a i * etaV L a j = 0 := by
        by_cases h1 : FixPos L a i
        · have h2 : ¬ FixPos L a j := fun h2 => hA ⟨h1.1, h2.1⟩
          simp [etaV, h2]
        · simp [etaV, h1]
      simp [this]

lemma cpair_symm (i j : Fin 8) : cpair L a i j = cpair L a j i := by
  have hS := hL a
  have hSS := S_invol L a
  unfold cpair
  congr 1
  apply propext
  constructor
  · rintro ⟨h, h'⟩; exact ⟨by rw [← h]; exact (fperm_invol hS hSS i).1, Ne.symm h'⟩
  · rintro ⟨h, h'⟩; exact ⟨by rw [← h]; exact (fperm_invol hS hSS j).1, Ne.symm h'⟩

omit hL in
lemma cpair_row (i : Fin 8) :
    ∑ j, cpair L a i j = if fperm (L.S a) i = i then 0 else 1 := by
  unfold cpair
  by_cases h : fperm (L.S a) i = i
  · rw [if_pos h]
    refine Finset.sum_eq_zero (fun j _ => ?_)
    rw [if_neg]; rintro ⟨h1, h2⟩; exact h2 (h.symm.trans h1)
  · rw [if_neg h]
    rw [Finset.sum_eq_single (fperm (L.S a) i)]
    · rw [if_pos ⟨rfl, Ne.symm h⟩]
    · intro j _ hj; rw [if_neg]; rintro ⟨h1, _⟩; exact hj h1.symm
    · intro h'; exact absurd (Finset.mem_univ _) h'

omit hL in
lemma cpair_self (i : Fin 8) : cpair L a i i = 0 := by simp [cpair]

lemma tauD_pairs :
    tauD L a = (∑ k, if fperm (L.S a) k = k then fsign (L.S a) k else 0) +
      ∑ i, ∑ j, if i < j then ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) else 0 := by
  unfold tauD
  rw [rootsum_std hL, sum_idx112, trace_Sbm (hL a), trace_Sbm_eq (hL a)]

omit hL in
lemma chiV_eq : chiV L a = 2 * ∑ k, etaV L a k := by
  unfold chiV etaV
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  split_ifs <;> ring

lemma no_neg_fixed_of_q1 (hq : Delta L a a = 1) {k : Fin 8} (hk : fperm (L.S a) k = k) :
    fsign (L.S a) k = 1 := by
  rcases fsign_cases (L.S a) k with h | h
  · exact h
  · exfalso
    have h1 := Qm_R1 hL a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
    rw [Sbm_single (hL a), hk, h, neg_one_smul, Qm_neg hL, add_neg_cancel, hq] at h1
    exact emb_one_ne h1.symm

/-- **The `so(16)` trace formula**, case `q(a) = 0`. -/
theorem tau_formula_q0 (hq : Delta L a a = 0) : 2 * tauD L a = chiV L a ^ 2 - 16 := by
  have hP : ∀ i j : Fin 8, (if i < j then ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) else 0) =
      if i < j then 4 * (etaV L a i * etaV L a j) - 2 * cpair L a i j else 0 := by
    intro i j
    split_ifs with h
    · rw [pair_val hL a h.ne, if_pos hq]
    · rfl
  rw [tauD_pairs hL, Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => hP i j)),
    mul_add, sum_lt_sym _ (fun i j => by rw [cpair_symm hL a i j]; ring), chiV_eq]
  simp only [Finset.sum_sub_distrib, ← Finset.mul_sum, cpair_row, cpair_self]
  rw [← Finset.sum_mul, Finset.sum_const_zero]
  have hpt : ∀ k : Fin 8, 2 * (if fperm (L.S a) k = k then fsign (L.S a) k else 0) -
      2 * (if fperm (L.S a) k = k then 0 else 1) - 4 * (etaV L a k * etaV L a k) = -2 := by
    intro k
    unfold etaV FixPos
    by_cases h1 : fperm (L.S a) k = k
    · rcases fsign_cases (L.S a) k with h2 | h2
      · simp only [h1, h2, and_self, if_true]
        unfold sgnZ; split_ifs <;> norm_num
      · simp [h1, h2]
    · simp [h1]
  have hsum := Finset.sum_congr rfl (fun k (_ : k ∈ Finset.univ) => hpt k)
  simp only [Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin] at hsum
  norm_num at hsum
  linear_combination hsum

/-- **The `so(16)` trace formula**, case `q(a) = 1`. -/
theorem tau_formula_q1 (hq : Delta L a a = 1) : tauD L a = 8 := by
  have hP : ∀ i j : Fin 8, (if i < j then ∑ s, ∑ t, Gs L a (rvI (i, j, s, t)) else 0) =
      if i < j then 2 * cpair L a i j else 0 := by
    intro i j
    split_ifs with h
    · rw [pair_val hL a h.ne, if_neg (by rw [hq]; decide)]
    · rfl
  have h2 := sum_lt_sym (fun i j => 2 * cpair L a i j) (fun i j => by beta_reduce; rw [cpair_symm hL a i j])
  simp only [← Finset.mul_sum, cpair_row, cpair_self] at h2
  rw [tauD_pairs hL, Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => hP i j))]
  have hpt : ∀ k : Fin 8, (if fperm (L.S a) k = k then fsign (L.S a) k else 0) +
      (if fperm (L.S a) k = k then 0 else 1) = 1 := by
    intro k
    by_cases h1 : fperm (L.S a) k = k
    · simp [h1, no_neg_fixed_of_q1 hL a hq h1]
    · simp [h1]
  have hsum := Finset.sum_congr rfl (fun k (_ : k ∈ Finset.univ) => hpt k)
  simp only [Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin] at hsum
  norm_num at hsum h2
  have h3 : (∑ i, ∑ j, if i < j then 2 * cpair L a i j else 0) =
      ∑ i, if fperm (L.S a) i = i then (0 : ℤ) else 1 := by linarith
  linear_combination hsum + h3
end Assemble

end R24
end B905.LatticeL

end
