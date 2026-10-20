import B905L_R35_D24
import B905L_R25_Vrep

/-!
# Round 35 (part 2): frame coordinates, spinor phases and the vector representation on `D24⁺`

This is the `D24⁺` analogue of the `E8 = D8⁺` modules of Rounds 24–25.  Every lifted action on
`D24⁺` is frame-monomial (`liftedAction_monomial`): its matrices permute the 48 frame
vectors `±2e_k` of `D24 ⊂ D24⁺`.

* `std24 x = (dBm x)/2`: standard coordinates of a `D24` vector (`IsD24 x`, i.e. `x 23` even).
* `Sbm24 S`: the signed permutation matrix of a frame-monomial `S` in standard coordinates.
* `Pm24`, `oo24`, `Qm24`: the phase in the frame cocycle convention, and its extension
  `Qm24 a : ℤ^24 → ℤ/2^{r+2}` to the weight lattice (`Qm24_stdOf`).
* `Delta24 a b ∈ F₂`: the projectivity defect (`Qm24_cocycle`).
* `rhoV24`: the projective representation of `F₂^r` on `V = ℂ^48` (basis: the 48 weights `±e_k`
  of the vector representation of `so(48)`), `rhoV24_projRep`, `rhoV24_iso`, `trace_rhoV24`.
-/

open Matrix

namespace B905.LatticeL
namespace R35

open K11 R13 R16 R20 R21 R24 R25

variable {r : ℕ}

/-! ### Constants -/

/-- `4 dBm⁻¹`: its columns are the lattice coordinates of the frame vectors `2e_k`. -/
def dcL24 : Matrix (Fin 24) (Fin 24) ℤ :=
  !![1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4]

/-- The basis `(2e₀, e₀+e₁, …, e₀+e₁₅)` of `D24`, in lattice coordinates. -/
def B24 : Matrix (Fin 24) (Fin 24) ℤ :=
  !![1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0;
    0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, -1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2]

/-- The same basis in standard coordinates. -/
def M24 : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if i.val = 0 then (if j.val = 0 then 2 else 1) else if i = j then 1 else 0

/-- `2 B24⁻¹`. -/
def B24inv2 : Matrix (Fin 24) (Fin 24) ℤ :=
  !![2, 0, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -11;
    0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 0, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 2, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 1;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]

/-- The frame cocycle matrix `Low_{ij} = [i > j]`. -/
def Low24 : Matrix (Fin 24) (Fin 24) ℤ := fun i j => if j < i then 1 else 0

/-- The comparison matrix `B24ᵀ C B24 − M24ᵀ Low M24`. -/
def Gm24 : Matrix (Fin 24) (Fin 24) ℤ :=
  !![2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0, 2, 0;
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2, 0, -2;
    0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, -2, 0, 0, 0, -1;
    -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, -2, 0, -2;
    0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, -1, 0, 0]

lemma dBm_mul_dcL24 : dBm * dcL24 = (4 : ℤ) • (1 : Matrix (Fin 24) (Fin 24) ℤ) := by
  decide +kernel

lemma dcL24_mul_dBm : dcL24 * dBm = (4 : ℤ) • (1 : Matrix (Fin 24) (Fin 24) ℤ) := by
  decide +kernel

lemma dBm_B24 : dBm * B24 = (2 : ℤ) • M24 := by decide +kernel

lemma B24_B24inv2 : B24 * B24inv2 = (2 : ℤ) • (1 : Matrix (Fin 24) (Fin 24) ℤ) := by
  decide +kernel

lemma Gm24_eq : Gm24 = B24ᵀ * lowerC d24G * B24 - M24ᵀ * Low24 * M24 := by decide +kernel

lemma Gm24_symEven : SymEven Gm24 := by
  constructor
  · intro i j; revert i j; decide
  · intro i; revert i; decide

lemma B24inv2_col (i k : Fin 24) (hk : k ≠ 23) : 2 ∣ B24inv2 i k := by
  rw [Int.dvd_iff_emod_eq_zero]; revert i k; decide

lemma dBm_col (i k : Fin 24) (hk : k ≠ 23) : 2 ∣ dBm i k := by
  rw [Int.dvd_iff_emod_eq_zero]; revert i k; decide

lemma smul_four_cancel24 {S T : Matrix (Fin 24) (Fin 24) ℤ} (h : (4 : ℤ) • S = (4 : ℤ) • T) :
    S = T := by
  ext i j
  have := congrFun (congrFun h i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  omega

/-! ### Bilinear helpers -/

lemma even_mulVec_of24 {M : Matrix (Fin 24) (Fin 24) ℤ} (hM : ∀ i k, k ≠ 23 → 2 ∣ M i k)
    {x : Fin 24 → ℤ} (hx : 2 ∣ x 23) (i : Fin 24) : 2 ∣ (M *ᵥ x) i := by
  simp only [mulVec, dotProduct]
  refine Finset.dvd_sum (fun k _ => ?_)
  by_cases hk : k = 23
  · subst hk; exact Dvd.dvd.mul_left hx _
  · exact Dvd.dvd.mul_right (hM i k hk) _

/-! ### `D24` coordinates -/

/-- `D24 = {x | x 23 even}` inside `D24⁺` (lattice coordinates). -/
def IsD24 (x : Fin 24 → ℤ) : Prop := 2 ∣ x 23

instance : DecidablePred IsD24 := fun x => inferInstanceAs (Decidable (2 ∣ x 23))

/-- Coordinates of a `D24` vector in the basis `B24`. -/
def coord24 (x : Fin 24 → ℤ) : Fin 24 → ℤ := fun k => (B24inv2 *ᵥ x) k / 2

/-- Standard coordinates `(dBm x)/2` of a `D24` vector. -/
def std24 (x : Fin 24 → ℤ) : Fin 24 → ℤ := fun k => (dBm *ᵥ x) k / 2

lemma isD24_add {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) : IsD24 (x + y) := by
  unfold IsD24 at *; simp only [Pi.add_apply]; exact dvd_add hx hy

lemma isD24_neg {x : Fin 24 → ℤ} (hx : IsD24 x) : IsD24 (-x) := by
  unfold IsD24 at *; simp only [Pi.neg_apply]; exact (dvd_neg).2 hx

lemma two_coord24 {x : Fin 24 → ℤ} (hx : IsD24 x) : (2 : ℤ) • coord24 x = B24inv2 *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, coord24]
  exact Int.mul_ediv_cancel' (even_mulVec_of24 B24inv2_col hx k)

lemma two_std24 {x : Fin 24 → ℤ} (hx : IsD24 x) : (2 : ℤ) • std24 x = dBm *ᵥ x := by
  funext k
  simp only [Pi.smul_apply, smul_eq_mul, std24]
  exact Int.mul_ediv_cancel' (even_mulVec_of24 dBm_col hx k)

lemma smul_two_cancel24 {x y : Fin 24 → ℤ} (h : (2 : ℤ) • x = (2 : ℤ) • y) : x = y := by
  funext k
  have := congrFun h k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

lemma B24_coord24 {x : Fin 24 → ℤ} (hx : IsD24 x) : B24 *ᵥ coord24 x = x := by
  apply smul_two_cancel24
  rw [← mulVec_smul, two_coord24 hx, mulVec_mulVec, B24_B24inv2, smul_mulVec, one_mulVec]

