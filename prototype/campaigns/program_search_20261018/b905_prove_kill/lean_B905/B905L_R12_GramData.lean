import B905L_R11_OddExample
import B905L_R12_Frame

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 12: the rank-8 results for Statement L's `GramData 8`

Every `Γ : GramData 8` (a positive-definite, even, unimodular Gram matrix of rank 8, as in
Statement L) has a root and an orthogonal frame of 8 roots.
-/

open Matrix

namespace B905.LatticeL.R12

/-- Every `GramData 8` has a root (a vector of norm 2). -/
theorem gramData8_exists_root (Γ : GramData 8) : ∃ x : Fin 8 → ℤ, x ⬝ᵥ (Γ.G *ᵥ x) = 2 :=
  exists_root_rank_eight Γ.G Γ.symm Γ.posDef Γ.evenDiag (by rw [Γ.det_one]; norm_num)

/-- Every `GramData 8` contains an orthogonal frame of 8 roots: there is an integral `V` with
`Vᵀ G V = 2·I` and `V Vᵀ G = 2·I`. -/
theorem gramData8_exists_frame (Γ : GramData 8) :
    ∃ V : Matrix (Fin 8) (Fin 8) ℤ, Vᵀ * Γ.G * V = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) ∧
      V * Vᵀ * Γ.G = (2 : ℤ) • (1 : Matrix (Fin 8) (Fin 8) ℤ) :=
  exists_frame_matrix Γ.G Γ.symm Γ.posDef Γ.evenDiag Γ.det_one

end B905.LatticeL.R12
