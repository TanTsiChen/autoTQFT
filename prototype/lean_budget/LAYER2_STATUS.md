# Layer 2 status (`CentreLayer2.lean`)

## Proved (no `sorry`; axioms: `propext`, `Classical.choice`, `Quot.sound`)

| Target | Where the work is |
| --- | --- |
| `fsEndLinear` (additivity and `ℂ`-linearity of `E^{(n+1)}`) | inline in `CentreLayer2.lean` |
| `fsInd_unit` | `FSRotation.lean` (`nsRot_whiskerLeft`, `nsRot_unit_vec`), induction on `n` inline |
| `fsInd_one` | dimension count (`Hom(𝟙, S i ⊗ 𝟙) = 0` for `i ≠ unit`), `FSLinAlg.lean` |
| `fsInd_two_not_selfDual` | dimension count via `E.mult` and `R.pairing` |
| `fsInd_two_selfDual` | `FSRotation.lean` (`nsEnd_two_coev`, `rightMate_piv_twice`) |
| `twistMor_scalar` | `CentrePivotal.lean` (the pivotal structure lifts to the centre) |

Key facts behind the proofs:

* `nsRot` in `FSRotation.lean` has the same body as `fsRot` (they agree by `rfl`).
  - It is natural in the second tensor factor.
  - The rotation of `η_V ≫ V ◁ ψ` is `η_V ≫ V ◁ (ψᘁ ≫ (piv V)⁻¹)`.
  - So on `Hom(𝟙, V ⊗ V)` we get `E^{(2)} ∘ E^{(2)} = id`. This uses naturality of `piv` and
    `piv Vᘁ = ((piv V)⁻¹)ᘁ`.
  - A vector `a : 𝟙 ⟶ V` is fixed by the rotation. This uses the unit axiom of the pivotal
    structure.
* `CentrePivotal.lean` contains the following:
  - `rdBraid_rightDual`: the dual half-braiding at `Vᘁ` is the conjugated right mate of `β_V`.
  - Applying it twice gives `rdBraid_doubleDual`.
  - Combined with naturality and the tensor axiom of `piv`, this gives `piv_comm_rdBraid`:
    `piv X` is a morphism of the centre `Z ⟶ Zᘁᘁ`.
  - Hence `twistMor Z` is the underlying morphism of an endomorphism of `Z` in the centre
    (`twistCentre`, `twistCentre_f`), and Schur's lemma applies.

## `ns_formula` and layer 2b (now proved)

`ns_formula` (in `CentreLayer2.lean`) is proved from the pieces in `CentreLayer2b.lean`;
all three of those are proved, and every declaration depends only on `propext`,
`Classical.choice` and `Quot.sound`.

| Target | Where the work is |
| --- | --- |
| `ns_trace` | `InducedTrace.lean`, `InducedTwist.lean`, `InducedTwistPow.lean`, `NSTrace.lean` |
| `twist_root_of_unity` (Vafa) | `CentreVafa.lean`, `CentreVafa2.lean`, `VafaAbstract.lean` |
| `centre_modular` (Müger) | `CentreSMatrix.lean`, `CentreProj.lean`, `CentreModular.lean` |

### How `centre_modular` is proved

* **Monodromy scalars** (`CentreSMatrix.lean`). The right partial trace over `W` of the monodromy
  `β_{W,Z} ∘ β_{Z,W}` is a morphism of the centre (`ptrC`). So for a simple `Z` it is a scalar
  `om Z W`, and `s(Z, W) = om Z W · dim Z`. The scalar is multiplicative in `W` (hexagon axiom plus
  partial trace over a tensor product) and additive over a decomposition of `W` into simples.
  The S-matrix is symmetric by cyclicity of the trace.
* **Projection formula** (`CentreProj.lean`).
  - The component of the half-braiding of `I V` between the unit summands is given by the
    unit-isotypic frame of the other object (`K_formula`).
  - The trace formula for induced endomorphisms then gives `s(Z, I V) = dim C · Tr(f_V(Z))`
    (`sE_ind`). Here `f_V(Z)` pulls the unit-isotypic part of `F Z` across `V` with the
    half-braiding of `Z`.
  - The averaging map `b ↦ (dim C)⁻¹ · (unit ≫ I(b) ≫ counit)` on `Hom(F Z, 𝟙)` is a projection
    onto the morphisms of the centre `Z ⟶ 𝟙`. Its trace computed in a frame equals
    `(dim C)⁻¹ ∑ᵢ dᵢ Tr(f_{Sᵢ}(Z))`.
  - Together: `∑ᵢ dᵢ s(Z, I Sᵢ) = (dim C)² · dim Hom(Z, 𝟙)` (`sum_sE_ind`).
* **Orthogonality** (`CentreModular.lean`).
  - Since `∑ᵢ dᵢ [I Sᵢ : Z_k] = d_k`, we get `∑_k d_k s(Z_p, Z_k) = (dim C)² δ_{p,𝟙}`.
  - With multiplicativity, additivity and symmetry this gives `S · S' = (dim C)² · 1`, where
    `S'_{km} = s(Z_k, ᘁZ_m)`.
  - So `det S ≠ 0`.
