module

public import Mathlib

/-!
# Round 55: an inductive (relative) form of Statement L — the gluing step

See `B905L_R55_REPORT.md` for the mathematical discussion.  This file contains:

* **§1 Anomaly modules and the capacity bound.**  A finite abelian group `X` with a bicharacter
  `b : X → X → ℂ` (multiplicative in each variable).  For a subgroup `H`:
  `|H| · |H^⊥| = |X| · |H ∩ rad b|` (`card_mul_card_perp`), hence every `b`-isotropic subgroup
  satisfies `|H|² ≤ |X| · |rad b|` (`sq_card_le_of_isotropic`).
* **§2 The gluing step.**  If `H` (the twisted sectors of the glued lattice) and `G` (the glue)
  are jointly isotropic and `H ⊓ G = ⊥`, then `(|H| |G|)² ≤ |X| |rad b|` (`glue_card_sq_le`).  For
  `X = X₁ × X₂` with the product bicharacter, `|rad b| ≤ |rad b₁| |rad b₂|`
  (`card_radF_prod_le`).  Consequently the relative statement
  `L_rel : (|X| · |rad b|)⁴ ≤ 2^(5n) · |D|⁴`  (i.e. `8 ν ≤ 5 n + 4 log₂ |D|`,
  `ν = (log₂|X| + log₂|rad b|)/2`)
  is preserved by unimodular gluing (`glue_Lrel`), and for the fixed/moved decomposition
  (toral fixed piece with `rad = 0`, `|X_F| = 2^f |D|`) it yields the fixed-rank inequality
  `8 r ≤ 4 f + 5 m` of Round 54 (`fixed_moved_Lrel`).
* **§3 Rank counting cannot prove L.**  Kernel-checked data for the decomposition
  `E₈ ⊇ A₁ ⊕ E₇` and the type-zero action `K × ⟨θ⟩` of rank 5 (`r = 5`, restricted ranks
  `2` and `5`, so `8 (r₁ + r₂) = 56 > 40`).
-/

@[expose] public section

namespace B905.LatticeL.R55

open Finset

/-! ## §1 Anomaly modules: bicharacters on finite abelian groups -/

section Capacity

variable {X : Type*} [AddCommGroup X] [Fintype X]

open Classical

/-- `b` is a bicharacter: multiplicative in each variable. -/
def IsBichar (b : X → X → ℂ) : Prop :=
  (∀ x x' y, b (x + x') y = b x y * b x' y) ∧ (∀ x y y', b x (y + y') = b x y * b x y')

/-- The elements of a subgroup, as a finset. -/
noncomputable def subF (H : AddSubgroup X) : Finset X := univ.filter (· ∈ H)

/-- The orthogonal `H^⊥ = {y | b h y = 1 for all h ∈ H}`. -/
noncomputable def perpF (b : X → X → ℂ) (H : AddSubgroup X) : Finset X :=
  univ.filter (fun y => ∀ h ∈ H, b h y = 1)

/-- The (left) radical `rad b = {x | b x y = 1 for all y}`. -/
noncomputable def radF (b : X → X → ℂ) : Finset X := univ.filter (fun x => ∀ y, b x y = 1)

lemma mem_subF {H : AddSubgroup X} {x : X} : x ∈ subF H ↔ x ∈ H := by
  simp [subF]

/-- Orthogonality: the sum of a multiplicative function over a subgroup is `|H|` if it is
trivial on `H` and `0` otherwise. -/
lemma sum_subF_mult (g : X → ℂ) (hg : ∀ a a', g (a + a') = g a * g a') (H : AddSubgroup X) :
    ∑ y ∈ subF H, g y = if ∀ y ∈ H, g y = 1 then ((subF H).card : ℂ) else 0 := by
  split_ifs with h
  · rw [Finset.card_eq_sum_ones, Nat.cast_sum]
    refine Finset.sum_congr rfl (fun y hy => ?_)
    simp [h y (mem_subF.1 hy)]
  · push_neg at h
    obtain ⟨a, ha, hga⟩ := h
    have hshift : ∑ y ∈ subF H, g y = ∑ y ∈ subF H, g (y + a) := by
      refine Finset.sum_equiv (Equiv.addRight a) (fun y => ?_) (fun y _ => rfl) |>.symm
      simp only [mem_subF, Equiv.coe_addRight]
      exact (H.add_mem_cancel_right ha).symm
    have h2 : ∑ y ∈ subF H, g (y + a) = g a * ∑ y ∈ subF H, g y := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun y _ => ?_)
      rw [hg, mul_comm]
    have h3 : (1 - g a) * ∑ y ∈ subF H, g y = 0 := by
      rw [sub_mul, one_mul, ← h2, ← hshift, sub_self]
    rcases mul_eq_zero.1 h3 with h4 | h4
    · exact absurd (sub_eq_zero.1 h4).symm hga
    · exact h4

