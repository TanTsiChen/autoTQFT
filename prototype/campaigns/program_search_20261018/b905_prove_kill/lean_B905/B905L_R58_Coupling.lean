import B905L_R57_Formula


/-!
# Round 58 (part B): the toral–image coupling in `F₂` form

Let `L` be a lifted action on an even unimodular Gram matrix `G` (`⟨x, y⟩ = xᵀ G y`), `k` a toral
element (`S_k = 1`) with lattice vector `v` (`G v = τ_k`), and `a` any element.

* `toral_half_exists`: `v + S_a v = 2 p` for an integral `p` (the half-projection `p = π₊ v` is a
  lattice vector, because the toral character is fixed mod 2 by every `S_a`).
* **`typeZero_coset_iff`** (the `F₂` coset formula, no shift vector needed): if `a` has type zero
  then `k + a` has type zero iff `4 ∣ ⟨p, p⟩ + 2 b_a(p)`, where `b_a(p) = bitOf (phase L a p)` is the
  phase bit of `a` on the fixed vector `p`.  So `ω(k + a) = ω(a) + q(π₊ v) + b_a(π₊ v)` with
  `q(x) = ⟨x, x⟩/2`.
* `bitOf_phase_add_fixed`, `bitOf_phase_add_S`: the phase bit is additive on fixed vectors, and
  `b_a(z + S_a z) ≡ ⟨z, S_a z⟩ (mod 2)`.
* **`coupling_isotropic`** (the toral–image coupling): if every element has type zero, then for every
  `a` and all toral `k, k'` the half-projections satisfy `2 ∣ ⟨π₊ v, π₊ v'⟩` and
  `4 ∣ ⟨π₊ v, π₊ v⟩ + 2 b_a(π₊ v)`.
* **`halfProj_toral_mem_dual`**: hence every half-projector `(1 + S_a)/2` maps the toral lattice
  `M = {x : G x mod 2 ∈ τ(K)}` into its 2-dual `{y : ⟨y, M⟩ ⊆ 2ℤ}` (the preimage of `τ(K)^⊥`).
  When `τ(K)` is maximal (`dim K = c/2`) the 2-dual is `M` itself, which is the half-projector
  invariance used by K11 for the maximal case.
-/

open Matrix

namespace B905.LatticeL
namespace R58

open K11 R13 R15 R16 R20 R21 R33 R39 R57

variable {c r : ℕ}

/-! ### Elementary lattice facts -/

/-- Even lattice: `2 ∣ ⟨x, x⟩`. -/
lemma two_dvd_norm (Γ : GramData c) (x : Fin c → ℤ) : (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ x) := by
  have hG := lowerC_add_transpose Γ
  have hT : x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ x) = x ⬝ᵥ (lowerC Γ.G *ᵥ x) := by
    rw [Matrix.mulVec_transpose, dotProduct_comm, ← dotProduct_mulVec]
  have h : x ⬝ᵥ (Γ.G *ᵥ x) = 2 * (x ⬝ᵥ (lowerC Γ.G *ᵥ x)) := by
    calc x ⬝ᵥ (Γ.G *ᵥ x) = x ⬝ᵥ ((lowerC Γ.G + (lowerC Γ.G)ᵀ) *ᵥ x) := by rw [hG]
      _ = x ⬝ᵥ (lowerC Γ.G *ᵥ x) + x ⬝ᵥ ((lowerC Γ.G)ᵀ *ᵥ x) := by
        rw [Matrix.add_mulVec, dotProduct_add]
      _ = 2 * (x ⬝ᵥ (lowerC Γ.G *ᵥ x)) := by rw [hT]; ring
  exact ⟨_, h⟩

/-- `Sᵀ G = G S` for the isometric involutions of a lifted action. -/
lemma S_transpose_G (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) :
    (L.S a)ᵀ * Γ.G = Γ.G * L.S a := by
  have hSS : L.S a * L.S a = 1 := S_invol L a
  calc (L.S a)ᵀ * Γ.G = (L.S a)ᵀ * Γ.G * (L.S a * L.S a) := by rw [hSS, Matrix.mul_one]
    _ = ((L.S a)ᵀ * Γ.G * L.S a) * L.S a := by simp only [Matrix.mul_assoc]
    _ = Γ.G * L.S a := by rw [L.isometry a]

