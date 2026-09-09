# Target predictions, physical models and numerical observations

**Date:** 2026-09-07  
**Scope:** an extension of the development target/request example and its
observable review agenda; no numerical topological measurement

## Responsibility boundary

The [lattice contract](../design/lattice-model-contract-draft.md) continues to
define the physical model alone. Complete category data, its selected TQFT
interpretation and predicted universal quantities belong to the target input.
Numerical requests define measurements and their additional physical inputs;
evidence assessment compares the returned observations with separately bound
predictions. Showing these inputs in one study document does not merge their
contracts or make expected answers numerical inputs.

The [generated walkthrough](../design/examples/pointed-target-study.md)
makes this distinction explicit. Its physical model JSON and generated model
view are byte-identical to the preceding handoff. No interpreter, numerical
solver, category reader or canonical category record changed in this extension.

## Entropy prediction and conditional request

The bounded pointed-target exporter derives `D=sqrt(sum_a d_a^2)` from the
interpreted anyons and exports exact `gamma=ln(D)` in nats. The target record
states the entropy sign, ground-state/region conditions and inference scope.
The logarithm record belongs to the target example; it does not extend the
Hamiltonian scalar language. Both reviewed targets have four unit quantum
dimensions, so both predict `gamma=ln(2)`, despite different twists. These
dimensions describe the output TQFT, not its smaller construction input.
The entropy relation follows
[Kitaev and Preskill](https://arxiv.org/abs/hep-th/0510092v2).

The separate [request](../design/examples/pointed-target-study-request.json)
now has a conditional entropy branch depending on retained screening data,
independently of modular/anyon discrimination. Estimator choice, explicit
regions and unions, state/sector definition, scale separation and uncertainty
controls remain missing. No suitable entropy regions are fabricated for the
tiny source-action instances. A missing S/T method does not invalidate a
different applicable observation; equally, access to eigenvectors alone does
not establish an asymptotic TEE estimate.

The [active observation inventory](../design/lattice-contract-consumer-requirements.md#tee-prediction-and-measurement-are-separate-inputs)
states the disk subtraction convention, conditional cylinder-sector formula
and interpretation limits. Its
[method review agenda](../design/lattice-contract-consumer-requirements.md#next-stage-ed-dmrg-and-dynamics-review)
maps ED and DMRG/MPS routes to spectral/local, entropy, loop, modular,
momentum-polarization, edge-spectrum, charge-response and dynamical questions.
Methods without suitable rotation symmetry can still be considered on their
own prerequisites. Ground-state DMRG and time-dependent MPS are distinct
capabilities; ordinary dynamical spectra do not universally determine F/R.
The table is a literature-grounded review agenda, not newly verified support
in hu's or xiao's implementation. The next work order is in the
[roadmap](../ROADMAP.md#parallel-category-to-lattice-development).

## Checks and reproducibility

The export uses the same public source records and integration base
`1d981da247a8ed00876cfa0920d9d2fc7f56e026` as the
[preceding handoff](category-target-lattice-handoff-2026-09-07.md). Source
presentations and evidence references compare unchanged. The generated input
retains the exact exporter hash and scientific references; the existing
[export command](../INSTALL_AND_OPERATE.md#lattice-definition-interpretation)
reproduces the updated development views.

- Both public category records reopen and pass the scoped ribbon checks.
- Both full 256-column coordinate-action comparisons pass; larger planned
  instances are counted only. No eigensolve or entropy calculation runs.
- The combined focused suite passes 27 tests. New controls check output-D
  normalization and equal TEE for distinct twists, and validate the request
  after removing the modular follow-up. The target-input control also rejects
  supplying the predicted TEE to the numerical consumer.
- The three structural inventory/policy checks pass. Link, generated-view,
  whitespace and privacy checks cover the changed development files.

The development artifacts at this review have these SHA-256 values:

| Artifact | SHA-256 |
|---|---|
| `pointed-target-proposal-input.json` | `be284ee4ebbf6fe4991c1c163bf85c4c20d6ede283335316cf472c461044d49f` |
| `pointed-target-study-request.json` | `8805b5e8c16ad89848e668fdb9318eec8181f0e952455051c6bd8ca5d178784c` |
| `toric-code-lattice-model.json` | `e8456dd0ab1c27e8699d69264c1e89e939860d15400fd302e06937720264547c` |

Earlier dated reports retain their original artifact hashes and conclusions.
This successor changes the development target/request views, not retained
category evidence or released schemas.
