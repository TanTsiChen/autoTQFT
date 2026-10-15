import RankOneGram

/-!
# The uniform inventory for abelian pointed `K` (route eqs. (2)–(5), arithmetic part)

Let `u : Z → G → ℕ` be a nonnegative integer matrix (rows: simples of the centre; columns:
the `N` simples of `K = Vec_G^ω`, `G` abelian) with Gram matrix `U^T U = N I + J`
(`CentreDataEven.gram_pointed_comm`). Write `a_z = ∑_g u_{z,g}`.

* `Inventory.column`: if every row has `a_z ≤ 2`, then for each `g` no entry of column `g`
  exceeds `1`, exactly two rows with `a_z = 1` meet column `g` (the singletons over `g`), and
  exactly `N - 1` rows with `a_z = 2` meet it (one for each `h ≠ g`, `Inventory.pair_card`).
* `Inventory.singleton_sum`: if moreover `b_z = k` whenever `a_z = 2`, and `U^T b = N k 𝟙`,
  then the two singleton multiplicities over `g` add up to `k`.
* `Inventory.not_forced`: the bound `a_z ≤ 2` is **not** a consequence of the Gram data alone:
  an explicit matrix for `N = 3` satisfies `U^T U = 3 I + J`, `U^T b = 3k 𝟙`,
  `b^T b = 2N + (Nk)²`, `∑ a_z² = 2N²` (here `k = 3`), and has a row with `a_z = 3`.

The categorical inputs `a_z ≤ 2` and `a_z = 2 → b_z = k` are hypotheses here; see
`BUDGET_STATUS.md` for their proofs (relative centre, or idempotents of `End I(g)`).
-/

namespace AutoTQFT

namespace Inventory

open Finset

variable {Z G : Type} [Fintype Z] [Fintype G] [DecidableEq G]

/-- The per-row identities behind the column count. -/
theorem row_identities (x a : ℕ) (hxa : x ≤ a) (ha : a ≤ 2) :
    x * x = (if a = 1 ∧ x = 1 then 1 else 0) + (if a = 2 ∧ x = 1 then 1 else 0) +
        4 * (if x = 2 then 1 else 0) ∧
      x * a = (if a = 1 ∧ x = 1 then 1 else 0) + 2 * (if a = 2 ∧ x = 1 then 1 else 0) +
        4 * (if x = 2 then 1 else 0) := by
  interval_cases a <;> interval_cases x <;> simp

