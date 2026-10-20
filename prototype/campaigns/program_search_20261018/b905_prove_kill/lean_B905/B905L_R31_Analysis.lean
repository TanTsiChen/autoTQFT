import B905L_R31_Route


/-!
# Round 31: what the three route hypotheses `hA`, `hB`, `hT4` really say

`R31.lHoldsOnBlocks8_all` (Statement L on `E8^t`, every `t`) is proved in
`B905L_R31_Route.lean`. With it, `R10.lattice_core_L_of_route_blocks'` reduces Statement L to the
three hypotheses `hA` (cut transport), `hB` (all character projections even) and `hT4`
(rank-four block transport), each quantified over charge-minimal, rank-maximal counterexamples.

This file makes the logical status of these hypotheses precise.

* `no_minimal_of_L`, `hypA_of_L`, `hypB_of_L`, `hypT4_of_L`: Statement L at every charge implies
  each hypothesis (vacuously, since there is then no counterexample at all). So **none of
  `hA`, `hB`, `hT4` can be false unless Statement L itself is false**: a refutation of any of them
  would have to exhibit a minimal counterexample to L.
* `L_iff_route`: Statement L at every charge is *equivalent* to `HypA ∧ HypB ∧ HypT4`.
* `hypB_iff_no_odd_minimal`: `hB` says exactly that no minimal counterexample has an odd
  character projection ("the odd case is impossible").
* `hypB_iff_L_of_projectionFailure`: if K12's `ProjectionFailureClaim` holds (every minimal
  counterexample has an odd projection), then `hB` is *equivalent* to Statement L. So under
  K12's own analysis, `hB` is not an independent reduction step: proving it is as hard as
  proving L outright.
* `hypT4_iff_C4`: given `R14.E8RankBound`, `hT4` is equivalent to (C₄): no minimal counterexample
  is projectively even with all character ranks in `{0, 4}`.
* `lattice_core_L_of_hyps`: the conclusion of `lattice_core_L` from the three hypotheses.
-/

open Matrix

namespace B905.LatticeL
namespace R31

open K11 R8 R9 R10

/-- Hypothesis (A): cut transport at minimal counterexamples (the statement of `hA_route`). -/
def HypA : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
    eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
    (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
    0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank)

/-- Hypothesis (B): projected evenness at minimal counterexamples (the statement of
`hB_route`). -/
def HypB : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L

/-- Hypothesis (T₄): rank-four block transport (the statement of `hT4_route`). -/
def HypT4 : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L →
    RankFourBlockTransport c r

/-- (C₄): no minimal counterexample is projectively even with all character ranks in `{0,4}`. -/
def HypC4 : Prop :=
  ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L → False

/-- If Statement L holds at every charge, there is no minimal counterexample. -/
theorem no_minimal_of_L (hL : ∀ c, LHoldsAt c) {c r : ℕ} {Γ : GramData c}
    {L : LiftedAction Γ.G r} {F : FixedData L} (hmin : IsMinimalLCounterexample c r Γ L F) :
    False := by
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, -, -⟩ := hmin
  have := hL c r hc h8 hr Γ L F hT
  omega

theorem hypA_of_L (hL : ∀ c, LHoldsAt c) : HypA :=
  fun _ _ _ _ _ hmin => (no_minimal_of_L hL hmin).elim

theorem hypB_of_L (hL : ∀ c, LHoldsAt c) : HypB :=
  fun _ _ _ _ _ hmin => (no_minimal_of_L hL hmin).elim

theorem hypT4_of_L (hL : ∀ c, LHoldsAt c) : HypT4 :=
  fun _ _ _ _ _ hmin => (no_minimal_of_L hL hmin).elim

/-- Statement L at every charge from the three route hypotheses and `E8RankBound`. -/
theorem L_of_hyps (hE8 : R14.E8RankBound) (hA : HypA) (hB : HypB) (hT4 : HypT4) :
    ∀ c, LHoldsAt c := by
  intro c r hc h8 hr Γ L F hT
  exact lattice_core_L_of_route_blocks' hA hB hT4 (lHoldsOnBlocks8_all hE8)
    c r hc h8 hr Γ L F hT

/-- **Statement L is equivalent to the conjunction of the three route hypotheses.** -/
theorem L_iff_route (hE8 : R14.E8RankBound) :
    (∀ c, LHoldsAt c) ↔ HypA ∧ HypB ∧ HypT4 :=
  ⟨fun hL => ⟨hypA_of_L hL, hypB_of_L hL, hypT4_of_L hL⟩,
    fun h => L_of_hyps hE8 h.1 h.2.1 h.2.2⟩

/-- The conclusion of `lattice_core_L` from the three route hypotheses. -/
theorem lattice_core_L_of_hyps (hE8 : R14.E8RankBound) (hA : HypA) (hB : HypB) (hT4 : HypT4)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c)
    (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 8 * r ≤ 5 * c :=
  L_of_hyps hE8 hA hB hT4 c r hc h8 hr Γ L F hT

/-- `hB` says exactly that the odd case does not occur at a minimal counterexample. -/
theorem hypB_iff_no_odd_minimal :
    HypB ↔ ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ¬ AllCharProjEven Γ L → False :=
  ⟨fun h c r Γ L F hmin hodd => hodd (h c r Γ L F hmin),
    fun h c r Γ L F hmin => by_contra (h c r Γ L F hmin)⟩

/-- **Under K12's `ProjectionFailureClaim`, `hB` is equivalent to Statement L.** -/
theorem hypB_iff_L_of_projectionFailure
    (hfail : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      ProjectionFailureClaim Γ L F) :
    HypB ↔ ∀ c, LHoldsAt c :=
  ⟨fun hB c => LHoldsAt_of_projectionFailure hfail hB c, hypB_of_L⟩

/-- Conversely, Statement L implies `ProjectionFailureClaim` (vacuously). -/
theorem projectionFailure_of_L (hL : ∀ c, LHoldsAt c) (c r : ℕ) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) : ProjectionFailureClaim Γ L F :=
  fun hmin => (no_minimal_of_L hL hmin).elim

