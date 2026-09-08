# Lattice interpreter and numerical consumer review

**Date:** 2026-09-07
**Scope:** initial executable lattice contract, independent action checks, and
consumer/source comparison; no solver or TQFT qualification

## Conclusion

The independent geometry, local-action and coupling components and their
unified interpreter are implemented under
[`autotqft.lattice`](../../prototype/autotqft/lattice/__init__.py). Three complete
model inputs use one candidate grammar. The core is local spaces and operators,
physical factors, and coefficient-weighted ordered products. Repeated patterns
are an authoring convenience that resolves to the same records as explicit
interactions. A general numerical framework, per-lattice coupling classes, or
scientific-proof envelope is unnecessary for this boundary.

The [current contract](../design/lattice-model-contract-draft.md) was reduced
from the preceding 1,651-line working draft to 424 lines. The worksheet was
reduced to 97 lines. This replaces accumulated field alternatives with one
executable candidate while retaining source-bound earlier examples and reports.
The field spellings remain provisional; no released schema was migrated.

The previous action review correctly identified different physical scopes for
ordinary bosons but assigned too much responsibility to the contract. The
current design removes mandatory self-adjointness/stability justifications and
related acceptance fields. The model defines the parent action; proposal and
numerical work assess whether a selected low-energy question is appropriate.
Both signs of the source Bose-Hubbard U are interpreted. A selected particle
sector or cutoff belongs to a numerical request. Preserving whole-expression
projection remains necessary to avoid changing the operator during conversion.

## Actual source scope

The branch names were checked against their remote tips. Source was inspected
without modifying the numerical branches or the theory worktree.

| Source | Immutable revision | Inspected boundary |
|---|---|---|
| hu contributor fork, `hu/lattice-numerics-architecture` | `7c6329ed45817c318da4cd6b2d04760374198028` | Hamiltonian standard, normalized model/validator, ED implementation registry, feasibility/symmetry input, anonymous executable numerical worker, interacting honeycomb model |
| xiao upstream `xiao_update` | `956ebb0e8d8de92c768cc77672266b8925722469` | ITensorMPS template, toric-code Hamiltonian/site mapping, separate modular-S cut consumer |
| Earlier hu authoring examples | `f76c64bd20ecd3c07d985f71fd58b497d2cf600e` | Exact honeycomb and Bose-Hubbard formulas already transcribed by the prior reviews |
| TeNPy 1.1.1 | `f08212bc972e0a08d123209288a0941379119963` | `CouplingModel`, `Site`, ordered terms, JW and local-basis conventions |
| QuSpin 1.0.1 | `f0a5bf4adeb84a12855760059ee20078d2aa0d63` | `hamiltonian`, boson basis, spinless operator sorting/adjoint helpers |

Hu's [ED registry](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/library/ed/implementations/registry.toml)
continues to mark most solver capabilities `specification_only`; this was
already true at the previous reviewed revision. Its
[anonymous numerical worker](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/harness/test/integration/planned_execution_summary.jl)
actually constructs a binary occupation Hamiltonian with onsite and intracell
density terms, supports diagonal/dense solutions, and checks an independent
Kronecker construction. It demonstrates a scoped executable route, not a
general parser for arbitrary Markdown Hamiltonians. The
[model validator](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/tools/model_contract.jl)
checks headings and literal dependencies; it does not interpret their formulas.
The new interpreter supplies precisely that missing kind of mechanical
boundary for its declared grammar. This review does not rerun hu's full harness
or reassess all earlier diagnostic findings.

