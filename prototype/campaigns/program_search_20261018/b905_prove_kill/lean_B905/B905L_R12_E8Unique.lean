import B905L_R12_GramData

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 12: uniqueness of the even unimodular lattice of rank 8

Starting from the orthogonal root frame `V` (`exists_frame_matrix`, `Vᵀ G V = 2·I`,
`V Vᵀ G = 2·I`), the frame coordinates `m(y) = Vᵀ G y` identify the lattice with
`{m ∈ ℤ⁸ : m mod 2 ∈ C}` under the form `m·m'/2`, where `C` is a binary code of length 8.

* `frame_inner`, `frame_lift`, `frame_selfdual`: integral facts about frame coordinates
  (self-duality uses `adj G · G = 1`).
* `frameCode_selforth`, `frameCode_dual`, `frameCode_no_weight_two`, `frameCode_finrank`:
  `C` is self-dual, has no word of weight 2 (evenness), and has dimension 4 (rank–nullity).
* `code_coordinates`: such a code has three words `a, b, c` with `j ↦ (a j, b j, c j)` a
  bijection onto `(ZMod 2)³`, i.e. `C` is the extended Hamming code `RM(1,3)`.
* `even_unimodular_eight_equiv_E8`, `gramData8_equiv_E8`, `gramData8_equiv_E8_unimodular`:
  every positive-definite even unimodular Gram matrix of size 8 is integrally equivalent to the
  Cartan matrix `E8` of `B905L.lean` (`Pᵀ G P = E8`, `det P = ±1`).
-/

open Matrix

namespace B905.LatticeL.R12

section Integral

variable {G V : Matrix (Fin 8) (Fin 8) ℤ}

/-- In frame coordinates `m(y) = Vᵀ G y` the form becomes `m(y)·m(z) = 2 (y·Gz)`. -/
lemma frame_inner (hsymm : Gᵀ = G)
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ)) (y z : Fin 8 → ℤ) :
    ((Vᵀ * G) *ᵥ y) ⬝ᵥ ((Vᵀ * G) *ᵥ z) = 2 * (y ⬝ᵥ (G *ᵥ z)) := by
  have hAA : (Vᵀ * G)ᵀ * (Vᵀ * G) = (2 : ℤ) • G := by
    rw [transpose_mul, transpose_transpose, hsymm]
    rw [show G * V * (Vᵀ * G) = G * (V * Vᵀ * G) by simp only [Matrix.mul_assoc]]
    rw [hVV, Matrix.mul_smul, Matrix.mul_one]
  rw [← vecMul_transpose, ← dotProduct_mulVec, mulVec_mulVec, hAA, smul_mulVec, dotProduct_smul,
    smul_eq_mul]