/-- **Counting identity**: `|H| · |H^⊥| = |X| · |H ∩ rad b|`. -/
theorem card_mul_card_perp {b : X → X → ℂ} (hb : IsBichar b) (H : AddSubgroup X) :
    (subF H).card * (perpF b H).card = Fintype.card X * (subF H ∩ radF b).card := by
  have e1 : ∑ h ∈ subF H, ∑ y : X, b h y =
      ((Fintype.card X * (subF H ∩ radF b).card : ℕ) : ℂ) := by
    have : ∀ h ∈ subF H, ∑ y : X, b h y =
        if h ∈ radF b then (Fintype.card X : ℂ) else 0 := by
      intro h _
      have := sum_subF_mult (b h) (hb.2 h) ⊤
      have hs : subF (⊤ : AddSubgroup X) = univ := by ext; simp [mem_subF]
      rw [hs] at this
      rw [this]
      simp [radF]
    rw [Finset.sum_congr rfl this, ← Finset.sum_filter, Finset.sum_const, nsmul_eq_mul]
    push_cast
    rw [mul_comm, Finset.filter_mem_eq_inter]
  have e2 : ∑ y : X, ∑ h ∈ subF H, b h y = (((subF H).card * (perpF b H).card : ℕ) : ℂ) := by
    have : ∀ y : X, ∑ h ∈ subF H, b h y =
        if y ∈ perpF b H then ((subF H).card : ℂ) else 0 := by
      intro y
      rw [sum_subF_mult (fun h => b h y) (fun a a' => hb.1 a a' y) H]
      simp [perpF]
    rw [Finset.sum_congr rfl (fun y _ => this y), ← Finset.sum_filter, Finset.sum_const,
      nsmul_eq_mul]
    rw [Finset.filter_mem_eq_inter, Finset.univ_inter]
    push_cast
    ring
  have := e1.symm.trans (Finset.sum_comm.trans e2)
  exact_mod_cast this.symm

/-- **Capacity bound**: a `b`-isotropic subgroup satisfies `|H|² ≤ |X| · |rad b|`. -/
theorem sq_card_le_of_isotropic {b : X → X → ℂ} (hb : IsBichar b) (H : AddSubgroup X)
    (hiso : ∀ h ∈ H, ∀ h' ∈ H, b h h' = 1) :
    (subF H).card ^ 2 ≤ Fintype.card X * (radF b).card := by
  have hsub : subF H ⊆ perpF b H := by
    intro y hy
    simp only [perpF, mem_filter, mem_univ, true_and]
    exact fun h hh => hiso h hh y (mem_subF.1 hy)
  calc (subF H).card ^ 2 = (subF H).card * (subF H).card := sq _
    _ ≤ (subF H).card * (perpF b H).card := Nat.mul_le_mul_left _ (card_le_card hsub)
    _ = Fintype.card X * (subF H ∩ radF b).card := card_mul_card_perp hb H
    _ ≤ Fintype.card X * (radF b).card :=
        Nat.mul_le_mul_left _ (card_le_card inter_subset_right)

/-! ## §2 The gluing step -/