lemma M24_coord24 {x : Fin 24 → ℤ} (hx : IsD24 x) : M24 *ᵥ coord24 x = std24 x := by
  apply smul_two_cancel24
  rw [two_std24 hx, ← mulVec_smul]
  calc M24 *ᵥ ((2 : ℤ) • coord24 x) = ((2 : ℤ) • M24) *ᵥ coord24 x := by
        rw [smul_mulVec, mulVec_smul]
    _ = dBm *ᵥ (B24 *ᵥ coord24 x) := by rw [← dBm_B24, mulVec_mulVec]
    _ = dBm *ᵥ x := by rw [B24_coord24 hx]

lemma coord24_add {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) :
    coord24 (x + y) = coord24 x + coord24 y := by
  apply smul_two_cancel24
  rw [two_coord24 (isD24_add hx hy), smul_add, two_coord24 hx, two_coord24 hy, mulVec_add]

lemma std24_add {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) :
    std24 (x + y) = std24 x + std24 y := by
  apply smul_two_cancel24
  rw [two_std24 (isD24_add hx hy), smul_add, two_std24 hx, two_std24 hy, mulVec_add]

lemma isD24_iff_dBm (x : Fin 24 → ℤ) : IsD24 x ↔ ∀ k, 2 ∣ (dBm *ᵥ x) k := by
  constructor
  · intro hx k; exact even_mulVec_of24 dBm_col hx k
  · intro h
    have h15 := h 23
    have e : (dBm *ᵥ x) 23 = x 23 := by
      simp [mulVec, dotProduct, dBm, Fin.sum_univ_succ]
    rw [e] at h15; exact h15

/-! ### The cocycle comparison on `D24` -/

/-- The quadratic correction `g(x) = ∑_{i<j} Gm_ij c_i c_j` (`c = coord24 x`). -/
def g24 (x : Fin 24 → ℤ) : ZMod 2 := quadUp Gm24 (coord24 x)

lemma g24_add {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) :
    g24 (x + y) = g24 x + g24 y + (((coord24 x ⬝ᵥ (Gm24 *ᵥ coord24 y)) : ℤ) : ZMod 2) := by
  unfold g24
  rw [coord24_add hx hy, quadUp_add Gm24 Gm24_symEven]

lemma cocycle_compare24_int {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) :
    x ⬝ᵥ (lowerC d24G *ᵥ y) =
      coord24 x ⬝ᵥ (Gm24 *ᵥ coord24 y) + std24 x ⬝ᵥ (Low24 *ᵥ std24 y) := by
  conv_lhs => rw [← B24_coord24 hx, ← B24_coord24 hy]
  rw [← M24_coord24 hx, ← M24_coord24 hy, R24.bil_conj, R24.bil_conj, Gm24_eq, sub_mulVec,
    dotProduct_sub]
  ring

lemma cocycle_compare24 {x y : Fin 24 → ℤ} (hx : IsD24 x) (hy : IsD24 y) :
    (((x ⬝ᵥ (lowerC d24G *ᵥ y)) : ℤ) : ZMod 2) +
      (((coord24 x ⬝ᵥ (Gm24 *ᵥ coord24 y)) : ℤ) : ZMod 2) =
      (((std24 x ⬝ᵥ (Low24 *ᵥ std24 y)) : ℤ) : ZMod 2) := by
  rw [cocycle_compare24_int hx hy]
  push_cast
  ring_nf
  have : (2 : ZMod 2) = 0 := by decide
  rw [this]; ring

/-! ### Frame-monomial matrices in standard coordinates -/

/-- The frame vectors: `fr24 j` is the `j`-th column of `dcL24`, the vector `2e_j` of `D24`. -/
def fr24 (j : Fin 24) : Fin 24 → ℤ := fun i => dcL24 i j

/-- `S` permutes the frame `{±fr24 j}`. -/
def IsFM24 (S : Matrix (Fin 24) (Fin 24) ℤ) : Prop :=
  ∀ i, ∃ j, S *ᵥ fr24 i = fr24 j ∨ S *ᵥ fr24 i = -fr24 j

lemma dBm_fr24 (k : Fin 24) : dBm *ᵥ fr24 k = fun i => if i = k then 4 else 0 := by
  have h : dBm *ᵥ fr24 k = fun i => (dBm * dcL24) i k := by
    funext i; simp [fr24, mulVec, dotProduct, Matrix.mul_apply]
  rw [h, dBm_mul_dcL24]
  funext i
  simp [Matrix.one_apply]

lemma dBm_mulVec_inj {x y : Fin 24 → ℤ} (h : dBm *ᵥ x = dBm *ᵥ y) : x = y := by
  have h2 : dcL24 *ᵥ (dBm *ᵥ x) = dcL24 *ᵥ (dBm *ᵥ y) := by rw [h]
  rw [mulVec_mulVec, mulVec_mulVec, dcL24_mul_dBm, smul_mulVec, smul_mulVec, one_mulVec,
    one_mulVec] at h2
  funext k
  have := congrFun h2 k
  simp only [Pi.smul_apply, smul_eq_mul] at this
  omega

lemma fr24_inj {j k : Fin 24} (h : fr24 j = fr24 k) : j = k := by
  have h1 := congrArg (fun v => dBm *ᵥ v) h
  simp only [dBm_fr24] at h1
  have := congrFun h1 j
  simp only [if_true] at this
  by_contra hjk
  rw [if_neg hjk] at this
  norm_num at this

lemma fr24_ne_neg (j k : Fin 24) : fr24 j ≠ -fr24 k := by
  intro h
  have h1 := congrArg (fun v => dBm *ᵥ v) h
  simp only [mulVec_neg, dBm_fr24] at h1
  have := congrFun h1 j
  simp only [Pi.neg_apply, if_true] at this
  split_ifs at this <;> norm_num at this

/-- Every lifted action on `D24⁺` is frame-monomial. -/
theorem isFM24_of (L : LiftedAction d24G r) (a : Fin r → ZMod 2) : IsFM24 (L.S a) := by
  obtain ⟨π, s, hs, -, hP⟩ := liftedAction_monomial L a
  intro j
  refine ⟨π j, ?_⟩
  have key : dBm *ᵥ (L.S a *ᵥ fr24 j) = dBm *ᵥ (s j • fr24 (π j)) := by
    rw [mulVec_mulVec, hP, ← mulVec_mulVec, dBm_fr24, mulVec_smul, dBm_fr24]
    funext i
    simp only [mulVec, dotProduct, of_apply, Pi.smul_apply, smul_eq_mul]
    rw [Finset.sum_eq_single j]
    · by_cases h : i = π j <;> simp [h]
    · intro b _ hb; simp [hb]
    · intro h; exact absurd (Finset.mem_univ _) h
  have := dBm_mulVec_inj key
  rcases hs j with h | h
  · left; rw [this, h, one_smul]
  · right; rw [this, h, neg_one_smul]

open Classical in
/-- The permutation part of a frame-monomial matrix. -/
noncomputable def fperm24 (S : Matrix (Fin 24) (Fin 24) ℤ) (j : Fin 24) : Fin 24 :=
  if h : ∃ k, S *ᵥ fr24 j = fr24 k ∨ S *ᵥ fr24 j = -fr24 k then Classical.choose h else j

open Classical in
/-- The sign part of a frame-monomial matrix. -/
noncomputable def fsign24 (S : Matrix (Fin 24) (Fin 24) ℤ) (j : Fin 24) : ℤ :=
  if S *ᵥ fr24 j = fr24 (fperm24 S j) then 1 else -1

lemma fsign24_cases (S : Matrix (Fin 24) (Fin 24) ℤ) (j : Fin 24) :
    fsign24 S j = 1 ∨ fsign24 S j = -1 := by
  unfold fsign24; split_ifs <;> simp