lemma frame_coord_V (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    (t : Fin 8 → ℤ) : (Vᵀ * G) *ᵥ (V *ᵥ t) = (2 : ℤ) • t := by
  rw [mulVec_mulVec, hVGV, smul_mulVec, one_mulVec]

/-- Parity closure of the frame image. -/
lemma frame_lift (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    (y : Fin 8 → ℤ) (D : Fin 8 → ℤ) (hD : ∀ i, 2 ∣ D i - ((Vᵀ * G) *ᵥ y) i) :
    ∃ y' : Fin 8 → ℤ, (Vᵀ * G) *ᵥ y' = D := by
  choose t ht using hD
  refine ⟨y + V *ᵥ t, ?_⟩
  rw [mulVec_add, frame_coord_V hVGV]
  funext i
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
  linarith [ht i]

/-- Self-duality of the frame image: a vector with even products against every frame
coordinate vector is itself a frame coordinate vector. -/
lemma frame_selfdual (hsymm : Gᵀ = G) (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    (D : Fin 8 → ℤ) (hD : ∀ y, 2 ∣ D ⬝ᵥ ((Vᵀ * G) *ᵥ y)) :
    ∃ y : Fin 8 → ℤ, (Vᵀ * G) *ᵥ y = D := by
  have hw : ∀ i, 2 ∣ (G *ᵥ (V *ᵥ D)) i := by
    intro i
    have hsym : ∀ a b, G a b = G b a := fun a b => by
      have := congrFun (congrFun hsymm b) a
      simpa [transpose_apply] using this
    have h := hD (Pi.single i 1)
    have e : (G *ᵥ (V *ᵥ D)) i = D ⬝ᵥ ((Vᵀ * G) *ᵥ Pi.single i 1) := by
      simp only [mulVec, dotProduct, mul_apply, transpose_apply, Pi.single_apply, mul_ite,
        mul_one, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true, Finset.mul_sum]
      rw [Finset.sum_comm]
      apply Finset.sum_congr rfl
      intro k _
      apply Finset.sum_congr rfl
      intro l _
      rw [hsym]
      ring
    rw [e]
    exact h
  choose w hw using hw
  have hadj : G.adjugate * G = 1 := by
    rw [adjugate_mul, hdet, one_smul]
  have hadj' : G * G.adjugate = 1 := by
    rw [mul_adjugate, hdet, one_smul]
  refine ⟨G.adjugate *ᵥ w, ?_⟩
  have hVD : V *ᵥ D = (2 : ℤ) • (G.adjugate *ᵥ w) := by
    have : G *ᵥ (V *ᵥ D) = (2 : ℤ) • w := funext fun i => by simp [hw i]
    calc V *ᵥ D = G.adjugate *ᵥ (G *ᵥ (V *ᵥ D)) := by
          rw [mulVec_mulVec (V *ᵥ D) G.adjugate G, hadj, one_mulVec]
      _ = G.adjugate *ᵥ ((2 : ℤ) • w) := by rw [this]
      _ = (2 : ℤ) • (G.adjugate *ᵥ w) := mulVec_smul _ _ _
  have h3 : (2 : ℤ) • ((Vᵀ * G) *ᵥ (G.adjugate *ᵥ w)) = (2 : ℤ) • D := by
    rw [← mulVec_smul, ← hVD, mulVec_mulVec, hVGV, smul_mulVec, one_mulVec]
  funext i
  have := congrFun h3 i
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

end Integral


section Code

/-- Elements of `ZMod 2` are idempotent. -/
lemma zmod2_mul_self (u : ZMod 2) : u * u = u := by
  fin_cases u <;> rfl

lemma zmod2_add_self (u : ZMod 2) : u + u = 0 := by
  fin_cases u <;> rfl

variable (C : Submodule (ZMod 2) (Fin 8 → ZMod 2))

/-- The all-ones word lies in a self-dual code. -/
lemma one_mem_code (h1 : ∀ x ∈ C, ∀ x' ∈ C, x ⬝ᵥ x' = 0)
    (h2 : ∀ d : Fin 8 → ZMod 2, (∀ x ∈ C, d ⬝ᵥ x = 0) → d ∈ C) : (fun _ => 1) ∈ C := by
  apply h2
  intro x hx
  have := h1 x hx x hx
  simp only [dotProduct, zmod2_mul_self] at this
  simpa [dotProduct] using this

/-- In a self-dual code without words of weight `2`, any two coordinates are separated. -/
lemma code_separates (h2 : ∀ d : Fin 8 → ZMod 2, (∀ x ∈ C, d ⬝ᵥ x = 0) → d ∈ C)
    (h3 : ∀ j k : Fin 8, j ≠ k → Pi.single j 1 + Pi.single k 1 ∉ C)
    (j k : Fin 8) (hjk : j ≠ k) : ∃ x ∈ C, x j ≠ x k := by
  by_contra hcon
  push_neg at hcon
  apply h3 j k hjk
  apply h2
  intro x hx
  rw [add_dotProduct, single_one_dotProduct, single_one_dotProduct, hcon x hx, zmod2_add_self]

/-- Triangular separation forces linear independence. -/
lemma five_indep (a b c e : Fin 8 → ZMod 2) (j1 k1 j2 k2 j3 k3 j4 k4 : Fin 8)
    (ha1 : a j1 ≠ a k1)
    (ha2 : a j2 = a k2) (hb2 : b j2 ≠ b k2)
    (ha3 : a j3 = a k3) (hb3 : b j3 = b k3) (hc3 : c j3 ≠ c k3)
    (ha4 : a j4 = a k4) (hb4 : b j4 = b k4) (hc4 : c j4 = c k4) (he4 : e j4 ≠ e k4) :
    LinearIndependent (ZMod 2) ![(fun _ => (1 : ZMod 2)), a, b, c, e] := by
  rw [Fintype.linearIndependent_iff]
  intro g hg
  have ev : ∀ j, g 0 + g 1 * a j + g 2 * b j + g 3 * c j + g 4 * e j = 0 := by
    intro j
    have := congrFun hg j
    simpa [Fin.sum_univ_five] using this
  have g4 : g 4 = 0 := by
    have h : g 4 * (e j4 - e k4) = 0 := by
      linear_combination ev j4 - ev k4 - g 1 * ha4 - g 2 * hb4 - g 3 * hc4
    rcases mul_eq_zero.mp h with h | h
    · exact h
    · exact absurd (sub_eq_zero.mp h) he4
  have g3 : g 3 = 0 := by
    have h : g 3 * (c j3 - c k3) = 0 := by
      linear_combination ev j3 - ev k3 - g 1 * ha3 - g 2 * hb3 - (e j3 - e k3) * g4
    rcases mul_eq_zero.mp h with h | h
    · exact h
    · exact absurd (sub_eq_zero.mp h) hc3
  have g2 : g 2 = 0 := by
    have h : g 2 * (b j2 - b k2) = 0 := by
      linear_combination ev j2 - ev k2 - g 1 * ha2 - (c j2 - c k2) * g3 - (e j2 - e k2) * g4
    rcases mul_eq_zero.mp h with h | h
    · exact h
    · exact absurd (sub_eq_zero.mp h) hb2
  have g1 : g 1 = 0 := by
    have h : g 1 * (a j1 - a k1) = 0 := by
      linear_combination ev j1 - ev k1 - (b j1 - b k1) * g2 - (c j1 - c k1) * g3 -
        (e j1 - e k1) * g4
    rcases mul_eq_zero.mp h with h | h
    · exact h
    · exact absurd (sub_eq_zero.mp h) ha1
  have g0 : g 0 = 0 := by
    linear_combination ev j1 - a j1 * g1 - b j1 * g2 - c j1 * g3 - e j1 * g4
  intro i
  fin_cases i
  · exact g0
  · exact g1
  · exact g2
  · exact g3
  · exact g4

/-- **Coordinates of a self-dual doubly-even code of length 8.** If `C` is self-dual (as encoded
by `h1`, `h2`), has dimension `4` and no word of weight `2`, there are words `a, b, c ∈ C` such
that `j ↦ (a j, b j, c j)` is a bijection `Fin 8 → (ZMod 2)³`. (Hence `C` is the extended
Hamming code, i.e. the first order Reed–Muller code `RM(1,3)`, in suitable coordinates.) -/
lemma code_coordinates (h1 : ∀ x ∈ C, ∀ x' ∈ C, x ⬝ᵥ x' = 0)
    (h2 : ∀ d : Fin 8 → ZMod 2, (∀ x ∈ C, d ⬝ᵥ x = 0) → d ∈ C)
    (h3 : ∀ j k : Fin 8, j ≠ k → Pi.single j 1 + Pi.single k 1 ∉ C)
    (hdim : Module.finrank (ZMod 2) C = 4) :
    ∃ a ∈ C, ∃ b ∈ C, ∃ c ∈ C,
      Function.Injective (fun j : Fin 8 => (a j, b j, c j)) := by
  have sep := code_separates C h2 h3
  obtain ⟨a, haC, ha1⟩ := sep 0 1 (by decide)
  obtain ⟨j2, k2, hjk2, ha2⟩ := Fintype.exists_ne_map_eq_of_card_lt a (by simp)
  obtain ⟨b, hbC, hb2⟩ := sep j2 k2 hjk2
  obtain ⟨j3, k3, hjk3, hab3⟩ :=
    Fintype.exists_ne_map_eq_of_card_lt (fun j => (a j, b j)) (by simp)
  obtain ⟨c, hcC, hc3⟩ := sep j3 k3 hjk3
  refine ⟨a, haC, b, hbC, c, hcC, ?_⟩
  intro j4 k4 h4
  by_contra hjk4
  obtain ⟨e, heC, he4⟩ := sep j4 k4 hjk4
  simp only [Prod.mk.injEq] at h4 hab3
  have hind := five_indep a b c e 0 1 j2 k2 j3 k3 j4 k4 ha1 ha2 hb2 hab3.1 hab3.2 hc3
    h4.1 h4.2.1 h4.2.2 he4
  have hmem : ∀ i, ![(fun _ => (1 : ZMod 2)), a, b, c, e] i ∈ C := by
    intro i
    fin_cases i
    · exact one_mem_code C h1 h2
    · exact haC
    · exact hbC
    · exact hcC
    · exact heC
  let v : Fin 5 → C := fun i => ⟨_, hmem i⟩
  have hv : LinearIndependent (ZMod 2) v := by
    apply LinearIndependent.of_comp C.subtype
    exact hind
  have := hv.fintype_card_le_finrank
  rw [hdim] at this
  simp at this

end Code


section FrameCode

variable {G V : Matrix (Fin 8) (Fin 8) ℤ}

/-- The mod-2 reduction of the frame coordinate matrix `Vᵀ G`. -/
def frameCodeMatrix (G V : Matrix (Fin 8) (Fin 8) ℤ) : Matrix (Fin 8) (Fin 8) (ZMod 2) :=
  (Vᵀ * G).map (Int.cast : ℤ → ZMod 2)

/-- The binary code `C = (Vᵀ G ℤ⁸ mod 2)` of the frame `V`. -/
def frameCode (G V : Matrix (Fin 8) (Fin 8) ℤ) : Submodule (ZMod 2) (Fin 8 → ZMod 2) :=
  LinearMap.range (frameCodeMatrix G V).mulVecLin

lemma frameCodeMatrix_mulVec (y : Fin 8 → ℤ) :
    frameCodeMatrix G V *ᵥ (fun i => (y i : ZMod 2)) = fun i => (((Vᵀ * G) *ᵥ y) i : ZMod 2) := by
  funext i
  have := RingHom.map_mulVec (Int.castRingHom (ZMod 2)) (Vᵀ * G) y i
  simp only [Int.coe_castRingHom] at this
  rw [this]
  rfl

lemma zmod2_intCast_val (u : ZMod 2) : (((u.val : ℕ) : ℤ) : ZMod 2) = u := by
  fin_cases u <;> rfl

lemma mem_frameCode_iff (x : Fin 8 → ZMod 2) :
    x ∈ frameCode G V ↔ ∃ y : Fin 8 → ℤ, ∀ i, (((Vᵀ * G) *ᵥ y) i : ZMod 2) = x i := by
  constructor
  · rintro ⟨z, rfl⟩
    refine ⟨fun i => ((z i).val : ℤ), fun i => ?_⟩
    have hz : (fun i => ((((z i).val : ℕ) : ℤ) : ZMod 2)) = z := funext fun i => zmod2_intCast_val _
    rw [← congrFun (frameCodeMatrix_mulVec (G := G) (V := V) (fun i => ((z i).val : ℤ))) i]
    simp only [Matrix.mulVecLin_apply]
    rw [hz]
  · rintro ⟨y, hy⟩
    refine ⟨fun i => (y i : ZMod 2), ?_⟩
    simp only [Matrix.mulVecLin_apply]
    rw [frameCodeMatrix_mulVec]
    exact funext hy

lemma two_dvd_of_zmod2 (a : ℤ) (h : (a : ZMod 2) = 0) : 2 ∣ a := by
  have := (ZMod.intCast_zmod_eq_zero_iff_dvd a 2).mp h
  exact_mod_cast this

lemma intCast_dotProduct (u v : Fin 8 → ℤ) :
    ((u ⬝ᵥ v : ℤ) : ZMod 2) = (fun i => (u i : ZMod 2)) ⬝ᵥ (fun i => (v i : ZMod 2)) := by
  simp [dotProduct]

/-- Lifting a codeword with prescribed integral representative. -/
lemma frameCode_lift (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    {x : Fin 8 → ZMod 2} (hx : x ∈ frameCode G V) (D : Fin 8 → ℤ)
    (hD : ∀ i, (D i : ZMod 2) = x i) : ∃ y : Fin 8 → ℤ, (Vᵀ * G) *ᵥ y = D := by
  obtain ⟨y, hy⟩ := (mem_frameCode_iff x).mp hx
  apply frame_lift hVGV y D
  intro i
  apply two_dvd_of_zmod2
  rw [Int.cast_sub, hD, hy, sub_self]

lemma frameCode_selforth (hsymm : Gᵀ = G)
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ)) :
    ∀ x ∈ frameCode G V, ∀ x' ∈ frameCode G V, x ⬝ᵥ x' = 0 := by
  intro x hx x' hx'
  obtain ⟨y, hy⟩ := (mem_frameCode_iff x).mp hx
  obtain ⟨y', hy'⟩ := (mem_frameCode_iff x').mp hx'
  have e1 : x = fun i => (((Vᵀ * G) *ᵥ y) i : ZMod 2) := funext fun i => (hy i).symm
  have e2 : x' = fun i => (((Vᵀ * G) *ᵥ y') i : ZMod 2) := funext fun i => (hy' i).symm
  rw [e1, e2, ← intCast_dotProduct, frame_inner hsymm hVV, Int.cast_mul]
  have : ((2 : ℤ) : ZMod 2) = 0 := rfl
  rw [this, zero_mul]

lemma frameCode_dual (hsymm : Gᵀ = G) (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ)) :
    ∀ d : Fin 8 → ZMod 2, (∀ x ∈ frameCode G V, d ⬝ᵥ x = 0) → d ∈ frameCode G V := by
  intro d hd
  obtain ⟨y, hy⟩ := frame_selfdual hsymm hdet hVGV (fun i => ((d i).val : ℤ)) (by
    intro y
    apply two_dvd_of_zmod2
    rw [intCast_dotProduct]
    have hz : (fun i => ((((d i).val : ℕ) : ℤ) : ZMod 2)) = d :=
      funext fun i => zmod2_intCast_val _
    rw [hz]
    apply hd
    exact (mem_frameCode_iff _).mpr ⟨y, fun i => rfl⟩)
  exact (mem_frameCode_iff d).mpr ⟨y, fun i => by rw [hy]; exact zmod2_intCast_val _⟩

lemma frameCode_no_weight_two (hsymm : Gᵀ = G) (heven : ∀ i, 2 ∣ G i i)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ)) :
    ∀ j k : Fin 8, j ≠ k → Pi.single j 1 + Pi.single k 1 ∉ frameCode G V := by
  intro j k hjk hmem
  obtain ⟨y, hy⟩ := frameCode_lift hVGV hmem
    ((Pi.single j 1 : Fin 8 → ℤ) + Pi.single k 1) (by
      intro i
      rcases eq_or_ne i j with rfl | hij
      · simp [hjk]
      · rcases eq_or_ne i k with rfl | hik
        · simp [hij]
        · simp [hij, hik])
  have h := frame_inner hsymm hVV y y
  rw [hy] at h
  have h2 : ((Pi.single j 1 : Fin 8 → ℤ) + Pi.single k 1) ⬝ᵥ
      ((Pi.single j 1 : Fin 8 → ℤ) + Pi.single k 1) = 2 := by
    rw [add_dotProduct, single_one_dotProduct, single_one_dotProduct]
    simp only [Pi.add_apply, Pi.single_apply, if_neg hjk, if_neg (Ne.symm hjk)]
    norm_num
  rw [h2] at h
  have h3 := quad_even G hsymm heven y
  omega