/-- **Gluing step.**  `H` (twisted sectors of the glued lattice) and `G` (the glue) are
isotropic, mutually orthogonal and `H ⊓ G = ⊥`; then `(|H| · |G|)² ≤ |X| · |rad b|`. -/
theorem glue_card_sq_le {b : X → X → ℂ} (hb : IsBichar b) (H G : AddSubgroup X)
    (hHG : H ⊓ G = ⊥) (hH : ∀ x ∈ H, ∀ y ∈ H, b x y = 1) (hG : ∀ x ∈ G, ∀ y ∈ G, b x y = 1)
    (hHG1 : ∀ x ∈ H, ∀ y ∈ G, b x y = 1) (hHG2 : ∀ x ∈ G, ∀ y ∈ H, b x y = 1) :
    ((subF H).card * (subF G).card) ^ 2 ≤ Fintype.card X * (radF b).card := by
  have hiso : ∀ x ∈ H ⊔ G, ∀ y ∈ H ⊔ G, b x y = 1 := by
    intro x hx y hy
    obtain ⟨h, hh, g, hg, rfl⟩ := AddSubgroup.mem_sup.1 hx
    obtain ⟨h', hh', g', hg', rfl⟩ := AddSubgroup.mem_sup.1 hy
    rw [hb.1, hb.2, hb.2, hH h hh h' hh', hHG1 h hh g' hg', hHG2 g hg h' hh', hG g hg g' hg']
    ring
  have hcard : (subF H).card * (subF G).card ≤ (subF (H ⊔ G)).card := by
    rw [← Finset.card_product]
    refine Finset.card_le_card_of_injOn (fun p => p.1 + p.2) ?_ ?_
    · intro p hp
      simp only [coe_product, Set.mem_prod, mem_coe, mem_subF] at hp
      simp only [mem_coe, mem_subF]
      exact AddSubgroup.add_mem _ (AddSubgroup.mem_sup_left hp.1)
        (AddSubgroup.mem_sup_right hp.2)
    · intro p hp q hq hpq
      simp only [coe_product, Set.mem_prod, mem_coe, mem_subF] at hp hq
      have hpq' : p.1 - q.1 = q.2 - p.2 := by
        simp only at hpq
        rw [sub_eq_sub_iff_add_eq_add, hpq, add_comm]
      have hm : p.1 - q.1 ∈ H ⊓ G :=
        ⟨H.sub_mem hp.1 hq.1, hpq' ▸ G.sub_mem hq.2 hp.2⟩
      rw [hHG, AddSubgroup.mem_bot] at hm
      have h1 : p.1 = q.1 := sub_eq_zero.1 hm
      have h2 : q.2 = p.2 := sub_eq_zero.1 (hpq'.symm.trans hm)
      exact Prod.ext h1 h2.symm
  calc ((subF H).card * (subF G).card) ^ 2 ≤ (subF (H ⊔ G)).card ^ 2 :=
        Nat.pow_le_pow_left hcard 2
    _ ≤ _ := sq_card_le_of_isotropic hb _ hiso

end Capacity

section Product

variable {X₁ X₂ : Type*} [AddCommGroup X₁] [Fintype X₁] [AddCommGroup X₂] [Fintype X₂]

open Classical

/-- The product bicharacter on `X₁ × X₂`. -/
def prodB (b₁ : X₁ → X₁ → ℂ) (b₂ : X₂ → X₂ → ℂ) : X₁ × X₂ → X₁ × X₂ → ℂ :=
  fun x y => b₁ x.1 y.1 * b₂ x.2 y.2

omit [Fintype X₁] [Fintype X₂] in
lemma isBichar_prodB {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) : IsBichar (prodB b₁ b₂) := by
  refine ⟨fun x x' y => ?_, fun x y y' => ?_⟩
  · simp only [prodB, Prod.fst_add, Prod.snd_add, h₁.1, h₂.1]; ring
  · simp only [prodB, Prod.fst_add, Prod.snd_add, h₁.2, h₂.2]; ring

lemma bichar_zero_right {X : Type*} [AddCommGroup X] {b : X → X → ℂ} (hb : IsBichar b)
    (x : X) : b x 0 = 0 ∨ b x 0 = 1 := by
  have h := hb.2 x 0 0
  rw [add_zero] at h
  have : b x 0 * (b x 0 - 1) = 0 := by rw [mul_sub, mul_one, ← h, sub_self]
  rcases mul_eq_zero.1 this with h1 | h1
  · exact Or.inl h1
  · exact Or.inr (sub_eq_zero.1 h1)

/-- **Additivity of the radical**: `|rad (b₁ ⊗ b₂)| ≤ |rad b₁| · |rad b₂|`. -/
theorem card_radF_prod_le {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) : (radF (prodB b₁ b₂)).card ≤ (radF b₁).card * (radF b₂).card := by
  rw [← Finset.card_product]
  refine card_le_card (fun x hx => ?_)
  simp only [radF, mem_filter, mem_univ, true_and, prodB, mem_product] at hx ⊢
  replace hx : ∀ y : X₁ × X₂, b₁ x.1 y.1 * b₂ x.2 y.2 = 1 := by simpa [Set.mem_setOf_eq] using hx
  have h0 := hx (0, 0)
  simp only at h0
  have hb1 : b₁ x.1 0 = 1 := by
    rcases bichar_zero_right h₁ x.1 with h | h
    · rw [h, zero_mul] at h0; exact absurd h0 zero_ne_one
    · exact h
  have hb2 : b₂ x.2 0 = 1 := by
    rcases bichar_zero_right h₂ x.2 with h | h
    · rw [h, mul_zero] at h0; exact absurd h0 zero_ne_one
    · exact h
  refine ⟨fun y => ?_, fun y => ?_⟩
  · have := hx (y, 0); simpa [hb2] using this
  · have := hx (0, y); simpa [hb1] using this

/-- `|S|² ≤ |X₁| |rad b₁| · |X₂| |rad b₂|` for an isotropic subgroup `S` of `X₁ × X₂`. -/
theorem sq_card_le_prod {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) (S : AddSubgroup (X₁ × X₂))
    (hS : ∀ x ∈ S, ∀ y ∈ S, prodB b₁ b₂ x y = 1) :
    (subF S).card ^ 2 ≤
      (Fintype.card X₁ * (radF b₁).card) * (Fintype.card X₂ * (radF b₂).card) := by
  have h1 := sq_card_le_of_isotropic (isBichar_prodB h₁ h₂) S hS
  have h2 := card_radF_prod_le h₁ h₂
  rw [Fintype.card_prod] at h1
  refine h1.trans ?_
  calc Fintype.card X₁ * Fintype.card X₂ * (radF (prodB b₁ b₂)).card
      ≤ Fintype.card X₁ * Fintype.card X₂ * ((radF b₁).card * (radF b₂).card) :=
        Nat.mul_le_mul_left _ h2
    _ = _ := by ring

/-- **The gluing step for `L_rel` (unimodular glue).**  Two pieces with anomaly modules
`(X_i, b_i)` satisfying `L_rel : (|X_i| |rad b_i|)⁴ ≤ 2^(5 n_i) |D_i|⁴` are glued along a glue
group of order `g` with `g² = |D₁| |D₂|` (unimodular result).  `S ⊆ X₁ × X₂` is the group of
glued twisted sectors (it contains the glue, so `|S| = 2^r · g`, here `N · g ≤ |S|` with
`N = 2^r`); type zero of the glued action makes `S` isotropic.  Then `N⁸ ≤ 2^(5(n₁+n₂))`, i.e.
`8 r ≤ 5 n`: Statement L for the glued lattice. -/
theorem glue_Lrel {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁) (h₂ : IsBichar b₂)
    (n₁ n₂ D₁ D₂ : ℕ)
    (hL₁ : (Fintype.card X₁ * (radF b₁).card) ^ 4 ≤ 2 ^ (5 * n₁) * D₁ ^ 4)
    (hL₂ : (Fintype.card X₂ * (radF b₂).card) ^ 4 ≤ 2 ^ (5 * n₂) * D₂ ^ 4)
    (S : AddSubgroup (X₁ × X₂)) (hS : ∀ x ∈ S, ∀ y ∈ S, prodB b₁ b₂ x y = 1)
    (N g : ℕ) (hSN : N * g ≤ (subF S).card) (hg : g ^ 2 = D₁ * D₂) (hg0 : 0 < g) :
    N ^ 8 ≤ 2 ^ (5 * (n₁ + n₂)) := by
  have h3 := (Nat.pow_le_pow_left hSN 2).trans (sq_card_le_prod h₁ h₂ S hS)
  set P₁ := Fintype.card X₁ * (radF b₁).card
  set P₂ := Fintype.card X₂ * (radF b₂).card
  have h4 : N ^ 8 * g ^ 8 ≤ 2 ^ (5 * (n₁ + n₂)) * g ^ 8 := by
    calc N ^ 8 * g ^ 8 = ((N * g) ^ 2) ^ 4 := by ring
      _ ≤ (P₁ * P₂) ^ 4 := Nat.pow_le_pow_left h3 4
      _ = P₁ ^ 4 * P₂ ^ 4 := by ring
      _ ≤ (2 ^ (5 * n₁) * D₁ ^ 4) * (2 ^ (5 * n₂) * D₂ ^ 4) := Nat.mul_le_mul hL₁ hL₂
      _ = 2 ^ (5 * (n₁ + n₂)) * (D₁ * D₂) ^ 4 := by ring
      _ = 2 ^ (5 * (n₁ + n₂)) * g ^ 8 := by rw [← hg]; ring
  exact Nat.le_of_mul_le_mul_right h4 (pow_pos hg0 8)

/-- **Fixed/moved decomposition.**  `X₁` is the anomaly module of the fixed lattice
`F = Λ^E` (toral action; `rad = 0` and `|X_F| = 2^f |D|`), `X₂` that of the moved lattice `M`,
assumed to satisfy `L_rel`; the glue has order `|D|`.  If the glued twisted sectors form an
isotropic subgroup `S` with `N · |D| ≤ |S|` (`N = 2^r`), then `N⁸ ≤ 2^(4f + 5m)`: the
fixed-rank inequality `8 r ≤ 4 f + 5 m` of Round 54, which implies `8 r ≤ 5 c`. -/
theorem fixed_moved_Lrel {b₁ : X₁ → X₁ → ℂ} {b₂ : X₂ → X₂ → ℂ} (h₁ : IsBichar b₁)
    (h₂ : IsBichar b₂) (f m D : ℕ)
    (hF : Fintype.card X₁ = 2 ^ f * D) (hrad : (radF b₁).card = 1)
    (hM : (Fintype.card X₂ * (radF b₂).card) ^ 4 ≤ 2 ^ (5 * m) * D ^ 4)
    (S : AddSubgroup (X₁ × X₂)) (hS : ∀ x ∈ S, ∀ y ∈ S, prodB b₁ b₂ x y = 1)
    (N : ℕ) (hSN : N * D ≤ (subF S).card) (hD : 0 < D) :
    N ^ 8 ≤ 2 ^ (4 * f + 5 * m) := by
  have h3 := (Nat.pow_le_pow_left hSN 2).trans (sq_card_le_prod h₁ h₂ S hS)
  rw [hF, hrad, mul_one] at h3
  set P₂ := Fintype.card X₂ * (radF b₂).card
  have h4 : N ^ 8 * D ^ 8 ≤ 2 ^ (4 * f + 5 * m) * D ^ 8 := by
    calc N ^ 8 * D ^ 8 = ((N * D) ^ 2) ^ 4 := by ring
      _ ≤ (2 ^ f * D * P₂) ^ 4 := Nat.pow_le_pow_left h3 4
      _ = 2 ^ (4 * f) * D ^ 4 * P₂ ^ 4 := by ring
      _ ≤ 2 ^ (4 * f) * D ^ 4 * (2 ^ (5 * m) * D ^ 4) := Nat.mul_le_mul_left _ hM
      _ = 2 ^ (4 * f + 5 * m) * D ^ 8 := by ring
  exact Nat.le_of_mul_le_mul_right h4 (pow_pos hD 8)

/-- **Toral pieces satisfy `L_rel`.**  For the toral anomaly module of an even lattice of rank
`n` (`|X| = 2^n |D|`, `rad = 0`, see the report) `L_rel` holds with slack `2^n`. -/
theorem toral_Lrel (n D : ℕ) : (2 ^ n * D * 1) ^ 4 ≤ 2 ^ (5 * n) * D ^ 4 := by
  have : (2 ^ n * D * 1) ^ 4 = 2 ^ (4 * n) * D ^ 4 := by ring
  rw [this]
  exact Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by norm_num) (by omega))

