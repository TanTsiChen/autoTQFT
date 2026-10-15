import DSGeneral

/-!
# Codegree arithmetic of a quadratic extension of an integral fusion category

This file isolates the arithmetic that the relative centre `Z_K(C)` of a rank-one extension
`C ⊃ K` would have to satisfy, as a statement about an *arbitrary* spherical fusion category.

**Setting.** `E'` is a spherical realization of a fusion ring `R'` whose spherical dimensions
are of the form `dim i = a_i + b_i x` with integers `a_i, b_i`, where `x` is an irrational root
of `t² = N + κ t`, `κ = N k`, and every simple is either *integral* (`a_i > 0`, `b_i = 0`) or
*pure* (`a_i = 0`, `b_i > 0`). The two parts have `∑ a_i² = N²` and `∑ b_i² = N`.

For `Z_K(C) = Z(K) ⊕ M` this is the expected shape: `Z(K)` has dimension `N²` and integer
dimensions, and the simples of the pure part `M` have underlying object `b_i X` with
`∑ b_i² = (dim Z_K(C) - N²)/x² = N`. (Constructing `Z_K(C)` itself is *not* done here.)

**Results.**
* `QuadExt.pure_mul_pure`: for pure `i, j`, the integral part of `i ⊗ j` has dimension
  `N b_i b_j` and its pure part has `b`-weight `κ b_i b_j`.
