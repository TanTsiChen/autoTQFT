# Lattice contract input and consumer probes

**Date:** 2026-09-04
**Integration source:** `abf4c20d`
**Numerical source:** `liangdonghu/autoTQFT`, branch
`hu/lattice-numerics-architecture`, commit
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`
**Scope:** retained category inputs, exact prediction checks, and structural
contract consumers; no ED execution or new category production

## Results

Two existing complete braided-category results reopened successfully through
the public reader at the integration revision. An exact calculation from
their stored F/R data gives identical labelled S matrices and different
twists. They provide a concrete ambiguity case for the contract design.

The local JSON validator and the fork's Markdown heading/reference checker
both accept inputs that do not define a Hamiltonian. This is consistent with
their limited structural roles. Their success cannot establish readiness for
automatic numerical consumption. The
[consumer requirements](../design/lattice-contract-consumer-requirements.md)
map the additional obligations to existing scientific contracts.

## Retained category inputs

The inputs are members `deterministic-01` and `llm-guided-04` of the existing
development S1 collection associated with source revision `e3e5edf3`. Their
origins remain deterministic proposal and model proposal respectively; this
audit does not relabel them as external imports or new discoveries.

Both carry complete `spec@v3` scalar presentations with 16 fusion coordinates,
27 nonunit F coordinates, and 9 nonunit R coordinates. The frozen basis is
`(0,e1,e2,e12)`, the fusion group is `(Z/2)^2`, and all stored F values are 1.

| Binding | Toric-code pointed target | Three-fermion pointed target |
|---|---|---|
| Member | `deterministic-01` | `llm-guided-04` |
| Bicharacter matrix code | `0010` | `1011` |
| Spec SHA-256 | `0edd22b8952794a172476841f42efae92da5d2d086b87180df2f42c248228689` | `de4bff9450a4d66a9981641b03b860570bad9d0cd5fc3c5a3037828184e66587` |
| Result ID suffix, after `finite-symmetry-verified-category-sha256-` | `e350e2f1aa17f35bb300474d6d2e0e3317b357b39c9dc70abafd5216ada5b6e2` | `b7229233b3e9d9c2d13e81f069efd9b0f3df1c89f8a0a44322988a7779f43e53` |
| Receipt ID suffix, after `verification-receipt-sha256-` | `d98572d9ac2048d44593c9ca7e0c4ab37a24b5dd0eb0d8ee38388c2e8000012f` | `8ff6256de35d8401d93653e622d0ac5d7b88d0501f59982d7ada535f30574ce0` |
| SP2 suffix, after `SP2-sha256-` | `5ded8201242ff3bc88f1ad877f00988ebac6418d2de4b47a939b1e3404bd3d67` | `24748f9594f23bc1f0c47c182c994547f5c598b669103e0b8332ad29f019f421` |

Calling
[`autotqft.evidence.finite_symmetry.reopen`](../../prototype/autotqft/evidence/finite_symmetry.py)
on each member returned `public_durable_reopen_passed=true` and the listed
result/identity bindings. The reader reconstructs the submitted completion,
validates the saved proof and identity, and checks the retained join. It does
not run a fresh pentagon solver or benchmark fresh complete verification.

The observed reader times were 0.074 and 0.061 seconds in that order, using
the existing environment with CPython 3.12.13, SymPy 1.14.0, and jsonschema
4.26.0. These are single local reopen timings, not fresh full-verifier
benchmarks or a general performance guarantee. No retained member was modified.

## Exact prediction check and its scope

For these strict pointed presentations, use the positive pointed convention
`d_a=1`, scalar evaluation/coevaluation 1, and the transported braiding
`R(a,b)=(-1)^(a^T M b)`. The matrices are

\[
M_{\rm TC}=\begin{pmatrix}0&0\\1&0\end{pmatrix},\qquad
M_{\rm 3F}=\begin{pmatrix}1&0\\1&1\end{pmatrix}.
\]

The self-braiding quadratic trace is `q(a)=R(a,a)`; see
[Braunling, arXiv:2005.05243v1](https://arxiv.org/abs/2005.05243v1), Theorem 2.4,
translated from additive cocycle notation to multiplicative R values.
`scientific-ref:Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1`

In the stated pointed ribbon convention the local calculation uses

\[
\theta_a=q(a),\qquad
\mathcal S_{ab}=\frac{R(a,b)R(b,a)}2,\qquad
\xi=\frac{\sum_a q(a)}2.
\]

The trace/balancing and Gauss-sum conventions are those in
[EGNO, Sections 8.13 and 8.15](https://math.mit.edu/~etingof/egnobookfinal.pdf),
in particular Equation (8.60). All objects here are self-dual, so the
dual-first-index distinction does not change this matrix.
`scientific-ref:EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17`
`scientific-ref:EGNO_modular_Galois_normalization@tensor_categories_2015_sections_8_14_8_15`

After public reopen, a read-only rational-arithmetic probe checked all 16
fusion products, all stored F values, unit modulus of every braiding value,
all 16 balancing equations, and all 16 entries of `S S^T = I`. It obtained:

\[
2\mathcal S=\begin{pmatrix}
1&1&1&1\\
1&1&-1&-1\\
1&-1&1&-1\\
1&-1&-1&1
\end{pmatrix},\qquad
\begin{aligned}
\theta_{\rm TC}&=(1,1,1,-1),&\xi_{\rm TC}&=1,\\
\theta_{\rm 3F}&=(1,-1,-1,-1),&\xi_{\rm 3F}&=-1.
\end{aligned}
\]

This also has an elementary explanation: `M+M^T` is the same nonsingular
binary form for both inputs, while their diagonal quadratic traces differ.
The positive pointed metric makes F and R unitary, all duals are self-dual,
and the checked balancing rule supplies the ribbon twist in this convention.
The nonsingular displayed S establishes nondegeneracy of these particular
data. This argument is restricted to the displayed presentations.

The calculation provides design-level target predictions with explicit
mathematical justification. It does not mint a registered unitary/ribbon
child receipt, a general modular-data derivation engine, or a TQFT/lattice
correspondence record. A future target adapter must carry the required
structure evidence and conventions explicitly. The phase `xi` determines
`c` modulo 8 in the bosonic convention; no unique real lift was selected.

No lattice eigenvectors or observations entered the calculation. In a study
whose only discriminators are rank, dimensions, and S, these two candidates
must remain indistinguishable. Other physical or exact construction evidence
may distinguish them, but that evidence must be stated separately.

## Structural-consumer probes

The local reference was
[`toric_code.lattice-model.json`](../../harness/contracts/examples/toric_code.lattice-model.json).
Each mutation below was applied to an in-memory copy and passed to
[`validate_lattice_model`](../../prototype/lattice_contracts.py):

| Input | Observed structural result | Missing scientific obligation |
|---|---|---|
| Unmodified reference | Accepted | The old format does not resolve its operator/support language |
| First operator replaced by `UNDEFINED_OPERATOR` | Accepted | Bind every operator to an explicit action or complete construction |
| First selector replaced by `UNDEFINED_DOMAIN` | Accepted | Resolve the finite summation domain and ordered supports |
| Primitive vectors both set to `(1,0)` | Accepted | Check geometry validity for the claimed two-dimensional profile |
| `Jv` replaced by `UNDEFINED_COEFFICIENT` | Accepted | Resolve coefficient expressions, domains, and units |

These are limits of the declared v1 skeleton, not claims that its documented
structural checks failed. The existing Fibonacci proposal also remains a
structurally accepted proposal with unresolved `F_fib` and plaquette-action
semantics for automated consumption.

At the pinned fork, the public `model_contract_issues(content, known_files)`
function in
[`lattice_numerics/tools/model_contract.jl`](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/tools/model_contract.jl)
was given all required headings, the three valid square-lattice/symmetry/spin
reference strings, and no Hamiltonian body. It returned zero issues.
This isolates the heading/reference checker, not the entire model acceptance
workflow. It confirms why its success must not stand for semantic completion.

The fork's Hamiltonian standard itself is substantially more precise than
either structural checker: it specifies operator normalization, boundary
automorphisms, support multiplicity, adjoints, and scoped symmetry claims.
Those semantics should be preserved and connected to compiler conformance.

## Consumer-source review

The review read the pinned fork's Hamiltonian standard, template, authoring
prompt, square/honeycomb geometry, spin/fermion local spaces, toric and
fermionic model definitions, model snapshot/contract consumers, implementation
registries, and ED stage/workflow specifications. Particular downstream
requirements came from basis construction, Hamiltonian action, symmetry
validation, sector merging, state reconstruction, fixed-particle purity,
feasibility, local projections, modular routing, and mapping-class T.

Representative pinned consumer sources are:

- [Hamiltonian standard](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/hamiltonian_specs/STANDARD.md): physical definitions, boundary actions, and symmetry scope.
- [Hamiltonian action](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/library/ed/stages/hamiltonian_action.md): resolved terms, finite action, and independent small-reference checks.
- [Global low-energy merge](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/library/ed/stages/global_low_energy_merge.md): sector coverage and next-state evidence.
- [Fixed-particle purity](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/library/ed/stages/fixed_particle_purity.md): physical regions, charge blocks, and fermionic reordering.
- [Modular route selection](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/library/common/observables/modular_route_selection/workflow.md) and [mapping-class T](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_numerics/library/common/observables/modular_t_mapping_class/workflow.md): geometry/action/path applicability and unresolved branches.

The contracts already express useful requirements that are not all implemented.
Registry status, workflow prose, and scientific qualification must remain
separate. The previous
[fork execution review](lattice-ed-fork-execution-review-2026-09-04.md)
still owns the reproduced numerical defects. No defect was repaired or
numerical capability promoted in this increment.

## Reproduction boundary

The public-reader check can be repeated using the existing supported Python
environment, `PYTHONPATH=prototype`, and the two immutable member directories:

```python
from autotqft.evidence.finite_symmetry import reopen

for member_directory in selected_member_directories:
    result = reopen(member_directory)
    assert result["public_durable_reopen_passed"]
```

The source IDs and complete-byte hashes above identify the selected inputs;
machine paths are not part of their scientific identity. The exact formulas
above reproduce the small prediction check. The structural probes are fully
specified by their mutation table and the heading/reference construction.
No new database writer, ED solver, adapter implementation, or permanent test
framework was introduced.
