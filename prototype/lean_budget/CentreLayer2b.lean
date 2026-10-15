import CentreLayer2Core
import NSTrace
import CentreVafa2
import CentreModular

/-!
# Layer 2b: the pieces of Ng–Schauenburg Thm 4.1

`ns_formula` (in `CentreLayer2.lean`) combines three results, stated here separately:

1. `ns_trace`: the Ng–Schauenburg trace formula for any complete irredundant list of
   simple objects of the centre with twist scalars (no finiteness of the twist order);
2. `centre_modular`: Müger's theorem that the centre is modular, i.e. the S-matrix
   `s_{kl} = tr(β_{Z_l,Z_k} ∘ β_{Z_k,Z_l})` of a complete irredundant list of simples is
   invertible;
3. `twist_root_of_unity`: Vafa's theorem (Anderson–Moore, Etingof), every twist scalar of a
   simple object of the centre is a root of unity.

Then `ns_formula` follows: take the list from `centre_finite_simples`, the scalars from
`twistMor_scalar`, and `M` the product (or lcm) of the orders.

References: Ng–Schauenburg, *Frobenius–Schur indicators and exponents of spherical
categories*, Thm 4.1 and §5; Müger, *From subfactors to categories and topology II*,
Thm 1.2; Bakalov–Kirillov, *Lectures on tensor categories and modular functors*, Thm 3.1.19
(Vafa); Etingof, *On Vafa's theorem for tensor categories*.
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- The (unnormalized) S-matrix entry of two objects of the centre: the trace in `C` of the
monodromy `β_{Z',Z} ∘ β_{Z,Z'}`. -/
noncomputable def sEntry (Z Z' : Center E.C) : ℂ :=
  E.sc (trR ((β_ Z Z').hom.f ≫ (β_ Z' Z).hom.f))

/-- **Ng–Schauenburg trace formula** (Thm 4.1 without finiteness of the twist order). -/
theorem ns_trace (n : ℕ) (Zs : Fin n → Center E.C) (θ : Fin n → ℂ)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k))
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (j : ℕ) (i : ι) :
    (∑ l, E.dimS l ^ 2) * E.fsInd j i =
      ∑ k, θ k ^ j *
        (∑ l, E.dimS l * (Module.finrank ℂ (E.S l ⟶ (Zs k).1) : ℂ)) *
          (Module.finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ) :=
  E.ns_trace' n Zs θ hsimple hirr hcomplete hθ j i

/-- **Müger's theorem**: the centre is modular, the S-matrix of a complete irredundant list
of simples is invertible. -/
theorem centre_modular (n : ℕ) (Zs : Fin n → Center E.C)
    (hsimple : ∀ k, Simple (Zs k)) (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) :
    (Matrix.of fun k l => E.sEntry (Zs k) (Zs l)).det ≠ 0 :=
  E.centre_modular' n Zs hsimple hirr hcomplete

/-- **Vafa's theorem**: the twist scalar of a simple object of the centre is a root of
unity. -/
theorem twist_root_of_unity (Z : Center E.C) (hZ : Simple Z) (c : ℂ)
    (hc : twistMor Z = c • 𝟙 Z.1) : ∃ M : ℕ, M ≠ 0 ∧ c ^ M = 1 :=
  E.twist_root_of_unity' Z hZ c hc

end SphericalRealization

end AutoTQFT
