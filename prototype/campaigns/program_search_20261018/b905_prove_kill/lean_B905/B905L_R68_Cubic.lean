import B905L_R68_ClassSpan


/-!
# Round 68, front A: the cubic coefficient of the anomaly is local

For elements `a, b` of `A` write `TrivOnMinus L a b` (R61) when `S_b` is trivial on
`Λ^{−S_a}`; by R62 `trivOnMinus_symm` this is symmetric, and it says that the moved lattices of `a`
and `b` are orthogonal and each is fixed by the other element ("disjoint moved pieces").

For an element `x` with an integral shift `(w_x, N)` (R62 `IsShiftOn`, R33 `shift_typeZero`),
`TypeZero x ⟺ 8N² ∣ N²(c − d_x) + 8⟨w_x, w_x⟩`. Write `m_x(v) = v − S_x v` (twice the projection
of `v` to `Λ^{−S_x} ⊗ ℚ`).

* `shift_pair`, `shift_triple`: explicit shifts of `a + b` and `a + b + c` built from shifts of
  `a, b, c` when the moved pieces are pairwise disjoint (the fixed lattice of a sum is the
  intersection of the fixed lattices: `fix_of_fix_add`, `fix_of_fix_add3`).
* `d_pair`, `d_triple`: moved ranks are additive.
* **`typeZero_triple_local`** (the cubic coefficient is local): if `a, b, c` have pairwise
  disjoint moved pieces, share a shift denominator `N`, and all seven nonzero elements of
  `⟨a, b, c⟩` have type zero, then
  `2N² ∣ ⟨m_a(w_b), m_a(w_c)⟩ + ⟨m_b(w_c), m_b(w_a)⟩ + ⟨m_c(w_a), m_c(w_b)⟩`.
  In terms of the rational shifts `s_x = w_x / N` this is
  `Σ_cyc 2⟨π⁻_a s_b, π⁻_a s_c⟩ ∈ ℤ`, where `π⁻_a` is the orthogonal projection to
  `Λ^{−S_a} ⊗ ℚ`: only the components of the shifts **on the moved pieces** enter. The proof is
  the exact identity
  `A_{abc} − 4 (A_{ab} + A_{ac} + A_{bc}) + 16 (A_a + A_b + A_c) =
     −64 Σ_cyc ⟨m_a(w_b), m_a(w_c)⟩` (`anomaly_third_difference`).
-/

open Matrix

namespace B905.LatticeL
namespace R68

open K11 R13 R60 R61 R62

variable {c r : ℕ}

section Generic

variable {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)

/-- `m_a(v) = v − S_a v`. -/
def mv (a : Fin r → ZMod 2) (v : Fin c → ℤ) : Fin c → ℤ := v - L.S a *ᵥ v

lemma S_mv (a : Fin r → ZMod 2) (v : Fin c → ℤ) : L.S a *ᵥ mv L a v = -mv L a v := by
  simp only [mv, mulVec_sub, split_S_S, neg_sub]

lemma S_eq_sub_mv (a : Fin r → ZMod 2) (v : Fin c → ℤ) : L.S a *ᵥ v = v - mv L a v := by
  simp [mv]

lemma S_mv_of_triv {a b : Fin r → ZMod 2} (h : TrivOnMinus L a b) (v : Fin c → ℤ) :
    L.S b *ᵥ mv L a v = mv L a v :=
  h _ (S_mv L a v)

lemma mv_of_fixed {a : Fin r → ZMod 2} {v : Fin c → ℤ} (hv : L.S a *ᵥ v = v) : mv L a v = 0 := by
  simp [mv, hv]

/-! ### Fixed lattices of sums -/

lemma S_comm_vec (a b : Fin r → ZMod 2) (x : Fin c → ℤ) :
    L.S a *ᵥ (L.S b *ᵥ x) = L.S b *ᵥ (L.S a *ᵥ x) := by
  rw [mulVec_mulVec, mulVec_mulVec, split_S_comm]

lemma fix_of_fix_add {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b) {x : Fin c → ℤ}
    (hx : L.S (a + b) *ᵥ x = x) : L.S a *ᵥ x = x ∧ L.S b *ᵥ x = x := by
  rw [L.S_add, ← mulVec_mulVec] at hx
  -- `S_b x = S_a x`
  have hba : L.S b *ᵥ x = L.S a *ᵥ x := by
    have := congrArg (L.S a *ᵥ ·) hx
    simpa only [split_S_S] using this
  have h1 := S_mv_of_triv L hab x
  rw [mv, mulVec_sub, hba, S_comm_vec, hx] at h1
  -- `h1 : S_a x - x = x - S_a x`
  have h2 : L.S a *ᵥ x = x := by
    have h3 : (2 : ℤ) • (L.S a *ᵥ x) = (2 : ℤ) • x := by
      rw [two_smul, two_smul]
      have := congrArg (· + (x + L.S a *ᵥ x)) h1
      try simp only at this
      calc L.S a *ᵥ x + L.S a *ᵥ x = L.S a *ᵥ x - x + (x + L.S a *ᵥ x) := by abel
        _ = x - L.S a *ᵥ x + (x + L.S a *ᵥ x) := this
        _ = x + x := by abel
    exact R58.vec_cancel_two h3
  exact ⟨h2, hba.trans h2⟩

