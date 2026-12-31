# Previously reported calculations for testset 4

## Case 401: kagome exchange and scalar chirality

[Bauer et al., arXiv:1401.3017](https://arxiv.org/pdf/1401.3017),
main Figs. 3-4/Eq. (5), Methods and Appendix B, separates these paths:

| Method | Geometry and size | Retained bond | Result |
| --- | --- | --- | --- |
| ED | Finite tori, up to 36 sites | Not applicable | Spectra/gaps; no reported ED modular extraction. |
| Finite DMRG with selected ED checks | Fig. 7: XT4-2 and XT6-3 tori, 30 and 36 sites, scanned in theta | Up to M=4000 for finite DMRG | Appendix B states that most torus energies use DMRG, with ED ground-energy checks within 1% at selected theta values. These comparison curves are not uniformly ED data. |
| Finite DMRG | XC4-0 cylinders up to 100 sites; separate open strips in Fig. 3(b,c) | Up to M=4000 overall; M=3600 for Fig. 3 | Spin gap and edge-entropy central charge near 1. |
| iDMRG | Infinite XC8-4 and XC12-6 cylinders | Up to M=4096, U(1) states | Anyonic sectors and chiral ES. |
| iDMRG-derived modular overlaps | Finite XT8-4 torus, 48 sites, theta=0.05 pi, constructed from infinite-cylinder MPS | Same iDMRG path; no independent finite-DMRG bond schedule | S and T from 60-degree rotation overlaps, evaluated with 200000 Monte Carlo samples. |

The S matrix is close to the semion Hadamard form; T gives relative spin near
i and central charge about 0.988. The total quantum dimension inferred from S
is about sqrt(2)/0.996, not an independent TEE subtraction measurement.

The finite torus used for the overlap does not turn the preceding iDMRG
calculation into finite DMRG. This is the reason for moving this case from
set 2 to set 4. It does not prove finite ED/DMRG could never extract its data.
The [database records](../literature-assets/INDEX.md#case-401) further separate
the theta=pi/2 gap/edge studies from the theta=0.05pi modular example.
