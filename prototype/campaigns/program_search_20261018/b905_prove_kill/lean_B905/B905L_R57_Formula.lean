import B905L_R33_Shift
import B905L_R39_Toral


/-!
# Round 57 (part 2): the explicit anomaly formula on toral cosets

Let `L` be a lifted action on an even unimodular Gram matrix `G`, write `⟨x, y⟩ = xᵀ G y`, and
let `a, k` be elements with `S_k = 1` (`k` is *toral*).  The toral element `k` is the character
`x ↦ (−1)^{τ_k · x}` of the lattice, `τ_k` = the top bits of `t_k`; let `v ∈ ℤ^c` be the lattice
vector with `G v = τ_k` (it exists and is unique since `det G = 1`), so `⟨v, x⟩ = τ_k · x`.

By `R33.shift_typeZero`, the type-zero condition of `a` is read off from any **shift vector**
`s = w / N` fixed by `S_a` with `2 ⟨s, x⟩ ≡ b_a(x) (mod 2)` on the fixed lattice (`b_a(x)` = the
bit of the phase `φ_a(x)`):  with the quarter-anomaly
`Q(a) = (c − d_a) + 8 ⟨s, s⟩`,   `a` has type zero iff `Q(a) ∈ 8ℤ`.
(`c − d_a` is the **moved rank** of `S_a`, the total rank of the characters with `χ(a) = −1`,
`K11.sign_weight_eq`; `8⟨s,s⟩` is the **phase correction** on the fixed lattice.  By
`R56C.anomaly_quarter`, `Q(a) = 4 k_a` and the `F₂`-anomaly is `ω(a) = k_a mod 2`.)

## Results

* `phase_toral_shift`: on the fixed lattice of `S_a`, `φ_{k+a}(x) = φ_a(x) + 2^r ⟨v, x⟩`: the
  toral correction is the linear character `⟨v, ·⟩` restricted to the fixed lattice.
* `shift_toral_coset`: hence `s' = s + (v + S_a v)/4` is a shift vector for `k + a`.
* **`typeZero_toral_coset`** (the coset formula): with `u = v + S_a v` (`= 2 π_+ v`, twice the
  projection of `v` to the fixed space),
  `Q(k + a) = Q(a) + 4 ⟨s, u⟩ + ⟨u, u⟩ / 2`,
  stated with integers: `k + a` has type zero iff
  `16 N² ∣ 2N²(c − d_a) + 16⟨w,w⟩ + 8N⟨w,u⟩ + N²⟨u,u⟩`.
  So on the coset `a + K` of the toral group, the anomaly is a quadratic function of `v`
  (constant `Q(a)`, linear part `4⟨s, u⟩`, quadratic part `⟨π_+ v, π_+ v⟩ · 2`, whose polar form
  is `⟨π_+ v, π_+ v'⟩`, the bilinear form of the fixed lattice on projections, i.e. its
  discriminant form).
* **`typeZero_toral_coset_split`** (fixed/moved split): with `m = v − S_a v` (`= 2 π_- v`),
  `Q(k + a) = Q(a) + Q(k) + 4 ⟨s, u⟩ − ⟨m, m⟩ / 2`,     `Q(k) = 2 ⟨v, v⟩`,
  i.e. `k + a` has type zero iff
  `16 N² ∣ 2N²(c − d_a) + 16⟨w,w⟩ + 4N²⟨v,v⟩ + 8N⟨w,u⟩ − N²⟨m,m⟩`.
  The only non-additive terms are the cross term `4⟨s,u⟩` (fixed lattice) and the norm of the
  moved projection `⟨m, m⟩/2`.  On `E₈` with `S_a = −1` (`d_a = 0`, `s = 0`, `u = 0`, `m = 2v`)
  this gives `Q(k + a) = 8` for every toral `k`: the coset `θ K` is entirely of type zero, as in
  the `2^9` example (`typeZero_toral_coset_neg_one`).
* `exists_shift`: a shift vector always exists (`w = U_a A b_a`, `N = 4`, `A = 2 H_a⁻¹`), so
  **`typeZero_coset_formula`** is unconditional: for every `a` there is a shift `w / N` describing
  the type-zero condition of `a` and of every element `k + a` of its toral coset.
