import CentreLayer2Core
import PartialTrace

/-!
# Powers of the twist of the centre
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory MonoidalCategory PivotalStructure

variable {C : Type*} [Category C] [MonoidalCategory C] [RigidCategory C] [PivotalStructure C]

/-- The twist is the right partial trace of the half-braiding at the object itself. -/
theorem twistMor_eq_ptrR (Z : Center C) : twistMor Z = ptrR Z.1 (Z.2.β Z.1).hom := by
  simp [twistMor, ptrR, capR]

/-- `twistPow Z n = θ_Z^n`. -/
def twistPow (Z : Center C) : ℕ → (Z.1 ⟶ Z.1)
  | 0 => 𝟙 _
  | n + 1 => twistPow Z n ≫ twistMor Z

@[simp] theorem twistPow_zero (Z : Center C) : twistPow Z 0 = 𝟙 _ := rfl

theorem twistPow_succ (Z : Center C) (n : ℕ) :
    twistPow Z (n + 1) = twistPow Z n ≫ twistMor Z := rfl

end AutoTQFT
