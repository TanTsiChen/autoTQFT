/-
autoTQFT -- BasedRingProfile@v1 verification kernel (Lean 4 core only).

Audited generic kernel for the E4 / VERIFIED lane. It is hand-written and
reviewed ONCE; per-candidate certificates are GENERATED from data (the same
`BasedRingPresentationSpec@v1` the exact engine and the store consume) and check
against this kernel -- no candidate is ever hand-written in Lean.

  * `Presentation n`  -- a candidate as data (fusion table, unit, dual);
  * `Axioms P`        -- the based-ring axioms as Props (the mathematical claim);
  * `checkAll P`      -- a computable Boolean decision procedure;
  * `checkAll_iff`    -- SOUNDNESS + COMPLETENESS: `checkAll P = true ↔ Axioms P`,
                         so a `by decide` certificate implies the real axioms and
                         a failing check refutes them.

No mathlib -- finite integer arithmetic only. mathlib enters at the
fusion-category / number-field layer, not here.
-/

namespace AutoTQFT

/-- A candidate based-ring presentation on `n` basis elements, as data:
    fusion coefficients `N a b c`, a unit, and a duality involution. -/
structure Presentation (n : Nat) where
  N : Fin n → Fin n → Fin n → Nat
  unit : Fin n
  dual : Fin n → Fin n

variable {n : Nat}

/-- Σ over the finite basis, core-only. -/
def sumBasis (n : Nat) (f : Fin n → Nat) : Nat :=
  (List.ofFn f).foldl (· + ·) 0

/-- Bounded ∀ over the finite basis, as a Boolean. -/
def bAll (n : Nat) (p : Fin n → Bool) : Bool := (List.finRange n).all p

/-- The reusable bridge: the Boolean bounded-∀ equals the propositional one. -/
theorem bAll_iff (p : Fin n → Bool) : bAll n p = true ↔ ∀ a, p a = true := by
  unfold bAll
  rw [List.all_eq_true]
  exact ⟨fun h a => h a (List.mem_finRange a), fun h a _ => h a⟩

/- ── the axioms, as Props (the mathematical claim) ── -/

/-- Unit equations  N[1,a,b] = N[a,1,b] = δ_{ab}. -/
def UnitAxiom (P : Presentation n) : Prop :=
  ∀ a b : Fin n,
    P.N P.unit a b = (if a = b then 1 else 0) ∧
    P.N a P.unit b = (if a = b then 1 else 0)

/-- Dual involution  1* = 1,  (a*)* = a. -/
def DualInvolution (P : Presentation n) : Prop :=
  P.dual P.unit = P.unit ∧ ∀ a : Fin n, P.dual (P.dual a) = a

/-- Simple-unit pairing  N[a,b,1] = δ_{b,a*}. -/
def Pairing (P : Presentation n) : Prop :=
  ∀ a b : Fin n, P.N a b P.unit = (if b = P.dual a then 1 else 0)

/-- Associativity  Σ_e N[a,b,e] N[e,c,d] = Σ_e N[b,c,e] N[a,e,d]. -/
def Associativity (P : Presentation n) : Prop :=
  ∀ a b c d : Fin n,
    sumBasis n (fun e => P.N a b e * P.N e c d) =
    sumBasis n (fun e => P.N b c e * P.N a e d)

/-- Dual anti-multiplicativity  N[a,b,c] = N[b*,a*,c*]. -/
def DualAntiMult (P : Presentation n) : Prop :=
  ∀ a b c : Fin n, P.N a b c = P.N (P.dual b) (P.dual a) (P.dual c)

/-- Frobenius reciprocity  N[a,b,c] = N[a*,c,b] = N[c,b*,a]. -/
def Frobenius (P : Presentation n) : Prop :=
  ∀ a b c : Fin n,
    P.N a b c = P.N (P.dual a) c b ∧ P.N a b c = P.N c (P.dual b) a