* **`typeZero_triple`**: if `a`, `k` and `k + a` all have type zero then
  `16 N² ∣ 8 N ⟨w, u⟩ − N² ⟨m, m⟩` (`4⟨s, u⟩ − ⟨m, m⟩/2 ∈ 8ℤ`): inside a type-zero subgroup the
  norm of the moved projection of each toral vector is tied to a linear pairing with the shift.
-/

open Matrix

namespace B905.LatticeL
namespace R57

open K11 R13 R16 R20 R21 R33

variable {c r : ℕ}

/-! ### Bits of shifted two-torsion phases -/

lemma bitOf_add_two_pow_mul (z : ZMod (2 ^ (r + 1))) (hz : z = 0 ∨ z = 2 ^ r) (m : ℤ) :
    (2 : ℤ) ∣ bitOf (z + 2 ^ r * ((m : ℤ) : ZMod (2 ^ (r + 1)))) - bitOf z - m := by
  rcases Int.even_or_odd' m with ⟨q, rfl | rfl⟩
  · rw [two_pow_mul_two_mul, add_zero]
    exact ⟨-q, by ring⟩
  · have e : (2 ^ r : ZMod (2 ^ (r + 1))) * (((2 * q + 1 : ℤ)) : ZMod (2 ^ (r + 1))) = 2 ^ r := by
      rw [Int.cast_add, mul_add, two_pow_mul_two_mul, Int.cast_one, mul_one, zero_add]
    rw [e]
    rcases hz with rfl | rfl
    · rw [zero_add]
      have h1 : bitOf (2 ^ r : ZMod (2 ^ (r + 1))) = 1 := by
        unfold bitOf; rw [if_neg two_pow_ne_zero]
      have h0 : bitOf (0 : ZMod (2 ^ (r + 1))) = 0 := by unfold bitOf; rw [if_pos rfl]
      rw [h1, h0]
      exact ⟨-q, by ring⟩
    · rw [two_pow_add_self]
      have h1 : bitOf (2 ^ r : ZMod (2 ^ (r + 1))) = 1 := by
        unfold bitOf; rw [if_neg two_pow_ne_zero]
      have h0 : bitOf (0 : ZMod (2 ^ (r + 1))) = 0 := by unfold bitOf; rw [if_pos rfl]
      rw [h1, h0]
      exact ⟨-q - 1, by ring⟩

/-! ### Isometric involutions and the bilinear form -/

lemma inner_S_left_of_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (v x : Fin c → ℤ) (hx : L.S a *ᵥ x = x) :
    (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ x) = v ⬝ᵥ (Γ.G *ᵥ x) := by
  have hSS : L.S a * L.S a = 1 := S_invol L a
  have hTG : (L.S a)ᵀ * Γ.G = Γ.G * L.S a := by
    calc (L.S a)ᵀ * Γ.G = (L.S a)ᵀ * Γ.G * (L.S a * L.S a) := by rw [hSS, Matrix.mul_one]
      _ = ((L.S a)ᵀ * Γ.G * L.S a) * L.S a := by simp only [Matrix.mul_assoc]
      _ = Γ.G * L.S a := by rw [L.isometry a]
  calc (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ x) = v ⬝ᵥ (((L.S a)ᵀ * Γ.G) *ᵥ x) := by
        rw [dotProduct_comm, dotProduct_mulVec, ← Matrix.mulVec_transpose,
          ← Matrix.mulVec_mulVec, dotProduct_comm]
    _ = v ⬝ᵥ (Γ.G *ᵥ x) := by rw [hTG, ← Matrix.mulVec_mulVec, hx]

lemma inner_S_S (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (v y : Fin c → ℤ) :
    (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ y)) = v ⬝ᵥ (Γ.G *ᵥ y) := by
  calc (L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (L.S a *ᵥ y)) = v ⬝ᵥ (((L.S a)ᵀ * Γ.G * L.S a) *ᵥ y) := by
        rw [dotProduct_comm, dotProduct_mulVec, ← Matrix.mulVec_transpose,
          ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, dotProduct_comm]
    _ = v ⬝ᵥ (Γ.G *ᵥ y) := by rw [L.isometry a]

