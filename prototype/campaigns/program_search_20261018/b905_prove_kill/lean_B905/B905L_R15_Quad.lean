import B905L_R15_LinAlg

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 8): involutions of a quadratic space over `F₂` fixing a subspace of
codimension 2

`card_le_four_of_codim_two`: let `Q` be a quadratic form on `F₂ⁿ` whose polar form
`B(u,v) = u ⬝ N v` is nondegenerate. A set of `Q`-isometries `x` with `x² = 1` (acting on row
vectors) that all fix a subspace `W` of codimension 2 pointwise has at most 4 elements.

Proof: pick `u₁, u₂` spanning a complement of `W` and `f₁, f₂ ⊥ W` dual to them. Every such `x`
is determined by the `2 × 2` matrix `M_{ij} = B(u_i x − u_i, u_j)`, and `Q`-invariance,
`B`-invariance and `x² = 1` impose on `M` constraints depending only on `Q(f₁), Q(f₂), B(f₁,f₂)`;
a finite check shows at most 4 matrices satisfy them.
-/

open Matrix

namespace B905.LatticeL.R15

variable {n : ℕ}

/-- The bilinear form `B(u, v) = u ⬝ N v`. -/
def bil (N : Matrix (Fin n) (Fin n) (ZMod 2)) (u v : Fin n → ZMod 2) : ZMod 2 := u ⬝ᵥ (N *ᵥ v)

section bil

variable (N : Matrix (Fin n) (Fin n) (ZMod 2))

lemma bil_add_left (u u' v : Fin n → ZMod 2) : bil N (u + u') v = bil N u v + bil N u' v :=
  add_dotProduct _ _ _

lemma bil_add_right (u v v' : Fin n → ZMod 2) : bil N u (v + v') = bil N u v + bil N u v' := by
  simp only [bil, mulVec_add, dotProduct_add]

lemma bil_smul_left (c : ZMod 2) (u v : Fin n → ZMod 2) : bil N (c • u) v = c * bil N u v := by
  simp only [bil, smul_dotProduct, smul_eq_mul]

lemma bil_smul_right (c : ZMod 2) (u v : Fin n → ZMod 2) : bil N u (c • v) = c * bil N u v := by
  simp only [bil, mulVec_smul, dotProduct_smul, smul_eq_mul]

lemma bil_sub_left (u u' v : Fin n → ZMod 2) : bil N (u - u') v = bil N u v - bil N u' v :=
  sub_dotProduct _ _ _

lemma bil_zero_left (v : Fin n → ZMod 2) : bil N 0 v = 0 := zero_dotProduct _

lemma bil_symm (hNs : Nᵀ = N) (u v : Fin n → ZMod 2) : bil N u v = bil N v u := by
  simp only [bil]
  rw [dotProduct_mulVec, ← mulVec_transpose, hNs, dotProduct_comm]