/-- BasedRingProfile@v1 membership: all axioms hold (the mathematical claim). -/
def Axioms (P : Presentation n) : Prop :=
  UnitAxiom P ∧ DualInvolution P ∧ Pairing P ∧
  Associativity P ∧ DualAntiMult P ∧ Frobenius P

/-- Public name for membership. -/
def IsBasedRing (P : Presentation n) : Prop := Axioms P

/- ── the computable decision procedure ── -/

def checkUnit (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b =>
    (P.N P.unit a b == (if a = b then 1 else 0)) &&
    (P.N a P.unit b == (if a = b then 1 else 0))

def checkDualInvol (P : Presentation n) : Bool :=
  (P.dual P.unit == P.unit) && bAll n (fun a => P.dual (P.dual a) == a)

def checkPairing (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => P.N a b P.unit == (if b = P.dual a then 1 else 0)

def checkAssoc (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c => bAll n fun d =>
    sumBasis n (fun e => P.N a b e * P.N e c d) ==
    sumBasis n (fun e => P.N b c e * P.N a e d)

def checkDualAnti (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c =>
    P.N a b c == P.N (P.dual b) (P.dual a) (P.dual c)

def checkFrobenius (P : Presentation n) : Bool :=
  bAll n fun a => bAll n fun b => bAll n fun c =>
    (P.N a b c == P.N (P.dual a) c b) && (P.N a b c == P.N c (P.dual b) a)

/-- BasedRingProfile@v1 membership as a computable Boolean. -/
def checkAll (P : Presentation n) : Bool :=
  checkUnit P && checkDualInvol P && checkPairing P &&
  checkAssoc P && checkDualAnti P && checkFrobenius P

/- ── soundness + completeness of the decision procedure ── -/

theorem checkUnit_iff (P : Presentation n) : checkUnit P = true ↔ UnitAxiom P := by
  simp only [checkUnit, bAll_iff, Bool.and_eq_true, beq_iff_eq, UnitAxiom]

theorem checkDualInvol_iff (P : Presentation n) : checkDualInvol P = true ↔ DualInvolution P := by
  simp only [checkDualInvol, bAll_iff, Bool.and_eq_true, beq_iff_eq, DualInvolution]

theorem checkPairing_iff (P : Presentation n) : checkPairing P = true ↔ Pairing P := by
  simp only [checkPairing, bAll_iff, beq_iff_eq, Pairing]

theorem checkAssoc_iff (P : Presentation n) : checkAssoc P = true ↔ Associativity P := by
  simp only [checkAssoc, bAll_iff, beq_iff_eq, Associativity]

theorem checkDualAnti_iff (P : Presentation n) : checkDualAnti P = true ↔ DualAntiMult P := by
  simp only [checkDualAnti, bAll_iff, beq_iff_eq, DualAntiMult]

theorem checkFrobenius_iff (P : Presentation n) : checkFrobenius P = true ↔ Frobenius P := by
  simp only [checkFrobenius, bAll_iff, Bool.and_eq_true, beq_iff_eq, Frobenius]

/-- The decision procedure is sound and complete for the axioms. -/
theorem checkAll_iff (P : Presentation n) : checkAll P = true ↔ IsBasedRing P := by
  simp only [checkAll, Bool.and_eq_true, checkUnit_iff, checkDualInvol_iff, checkPairing_iff,
             checkAssoc_iff, checkDualAnti_iff, checkFrobenius_iff, IsBasedRing, Axioms, and_assoc]

/-- Certificate helper: a passing decision procedure certifies the axioms.
    A generated cert proves `checkAll P = true` by `decide`/`native_decide`. -/
theorem isBasedRing_of_check (P : Presentation n) (h : checkAll P = true) : IsBasedRing P :=
  (checkAll_iff P).mp h

/-- Refutation helper: a failing decision procedure refutes membership. -/
theorem not_isBasedRing_of_check (P : Presentation n) (h : checkAll P = false) : ¬ IsBasedRing P := by
  rw [← checkAll_iff, h]; decide

end AutoTQFT