lemma inner_comm (Γ : GramData c) (x y : Fin c → ℤ) : x ⬝ᵥ (Γ.G *ᵥ y) = y ⬝ᵥ (Γ.G *ᵥ x) :=
  R33.dot_G_comm Γ x y

/-! ### The toral correction of the phase -/

/-- **The toral correction.**  If `S_k = 1` and `G v = τ_k`, then on the fixed lattice of `S_a`
the phase of `k + a` is `φ_{k+a}(x) = φ_a(x) + 2^r ⟨v, x⟩`. -/
theorem phase_toral_shift (Γ : GramData c) (L : LiftedAction Γ.G r) (a k : Fin r → ZMod 2)
    (hk : L.S k = 1) (v : Fin c → ℤ) (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i))
    (x : Fin c → ℤ) (hx : L.S a *ᵥ x = x) :
    phase L (k + a) x = phase L a x + 2 ^ r * (((v ⬝ᵥ (Γ.G *ᵥ x) : ℤ)) : ZMod (2 ^ (r + 1))) := by
  rw [phase_cocycle Γ L k a x, hx, phase_toral L k hk x]
  have e : (fun i => topBit (L.t k i)) ⬝ᵥ x = v ⬝ᵥ (Γ.G *ᵥ x) := by
    rw [← hv, inner_comm, dotProduct_comm]
  rw [e]

/-- `S_{k+a} = S_a` for toral `k`. -/
lemma S_toral_add {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a k : Fin r → ZMod 2) (hk : L.S k = 1) :
    L.S (k + a) = L.S a := by
  rw [L.S_add, hk, Matrix.one_mul]

/-- The fixed lattices of `S_{k+a}` and `S_a` have the same rank. -/
lemma d_toral_add (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) : F.d (k + a) = F.d a := by
  have h1 := two_d_eq L F (k + a)
  have h2 := two_d_eq L F a
  rw [S_toral_add L a k hk] at h1
  have : (F.d (k + a) : ℤ) = F.d a := by linarith
  exact_mod_cast this

/-- **Shift vector of the coset.**  If `w / N` is a shift vector for `a`, then
`(4 w + N (v + S_a v)) / (4 N)` is a shift vector for `k + a`. -/
theorem shift_toral_coset (Γ : GramData c) (L : LiftedAction Γ.G r) (a k : Fin r → ZMod 2)
    (hk : L.S k = 1) (v : Fin c → ℤ) (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i))
    (w : Fin c → ℤ) (N : ℤ)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)) :
    ∀ x, L.S (k + a) *ᵥ x = x →
      (2 * (4 * N)) ∣ 2 * (((4 : ℤ) • w + N • (v + L.S a *ᵥ v)) ⬝ᵥ (Γ.G *ᵥ x)) -
        4 * N * bitOf (phase L (k + a) x) := by
  intro x hx
  rw [S_toral_add L a k hk] at hx
  rw [phase_toral_shift Γ L a k hk v hv x hx]
  obtain ⟨p, hp⟩ := hcong x hx
  obtain ⟨q, hq⟩ := bitOf_add_two_pow_mul (phase L a x) (phase_fixed_cases Γ L a x hx)
    (v ⬝ᵥ (Γ.G *ᵥ x))
  have hu : (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ x) = 2 * (v ⬝ᵥ (Γ.G *ᵥ x)) := by
    rw [add_dotProduct, inner_S_left_of_fixed Γ L a v x hx]; ring
  have hw : ((4 : ℤ) • w + N • (v + L.S a *ᵥ v)) ⬝ᵥ (Γ.G *ᵥ x) =
      4 * (w ⬝ᵥ (Γ.G *ᵥ x)) + N * ((v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ x)) := by
    rw [add_dotProduct, smul_dotProduct, smul_dotProduct, smul_eq_mul, smul_eq_mul]
  rw [hw, hu]
  exact ⟨p - q, by linear_combination 4 * hp - 4 * N * hq⟩

/-! ### The coset formula -/

