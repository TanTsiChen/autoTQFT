import B905L_R31_Analysis
import B905L_R34_Main


/-!
# Round 32 target: Statement L at charge 16

At charge 16 the even unimodular lattices are `E8 ⊕ E8` (Statement L proved, Round 28/30) and
`D16⁺`.  A minimal counterexample has charge `≥ 16` (`R31.minimal_charge_ge_sixteen`), and none
lives on an `E8^t` block lattice (`R31.counterexample_not_blockE8`).  So Statement L at charge 16
is equivalent to Statement L on `D16⁺`.  Every automorphism of `D16⁺` is a signed permutation of
the standard coordinates (in an orthonormal frame `D16⁺ ⊂ ½ℤ^16`), so lifted actions are
frame-monomial.
-/

namespace B905.LatticeL
namespace R32

/-- **TARGET.** Statement L holds at charge 16. -/
theorem LHoldsAt_sixteen (hE8 : R14.E8RankBound) : LHoldsAt 16 := by
  exact R33.LHoldsAt_sixteen_of_rootSublattice hE8 R34.rootSublattice16

end R32
end B905.LatticeL
