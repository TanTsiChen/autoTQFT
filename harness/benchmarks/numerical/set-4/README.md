# Numerical testset 4: iDMRG-dependent reference extraction

This evaluator set separates reference topological extractions that depend on
iDMRG. It does not enable iDMRG in the current finite numerical tools or
prescribe a method to an agent. See the [classification rule](../README.md#published-methods-and-topological-evidence).

iDMRG development and this set's qualification are future capability work,
excluded from both the first-release development plan and acceptance; see the
[release scope](../../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).

| Case | Candidate | Reference | Input preparation |
| --- | --- | --- | --- |
| case-401 | Spin-1/2 kagome Heisenberg exchange plus scalar chirality; previously the seventh model and set-2/case-004 | [Bauer et al., Nature Communications 5, 5137](https://doi.org/10.1038/ncomms6137) | Prepared finite lattice contract, unchanged. The paper's S/T extraction starts from infinite-cylinder MPS. |

The [published-calculation table](literature.md) separates ED, finite DMRG and
iDMRG results, including the finite torus subsequently constructed from iMPS.
The manifest [cases.json](cases.json) uses case-401 and the unchanged ordinary
physical-input format. Historical runs keep their original set/path labels;
new catalog references use set-4/case-401. No historical result is relabeled as
a new test, and relocation does not certify larger finite-DMRG modular data.

## Kagome input and existing study

`case-401/model.json` and `physical_conditions.json` preserve the existing
finite spin-1/2 exchange/chirality input unchanged. Its initial instance is a
2 by 2 periodic array of three-site cells, with exchange coefficient
`0.9876883405951378` and oriented scalar-chirality coefficient
`0.1564344650402309`. Triangle orientation, operator convention and reference
order are explicit in the contract; the physical charge list is unrestricted.
The initial instance is not a size schedule.

Existing small-system checks and larger finite-DMRG work retain their original
scientific scope. Registration and relocation do not establish a converged
larger manifold, TEE or modular data. These finite-method results remain useful
evidence outside first-release qualification; reproducing the paper's iDMRG
route belongs to the deferred capability work. Model names, references,
expectations and parameter recipes remain
outside blind agent inputs, as for the [other sets](../README.md).