/-- **The anomaly on a toral coset.**  Let `S_k = 1`, `G v = τ_k`, and let `w / N` be a shift
vector for `a` (fixed by `S_a`, `2⟨w/N, x⟩ ≡ b_a(x)` on the fixed lattice).  With
`u = v + S_a v`, the element `k + a` has type zero iff
`16 N² ∣ 2 N² (c − d_a) + 16 ⟨w, w⟩ + 8 N ⟨w, u⟩ + N² ⟨u, u⟩`,
i.e. `Q(k + a) = Q(a) + 4 ⟨s, u⟩ + ⟨u, u⟩/2 ∈ 8ℤ` with `s = w/N`, `Q(a) = (c − d_a) + 8⟨s, s⟩`. -/
theorem typeZero_toral_coset (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (w : Fin c → ℤ) (N : ℤ) (hN : N ≠ 0)
    (hfix : L.S a *ᵥ w = w)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)) :
    TypeZero F (k + a) ↔
      16 * N ^ 2 ∣ 2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
        8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) +
        N ^ 2 * ((v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) := by
  set u := v + L.S a *ᵥ v with hu
  have hSS : L.S a * L.S a = 1 := S_invol L a
  have hufix : L.S a *ᵥ u = u := by
    rw [hu, Matrix.mulVec_add, Matrix.mulVec_mulVec, hSS, Matrix.one_mulVec, add_comm]
  have hfix' : L.S (k + a) *ᵥ ((4 : ℤ) • w + N • u) = (4 : ℤ) • w + N • u := by
    rw [S_toral_add L a k hk, Matrix.mulVec_add, Matrix.mulVec_smul, Matrix.mulVec_smul, hfix,
      hufix]
  have h4N : (4 * N) ≠ 0 := mul_ne_zero (by norm_num) hN
  have key := (shift_typeZero Γ L F (k + a) ((4 : ℤ) • w + N • u) (4 * N) h4N hfix'
    (shift_toral_coset Γ L a k hk v hv w N hcong)).1
  rw [key, d_toral_add Γ L F a k hk]
  have hexp : ((4 : ℤ) • w + N • u) ⬝ᵥ (Γ.G *ᵥ ((4 : ℤ) • w + N • u)) =
      16 * (w ⬝ᵥ (Γ.G *ᵥ w)) + 8 * N * (w ⬝ᵥ (Γ.G *ᵥ u)) + N ^ 2 * (u ⬝ᵥ (Γ.G *ᵥ u)) := by
    simp only [Matrix.mulVec_add, Matrix.mulVec_smul, dotProduct_add, add_dotProduct,
      smul_dotProduct, dotProduct_smul, smul_eq_mul]
    rw [inner_comm Γ u w]
    ring
  rw [hexp]
  have e : (4 * N) ^ 2 * ((c : ℤ) - F.d a) + 8 * (16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
      8 * N * (w ⬝ᵥ (Γ.G *ᵥ u)) + N ^ 2 * (u ⬝ᵥ (Γ.G *ᵥ u))) =
      8 * (2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
        8 * N * (w ⬝ᵥ (Γ.G *ᵥ u)) + N ^ 2 * (u ⬝ᵥ (Γ.G *ᵥ u))) := by ring
  have e2 : 8 * (4 * N) ^ 2 = 8 * (16 * N ^ 2) := by ring
  rw [e, e2, mul_dvd_mul_iff_left (by norm_num : (8 : ℤ) ≠ 0)]

/-- **Fixed/moved split of the coset formula.**  With `u = v + S_a v` and `m = v − S_a v`,
`k + a` has type zero iff
`16 N² ∣ 2 N² (c − d_a) + 16 ⟨w, w⟩ + 4 N² ⟨v, v⟩ + 8 N ⟨w, u⟩ − N² ⟨m, m⟩`,
i.e. `Q(k + a) = Q(a) + Q(k) + 4 ⟨s, u⟩ − ⟨m, m⟩/2` with `Q(k) = 2⟨v, v⟩`. -/
theorem typeZero_toral_coset_split (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (w : Fin c → ℤ) (N : ℤ) (hN : N ≠ 0)
    (hfix : L.S a *ᵥ w = w)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x)) :
    TypeZero F (k + a) ↔
      16 * N ^ 2 ∣ 2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
        4 * N ^ 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) + 8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) -
        N ^ 2 * ((v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v))) := by
  rw [typeZero_toral_coset Γ L F a k hk v hv w N hN hfix hcong]
  have hpar : (v + L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v)) =
      4 * (v ⬝ᵥ (Γ.G *ᵥ v)) - (v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v)) := by
    simp only [Matrix.mulVec_add, Matrix.mulVec_sub, dotProduct_add, add_dotProduct,
      dotProduct_sub, sub_dotProduct]
    rw [inner_S_S Γ L a v v, inner_comm Γ (L.S a *ᵥ v) v]
    ring
  rw [hpar]
  have e : 2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
      8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) + N ^ 2 * (4 * (v ⬝ᵥ (Γ.G *ᵥ v)) -
        (v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v))) =
      2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
        4 * N ^ 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) + 8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) -
        N ^ 2 * ((v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v))) := by ring
  rw [e]