lemma fsign24_sq (S : Matrix (Fin 24) (Fin 24) ℤ) (j : Fin 24) : fsign24 S j * fsign24 S j = 1 := by
  rcases fsign24_cases S j with h | h <;> rw [h] <;> norm_num

lemma S_fr24 {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (j : Fin 24) :
    S *ᵥ fr24 j = fsign24 S j • fr24 (fperm24 S j) := by
  have h := hS j
  have hp : fperm24 S j = Classical.choose h := by unfold fperm24; rw [dif_pos h]
  have hc := Classical.choose_spec h
  rw [← hp] at hc
  unfold fsign24
  split_ifs with h1
  · rw [one_smul, h1]
  · rcases hc with hc | hc
    · exact absurd hc h1
    · rw [hc, neg_one_smul]

/-- The matrix of a frame-monomial `S` in standard coordinates. -/
def Sbm24 (S : Matrix (Fin 24) (Fin 24) ℤ) : Matrix (Fin 24) (Fin 24) ℤ :=
  fun i j => (dBm * S * dcL24) i j / 4

lemma dSd_apply (S : Matrix (Fin 24) (Fin 24) ℤ) (i j : Fin 24) :
    (dBm * S * dcL24) i j = (dBm *ᵥ (S *ᵥ fr24 j)) i := by
  rw [mulVec_mulVec]; rfl

lemma dSd_eq {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (i j : Fin 24) :
    (dBm * S * dcL24) i j = if i = fperm24 S j then 4 * fsign24 S j else 0 := by
  rw [dSd_apply, S_fr24 hS, mulVec_smul, dBm_fr24]
  simp only [Pi.smul_apply, smul_eq_mul]
  split_ifs <;> ring

lemma Sbm24_apply {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (i j : Fin 24) :
    Sbm24 S i j = if i = fperm24 S j then fsign24 S j else 0 := by
  unfold Sbm24
  rw [dSd_eq hS]
  split_ifs <;> omega

lemma dSd_four {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) :
    dBm * S * dcL24 = (4 : ℤ) • Sbm24 S := by
  ext i j
  rw [dSd_eq hS, Matrix.smul_apply, Sbm24_apply hS, smul_eq_mul]
  split_ifs <;> ring

lemma mul_dBm_cancel {A B : Matrix (Fin 24) (Fin 24) ℤ} (h : A * dBm = B * dBm) : A = B := by
  apply smul_four_cancel24
  have hA : A * dBm * dcL24 = (4 : ℤ) • A := by
    rw [Matrix.mul_assoc, dBm_mul_dcL24, Matrix.mul_smul, Matrix.mul_one]
  have hB : B * dBm * dcL24 = (4 : ℤ) • B := by
    rw [Matrix.mul_assoc, dBm_mul_dcL24, Matrix.mul_smul, Matrix.mul_one]
  rw [← hA, ← hB, h]

/-- `dBm S = Sbm24(S) dBm` for frame-monomial `S`. -/
lemma dBm_mul_S {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) :
    dBm * S = Sbm24 S * dBm := by
  apply smul_four_cancel24
  calc (4 : ℤ) • (dBm * S) = dBm * S * (dcL24 * dBm) := by
        rw [dcL24_mul_dBm, Matrix.mul_smul, Matrix.mul_one]
    _ = (dBm * S * dcL24) * dBm := by rw [Matrix.mul_assoc (dBm * S)]
    _ = (4 : ℤ) • (Sbm24 S * dBm) := by rw [dSd_four hS, Matrix.smul_mul]

lemma isFM24_one : IsFM24 1 := fun j => ⟨j, Or.inl (one_mulVec _)⟩

lemma Sbm24_one : Sbm24 1 = 1 := by
  apply mul_dBm_cancel
  rw [← dBm_mul_S isFM24_one, Matrix.mul_one, Matrix.one_mul]

lemma Sbm24_mul {S T : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hT : IsFM24 T)
    (hST : IsFM24 (S * T)) : Sbm24 (S * T) = Sbm24 S * Sbm24 T := by
  apply mul_dBm_cancel
  rw [← dBm_mul_S hST, Matrix.mul_assoc, ← dBm_mul_S hT, ← Matrix.mul_assoc, dBm_mul_S hS,
    Matrix.mul_assoc]

lemma dBm_mulVec_S {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (x : Fin 24 → ℤ) :
    dBm *ᵥ (S *ᵥ x) = Sbm24 S *ᵥ (dBm *ᵥ x) := by
  rw [mulVec_mulVec, dBm_mul_S hS, ← mulVec_mulVec]

lemma isD24_S {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : IsD24 (S *ᵥ x) := by
  rw [isD24_iff_dBm] at hx ⊢
  intro k
  rw [dBm_mulVec_S hS]
  simp only [mulVec, dotProduct]
  exact Finset.dvd_sum (fun j _ => Dvd.dvd.mul_left (hx j) _)

lemma std24_S {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : std24 (S *ᵥ x) = Sbm24 S *ᵥ std24 x := by
  apply smul_two_cancel24
  rw [two_std24 (isD24_S hS hx), dBm_mulVec_S hS, ← two_std24 hx, mulVec_smul]

/-! ### Involutions -/

lemma fperm24_invol {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    (j : Fin 24) : fperm24 S (fperm24 S j) = j ∧ fsign24 S (fperm24 S j) * fsign24 S j = 1 := by
  have h := congrArg (fun M => M *ᵥ fr24 j) hSS
  simp only [one_mulVec, ← mulVec_mulVec] at h
  rw [S_fr24 hS j, mulVec_smul, S_fr24 hS, smul_smul] at h
  rcases fsign24_cases S (fperm24 S j) with h1 | h1 <;>
  rcases fsign24_cases S j with h2 | h2 <;> rw [h1, h2] at h <;> norm_num at h
  · exact ⟨fr24_inj h, by rw [h1, h2]; norm_num⟩
  · exact absurd (by rw [← h]; try simp) (fr24_ne_neg j (fperm24 S (fperm24 S j)))
  · exact absurd (by rw [← h]; try simp) (fr24_ne_neg j (fperm24 S (fperm24 S j)))
  · exact ⟨fr24_inj h, by rw [h1, h2]; norm_num⟩

lemma fperm24_inj {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1) :
    Function.Injective (fperm24 S) := by
  intro i j h
  rw [← (fperm24_invol hS hSS i).1, ← (fperm24_invol hS hSS j).1, h]

/-! ### The twisted frame cocycle `Bt24 = Low − Sbmᵀ Low Sbm` -/

/-- The matrix of `cf(X,Y) - cf(SX,SY)` in standard coordinates. -/
def Bt24 (S : Matrix (Fin 24) (Fin 24) ℤ) : Matrix (Fin 24) (Fin 24) ℤ :=
  Low24 - (Sbm24 S)ᵀ * Low24 * Sbm24 S

lemma conjLow24_apply {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (i j : Fin 24) :
    ((Sbm24 S)ᵀ * Low24 * Sbm24 S) i j =
      fsign24 S i * fsign24 S j * Low24 (fperm24 S i) (fperm24 S j) := by
  simp only [Matrix.mul_apply, Matrix.transpose_apply, Sbm24_apply hS, ite_mul, zero_mul,
    mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  ring

lemma Low24_add_ne : ∀ i j : Fin 24, i ≠ j → Low24 i j + Low24 j i = 1 := by decide

lemma Low24_self : ∀ i : Fin 24, Low24 i i = 0 := by decide

lemma Bt24_symEven {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1) :
    SymEven (Bt24 S) := by
  constructor
  · intro i j
    simp only [Bt24, Matrix.sub_apply, conjLow24_apply hS]
    by_cases hij : i = j
    · subst hij; rw [Low24_self, Low24_self]; push_cast; ring_nf
    · have hp : fperm24 S i ≠ fperm24 S j := fun h => hij (fperm24_inj hS hSS h)
      have e1 := Low24_add_ne i j hij
      have e2 := Low24_add_ne _ _ hp
      have e : Low24 i j - fsign24 S i * fsign24 S j * Low24 (fperm24 S i) (fperm24 S j) +
          (Low24 j i - fsign24 S j * fsign24 S i * Low24 (fperm24 S j) (fperm24 S i)) =
          1 - fsign24 S i * fsign24 S j := by
        linear_combination e1 - fsign24 S i * fsign24 S j * e2
      rw [e]
      rcases fsign24_cases S i with h1 | h1 <;> rcases fsign24_cases S j with h2 | h2 <;>
        rw [h1, h2] <;> decide
  · intro i
    simp only [Bt24, Matrix.sub_apply, conjLow24_apply hS, Low24_self]
    try simp


/-! ### The modified phase on `D24` and its extension -/

lemma zmod2_two' : (2 : ZMod 2) = 0 := by decide

section
variable (L : LiftedAction d24G r)

/-- The phase in the frame cocycle convention (meaningful on `D24`). -/
def Pm24 (a : Fin r → ZMod 2) (x : Fin 24 → ℤ) : ZMod (2 ^ (r + 1)) :=
  phase L a x + emb r (g24 x + g24 (L.S a *ᵥ x))

/-- The base values of the extension. -/
def oo24 (a : Fin r → ZMod 2) (k : Fin 24) : ZMod (2 ^ (r + 1 + 1)) :=
  if k = 0 then (((Pm24 L a (fr24 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1)))
  else K11.dbl r (Pm24 L a (fun i => B24 i k)) -
    (((Pm24 L a (fr24 0)).val : ℕ) : ZMod (2 ^ (r + 1 + 1))) -
    emb (r + 1) (((Bt24 (L.S a) 0 k : ℤ)) : ZMod 2)

/-- The extended phase on the weight lattice `ℤ^24` (standard coordinates). -/
def Qm24 (a : Fin r → ZMod 2) (X : Fin 24 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  ∑ i, ((X i : ℤ) : ZMod (2 ^ (r + 1 + 1))) * oo24 L a i + emb (r + 1) (quadUp (Bt24 (L.S a)) X)

end

variable {L : LiftedAction d24G r}

lemma hL24 (L : LiftedAction d24G r) : ∀ a, IsFM24 (L.S a) := isFM24_of L

lemma bil_Dmat24 (S : Matrix (Fin 24) (Fin 24) ℤ) (x y : Fin 24 → ℤ) :
    x ⬝ᵥ (Dmat d24G S *ᵥ y) =
      x ⬝ᵥ (lowerC d24G *ᵥ y) - (S *ᵥ x) ⬝ᵥ (lowerC d24G *ᵥ (S *ᵥ y)) := by
  rw [R24.bil_conj]
  show x ⬝ᵥ ((lowerC d24G - Sᵀ * lowerC d24G * S) *ᵥ y) = _
  rw [sub_mulVec, dotProduct_sub]

lemma bil_Bt24 (S : Matrix (Fin 24) (Fin 24) ℤ) (X Y : Fin 24 → ℤ) :
    X ⬝ᵥ (Bt24 S *ᵥ Y) = X ⬝ᵥ (Low24 *ᵥ Y) - (Sbm24 S *ᵥ X) ⬝ᵥ (Low24 *ᵥ (Sbm24 S *ᵥ Y)) := by
  rw [R24.bil_conj, Bt24, sub_mulVec, dotProduct_sub]

lemma phase_add_d24 (L : LiftedAction d24G r) (a : Fin r → ZMod 2) (x y : Fin 24 → ℤ) :
    phase L a (x + y) = phase L a x + phase L a y +
      2 ^ r * (((x ⬝ᵥ (Dmat d24G (L.S a) *ᵥ y) : ℤ)) : ZMod (2 ^ (r + 1))) :=
  phase_add D24plus L a x y

lemma phase_cocycle_d24 (L : LiftedAction d24G r) (a b : Fin r → ZMod 2) (x : Fin 24 → ℤ) :
    phase L (a + b) x = phase L b x + phase L a (L.S b *ᵥ x) :=
  phase_cocycle D24plus L a b x

lemma Pm24_add (a : Fin r → ZMod 2) {x y : Fin 24 → ℤ}
    (hx : IsD24 x) (hy : IsD24 y) :
    Pm24 L a (x + y) = Pm24 L a x + Pm24 L a y +
      emb r (((std24 x ⬝ᵥ (Bt24 (L.S a) *ᵥ std24 y)) : ℤ) : ZMod 2) := by
  have hSx := isD24_S (hL24 L a) hx
  have hSy := isD24_S (hL24 L a) hy
  have key : emb r (((std24 x ⬝ᵥ (Bt24 (L.S a) *ᵥ std24 y)) : ℤ) : ZMod 2) =
      emb r (((x ⬝ᵥ (Dmat d24G (L.S a) *ᵥ y)) : ℤ) : ZMod 2) +
      emb r (((coord24 x ⬝ᵥ (Gm24 *ᵥ coord24 y)) : ℤ) : ZMod 2) +
      emb r (((coord24 (L.S a *ᵥ x) ⬝ᵥ (Gm24 *ᵥ coord24 (L.S a *ᵥ y))) : ℤ) : ZMod 2) := by
    rw [← emb_add, ← emb_add]
    congr 1
    have h1 := cocycle_compare24 hx hy
    have h2 := cocycle_compare24 hSx hSy
    rw [std24_S (hL24 L a) hx, std24_S (hL24 L a) hy] at h2
    rw [bil_Dmat24, bil_Bt24]
    push_cast at h1 h2 ⊢
    linear_combination (norm := skip) h1 - h2
    ring_nf
    simp only [zmod2_two', mul_zero, add_zero, sub_self, neg_zero]
  unfold Pm24
  rw [phase_add_d24 L, mulVec_add, g24_add hx hy, g24_add hSx hSy, ← emb_intCast]
  show _ = _ + _ + emb r (((std24 x ⬝ᵥ (Bt24 (L.S a) *ᵥ std24 y)) : ℤ) : ZMod 2)
  rw [key]
  simp only [emb_add]
  show _ + _ + emb r (((x ⬝ᵥ (Dmat d24G (L.S a) *ᵥ y)) : ℤ) : ZMod 2) + _ = _
  abel

lemma Qm24_add (a : Fin r → ZMod 2) (X Y : Fin 24 → ℤ) :
    Qm24 L a (X + Y) = Qm24 L a X + Qm24 L a Y +
      emb (r + 1) (((X ⬝ᵥ (Bt24 (L.S a) *ᵥ Y)) : ℤ) : ZMod 2) := by
  unfold Qm24
  rw [quadUp_add _ (Bt24_symEven (hL24 L a) (S_invol L a)), emb_add, emb_add]
  simp only [Pi.add_apply, Int.cast_add, add_mul, Finset.sum_add_distrib]
  abel

lemma Qm24_single (a : Fin r → ZMod 2) (k : Fin 24) : Qm24 L a (Pi.single k 1) = oo24 L a k := by
  unfold Qm24
  rw [quadUp_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma Qm24_zero_vec (a : Fin r → ZMod 2) : Qm24 L a 0 = 0 := by
  unfold Qm24; simp [quadUp_zero, emb_zero]

lemma Qm24_neg (a : Fin r → ZMod 2) (X : Fin 24 → ℤ) :
    Qm24 L a (-X) = -Qm24 L a X := by
  have h := Qm24_add (L := L) a X (-X)
  rw [add_neg_cancel, Qm24_zero_vec, mulVec_neg, dotProduct_neg, Int.cast_neg, zmod2_neg,
    symEven_self (Bt24_symEven (hL24 L a) (S_invol L a)), emb_zero, add_zero] at h
  linear_combination -h

lemma B24_col0 : B24 *ᵥ Pi.single 0 1 = fr24 0 := by decide +kernel

lemma M24_col0 : M24 *ᵥ Pi.single 0 1 = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma M24_col : ∀ k : Fin 24, k ≠ 0 → M24 *ᵥ Pi.single k 1 = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma B24_mulVec_15 (y : Fin 24 → ℤ) : (B24 *ᵥ y) 23 = 2 * y 23 := by
  simp [mulVec, dotProduct, B24, Fin.sum_univ_succ]

lemma isD24_B24 (y : Fin 24 → ℤ) : IsD24 (B24 *ᵥ y) := by
  unfold IsD24; rw [B24_mulVec_15]; exact dvd_mul_right _ _

lemma std24_B24 (y : Fin 24 → ℤ) : std24 (B24 *ᵥ y) = M24 *ᵥ y := by
  apply smul_two_cancel24
  rw [two_std24 (isD24_B24 y), mulVec_mulVec, dBm_B24, smul_mulVec]

lemma Bt24_diag_even (a : Fin r → ZMod 2) (k : Fin 24) :
    (((Bt24 (L.S a) k k : ℤ)) : ZMod 2) = 0 :=
  (Bt24_symEven (hL24 L a) (S_invol L a)).2 k

lemma single_bil24 (E : Matrix (Fin 24) (Fin 24) ℤ) (i j : Fin 24) :
    (Pi.single i 1 : Fin 24 → ℤ) ⬝ᵥ (E *ᵥ Pi.single j 1) = E i j := by
  simp [dotProduct, mulVec, Pi.single_apply]

/-- **The extension property**: on `D24`, `Qm24 a (std24 x) = 2 Pm24 a x`. -/
theorem Qm24_std24 (a : Fin r → ZMod 2) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : Qm24 L a (std24 x) = K11.dbl r (Pm24 L a x) := by
  have key : (fun y => Qm24 L a (M24 *ᵥ y)) = (fun y => K11.dbl r (Pm24 L a (B24 *ᵥ y))) := by
    apply eq_of_same_polar
    · intro y y'
      rw [mulVec_add, mulVec_add, Qm24_add, Pm24_add a (isD24_B24 y) (isD24_B24 y'), map_add,
        map_add, K11.dbl_emb, std24_B24, std24_B24]
      abel
    · intro k
      by_cases hk : k = 0
      · subst hk
        rw [M24_col0, B24_col0, Qm24_add, Qm24_single, single_bil24, Bt24_diag_even, emb_zero,
          add_zero, dbl_eq_two_val, oo24, if_pos rfl]
        ring
      · rw [M24_col k hk, Qm24_add, Qm24_single, Qm24_single, single_bil24, mulVec_single_one_eq,
          oo24, oo24, if_pos rfl, if_neg hk]
        ring
  have := congrFun key (coord24 x)
  try simp only at this
  rwa [M24_coord24 hx, B24_coord24 hx] at this

/-! ### The projective cocycle -/

section
variable (L)

/-- The defect of `Qm24` from being a cocycle. -/
def Dfun24 (a b : Fin r → ZMod 2) (X : Fin 24 → ℤ) : ZMod (2 ^ (r + 1 + 1)) :=
  Qm24 L (a + b) X - Qm24 L b X - Qm24 L a (Sbm24 (L.S b) *ᵥ X)

end

lemma Bt24_mul (A B : Matrix (Fin 24) (Fin 24) ℤ) :
    Low24 - (A * B)ᵀ * Low24 * (A * B) =
      (Low24 - Bᵀ * Low24 * B) + Bᵀ * (Low24 - Aᵀ * Low24 * A) * B := by
  simp only [Matrix.transpose_mul, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_assoc]
  abel

lemma Sbm24_add (a b : Fin r → ZMod 2) :
    Sbm24 (L.S (a + b)) = Sbm24 (L.S a) * Sbm24 (L.S b) := by
  have h := Sbm24_mul (hL24 L a) (hL24 L b) (by rw [← L.S_add]; exact hL24 L (a + b))
  rw [← L.S_add] at h
  exact h

lemma Dfun24_add (a b : Fin r → ZMod 2) (X Y : Fin 24 → ℤ) :
    Dfun24 L a b (X + Y) = Dfun24 L a b X + Dfun24 L a b Y := by
  unfold Dfun24
  rw [mulVec_add, Qm24_add, Qm24_add, Qm24_add]
  have hint : X ⬝ᵥ (Bt24 (L.S (a + b)) *ᵥ Y) =
      X ⬝ᵥ (Bt24 (L.S b) *ᵥ Y) +
        (Sbm24 (L.S b) *ᵥ X) ⬝ᵥ (Bt24 (L.S a) *ᵥ (Sbm24 (L.S b) *ᵥ Y)) := by
    rw [R24.bil_conj, ← dotProduct_add, ← add_mulVec]
    congr 2
    unfold Bt24
    rw [Sbm24_add, Bt24_mul]
  rw [hint, Int.cast_add, emb_add]
  abel

lemma Pm24_cocycle (a b : Fin r → ZMod 2) (x : Fin 24 → ℤ) :
    Pm24 L (a + b) x = Pm24 L b x + Pm24 L a (L.S b *ᵥ x) := by
  unfold Pm24
  rw [phase_cocycle_d24 L a b x]
  show phase L b x + phase L a (L.S b *ᵥ x) + emb r (g24 x + g24 (L.S (a + b) *ᵥ x)) = _
  rw [L.S_add, ← mulVec_mulVec]
  simp only [emb_add]
  have := emb_self_add (r := r) (g24 (L.S b *ᵥ x))
  linear_combination -this

lemma Dfun24_D24 (a b : Fin r → ZMod 2) {x : Fin 24 → ℤ}
    (hx : IsD24 x) : Dfun24 L a b (std24 x) = 0 := by
  unfold Dfun24
  rw [← std24_S (hL24 L b) hx, Qm24_std24 _ hx, Qm24_std24 _ hx,
    Qm24_std24 _ (isD24_S (hL24 L b) hx), Pm24_cocycle, map_add]
  ring

lemma std24_fr0 : std24 (fr24 0) = Pi.single 0 1 + Pi.single 0 1 := by decide +kernel

lemma std24_B24col : ∀ k : Fin 24, k ≠ 0 →
    std24 (fun i => B24 i k) = Pi.single 0 1 + Pi.single k 1 := by
  decide +kernel

lemma isD24_fr (k : Fin 24) : IsD24 (fr24 k) := by
  revert k; unfold IsD24; decide

lemma isD24_B24col (k : Fin 24) : IsD24 (fun i => B24 i k) := by
  have := isD24_B24 (Pi.single k 1)
  rwa [mulVec_single_one_eq] at this

section
variable (L)

/-- The projectivity defect `Δ(a,b) ∈ F₂`. -/
noncomputable def Delta24 (a b : Fin r → ZMod 2) : ZMod 2 :=
  if Dfun24 L a b (Pi.single 0 1) = 0 then 0 else 1

end

lemma Dfun24_e0 (a b : Fin r → ZMod 2) :
    Dfun24 L a b (Pi.single 0 1) = emb (r + 1) (Delta24 L a b) := by
  have h2 : 2 * Dfun24 L a b (Pi.single 0 1) = 0 := by
    rw [two_mul, ← Dfun24_add, ← std24_fr0, Dfun24_D24 a b (isD24_fr 0)]
  unfold Delta24
  split_ifs with h
  · rw [h, emb_zero]
  · rcases two_torsion_cases' _ h2 with h' | h'
    · exact absurd h' h
    · exact h'

lemma Dfun24_single (a b : Fin r → ZMod 2) (k : Fin 24) :
    Dfun24 L a b (Pi.single k 1) = emb (r + 1) (Delta24 L a b) := by
  by_cases hk : k = 0
  · subst hk; exact Dfun24_e0 a b
  · have h := Dfun24_D24 (L := L) a b (isD24_B24col k)
    rw [std24_B24col k hk, Dfun24_add, Dfun24_e0] at h
    have : Dfun24 L a b (Pi.single k 1) = -emb (r + 1) (Delta24 L a b) := by
      linear_combination h
    rw [this, neg_of_two_torsion (two_emb _)]

lemma Dfun24_neg (a b : Fin r → ZMod 2) (X : Fin 24 → ℤ) :
    Dfun24 L a b (-X) = -Dfun24 L a b X := by
  have h := Dfun24_add (L := L) a b X (-X)
  have h0 : Dfun24 L a b 0 = 0 := by
    have := Dfun24_add (L := L) a b 0 0
    rw [add_zero] at this
    linear_combination -this
  rw [add_neg_cancel, h0] at h
  linear_combination -h

/-- A frame vector in standard coordinates: `±e_k`. -/
def IsFrameStd24 (X : Fin 24 → ℤ) : Prop := ∃ k, X = Pi.single k 1 ∨ X = -Pi.single k 1

lemma Dfun24_frame (a b : Fin r → ZMod 2) {X : Fin 24 → ℤ}
    (hX : IsFrameStd24 X) : Dfun24 L a b X = emb (r + 1) (Delta24 L a b) := by
  obtain ⟨k, rfl | rfl⟩ := hX
  · exact Dfun24_single a b k
  · rw [Dfun24_neg, Dfun24_single, neg_of_two_torsion (two_emb _)]

/-- **Projective cocycle law** on the frame. -/
theorem Qm24_cocycle (a b : Fin r → ZMod 2) {X : Fin 24 → ℤ}
    (hX : IsFrameStd24 X) :
    Qm24 L (a + b) X = Qm24 L b X + Qm24 L a (Sbm24 (L.S b) *ᵥ X) +
      emb (r + 1) (Delta24 L a b) := by
  have h := Dfun24_frame (L := L) a b hX
  unfold Dfun24 at h
  linear_combination h

/-! ### The identity element -/

lemma Pm24_zero (x : Fin 24 → ℤ) : Pm24 L 0 x = 0 := by
  unfold Pm24
  rw [phase_zero_elem, L.S_zero, one_mulVec, CharTwo.add_self_eq_zero, emb_zero, add_zero]

lemma Bt24_one : Bt24 1 = 0 := by
  unfold Bt24; rw [Sbm24_one]; simp

lemma oo24_zero (k : Fin 24) : oo24 L 0 k = 0 := by
  unfold oo24
  simp only [Pm24_zero, ZMod.val_zero, Nat.cast_zero, map_zero, L.S_zero, Bt24_one,
    Matrix.zero_apply, Int.cast_zero, emb_zero, sub_zero]
  split_ifs <;> rfl

lemma Qm24_zero (X : Fin 24 → ℤ) : Qm24 L 0 X = 0 := by
  unfold Qm24
  simp only [oo24_zero, mul_zero, Finset.sum_const_zero, zero_add, L.S_zero, Bt24_one]
  unfold quadUp
  simp [emb_zero]


/-! ### Values at frame vectors and fixed vectors -/

lemma Sbm24_single {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (k : Fin 24) :
    Sbm24 S *ᵥ Pi.single k 1 = fsign24 S k • Pi.single (fperm24 S k) 1 := by
  funext i
  rw [mulVec_single_one_eq]
  show Sbm24 S i k = _
  rw [Sbm24_apply hS]
  by_cases h : i = fperm24 S k
  · subst h; simp
  · simp [h]

lemma fsign24_ne_zero (S : Matrix (Fin 24) (Fin 24) ℤ) (k : Fin 24) : fsign24 S k ≠ 0 := by
  rcases fsign24_cases S k with h | h <;> rw [h] <;> norm_num

lemma Qm24_smul_single (a : Fin r → ZMod 2) (k : Fin 24) (t : ℤ) :
    Qm24 L a (t • Pi.single k 1) = (t : ZMod (2 ^ (r + 1 + 1))) * oo24 L a k := by
  unfold Qm24
  rw [quadUp_smul_single, emb_zero, add_zero]
  simp [Pi.single_apply]

lemma isFrameStd24_smul (k : Fin 24) {t : ℤ} (ht : t = 1 ∨ t = -1) :
    IsFrameStd24 (t • Pi.single k 1) := by
  rcases ht with rfl | rfl
  · exact ⟨k, Or.inl (one_smul _ _)⟩
  · exact ⟨k, Or.inr (neg_one_smul _ _)⟩

/-- `Ω_a(X) + Ω_a(S_a X) = 2^(r+1) q(a)`: the square of the spinor lift is `(-1)^{q(a)}`. -/
lemma Qm24_R1 (a : Fin r → ZMod 2) {X : Fin 24 → ℤ} (hX : IsFrameStd24 X) :
    Qm24 L a X + Qm24 L a (Sbm24 (L.S a) *ᵥ X) = emb (r + 1) (Delta24 L a a) := by
  have h := Qm24_cocycle (L := L) a a hX
  rw [add_self_fun, Qm24_zero] at h
  rw [← neg_of_two_torsion (two_emb (Delta24 L a a))]
  linear_combination -h

lemma smul_single_bil24 (E : Matrix (Fin 24) (Fin 24) ℤ) (i j : Fin 24) (t u : ℤ) :
    (t • Pi.single i 1 : Fin 24 → ℤ) ⬝ᵥ (E *ᵥ (u • Pi.single j 1)) = t * u * E i j := by
  rw [mulVec_smul, smul_dotProduct, dotProduct_smul, single_bil24, smul_eq_mul, smul_eq_mul]
  ring

lemma Bt24_apply {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (i j : Fin 24) :
    Bt24 S i j = Low24 i j - fsign24 S i * fsign24 S j * Low24 (fperm24 S i) (fperm24 S j) := by
  rw [Bt24, Matrix.sub_apply, conjLow24_apply hS]

lemma Low24_sub_odd : ∀ i j : Fin 24, i ≠ j → (((Low24 i j - Low24 j i : ℤ)) : ZMod 2) = 1 := by
  decide

lemma fsign24_pair {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    {i j : Fin 24} (hpi : fperm24 S i = j) : fsign24 S j = fsign24 S i := by
  have h := (fperm24_invol hS hSS i).2
  rw [hpi] at h
  calc fsign24 S j = fsign24 S j * (fsign24 S i * fsign24 S i) := by rw [fsign24_sq]; ring
    _ = (fsign24 S j * fsign24 S i) * fsign24 S i := by ring
    _ = fsign24 S i := by rw [h]; ring

/-- For a fixed positive frame vector `e_k`, `2 Ω_a(e_k) = 2^(r+1) q(a)`. -/
lemma oo24_two (a : Fin r → ZMod 2) {k : Fin 24} (hk : fperm24 (L.S a) k = k)
    (fk : fsign24 (L.S a) k = 1) : 2 * oo24 L a k = emb (r + 1) (Delta24 L a a) := by
  have h := Qm24_R1 (L := L) a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
  rw [Sbm24_single (hL24 L a), hk, fk, one_smul, Qm24_single] at h
  rw [two_mul]; exact h

/-- If `q(a) = 1` there are no fixed negative frame vectors. -/
lemma no_neg_fixed24 (a : Fin r → ZMod 2) (hq : Delta24 L a a = 1) {k : Fin 24}
    (hk : fperm24 (L.S a) k = k) : fsign24 (L.S a) k = 1 := by
  rcases fsign24_cases (L.S a) k with h | h
  · exact h
  · exfalso
    have h1 := Qm24_R1 (L := L) a (X := Pi.single k 1) ⟨k, Or.inl rfl⟩
    rw [Sbm24_single (hL24 L a), hk, h, neg_one_smul, Qm24_neg, add_neg_cancel, hq] at h1
    exact emb_one_ne h1.symm

/-- For a `2`-cycle `i ↔ j` of the signed permutation: `Ω_a(e_i + s e_j) = 2^(r+1)(q(a) + 1)`
(`s` the sign of `i`); this is the fixed root `e_i + s e_j`. -/
lemma pair_val24 (a : Fin r → ZMod 2) {i j : Fin 24} (hij : i ≠ j)
    (hpi : fperm24 (L.S a) i = j) :
    Qm24 L a (Pi.single i 1 + fsign24 (L.S a) i • Pi.single j 1) =
      emb (r + 1) (Delta24 L a a + 1) := by
  have hS := hL24 L a
  have hSS := S_invol L a
  have hpj : fperm24 (L.S a) j = i := by rw [← hpi]; exact (fperm24_invol hS hSS i).1
  have hf := fsign24_pair hS hSS hpi
  have hX : IsFrameStd24 ((1 : ℤ) • Pi.single i 1) := isFrameStd24_smul i (Or.inl rfl)
  have hSX : Sbm24 (L.S a) *ᵥ ((1 : ℤ) • Pi.single i 1) =
      fsign24 (L.S a) i • Pi.single j 1 := by
    rw [one_smul, Sbm24_single hS, hpi]
  have hrv : Pi.single i 1 + fsign24 (L.S a) i • Pi.single j 1 =
      (1 : ℤ) • Pi.single i 1 + Sbm24 (L.S a) *ᵥ ((1 : ℤ) • Pi.single i 1) := by
    rw [hSX, one_smul]
  rw [hrv, Qm24_add, Qm24_R1 a hX, hSX, smul_single_bil24, Bt24_apply hS, hpi, hpj, hf,
    fsign24_sq, one_mul, emb_add]
  congr 2
  have hs' : fsign24 (L.S a) i = 1 ∨ fsign24 (L.S a) i = -1 := fsign24_cases _ _
  push_cast
  rw [pm_cast_two hs']
  have := Low24_sub_odd i j hij
  push_cast at this
  linear_combination this

lemma trace_Sbm24 {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) :
    S.trace = (Sbm24 S).trace := by
  have h1 : (dcL24 * (dBm * S)).trace = (dBm * S * dcL24).trace := Matrix.trace_mul_comm _ _
  rw [← Matrix.mul_assoc, dcL24_mul_dBm, dSd_four hS, Matrix.smul_mul, Matrix.one_mul,
    Matrix.trace_smul, Matrix.trace_smul, smul_eq_mul, smul_eq_mul] at h1
  omega

lemma trace_Sbm24_eq {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) :
    (Sbm24 S).trace = ∑ k, if fperm24 S k = k then fsign24 S k else 0 := by
  unfold Matrix.trace
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [Matrix.diag_apply, Sbm24_apply hS]
  by_cases h : fperm24 S k = k
  · rw [if_pos h.symm, if_pos h]
  · rw [if_neg (Ne.symm h), if_neg h]

/-! ### The vector representation `V = ℂ^48` -/

section
variable (L)

/-- `S_a e_k = e_k`. -/
def FixPos24 (a : Fin r → ZMod 2) (k : Fin 24) : Prop :=
  fperm24 (L.S a) k = k ∧ fsign24 (L.S a) k = 1

open Classical in
/-- The trace of the spinor lift on `V = ℂ^48` (meaningful when `Δ(a,a) = 0`). -/
noncomputable def chiV24 (a : Fin r → ZMod 2) : ℤ :=
  ∑ k, if FixPos24 L a k then 2 * sgnZ (oo24 L a k) else 0

end

/-- The frame vector `±e_k` with index `(k, b)` (`b = true` for the minus sign). -/
def fvec24 (p : Fin 24 × Bool) : Fin 24 → ℤ := bsgn p.2 • Pi.single p.1 1

lemma fvec24_inj' : ∀ p p' : Fin 24 × Bool, fvec24 p = fvec24 p' → p = p' := by
  decide +kernel

lemma fvec24_inj {p p' : Fin 24 × Bool} (h : fvec24 p = fvec24 p') : p = p' :=
  fvec24_inj' p p' h

/-- The negated index. -/
def negI24 (p : Fin 24 × Bool) : Fin 24 × Bool := (p.1, !p.2)

lemma fvec24_negI (p : Fin 24 × Bool) : fvec24 (negI24 p) = -fvec24 p := by
  unfold fvec24 negI24
  cases p.2 <;> simp [bsgn]

lemma negI24_negI24 (p : Fin 24 × Bool) : negI24 (negI24 p) = p := by
  unfold negI24; simp

lemma isFrameStd24_fvec (p : Fin 24 × Bool) : IsFrameStd24 (fvec24 p) := by
  unfold fvec24
  cases p.2
  · exact ⟨p.1, Or.inl (by simp [bsgn])⟩
  · exact ⟨p.1, Or.inr (by simp [bsgn])⟩

/-- The action of a signed permutation on indices. -/
noncomputable def sig24 (S : Matrix (Fin 24) (Fin 24) ℤ) (p : Fin 24 × Bool) : Fin 24 × Bool :=
  (fperm24 S p.1, xor p.2 (decide (fsign24 S p.1 = -1)))

lemma fsign24_eq_bsgn (S : Matrix (Fin 24) (Fin 24) ℤ) (k : Fin 24) :
    fsign24 S k = bsgn (decide (fsign24 S k = -1)) := by
  rcases fsign24_cases S k with h | h <;> simp [h, bsgn]

lemma Sb_fvec24 {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (p : Fin 24 × Bool) :
    Sbm24 S *ᵥ fvec24 p = fvec24 (sig24 S p) := by
  unfold fvec24 sig24
  rw [mulVec_smul, Sbm24_single hS, smul_smul, bsgn_xor, ← fsign24_eq_bsgn]

lemma sig24_negI (S : Matrix (Fin 24) (Fin 24) ℤ) (p : Fin 24 × Bool) :
    sig24 S (negI24 p) = negI24 (sig24 S p) := by
  unfold sig24 negI24; simp

lemma sig24_inj {S : Matrix (Fin 24) (Fin 24) ℤ} (hS : IsFM24 S) (hSS : S * S = 1)
    {p p' : Fin 24 × Bool} (h : sig24 S p = sig24 S p') : p = p' := by
  apply fvec24_inj
  have hSb : Sbm24 S * Sbm24 S = 1 := by
    rw [← Sbm24_mul hS hS (by rw [hSS]; exact isFM24_one), hSS, Sbm24_one]
  calc fvec24 p = (Sbm24 S * Sbm24 S) *ᵥ fvec24 p := by rw [hSb, one_mulVec]
    _ = Sbm24 S *ᵥ fvec24 (sig24 S p) := by rw [← mulVec_mulVec, Sb_fvec24 hS]
    _ = fvec24 p' := by rw [h, ← Sb_fvec24 hS, mulVec_mulVec, hSb, one_mulVec]

lemma sig24_fixed_iff (S : Matrix (Fin 24) (Fin 24) ℤ) (k : Fin 24) (b : Bool) :
    sig24 S (k, b) = (k, b) ↔ (fperm24 S k = k ∧ fsign24 S k = 1) := by
  unfold sig24
  rcases fsign24_cases S k with h | h <;> simp [h]

section
variable (L)

/-- The projective vector representation on `ℂ^48`. -/
noncomputable def rhoV24 (a : Fin r → ZMod 2) : Matrix (Fin 24 × Bool) (Fin 24 × Bool) ℂ :=
  fun p' p => if p' = sig24 (L.S a) p then psi r (Qm24 L a (fvec24 p)) else 0

end

/-- The pairing of `e_X` with `e_{-X}`. -/
def G48 : Matrix (Fin 24 × Bool) (Fin 24 × Bool) ℂ := fun p' p => if p' = negI24 p then 1 else 0

lemma rhoV24_mul_apply (a b : Fin r → ZMod 2) (p'' p : Fin 24 × Bool) :
    (rhoV24 L a * rhoV24 L b) p'' p = if p'' = sig24 (L.S a) (sig24 (L.S b) p) then
      psi r (Qm24 L a (fvec24 (sig24 (L.S b) p))) * psi r (Qm24 L b (fvec24 p)) else 0 := by
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig24 (L.S b) p)]
  · unfold rhoV24
    simp only [if_true]
    split_ifs <;> simp
  · intro p' _ hp'
    unfold rhoV24
    rw [if_neg hp', mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV24_projRep : IsProjRep (rhoV24 L) (Delta24 L) where
  zero := by
    ext p' p
    unfold rhoV24
    have hs : sig24 (L.S 0) p = p := by
      apply fvec24_inj
      rw [← Sb_fvec24 (hL24 L 0), L.S_zero, Sbm24_one, one_mulVec]
    rw [hs, Qm24_zero, AddChar.map_zero_eq_one, Matrix.one_apply]
  mul := by
    intro a b
    ext p'' p
    rw [rhoV24_mul_apply, Matrix.smul_apply]
    have hsig : sig24 (L.S (a + b)) p = sig24 (L.S a) (sig24 (L.S b) p) := by
      apply fvec24_inj
      rw [← Sb_fvec24 (hL24 L _), Sbm24_add, ← mulVec_mulVec, Sb_fvec24 (hL24 L b),
        Sb_fvec24 (hL24 L a)]
    unfold rhoV24
    rw [hsig]
    split_ifs
    · rw [Qm24_cocycle a b (isFrameStd24_fvec p), AddChar.map_add_eq_mul,
        AddChar.map_add_eq_mul, psi_emb, Sb_fvec24 (hL24 L b), smul_eq_mul]
      have := sgnC_mul_self (Delta24 L a b)
      linear_combination -(psi r (Qm24 L a (fvec24 (sig24 (L.S b) p))) *
        psi r (Qm24 L b (fvec24 p))) * this
    · simp

lemma G48_transpose : (G48 : Matrix (Fin 24 × Bool) (Fin 24 × Bool) ℂ)ᵀ = G48 := by
  ext p' p
  unfold G48
  simp only [Matrix.transpose, Matrix.of_apply]
  congr 1
  apply propext
  constructor
  · intro h; rw [h, negI24_negI24]
  · intro h; rw [h, negI24_negI24]

lemma G48_sq : (G48 : Matrix (Fin 24 × Bool) (Fin 24 × Bool) ℂ) * G48 = 1 := by
  ext p' p
  rw [Matrix.mul_apply, Finset.sum_eq_single (negI24 p)]
  · unfold G48
    rw [if_pos rfl, mul_one, Matrix.one_apply, negI24_negI24]
  · intro x _ hx
    unfold G48
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem rhoV24_iso (a : Fin r → ZMod 2) :
    (rhoV24 L a)ᵀ * G48 * rhoV24 L a = G48 := by
  have hS := hL24 L a
  have hSS := S_invol L a
  ext p p'
  rw [Matrix.mul_apply, Finset.sum_eq_single (sig24 (L.S a) p')]
  · rw [Matrix.mul_apply, Finset.sum_eq_single (sig24 (L.S a) p)]
    · unfold rhoV24 G48
      simp only [Matrix.transpose, Matrix.of_apply, if_true]
      by_cases h : p = negI24 p'
      · rw [if_pos (by rw [h, sig24_negI]), if_pos h, mul_one, h, fvec24_negI, Qm24_neg,
          ← AddChar.map_add_eq_mul, neg_add_cancel, AddChar.map_zero_eq_one]
      · rw [if_neg, if_neg h]
        · simp
        · intro h'
          apply h
          apply sig24_inj hS hSS
          rw [h', sig24_negI]
    · intro x _ hx
      unfold rhoV24
      simp only [Matrix.transpose, Matrix.of_apply]
      rw [if_neg hx, zero_mul]
    · intro h; exact absurd (Finset.mem_univ _) h
  · intro x _ hx
    unfold rhoV24
    rw [if_neg hx, mul_zero]
  · intro h; exact absurd (Finset.mem_univ _) h

theorem trace_rhoV24 (a : Fin r → ZMod 2) (hq : Delta24 L a a = 0) :
    (rhoV24 L a).trace = (chiV24 L a : ℂ) := by
  classical
  unfold Matrix.trace chiV24
  rw [Fintype.sum_prod_type (f := fun p => (rhoV24 L a).diag p)]
  push_cast
  refine Finset.sum_congr rfl (fun k _ => ?_)
  simp only [Matrix.diag_apply, Fintype.sum_bool]
  unfold rhoV24
  by_cases hk : FixPos24 L a k
  · rw [if_pos ((sig24_fixed_iff _ k true).2 hk).symm,
      if_pos ((sig24_fixed_iff _ k false).2 hk).symm, if_pos hk]
    have h2 : 2 * oo24 L a k = 0 := by
      rw [oo24_two a hk.1 hk.2, hq, emb_zero]
    have hf : fvec24 (k, false) = Pi.single k 1 := by simp [fvec24, bsgn]
    have ht : fvec24 (k, true) = -Pi.single k 1 := by simp [fvec24, bsgn]
    rw [hf, ht, Qm24_neg, Qm24_single, neg_of_two_torsion h2, psi_two_torsion h2]
    push_cast; ring
  · rw [if_neg (fun h => hk ((sig24_fixed_iff _ k true).1 h.symm)),
      if_neg (fun h => hk ((sig24_fixed_iff _ k false).1 h.symm)), if_neg hk]
    simp

lemma card_idx48 : Fintype.card (Fin 24 × Bool) = 48 := by simp

end R35
end B905.LatticeL