end Product

/-! ## §3 Rank counting across a decomposition cannot prove L (kernel-checked `E₈` data)

`E₈ = D₈ ∪ (D₈ + (½)⁸)`; vectors are stored doubled (integer coordinates), so the inner
product of two stored vectors is `dot / 4`.  `K` is spanned by the toral classes of
`2e₁, e₁+e₂+e₃+e₄, e₁+e₂+e₅+e₆, e₁+e₃+e₅+e₇`.  The sublattice `A₁ ⊕ E₇` is spanned by the
highest root `e₇ + e₈` and the Bourbaki simple roots `α₁, …, α₇`. -/

/-- Doubled coordinates of the four generators of `K`. -/
def kGen : Fin 4 → Fin 8 → ℤ :=
  ![![4, 0, 0, 0, 0, 0, 0, 0], ![2, 2, 2, 2, 0, 0, 0, 0], ![2, 2, 0, 0, 2, 2, 0, 0],
    ![2, 0, 2, 0, 2, 0, 2, 0]]

/-- Doubled coordinates of the Bourbaki simple roots `α₁, …, α₈` of `E₈`. -/
def e8Simple : Fin 8 → Fin 8 → ℤ :=
  ![![1, -1, -1, -1, -1, -1, -1, 1], ![2, 2, 0, 0, 0, 0, 0, 0], ![-2, 2, 0, 0, 0, 0, 0, 0],
    ![0, -2, 2, 0, 0, 0, 0, 0], ![0, 0, -2, 2, 0, 0, 0, 0], ![0, 0, 0, -2, 2, 0, 0, 0],
    ![0, 0, 0, 0, -2, 2, 0, 0], ![0, 0, 0, 0, 0, -2, 2, 0]]