/-- **Toral cosets of a central involution.**  If `S_a = −1` then the fixed lattice is `0`, and
every element `k + a` of the coset `a K` has type zero iff `a` does: on `E₈` (`c = 8`) the whole
coset `θ K` is of type zero, as in the `2^9` example. -/
theorem typeZero_toral_coset_neg_one (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) (ha : L.S a = -1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) :
    TypeZero F (k + a) ↔ (8 : ℤ) ∣ (c : ℤ) - F.d a := by
  have hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * (1 : ℤ)) ∣ 2 * ((0 : Fin c → ℤ) ⬝ᵥ (Γ.G *ᵥ x)) - 1 * bitOf (phase L a x) := by
    intro x hx
    have hx0 : x = 0 := by
      rw [ha, Matrix.neg_mulVec, Matrix.one_mulVec] at hx
      funext i
      have := congrFun hx i
      simp only [Pi.neg_apply] at this
      simp only [Pi.zero_apply]
      linarith
    subst hx0
    have hp : phase L a 0 = 0 := by
      have h := phase_add Γ L a 0 0
      rw [add_zero, zero_dotProduct, Int.cast_zero, mul_zero, add_zero] at h
      have h2 : phase L a 0 + phase L a 0 - phase L a 0 = phase L a 0 - phase L a 0 := by
        rw [← h]
      simpa using h2
    rw [hp]
    simp [bitOf]
  have hfix : L.S a *ᵥ (0 : Fin c → ℤ) = 0 := Matrix.mulVec_zero _
  rw [typeZero_toral_coset Γ L F a k hk v hv 0 1 one_ne_zero hfix hcong]
  have hu : v + L.S a *ᵥ v = 0 := by
    rw [ha, Matrix.neg_mulVec, Matrix.one_mulVec, add_neg_cancel]
  rw [hu]
  simp only [Matrix.mulVec_zero, dotProduct_zero, mul_zero, add_zero, one_pow, mul_one]
  constructor
  · rintro ⟨q, hq⟩; exact ⟨q, by linarith⟩
  · rintro ⟨q, hq⟩; exact ⟨q, by linarith⟩

