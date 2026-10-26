# Numerical testset 5: selected SU(2)-DMRG capability studies

This evaluator set retains benchmarks explicitly deferred because the
reference calculation uses non-Abelian SU(2) DMRG beyond the current numerical
backend. Native SU(2) DMRG development and this set's qualification are future
capability work, excluded from both the first-release development plan and
acceptance under the [testset-1/2 scope](../../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).
It does not implement that backend, forbid ED or U(1) DMRG, or automatically
reclassify other entries whose papers use SU(2).

| Case | Physical model and input | Reference | Current scope |
| --- | --- | --- | --- |
| case-501 | Spin-1/2 triangular J1-J2-Jchi, J1=1, J2=0.1, Jchi=0.2; clockwise up/down triangles; unrestricted physical magnetization | [Gong et al., PRB 96, 075116 (2017), Eq. (1)](https://arxiv.org/pdf/1705.00510) | Prepared finite contract, moved unchanged from set-2/case-209. Reference finite SU(2) DMRG supplies sector/ES/gap evidence, without extracted S/T. |
| case-502 | Spin-1/2 kagome J1-J2-J3, J1=1, J2=J3=0.5; same-hexagon J3; unrestricted physical magnetization | [Gong, Zhu and Sheng, Scientific Reports 4, 6317 (2014), Eq. (1)](https://arxiv.org/pdf/1312.4519v2) | Prepared finite contract, moved unchanged from historical set-2/case-211-A. Reference finite SU(2) DMRG supplies ES/entropy and separate U(1) DMRG supplies flux-pump evidence. No S/T is reported at this point. |
| case-503 | Spin-1/2 square J1-J2-Jchi, J1=1, J2=0, Jchi=1; four clockwise triangles per plaquette; unrestricted physical magnetization | [Zhang et al., PRB 109, 125146 (2024), Eq. (1)](https://arxiv.org/pdf/2401.07461v2) | Prepared finite contract, moved unchanged from set-2/case-208-B. Reference finite SU(2) DMRG supplies gap/TEE/ES and separate U(1) iDMRG supplies flux-pump evidence. No S/T extraction is reported. |

[cases.json](cases.json) is the ordinary physical-input manifest. The
Hamiltonian and conditions are byte-for-byte unchanged. New studies use the
standard lattice-contract preparation boundary; model names, literature,
expected phases and successful parameter recipes stay outside blind inputs.
The [literature table](literature.md) retains methods, sizes, symmetry and
observable attribution. No new runtime mode or case-specific policy is added.

Historical triangular studies retain case-006 or case-209; kagome studies
retain case-211-A, and square-spin studies retain case-005 or case-208-B at
their producing source.
The completed nineteen-input campaign's triangular study and its later finite
U(1) continuations belong to this model, not the renumbered set-2/case-209
ring-exchange model. The historical kagome A inquiry belongs to case-502,
while the B ED reference remains set-2/case-210. Use the [identifier mapping](../README.md#current-and-historical-identifiers).
The square-spin relocation on 2026-10-26 reduces the current first-release
scope to sixteen inputs; the completed seventeen-input receiving remains a
historical package with its explicit feedback-assisted 208-B outcome. The
ongoing 32-spin ED study keeps its original question and evidence as deferred
503 research. Relocation neither resolves existing uncertainties nor changes
any earlier scientific assessment.

Post-first-release work should qualify a transferable capability with a stated scientific
question. SU(2)-multiplet support would require separate backend selection and
validation. The absence of that optimization is not proof that the Hamiltonian
cannot be studied correctly with finite ED or U(1) DMRG. ES remains optional
auxiliary evidence, not a new generic topological-data target.
