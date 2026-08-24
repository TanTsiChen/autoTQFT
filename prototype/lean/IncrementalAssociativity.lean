/-
autoTQFT -- soundness kernel for incremental associativity rechecking.

The Julia candidate assigns one complete Frobenius orbit at a time.  Its watch
plan associates an equation with every orbit containing any coordinate read by
that equation.  After an accepted parent node, an equation outside the current
orbit's watch list reads only unchanged coordinates, so its partial verdict is
unchanged and need not be recomputed.

This file proves that dependency principle independently of categorical rank,
the particular associativity formula, and the implementation's data layout.
The Julia differential separately checks that its generated support/watch
relation contains every coordinate read by each concrete equation.
-/

namespace AutoTQFT

/-- Two tables may differ only at coordinates selected by `changed`. -/
def ChangedOnlyWithin {Coordinate Value : Type}
    (changed : Coordinate → Prop)
    (before after : Coordinate → Value) : Prop :=
  ∀ coordinate, before coordinate ≠ after coordinate → changed coordinate

/-- A computation observes its input only through `support`. -/
def DependsOnlyOn {Coordinate Value Result : Type}
    (support : Coordinate → Prop)
    (computation : (Coordinate → Value) → Result) : Prop :=
  ∀ left right,
    (∀ coordinate, support coordinate →
      left coordinate = right coordinate) →
    computation left = computation right

/-- Two coordinate predicates are disjoint. -/
def DisjointCoordinates {Coordinate : Type}
    (left right : Coordinate → Prop) : Prop :=
  ∀ coordinate, left coordinate → right coordinate → False

/-- A change disjoint from a support leaves every supported coordinate equal. -/
theorem changedOnlyWithin_agreesOnDisjointSupport
    {Coordinate Value : Type}
    (changed support : Coordinate → Prop)
    (before after : Coordinate → Value)
    (onlyChanged : ChangedOnlyWithin changed before after)
    (disjoint : DisjointCoordinates support changed) :
    ∀ coordinate, support coordinate →
      before coordinate = after coordinate := by
  intro coordinate supported
  apply Classical.byContradiction
  intro differs
  exact disjoint coordinate supported (onlyChanged coordinate differs)

/-- Any support-local computation is preserved by a disjoint update. -/
theorem computationOutsideChangedOrbitIsPreserved
    {Coordinate Value Result : Type}
    (changed support : Coordinate → Prop)
    (computation : (Coordinate → Value) → Result)
    (before after : Coordinate → Value)
    (depends : DependsOnlyOn support computation)
    (onlyChanged : ChangedOnlyWithin changed before after)
    (disjoint : DisjointCoordinates support changed) :
    computation before = computation after := by
  exact depends before after
    (changedOnlyWithin_agreesOnDisjointSupport
      changed support before after onlyChanged disjoint)

/-- In particular, a previously true skipped equation remains true. -/
theorem skippedEquationRemainsTrue
    {Coordinate Value : Type}
    (changed support : Coordinate → Prop)
    (equationPasses : (Coordinate → Value) → Bool)
    (before after : Coordinate → Value)
    (depends : DependsOnlyOn support equationPasses)
    (onlyChanged : ChangedOnlyWithin changed before after)
    (disjoint : DisjointCoordinates support changed)
    (parentPassed : equationPasses before = true) :
    equationPasses after = true := by
  rw [← computationOutsideChangedOrbitIsPreserved
    changed support equationPasses before after depends onlyChanged disjoint]
  exact parentPassed

end AutoTQFT
