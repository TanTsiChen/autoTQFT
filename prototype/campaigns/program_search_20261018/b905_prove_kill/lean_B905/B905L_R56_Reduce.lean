import B905L_R11_Quarter
import B905L_R56_Cubic

/-!
# Round 56 (part 2): what Conjecture S does and does not give for Statement L

`B905L_R56_Cubic.lean` proves Conjecture S (`conjS`, `conjS_double`) for *all* `F₂`-valued
anomaly functions.  This file connects that to the lattice setting.

* **The anomaly is `F₂`-valued.**  `anomalyF F a ∈ F₂` is `0` iff `a` has type zero.
  `anomaly_quarter`: the type-zero quantity `Q(a) = c − d_a + 2 bᵀH⁻¹b` is `4 k` with
  `k ∈ ℤ` and `anomalyF F a = k mod 2`.  So the anomaly `16 ρ_a mod 8` lies in `4ℤ/8ℤ ≅ F₂`, and
  the doubling trick of `fibre_product` (`ω(z) + ω(z) = 0`) applies to it.
* **The reduction.**  `CubicAnomalyData c r` bundles what the gluing argument needs for a
  type-zero action of rank `r` on an even unimodular lattice of rank `c = f + m`:
  - the anomaly module `X_F` of the fixed lattice (toral: a quadratic anomaly `q` with
    nondegenerate polar form, `dim X_F = f + δ`, where `2^δ = |D|` is the glue);
  - the anomaly module `X_M` of the moved lattice with an arbitrary (cubic) anomaly `ω_M`;
  - the **moved-piece bound** `L_rel^cub(M) : 4 ι(ω_M ⊕ ω_M) ≤ 5 m + 4 δ`;
  - the glued twisted sectors `S ⊆ X_F × X_M`, type zero (`ω` vanishes on `S`), `dim S ≥ r + δ`.

  `fixedRank_of_cubicAnomalyData` gives `8 r ≤ 4 f + 5 m` and `lattice_core_L_of_cubicAnomalyData`
  gives `8 r ≤ 5 c`, i.e. Statement L, using Conjecture S (via `fixed_moved_Lrel_cubic`).
  `LHoldsAt_of_cubicAnomalyData` packages this as `LHoldsAt c`.

**Caveat (this is the honest content of the reduction).**  The existence of `CubicAnomalyData`
for a given `(Γ, L, F)` is *not* proved here: it needs (a) the construction of the twisted-sector
modules from `(S, t)` and (b) the moved-piece bound `L_rel^cub(M)`.  Since S is now a theorem, (b)
is the whole remaining difficulty.  For `f = 0` (no fixed vectors, `δ = 0`), (b) says
`ι(ω ⊕ ω) ≤ 5c/4`, i.e. Statement L on `Λ ⊥ Λ` for the actions inside `A × A`; so (b) is as strong
as L itself.
-/

open Matrix Module

namespace B905.LatticeL
namespace R56C

variable {c r : ℕ}

/-! ## The anomaly as an `F₂`-valued function -/