/-- Doubled coordinates of the highest root `e₇ + e₈` (it spans the `A₁` summand). -/
def e8Highest : Fin 8 → ℤ := ![0, 0, 0, 0, 0, 0, 2, 2]

/-- Four times the inner product (doubled coordinates). -/
def dot4 (x y : Fin 8 → ℤ) : ℤ := ∑ i, x i * y i

/-- `K` is totally singular: every generator has norm `≡ 0 (mod 4)` and the generators are
pairwise even (so every toral element of `K` is type zero). -/
theorem kGen_singular :
    (∀ i, (dot4 (kGen i) (kGen i) / 4) % 4 = 0 ∧ dot4 (kGen i) (kGen i) % 4 = 0) ∧
    (∀ i j, (dot4 (kGen i) (kGen j) / 4) % 2 = 0 ∧ dot4 (kGen i) (kGen j) % 4 = 0) := by
  decide +kernel

/-- The `E₇` restriction of `K` is faithful: the `4 × 4` minor of the mod-2 pairing matrix of
`K` against `α₁, α₂, α₄, α₆` (all in `E₇`) has odd determinant.  Together with `θ` this gives a
restricted rank `5` on `E₇`. -/
theorem kGen_E7_faithful :
    (Matrix.det (Matrix.of fun i j : Fin 4 =>
      ((dot4 (kGen i) (e8Simple (![0, 1, 3, 5] j)) / 4 : ℤ) : ZMod 2))) = 1 := by
  decide +kernel

