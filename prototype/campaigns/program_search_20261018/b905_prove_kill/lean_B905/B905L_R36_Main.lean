import B905L_R36_D16Rad

/-!
# Round 36 (part 5): charge 24 after `E8 ⊕ D16⁺`

`E8³` and `D24⁺` (Round 35) and now `E8 ⊕ D16⁺` (`R36.LOnE8D16_holds`) are done.

* `Remaining24'`: Statement L on every rank-24 even unimodular lattice integrally equivalent
  neither to an `E8³` block lattice, nor to `D24⁺`, nor to `E8 ⊕ D16⁺`.
* `LHoldsAt_twentyfour_of_rem : E8RankBound → Remaining24' → LHoldsAt 24`, and the converse
  (`LHoldsAt_twentyfour_iff'`).
-/

open Matrix

namespace B905.LatticeL
namespace R36

/-- `E8 ⊕ D16⁺` as a `GramData (8 * 3)`. -/
def E8D16' : GramData (8 * 3) := E8D16

/-- **The open part of Statement L at charge 24** after Round 36: the rank-24 even unimodular
lattices not integrally equivalent to `E8³`, `D24⁺` or `E8 ⊕ D16⁺` (by the Niemeier
classification, which is not formalized: the remaining 20 lattices with roots, and Leech). -/
def Remaining24' : Prop :=
  ∀ Γ : GramData (8 * 3),
    (¬ ∃ Γ' : GramData (8 * 3), R9.IsBlockGram8 Γ'.G ∧ Nonempty (R13.IntEquiv Γ.G Γ'.G)) →
    IsEmpty (R13.IntEquiv Γ.G R35.d24G) → IsEmpty (R13.IntEquiv Γ.G E8D16'.G) →
    ∀ r : ℕ, r ≤ 48 → R13.LHoldsFor Γ.G r

/-- `Remaining24'` implies the Round 35 open part `Remaining24`. -/
theorem remaining24_of_rem (hE8 : R14.E8RankBound) (hR : Remaining24') : R35.Remaining24 := by
  intro Γ hB hD r hr
  by_cases hE : Nonempty (R13.IntEquiv Γ.G E8D16'.G)
  · obtain ⟨E⟩ := hE
    exact (R13.LHoldsFor_transport (Γ' := E8D16') E r).2 (LOnE8D16_holds hE8 r)
  · exact hR Γ hB hD (not_nonempty_iff.1 hE) r hr

/-- **`LHoldsAt 24` reduced to `Remaining24'`** (given `E8RankBound`). -/
theorem LHoldsAt_twentyfour_of_rem (hE8 : R14.E8RankBound) (hR : Remaining24') : LHoldsAt 24 :=
  R35.LHoldsAt_twentyfour_of hE8 (remaining24_of_rem hE8 hR)

/-- Given `E8RankBound`, `LHoldsAt 24` is **equivalent** to `Remaining24'`. -/
theorem LHoldsAt_twentyfour_iff' (hE8 : R14.E8RankBound) : LHoldsAt 24 ↔ Remaining24' :=
  ⟨fun h Γ _ _ _ r hr L F hT => h r (by norm_num) (by norm_num) hr Γ L F hT,
    LHoldsAt_twentyfour_of_rem hE8⟩

end R36
end B905.LatticeL
