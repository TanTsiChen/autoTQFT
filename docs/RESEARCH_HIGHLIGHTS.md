# Research highlights

[autoTQFT](../README.md) · [Contents](README.md)

[Category research](#category-research) · [Lattice research](#lattice-research) · [Numerical agent results](numerics/benchmark-results.md) · [Research reports](reports/README.md)

## Category research

<a id="fusion-categories-and-quantum-computation"></a>
<a id="fusion-category-search"></a>

<a id="finding-and-verifying-a-rank-six-fusion-category"></a>

### From a rank-six fusion category to universal quantum computation

The agent **resolved a categorification problem** for the [fusion rules *R*′(4) proposed by Meng and Yu](https://arxiv.org/abs/2608.06064), with six simple objects. The maximum fusion multiplicity is four.

The four invertible simple objects form the group ℤ₂ × ℤ₂ under fusion. The agent used this structure to [solve the pentagon equations in stages](agents/workflow.md#from-fusion-rules-to-a-category). An independent verifier checked the complete fusion data in exact arithmetic.

<p align="center">
  <a href="assets/category-search.png"><img src="assets/category-search.png" width="808" alt="From proposed rank-six fusion rules to exact verification of the full fusion data."></a>
</p>

<a id="topological-orders-and-quantum-computation-by-braiding"></a>

The first solution was nonunitary. Applying the Galois automorphism *w* ↦ *w*⁵ to the *F*-symbols, with *w* = exp(π<i>i</i>/12), gave a unitary category 𝒞ᵤ with the same fusion rules. Neither category admits a braiding. The agent constructed the Drinfeld centre of 𝒞ᵤ, a braided category with 52 simple objects, and obtained the factorization

<p align="center"><i>Z</i>(𝒞ᵤ) ≃ ℬ ⊠ U(1)₂.</p>

The factor ℬ describes a bosonic order. Condensing an Abelian fermion in ℬ gives the associated fermionic order ℱ, with the local fermion counted separately from the vacuum.

| Order | Anyon types | Non-Abelian types |
| --- | :---: | :---: |
| Bosonic ℬ | 26 | 24 |
| Fermionic ℱ | 16 | 14 |

In either theory, **every non-Abelian anyon type** supports a qutrit encoding for universal quantum computation by braiding, under the stated assumptions on preparation and readout.

<p align="center">
  <a href="assets/braiding-qutrits.png"><img src="assets/braiding-qutrits.png" width="808" alt="From the rank-six category to bosonic and fermionic orders, qutrit encoding and braiding operations."></a>
</p>

Three anyons of type *a* with total charge *c* encode one qutrit. The three possible fusion outcomes of the first pair label the logical states. In the [two-qutrit diagram](assets/qutrits.png), the crossing exchanges one anyon from each group. It is one step in a braid approximating an entangling gate.

For any other non-Abelian type, the [grouped encoding](https://github.com/TanTsiChen/autoTQFT/blob/9a4897e510e7eabbe6456d7e162589ec47571070/docs/reports/grouped-encodings-2026-12-22.md) replaces each *a* by a group of identical anyons prepared in a fixed fusion channel with total charge *a*. Braiding the groups as a whole gives the same logical operations.

[Rank-six category data and verification scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/manuscript-categories.md) · [Category research timeline](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/category-timeline.md)

[Rank-26 braiding calculation](reports/exact-braid-capability-2026-11-09.md#rank-26-receiving) · [Qutrit encoding and physical assumptions](reports/rank26-physical-capability-certificate-2026-11-10.md#precise-physical-statement)

## Lattice research

### Chiral Fibonacci order in a spin bilayer

The [search for interlayer couplings](agents/workflow.md#from-a-target-to-a-lattice-model) aimed to pair an anti-semion in a spin-3/2 layer with a semion in a spin-1/2 layer. Condensing this bosonic pair would leave the Fibonacci anyon as the only nontrivial deconfined excitation.

The search led to a bilayer model with **plaquette exchange**. The interaction couples the total spins of opposing plaquettes. On a 3 × 3 torus, two low-lying singlets and the modular *S* matrix provide **finite-size evidence for Fibonacci order**. The phase in the thermodynamic limit remains open.

<p align="center">
  <a href="assets/fibonacci-bilayer.png"><img src="assets/fibonacci-bilayer.png" width="808" alt="Fibonacci bilayer, plaquette interaction, proposed semion condensation and momentum-resolved spectrum."></a>
</p>

The nearest-neighbour exchange in each layer sets the energy unit. At interlayer coupling λ = 0.9, the agent estimated *S* from the overlaps of minimally entangled states for two perpendicular cuts.

| Observation on the 3 × 3 torus | Result at λ = 0.9 |
| --- | --- |
| Two lowest singlets | Splitting ≈ 0.015 and gap to the next excitation ≈ 0.089 |
| Modular *S* | Relative Frobenius difference ≈ 0.053 from the Fibonacci prediction |
| Topological spin from three cuts | Unresolved |

At λ = 1 the relative difference in *S* was about 0.075. At λ = 0.8 it was again about 0.053. Reducing the coupling further brought the two levels closer together relative to the gap but worsened the agreement in *S*.

[Fibonacci bilayer data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/fibonacci-bilayer-v1.md) · [Fibonacci coupling proposals](lattice/search.md#the-fibonacci-bilayer)

### Semion signatures on the honeycomb lattice

<a href="assets/honeycomb-light.svg"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/honeycomb-dark.svg"><img align="right" alt="A patch of the spin-1 honeycomb lattice" src="assets/honeycomb-light.svg" width="104"></picture></a>

The initial target was non-Abelian SU(2)₂ order in a spin-1 model. On finite tori, two nearly degenerate states and their entanglement instead gave **signatures of Abelian semion order**. The 24-site modular data leave both semion and anti-semion order possible. On 32 sites, local bond measurements still distinguish the two states, leaving the possibility of nematic order open.

<p align="center">
  <a href="../examples/h47-spin1-honeycomb/figures/finite-results.png"><img src="../examples/h47-spin1-honeycomb/figures/finite-results.png" width="694" alt="Finite-size spectra and entanglement results for the spin-1 honeycomb model."></a>
</p>

[Spin-1 honeycomb data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/spin1-honeycomb-semion-v1.md) · [Spin-1 honeycomb results](../examples/h47-spin1-honeycomb/README.md)


### Two species of bosons on rotated square lattices

The two species share only one site in five on their respective lattices. Can repulsion at these sparse contacts produce a joint Hall state? The three low-lying states and the Hall response to boundary twists are consistent with a Halperin (221) state. On an oblique 108-site torus, a three-cut estimate of *S* differed from the SU(3)₁ prediction by 0.00660 in relative Frobenius norm. The largest system contained six particles. The topological spins remain unresolved.

[Two-species model, numerical data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-model-data-v1/data/manuscript-models/two-species-boson-v1.md)