open Classical in
/-- The anomaly of `a`: `0` if `a` has type zero, `1` otherwise. -/
noncomputable def anomalyF {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : ZMod 2 :=
  if TypeZero F a then 0 else 1

theorem anomalyF_eq_zero_iff {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : anomalyF F a = 0 ↔ TypeZero F a := by
  unfold anomalyF
  split_ifs with h
  · exact ⟨fun _ => h, fun _ => rfl⟩
  · exact ⟨fun h1 => absurd h1 one_ne_zero, fun h1 => absurd h1 h⟩

/-- **The anomaly is the type-zero quantity divided by `4`, mod `2`.**  For `4 ∣ c` the quantity
`Q(a) = c − d_a + 2 bᵀH⁻¹b` equals `4 k` with `k ∈ ℤ`, and `anomalyF F a = k mod 2`.  Hence the
per-element anomaly takes values in `4ℤ/8ℤ ≅ F₂`. -/
theorem anomaly_quarter (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (h4 : 4 ∣ c) (a : Fin r → ZMod 2) :
    ∃ k : ℤ, ((c : ℚ) - (F.d a : ℚ)) + 2 * shiftNorm Γ.G (F.U a) (F.b a) = 4 * k ∧
      anomalyF F a = (k : ZMod 2) := by
  obtain ⟨k, hk⟩ := R11.typeZero_quantity_mod_four Γ L F h4 a
  refine ⟨k, hk, ?_⟩
  rcases Int.even_or_odd k with ⟨j, hj⟩ | ⟨j, hj⟩
  · have hT : TypeZero F a := ⟨j, by rw [hk, hj]; push_cast; ring⟩
    rw [(anomalyF_eq_zero_iff F a).2 hT, hj]
    push_cast
    exact (zmod2_add_self _).symm
  · have hT : ¬ TypeZero F a := by
      rintro ⟨k', hk'⟩
      have h1 : (4 * k : ℚ) = 8 * k' := by rw [← hk, hk']
      have h2 : 4 * k = 8 * k' := by exact_mod_cast h1
      omega
    unfold anomalyF
    rw [if_neg hT, hj]
    push_cast
    rw [show (2 : ZMod 2) = 0 from rfl, zero_mul, zero_add]

/-! ## The reduction of L to the moved-piece bound -/

/-- The data of the fixed/moved gluing argument for a type-zero action of rank `r` on an even
unimodular lattice of rank `c` (see the module docstring).  Its existence for a given action is
**not** proved; the field `movedLrel` is the open moved-piece bound. -/
structure CubicAnomalyData (c r : ℕ) where
  /-- rank of the fixed lattice -/
  f : ℕ
  /-- rank of the moved lattice -/
  m : ℕ
  /-- `log₂` of the order of the glue (= discriminant group of the fixed lattice) -/
  δ : ℕ
  hfm : f + m = c
  /-- anomaly module of the fixed lattice -/
  XF : Type
  [instXF : AddCommGroup XF]
  [modXF : Module (ZMod 2) XF]
  [fdXF : FiniteDimensional (ZMod 2) XF]
  /-- anomaly module of the moved lattice -/
  XM : Type
  [instXM : AddCommGroup XM]
  [modXM : Module (ZMod 2) XM]
  [fdXM : FiniteDimensional (ZMod 2) XM]
  /-- the toral (quadratic) anomaly of the fixed lattice and its polar form -/
  q : XF → ZMod 2
  B : LinearMap.BilinForm (ZMod 2) XF
  hq : IsQuadWith q B
  hnd : B.orthogonal ⊤ = ⊥
  hdimF : finrank (ZMod 2) XF = f + δ
  /-- the (cubic) anomaly of the moved lattice -/
  ωM : XM → ZMod 2
  /-- the moved-piece bound `L_rel^cub(M)` (open) -/
  movedLrel : 4 * isoIndex (osum ωM ωM) ≤ 5 * m + 4 * δ
  /-- the glued twisted sectors -/
  S : Submodule (ZMod 2) (XF × XM)
  hS : IsIso (osum q ωM) S
  hSr : r + δ ≤ finrank (ZMod 2) S

attribute [instance] CubicAnomalyData.instXF CubicAnomalyData.modXF CubicAnomalyData.fdXF
  CubicAnomalyData.instXM CubicAnomalyData.modXM CubicAnomalyData.fdXM

/-- Conjecture S (in the form `fixed_moved_Lrel_cubic`) turns the data into Round 54's
fixed-rank inequality `8 r ≤ 4 f + 5 m`. -/
theorem fixedRank_of_cubicAnomalyData (D : CubicAnomalyData c r) : 8 * r ≤ 4 * D.f + 5 * D.m :=
  fixed_moved_Lrel_cubic D.q D.B D.hq D.hnd D.ωM D.f D.m D.δ r D.hdimF D.movedLrel D.S D.hS D.hSr

/-- **S + gluing ⇒ L.**  If the cubic-anomaly data (including the moved-piece bound) exists for
rank `c` and group rank `r`, then `8 r ≤ 5 c`. -/
theorem lattice_core_L_of_cubicAnomalyData (D : CubicAnomalyData c r) : 8 * r ≤ 5 * c := by
  have h := fixedRank_of_cubicAnomalyData D
  have := D.hfm
  omega

/-- `LHoldsAt c` follows once every type-zero lifted action of rank `c` admits the data. -/
theorem LHoldsAt_of_cubicAnomalyData (c : ℕ)
    (hD : ∀ r, ∀ (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      (∀ a, a ≠ 0 → TypeZero F a) → Nonempty (CubicAnomalyData c r)) : LHoldsAt c := by
  intro r _ _ _ Γ L F hT
  obtain ⟨D⟩ := hD r Γ L F hT
  exact lattice_core_L_of_cubicAnomalyData D

end R56C
end B905.LatticeL