lemma fix_of_fix_add3 {a b c' : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c') {x : Fin c → ℤ}
    (hx : L.S (a + b + c') *ᵥ x = x) :
    L.S a *ᵥ x = x ∧ L.S b *ᵥ x = x ∧ L.S c' *ᵥ x = x := by
  have hx' : L.S a *ᵥ (L.S b *ᵥ (L.S c' *ᵥ x)) = x := by
    rw [L.S_add, L.S_add, ← mulVec_mulVec, ← mulVec_mulVec] at hx
    exact hx
  set y := mv L a x with hy
  have hyb : L.S b *ᵥ y = y := S_mv_of_triv L hab x
  have hyc : L.S c' *ᵥ y = y := S_mv_of_triv L hac x
  have hya : L.S a *ᵥ y = -y := S_mv L a x
  -- `S_a S_b S_c y = y` and `= -y`
  have e1 : L.S a *ᵥ (L.S b *ᵥ (L.S c' *ᵥ y)) = -y := by rw [hyc, hyb, hya]
  have hbcx : L.S b *ᵥ (L.S c' *ᵥ x) = L.S a *ᵥ x := by
    have := congrArg (L.S a *ᵥ ·) hx'
    simpa only [split_S_S] using this
  have e2 : L.S a *ᵥ (L.S b *ᵥ (L.S c' *ᵥ y)) = y := by
    rw [hy, mv, mulVec_sub, mulVec_sub, mulVec_sub, hx']
    congr 1
    rw [S_comm_vec L c' a, S_comm_vec L b a, split_S_S, hbcx]
  have hy0 : y = 0 := by
    have h2 : (2 : ℤ) • y = 0 := by rw [two_smul]; nth_rewrite 1 [← e2]; rw [e1]; abel
    exact (smul_eq_zero.1 h2).resolve_left (by norm_num)
  have hxa : L.S a *ᵥ x = x := by
    have := hy0; rw [hy, mv, sub_eq_zero] at this; exact this.symm
  have hbc' : L.S (b + c') *ᵥ x = x := by
    rw [L.S_add, ← mulVec_mulVec, hbcx, hxa]
  obtain ⟨hxb, hxc⟩ := fix_of_fix_add L hbc hbc'
  exact ⟨hxa, hxb, hxc⟩


lemma mv_add (a : Fin r → ZMod 2) (u v : Fin c → ℤ) : mv L a (u + v) = mv L a u + mv L a v := by
  simp only [mv, mulVec_add]; abel

/-- Disjoint moved pieces: `S_a S_b = S_a + S_b − 1`. -/
lemma S_mul_S_of_triv {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b) :
    L.S a * L.S b = L.S a + L.S b - 1 := by
  have hv : ∀ u : Fin c → ℤ, (L.S a * L.S b) *ᵥ u = (L.S a + L.S b - 1) *ᵥ u := by
    intro u
    have h := S_mv_of_triv L (trivOnMinus_symm L hab) u
    rw [mv, mulVec_sub] at h
    rw [← mulVec_mulVec, sub_mulVec, add_mulVec, one_mulVec]
    have h2 : L.S a *ᵥ (L.S b *ᵥ u) = L.S a *ᵥ u - (u - L.S b *ᵥ u) := by rw [← h]; abel
    rw [h2]; abel
  ext i j
  have := congrFun (hv (Pi.single j 1)) i
  rwa [Matrix.mulVec_single_one, Matrix.mulVec_single_one] at this

lemma trace_pair {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b) :
    (L.S (a + b)).trace = (L.S a).trace + (L.S b).trace - c := by
  rw [L.S_add, S_mul_S_of_triv L hab, Matrix.trace_sub, Matrix.trace_add, Matrix.trace_one,
    Fintype.card_fin]

lemma trace_triple {a b c' : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c') :
    (L.S (a + b + c')).trace = (L.S a).trace + (L.S b).trace + (L.S c').trace - 2 * c := by
  rw [L.S_add, L.S_add, S_mul_S_of_triv L hab, Matrix.sub_mul, Matrix.add_mul, Matrix.one_mul,
    S_mul_S_of_triv L hac, S_mul_S_of_triv L hbc]
  simp only [Matrix.trace_sub, Matrix.trace_add, Matrix.trace_one, Fintype.card_fin]
  ring

/-- The shift of `a + b` built from shifts `w_a`, `w_b`: `2(w_a + w_b) − m_b(w_a) − m_a(w_b)`
(denominator `2N`). -/
def pairShift (a b : Fin r → ZMod 2) (wa wb : Fin c → ℤ) : Fin c → ℤ :=
  (2 : ℤ) • (wa + wb) - mv L b wa - mv L a wb

/-- The shift of `a + b + c`: `4(w_a + w_b + w_c) − 2 Σ_{x ≠ y} m_x(w_y)` (denominator `4N`). -/
def tripleShift (a b c' : Fin r → ZMod 2) (wa wb wc : Fin c → ℤ) : Fin c → ℤ :=
  (4 : ℤ) • (wa + wb + wc) - (2 : ℤ) • ((mv L a wb + mv L a wc) + (mv L b wa + mv L b wc) +
    (mv L c' wa + mv L c' wb))

end Generic

section Cubic

variable (Γ : GramData c) (L : LiftedAction Γ.G r)

/-- The Gram form `⟨u, v⟩ = uᵀ G v`. -/
def ip (u v : Fin c → ℤ) : ℤ := u ⬝ᵥ (Γ.G *ᵥ v)

lemma ip_add_left (u v w : Fin c → ℤ) : ip Γ (u + v) w = ip Γ u w + ip Γ v w := by
  simp [ip, add_dotProduct]

lemma ip_add_right (u v w : Fin c → ℤ) : ip Γ u (v + w) = ip Γ u v + ip Γ u w := by
  simp [ip, mulVec_add, dotProduct_add]

lemma ip_sub_left (u v w : Fin c → ℤ) : ip Γ (u - v) w = ip Γ u w - ip Γ v w := by
  simp [ip, sub_dotProduct]

lemma ip_sub_right (u v w : Fin c → ℤ) : ip Γ u (v - w) = ip Γ u v - ip Γ u w := by
  simp [ip, mulVec_sub, dotProduct_sub]

lemma ip_neg_right (u v : Fin c → ℤ) : ip Γ u (-v) = -ip Γ u v := by
  simp [ip, mulVec_neg, dotProduct_neg]

lemma ip_smul_left (n : ℤ) (u v : Fin c → ℤ) : ip Γ (n • u) v = n * ip Γ u v := by
  unfold ip; rw [smul_dotProduct, smul_eq_mul]

lemma ip_smul_right (n : ℤ) (u v : Fin c → ℤ) : ip Γ u (n • v) = n * ip Γ u v := by
  unfold ip; rw [mulVec_smul, dotProduct_smul, smul_eq_mul]

lemma ip_comm (u v : Fin c → ℤ) : ip Γ u v = ip Γ v u := R57.inner_comm Γ u v

lemma ip_S_S (a : Fin r → ZMod 2) (u v : Fin c → ℤ) :
    ip Γ (L.S a *ᵥ u) (L.S a *ᵥ v) = ip Γ u v := R57.inner_S_S Γ L a u v

lemma ip_S_swap (a : Fin r → ZMod 2) (u v : Fin c → ℤ) :
    ip Γ (L.S a *ᵥ u) v = ip Γ u (L.S a *ᵥ v) := R58.inner_S_swap Γ L a u v

lemma ip_eq_zero_of_pm (a : Fin r → ZMod 2) {u v : Fin c → ℤ} (hu : L.S a *ᵥ u = u)
    (hv : L.S a *ᵥ v = -v) : ip Γ u v = 0 := by
  have h := ip_S_S Γ L a u v
  rw [hu, hv, ip_neg_right] at h
  linarith

/-- `⟨m_a u, m_a v⟩ = 2 ⟨u, m_a v⟩`. -/
lemma ip_mv_mv (a : Fin r → ZMod 2) (u v : Fin c → ℤ) :
    ip Γ (mv L a u) (mv L a v) = 2 * ip Γ u (mv L a v) := by
  simp only [mv, ip_sub_left, ip_sub_right, ip_S_S]
  rw [ip_S_swap Γ L a u v]
  ring

/-- A fixed vector is orthogonal to every `m_a v`. -/
lemma ip_fixed_mv {a : Fin r → ZMod 2} {u : Fin c → ℤ} (hu : L.S a *ᵥ u = u) (v : Fin c → ℤ) :
    ip Γ u (mv L a v) = 0 := by
  simp only [mv, ip_sub_right]
  rw [← ip_S_swap Γ L a u v, hu, sub_self]

/-- Disjoint moved pieces are orthogonal. -/
lemma ip_mv_mv_of_triv {a b : Fin r → ZMod 2} (h : TrivOnMinus L a b) (u v : Fin c → ℤ) :
    ip Γ (mv L a u) (mv L b v) = 0 :=
  ip_eq_zero_of_pm Γ L b (S_mv_of_triv L h u) (S_mv L b v)


/-! ### Shifts of sums -/

variable {Γ L}

lemma pairShift_fixed_left {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    {wa wb : Fin c → ℤ} (hfa : L.S a *ᵥ wa = wa) :
    L.S a *ᵥ pairShift L a b wa wb = pairShift L a b wa wb := by
  have e2 := S_eq_sub_mv L a wb
  have e3 : L.S a *ᵥ mv L b wa = mv L b wa := S_mv_of_triv L (trivOnMinus_symm L hab) wa
  have e4 := S_mv L a wb
  rw [pairShift, mulVec_sub, mulVec_sub, mulVec_smul, mulVec_add, hfa, e2, e3, e4]
  module

lemma pairShift_fixed {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    {wa wb : Fin c → ℤ} (hfa : L.S a *ᵥ wa = wa) (hfb : L.S b *ᵥ wb = wb) :
    L.S (a + b) *ᵥ pairShift L a b wa wb = pairShift L a b wa wb := by
  have h1 : L.S b *ᵥ pairShift L a b wa wb = pairShift L a b wa wb := by
    have e1 := S_eq_sub_mv L b wa
    have e3 := S_mv L b wa
    have e4 : L.S b *ᵥ mv L a wb = mv L a wb := S_mv_of_triv L hab wb
    rw [pairShift, mulVec_sub, mulVec_sub, mulVec_smul, mulVec_add, hfb, e1, e3, e4]
    module
  rw [L.S_add, ← mulVec_mulVec, h1, pairShift_fixed_left hab hfa]

lemma tripleShift_fixed_one {a b c' : Fin r → ZMod 2} (hba : TrivOnMinus L b a)
    (hca : TrivOnMinus L c' a) {wa wb wc : Fin c → ℤ} (hfa : L.S a *ᵥ wa = wa) :
    L.S a *ᵥ tripleShift L a b c' wa wb wc = tripleShift L a b c' wa wb wc := by
  have e2 := S_eq_sub_mv L a wb
  have e3 := S_eq_sub_mv L a wc
  have e4 := S_mv L a wb
  have e5 := S_mv L a wc
  have e6 : L.S a *ᵥ mv L b wa = mv L b wa := S_mv_of_triv L hba wa
  have e7 : L.S a *ᵥ mv L b wc = mv L b wc := S_mv_of_triv L hba wc
  have e8 : L.S a *ᵥ mv L c' wa = mv L c' wa := S_mv_of_triv L hca wa
  have e9 : L.S a *ᵥ mv L c' wb = mv L c' wb := S_mv_of_triv L hca wb
  rw [tripleShift, mulVec_sub, mulVec_smul, mulVec_smul, mulVec_add, mulVec_add, mulVec_add,
    mulVec_add, mulVec_add, mulVec_add, mulVec_add, hfa, e2, e3, e4, e5, e6, e7, e8, e9]
  module

lemma tripleShift_perm1 (a b c' : Fin r → ZMod 2) (wa wb wc : Fin c → ℤ) :
    tripleShift L b a c' wb wa wc = tripleShift L a b c' wa wb wc := by
  simp only [tripleShift]; module

lemma tripleShift_perm2 (a b c' : Fin r → ZMod 2) (wa wb wc : Fin c → ℤ) :
    tripleShift L c' a b wc wa wb = tripleShift L a b c' wa wb wc := by
  simp only [tripleShift]; module

lemma tripleShift_fixed {a b c' : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c') {wa wb wc : Fin c → ℤ}
    (hfa : L.S a *ᵥ wa = wa) (hfb : L.S b *ᵥ wb = wb) (hfc : L.S c' *ᵥ wc = wc) :
    L.S (a + b + c') *ᵥ tripleShift L a b c' wa wb wc = tripleShift L a b c' wa wb wc := by
  have hA := tripleShift_fixed_one (trivOnMinus_symm L hab) (trivOnMinus_symm L hac)
    (wb := wb) (wc := wc) hfa
  have hB : L.S b *ᵥ tripleShift L a b c' wa wb wc = tripleShift L a b c' wa wb wc := by
    rw [← tripleShift_perm1]
    exact tripleShift_fixed_one hab (trivOnMinus_symm L hbc) hfb
  have hC : L.S c' *ᵥ tripleShift L a b c' wa wb wc = tripleShift L a b c' wa wb wc := by
    rw [← tripleShift_perm2]
    exact tripleShift_fixed_one hac hbc hfc
  rw [L.S_add, L.S_add, ← mulVec_mulVec, ← mulVec_mulVec, hC, hB, hA]

/-- `pairShift` is a shift of `a + b` with denominator `2N`. -/
theorem shift_pair {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b) {wa wb : Fin c → ℤ}
    {N : ℤ} (ha : IsShiftOn Γ L a ⊤ wa N) (hb : IsShiftOn Γ L b ⊤ wb N) :
    IsShiftOn Γ L (a + b) ⊤ (pairShift L a b wa wb) (2 * N) := by
  refine ⟨mul_ne_zero two_ne_zero ha.1, pairShift_fixed hab ha.2.1 hb.2.1, fun x _ hx => ?_⟩
  obtain ⟨hxa, hxb⟩ := fix_of_fix_add L hab hx
  have hip : pairShift L a b wa wb ⬝ᵥ (Γ.G *ᵥ x) =
      2 * (wa ⬝ᵥ (Γ.G *ᵥ x) + wb ⬝ᵥ (Γ.G *ᵥ x)) := by
    show ip Γ _ x = 2 * (ip Γ wa x + ip Γ wb x)
    rw [pairShift, ip_sub_left, ip_sub_left, ip_smul_left, ip_add_left, ip_comm Γ (mv L b wa),
      ip_comm Γ (mv L a wb), ip_fixed_mv Γ L hxb, ip_fixed_mv Γ L hxa]
    ring
  obtain ⟨k1, hk1⟩ := ha.2.2 x (AddSubgroup.mem_top x) hxa
  obtain ⟨k2, hk2⟩ := hb.2.2 x (AddSubgroup.mem_top x) hxb
  obtain ⟨j, hj⟩ := R64.bit_add Γ L a b x hxa hxb
  exact ⟨k1 + k2 - j, by rw [hip]; linear_combination 2 * hk1 + 2 * hk2 - 2 * N * hj⟩

/-- `tripleShift` is a shift of `a + b + c` with denominator `4N`. -/
theorem shift_triple {a b c' : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c') {wa wb wc : Fin c → ℤ} {N : ℤ}
    (ha : IsShiftOn Γ L a ⊤ wa N) (hb : IsShiftOn Γ L b ⊤ wb N)
    (hc : IsShiftOn Γ L c' ⊤ wc N) :
    IsShiftOn Γ L (a + b + c') ⊤ (tripleShift L a b c' wa wb wc) (4 * N) := by
  refine ⟨mul_ne_zero (by norm_num) ha.1, tripleShift_fixed hab hac hbc ha.2.1 hb.2.1 hc.2.1,
    fun x _ hx => ?_⟩
  obtain ⟨hxa, hxb, hxc⟩ := fix_of_fix_add3 L hab hac hbc hx
  have hip : tripleShift L a b c' wa wb wc ⬝ᵥ (Γ.G *ᵥ x) =
      4 * (wa ⬝ᵥ (Γ.G *ᵥ x) + wb ⬝ᵥ (Γ.G *ᵥ x) + wc ⬝ᵥ (Γ.G *ᵥ x)) := by
    show ip Γ _ x = 4 * (ip Γ wa x + ip Γ wb x + ip Γ wc x)
    have z : ∀ (y : Fin r → ZMod 2) (v : Fin c → ℤ), L.S y *ᵥ x = x → ip Γ (mv L y v) x = 0 :=
      fun y v hy => by rw [ip_comm]; exact ip_fixed_mv Γ L hy v
    simp only [tripleShift, ip_sub_left, ip_smul_left, ip_add_left, z a _ hxa, z b _ hxb,
      z c' _ hxc]
    ring
  obtain ⟨k1, hk1⟩ := ha.2.2 x (AddSubgroup.mem_top x) hxa
  obtain ⟨k2, hk2⟩ := hb.2.2 x (AddSubgroup.mem_top x) hxb
  obtain ⟨k3, hk3⟩ := hc.2.2 x (AddSubgroup.mem_top x) hxc
  have hxab : L.S (a + b) *ᵥ x = x := by rw [L.S_add, ← mulVec_mulVec, hxb, hxa]
  obtain ⟨j1, hj1⟩ := R64.bit_add Γ L (a + b) c' x hxab hxc
  obtain ⟨j2, hj2⟩ := R64.bit_add Γ L a b x hxa hxb
  exact ⟨k1 + k2 + k3 - j1 - j2, by
    rw [hip]; linear_combination 4 * hk1 + 4 * hk2 + 4 * hk3 - 4 * N * hj1 - 4 * N * hj2⟩


/-! ### Norms of the shifts -/

lemma pairShift_norm {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b) {wa wb : Fin c → ℤ}
    (hfa : L.S a *ᵥ wa = wa) (hfb : L.S b *ᵥ wb = wb) :
    ip Γ (pairShift L a b wa wb) (pairShift L a b wa wb) =
      4 * ip Γ (wa + wb) (wa + wb) - ip Γ (mv L b wa) (mv L b wa) -
        ip Γ (mv L a wb) (mv L a wb) := by
  have h1 : 2 * ip Γ (wa + wb) (mv L b wa) = ip Γ (mv L b wa) (mv L b wa) := by
    rw [← ip_mv_mv, mv_add, mv_of_fixed L hfb, add_zero]
  have h2 : 2 * ip Γ (wa + wb) (mv L a wb) = ip Γ (mv L a wb) (mv L a wb) := by
    rw [← ip_mv_mv, mv_add, mv_of_fixed L hfa, zero_add]
  have o1 := ip_mv_mv_of_triv Γ L (trivOnMinus_symm L hab) wa wb
  have o2 := ip_mv_mv_of_triv Γ L hab wb wa
  have c1 := ip_comm Γ (mv L b wa) (wa + wb)
  have c2 := ip_comm Γ (mv L a wb) (wa + wb)
  rw [pairShift]
  simp only [ip_sub_left, ip_sub_right, ip_smul_left, ip_smul_right]
  linarith

lemma tripleShift_eq (a b c' : Fin r → ZMod 2) (wa wb wc : Fin c → ℤ) :
    tripleShift L a b c' wa wb wc = (4 : ℤ) • (wa + wb + wc) -
      (2 : ℤ) • (mv L a (wb + wc) + mv L b (wa + wc) + mv L c' (wa + wb)) := by
  simp only [tripleShift, mv_add]

lemma tripleShift_norm {a b c' : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c') {wa wb wc : Fin c → ℤ}
    (hfa : L.S a *ᵥ wa = wa) (hfb : L.S b *ᵥ wb = wb) (hfc : L.S c' *ᵥ wc = wc) :
    ip Γ (tripleShift L a b c' wa wb wc) (tripleShift L a b c' wa wb wc) =
      16 * ip Γ (wa + wb + wc) (wa + wb + wc) -
        4 * (ip Γ (mv L a (wb + wc)) (mv L a (wb + wc)) +
          ip Γ (mv L b (wa + wc)) (mv L b (wa + wc)) +
          ip Γ (mv L c' (wa + wb)) (mv L c' (wa + wb))) := by
  have ha : 2 * ip Γ (wa + wb + wc) (mv L a (wb + wc)) =
      ip Γ (mv L a (wb + wc)) (mv L a (wb + wc)) := by
    rw [← ip_mv_mv]; congr 1; simp only [mv_add, mv_of_fixed L hfa]; abel
  have hb : 2 * ip Γ (wa + wb + wc) (mv L b (wa + wc)) =
      ip Γ (mv L b (wa + wc)) (mv L b (wa + wc)) := by
    rw [← ip_mv_mv]; congr 1; simp only [mv_add, mv_of_fixed L hfb]; abel
  have hc : 2 * ip Γ (wa + wb + wc) (mv L c' (wa + wb)) =
      ip Γ (mv L c' (wa + wb)) (mv L c' (wa + wb)) := by
    rw [← ip_mv_mv]; congr 1; simp only [mv_add, mv_of_fixed L hfc]; abel
  have o1 := ip_mv_mv_of_triv Γ L hab (wb + wc) (wa + wc)
  have o2 := ip_mv_mv_of_triv Γ L hac (wb + wc) (wa + wb)
  have o3 := ip_mv_mv_of_triv Γ L hbc (wa + wc) (wa + wb)
  have o4 := ip_mv_mv_of_triv Γ L (trivOnMinus_symm L hab) (wa + wc) (wb + wc)
  have o5 := ip_mv_mv_of_triv Γ L (trivOnMinus_symm L hac) (wa + wb) (wb + wc)
  have o6 := ip_mv_mv_of_triv Γ L (trivOnMinus_symm L hbc) (wa + wb) (wa + wc)
  have c1 := ip_comm Γ (mv L a (wb + wc)) (wa + wb + wc)
  have c2 := ip_comm Γ (mv L b (wa + wc)) (wa + wb + wc)
  have c3 := ip_comm Γ (mv L c' (wa + wb)) (wa + wb + wc)
  rw [tripleShift_eq]
  set W := wa + wb + wc with hW
  simp only [ip_sub_left, ip_sub_right, ip_smul_left, ip_smul_right, ip_add_left, ip_add_right]
  linarith

/-! ### The third difference of the anomaly -/

/-- **The cubic coefficient of the anomaly is local.** Let `a, b, c` have pairwise disjoint moved
pieces (`TrivOnMinus`), with shifts `(w_a, N)`, `(w_b, N)`, `(w_c, N)` on `Λ`. If all seven
nonzero elements of `⟨a, b, c⟩` have type zero, then
`2N² ∣ ⟨m_a w_b, m_a w_c⟩ + ⟨m_b w_c, m_b w_a⟩ + ⟨m_c w_a, m_c w_b⟩` with `m_x v = v − S_x v`. -/
theorem typeZero_triple_local (F : FixedData L) {a b c' : Fin r → ZMod 2}
    (hab : TrivOnMinus L a b) (hac : TrivOnMinus L a c') (hbc : TrivOnMinus L b c')
    {wa wb wc : Fin c → ℤ} {N : ℤ} (ha : IsShiftOn Γ L a ⊤ wa N)
    (hb : IsShiftOn Γ L b ⊤ wb N) (hc : IsShiftOn Γ L c' ⊤ wc N)
    (hTa : TypeZero F a) (hTb : TypeZero F b) (hTc : TypeZero F c')
    (hTab : TypeZero F (a + b)) (hTac : TypeZero F (a + c')) (hTbc : TypeZero F (b + c'))
    (hTabc : TypeZero F (a + b + c')) :
    2 * N ^ 2 ∣ ip Γ (mv L a wb) (mv L a wc) + ip Γ (mv L b wc) (mv L b wa) +
      ip Γ (mv L c' wa) (mv L c' wb) := by
  have key : ∀ (x : Fin r → ZMod 2) (w : Fin c → ℤ) (M : ℤ), IsShiftOn Γ L x ⊤ w M →
      TypeZero F x → ∃ k, M ^ 2 * ((c : ℤ) - F.d x) + 8 * ip Γ w w = 8 * M ^ 2 * k :=
    fun x w M hs hT => (R33.shift_typeZero Γ L F x w M hs.1 hs.2.1
      (fun y hy => hs.2.2 y (AddSubgroup.mem_top y) hy)).1.1 hT
  obtain ⟨Ka, hKa⟩ := key a wa N ha hTa
  obtain ⟨Kb, hKb⟩ := key b wb N hb hTb
  obtain ⟨Kc, hKc⟩ := key c' wc N hc hTc
  obtain ⟨Kab, hKab⟩ := key _ _ _ (shift_pair hab ha hb) hTab
  obtain ⟨Kac, hKac⟩ := key _ _ _ (shift_pair hac ha hc) hTac
  obtain ⟨Kbc, hKbc⟩ := key _ _ _ (shift_pair hbc hb hc) hTbc
  obtain ⟨Kabc, hKabc⟩ := key _ _ _ (shift_triple hab hac hbc ha hb hc) hTabc
  -- moved ranks are additive
  have da := R33.two_d_eq L F a
  have db := R33.two_d_eq L F b
  have dc := R33.two_d_eq L F c'
  have dab := R33.two_d_eq L F (a + b)
  have dac := R33.two_d_eq L F (a + c')
  have dbc := R33.two_d_eq L F (b + c')
  have dabc := R33.two_d_eq L F (a + b + c')
  rw [trace_pair L hab] at dab
  rw [trace_pair L hac] at dac
  rw [trace_pair L hbc] at dbc
  rw [trace_triple L hab hac hbc] at dabc
  have hd : ((c : ℤ) - F.d (a + b + c')) - ((c : ℤ) - F.d (a + b)) - ((c : ℤ) - F.d (a + c')) -
      ((c : ℤ) - F.d (b + c')) + ((c : ℤ) - F.d a) + ((c : ℤ) - F.d b) +
      ((c : ℤ) - F.d c') = 0 := by linarith
  -- the norms
  have nab := pairShift_norm (Γ := Γ) hab ha.2.1 hb.2.1
  have nac := pairShift_norm (Γ := Γ) hac ha.2.1 hc.2.1
  have nbc := pairShift_norm (Γ := Γ) hbc hb.2.1 hc.2.1
  have nabc := tripleShift_norm (Γ := Γ) hab hac hbc ha.2.1 hb.2.1 hc.2.1
  have cab := ip_comm Γ wa wb
  have cac := ip_comm Γ wa wc
  have cbc := ip_comm Γ wb wc
  have m1 := ip_comm Γ (mv L a wb) (mv L a wc)
  have m2 := ip_comm Γ (mv L b wa) (mv L b wc)
  have m3 := ip_comm Γ (mv L c' wa) (mv L c' wb)
  simp only [ip_add_left, ip_add_right, mv_add] at nab nac nbc nabc
  have hn : ip Γ (tripleShift L a b c' wa wb wc) (tripleShift L a b c' wa wb wc) -
      4 * (ip Γ (pairShift L a b wa wb) (pairShift L a b wa wb) +
        ip Γ (pairShift L a c' wa wc) (pairShift L a c' wa wc) +
        ip Γ (pairShift L b c' wb wc) (pairShift L b c' wb wc)) +
      16 * (ip Γ wa wa + ip Γ wb wb + ip Γ wc wc) =
      -8 * (ip Γ (mv L a wb) (mv L a wc) + ip Γ (mv L b wc) (mv L b wa) +
        ip Γ (mv L c' wa) (mv L c' wb)) := by
    rw [nab, nac, nbc, nabc]
    linarith
  refine ⟨-(Kabc - Kab - Kac - Kbc + Ka + Kb + Kc), ?_⟩
  have h64 : 64 * (ip Γ (mv L a wb) (mv L a wc) + ip Γ (mv L b wc) (mv L b wa) +
      ip Γ (mv L c' wa) (mv L c' wb)) =
      64 * (2 * N ^ 2 * -(Kabc - Kab - Kac - Kbc + Ka + Kb + Kc)) := by
    linear_combination (-1 : ℤ) * hKabc + 4 * hKab + 4 * hKac + 4 * hKbc - 16 * hKa -
      16 * hKb - 16 * hKc + 16 * N ^ 2 * hd + 8 * hn
  exact mul_left_cancel₀ (by norm_num) h64

/-- **Second difference** (pair condition) for disjoint moved pieces:
`4N² ∣ 8⟨w_a, w_b⟩ − ⟨m_b w_a, m_b w_a⟩ − ⟨m_a w_b, m_a w_b⟩`. -/
theorem typeZero_pair_cond (F : FixedData L) {a b : Fin r → ZMod 2} (hab : TrivOnMinus L a b)
    {wa wb : Fin c → ℤ} {N : ℤ} (ha : IsShiftOn Γ L a ⊤ wa N) (hb : IsShiftOn Γ L b ⊤ wb N)
    (hTa : TypeZero F a) (hTb : TypeZero F b) (hTab : TypeZero F (a + b)) :
    4 * N ^ 2 ∣ 8 * ip Γ wa wb - ip Γ (mv L b wa) (mv L b wa) - ip Γ (mv L a wb) (mv L a wb) := by
  have key : ∀ (x : Fin r → ZMod 2) (w : Fin c → ℤ) (M : ℤ), IsShiftOn Γ L x ⊤ w M →
      TypeZero F x → ∃ k, M ^ 2 * ((c : ℤ) - F.d x) + 8 * ip Γ w w = 8 * M ^ 2 * k :=
    fun x w M hs hT => (R33.shift_typeZero Γ L F x w M hs.1 hs.2.1
      (fun y hy => hs.2.2 y (AddSubgroup.mem_top y) hy)).1.1 hT
  obtain ⟨Ka, hKa⟩ := key a wa N ha hTa
  obtain ⟨Kb, hKb⟩ := key b wb N hb hTb
  obtain ⟨Kab, hKab⟩ := key _ _ _ (shift_pair hab ha hb) hTab
  have da := R33.two_d_eq L F a
  have db := R33.two_d_eq L F b
  have dab := R33.two_d_eq L F (a + b)
  rw [trace_pair L hab] at dab
  have hd : ((c : ℤ) - F.d (a + b)) - ((c : ℤ) - F.d a) - ((c : ℤ) - F.d b) = 0 := by linarith
  have nab := pairShift_norm (Γ := Γ) hab ha.2.1 hb.2.1
  have cab := ip_comm Γ wa wb
  simp only [ip_add_left, ip_add_right] at nab
  refine ⟨Kab - Ka - Kb, ?_⟩
  have h8 : 8 * (8 * ip Γ wa wb - ip Γ (mv L b wa) (mv L b wa) - ip Γ (mv L a wb) (mv L a wb)) =
      8 * (4 * N ^ 2 * (Kab - Ka - Kb)) := by
    linear_combination hKab - 4 * hKa - 4 * hKb - 4 * N ^ 2 * hd - 8 * nab + 32 * cab
  exact mul_left_cancel₀ (by norm_num) h8

/-- Scaling a shift. -/
lemma isShiftOn_scale {x : Fin r → ZMod 2} {P : AddSubgroup (Fin c → ℤ)} {w : Fin c → ℤ}
    {N : ℤ} (h : IsShiftOn Γ L x P w N) {k : ℤ} (hk : k ≠ 0) : IsShiftOn Γ L x P (k • w) (k * N) := by
  obtain ⟨hN, hw, hc⟩ := h
  refine ⟨mul_ne_zero hk hN, by rw [mulVec_smul, hw], fun y hy hfy => ?_⟩
  obtain ⟨m, hm⟩ := hc y hy hfy
  refine ⟨m, ?_⟩
  have : (k • w) ⬝ᵥ (Γ.G *ᵥ y) = k * (w ⬝ᵥ (Γ.G *ᵥ y)) := by rw [smul_dotProduct, smul_eq_mul]
  rw [this]
  linear_combination k * hm

/-- Shifts of `a, b, c` with a common denominator exist. -/
theorem exists_common_shifts (F : FixedData L) (a b c' : Fin r → ZMod 2) :
    ∃ (wa wb wc : Fin c → ℤ) (N : ℤ), IsShiftOn Γ L a ⊤ wa N ∧ IsShiftOn Γ L b ⊤ wb N ∧
      IsShiftOn Γ L c' ⊤ wc N := by
  obtain ⟨w1, N1, h1⟩ := exists_shift_top Γ L F a
  obtain ⟨w2, N2, h2⟩ := exists_shift_top Γ L F b
  obtain ⟨w3, N3, h3⟩ := exists_shift_top Γ L F c'
  refine ⟨(N2 * N3) • w1, (N1 * N3) • w2, (N1 * N2) • w3, N1 * N2 * N3, ?_, ?_, ?_⟩
  · have := isShiftOn_scale h1 (mul_ne_zero h2.1 h3.1); rwa [show N2 * N3 * N1 = N1 * N2 * N3 by ring] at this
  · have := isShiftOn_scale h2 (mul_ne_zero h1.1 h3.1); rwa [show N1 * N3 * N2 = N1 * N2 * N3 by ring] at this
  · exact isShiftOn_scale h3 (mul_ne_zero h1.1 h2.1)

end Cubic

end R68
end B905.LatticeL