/-- The `A₁` restriction of `K` is non-trivial: the generator `e₁+e₃+e₅+e₇` has odd inner
product `1` with the highest root `e₇ + e₈`.  Together with `θ` this gives a restricted rank `2`
on `A₁`. -/
theorem kGen_A1_nontrivial : dot4 (kGen 3) e8Highest / 4 = 1 := by
  decide +kernel

/-- **Rank counting fails at `E₈ ⊇ A₁ ⊕ E₇`.**  With `r = 5`, `(r₁, n₁) = (2, 1)`,
`(r₂, n₂) = (5, 7)`: any relative bound `8 r_i ≤ 5 n_i + p_i` valid for these restricted
actions has `p₁ + p₂ ≥ 16`, so rank counting `r ≤ r₁ + r₂ + κ` can only give
`8 r ≤ 40 + 16 + 8κ`, never `8 r ≤ 40`. -/
theorem rank_counting_nogo (p₁ p₂ : ℤ) (h₁ : 8 * 2 ≤ 5 * 1 + p₁) (h₂ : 8 * 5 ≤ 5 * 7 + p₂) :
    16 ≤ p₁ + p₂ ∧ 5 * 8 < 8 * (2 + 5 : ℤ) := by
  constructor <;> omega

end B905.LatticeL.R55
