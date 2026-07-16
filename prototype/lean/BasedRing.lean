/-
autoTQFT -- BasedRingProfile@v1 as a Lean-decidable predicate (Lean 4 core only).

This is the E4 (Lean-VERIFIED) counterpart of prototype/verify_based_ring.py.
The based-ring axioms of docs/THEORY_AND_REALIZATION_CONTRACTS.md section 3.1 are
bounded quantifications over a finite basis, hence computable Boolean checks; a
specific presentation is certified by `decide` (kernel evaluation) or
`native_decide` (compiled). No mathlib -- finite integer arithmetic only.

A `checkAll P = true` theorem is the Lean certificate that P is a based ring;
a `checkAll P = false` (hence ¬ IsBasedRing) theorem certifies a refutation,
mirroring the DISPROVED outcome of the exact engine.
-/

namespace AutoTQFT

/-- A concrete based-ring presentation on `n` basis elements:
    fusion coefficients `N a b c`, a unit, and a duality involution. -/
structure Presentation (n : Nat) where
  N : Fin n → Fin n → Fin n → Nat
  unit : Fin n
  dual : Fin n → Fin n

variable {n : Nat}

/-- The basis `[0, 1, ..., n-1]` as a concrete list, core-only. -/
def basisList (n : Nat) : List (Fin n) := List.ofFn (fun i => i)

/-- Bounded ∀ over the finite basis, as a Boolean. -/
def bAll (n : Nat) (p : Fin n → Bool) : Bool := (basisList n).all p

/-- Σ over the finite basis, core-only. -/
def sumBasis (n : Nat) (f : Fin n → Nat) : Nat :=
  (List.ofFn f).foldl (· + ·) 0

/-- Predicate 2: unit equations  N[1,a,b] = N[a,1,b] = δ_{ab}. -/
def checkUnit (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b =>
    (P.N P.unit a b == (if a = b then 1 else 0)) &&
    (P.N a P.unit b == (if a = b then 1 else 0))

/-- Predicate 4a: dual involution  1* = 1,  (a*)* = a. -/
def checkDualInvol (P : Presentation n) : Bool :=
  (P.dual P.unit == P.unit) && bAll n (fun a => P.dual (P.dual a) == a)

/-- Predicate 4b: simple-unit pairing  N[a,b,1] = δ_{b,a*}. -/
def checkPairing (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b =>
    P.N a b P.unit == (if b = P.dual a then 1 else 0)

/-- Predicate 3: associativity  Σ_e N[a,b,e] N[e,c,d] = Σ_e N[b,c,e] N[a,e,d]. -/
def checkAssoc (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c => bAll n fun d =>
    sumBasis n (fun e => P.N a b e * P.N e c d) ==
    sumBasis n (fun e => P.N b c e * P.N a e d)

/-- Predicate 5: dual anti-multiplicativity  N[a,b,c] = N[b*,a*,c*]. -/
def checkDualAnti (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c =>
    P.N a b c == P.N (P.dual b) (P.dual a) (P.dual c)

/-- Predicate 6: Frobenius reciprocity  N[a,b,c] = N[a*,c,b] = N[c,b*,a]. -/
def checkFrobenius (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c =>
    (P.N a b c == P.N (P.dual a) c b) && (P.N a b c == P.N c (P.dual b) a)

/-- BasedRingProfile@v1 membership as a computable Boolean. -/
def checkAll (P : Presentation n) : Bool :=
  checkUnit P && checkDualInvol P && checkPairing P &&
  checkAssoc P && checkDualAnti P && checkFrobenius P

/-- BasedRingProfile@v1 membership as a Prop (the Lean certificate target).
    `abbrev` so the `Decidable` instance of the underlying Boolean check is found. -/
abbrev IsBasedRing (P : Presentation n) : Prop := checkAll P = true

/- ── Fibonacci: basis {1, τ}, τ⊗τ = 1 + τ, τ self-dual. ── -/
def fibN (a b c : Fin 2) : Nat :=
  match a.val, b.val, c.val with
  | 0, 0, 0 => 1
  | 0, 1, 1 => 1
  | 1, 0, 1 => 1
  | 1, 1, 0 => 1
  | 1, 1, 1 => 1
  | _, _, _ => 0

def fibonacci : Presentation 2 := { N := fibN, unit := 0, dual := fun a => a }

/-- Lean certificate: Fibonacci is a based ring (kernel-checked). -/
theorem fibonacci_isBasedRing : IsBasedRing fibonacci := by decide

/- ── Toric code: Z₂×Z₂ = {1,e,m,f}, group (XOR) fusion, all self-dual. ── -/
def toricN (a b c : Fin 4) : Nat :=
  if Nat.xor a.val b.val = c.val then 1 else 0

def toricCode : Presentation 4 := { N := toricN, unit := 0, dual := fun a => a }

/-- Lean certificate: the toric-code fusion ring is a based ring (compiled). -/
theorem toricCode_isBasedRing : IsBasedRing toricCode := by native_decide

/- ── A corrupted toric code (e⊗m mis-set from f to e) is refuted, exactly as the
      exact engine returns DISPROVED: Lean certifies refutations too. ── -/
def toricBrokenN (a b c : Fin 4) : Nat :=
  if a.val = 1 ∧ b.val = 2 then (if c.val = 1 then 1 else 0)
  else if Nat.xor a.val b.val = c.val then 1 else 0

def toricBroken : Presentation 4 := { N := toricBrokenN, unit := 0, dual := fun a => a }

/-- Lean certificate of a refutation: the corrupted ring is NOT a based ring. -/
theorem toricBroken_not_isBasedRing : ¬ IsBasedRing toricBroken := by decide

#eval "autoTQFT BasedRingProfile@v1 Lean checks: all theorems above are proved"

end AutoTQFT