/-- **The constraint on a type-zero toral coset.**  If `a`, the toral element `k` and `k + a` all
have type zero, then with any shift `w / N` of `a`, `u = v + S_a v`, `m = v − S_a v`:
`16 N² ∣ 8 N ⟨w, u⟩ − N² ⟨m, m⟩`, i.e. `4 ⟨s, u⟩ − ⟨m, m⟩/2 ∈ 8ℤ`: the moved projection of the
toral vector has norm fixed (mod `16`) by the linear pairing of the shift with its fixed
projection. -/
theorem typeZero_triple (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a k : Fin r → ZMod 2) (hk : L.S k = 1) (v : Fin c → ℤ)
    (hv : Γ.G *ᵥ v = fun i => topBit (L.t k i)) (w : Fin c → ℤ) (N : ℤ) (hN : N ≠ 0)
    (hfix : L.S a *ᵥ w = w)
    (hcong : ∀ x, L.S a *ᵥ x = x →
      (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x))
    (ha : TypeZero F a) (hk0 : TypeZero F k) (hka : TypeZero F (k + a)) :
    16 * N ^ 2 ∣ 8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) -
      N ^ 2 * ((v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v))) := by
  have h1 := (typeZero_toral_coset_split Γ L F a k hk v hv w N hN hfix hcong).1 hka
  have h2 := (shift_typeZero Γ L F a w N hN hfix hcong).1.1 ha
  -- the toral element `k` alone: shift `v / 2`, `d_k = c`
  have hkfix : L.S k *ᵥ v = v := by rw [hk, Matrix.one_mulVec]
  have hkcong : ∀ x, L.S k *ᵥ x = x →
      (2 * (2 : ℤ)) ∣ 2 * (v ⬝ᵥ (Γ.G *ᵥ x)) - 2 * bitOf (phase L k x) := by
    intro x _
    have hph : phase L k x = 0 + 2 ^ r * (((v ⬝ᵥ (Γ.G *ᵥ x) : ℤ)) : ZMod (2 ^ (r + 1))) := by
      rw [phase_toral L k hk x, zero_add]
      congr 2
      rw [← hv, inner_comm, dotProduct_comm]
    obtain ⟨q, hq⟩ := bitOf_add_two_pow_mul (0 : ZMod (2 ^ (r + 1))) (Or.inl rfl)
      (v ⬝ᵥ (Γ.G *ᵥ x))
    rw [← hph] at hq
    have h0 : bitOf (0 : ZMod (2 ^ (r + 1))) = 0 := by unfold bitOf; rw [if_pos rfl]
    rw [h0, sub_zero] at hq
    exact ⟨-q, by linear_combination (-2 : ℤ) * hq⟩
  have h3 := (shift_typeZero Γ L F k v 2 (by norm_num) hkfix hkcong).1.1 hk0
  have hdk : (F.d k : ℤ) = c := by
    have := two_d_eq L F k
    rw [hk, Matrix.trace_one, Fintype.card_fin] at this
    linarith
  rw [hdk, sub_self, mul_zero, zero_add] at h3
  -- `h3 : 32 ∣ 8 ⟨v, v⟩`, so `4 ∣ ⟨v, v⟩`
  obtain ⟨p3, hp3⟩ := h3
  obtain ⟨p2, hp2⟩ := h2
  obtain ⟨p1, hp1⟩ := h1
  have hv4 : v ⬝ᵥ (Γ.G *ᵥ v) = 4 * p3 := by linarith
  refine ⟨p1 - p2 - p3, ?_⟩
  rw [hv4] at hp1
  linear_combination hp1 - 2 * hp2

/-! ### Existence of a shift vector -/

