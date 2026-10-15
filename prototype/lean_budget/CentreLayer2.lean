import CentreLayer2Core
import CentreLayer2b

/-!
# Layer 2: Ng–Schauenburg Thm 4.1

The declarations of layer 2 are in `CentreLayer2Core.lean` (unchanged). `ns_formula` is
proved here from the three pieces of `CentreLayer2b.lean`: the trace formula `ns_trace` and
Vafa's theorem `twist_root_of_unity`, with the list of simples from `centre_finite_simples`,
the scalars from `twistMor_scalar` and `M` the product of the orders.
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- **Ng–Schauenburg Thm 4.1 with twists of finite order.** For a complete irredundant list
`Zs` of simple objects of the centre with twist scalars `θ`, the twists are `M`-th roots of
unity for some `M ≠ 0`, and for all `j` and `i`
`dim C · ν_j(S i) = ∑_Z θ_Z^j · dim F(Z) · [F(Z) : S i]`, where `[F(Z) : S l]` is
`dim Hom(S l, F Z)` and `dim F(Z) = ∑_l dimS l · [F(Z) : S l]`. -/
theorem ns_formula :
    ∃ (n : ℕ) (Zs : Fin n → Center E.C) (θ : Fin n → ℂ) (M : ℕ),
      M ≠ 0 ∧ (∀ k, Simple (Zs k)) ∧ (∀ k l, Nonempty (Zs k ≅ Zs l) → k = l) ∧
      (∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) ∧
      (∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) ∧ (∀ k, θ k ^ M = 1) ∧
      ∀ (j : ℕ) (i : ι), (∑ l, E.dimS l ^ 2) * E.fsInd j i =
        ∑ k, θ k ^ j *
          (∑ l, E.dimS l * (Module.finrank ℂ (E.S l ⟶ (Zs k).1) : ℂ)) *
            (Module.finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ) := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  choose θ hθ using fun k => E.twistMor_scalar (Zs k) (hsimple k)
  choose Mk hMk0 hMk using fun k => E.twist_root_of_unity (Zs k) (hsimple k) (θ k) (hθ k)
  refine ⟨n, Zs, θ, ∏ k, Mk k, Finset.prod_ne_zero_iff.mpr fun k _ => hMk0 k, hsimple, hirr,
    hcomplete, hθ, fun k => ?_, fun j i => E.ns_trace n Zs θ hsimple hirr hcomplete hθ j i⟩
  obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem Mk (Finset.mem_univ k)
  rw [ht, pow_mul, hMk k, one_pow]

end SphericalRealization

end AutoTQFT