lemma eq_zero_of_bil (N' : Matrix (Fin n) (Fin n) (ZMod 2)) (hN : N * N' = 1)
    (z : Fin n → ZMod 2) (hz : ∀ v, bil N z v = 0) : z = 0 := by
  have hzN : z ᵥ* N = 0 := by
    funext j
    have := hz (Pi.single j 1)
    simp only [bil] at this
    rw [dotProduct_mulVec, dotProduct_single, mul_one] at this
    exact this
  calc z = z ᵥ* (N * N') := by rw [hN, vecMul_one]
    _ = 0 := by rw [← vecMul_vecMul, hzN, zero_vecMul]

end bil

lemma zmod2_add_self (a : ZMod 2) : a + a = 0 := by revert a; decide

lemma zmod2_eq_one_of_ne_zero (a : ZMod 2) (h : a ≠ 0) : a = 1 := by revert a h; decide

lemma zmod2_cases (a : ZMod 2) : a = 0 ∨ a = 1 := by revert a; decide

lemma zmod2_eq_of_add_eq (a b c : ZMod 2) (h : a = a + b + c) : b = c := by
  revert a b c h; decide

lemma zmod2_aux1 (a b c d : ZMod 2) (h : a + b + (c + d) = a) : d = b + c := by
  revert a b c d h; decide

lemma vec_add_self (u : Fin n → ZMod 2) : u + u = 0 := by
  funext i; exact zmod2_add_self (u i)

/-- **The finite check.** -/
lemma card_quadConstraint_le_four (q1 q2 β : ZMod 2) :
    (Finset.univ.filter (fun M : Fin 2 → Fin 2 → ZMod 2 =>
      (∀ i, M i 0 * q1 + M i 1 * q2 + M i 0 * M i 1 * β = M i i) ∧
      β * (M 0 0 * M 1 1 + M 0 1 * M 1 0) = M 0 1 + M 1 0 ∧
      (∀ i l, β * (M i 0 * M 1 l + M i 1 * M 0 l) = 0))).card ≤ 4 := by
  revert q1 q2 β; decide

/-- Existence of a vector orthogonal to `W` and `a`, with `B(f, b) = 1`, when `b ∉ W + ⟨a⟩`. -/
lemma exists_dual_vec {N N' : Matrix (Fin n) (Fin n) (ZMod 2)} (hN : N * N' = 1)
    (W : Submodule (ZMod 2) (Fin n → ZMod 2)) (a b : Fin n → ZMod 2)
    (hb : b ∉ W ⊔ Submodule.span (ZMod 2) {a}) :
    ∃ f, (∀ w ∈ W, bil N f w = 0) ∧ bil N f a = 0 ∧ bil N f b = 1 := by
  classical
  obtain ⟨φ, hφb, hφp⟩ := Submodule.exists_dual_map_eq_bot_of_notMem hb inferInstance
  have hφ0 : ∀ y ∈ W ⊔ Submodule.span (ZMod 2) {a}, φ y = 0 := by
    intro y hy
    have : φ y ∈ Submodule.map φ (W ⊔ Submodule.span (ZMod 2) {a}) := ⟨y, hy, rfl⟩
    rw [hφp] at this
    exact this
  set c : Fin n → ZMod 2 := fun i => φ (fun j => if i = j then 1 else 0) with hc
  have hφc : ∀ v, φ v = c ⬝ᵥ v := by
    intro v
    rw [LinearMap.pi_apply_eq_sum_univ φ v, dotProduct]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [smul_eq_mul, mul_comm]
  have hN' : N' * N = 1 := mul_eq_one_comm.1 hN
  have hbil : ∀ v, bil N (c ᵥ* N') v = φ v := by
    intro v
    rw [hφc, bil, dotProduct_mulVec, vecMul_vecMul, hN', vecMul_one]
  refine ⟨c ᵥ* N', fun w hw => ?_, ?_, ?_⟩
  · rw [hbil]; exact hφ0 w (Submodule.mem_sup_left hw)
  · rw [hbil]; exact hφ0 a (Submodule.mem_sup_right (Submodule.mem_span_singleton_self a))
  · rw [hbil]; exact zmod2_eq_one_of_ne_zero _ hφb

/-- **Involutive `Q`-isometries fixing a codimension-2 subspace: at most 4.** -/
theorem card_le_four_of_codim_two {N N' : Matrix (Fin n) (Fin n) (ZMod 2)}
    (hN : N * N' = 1) (hNs : Nᵀ = N) (Q : (Fin n → ZMod 2) → ZMod 2)
    (hQ : ∀ u v, Q (u + v) = Q u + Q v + bil N u v)
    (R : Finset (Matrix (Fin n) (Fin n) (ZMod 2)))
    (hiso : ∀ x ∈ R, ∀ u, Q (u ᵥ* x) = Q u) (hinv : ∀ x ∈ R, x * x = 1)
    (W : Submodule (ZMod 2) (Fin n → ZMod 2)) (hW : ∀ x ∈ R, ∀ w ∈ W, w ᵥ* x = w)
    (hdim : Module.finrank (ZMod 2) W + 2 = n) : R.card ≤ 4 := by
  classical
  -- basic facts on `Q` and `B`
  have hQ0 : Q 0 = 0 := by
    have h := hQ 0 0
    rw [add_zero, bil_zero_left, add_zero, zmod2_add_self] at h
    exact h
  have hBself : ∀ u, bil N u u = 0 := by
    intro u
    have h := hQ u u
    rw [vec_add_self, hQ0, zmod2_add_self, zero_add] at h
    exact h.symm
  have hQsmul : ∀ (c : ZMod 2) u, Q (c • u) = c * Q u := by
    intro c u
    rcases zmod2_cases c with rfl | rfl
    · rw [zero_smul, hQ0, zero_mul]
    · rw [one_smul, one_mul]
  have hBpres : ∀ x ∈ R, ∀ u v, bil N (u ᵥ* x) (v ᵥ* x) = bil N u v := by
    intro x hx u v
    have h1 := hQ (u ᵥ* x) (v ᵥ* x)
    rw [← add_vecMul, hiso x hx, hiso x hx, hiso x hx, hQ u v] at h1
    exact (add_left_cancel h1).symm
  have hsymm := bil_symm N hNs
  -- a complement of `W`
  obtain ⟨C, hWC⟩ := W.exists_isCompl
  have hC2 : Module.finrank (ZMod 2) C = 2 := by
    have := Submodule.finrank_add_eq_of_isCompl hWC
    rw [Module.finrank_fin_fun] at this
    omega
  let bC : Module.Basis (Fin 2) (ZMod 2) C := Module.finBasisOfFinrankEq (ZMod 2) C hC2
  set u1 : Fin n → ZMod 2 := (bC 0 : Fin n → ZMod 2) with hu1
  set u2 : Fin n → ZMod 2 := (bC 1 : Fin n → ZMod 2) with hu2
  have hdecomp : ∀ v, ∃ w ∈ W, ∃ c1 c2 : ZMod 2, v = w + c1 • u1 + c2 • u2 := by
    intro v
    have hv : v ∈ W ⊔ C := by rw [hWC.sup_eq_top]; exact Submodule.mem_top
    obtain ⟨w, hw, y, hy, rfl⟩ := Submodule.mem_sup.1 hv
    refine ⟨w, hw, bC.repr ⟨y, hy⟩ 0, bC.repr ⟨y, hy⟩ 1, ?_⟩
    have hs := congrArg Subtype.val (bC.sum_repr ⟨y, hy⟩)
    rw [Fin.sum_univ_two] at hs
    simp only [Submodule.coe_add, Submodule.coe_smul] at hs
    rw [add_assoc, hs]
  have hindep : ∀ c1 c2 : ZMod 2, c1 • u1 + c2 • u2 ∈ W → c1 = 0 ∧ c2 = 0 := by
    intro c1 c2 hW'
    have hC' : c1 • u1 + c2 • u2 ∈ C := C.add_mem (C.smul_mem _ (bC 0).2) (C.smul_mem _ (bC 1).2)
    have h0 : c1 • u1 + c2 • u2 ∈ W ⊓ C := ⟨hW', hC'⟩
    rw [hWC.inf_eq_bot, Submodule.mem_bot] at h0
    have h0' : c1 • bC 0 + c2 • bC 1 = 0 := Subtype.ext h0
    have hli := Fintype.linearIndependent_iff.1 bC.linearIndependent ![c1, c2]
    have := hli (by rw [Fin.sum_univ_two]; simpa using h0')
    exact ⟨by simpa using this 0, by simpa using this 1⟩
  have hnot : ∀ (a b : Fin n → ZMod 2), (∀ c1 c2 : ZMod 2, c1 • a + c2 • b ∈ W → c2 = 0) →
      b ∉ W ⊔ Submodule.span (ZMod 2) {a} := by
    intro a b hab hb
    obtain ⟨w, hw, y, hy, hwy⟩ := Submodule.mem_sup.1 hb
    obtain ⟨c, rfl⟩ := Submodule.mem_span_singleton.1 hy
    have : c • a + (1 : ZMod 2) • b = w := by
      rw [one_smul, ← hwy, add_comm w, ← add_assoc, ← add_smul, zmod2_add_self, zero_smul,
        zero_add]
    have := hab c 1 (this ▸ hw)
    exact one_ne_zero this
  obtain ⟨f1, hf1W, hf1u2, hf1u1⟩ := exists_dual_vec hN W u2 u1
    (hnot u2 u1 (fun c1 c2 h => (hindep c2 c1 (by rwa [add_comm] at h)).1))
  obtain ⟨f2, hf2W, hf2u1, hf2u2⟩ := exists_dual_vec hN W u1 u2
    (hnot u1 u2 (fun c1 c2 h => (hindep c1 c2 h).2))
  -- vectors orthogonal to `W` are determined by their pairings with `u₁, u₂`
  have hrepr : ∀ z, (∀ w ∈ W, bil N z w = 0) → z = bil N z u1 • f1 + bil N z u2 • f2 := by
    intro z hz
    have hd := eq_zero_of_bil N N' hN (z - (bil N z u1 • f1 + bil N z u2 • f2)) (fun v => by
      obtain ⟨w, hw, c1, c2, rfl⟩ := hdecomp v
      simp only [bil_sub_left, bil_add_left, bil_add_right, bil_smul_left, bil_smul_right,
        hz w hw, hf1W w hw, hf2W w hw, hf1u1, hf1u2, hf2u1, hf2u2]
      ring)
    exact (sub_eq_zero.1 hd)
  -- the vectors `z_i(x) = u_i x − u_i`
  have hzperp : ∀ x ∈ R, ∀ u, ∀ w ∈ W, bil N (u ᵥ* x - u) w = 0 := by
    intro x hx u w hw
    rw [bil_sub_left]
    conv_lhs => rw [← hW x hx w hw]
    rw [hBpres x hx, hW x hx w hw, sub_self]
  have hgx : ∀ x ∈ R, ∀ g, g ᵥ* x - g =
      bil N g f1 • (u1 ᵥ* x - u1) + bil N g f2 • (u2 ᵥ* x - u2) := by
    intro x hx g
    obtain ⟨w, hw, c1, c2, rfl⟩ := hdecomp g
    have e1 : bil N (w + c1 • u1 + c2 • u2) f1 = c1 := by
      simp only [bil_add_left, bil_smul_left]
      rw [hsymm w, hf1W w hw, hsymm u1, hf1u1, hsymm u2, hf1u2]
      ring
    have e2 : bil N (w + c1 • u1 + c2 • u2) f2 = c2 := by
      simp only [bil_add_left, bil_smul_left]
      rw [hsymm w, hf2W w hw, hsymm u1, hf2u1, hsymm u2, hf2u2]
      ring
    rw [e1, e2, add_vecMul, add_vecMul, smul_vecMul, smul_vecMul, hW x hx w hw]
    simp only [smul_sub]
    abel
  let uu : Fin 2 → Fin n → ZMod 2 := ![u1, u2]
  let Mof : Matrix (Fin n) (Fin n) (ZMod 2) → Fin 2 → Fin 2 → ZMod 2 :=
    fun x i j => bil N (uu i ᵥ* x - uu i) (uu j)
  have hzrep : ∀ x ∈ R, ∀ i, uu i ᵥ* x - uu i = Mof x i 0 • f1 + Mof x i 1 • f2 :=
    fun x hx i => hrepr _ (hzperp x hx (uu i))
  -- injectivity
  have hinj : Set.InjOn Mof (R : Set _) := by
    intro x hx y hy hxy
    have hz : ∀ i, uu i ᵥ* x - uu i = uu i ᵥ* y - uu i := by
      intro i
      rw [hzrep x hx i, hzrep y hy i, hxy]
    apply eq_of_vecMul_eq
    intro g
    have h1 := hgx x hx g
    have h2 := hgx y hy g
    have hz0 := hz 0
    have hz1 := hz 1
    simp only [uu, Matrix.cons_val_zero, Matrix.cons_val_one] at hz0 hz1
    rw [hz0, hz1, ← h2] at h1
    exact sub_left_injective h1
  -- the constraints
  have hmaps : Set.MapsTo Mof (R : Set _) (Finset.univ.filter (fun M : Fin 2 → Fin 2 → ZMod 2 =>
      (∀ i, M i 0 * Q f1 + M i 1 * Q f2 + M i 0 * M i 1 * bil N f1 f2 = M i i) ∧
      bil N f1 f2 * (M 0 0 * M 1 1 + M 0 1 * M 1 0) = M 0 1 + M 1 0 ∧
      (∀ i l, bil N f1 f2 * (M i 0 * M 1 l + M i 1 * M 0 l) = 0)) : Set _) := by
    intro x hx
    simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq]
    have hf21 : bil N f2 f1 = bil N f1 f2 := hsymm f2 f1
    have hQz : ∀ u, Q (u ᵥ* x - u) = bil N (u ᵥ* x - u) u := by
      intro u
      have h := hiso x hx u
      rw [← add_sub_cancel u (u ᵥ* x), hQ, hsymm u] at h
      exact zmod2_eq_of_add_eq _ _ _ h.symm
    refine ⟨fun i => ?_, ?_, fun i l => ?_⟩
    · have h := hQz (uu i)
      rw [hzrep x hx i] at h
      rw [hQ, hQsmul, hQsmul, bil_smul_left, bil_smul_right] at h
      rw [← hzrep x hx i] at h
      show _ = bil N (uu i ᵥ* x - uu i) (uu i)
      rw [← h]
      ring
    · have h := hBpres x hx u1 u2
      have e1 : u1 ᵥ* x = u1 + (u1 ᵥ* x - u1) := (add_sub_cancel u1 _).symm
      have e2 : u2 ᵥ* x = u2 + (u2 ᵥ* x - u2) := (add_sub_cancel u2 _).symm
      rw [e1, e2] at h
      simp only [bil_add_left, bil_add_right] at h
      have hD := zmod2_aux1 _ _ _ _ h
      have hz0 := hzrep x hx 0
      have hz1 := hzrep x hx 1
      simp only [uu, Matrix.cons_val_zero, Matrix.cons_val_one] at hz0 hz1
      rw [hsymm u1 (u2 ᵥ* x - u2)] at hD
      conv_lhs at hD => rw [hz0, hz1]
      simp only [Mof, uu, Matrix.cons_val_zero, Matrix.cons_val_one] at hD
      simp only [bil_add_left, bil_add_right, bil_smul_left, bil_smul_right, hBself, hf21] at hD
      simp only [Mof, uu, Matrix.cons_val_zero, Matrix.cons_val_one]
      rw [← hD]
      ring
    · -- `z_i x = z_i`
      have hzx : (uu i ᵥ* x - uu i) ᵥ* x - (uu i ᵥ* x - uu i) = 0 := by
        rw [sub_vecMul, vecMul_vecMul, hinv x hx, vecMul_one]
        rw [show uu i - uu i ᵥ* x - (uu i ᵥ* x - uu i) = (uu i - uu i ᵥ* x) + (uu i - uu i ᵥ* x)
          by abel, vec_add_self]
      rw [hgx x hx, hzrep x hx i] at hzx
      simp only [bil_add_left, bil_smul_left, hBself, hf21] at hzx
      have h := congrArg (fun v => bil N v (uu l)) hzx
      simp only [bil_add_left, bil_smul_left, bil_zero_left] at h
      simp only [Mof, uu, Matrix.cons_val_zero, Matrix.cons_val_one] at h ⊢
      linear_combination h
  have := Finset.card_le_card_of_injOn Mof hmaps hinj
  exact this.trans (card_quadConstraint_le_four (Q f1) (Q f2) (bil N f1 f2))

end B905.LatticeL.R15
