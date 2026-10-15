import EvenCertificate

/-!
# Executable data of the per-pair two-moment certificates

The coordinates of a root of unity `y` against a square root `g` of `s` are the four rationals
`(T y, T (y g), T (y²), T (y² g))`, with `T` the normalized trace. For
`g = w · ∏_{p ∈ Pg} g_p` (`g_p` the quadratic Gauss sum of the odd prime `p`, `w` one of four
explicit square roots of `±1, ±2`), these coordinates are componentwise products of local
tuples, one per prime (`PairCertificate.lean`):

* `loc2 w`: the `2`-part, over the `16`-th roots of unity (and `0`);
* `locG p`: an odd prime of `s` — the trivial root, a root of order `p` (two classes, by the
  Legendre symbol), or order `p²` and more (all zero);
* `locE q`: an odd Cauchy prime not dividing `s` — `T v ∈ {1, -1/(q-1), 0}`.

`profL w Pg Pe` lists all products. All definitions are executable and small; the checks
`localCheck` and `branchCheck` are decided by the kernel (`decide +kernel`).
-/

namespace AutoTQFT

namespace EvenCert

namespace PairCert

/-- Four rational coordinates. -/
abbrev Q4 := ℚ × ℚ × ℚ × ℚ

/-- Componentwise product. -/
def mul4 (a b : Q4) : Q4 := (a.1 * b.1, a.2.1 * b.2.1, a.2.2.1 * b.2.2.1, a.2.2.2 * b.2.2.2)

/-- All componentwise products. -/
def mulL (A B : List Q4) : List Q4 := A.flatMap fun a => B.map (mul4 a)

theorem mem_mulL {A B : List Q4} {a b : Q4} (ha : a ∈ A) (hb : b ∈ B) : mul4 a b ∈ mulL A B :=
  List.mem_flatMap.mpr ⟨a, ha, List.mem_map.mpr ⟨b, hb, rfl⟩⟩

/-- The pairing of a functional with a coordinate tuple. -/
def evalF (y c : Q4) : ℚ := y.1 * c.1 + y.2.1 * c.2.1 + y.2.2.1 * c.2.2.1 + y.2.2.2 * c.2.2.2

/-- Scalar multiple of a coordinate tuple. -/
def smul4 (τ : ℚ) (c : Q4) : Q4 := (τ * c.1, τ * c.2.1, τ * c.2.2.1, τ * c.2.2.2)

theorem evalF_smul4 (y c : Q4) (τ : ℚ) : evalF y (smul4 τ c) = τ * evalF y c := by
  simp only [evalF, smul4]; ring

/-- The normalized trace of `ζ₁₆ ^ n`. -/
def tr16 (n : ℕ) : ℚ := if n % 16 = 0 then 1 else if n % 16 = 8 then -1 else 0

/-- The four `2`-parts of a square root of a squarefree integer. -/
inductive TwoPart
  | one | i | r2 | rm2
  deriving DecidableEq

/-- The `2`-part as an integral combination `∑ c ζ₁₆ ^ e`. -/
def TwoPart.terms : TwoPart → List (ℤ × ℕ)
  | .one => [(1, 0)]
  | .i => [(1, 4)]
  | .r2 => [(1, 2), (1, 14)]
  | .rm2 => [(1, 2), (1, 6)]

/-- The square of the `2`-part. -/
def TwoPart.sq : TwoPart → ℤ
  | .one => 1
  | .i => -1
  | .r2 => 2
  | .rm2 => -2

/-- The normalized trace of `ζ₁₆ ^ n · w`. -/
def trW (w : TwoPart) (n : ℕ) : ℚ := (w.terms.map fun c => (c.1 : ℚ) * tr16 (n + c.2)).sum

/-- Local tuples of the `2`-part. -/
def loc2 (w : TwoPart) : List Q4 :=
  (0, 0, 0, 0) :: (List.range 16).map fun j => (tr16 j, trW w j, tr16 (2 * j), trW w (2 * j))

/-- Local tuples of an odd prime of `s`. -/
def locG (p : ℕ) : List Q4 :=
  let a : ℚ := -1 / ((p : ℚ) - 1)
  let b : ℚ := (p : ℚ) / ((p : ℚ) - 1)
  let l : ℚ := leg p 2
  [(1, 0, 1, 0), (0, 0, 0, 0), (a, b, a, l * b), (a, -b, a, -(l * b))]

/-- Local tuples of an odd Cauchy prime not dividing `s`. -/
def locE (q : ℕ) : List Q4 :=
  let c : ℚ := -1 / ((q : ℚ) - 1)
  [(1, 1, 1, 1), (0, 0, 0, 0), (c, c, c, c)]

