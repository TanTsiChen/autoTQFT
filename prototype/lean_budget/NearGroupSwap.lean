import NearGroupSystem

/-!
# The recoupling system alone does not bound `κ`: the swap solution

`NGRecouplingSystem G J κ` (`NearGroupSystem.lean`) records the block `F = (P Q; R L)`, its full
inverse, the mixed matrix `U(g)` and the all-`ρ` pentagon (19)+(20). It does **not** record the
rigidity (unit-channel) equations.

**Theorem** (`NGRecouplingSystem.swap`). For every finite `G`, every index set `J` with
`|J| = κ`, and every family `U` with `U(1)` scalar and `tr U(g) = 0` for `g ≠ 1` (for instance the
regular shift of the Heisenberg form, `T ≅ ℂ^G ⊗ E`, with any `dim E`), the data

* `L_{αβ;ij} = δ_{αj} δ_{βi}` (the flip of `T ⊗ T`), `L' = L`,
* `P = P' = 1`, `Q = R = Q' = R' = 0`

form a solution of `NGRecouplingSystem G J κ`.

Consequently the statement "`NGRecouplingSystem` with `dim E ≥ 3` and `d` irrational is empty"
is **false as formalized**: some equation that involves the group channels non-trivially has to
be added. The equations that rule out this solution are the rigidity equations: in a genuine
near-group category the unit-channel entries `Q_{1;ij}` form a non-degenerate pairing on `T`
(they are the Frobenius rotation `T → Hom(ρ ⊗ ρ, ρ)`), so `Q ≠ 0`. See
`NearGroupRigid.lean` for the extended system.
-/

noncomputable section

namespace AutoTQFT

namespace NGRecouplingSystem

open Finset

variable {G J : Type} [Fintype G] [DecidableEq G] [Fintype J] [DecidableEq J]

/-- **The swap solution** of the recoupling system (necessary conditions only), for every `κ`
and every admissible `U`. -/
def swap (κ : ℕ) (hJ : Fintype.card J = κ) (one : G) (U : G → J → J → ℂ) (c : ℂ)
    (hU1 : ∀ w l, U one w l = c⁻¹ * if l = w then 1 else 0)
    (hUtr : ∀ g, g ≠ one → ∑ w, U g w w = 0) : NGRecouplingSystem G J κ where
  one := one
  Lm a b i j := if a = j ∧ b = i then 1 else 0
  Qm _ _ _ := 0
  Rm _ _ _ := 0
  Pm g g' := if g = g' then 1 else 0
  Li a b i j := if a = j ∧ b = i then 1 else 0
  Qi _ _ _ := 0
  Ri _ _ _ := 0
  Pi g g' := if g = g' then 1 else 0
  U := U
  c := c
  card_J := hJ
  U_one := hU1
  trace_U := hUtr
  inv_mul_LL i j i' j' := by
    simp only [sum_const_zero, zero_add, mul_ite, mul_one, mul_zero]
    rw [Finset.sum_eq_single j (fun a _ ha => by simp [ha]) (by simp)]
    rw [Finset.sum_eq_single i (fun b _ hb => by simp [hb]) (by simp)]
    by_cases h1 : i = i' <;> by_cases h2 : j = j' <;> simp [h1, h2, eq_comm]
  inv_mul_GL i j k := by simp
  inv_mul_LG g' i j := by simp
  inv_mul_GG g' k := by
    simp only [mul_zero, sum_const_zero, add_zero, mul_ite, mul_one]
    rw [Finset.sum_eq_single g' (fun g _ hg => by simp [hg]) (by simp)]
    simp [eq_comm]
  mul_inv_LL a b a' b' := by
    simp only [sum_const_zero, zero_add, mul_ite, mul_one, mul_zero]
    rw [Finset.sum_eq_single b (fun i _ hi => by simp [hi]) (by simp)]
    rw [Finset.sum_eq_single a (fun j _ hj => by simp [hj]) (by simp)]
    by_cases h1 : a = a' <;> by_cases h2 : b = b' <;> simp [h1, h2, eq_comm]
  mul_inv_GL a b k := by simp
  mul_inv_LG g' a b := by simp
  mul_inv_GG g' k := by
    simp only [mul_zero, sum_const_zero, add_zero, mul_ite, mul_one]
    rw [Finset.sum_eq_single g' (fun g _ hg => by simp [hg]) (by simp)]
    simp [eq_comm]
  pentagon i j l u v w := by
    simp only [zero_mul, mul_zero, sum_const_zero, add_zero, mul_ite, mul_one]
    rw [Finset.sum_eq_single j (fun a _ ha => by simp [ha]) (by simp)]
    rw [Finset.sum_eq_single i (fun b _ hb => by simp [hb]) (by simp)]
    rw [Finset.sum_eq_single l (fun e _ he => by simp [he]) (by simp)]
    rw [Finset.sum_eq_single j (fun b _ hb => by simp [hb]) (by simp)]
    by_cases h1 : u = l <;> by_cases h2 : v = j <;> by_cases h3 : w = i <;>
      simp [h1, h2, h3]

/-- **The recoupling system is inhabited for every `G` and every `κ`** (as soon as the
constraints on `U` alone can be met, e.g. `G` trivial, or `U` the regular shift). -/
theorem nonempty_of_U (κ : ℕ) (hJ : Fintype.card J = κ) (one : G) (U : G → J → J → ℂ) (c : ℂ)
    (hU1 : ∀ w l, U one w l = c⁻¹ * if l = w then 1 else 0)
    (hUtr : ∀ g, g ≠ one → ∑ w, U g w w = 0) : Nonempty (NGRecouplingSystem G J κ) :=
  ⟨swap κ hJ one U c hU1 hUtr⟩

end NGRecouplingSystem

/-- **The swap solution in Heisenberg form.** For every finite group `G` and every `k`, with
`J = G × Fin k` and `U(g)` the regular shift `(x, r) ↦ (x g, r)` on `T ≅ ℂ^G ⊗ ℂ^k`, the
recoupling system `NGRecouplingSystem G (G × Fin k) (|G| k)` is inhabited. In particular the
system alone does not exclude `dim E = k ≥ 3`. -/
theorem NGRecouplingSystem.nonempty_heisenberg (G : Type) [Group G] [Fintype G] [DecidableEq G]
    (k : ℕ) : Nonempty (NGRecouplingSystem G (G × Fin k) (Fintype.card G * k)) := by
  refine NGRecouplingSystem.nonempty_of_U _ (by simp) 1
    (fun g w l => if w.2 = l.2 ∧ w.1 * g = l.1 then 1 else 0) 1 ?_ ?_
  · intro w l
    simp only [mul_one, inv_one, one_mul]
    by_cases h : l = w
    · subst h; simp
    · have h' : ¬(w.2 = l.2 ∧ w.1 = l.1) := fun ⟨h1, h2⟩ => h (Prod.ext h2.symm h1.symm)
      simp only [h', h, ite_false]
  · intro g hg
    refine Finset.sum_eq_zero fun w _ => ?_
    have h' : ¬(w.1 * g = w.1) := fun h2 => hg (by simpa using h2)
    simp [h']

end AutoTQFT