lemma frameCode_finrank (hsymm : Gᵀ = G) (hdet : G.det = 1)
    (hVGV : Vᵀ * G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ))
    (hVV : V * Vᵀ * G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ)) :
    Module.finrank (ZMod 2) (frameCode G V) = 4 := by
  set M := frameCodeMatrix G V
  have hker : frameCode G V = LinearMap.ker Mᵀ.mulVecLin := by
    ext x
    rw [LinearMap.mem_ker, Matrix.mulVecLin_apply]
    constructor
    · intro hx
      funext i
      have hcol : M *ᵥ Pi.single i 1 ∈ frameCode G V := ⟨Pi.single i 1, rfl⟩
      have := frameCode_selforth hsymm hVV x hx _ hcol
      rw [Pi.zero_apply, ← this]
      simp only [mulVec, dotProduct, transpose_apply, Pi.single_apply, mul_ite, mul_one,
        mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
      apply Finset.sum_congr rfl
      intro k _
      ring
    · intro hx
      apply frameCode_dual hsymm hdet hVGV
      rintro _ ⟨z, rfl⟩
      rw [Matrix.mulVecLin_apply, dotProduct_mulVec, ← mulVec_transpose, hx, zero_dotProduct]
  have hrn := LinearMap.finrank_range_add_finrank_ker Mᵀ.mulVecLin
  have hr : Module.finrank (ZMod 2) (LinearMap.range Mᵀ.mulVecLin) =
      Module.finrank (ZMod 2) (frameCode G V) := by
    change Mᵀ.rank = M.rank
    exact Matrix.rank_transpose M
  rw [hr, ← hker, Module.finrank_fin_fun] at hrn
  omega

end FrameCode


section Identification

/-- Eight vectors of `ℤ⁸` (coordinates indexed by `(ZMod 2)³` via `bitIdx`) whose Gram matrix
under `x·y/2` is the Cartan matrix `E8`; their reductions mod 2 are affine functions. -/
def e8Table : Matrix (Fin 8) (Fin 8) ℤ :=
  !![2, 0, 0, 0, 0, 0, 0, 0;
     0, 2, 0, 0, 0, 0, 0, 0;
     -1, 0, 1, 0, 0, 1, 0, 1;
     0, -1, -1, 0, 0, -1, 1, 0;
     0, 0, 0, 0, 0, 0, -2, 0;
     0, 0, 0, 0, 1, 1, 1, -1;
     0, 0, 0, 0, -2, 0, 0, 0;
     0, 0, 1, 1, 1, -1, 0, 0]
/-- Binary indexing `(p₁, p₂, p₃) ↦ p₁ + 2 p₂ + 4 p₃`. -/
def bitIdx (p : ZMod 2 × ZMod 2 × ZMod 2) : Fin 8 :=
  ⟨p.1.val + 2 * p.2.1.val + 4 * p.2.2.val, by
    have h1 := ZMod.val_lt p.1
    have h2 := ZMod.val_lt p.2.1
    have h3 := ZMod.val_lt p.2.2
    omega⟩
/-- The affine functions `ε + α p₁ + β p₂ + γ p₃` giving the parities of `e8Table`. -/
def e8Par : Fin 8 → ZMod 2 × ZMod 2 × ZMod 2 × ZMod 2 :=
  ![(0,0,0,0), (0,0,0,0), (1,1,0,1), (0,1,1,0), (0,0,0,0), (0,0,0,1), (0,0,0,0), (0,0,1,1)]
lemma bitIdx_injective : Function.Injective bitIdx := by decide
lemma e8Table_parity : ∀ i p, ((e8Table i (bitIdx p) : ℤ) : ZMod 2) =
    (e8Par i).1 + (e8Par i).2.1 * p.1 + (e8Par i).2.2.1 * p.2.1 + (e8Par i).2.2.2 * p.2.2 := by
  decide
lemma e8Table_gram : ∀ i k, ∑ n, e8Table i n * e8Table k n = 2 * E8 i k := by decide

lemma frame_gram_entry (G : Matrix (Fin 8) (Fin 8) ℤ) (y : Fin 8 → Fin 8 → ℤ) (i k : Fin 8) :
    ((Matrix.of fun r i => y i r)ᵀ * G * Matrix.of fun r i => y i r) i k =
      y i ⬝ᵥ (G *ᵥ y k) := by
  simp only [mul_apply, transpose_apply, of_apply, dotProduct, mulVec, Finset.mul_sum,
    Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro a _
  apply Finset.sum_congr rfl
  intro b _
  ring

/-- **Uniqueness of the even unimodular lattice of rank 8.** Every positive-definite even
unimodular integral Gram matrix of size 8 is integrally equivalent to the Cartan matrix `E8`:
there is an integral `P` with `Pᵀ G P = E8` (and then `det P = ±1`). -/
theorem even_unimodular_eight_equiv_E8 (G : Matrix (Fin 8) (Fin 8) ℤ) (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin 8 → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (heven : ∀ i, 2 ∣ G i i)
    (hdet : G.det = 1) :
    ∃ P : Matrix (Fin 8) (Fin 8) ℤ, Pᵀ * G * P = E8 := by
  obtain ⟨V, hVGV, hVV⟩ := exists_frame_matrix G hsymm hpos heven hdet
  have h1 := frameCode_selforth hsymm hVV
  have h2 := frameCode_dual hsymm hdet hVGV
  obtain ⟨a, ha, b, hb, c, hc, hinj⟩ := code_coordinates (frameCode G V) h1 h2
    (frameCode_no_weight_two hsymm heven hVGV hVV) (frameCode_finrank hsymm hdet hVGV hVV)
  have hone := one_mem_code (frameCode G V) h1 h2
  let τ0 : Fin 8 → Fin 8 := fun j => bitIdx (a j, b j, c j)
  have hτinj : Function.Injective τ0 := bitIdx_injective.comp hinj
  let τ : Fin 8 ≃ Fin 8 := Equiv.ofBijective τ0 (Finite.injective_iff_bijective.mp hτinj)
  have hcol : ∀ i, ∃ y : Fin 8 → ℤ, (Vᵀ * G) *ᵥ y = fun j => e8Table i (τ0 j) := by
    intro i
    have hmem : (e8Par i).1 • (fun _ => (1 : ZMod 2)) + (e8Par i).2.1 • a +
        (e8Par i).2.2.1 • b + (e8Par i).2.2.2 • c ∈ frameCode G V :=
      Submodule.add_mem _ (Submodule.add_mem _ (Submodule.add_mem _
        (Submodule.smul_mem _ _ hone) (Submodule.smul_mem _ _ ha))
        (Submodule.smul_mem _ _ hb)) (Submodule.smul_mem _ _ hc)
    apply frameCode_lift hVGV hmem
    intro j
    simp only [τ0, e8Table_parity, Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    ring
  choose y hy using hcol
  refine ⟨Matrix.of fun r i => y i r, ?_⟩
  ext i k
  rw [frame_gram_entry]
  have h := frame_inner hsymm hVV (y i) (y k)
  rw [hy i, hy k] at h
  have hs : (fun j => e8Table i (τ0 j)) ⬝ᵥ (fun j => e8Table k (τ0 j)) =
      ∑ n, e8Table i n * e8Table k n := by
    simp only [dotProduct]
    exact Equiv.sum_comp τ (fun n => e8Table i n * e8Table k n)
  rw [hs, e8Table_gram] at h
  omega

/-- `GramData` form of `even_unimodular_eight_equiv_E8`. -/
theorem gramData8_equiv_E8 (Γ : GramData 8) :
    ∃ P : Matrix (Fin 8) (Fin 8) ℤ, Pᵀ * Γ.G * P = E8 :=
  even_unimodular_eight_equiv_E8 Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one

/-- The equivalence matrix is unimodular: `Pᵀ G P = E8` with `det G = 1` forces `det P = ±1`,
so `P` is an isometry of lattices `(ℤ⁸, E8) ≅ (ℤ⁸, G)`. -/
theorem gramData8_equiv_E8_unimodular (Γ : GramData 8) :
    ∃ P : Matrix (Fin 8) (Fin 8) ℤ, Pᵀ * Γ.G * P = E8 ∧ (P.det = 1 ∨ P.det = -1) := by
  obtain ⟨P, hP⟩ := gramData8_equiv_E8 Γ
  refine ⟨P, hP, ?_⟩
  have h := congrArg Matrix.det hP
  rw [det_mul, det_mul, det_transpose, Γ.det_one, E8_det, mul_one] at h
  exact Int.eq_one_or_neg_one_of_mul_eq_one h

end Identification

end B905.LatticeL.R12
