# Previously reported calculations for testset 3

Both cases use finite, lowest-band-projected **ED**, not finite DMRG or iDMRG.
An infinite band-gap approximation is unrelated to infinite-cylinder DMRG.
Bond dimension is not applicable. The single-particle band retains one orbital
per unit cell; physical-site counts below describe the lattice before projection.

| Case | Published sizes | Extracted evidence and limitations |
| --- | --- | --- |
| 301: projected kagome fermion, filling 1/3 | N=8,10,12 particles on 6 x 4, 6 x 5, 6 x 6 cells: 24,30,36 projected orbitals, corresponding to 72,90,108 physical sites. | Threefold manifold, gap scaling, flux spectral flow (N=10), PES (N=12; trace out 7 particles). Finite extrapolated gap is reported. No TEE/MES/S/T extraction. |
| 302: projected honeycomb fermion, filling 1/3 | N=8,10,12 on the same cell grids: 24,30,36 orbitals, corresponding to 48,60,72 physical sites. | Threefold manifold, spectral flow, quasihole counting and PES (N=12; trace out 8 particles). The paper cautions that the gap does not appear to remain open in the thermodynamic limit for its studied parameters. No TEE/MES/S/T extraction. |

Source: [Wu, Bernevig and Regnault, PRB 85, 075116](https://arxiv.org/pdf/1111.1172),
Section II/Figs. 2-7 for honeycomb and Section IV/Figs. 22-25 for kagome.
The three cell grids listed above are the displayed spectrum examples.
Gap-scaling Figs. 3 and 23 also use aspect-ratio families Ny=3,4,5,6 with
Nx=3N/Ny; their full point lists have not been digitized here. See the
[scoped database records](../literature-assets/INDEX.md#case-301) for separate
spectrum, flux, PES and gap-study attributions.
The reported honeycomb limitation must accompany any use of that reference;
a catalog phase label does not override it. A particle entanglement spectrum
does not supply real-space TEE. See [input preparation](README.md) for the
still-pending projected Hamiltonians and physical conditions.