The new honeycomb fixture reproduces the **Hamiltonian authoring example**
with anisotropic channel coefficients. It is distinct from hu's
[numerical interacting one-third-filling model](https://github.com/liangdonghu/autoTQFT/blob/7c6329ed45817c318da4cd6b2d04760374198028/lattice_numerics/models/honeycomb_spinless_fermion/model.md),
which also has third-neighbor hopping, NN interactions and a chosen charge
scope. The latter's terms fit the same pattern/product mechanism, but no
full numerical-model conversion or filling-sector calculation is claimed here.

Xiao's [toric-code implementation](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/DMRG_toric_code/dmrg_toric_code.jl)
constructs qubit sites and four-operator `OpSum` terms, with a bijective
serpentine edge-to-MPS map. Its
[general template](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/examples/dmrg_template.jl)
uses `S=1/2` sites and `Sx`/`Sz` names instead. This is a concrete reason to bind
local matrices/normalizations explicitly rather than equate operator labels
across packages. Sweep schedules, bond dimensions, penalties, and eigenstate
requests remain outside the physical model. The separate
[modular consumer](https://github.com/TanTsiChen/autoTQFT/blob/956ebb0e8d8de92c768cc77672266b8925722469/lattice_numerics/dmrg/DMRG_toric_code/dmrg_toric_code_calculateS.jl)
constructs regions from coordinates and edge kind; a bijective site map alone
is not a definition of every entanglement cut. These conditional regions belong
to the observation request. No DMRG or modular calculation was launched.

## Package comparison and resulting design choices

| Consumer mechanism | Contract decision | Adaptation still required |
|---|---|---|
| TeNPy `Site`, `Lattice`, `add_local_term` / `add_multi_coupling` | Keep local definitions, physical placement, and ordered products; scalar or nonuniform strengths need no different Hamiltonian language | Explicit operator normalization, local basis/charge permutation, lattice-to-MPS map, and supported boundary transport |
| QuSpin basis plus `static` site-coupling lists | Resolved contributions already have coefficients and ordered factor/operator references; geometry remains available alongside them | Map registered operator strings or custom actions, integer site/basis ordering, graded signs and numerical precision |
| hu model snapshot plus selected numerical implementation | Supply the actual resolved action/terms and instance identity, retaining source definitions | Consumer conformance and chosen sector/basis; heading validation alone cannot provide either |
| xiao `OpSum` and site map | Edge factors fit ordinary basis entries; no required cell-complex hierarchy | Construct the MPO under its chosen order and independently compare the small physical operator |

TeNPy accepts spatially varying strengths, translated couplings, explicit
local terms and products of more than two operators. Its translated-strength
arrays have defined tiling/shift conventions. Our frozen tables instead use
explicit physical keys; an adapter must translate array storage rather than
silently inherit it. The high-level local/coupling routes handle JW information,
whereas low-level indexed coupling calls have additional caller obligations.
These details are in the [official CouplingModel documentation](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.model.CouplingModel.html)
and [pinned implementation](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/models/model.py).
Local matrices, labels, charge sorting and JW metadata are explicit in
[`Site`](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.networks.site.Site.html).

QuSpin's Hamiltonian input groups operator strings with coefficient/site lists;
Hermiticity, symmetry and particle-conservation checks are consumer options.
These are useful checks without being mathematical proof fields in each model.
See the [official Hamiltonian interface](https://quspin.github.io/QuSpin/generated/quspin.operators.hamiltonian.html).
The [boson basis](https://quspin.github.io/QuSpin/generated/quspin.basis.boson_basis_1d.html)
separates `Nb` and local `sps`; the
[pinned constructor](https://github.com/QuSpin/QuSpin/blob/f0a5bf4adeb84a12855760059ee20078d2aa0d63/src/quspin/basis/basis_1d/boson.py)
sets an omitted `sps` to `max(Nb_list)+1`. A selected finite representation must
therefore remain explicit at our consumer boundary. The
[spinless source](https://github.com/QuSpin/QuSpin/blob/f0a5bf4adeb84a12855760059ee20078d2aa0d63/src/quspin/basis/basis_1d/fermion.py)
sorts operator/site pairs with odd-operator exchange signs and forms adjoints
by reversal/conjugation. Merely sorting site integers is insufficient.

The resulting simplifications are substantive:

- Geometry basis entries directly name physical factors. Carrier/slot and
  incidence layers are optional construction/observation information.
- Uniform constants, per-pattern values, frozen fields and explicit exceptional
  terms share one coefficient/product mechanism. No selector/plugin registry
  or policy per lattice was introduced.
- Local matrices and a small occupation-action grammar carry normalization and
  parity. There are no mandatory hand-entered algebra proofs or symbolic
  stability checks. Unknown mathematical operations remain explicit gaps.
- Only a nonidentity boundary needs additional maps. Numerical cuts, symmetry
  actions, sectors and target predictions do not inflate every model input.
- The readable view is derived from the executable input. A second prose
  authority, generated ED code framework or package adapter hierarchy was not
  added.

## Executed checks

The owned [focused suite](../../prototype/autotqft/lattice/interpretation_test.py)
passes 19 tests with CPython 3.12.13 and SymPy 1.14.0. The action oracles use
source formulas, bit occupations or direct tensor products; they do not read
resolved interpreter terms to manufacture their expected answers.

| Case | Complete tested denominator | Result |
|---|---|---|
| Square fermion | All 64 product-basis columns, identity and selected twisted boundary; 31 contributions each | Exact agreement with independent source action |
| Honeycomb authoring example | All 18 one-particle and 153 two-particle columns; 180 contributions | Exact agreement; the full 262,144-dimensional Fock space was not enumerated |
| Ordinary square boson | All 45 two-particle columns for each of U=+1 and U=-1; 54 contributions | Exact agreement; no unrestricted low-energy claim |
| Xiao edge-qubit formula | All 256 columns on a 2 by 2 torus; 8 four-body contributions | Exact agreement with independent bit-flip/Pauli action |
| Hu anonymous worker formula | All 256 columns on 4 two-factor cells | Exact agreement with independently evaluated diagonal energies |
| Existing reference-cell definitions | Six geometries, 17 selected support sets, torus/open/cylinder reductions | Counts and lifted-member consistency pass without per-lattice code |
| Local/order boundaries | Pairing, mixed local dimensions/parity, repeated factors, signed reorder, one-/two-/three-component boson actions and adjoints | Independent action and projection controls pass |
| Definition failures | Zero/empty undefined references, inactive unknown operations, field key coverage, assignment, duplicate JSON keys, nonfinite numbers | Rejected; written decimals remain exact even outside binary-float range |

Two isolated QuSpin source helpers were additionally executed from the pinned
file: `_sort_opstr_spinless` and `_hc_opstr_spinless`. After conversion to their
operator/site tuples, the square action agreed on all 64 columns, both without
pairing (31 contributions) and with pairing (33 contributions). Explicit
reordering/adjoint sign controls also passed. This exercises actual source
helpers, **not** a QuSpin installation or its matrix backend. TeNPy source was
reviewed; no MPO was constructed with that package. No ED/DMRG package is
qualified by these checks.

Input identities for the complete examples are:

| Input | SHA-256 |
|---|---|
| `square-lattice-model.json` | `890ee628bf229cc3cbf66743dc243f398b09f2189d631bd1daaf069fb12661ba` |
| `honeycomb-lattice-model.json` | `a1d4aaabf8da2b71a9a052adaf36c3374102cac3c273143412dd70b672314b1b` |
| `square-boson-model.json` | `665882256c2f9f1b2f8a88d058512c36cf1cc16fb5ae58fed0b3ecd55ed670ce` |

## Remaining boundary

Repository validation also passed: the ordinary G0/G1 development gate,
focused component tests, lifecycle/gate-policy checks, changed-file privacy
scan, local documentation links/JSON fences, and exact regeneration of the
three views. The ordinary gate needed the repository's configured Python 3.12
environment; its first attempt used the older system Python and stopped at
the missing `tomllib` import. After the final component separation, the focused
suite and affected structural checks were repeated. Earlier example/report
bytes and the theory source directories remain unchanged by this increment.

The initial contract and interpreter are concrete enough for review. A thin
numerical consumer still needs to bind the resolved model to its actual basis,
operator conventions, scalar conversion and representation. Construction checks
must precede stronger measurements. The
[roadmap](../ROADMAP.md#parallel-category-to-lattice-development) owns that next
increment, useful category-to-proposal inputs, and cost-staged ED feedback.

There is no automatic formula-to-contract agent, released successor schema,
complete numerical-model library migration, qualified eigensolver, or finite-size
TQFT result in this increment. The first interpreter's explicit supported
profile is a development boundary, not a claim to cover every possible lattice
or infinite operator. New features should follow a real missing proposal or
consumer requirement.
