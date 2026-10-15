import PairCertData

/-!
# Executable data of the certificates with higher-indicator coordinates

Extension of `PairCertData.lean` by one coordinate `T (y ^ J)` for each `J` in a list `Js`.
A coordinate tuple is a pair `(c, l) : Q4 × List ℚ`: the four coordinates of
`PairCertData.lean` and the list of values `T (y ^ J)`, `J ∈ Js`.

For a `p`-primary root of unity `v` of order `p ^ e`, `v ^ J` has order `p ^ e / gcd (p ^ e, J)`
and `T (v ^ J) = lv p (p ^ e / gcd (p ^ e, J))`, with `lv p 1 = 1`, `lv p p = -1/(p-1)` and
`lv p m = 0` otherwise. The local lists refine those of `PairCertData.lean` by the exponent `e`
of the order (`e ≤ E + 1`; larger exponents give the same values when `p ^ E` divides no `J`);
repeated tuples of the high classes are removed (`List.dedup`).
-/

namespace AutoTQFT

namespace EvenCert

namespace PairCert

/-- Coordinate tuples with higher-indicator coordinates. -/
abbrev QM := Q4 × List ℚ

/-- Componentwise product. -/
def mulM (a b : QM) : QM := (mul4 a.1 b.1, List.zipWith (· * ·) a.2 b.2)

/-- All products of a tuple of `A` and a tuple of `B`. -/
def mulLM (A B : List QM) : List QM := A.flatMap fun a => B.map (mulM a)

theorem mem_mulLM {A B : List QM} {a b : QM} (ha : a ∈ A) (hb : b ∈ B) : mulM a b ∈ mulLM A B :=
  List.mem_flatMap.mpr ⟨a, ha, List.mem_map.mpr ⟨b, hb, rfl⟩⟩

/-- The value of a functional on a tuple. -/
def evalM (y c : QM) : ℚ := evalF y.1 c.1 + (List.zipWith (· * ·) y.2 c.2).sum

/-- The normalized trace of a `p`-primary root of unity of order `m`. -/
def lv (p m : ℕ) : ℚ := if m = 1 then 1 else if m = p then -1 / ((p : ℚ) - 1) else 0

/-- The higher-indicator coordinates of a `p`-primary root of unity of order `p ^ e`. -/
def jl (Js : List ℕ) (p e : ℕ) : List ℚ := Js.map fun J => lv p (p ^ e / Nat.gcd (p ^ e) J)

/-- Local tuples of the `2`-part. -/
def loc2M (w : TwoPart) (Js : List ℕ) (E : ℕ) : List QM :=
  (((List.range (E + 2)).filter (fun e => 5 ≤ e)).map (fun e => ((0, 0, 0, 0), jl Js 2 e))).dedup ++
    (List.range 16).map fun j => ((tr16 j, trW w j, tr16 (2 * j), trW w (2 * j)),
      Js.map fun J => tr16 (J * j))

/-- Local tuples of order `p ^ e`, `2 ≤ e ≤ E + 1`, with vanishing first four coordinates. -/
def highM (Js : List ℕ) (p E : ℕ) : List QM :=
  (((List.range (E + 2)).filter (fun e => 2 ≤ e)).map fun e => ((0, 0, 0, 0), jl Js p e)).dedup

/-- Local tuples of an odd prime of `s`. -/
def locGM (Js : List ℕ) (p E : ℕ) : List QM :=
  let a : ℚ := -1 / ((p : ℚ) - 1)
  let b : ℚ := (p : ℚ) / ((p : ℚ) - 1)
  let l : ℚ := leg p 2
  [((1, 0, 1, 0), jl Js p 0), ((a, b, a, l * b), jl Js p 1), ((a, -b, a, -(l * b)), jl Js p 1)] ++
    highM Js p E

/-- Local tuples of an odd Cauchy prime not dividing `s`. -/
def locEM (Js : List ℕ) (q E : ℕ) : List QM :=
  let c : ℚ := -1 / ((q : ℚ) - 1)
  [((1, 1, 1, 1), jl Js q 0), ((c, c, c, c), jl Js q 1)] ++ highM Js q E

/-- All coordinate tuples. -/
def profLM (w : TwoPart) (Pg Pe Js : List ℕ) (E : ℕ) : List QM :=
  Pe.foldr (fun q acc => mulLM (locEM Js q E) acc)
    (Pg.foldr (fun p acc => mulLM (locGM Js p E) acc) (loc2M w Js E))

/-- Every functional of the list is at most `1` on every tuple. -/
def localCheckM (certs : List QM) (C : List QM) : Bool :=
  certs.all fun y => C.all fun c => decide (evalM y c ≤ 1)

theorem localCheckM_spec {certs C : List QM} (hc : localCheckM certs C = true) {y c : QM}
    (hy : y ∈ certs) (hcC : c ∈ C) : evalM y c ≤ 1 := by
  simp only [localCheckM, List.all_eq_true, decide_eq_true_eq] at hc
  exact hc y hy c hcC

/-- The value of a functional on the moments of the branch `(ε, ν, t)`; each higher moment
`P_J` has normalized trace `-k²/2`. -/
def certValM (k f s : ℕ) (Js : List ℕ) (y : QM) (ε ν t : ℤ) : ℚ :=
  certVal k f s y.1 ε ν t + ((List.zip Js y.2).map fun p => p.2 * (-(k : ℚ) ^ 2 / 2)).sum

/-- Every admissible branch has a functional whose value exceeds the mass. -/
def branchCheckM (N k f s : ℕ) (Js : List ℕ) (certs : List QM) : Bool :=
  [(1 : ℤ), -1].all fun ε => [(1 : ℤ), -1].all fun ν =>
    (List.range (2 * N + 1)).all fun i =>
      let t : ℤ := (i : ℤ) - N
      !(tAdmissible N t) || certs.any fun y => decide (massW N k < certValM k f s Js y ε ν t)

theorem branchCheckM_spec {N k f s : ℕ} {Js : List ℕ} {certs : List QM}
    (hc : branchCheckM N k f s Js certs = true) (ε ν t : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hν : ν = 1 ∨ ν = -1) (ht : |t| ≤ N) (hadm : tAdmissible N t = true) :
    ∃ y ∈ certs, massW N k < certValM k f s Js y ε ν t := by
  simp only [branchCheckM, List.all_eq_true, List.mem_cons, List.not_mem_nil, or_false,
    forall_eq_or_imp, forall_eq, List.mem_range, Bool.or_eq_true, Bool.not_eq_true',
    List.any_eq_true, decide_eq_true_eq] at hc
  have key : ∀ ε' ν', (ε' = 1 ∨ ε' = -1) → (ν' = 1 ∨ ν' = -1) →
      ∀ i < 2 * N + 1, tAdmissible N ((i : ℤ) - N) = false ∨
        ∃ y ∈ certs, massW N k < certValM k f s Js y ε' ν' ((i : ℤ) - N) := by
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

/-- Every `J` avoids some prime of `Pg` (so that `T (g z) = 0` on the span of the `J`-th roots
of unity) and no prime power `p ^ E` with `p ∈ {2} ∪ Pg ∪ Pe` divides a `J`. -/
def jsCheck (Pg Pe Js : List ℕ) (E : ℕ) : Bool :=
  decide (4 ≤ E) && Js.all fun J => decide (0 < J) && Pg.any (fun p => !(decide (p ∣ J))) &&
    (2 :: (Pg ++ Pe)).all fun p => !(decide (p ^ E ∣ J))

end PairCert

end EvenCert

end AutoTQFT