/-- **`hT4` is equivalent to (C₄)** once Statement L on `E8^t` is available. -/
theorem hypT4_iff_C4 (hE8 : R14.E8RankBound) : HypT4 ↔ HypC4 := by
  constructor
  · intro h c r Γ L F hmin hev h4
    exact rankFour_false_of_blockTransport (lHoldsOnBlocks8_all hE8) hmin
      (h c r Γ L F hmin hev h4)
  · intro h c r Γ L F hmin hev h4
    exact (h c r Γ L F hmin hev h4).elim

/-! ### Unconditional consequences of Statement L on `E8^t` for minimal counterexamples -/

/-- Every `8 × 8` matrix is block diagonal with one block. -/
lemma isBlockGram8_one (G : Matrix (Fin (8 * 1)) (Fin (8 * 1)) ℤ) : IsBlockGram8 G := by
  intro i j h
  exfalso
  apply h
  have hi := i.2
  have hj := j.2
  omega

/-- **Statement L at charge 8** (every rank-8 even unimodular lattice). -/
theorem LHoldsAt_eight (hE8 : R14.E8RankBound) : LHoldsAt 8 := by
  intro r _ _ hr Γ L F hT
  exact lHoldsOnBlocks8_all hE8 1 r (by norm_num) hr Γ (isBlockGram8_one _) L F hT

/-- Statement L holds at every charge `c < 16`. -/
theorem LHoldsAt_lt_sixteen (hE8 : R14.E8RankBound) {c : ℕ} (hc : c < 16) : LHoldsAt c := by
  intro r hc0 h8 hr Γ L F hT
  obtain ⟨k, rfl⟩ := h8
  have hk : k = 1 := by omega
  subst hk
  exact LHoldsAt_eight hE8 r hc0 ⟨1, rfl⟩ hr Γ L F hT

/-- A minimal counterexample has charge at least `16`. -/
theorem minimal_charge_ge_sixteen (hE8 : R14.E8RankBound) {c r : ℕ} {Γ : GramData c}
    {L : LiftedAction Γ.G r} {F : FixedData L} (hmin : IsMinimalLCounterexample c r Γ L F) :
    16 ≤ c := by
  by_contra h
  obtain ⟨⟨hc, h8, hr, hT, hv⟩, -, -⟩ := hmin
  have := LHoldsAt_lt_sixteen hE8 (by omega) r hc h8 hr Γ L F hT
  omega

/-- **The lattice of a counterexample is not an `E8^t` block lattice.** No counterexample to
Statement L (minimal or not) lives on a Gram matrix integrally equivalent to a block-diagonal
matrix of rank-8 even unimodular blocks. -/
theorem counterexample_not_blockE8 (hE8 : R14.E8RankBound) {t r : ℕ} {Γ Γ' : GramData (8 * t)}
    {L : LiftedAction Γ.G r} {F : FixedData L} (hce : IsLCounterexample (8 * t) r Γ L F)
    (hblk : IsBlockGram8 Γ'.G) (E : R13.IntEquiv Γ.G Γ'.G) : False := by
  obtain ⟨hc, -, hr, hT, hv⟩ := hce
  obtain ⟨L', F', -, -, hT'⟩ := R13.exists_transport E L F hT
  have := lHoldsOnBlocks8_all hE8 t r (by omega) hr Γ' hblk L' F' hT'
  omega

/-! ### The affine-radical strengthening `L⁺`

`L⁺` at charge `c` asks the affine-radical bound `dim B + dim P ≤ 5c/4` for *every* lifted action
(no type-zero hypothesis), where `(B, P)` ranges over affine radicals of the anomaly bit. Unlike
Statement L it is subadditive over invariant orthogonal splittings (`R29.affBound_add`), which is
what made the `E8^t` induction work; on one `E8` block it is `R29.AffPair8` (proved). -/

/-- The affine-radical strengthening of Statement L at charge `c`. -/
def AffLHoldsAt (c : ℕ) : Prop :=
  ∀ (r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    R29.AffBound (R29.abit F) ⊥ (5 * c / 4)

open Module in
/-- `L⁺` implies Statement L at the same charge. -/
theorem LHoldsAt_of_affL {c : ℕ} (h : AffLHoldsAt c) : LHoldsAt c := by
  intro r _ h8 _ Γ L F hT
  have h0 : ∀ a, R29.abit F a = 0 := fun a =>
    R29.abit_eq_zero_of_typeZero F a (R20.typeZero_all Γ L F hT a)
  have hb := h r Γ L F ⊤ ⊤ ⟨le_rfl, fun x _ p _ => by rw [h0, h0, h0, add_zero]⟩
  rw [inf_bot_eq, finrank_bot, finrank_top, Module.finrank_fin_fun] at hb
  obtain ⟨k, rfl⟩ := h8
  omega

/-- `L⁺` holds at charge `8`. -/
theorem affLHoldsAt_eight (hE8 : R14.E8RankBound) : AffLHoldsAt 8 :=
  R29.affPair8_of_affH83 hE8 (R30.affH83_proof hE8)

end R31
end B905.LatticeL