/-- `⟨S x, y⟩ = ⟨x, S y⟩`. -/
lemma inner_S_swap (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x y : Fin c → ℤ) : (L.S a *ᵥ x) ⬝ᵥ (Γ.G *ᵥ y) = x ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ y)) := by
  rw [dotProduct_comm, dotProduct_mulVec, ← Matrix.mulVec_transpose, Matrix.mulVec_mulVec,
    dotProduct_comm, S_transpose_G Γ L a, ← Matrix.mulVec_mulVec]

/-- Cancel a factor `2` in an integer vector identity. -/
lemma vec_cancel_two {x y : Fin c → ℤ} (h : (2 : ℤ) • x = (2 : ℤ) • y) : x = y := by
  funext i
  have := congrFun h i
  simp only [Pi.smul_apply, smul_eq_mul] at this
  linarith

/-- If `G z ≡ 0 (mod 2)` coordinatewise then `z ∈ 2ℤ^c` (unimodularity). -/
lemma two_dvd_of_G_two_dvd (Γ : GramData c) (z : Fin c → ℤ) (y : Fin c → ℤ)
    (h : Γ.G *ᵥ z = (2 : ℤ) • y) : z = (2 : ℤ) • (Γ.G.adjugate *ᵥ y) := by
  have hNG : Γ.G.adjugate * Γ.G = 1 := by rw [Matrix.adjugate_mul, Γ.det_one, one_smul]
  calc z = (Γ.G.adjugate * Γ.G) *ᵥ z := by rw [hNG, Matrix.one_mulVec]
    _ = Γ.G.adjugate *ᵥ ((2 : ℤ) • y) := by rw [← Matrix.mulVec_mulVec, h]
    _ = (2 : ℤ) • (Γ.G.adjugate *ᵥ y) := Matrix.mulVec_smul _ _ _

/-- The integer vector of top bits of a toral element reduces to its `toralVec`. -/
lemma topBit_cast (L : LiftedAction G r) (k : Fin r → ZMod 2) (i : Fin c) :
    ((topBit (L.t k i) : ℤ) : ZMod 2) = toralVec L k i := rfl

/-- An integer vector whose reduction mod 2 vanishes is twice an integer vector. -/
lemma exists_half_of_cast_zero (z : Fin c → ℤ) (h : ∀ i, ((z i : ℤ) : ZMod 2) = 0) :
    ∃ y : Fin c → ℤ, z = (2 : ℤ) • y := by
  choose y hy using fun i => (ZMod.intCast_zmod_eq_zero_iff_dvd (z i) 2).1 (h i)
  exact ⟨y, funext fun i => by simp only [Pi.smul_apply, smul_eq_mul]; exact hy i⟩

/-! ### The half-projection of a toral vector -/

/-- **The half-projection of a toral vector is integral**: if `S_k = 1` and `G v = τ_k`, then
`v + S_a v = 2 p` for some `p ∈ ℤ^c` (and `p` is fixed by `S_a`). -/
theorem toral_half_exists (Γ : GramData c) (L : LiftedAction Γ.G r) (a k : Fin r → ZMod 2)
    (hk : L.S k = 1) (v : Fin c → ℤ) (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) :
    ∃ p : Fin c → ℤ, v + L.S a *ᵥ v = (2 : ℤ) • p := by
  have hfix := toralVec_fixed L k a hk
  -- `Sᵀ τ ≡ τ (mod 2)`
  set τ : Fin c → ℤ := fun i => topBit (L.t k i) with hτ
  have hmod : ∀ i, ((((L.S a)ᵀ *ᵥ τ - τ) i : ℤ) : ZMod 2) = 0 := by
    intro i
    have h := congrFun hfix i
    simp only [vecMul, dotProduct, redZ2, Matrix.map_apply] at h
    simp only [Pi.sub_apply, Matrix.mulVec, dotProduct, Matrix.transpose_apply, Int.cast_sub,
      Int.cast_sum, Int.cast_mul]
    rw [sub_eq_zero, show ((τ i : ℤ) : ZMod 2) = toralVec L k i from rfl, ← h]
    refine Finset.sum_congr rfl (fun j _ => ?_)
    rw [mul_comm]; rfl
  obtain ⟨y, hy⟩ := exists_half_of_cast_zero _ hmod
  -- `G (S v − v) = Sᵀ τ − τ = 2 y`
  have hG : Γ.G *ᵥ (L.S a *ᵥ v - v) = (2 : ℤ) • y := by
    rw [Matrix.mulVec_sub, Matrix.mulVec_mulVec, ← S_transpose_G Γ L a, ← Matrix.mulVec_mulVec,
      hv, ← hy]
  have hz := two_dvd_of_G_two_dvd Γ _ y hG
  refine ⟨v + Γ.G.adjugate *ᵥ y, ?_⟩
  have e : v + L.S a *ᵥ v = (2 : ℤ) • v + (L.S a *ᵥ v - v) := by
    funext i; simp only [Pi.add_apply, Pi.sub_apply, Pi.smul_apply, smul_eq_mul]; ring
  rw [e, hz, smul_add]