/-- **Column structure.** With `U^T U = N I + J` and all row sums `≤ 2`: every entry of
column `g` is `≤ 1`, column `g` meets exactly two rows of weight `1` and exactly `N - 1` rows of
weight `2`. -/
theorem column (N : ℕ) (hcard : Fintype.card G = N) (u : Z → G → ℕ)
    (hgram : ∀ g h, ∑ z, u z g * u z h = (if g = h then N else 0) + 1)
    (ha : ∀ z, ∑ h, u z h ≤ 2) (g : G) :
    (∀ z, u z g ≤ 1) ∧
      (univ.filter fun z => (∑ h, u z h) = 1 ∧ u z g = 1).card = 2 ∧
      (univ.filter fun z => (∑ h, u z h) = 2 ∧ u z g = 1).card + 1 = N := by
  set a : Z → ℕ := fun z => ∑ h, u z h with ha_def
  have hle : ∀ z, u z g ≤ a z := fun z =>
    Finset.single_le_sum (f := u z) (fun _ _ => Nat.zero_le _) (mem_univ g)
  set S := ∑ z, (if a z = 1 ∧ u z g = 1 then 1 else 0) with hS
  set P := ∑ z, (if a z = 2 ∧ u z g = 1 then 1 else 0) with hP
  set Q := ∑ z, (if u z g = 2 then 1 else 0) with hQ
  have h1 : ∑ z, u z g * u z g = S + P + 4 * Q := by
    rw [hS, hP, hQ, Finset.mul_sum, ← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun z _ => (row_identities _ _ (hle z) (ha z)).1
  have h2 : ∑ z, u z g * a z = S + 2 * P + 4 * Q := by
    rw [hS, hP, hQ, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib,
      ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun z _ => (row_identities _ _ (hle z) (ha z)).2
  have hdiag : ∑ z, u z g * u z g = N + 1 := by rw [hgram g g, if_pos rfl]
  have hrow : ∑ z, u z g * a z = 2 * N := by
    simp only [ha_def, Finset.mul_sum]
    rw [Finset.sum_comm]
    simp only [hgram g, Finset.sum_add_distrib, Finset.sum_ite_eq, mem_univ, if_true,
      Finset.sum_const, card_univ, hcard, smul_eq_mul, mul_one]
    ring
  have hQ0 : Q = 0 := by omega
  have hS2 : S = 2 := by omega
  have hPN : P + 1 = N := by omega
  refine ⟨fun z => ?_, ?_, ?_⟩
  · by_contra hz
    have hz2 : u z g = 2 := by
      have h1 := hle z
      have h2 : a z ≤ 2 := ha z
      omega
    have : (if u z g = 2 then 1 else 0) ≤ Q :=
      Finset.single_le_sum (f := fun z => if u z g = 2 then 1 else 0)
        (fun _ _ => Nat.zero_le _) (mem_univ z)
    rw [if_pos hz2] at this
    omega
  · rw [Finset.card_filter]; exact hS2
  · rw [Finset.card_filter]; exact hPN

/-- **The pairs.** For `g ≠ h`, exactly one row meets both columns, with entries `1, 1`. -/
theorem pair_card (N : ℕ) (hcard : Fintype.card G = N) (u : Z → G → ℕ)
    (hgram : ∀ g h, ∑ z, u z g * u z h = (if g = h then N else 0) + 1)
    (ha : ∀ z, ∑ h, u z h ≤ 2) {g h : G} (hgh : g ≠ h) :
    (univ.filter fun z => u z g = 1 ∧ u z h = 1).card = 1 := by
  have hg := (column N hcard u hgram ha g).1
  have hh := (column N hcard u hgram ha h).1
  have : ∑ z, u z g * u z h = ∑ z, (if u z g = 1 ∧ u z h = 1 then 1 else 0) := by
    refine Finset.sum_congr rfl fun z _ => ?_
    have := hg z; have := hh z
    interval_cases (u z g) <;> interval_cases (u z h) <;> simp
  rw [Finset.card_filter, ← this, hgram, if_neg hgh, zero_add]

/-- **The two singletons over `g` have complementary `X`-multiplicities**: if `b_z = k`
whenever `a_z = 2` and `∑_z u_{z,g} b_z = N k`, the singleton multiplicities add up to `k`. -/
theorem singleton_sum (N k : ℕ) (hcard : Fintype.card G = N) (u : Z → G → ℕ) (b : Z → ℕ)
    (hgram : ∀ g h, ∑ z, u z g * u z h = (if g = h then N else 0) + 1)
    (ha : ∀ z, ∑ h, u z h ≤ 2) (hb : ∀ z, ∑ h, u z h = 2 → b z = k)
    (hub : ∀ g, ∑ z, u z g * b z = N * k) (g : G) :
    ∑ z ∈ univ.filter (fun z => (∑ h, u z h) = 1 ∧ u z g = 1), b z = k := by
  obtain ⟨hle1, -, hP⟩ := column N hcard u hgram ha g
  have hsplit : ∀ z, u z g * b z = (if (∑ h, u z h) = 1 ∧ u z g = 1 then b z else 0) +
      (if (∑ h, u z h) = 2 ∧ u z g = 1 then k else 0) := by
    intro z
    have hx := hle1 z
    have hxa : u z g ≤ ∑ h, u z h :=
      Finset.single_le_sum (f := u z) (fun _ _ => Nat.zero_le _) (mem_univ g)
    have hz2 := ha z
    have hbz := hb z
    interval_cases hux : u z g
    · simp
    · rcases (by omega : (∑ h, u z h) = 1 ∨ (∑ h, u z h) = 2) with h1 | h2
      · simp [h1]
      · simp [h2, hbz h2]
  have htot := hub g
  simp only [hsplit, Finset.sum_add_distrib] at htot
  rw [← Finset.sum_filter, ← Finset.sum_filter, Finset.sum_const, smul_eq_mul] at htot
  have : (univ.filter fun z => (∑ h, u z h) = 2 ∧ u z g = 1).card * k + k = N * k := by
    rw [← Nat.succ_mul, Nat.succ_eq_add_one, hP]
  omega

/-! ### The bound `a_z ≤ 2` is not a consequence of the Gram data -/

/-- A `9 × 3` matrix for `N = 3` (`G = ℤ/3`) with `U^T U = 3 I + J` whose first row has
weight `3`. -/
def witnessU : Fin 9 → Fin 3 → ℕ := ![
  ![1, 1, 1],
  ![1, 0, 0], ![1, 0, 0], ![1, 0, 0],
  ![0, 1, 0], ![0, 1, 0], ![0, 1, 0],
  ![0, 0, 1], ![0, 0, 1]]

/-- Its `X`-multiplicities for `k = 3` (`κ = 9`): the unit, `V = 𝟙 + 3X`, and seven others. -/
def witnessB : Fin 9 → ℕ := ![3, 0, 3, 3, 3, 3, 0, 3, 3]

/-- The witness fails only the last column of `U^T U = 3 I + J`, so we adjoin one more
weight-one row over the third element. -/
def witnessU' : Fin 10 → Fin 3 → ℕ := ![
  ![1, 1, 1],
  ![1, 0, 0], ![1, 0, 0], ![1, 0, 0],
  ![0, 1, 0], ![0, 1, 0], ![0, 1, 0],
  ![0, 0, 1], ![0, 0, 1], ![0, 0, 1]]

/-- `X`-multiplicities of the extended witness. -/
def witnessB' : Fin 10 → ℕ := ![3, 0, 3, 3, 3, 3, 0, 3, 3, 0]

/-- **The Gram data do not force `a_z ≤ 2`.** For `N = 3`, `k = 3` the matrix `witnessU'`
satisfies `U^T U = 3 I + J`, `U^T b = N k 𝟙`, `∑ a_z² = 2 N²`, and `∑ b_z² ≤ 2N + (Nk)²` (the
remaining mass `2N + (Nk)² - ∑ b_z²` can be carried by pure-`X` simples), yet its first row
has weight `3`. -/
theorem not_forced :
    (∀ g h : Fin 3, ∑ z, witnessU' z g * witnessU' z h = (if g = h then 3 else 0) + 1) ∧
      (∀ g : Fin 3, ∑ z, witnessU' z g * witnessB' z = 3 * 3) ∧
      (∑ z, (∑ g, witnessU' z g) ^ 2 = 2 * 3 ^ 2) ∧
      (∑ z, witnessB' z ^ 2 ≤ 2 * 3 + (3 * 3) ^ 2) ∧
      (∑ g, witnessU' 0 g = 3) := by
  decide

end Inventory

namespace CentreDataEven

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι} {D : CentreDataEven E X}

/-- **Uniform inventory, abelian pointed case** (route eq. (5)), conditional on the two
categorical inputs `a_Z ≤ 2` (`ha`) and `a_Z = 2 → b_Z = k` (`hb`), where
`a_Z = ∑_{c ∈ K} [F Z : c]`. For every `c ∈ K`: every `[F Z : c] ≤ 1`; exactly two simples with
`a_Z = 1` lie over `c`, and their `X`-multiplicities add up to `k`; exactly `N - 1` simples with
`a_Z = 2` contain `c`. -/
theorem inventory (hD : D.IsGram) (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hcomm : ∀ a b m, a ≠ X → b ≠ X → R.N a b m = R.N b a m)
    (ha : ∀ z, ∑ c : {c // c ≠ X}, D.mult z c ≤ 2)
    (hb : ∀ z, ∑ c : {c // c ≠ X}, D.mult z c = 2 → D.mult z X = D.k) (c : {c // c ≠ X}) :
    (∀ z, D.mult z c ≤ 1) ∧
      (univ.filter fun z => (∑ e : {c // c ≠ X}, D.mult z e) = 1 ∧ D.mult z c = 1).card = 2 ∧
      (∑ z ∈ univ.filter (fun z => (∑ e : {c // c ≠ X}, D.mult z e) = 1 ∧ D.mult z c = 1),
        D.mult z X) = D.k ∧
      (univ.filter fun z => (∑ e : {c // c ≠ X}, D.mult z e) = 2 ∧
        D.mult z c = 1).card + 1 = R.rankOneN X := by
  have hcard : Fintype.card {c // c ≠ X} = R.rankOneN X := by
    rw [FusionRingData.IsRankOneExtension.rankOneN_eq_card hpt, Fintype.card_subtype]
    congr 1
    ext c
    simp
  have hgram : ∀ g e : {c // c ≠ X}, ∑ z, D.mult z g * D.mult z e =
      (if g = e then R.rankOneN X else 0) + 1 := by
    intro g e
    rw [gram_pointed_comm hD h hpt hcomm g.2 e.2]
    simp only [Subtype.ext_iff]
  have hub : ∀ g : {c // c ≠ X}, ∑ z, D.mult z g * D.mult z X = R.rankOneN X * D.k := by
    intro g
    rw [gram_KX hD h g.2, hpt g g.2, mul_one, D.hk]
  obtain ⟨h1, h2, h3⟩ := Inventory.column (R.rankOneN X) hcard (fun z e => D.mult z e) hgram ha c
  exact ⟨h1, h2, Inventory.singleton_sum (R.rankOneN X) D.k hcard (fun z e => D.mult z e)
    (fun z => D.mult z X) hgram ha hb hub c, h3⟩

end CentreDataEven

end AutoTQFT
