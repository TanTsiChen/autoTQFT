# Technical specifications

[autoTQFT](../../README.md) · [Contents](../README.md) · [Development](../DEVELOPMENT.md)

[Category research](#category-research) · [Lattice research](#lattice-research) · [Shared infrastructure](#shared-infrastructure)

Each **topic** links to its specification. The links below it open the source
code. The tests illustrate which properties a change should preserve. See
[project status](../../STATUS.md) for demonstrated capabilities and the
[reference](../REFERENCE.md) for usage.

<a id="mathematical-verification"></a>

## Category research

A search produces candidate data. The verifier checks a complete presentation
in exact arithmetic. Comparing two presentations and interpreting a given
braiding are separate calculations.

| Topic and source | Selected tests |
| :--- | :--- |
| **[Search and construction](../CANDIDATE_SEARCH_DESIGN.md#search-contract)**<br>[Fusion rings](../../prototype/autotqft/search/rings.py) · [Pentagon equations](../../prototype/autotqft/completion/pentagon.py) | [Rings](../../prototype/autotqft/search/rings_test.py) · [Equations](../../prototype/autotqft/completion/pentagon_test.py) |
| **[Exact verification](../design/classifier-and-registry.md#the-current-research-chain)**<br>[Verifier](../../prototype/autotqft/verification/category.py) · [Julia kernels](../../prototype/jl/src/Verify.jl) | [Input checks](../../prototype/autotqft/verification/category_test.py) |
| **[Category equivalence](../design/equivalence-v2-candidate-pair-decision.md#2-the-decision-semantics)**<br>[Matrix presentations](../../prototype/autotqft/identity/presentation_pair.py) | [Pair tests](../../prototype/autotqft/identity/presentation_pair_test.py) |
| **[TQFT interpretation](../design/categorical-refinement-profiles.md#direct-interpretation-of-the-given-braiding)**<br>[Proof input](../../prototype/autotqft/evidence/tqft.py) · [Physical decision](../../prototype/autotqft/verification/qualification.py) · [Exact calculations](../../prototype/jl/src/TQFTQualification.jl) | [Bulk type](../../prototype/autotqft/verification/qualification_test.py) · [Julia checks](../../prototype/jl/tqft_qualification_test.jl) |
| **[Quantum computation by braiding](../design/exact-braid-capability.md#inputs-and-claims)**<br>[Braid images](../../prototype/autotqft/verification/braid_capability.py) · [Encoded gates](../../prototype/autotqft/verification/encoded_braid.py) | [Density](../../prototype/autotqft/verification/braid_capability_test.py) · [Encoding](../../prototype/autotqft/verification/encoded_braid_test.py) |

For example, an obstruction to unitarity can rule out a direct physical
interpretation while leaving mathematical modular data intact.
[Spin refinement](../design/categorical-refinement-profiles.md#selected-fermionic-torus-refinement)
adds a chosen extension, fermion and embedding.

[Construction methods and verification examples](search.md)

<a id="lattice-representation-and-model-search"></a>
<a id="numerical-protocols"></a>

## Lattice research

The numerical agent receives a Hamiltonian and physical constraints.
The comparison agent also receives the target, which can come from the
TQFT interpreter or an independent specification. Check the [input requirements for each entry point](proposals.md) when changing the handoff.

| Topic and source | Selected tests |
| :--- | :--- |
| **[Model proposal](../design/lattice-proposer.md#the-llm-research-loop)**<br>[Proposer tools](../../prototype/autotqft/realization/lattice_program.py) | [Feedback](../../prototype/autotqft/realization/lattice_program_test.py) |
| **[Model definition](../design/lattice-model-contract-draft.md) and [physical conditions](../design/lattice-physical-conditions.md)**<br>[Hamiltonian](../../prototype/autotqft/lattice/model.py) · [Constraints](../../prototype/autotqft/lattice/physical_conditions.py) · [Solver input](../../prototype/autotqft/lattice/numerical_input.py) | [Operators](../../prototype/autotqft/lattice/interpretation_test.py) · [Charges](../../prototype/autotqft/lattice/physical_conditions_test.py) · [Inputs](../../prototype/autotqft/lattice/numerical_input_test.py) |
| **[Low-energy states](../../prototype/autotqft/numerical/README.md#operations)**<br>[ED](../../prototype/autotqft/numerical/ed.py) · [DMRG](../../prototype/autotqft/numerical/mps.py) | [Solvers](../../prototype/autotqft/numerical/solving_test.py) · [Residuals](../../prototype/autotqft/numerical/lowspace_quality_test.py) |
| **[Local observables](../../prototype/autotqft/numerical/ed-operations.md#local-observable-arithmetic)**<br>[State vectors](../../prototype/autotqft/numerical/vectors.py) · [MPS](../../prototype/autotqft/numerical/mps.py) | [Operators](../../prototype/autotqft/numerical/observable_comparison_test.py) |
| **[Entanglement and modular data](../../prototype/autotqft/numerical/entanglement.md#conditional-modular-routes)**<br>[MES search](../../prototype/autotqft/numerical/mes.py) · [Modular matrices](../../prototype/autotqft/numerical/modular.py) · [Entropy subtraction](../../prototype/autotqft/numerical/entanglement.py) | [Minima](../../prototype/autotqft/numerical/mes_test.py) · [Overlaps](../../prototype/autotqft/numerical/modular_test.py) · [Entropy](../../prototype/autotqft/numerical/entanglement_test.py) |
| **[Comparison with theory](../design/realization-protocol.md#agent-roles-and-information-boundaries)**<br>[Research sessions](../../prototype/autotqft/realization/research_host.py) · [Frozen assessments](../../prototype/autotqft/realization/comparison_program.py) | [Role access](../../prototype/autotqft/realization/research_host_test.py) · [Conventions](../../prototype/autotqft/realization/fermion_comparison_test.py) |

For example, changing a spatial cut can change its winding on a torus.
Check the [region and its winding](../../prototype/autotqft/numerical/entanglement.md#check-winding)
before interpreting overlaps as modular transformations.

[Proposal and comparison](proposals.md) · [Worked model definitions](lattice.md) · [Numerical studies](numerics.md)

<a id="agent-integration"></a>
<a id="data-and-evidence"></a>

## Shared infrastructure

The agent host controls access to files and tools. The execution service
runs commands and tracks jobs. Each scientific package interprets and
records its own results.

| Topic and source | Selected tests |
| :--- | :--- |
| **[Agent roles](../../integrations/dsh/README.md#choose-a-research-role)**<br>[DSH launcher](../../integrations/dsh/packages/bundle/src/launch.ts) · [Research host](../../prototype/autotqft/realization/research_host.py) | [File access](../../integrations/dsh/packages/bundle/tests/research-files.test.ts) · [Recovery](../../prototype/autotqft/realization/research_host_test.py) |
| **[Job execution](../../prototype/autotqft/execution/README.md#command-interface)**<br>[Local jobs](../../prototype/autotqft/execution/local.py) · [PBS jobs](../../prototype/autotqft/execution/pbs.py) | [Local](../../prototype/autotqft/execution/local_test.py) · [PBS](../../prototype/autotqft/execution/pbs_test.py) |
| **[Scientific records](../ARCHITECTURE.md#8-evidence-and-publication)**<br>[Category proofs](../../prototype/autotqft/evidence/category.py) · [Numerical data](../../prototype/autotqft/numerical/records.py) | [Proof reuse](../../prototype/autotqft/verification/qualification_test.py) · [Records](../../prototype/autotqft/numerical/records_test.py) |

For a new numerical session, use the [research file interface](../guides/numerical-research.md#ordinary-file-numerical-research).
The earlier `numerical-study` program is for [recovery from an existing checkpoint](../guides/comparison.md#persistent-numerical-execution).

[Agent interfaces](../design/agent-harness.md) · [DSH integration](../../integrations/dsh/docs/DEVELOPER_GUIDE.md) · [External data](../design/external-source-snapshot-authentication-and-provenance-firewall.md)

## Supporting documents

[Scientific reference policy](../SCIENTIFIC_REFERENCE_POLICY.md) · [References](../SCIENTIFIC_REFERENCES.md) · [Design decisions](../decisions/README.md)

<details>
<summary>Design proposals and draft policies</summary>

These proposals discuss future interfaces and policies. See the
[software architecture](../ARCHITECTURE.md) for the current implementation.

- [Core model](../CORE_MODEL.md) · [Draft schemas](../../schema/README.md) · [Theory and realization](../THEORY_AND_REALIZATION_CONTRACTS.md)
- [Scientific claims](../SCIENTIFIC_CLAIMS_AND_EVIDENCE.md) · [Credibility grading](../CREDIBILITY_GRADING.md)
- [Verifier releases](../VERIFIER_TRUST_RELEASE_AND_INCIDENTS.md) · [Write protocol](../WRITE_PROTOCOL_AND_INTEGRITY.md)

</details>