/-- **A shift vector always exists**: `w = U_a A b_a`, `N = 4`, where `A = 2 H_a⁻¹` is the
integral matrix of `R11.exists_twoInv` (so `s = U_a H_a⁻¹ b_a / 2`). -/
theorem exists_shift (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : ∃ (w : Fin c → ℤ) (N : ℤ), N ≠ 0 ∧ L.S a *ᵥ w = w ∧
      ∀ x, L.S a *ᵥ x = x → (2 * N) ∣ 2 * (w ⬝ᵥ (Γ.G *ᵥ x)) - N * bitOf (phase L a x) := by
  obtain ⟨A, -, hAH, hAt, -, -⟩ := R11.exists_twoInv Γ L F a
  have hUfix : ∀ y, L.S a *ᵥ (F.U a *ᵥ y) = F.U a *ᵥ y := by
    intro y
    have h := congrArg (fun M => M *ᵥ y) (F.U_fixed a)
    simp only [Matrix.sub_mul, Matrix.one_mul, Matrix.zero_mulVec, Matrix.sub_mulVec] at h
    rw [Matrix.mulVec_mulVec]
    exact sub_eq_zero.1 h
  refine ⟨F.U a *ᵥ (A *ᵥ R11.bZ F a), 4, by norm_num, hUfix _, ?_⟩
  intro x hx
  obtain ⟨y, rfl⟩ := F.U_spans a x (by rw [Matrix.sub_mulVec, Matrix.one_mulVec, hx, sub_self])
  have hph : phase L a (F.U a *ᵥ y) =
      0 + 2 ^ r * (((y ⬝ᵥ R11.bZ F a : ℤ)) : ZMod (2 ^ (r + 1))) := by
    rw [phase_U Γ L F a y, zero_add]; rfl
  obtain ⟨q, hq⟩ := bitOf_add_two_pow_mul (0 : ZMod (2 ^ (r + 1))) (Or.inl rfl)
    (y ⬝ᵥ R11.bZ F a)
  rw [← hph] at hq
  have h0 : bitOf (0 : ZMod (2 ^ (r + 1))) = 0 := by unfold bitOf; rw [if_pos rfl]
  rw [h0, sub_zero] at hq
  have hdot : (F.U a *ᵥ (A *ᵥ R11.bZ F a)) ⬝ᵥ (Γ.G *ᵥ (F.U a *ᵥ y)) =
      2 * (y ⬝ᵥ R11.bZ F a) := by
    rw [U_dot Γ (F.U a), dotProduct_comm, dotProduct_mulVec, ← Matrix.mulVec_transpose, hAt,
      dotProduct_comm, Matrix.mulVec_mulVec]
    have hAH' : A * ((F.U a)ᵀ * Γ.G * F.U a) = (2 : ℤ) • 1 := hAH
    rw [hAH', Matrix.smul_mulVec, Matrix.one_mulVec, dotProduct_smul, smul_eq_mul,
      dotProduct_comm]
  rw [hdot]
  exact ⟨-q, by linear_combination (-4 : ℤ) * hq⟩

/-- **The coset formula with the canonical shift.**  For every `a` there is a shift `w / N` such
that, for every toral `k` (with `G v = τ_k`), `k + a` has type zero iff
`16 N² ∣ 2 N² (c − d_a) + 16 ⟨w, w⟩ + 4 N² ⟨v, v⟩ + 8 N ⟨w, v + S_a v⟩ − N² ⟨m, m⟩`,
`m = v − S_a v`; moreover `a` itself has type zero iff `8 N² ∣ N² (c − d_a) + 8 ⟨w, w⟩`. -/
theorem typeZero_coset_formula (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : ∃ (w : Fin c → ℤ) (N : ℤ), N ≠ 0 ∧ L.S a *ᵥ w = w ∧
      (TypeZero F a ↔ 8 * N ^ 2 ∣ N ^ 2 * ((c : ℤ) - F.d a) + 8 * (w ⬝ᵥ (Γ.G *ᵥ w))) ∧
      ∀ k, L.S k = 1 → ∀ v : Fin c → ℤ, Γ.G *ᵥ v = (fun i => topBit (L.t k i)) →
        (TypeZero F (k + a) ↔
          16 * N ^ 2 ∣ 2 * N ^ 2 * ((c : ℤ) - F.d a) + 16 * (w ⬝ᵥ (Γ.G *ᵥ w)) +
            4 * N ^ 2 * (v ⬝ᵥ (Γ.G *ᵥ v)) + 8 * N * (w ⬝ᵥ (Γ.G *ᵥ (v + L.S a *ᵥ v))) -
            N ^ 2 * ((v - L.S a *ᵥ v) ⬝ᵥ (Γ.G *ᵥ (v - L.S a *ᵥ v)))) := by
  obtain ⟨w, N, hN, hfix, hcong⟩ := exists_shift Γ L F a
  refine ⟨w, N, hN, hfix, (shift_typeZero Γ L F a w N hN hfix hcong).1, ?_⟩
  intro k hk v hv
  exact typeZero_toral_coset_split Γ L F a k hk v hv w N hN hfix hcong

/-- The lattice vector of a toral element exists: `v = adj(G) τ_k` satisfies `G v = τ_k`. -/
lemma exists_toral_vec (Γ : GramData c) (τ : Fin c → ℤ) : ∃ v : Fin c → ℤ, Γ.G *ᵥ v = τ := by
  refine ⟨Γ.G.adjugate *ᵥ τ, ?_⟩
  rw [Matrix.mulVec_mulVec, Matrix.mul_adjugate, Γ.det_one, one_smul, Matrix.one_mulVec]

end R57
end B905.LatticeL