* `QuadExt.conj_isCharacter`: `a_i + b_i (κ - x)` is a character of the fusion ring.
* `QuadExt.exists_codegree_conj` (Ostrik's theorem for that character): there are
  multiplicities `m_i ≥ 0` with `∑ m_i a_i = 1` and `∑ m_i b_i = k`. So `k` is a nonnegative
  integer combination of the pure weights `b_i`.
* `QuadExt.dvd_of_pure_weights`: if every pure simple has the same weight `n`, then `n ∣ k`.
  With a single pure simple (`n² = N`) this is the relative-centre form of `ds_lemma_4_3`.
-/

noncomputable section

namespace AutoTQFT

open Finset

namespace QuadExt

variable {ι' : Type} [Fintype ι'] [DecidableEq ι'] {R' : FusionRingData ι'}
  (E' : SphericalRealization R') {N k : ℕ} {x : ℂ} (a b : ι' → ℤ)

/-- The hypotheses: dimensions `a_i + b_i x` with `x` an irrational root of `t² = N + N k t`. -/
structure Shape : Prop where
  hN : 0 < N
  hx : x ^ 2 = (N : ℂ) + ((N : ℂ) * k) * x
  hirr : x ∉ Set.range (algebraMap ℚ ℂ)
  hdim : ∀ i, E'.dimS i = a i + b i * x
  hpure : ∀ i, (0 < a i ∧ b i = 0) ∨ (a i = 0 ∧ 0 < b i)
  hA : ∑ i, a i ^ 2 = (N : ℤ) ^ 2
  hB : ∑ i, b i ^ 2 = (N : ℤ)

variable {E' a b}

theorem Shape.coord_mul (S : Shape E' (N := N) (k := k) (x := x) a b) (i j : ι') :
    a i * a j + (N : ℤ) * (b i * b j) = ∑ l, (R'.N i j l : ℤ) * a l ∧
      a i * b j + b i * a j + ((N : ℤ) * k) * (b i * b j) = ∑ l, (R'.N i j l : ℤ) * b l := by
  have hm := E'.dimS_mul i j
  simp only [S.hdim] at hm
  have key : ((a i * a j + (N : ℤ) * (b i * b j) - ∑ l, (R'.N i j l : ℤ) * a l : ℤ) : ℂ) +
      ((a i * b j + b i * a j + ((N : ℤ) * k) * (b i * b j) -
        ∑ l, (R'.N i j l : ℤ) * b l : ℤ) : ℂ) * x = 0 := by
    push_cast
    have hsum : ∑ l, (R'.N i j l : ℂ) * ((a l : ℂ) + (b l : ℂ) * x) =
        (∑ l, (R'.N i j l : ℂ) * (a l : ℂ)) + (∑ l, (R'.N i j l : ℂ) * (b l : ℂ)) * x := by
      rw [Finset.sum_mul, ← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun l _ => ?_
      ring
    rw [hsum] at hm
    have hx := S.hx
    linear_combination hm - ((b i : ℂ) * b j) * hx
  obtain ⟨h1, h2⟩ := QuadConj.int_lin S.hirr _ _ key
  exact ⟨by linarith, by linarith⟩

/-- **Pure ⊗ pure.** For pure simples `i, j`, the integral constituents of `i ⊗ j` have total
dimension `N b_i b_j`, and the pure constituents have total weight `κ b_i b_j`. -/
theorem Shape.pure_mul_pure (S : Shape E' (N := N) (k := k) (x := x) a b) {i j : ι'}
    (hi : a i = 0) (hj : a j = 0) :
    ∑ l, (R'.N i j l : ℤ) * a l = (N : ℤ) * (b i * b j) ∧
      ∑ l, (R'.N i j l : ℤ) * b l = ((N : ℤ) * k) * (b i * b j) := by
  obtain ⟨h1, h2⟩ := S.coord_mul i j
  rw [hi, hj] at h1 h2
  constructor <;> linarith

theorem Shape.coord_dual (S : Shape E' (N := N) (k := k) (x := x) a b) (i : ι') :
    a (R'.dual i) = a i ∧ b (R'.dual i) = b i := by
  have hd := E'.dimS_dual i
  rw [S.hdim, S.hdim] at hd
  have : ((a (R'.dual i) - a i : ℤ) : ℂ) + ((b (R'.dual i) - b i : ℤ) : ℂ) * x = 0 := by
    push_cast; linear_combination hd
  obtain ⟨h1, h2⟩ := QuadConj.int_lin S.hirr _ _ this
  exact ⟨by linarith, by linarith⟩

/-- The Galois-conjugate dimension character `a_i + b_i (κ - x)`. -/
def conj (a b : ι' → ℤ) (N k : ℕ) (x : ℂ) (i : ι') : ℂ :=
  a i + b i * (((N : ℂ) * k) - x)

theorem Shape.conj_isCharacter (S : Shape E' (N := N) (k := k) (x := x) a b) (i j : ι') :
    conj a b N k x i * conj a b N k x j = ∑ l, (R'.N i j l : ℂ) * conj a b N k x l := by
  obtain ⟨h1, h2⟩ := S.coord_mul i j
  set y : ℂ := ((N : ℂ) * k) - x
  have hy : y ^ 2 = (N : ℂ) + ((N : ℂ) * k) * y := by
    have hx := S.hx
    simp only [y]
    linear_combination hx
  have hsum : ∑ l, (R'.N i j l : ℂ) * conj a b N k x l =
      ((∑ l, (R'.N i j l : ℤ) * a l : ℤ) : ℂ) + ((∑ l, (R'.N i j l : ℤ) * b l : ℤ) : ℂ) * y := by
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun l _ => ?_
    simp only [conj, y]; ring
  rw [hsum, ← h1, ← h2]
  simp only [conj]
  rw [← show y = ((N : ℂ) * k) - x from rfl]
  push_cast
  linear_combination ((b i : ℂ) * b j) * hy

theorem Shape.sum_sq (S : Shape E' (N := N) (k := k) (x := x) a b) (t : ℂ) :
    ∑ i, ((a i : ℂ) + b i * t) * ((a (R'.dual i) : ℂ) + b (R'.dual i) * t) =
      (N : ℂ) ^ 2 + N * t ^ 2 := by
  have hterm (i : ι') : ((a i : ℂ) + b i * t) * ((a (R'.dual i) : ℂ) + b (R'.dual i) * t) =
      ((a i ^ 2 : ℤ) : ℂ) + ((b i ^ 2 : ℤ) : ℂ) * t ^ 2 := by
    obtain ⟨h1, h2⟩ := S.coord_dual i
    rw [h1, h2]
    have hab : a i * b i = 0 := by
      rcases S.hpure i with ⟨_, h⟩ | ⟨h, _⟩ <;> simp [h]
    have hab' : ((a i : ℂ) * b i) = 0 := by exact_mod_cast hab
    push_cast
    linear_combination (2 * t) * hab'
  rw [Finset.sum_congr rfl fun i _ => hterm i, Finset.sum_add_distrib, ← Finset.sum_mul]
  have hA : ((∑ i, a i ^ 2 : ℤ) : ℂ) = (N : ℂ) ^ 2 := by rw [S.hA]; push_cast; ring
  have hB : ((∑ i, b i ^ 2 : ℤ) : ℂ) = (N : ℂ) := by rw [S.hB]; push_cast; ring
  push_cast at hA hB ⊢
  rw [hA, hB]

/-- **Ostrik's theorem for the conjugate character.** There are multiplicities `m_i ≥ 0` with
`∑ m_i a_i = 1` and `∑ m_i b_i = k`. -/
theorem Shape.exists_codegree_conj (S : Shape E' (N := N) (k := k) (x := x) a b) :
    ∃ m : ι' → ℕ, ∑ i, (m i : ℤ) * a i = 1 ∧ ∑ i, (m i : ℤ) * b i = k := by
  have hN : (N : ℂ) ≠ 0 := by exact_mod_cast S.hN.ne'
  set κ : ℂ := ((N : ℂ) * k) with hκ
  set y : ℂ := κ - x with hy
  have hx := S.hx
  rw [← hκ] at hx
  -- the codegree of the conjugate character
  have hf : ∑ i, conj a b N k x i * conj a b N k x (R'.dual i) = (N : ℂ) ^ 2 + N * y ^ 2 :=
    S.sum_sq y
  have hD : ∑ i, E'.dimS i ^ 2 = (N : ℂ) ^ 2 + N * x ^ 2 := by
    rw [← S.sum_sq x]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [sq, S.hdim, ← S.hdim (R'.dual i), E'.dimS_dual, S.hdim]
  -- `2 N + κ y ≠ 0` by irrationality
  have hyirr : (2 * N : ℂ) + κ * y ≠ 0 := by
    intro h0
    by_cases hk : k = 0
    · have : κ = 0 := by rw [hκ, hk]; simp
      rw [this] at h0
      apply hN; linear_combination h0 / 2
    · have hκ0 : κ ≠ 0 := by
        rw [hκ]; exact mul_ne_zero hN (by exact_mod_cast hk)
      apply S.hirr
      have hxv : x = κ + 2 * N / κ := by
        field_simp
        rw [hy] at h0
        linear_combination -h0
      refine ⟨((N : ℚ) * k) + 2 * N / ((N : ℚ) * k), ?_⟩
      rw [hxv, hκ]
      simp only [eq_ratCast]
      push_cast
      ring
  have hfne : ∑ i, conj a b N k x i * conj a b N k x (R'.dual i) ≠ 0 := by
    rw [hf]
    have : (N : ℂ) ^ 2 + N * y ^ 2 = N * (2 * N + κ * y) := by
      rw [hy]; linear_combination (N : ℂ) * hx
    rw [this]
    exact mul_ne_zero hN hyirr
  obtain ⟨m, hm⟩ := E'.exists_codegree (conj a b N k x) S.conj_isCharacter hfne
  rw [hf, hD] at hm
  have hcomb : ∑ i, (m i : ℂ) * E'.dimS i =
      ((∑ i, (m i : ℤ) * a i : ℤ) : ℂ) + ((∑ i, (m i : ℤ) * b i : ℤ) : ℂ) * x := by
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [S.hdim]; ring
  rw [hcomb] at hm
  set A : ℤ := ∑ i, (m i : ℤ) * a i
  set B : ℤ := ∑ i, (m i : ℤ) * b i
  -- `(A + B x) (2N + κ y) = 2N + κ x`, and `(2N + κ x)(2N + κ y) = N (κ² + 4N)`
  have h1 : ((A : ℂ) + B * x) * (2 * N + κ * y) = 2 * N + κ * x := by
    apply mul_left_cancel₀ hN
    have e1 : (N : ℂ) ^ 2 + N * y ^ 2 = N * (2 * N + κ * y) := by
      rw [hy]; linear_combination (N : ℂ) * hx
    have e2 : (N : ℂ) ^ 2 + N * x ^ 2 = N * (2 * N + κ * x) := by
      linear_combination (N : ℂ) * hx
    rw [e1, e2] at hm
    linear_combination hm
  have hprod : ((2 : ℂ) * N + κ * x) * (2 * N + κ * y) = N * (κ ^ 2 + 4 * N) := by
    rw [hy]; linear_combination (-κ ^ 2) * hx
  have hsq : ((2 : ℂ) * N + κ * x) ^ 2 = (κ ^ 2 + 4 * N) * (N + κ * x) := by
    linear_combination κ ^ 2 * hx
  have hdisc : (κ ^ 2 + 4 * N : ℂ) ≠ 0 := by
    have : (0 : ℝ) < ((N * k : ℕ) : ℝ) ^ 2 + 4 * N := by
      have : (0 : ℝ) < N := by exact_mod_cast S.hN
      positivity
    have h' : ((((N * k : ℕ) : ℝ) ^ 2 + 4 * N : ℝ) : ℂ) ≠ 0 := by
      exact_mod_cast this.ne'
    rw [hκ]; push_cast at h' ⊢; exact h'
  have h2 : ((A : ℂ) + B * x) * N = N + κ * x := by
    apply mul_left_cancel₀ hdisc
    have := congrArg (· * ((2 : ℂ) * N + κ * x)) h1
    linear_combination this - ((A : ℂ) + B * x) * hprod + hsq
  have h3 : ((A - 1 : ℤ) : ℂ) + ((B - k : ℤ) : ℂ) * x = 0 := by
    apply mul_left_cancel₀ hN
    rw [hκ] at h2
    push_cast at h2 ⊢
    linear_combination h2
  obtain ⟨e1, e2⟩ := QuadConj.int_lin S.hirr _ _ h3
  exact ⟨m, by linarith, by linarith⟩

/-- **Equal pure weights.** If every pure simple has weight `n` (`b_i ∈ {0, n}`), then `n ∣ k`. -/
theorem Shape.dvd_of_pure_weights (S : Shape E' (N := N) (k := k) (x := x) a b) (n : ℤ)
    (hn : ∀ i, b i = 0 ∨ b i = n) : n ∣ (k : ℤ) := by
  obtain ⟨m, -, hm⟩ := S.exists_codegree_conj
  rw [← hm]
  refine Finset.dvd_sum fun i _ => ?_
  rcases hn i with h | h <;> rw [h]
  · simp
  · exact Dvd.intro_left _ rfl

/-- **The `(361, 4)` case.** A realization of this shape with `N = 361`, `k = 4` cannot have all
pure weights equal to `19` (in particular, not a single pure simple). -/
theorem Shape.not_pure_weight_19_N361_K4 (S : Shape E' (N := 361) (k := 4) (x := x) a b) :
    ¬ ∀ i, b i = 0 ∨ b i = 19 := by
  intro hn
  have := S.dvd_of_pure_weights 19 hn
  norm_num at this

/-! ### Pointed integral part: all pure weights are equal -/

theorem Shape.coord_unit (S : Shape E' (N := N) (k := k) (x := x) a b) :
    a R'.unit = 1 ∧ b R'.unit = 0 := by
  have hd := E'.dimS_unit
  rw [S.hdim] at hd
  have : ((a R'.unit - 1 : ℤ) : ℂ) + ((b R'.unit : ℤ) : ℂ) * x = 0 := by
    push_cast; linear_combination hd
  obtain ⟨h1, h2⟩ := QuadConj.int_lin S.hirr _ _ this
  exact ⟨by linarith, h2⟩

theorem Shape.a_nonneg (S : Shape E' (N := N) (k := k) (x := x) a b) (i : ι') : 0 ≤ a i := by
  rcases S.hpure i with ⟨h, _⟩ | ⟨h, _⟩ <;> omega

theorem Shape.b_nonneg (S : Shape E' (N := N) (k := k) (x := x) a b) (i : ι') : 0 ≤ b i := by
  rcases S.hpure i with ⟨_, h⟩ | ⟨_, h⟩ <;> omega

/-- An integral simple of dimension `1` is invertible: `l ⊗ l* = 𝟙`. -/
theorem Shape.inv_dual (S : Shape E' (N := N) (k := k) (x := x) a b) {l : ι'} (hl : a l = 1)
    (e : ι') : R'.N l (R'.dual l) e = if e = R'.unit then 1 else 0 := by
  obtain ⟨h1, h2⟩ := S.coord_mul l (R'.dual l)
  obtain ⟨hda, hdb⟩ := S.coord_dual l
  have hbl : b l = 0 := by rcases S.hpure l with ⟨_, h⟩ | ⟨h, _⟩ <;> omega
  rw [hda, hdb, hl, hbl] at h1 h2
  obtain ⟨hu1, hu0⟩ := S.coord_unit
  have hsum : ∑ e, (R'.N l (R'.dual l) e : ℤ) * (a e + b e) = 1 := by
    simp only [mul_add, Finset.sum_add_distrib]; linarith
  have hunit : R'.N l (R'.dual l) R'.unit = 1 := by rw [R'.pairing]; simp
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ R'.unit), hunit, hu1, hu0] at hsum
  have hrest : ∑ e ∈ univ.erase R'.unit, (R'.N l (R'.dual l) e : ℤ) * (a e + b e) = 0 := by
    push_cast at hsum
    linarith
  have hnn : ∀ e ∈ univ.erase R'.unit, 0 ≤ (R'.N l (R'.dual l) e : ℤ) * (a e + b e) :=
    fun e _ => mul_nonneg (by positivity) (add_nonneg (S.a_nonneg e) (S.b_nonneg e))
  split_ifs with he
  · rw [he, hunit]
  · have := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hrest e (by simp [he])
    have hpos : 0 < a e + b e := by rcases S.hpure e with ⟨h, h'⟩ | ⟨h, h'⟩ <;> omega
    have : (R'.N l (R'.dual l) e : ℤ) = 0 := by
      rcases mul_eq_zero.mp this with h | h
      · exact h
      · omega
    exact_mod_cast this

/-- Tensoring with an invertible integral simple maps simples to simples. -/
theorem Shape.sum_mul_inv (S : Shape E' (N := N) (k := k) (x := x) a b) {l : ι'} (hl : a l = 1)
    (y : ι') : ∑ m, R'.N l y m = 1 := by
  have hl' : a (R'.dual l) = 1 := by rw [(S.coord_dual l).1, hl]
  have hinv := S.inv_dual hl'
  rw [R'.dual_dual] at hinv
  have hsq : ∑ m, R'.N l y m * R'.N l y m = 1 := by
    have hassoc := R'.assoc (R'.dual l) l y y
    simp only [hinv, ite_mul, one_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ,
      ite_true, R'.unit_left, ite_true] at hassoc
    rw [hassoc]
    refine Finset.sum_congr rfl fun m _ => ?_
    rw [← R'.frob_left l y m]
  have hle : ∀ m, R'.N l y m ≤ 1 := by
    intro m
    by_contra hm
    push Not at hm
    have : R'.N l y m * R'.N l y m ≤ ∑ m, R'.N l y m * R'.N l y m :=
      Finset.single_le_sum (f := fun m => R'.N l y m * R'.N l y m) (fun _ _ => Nat.zero_le _)
        (Finset.mem_univ m)
    nlinarith
  rw [← hsq]
  refine Finset.sum_congr rfl fun m _ => ?_
  have := hle m
  interval_cases (R'.N l y m) <;> simp

/-- **Pointed integral part ⇒ equal pure weights.** If every integral simple has dimension `1`,
then every pure simple `j` satisfies `b_j · ∑ᵢ bᵢ = N`; in particular all pure weights are
equal. (This is the Frobenius–Perron orbit argument: the invertibles act transitively.) -/
theorem Shape.pointed_weight_mul_sum (S : Shape E' (N := N) (k := k) (x := x) a b)
    (hpt : ∀ i, a i = 0 ∨ a i = 1) {j : ι'} (hj : a j = 0) :
    b j * ∑ i, b i = N := by
  have hjd : a (R'.dual j) = 0 := by rw [(S.coord_dual j).1, hj]
  -- for every `i`, the integral part of `i ⊗ j` has dimension `N b_i b_j`
  have hrow (i : ι') : ∑ l, (R'.N l (R'.dual j) i : ℤ) * a l = (N : ℤ) * (b i * b j) := by
    obtain ⟨h1, -⟩ := S.coord_mul i j
    rw [hj, mul_zero, zero_add] at h1
    rw [h1]
    refine Finset.sum_congr rfl fun l _ => ?_
    rw [R'.frob_right i j l]
  -- summing over `i`: each invertible `l` contributes exactly once
  have htot : ∑ i, ∑ l, (R'.N l (R'.dual j) i : ℤ) * a l = (N : ℤ) ^ 2 := by
    rw [Finset.sum_comm]
    have hl (l : ι') : ∑ i, (R'.N l (R'.dual j) i : ℤ) * a l = a l ^ 2 := by
      rcases hpt l with h | h
      · simp [h]
      · rw [← Finset.sum_mul, h]
        have := S.sum_mul_inv h (R'.dual j)
        rw [show (∑ i, (R'.N l (R'.dual j) i : ℤ)) = 1 by exact_mod_cast this]
        norm_num
    rw [Finset.sum_congr rfl fun l _ => hl l, S.hA]
  simp only [hrow] at htot
  have hN : (0 : ℤ) < N := by exact_mod_cast S.hN
  have : (N : ℤ) * (b j * ∑ i, b i) = (N : ℤ) * N := by
    calc (N : ℤ) * (b j * ∑ i, b i) = ∑ i, (N : ℤ) * (b i * b j) := by
          rw [Finset.mul_sum, Finset.mul_sum]
          exact Finset.sum_congr rfl fun i _ => by ring
      _ = (N : ℤ) * N := by rw [htot]; ring
  have := mul_left_cancel₀ hN.ne' this
  exact this

theorem Shape.pointed_equal_weights (S : Shape E' (N := N) (k := k) (x := x) a b)
    (hpt : ∀ i, a i = 0 ∨ a i = 1) {i j : ι'} (hi : a i = 0) (hj : a j = 0) : b i = b j := by
  have h1 := S.pointed_weight_mul_sum hpt hi
  have h2 := S.pointed_weight_mul_sum hpt hj
  have hpos : 0 < ∑ l, b l := by
    have : 0 < b i := by rcases S.hpure i with ⟨h, _⟩ | ⟨_, h⟩ <;> omega
    exact lt_of_lt_of_le this (Finset.single_le_sum (fun l _ => S.b_nonneg l) (Finset.mem_univ i))
  have : b i * ∑ l, b l = b j * ∑ l, b l := by rw [h1, h2]
  exact mul_right_cancel₀ hpos.ne' this

/-- **The `(361, 4)` case with pointed integral part.** Every pure simple has weight `1` (so
there are exactly `361` pure simples, each with underlying object `X`). -/
theorem Shape.N361_K4_pointed (S : Shape E' (N := 361) (k := 4) (x := x) a b)
    (hpt : ∀ i, a i = 0 ∨ a i = 1) {j : ι'} (hj : a j = 0) : b j = 1 := by
  -- the common weight `n` satisfies `n ∣ 361`
  have hcommon : ∀ i, b i = 0 ∨ b i = b j := by
    intro i
    rcases S.hpure i with ⟨_, h⟩ | ⟨h, _⟩
    · exact Or.inl h
    · exact Or.inr (S.pointed_equal_weights hpt h hj)
  have hdvd : b j ∣ 361 := by
    have := S.pointed_weight_mul_sum hpt hj
    exact Dvd.intro _ (by exact_mod_cast this)
  have hk : b j ∣ 4 := by exact_mod_cast S.dvd_of_pure_weights (b j) hcommon
  have hpos : 0 < b j := by rcases S.hpure j with ⟨h, _⟩ | ⟨_, h⟩ <;> omega
  have hle : b j ≤ 4 := Int.le_of_dvd (by norm_num) hk
  interval_cases h : b j <;> omega

end QuadExt

end AutoTQFT
