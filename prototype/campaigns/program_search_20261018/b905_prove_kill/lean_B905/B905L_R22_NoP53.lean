import B905L_R21_Reduce
import B905L_R26_NoP53

/-!
# Round 22: the core rank-5 configuration `NoP53`

`NoP53` (stated in `B905L_R21_Reduce`): no lifted action of rank `5` on `E8` has type zero
exactly on the vectors with `x 3 = x 4 = 0`.

**Status.** `noP53` is proved: the proof is `R26.noP53_proof` (`B905L_R26_NoP53.lean`), via the
frame reduction, the `so(16)` trace formula on the vector representation `V = ℂ^16`, and the
`code1` / quaternion obstructions.  The hypothesis `hE8` is not needed.
-/

open Matrix

namespace B905.LatticeL
namespace R22

open K11 R13 R16 R20 R21

theorem noP53 (hE8 : R14.E8RankBound) : NoP53 :=
  R26.noP53_proof

end R22
end B905.LatticeL
