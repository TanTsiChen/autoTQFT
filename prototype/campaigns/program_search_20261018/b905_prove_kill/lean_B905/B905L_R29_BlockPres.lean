import B905L_R30_AffH83


/-! The slim project's `R29.blockPresL_all` (proved there from `R30.affH83_proof`); in this
verification project it is `R30.blockPresL_all`, which already uses `R19.e8RankBound`. -/

namespace B905.LatticeL
namespace R29

theorem blockPresL_all (_hE8 : R14.E8RankBound) (f : ℕ) : R15.BlockPresL f :=
  R30.blockPresL_all f

end R29
end B905.LatticeL