/-- The half-projection is fixed by `S_a`. -/
lemma half_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (v p : Fin c → ℤ) (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) : L.S a *ᵥ p = p := by
  apply vec_cancel_two
  rw [← Matrix.mulVec_smul, ← hp, Matrix.mulVec_add, Matrix.mulVec_mulVec, S_invol L a,
    Matrix.one_mulVec, add_comm]

/-! ### The `F₂` coset formula -/

/-- **The anomaly on a toral coset, in `F₂` form.**  If `a` has type zero, `S_k = 1`, `G v = τ_k`
and `v + S_a v = 2 p`, then `k + a` has type zero iff `4 ∣ ⟨p, p⟩ + 2 b_a(p)`. -/
theorem typeZero_coset_iff (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (p : Fin c → ℤ)
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) (ha : TypeZero F a) :
    TypeZero F (k + a) ↔ (4 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p) + 2 * bitOf (phase L a p) := by
  obtain ⟨w, N, hN, hfix, hcong⟩ := exists_shift Γ L F a
  rw [typeZero_toral_coset Γ L F a k hk v hv w N hN hfix hcong]
  obtain ⟨j, hj⟩ := (shift_typeZero Γ L F a w N hN hfix hcong).1.1 ha
  have hpfix := half_fixed Γ L a v p hp
  obtain ⟨m, hm⟩ := hcong p hpfix
  rw [hp]
  have e1 : w ⬝ᵥ (Γ.G *ᵥ ((2 : ℤ) • p)) = 2 * (w ⬝ᵥ (Γ.G *ᵥ p)) := by
    rw [Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
  have e2 : ((2 : ℤ) • p) ⬝ᵥ (Γ.G *ᵥ ((2 : ℤ) • p)) = 4 * (p ⬝ᵥ (Γ.G *ᵥ p)) := by
    rw [Matrix.mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]; ring
  rw [e1, e2]
  set X := p ⬝ᵥ (Γ.G *ᵥ p) + 2 * bitOf (phase L a p) with hX
  have key : 2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
      8 * N * (2 * (w ⬝ᵥ (Γ.G *ᵥ p))) + N ^ 2 * (4 * (p ⬝ᵥ (Γ.G *ᵥ p))) =
      16 * N ^ 2 * (j + m) + (4 * N ^ 2) * X := by
    rw [hX]
    linear_combination (2 : ℤ) * hj + 8 * N * hm
  rw [key, dvd_add_right (dvd_mul_right _ _)]
  have h16 : 16 * N ^ 2 = (4 * N ^ 2) * 4 := by ring
  rw [h16, mul_dvd_mul_iff_left (by positivity)]

/-! ### Additivity of the phase bit -/

lemma bitOf_zero' : bitOf (0 : ZMod (2 ^ (r + 1))) = 0 := by unfold bitOf; rw [if_pos rfl]

lemma bitOf_two_pow : bitOf (2 ^ r : ZMod (2 ^ (r + 1))) = 1 := by
  unfold bitOf; rw [if_neg two_pow_ne_zero]

/-- On the two-torsion `{0, 2^r}` the bit is additive mod 2. -/
lemma bitOf_add_cases (z w : ZMod (2 ^ (r + 1))) (hz : z = 0 ∨ z = 2 ^ r)
    (hw : w = 0 ∨ w = 2 ^ r) : (2 : ℤ) ∣ bitOf (z + w) - bitOf z - bitOf w := by
  rcases hz with rfl | rfl <;> rcases hw with rfl | rfl
  · rw [add_zero, bitOf_zero']; simp
  · rw [zero_add, bitOf_zero']; simp
  · rw [add_zero, bitOf_zero']; simp
  · rw [two_pow_add_self, bitOf_zero', bitOf_two_pow]; exact ⟨-1, by ring⟩

/-- The cocycle form `Dmat` vanishes on pairs of fixed vectors. -/
lemma dot_Dmat_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x y : Fin c → ℤ) (hx : L.S a *ᵥ x = x) (hy : L.S a *ᵥ y = y) :
    x ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ y) = 0 := by
  unfold Dmat
  rw [Matrix.sub_mulVec, dotProduct_sub, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hy,
    dotProduct_mulVec x (L.S a)ᵀ, Matrix.vecMul_transpose, hx, sub_self]

/-- **The phase bit is additive on fixed vectors.** -/
lemma bitOf_phase_add_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x y : Fin c → ℤ) (hx : L.S a *ᵥ x = x) (hy : L.S a *ᵥ y = y) :
    (2 : ℤ) ∣ bitOf (phase L a (x + y)) - bitOf (phase L a x) - bitOf (phase L a y) := by
  rw [phase_add Γ L a x y, dot_Dmat_fixed Γ L a x y hx hy, Int.cast_zero, mul_zero, add_zero]
  exact bitOf_add_cases _ _ (phase_fixed_cases Γ L a x hx) (phase_fixed_cases Γ L a y hy)

/-- `φ_a(S_a z) = −φ_a(z)` (the lift has order two). -/
lemma phase_S_neg (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (z : Fin c → ℤ) : phase L a (L.S a *ᵥ z) = - phase L a z := by
  have h := phase_cocycle Γ L a a z
  rw [vadd_self_zero, phase_zero_elem] at h
  linear_combination -h

/-- **The bit on `z + S_a z`**: `b_a(z + S_a z) ≡ ⟨z, S_a z⟩ (mod 2)`. -/
lemma bitOf_phase_add_S (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (z : Fin c → ℤ) :
    (2 : ℤ) ∣ bitOf (phase L a (z + L.S a *ᵥ z)) - z ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ z)) := by
  set y := L.S a *ᵥ z with hy
  have hph : phase L a (z + y) =
      0 + 2 ^ r * (((z ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ y) : ℤ)) : ZMod (2 ^ (r + 1))) := by
    rw [phase_add Γ L a z y, hy, phase_S_neg Γ L a z]; ring
  obtain ⟨q, hq⟩ := bitOf_add_two_pow_mul (0 : ZMod (2 ^ (r + 1))) (Or.inl rfl)
    (z ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ y))
  rw [← hph, bitOf_zero', sub_zero] at hq
  -- `⟨z, G y⟩ − ⟨z, D y⟩ = 2 ⟨z, Cᵀ y⟩`
  have hSS : L.S a *ᵥ y = z := by
    rw [hy, Matrix.mulVec_mulVec, S_invol L a, Matrix.one_mulVec]
  have hD : z ⬝ᵥ (Dmat Γ.G (L.S a) *ᵥ y) =
      z ⬝ᵥ (lowerC Γ.G *ᵥ y) - y ⬝ᵥ (lowerC Γ.G *ᵥ z) := by
    unfold Dmat
    rw [Matrix.sub_mulVec, dotProduct_sub, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, hSS,
      dotProduct_mulVec z (L.S a)ᵀ, Matrix.vecMul_transpose]
  have hGC := lowerC_add_transpose Γ
  have hG : z ⬝ᵥ (Γ.G *ᵥ y) = z ⬝ᵥ (lowerC Γ.G *ᵥ y) + y ⬝ᵥ (lowerC Γ.G *ᵥ z) := by
    calc z ⬝ᵥ (Γ.G *ᵥ y) = z ⬝ᵥ ((lowerC Γ.G + (lowerC Γ.G)ᵀ) *ᵥ y) := by rw [hGC]
      _ = z ⬝ᵥ (lowerC Γ.G *ᵥ y) + y ⬝ᵥ (lowerC Γ.G *ᵥ z) := by
        rw [Matrix.add_mulVec, dotProduct_add, Matrix.mulVec_transpose,
          dotProduct_comm z (y ᵥ* lowerC Γ.G), ← dotProduct_mulVec]
  refine ⟨q - y ⬝ᵥ (lowerC Γ.G *ᵥ z), ?_⟩
  rw [hG]
  linear_combination hq + hD

/-! ### Additivity of toral vectors -/

/-- If `k, k'` are toral with lattice vectors `v, v'`, any lattice vector `v''` of `k + k'`
satisfies `v'' ≡ v + v' (mod 2)`. -/
lemma toral_vec_add (Γ : GramData c) (L : LiftedAction Γ.G r) (k k' : Fin r → ZMod 2)
    (hk : L.S k = 1) (hk' : L.S k' = 1) (v v' v'' : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (hv' : Γ.G *ᵥ v' = fun i => topBit (L.t k' i))
    (hv'' : Γ.G *ᵥ v'' = fun i => topBit (L.t (k + k') i)) :
    ∃ z : Fin c → ℤ, v'' = v + v' + (2 : ℤ) • z := by
  have hadd := toralVec_add L k k' hk hk'
  have hmod : ∀ i, (((Γ.G *ᵥ (v'' - v - v')) i : ℤ) : ZMod 2) = 0 := by
    intro i
    rw [Matrix.mulVec_sub, Matrix.mulVec_sub, hv, hv', hv'']
    simp only [Pi.sub_apply, Int.cast_sub]
    rw [topBit_cast, topBit_cast, topBit_cast, hadd, Pi.add_apply]
    ring
  obtain ⟨y, hy⟩ := exists_half_of_cast_zero _ hmod
  have hz := two_dvd_of_G_two_dvd Γ _ y hy
  refine ⟨Γ.G.adjugate *ᵥ y, ?_⟩
  rw [← hz]
  abel

/-! ### The coupling -/

/-- **The toral–image coupling.**  In an action all of whose nonzero elements have type zero, for
every element `a` and toral elements `k, k'` (lattice vectors `v, v'`, half-projections
`p = (v + S_a v)/2`, `p' = (v' + S_a v')/2`):
* `4 ∣ ⟨p, p⟩ + 2 b_a(p)`, and
* `2 ∣ ⟨p, p'⟩`: the half-projections of the toral lattice are pairwise even. -/
theorem coupling_isotropic (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a k k' : Fin r → ZMod 2) (hk : L.S k = 1)
    (hk' : L.S k' = 1) (v v' p p' : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (hv' : Γ.G *ᵥ v' = fun i => topBit (L.t k' i))
    (hp : v + L.S a *ᵥ v = (2 : ℤ) • p) (hp' : v' + L.S a *ᵥ v' = (2 : ℤ) • p') :
    (4 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p) + 2 * bitOf (phase L a p) ∧ (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p') := by
  have hT' : ∀ x, TypeZero F x := fun x => by
    by_cases hx : x = 0
    · subst hx; exact typeZero_zero Γ L F
    · exact hT x hx
  have f1 := (typeZero_coset_iff Γ L F a k hk v hv p hp (hT' a)).1 (hT' (k + a))
  refine ⟨f1, ?_⟩
  have f2 := (typeZero_coset_iff Γ L F a k' hk' v' hv' p' hp' (hT' a)).1 (hT' (k' + a))
  have hk'' : L.S (k + k') = 1 := by rw [L.S_add, hk, hk', Matrix.one_mul]
  obtain ⟨v'', hv''⟩ := exists_toral_vec Γ (fun i => topBit (L.t (k + k') i))
  obtain ⟨p'', hp''⟩ := toral_half_exists Γ L a (k + k') hk'' v'' hv''
  have f3 := (typeZero_coset_iff Γ L F a (k + k') hk'' v'' hv'' p'' hp'' (hT' a)).1
    (hT' (k + k' + a))
  obtain ⟨z, hz⟩ := toral_vec_add Γ L k k' hk hk' v v' v'' hv hv' hv''
  set S := L.S a with hSdef
  set y := z + S *ᵥ z with hydef
  have hpfix : S *ᵥ p = p := half_fixed Γ L a v p hp
  have hp'fix : S *ᵥ p' = p' := half_fixed Γ L a v' p' hp'
  have hyfix : S *ᵥ y = y := by
    rw [hydef, Matrix.mulVec_add, Matrix.mulVec_mulVec, hSdef, S_invol L a, Matrix.one_mulVec,
      add_comm]
  have hpp : p'' = p + p' + y := by
    apply vec_cancel_two
    rw [← hp'', hz, smul_add, smul_add, ← hp, ← hp', hydef]
    simp only [Matrix.mulVec_add, Matrix.mulVec_smul, smul_add]
    abel
  -- bits
  have hsumfix : S *ᵥ (p + p') = p + p' := by rw [Matrix.mulVec_add, hpfix, hp'fix]
  obtain ⟨b1, hb1⟩ := bitOf_phase_add_fixed Γ L a (p + p') y hsumfix hyfix
  obtain ⟨b2, hb2⟩ := bitOf_phase_add_fixed Γ L a p p' hpfix hp'fix
  obtain ⟨b3, hb3⟩ := bitOf_phase_add_S Γ L a z
  rw [← hydef] at hb3
  rw [← hpp] at hb1
  -- inner products
  have hfixdot : ∀ q, S *ᵥ q = q → q ⬝ᵥ (Γ.G *ᵥ (S *ᵥ z)) = q ⬝ᵥ (Γ.G *ᵥ z) := by
    intro q hq
    rw [← inner_S_swap Γ L a q z, ← hSdef, hq]
  have hSS : (S *ᵥ z) ⬝ᵥ (Γ.G *ᵥ (S *ᵥ z)) = z ⬝ᵥ (Γ.G *ᵥ z) := inner_S_S Γ L a z z
  have hcomm := inner_comm Γ
  have e : p'' ⬝ᵥ (Γ.G *ᵥ p'') = p ⬝ᵥ (Γ.G *ᵥ p) + p' ⬝ᵥ (Γ.G *ᵥ p') + 2 * (p ⬝ᵥ (Γ.G *ᵥ p')) +
      4 * (p ⬝ᵥ (Γ.G *ᵥ z)) + 4 * (p' ⬝ᵥ (Γ.G *ᵥ z)) + 2 * (z ⬝ᵥ (Γ.G *ᵥ z)) +
      2 * (z ⬝ᵥ (Γ.G *ᵥ (S *ᵥ z))) := by
    rw [hpp, hydef]
    simp only [Matrix.mulVec_add, dotProduct_add, add_dotProduct]
    rw [hfixdot p hpfix, hfixdot p' hp'fix, hSS, hcomm p' p, hcomm z p, hcomm z p',
      hcomm (S *ᵥ z) p, hcomm (S *ᵥ z) p', hfixdot p hpfix, hfixdot p' hp'fix,
      hcomm (S *ᵥ z) z]
    ring
  obtain ⟨n0, hn0⟩ := two_dvd_norm Γ z
  obtain ⟨m1, hm1⟩ := f1
  obtain ⟨m2, hm2⟩ := f2
  obtain ⟨m3, hm3⟩ := f3
  rw [e] at hm3
  have hfinal : 2 * (p ⬝ᵥ (Γ.G *ᵥ p')) = 4 * (m3 - m1 - m2 - (p ⬝ᵥ (Γ.G *ᵥ z)) -
      (p' ⬝ᵥ (Γ.G *ᵥ z)) - n0 - b1 - b2 - b3 - (z ⬝ᵥ (Γ.G *ᵥ (S *ᵥ z)))) := by
    linear_combination hm3 - hm1 - hm2 - 2 * hn0 - 2 * hb1 - 2 * hb2 - 2 * hb3
  exact ⟨m3 - m1 - m2 - (p ⬝ᵥ (Γ.G *ᵥ z)) - (p' ⬝ᵥ (Γ.G *ᵥ z)) - n0 - b1 - b2 - b3 -
    (z ⬝ᵥ (Γ.G *ᵥ (S *ᵥ z))), by linarith⟩

/-! ### Half-projectors and the toral lattice -/

/-- The **toral lattice** `M = {x ∈ ℤ^c : G x mod 2 ∈ τ(K)}`: the lattice vectors whose class mod
`2Λ` is the lattice vector of a toral element. -/
def toralLattice (Γ : GramData c) (L : LiftedAction Γ.G r) : Set (Fin c → ℤ) :=
  {x | (fun i => (((Γ.G *ᵥ x) i : ℤ) : ZMod 2)) ∈ R39.toralSub L}

/-- Every vector of the toral lattice is a toral vector plus an element of `2ℤ^c`. -/
lemma toralLattice_decomp (Γ : GramData c) (L : LiftedAction Γ.G r) (x : Fin c → ℤ)
    (hx : x ∈ toralLattice Γ L) : ∃ k, L.S k = 1 ∧ ∃ v u : Fin c → ℤ,
      Γ.G *ᵥ v = (fun i => topBit (L.t k i)) ∧ x = v + (2 : ℤ) • u := by
  obtain ⟨k, hk, hkx⟩ := (R39.mem_toralSub L _).1 hx
  obtain ⟨v, hv⟩ := exists_toral_vec Γ (fun i => topBit (L.t k i))
  refine ⟨k, hk, v, ?_⟩
  have hmod : ∀ i, (((Γ.G *ᵥ (x - v)) i : ℤ) : ZMod 2) = 0 := by
    intro i
    rw [Matrix.mulVec_sub, hv, Pi.sub_apply, Int.cast_sub, topBit_cast, hkx, sub_self]
  obtain ⟨y, hy⟩ := exists_half_of_cast_zero _ hmod
  have hz := two_dvd_of_G_two_dvd Γ _ y hy
  refine ⟨Γ.G.adjugate *ᵥ y, hv, ?_⟩
  rw [← hz]; abel

/-- **Half-projectors map the toral lattice into its 2-dual.**  If every nonzero element has
type zero, `x, y ∈ M` and `x + S_a x = 2 p`, then `2 ∣ ⟨p, y⟩`.  (So `(1 + S_a)/2` maps `M` into
`{z : ⟨z, M⟩ ⊆ 2ℤ}`, the preimage of `τ(K)^⊥`; this is `M` itself exactly when `dim K = c/2`.) -/
theorem halfProj_toral_mem_dual (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) (x y p : Fin c → ℤ)
    (hx : x ∈ toralLattice Γ L) (hy : y ∈ toralLattice Γ L)
    (hp : x + L.S a *ᵥ x = (2 : ℤ) • p) : (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ y) := by
  obtain ⟨k, hk, v, u, hv, rfl⟩ := toralLattice_decomp Γ L x hx
  obtain ⟨k', hk', v', u', hv', rfl⟩ := toralLattice_decomp Γ L y hy
  obtain ⟨pk, hpk⟩ := toral_half_exists Γ L a k hk v hv
  obtain ⟨pk', hpk'⟩ := toral_half_exists Γ L a k' hk' v' hv'
  have hcoup := (coupling_isotropic Γ L F hT a k k' hk hk' v v' pk pk' hv hv' hpk hpk').2
  set S := L.S a with hSdef
  have hpeq : p = pk + (u + S *ᵥ u) := by
    apply vec_cancel_two
    rw [← hp, smul_add, ← hpk]
    simp only [Matrix.mulVec_add, Matrix.mulVec_smul, smul_add]
    abel
  have hpfix : S *ᵥ p = p := half_fixed Γ L a _ p hp
  -- `⟨p, v'⟩ = ⟨p, pk'⟩`
  have h1 : 2 * (p ⬝ᵥ (Γ.G *ᵥ v')) = 2 * (p ⬝ᵥ (Γ.G *ᵥ pk')) := by
    have hsw : p ⬝ᵥ (Γ.G *ᵥ (S *ᵥ v')) = p ⬝ᵥ (Γ.G *ᵥ v') := by
      rw [← inner_S_swap Γ L a p v', ← hSdef, hpfix]
    calc 2 * (p ⬝ᵥ (Γ.G *ᵥ v')) = p ⬝ᵥ (Γ.G *ᵥ (v' + S *ᵥ v')) := by
          rw [Matrix.mulVec_add, dotProduct_add, hsw]; ring
      _ = 2 * (p ⬝ᵥ (Γ.G *ᵥ pk')) := by
          rw [hpk', Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
  have h1' : p ⬝ᵥ (Γ.G *ᵥ v') = p ⬝ᵥ (Γ.G *ᵥ pk') := by linarith
  have hpk'fix : S *ᵥ pk' = pk' := half_fixed Γ L a v' pk' hpk'
  have h2 : (S *ᵥ u) ⬝ᵥ (Γ.G *ᵥ pk') = u ⬝ᵥ (Γ.G *ᵥ pk') := by
    rw [inner_S_swap Γ L a u pk', ← hSdef, hpk'fix]
  have hexp : p ⬝ᵥ (Γ.G *ᵥ (v' + (2 : ℤ) • u')) =
      pk ⬝ᵥ (Γ.G *ᵥ pk') + 2 * (u ⬝ᵥ (Γ.G *ᵥ pk')) + 2 * (p ⬝ᵥ (Γ.G *ᵥ u')) := by
    rw [Matrix.mulVec_add, dotProduct_add, h1', Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul,
      hpeq, add_dotProduct, add_dotProduct, h2]
    ring
  rw [hexp]
  obtain ⟨m, hm⟩ := hcoup
  exact ⟨m + u ⬝ᵥ (Γ.G *ᵥ pk') + p ⬝ᵥ (Γ.G *ᵥ u'), by rw [hm]; ring⟩

/-- **The half-projections of the toral lattice are pairwise even**, and so are its
anti-half-projections: for `x, y ∈ M` with `x + S_a x = 2 p`, `y + S_a y = 2 p'`,
`x − S_a x = 2 n`, `y − S_a y = 2 n'`, both `⟨p, p'⟩` and `⟨n, n'⟩` are even. -/
theorem toralLattice_projections_even (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2)
    (x y p p' n n' : Fin c → ℤ) (hx : x ∈ toralLattice Γ L) (hy : y ∈ toralLattice Γ L)
    (hp : x + L.S a *ᵥ x = (2 : ℤ) • p) (hp' : y + L.S a *ᵥ y = (2 : ℤ) • p')
    (hn : x - L.S a *ᵥ x = (2 : ℤ) • n) (hn' : y - L.S a *ᵥ y = (2 : ℤ) • n') :
    (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p') ∧ (2 : ℤ) ∣ n ⬝ᵥ (Γ.G *ᵥ n') := by
  have hpy := halfProj_toral_mem_dual Γ L F hT a x y p hx hy hp
  set S := L.S a with hSdef
  have hpfix : S *ᵥ p = p := half_fixed Γ L a x p hp
  -- `⟨p, y⟩ = ⟨p, p'⟩`
  have hsw : p ⬝ᵥ (Γ.G *ᵥ (S *ᵥ y)) = p ⬝ᵥ (Γ.G *ᵥ y) := by
    rw [← inner_S_swap Γ L a p y, ← hSdef, hpfix]
  have e1 : 2 * (p ⬝ᵥ (Γ.G *ᵥ y)) = 2 * (p ⬝ᵥ (Γ.G *ᵥ p')) := by
    calc 2 * (p ⬝ᵥ (Γ.G *ᵥ y)) = p ⬝ᵥ (Γ.G *ᵥ (y + S *ᵥ y)) := by
          rw [Matrix.mulVec_add, dotProduct_add, hsw]; ring
      _ = 2 * (p ⬝ᵥ (Γ.G *ᵥ p')) := by
          rw [hp', Matrix.mulVec_smul, dotProduct_smul, smul_eq_mul]
  have hpp : (2 : ℤ) ∣ p ⬝ᵥ (Γ.G *ᵥ p') := by
    have : p ⬝ᵥ (Γ.G *ᵥ y) = p ⬝ᵥ (Γ.G *ᵥ p') := by linarith
    rw [← this]; exact hpy
  refine ⟨hpp, ?_⟩
  -- `x = p + n`, `y = p' + n'`, `⟨p, n'⟩ = 0`, so `⟨x, y⟩ = ⟨p, p'⟩ + ⟨n, n'⟩`
  have hxpn : x = p + n := by
    apply vec_cancel_two
    rw [smul_add, ← hp, ← hn]; funext i; simp only [Pi.add_apply, Pi.sub_apply, Pi.smul_apply,
      smul_eq_mul]; ring
  have hypn : y = p' + n' := by
    apply vec_cancel_two
    rw [smul_add, ← hp', ← hn']; funext i; simp only [Pi.add_apply, Pi.sub_apply, Pi.smul_apply,
      smul_eq_mul]; ring
  have hnneg : S *ᵥ n' = -n' := by
    apply vec_cancel_two
    rw [← Matrix.mulVec_smul, ← hn', Matrix.mulVec_sub, Matrix.mulVec_mulVec, hSdef, S_invol L a,
      Matrix.one_mulVec, smul_neg, ← hn']
    abel
  have hp'fix : S *ᵥ p' = p' := half_fixed Γ L a y p' hp'
  have hnneg' : S *ᵥ n = -n := by
    apply vec_cancel_two
    rw [← Matrix.mulVec_smul, ← hn, Matrix.mulVec_sub, Matrix.mulVec_mulVec, hSdef, S_invol L a,
      Matrix.one_mulVec, smul_neg, ← hn]
    abel
  have hpn : p ⬝ᵥ (Γ.G *ᵥ n') = 0 := by
    have h := inner_S_swap Γ L a p n'
    rw [← hSdef, hpfix, hnneg, Matrix.mulVec_neg, dotProduct_neg] at h
    linarith
  have hnp : n ⬝ᵥ (Γ.G *ᵥ p') = 0 := by
    have h := inner_S_swap Γ L a n p'
    rw [← hSdef, hnneg', hp'fix, neg_dotProduct] at h
    linarith
  -- `⟨x, y⟩` is even since `x, y ∈ M` (`M` is 2-isotropic)
  have hxy : (2 : ℤ) ∣ x ⬝ᵥ (Γ.G *ᵥ y) := by
    have hy2 := halfProj_toral_mem_dual Γ L F hT 0 x y x hx hy (by
      rw [L.S_zero, Matrix.one_mulVec, two_smul])
    exact hy2
  have hexp : x ⬝ᵥ (Γ.G *ᵥ y) = p ⬝ᵥ (Γ.G *ᵥ p') + n ⬝ᵥ (Γ.G *ᵥ n') := by
    rw [hxpn, hypn, Matrix.mulVec_add, add_dotProduct, dotProduct_add, dotProduct_add, hpn, hnp]
    ring
  rw [hexp] at hxy
  exact (dvd_add_right hpp).1 hxy

end R58
end B905.LatticeL