/-- All coordinate tuples. -/
def profL (w : TwoPart) (Pg Pe : List ℕ) : List Q4 :=
  Pe.foldr (fun q acc => mulL (locE q) acc) (Pg.foldr (fun p acc => mulL (locG p) acc) (loc2 w))

/-- Every functional of the list is at most `1` on every tuple. -/
def localCheck (certs : List Q4) (C : List Q4) : Bool :=
  certs.all fun y => C.all fun c => decide (evalF y c ≤ 1)

/-- The value of a functional on the two moments of the branch `(ε, ν, t)`: the moment
coordinates are `(-k²/2, -ε f k s/2, -k²/2, ε f s (ν - k t / 2))`. -/
def certVal (k f s : ℕ) (y : Q4) (ε ν t : ℤ) : ℚ :=
  y.1 * (-(k : ℚ) ^ 2 / 2) + y.2.1 * (-((ε : ℚ) * f * k * s) / 2) + y.2.2.1 * (-(k : ℚ) ^ 2 / 2) +
    y.2.2.2 * ((ε : ℚ) * f * s * ((ν : ℚ) - (k : ℚ) * t / 2))

/-- Every admissible branch has a functional whose value exceeds the mass. -/
def branchCheck (N k f s : ℕ) (certs : List Q4) : Bool :=
  [(1 : ℤ), -1].all fun ε => [(1 : ℤ), -1].all fun ν =>
    (List.range (2 * N + 1)).all fun i =>
      let t : ℤ := (i : ℤ) - N
      !(tAdmissible N t) || certs.any fun y => decide (massW N k < certVal k f s y ε ν t)

/-- The sign of `∏ Pg` modulo `4` (the value of `χ₄`). -/
def chi4 (n : ℕ) : ℤ := if n % 4 = 1 then 1 else -1

theorem branchCheck_spec {N k f s : ℕ} {certs : List Q4}
    (hc : branchCheck N k f s certs = true) (ε ν t : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hν : ν = 1 ∨ ν = -1) (ht : |t| ≤ N) (hadm : tAdmissible N t = true) :
    ∃ y ∈ certs, massW N k < certVal k f s y ε ν t := by
  simp only [branchCheck, List.all_eq_true, List.mem_cons, List.not_mem_nil, or_false,
    forall_eq_or_imp, forall_eq, List.mem_range, Bool.or_eq_true, Bool.not_eq_true',
    List.any_eq_true, decide_eq_true_eq] at hc
  have key : ∀ ε' ν', (ε' = 1 ∨ ε' = -1) → (ν' = 1 ∨ ν' = -1) →
      ∀ i < 2 * N + 1, tAdmissible N ((i : ℤ) - N) = false ∨
        ∃ y ∈ certs, massW N k < certVal k f s y ε' ν' ((i : ℤ) - N) := by
    rintro ε' ν' (rfl | rfl) (rfl | rfl)
    · exact hc.1.1
    · exact hc.1.2
    · exact hc.2.1
    · exact hc.2.2
  have hi : (t + N).toNat < 2 * N + 1 := by
    rw [abs_le] at ht
    omega
  have e : ((t + N).toNat : ℤ) - N = t := by
    rw [abs_le] at ht
    omega
  rcases key ε ν hε hν _ hi with h | h
  · rw [e, hadm] at h
    exact absurd h (by simp)
  · rwa [e] at h

/-- Every functional is `≤ 1` and of absolute value `≤ B` on every tuple (for a coordinate
factor `τ` that is either `1` or of absolute value `≤ 1 / B`). -/
def localCheckB (certs : List Q4) (C : List Q4) (B : ℕ) : Bool :=
  certs.all fun y => C.all fun c => decide (evalF y c ≤ 1) && decide (|evalF y c| ≤ B)

theorem localCheckB_spec {certs C : List Q4} {B : ℕ} (hc : localCheckB certs C B = true) {y c : Q4}
    (hy : y ∈ certs) (hcC : c ∈ C) : evalF y c ≤ 1 ∧ |evalF y c| ≤ B := by
  simp only [localCheckB, List.all_eq_true, Bool.and_eq_true, decide_eq_true_eq] at hc
  exact hc y hy c hcC

theorem localCheck_spec {certs C : List Q4} (hc : localCheck certs C = true) {y c : Q4}
    (hy : y ∈ certs) (hcC : c ∈ C) : evalF y c ≤ 1 := by
  simp only [localCheck, List.all_eq_true, decide_eq_true_eq] at hc
  exact hc y hy c hcC

end PairCert

end EvenCert

end AutoTQFT
