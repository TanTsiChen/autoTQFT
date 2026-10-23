import B905L_R68_Window


/-!
# Round 69: the remaining window at `c = 24`, enumerated

R68 `counterexample_window` shows (given `E8RankBound`) that a type-zero counterexample to
Statement L with charge `c`, deficiency `δ = c/2 − t` and image rank `e` lies in
`OpenWindow c δ e`, and in `OpenWindowRigid c δ e` if it is minus-rigid. Round 69 adds no new
unconditional constraint (fronts A and B remain open, see `B905L_R69_REPORT.md`), so the window at
`c = 24` is unchanged. Here it is enumerated explicitly:

* `window24_card`: `OpenWindow 24` has exactly `154` points `(δ, e)`
  (`2 ≤ δ ≤ 12`, `δ + 4 ≤ e ≤ 24`);
* `window24_rigid_card`: `OpenWindowRigid 24` has exactly `28` points
  (`2 ≤ δ ≤ 8`, `δ + 4 ≤ e ≤ 12`);
* `window24_rank`: every window point has `r = t + e = 12 − δ + e ≥ 16`, i.e. `8 r ≥ 128 > 120`;
  the points with `r = 16` are exactly the diagonal `e = δ + 4` (`window24_rank_eq`), and the
  smallest of them is `(δ, e) = (2, 6)` (`t = 10`, `e = 6`), the target of the kill check.

The two counts are closed by `decide +kernel` (one decision over the `13 × 25` grid each), the
rest by `omega`.
-/

namespace B905.LatticeL
namespace R69

open R68

instance (c δ e : ℕ) : Decidable (OpenWindow c δ e) := by
  unfold OpenWindow; infer_instance

instance (c δ e : ℕ) : Decidable (OpenWindowRigid c δ e) := by
  unfold OpenWindowRigid; infer_instance

/-- The window points at `c = 24`, as a finite set of pairs `(δ, e)`. -/
def window24 : Finset (ℕ × ℕ) :=
  (Finset.range 13 ×ˢ Finset.range 25).filter fun p => OpenWindow 24 p.1 p.2

/-- The minus-rigid window points at `c = 24`. -/
def window24Rigid : Finset (ℕ × ℕ) :=
  (Finset.range 13 ×ˢ Finset.range 25).filter fun p => OpenWindowRigid 24 p.1 p.2

theorem mem_window24 (δ e : ℕ) : (δ, e) ∈ window24 ↔ OpenWindow 24 δ e := by
  unfold window24
  rw [Finset.mem_filter, Finset.mem_product, Finset.mem_range, Finset.mem_range]
  constructor
  · exact fun h => h.2
  · intro h
    have := (window_24 δ e).1 h
    exact ⟨⟨by omega, by omega⟩, h⟩

theorem mem_window24Rigid (δ e : ℕ) : (δ, e) ∈ window24Rigid ↔ OpenWindowRigid 24 δ e := by
  unfold window24Rigid
  rw [Finset.mem_filter, Finset.mem_product, Finset.mem_range, Finset.mem_range]
  constructor
  · exact fun h => h.2
  · intro h
    have := (window_rigid_24 δ e).1 h
    exact ⟨⟨by omega, by omega⟩, h⟩

/-- **`154` window points at `c = 24`.** -/
theorem window24_card : window24.card = 154 := by decide +kernel

/-- **`28` minus-rigid window points at `c = 24`.** -/
theorem window24_rigid_card : window24Rigid.card = 28 := by decide +kernel

/-- Every window point at `c = 24` has `r = (12 − δ) + e ≥ 16`. -/
theorem window24_rank (δ e : ℕ) (h : OpenWindow 24 δ e) : 16 ≤ (12 - δ) + e := by
  have := (window_24 δ e).1 h
  omega

/-- The window points with the least rank `r = 16` are exactly `e = δ + 4`, `2 ≤ δ ≤ 12`. -/
theorem window24_rank_eq (δ e : ℕ) :
    OpenWindow 24 δ e ∧ (12 - δ) + e = 16 ↔ 2 ≤ δ ∧ δ ≤ 12 ∧ e = δ + 4 := by
  rw [window_24]
  omega

/-- The smallest window point (least `δ`, least `e`) is `(2, 6)`: toral rank `10`, image rank `6`. -/
theorem window24_least (δ e : ℕ) (h : OpenWindow 24 δ e) : 2 ≤ δ ∧ 6 ≤ e ∧ OpenWindow 24 2 6 := by
  have := (window_24 δ e).1 h
  exact ⟨by omega, by omega, (window_24 2 6).2 (by omega)⟩

end R69
end B905.LatticeL
