# Lattice and coupling design review against TeNPy and ALPS

**Class:** dated design audit, 2026-09-05  
**Scope:** physical definitions and their bindings for conventional local tensor products  
**Authority:** proposed amendments belong to the [contract draft](../design/lattice-model-contract-draft.md#joint-lattice-factor-and-coupling-interface-candidate)  
**Limit:** documentation and source inspection; neither package was installed, executed or qualified

## Inputs and question

The scientific task is to define candidate Hamiltonians unambiguously enough
for automated finite-size assessment of intended or alternative TQFTs. It does
not require adopting a numerical package's model language, solver architecture
or assumptions. This review asks how geometry, local spaces, interaction
occurrences and coefficient functions are connected, including nonuniform
inputs and fermionic signs.

The inspected inputs are:

- TeNPy **v1.1.1**, tag resolved to commit
  `f08212bc972e0a08d123209288a0941379119963`; versioned official documentation
  and the lattice, model, site and term sources in the
  [official repository](https://github.com/tenpy/tenpy/tree/f08212bc972e0a08d123209288a0941379119963).
- The **classic ALPS XML model/lattice libraries**, official documentation and
  source at commit `02bb0b0b641e2ee34667948f9d223ced260663ec` in
  [ALPSim/ALPS](https://github.com/ALPSim/ALPS/tree/02bb0b0b641e2ee34667948f9d223ced260663ec).
  This identifies inspected source, not a released version or an ALPSCore audit.
- hu's
  [Hamiltonian standard](https://github.com/liangdonghu/autoTQFT/blob/f76c64bd20ecd3c07d985f71fd58b497d2cf600e/lattice_contract/hamiltonian_specs/STANDARD.md),
  template, local-space and square/honeycomb definitions at `f76c64bd`, together
  with the local v1 schema, contract draft and conversion examples.

Mutable ALPS documentation was inspected on the report date. Source citations
below pin the behavior used for the coordinate and validation counterexamples.

## What the packages actually define

| Responsibility | TeNPy observation | ALPS observation | Consequence for this proposal |
|---|---|---|---|
| Geometry and identity | Lattice coordinates include cell and unit-cell index, with an explicit mapping to MPS order; its documented positions are used for plotting rather than defining couplings. [Lattice](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.lattice.Lattice.html) | A finite graph can explicitly supply vertex IDs, edges and coordinates. [Simple graphs](https://alps.comp-phys.org/documentation/intro/latticehowtos/simplegraph/) | Preserve geometric IDs and physical placement independently of implementation order; geometry used by observations must have physical meaning |
| Regular and irregular construction | IrregularLattice permits removed and added sites; regular geometry also permits spatially varying terms. [IrregularLattice](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.lattice.IrregularLattice.html) | Primitive lattice vectors, finite extents and boundary conditions are defined separately from unit-cell graph construction. [Unit-cell description](https://alps.comp-phys.org/documentation/intro/latticehowtos/unitcell/) | Permit explicit finite domains and defined generators with the same resolved meaning; neither form establishes translation symmetry of H |
| Local spaces and operators | Site combines basis/charge data and operator matrices, with adjoint and JW metadata. Charge sorting can change basis order. [Site](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.networks.site.Site.html) | Site bases define allowed quantum numbers; operator definitions supply matrix elements and quantum-number changes. [Site basis](https://alps.comp-phys.org/documentation/intro/modeldef/sitebasis/), [operators](https://alps.comp-phys.org/documentation/intro/modeldef/operators/) | Bind every operator to an actual local-space definition, and transport any basis change; an operator name is only a reference |
| Factor assignment | Unit-cell entries carry Site definitions. [Lattice](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.lattice.Lattice.html) | A lattice basis binds site types to local bases; total-quantum-number sector constraints are also available. [Lattice basis](https://alps.comp-phys.org/documentation/intro/modeldef/latticebasis/) | Make the physical factor assignment total; keep sector selection separate from definition of the full parent Hamiltonian |
| Terms and coefficients | CouplingModel offers translated onsite/two-site/multi-site terms and explicit local products; scalar or array strengths are possible. [CouplingModel](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.model.CouplingModel.html) | The reviewed XML Hamiltonian language binds named local/bond operators and parameters to site/bond types, with defaults and type substitution. [Hamiltonian descriptions](https://alps.comp-phys.org/documentation/intro/modeldef/hamiltonian/) | Reuse the separation of support, coefficient and operator; retain arbitrary support arity and make type-dependent choices explicit functions |

The last column is our design inference. It is not a claim that either package
implements the proposed contract. In particular, the reviewed ALPS site/bond
syntax is not our general Hamiltonian language, and TeNPy's MPS geometry/order
is not the authority for physical factor identity.

## Conventions that an automated handoff must expose

### Coefficient indexing is part of the physical definition

TeNPy's coupling construction tiles smaller strength arrays and shifts their
indices according to displacement and boundary retention. In the inspected
regular-lattice path, the shift is componentwise `min(0, dx)`.
[Pinned lattice source](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/models/lattice.py#L1139-L1257)

For example, with four open-chain sites and displacement -1, source anchors
1, 2, 3 use array indices 0, 1, 2. A three-element table indexed by source
position has a different convention. Neither is inherently incorrect. Our
contract must supply the physical key domain and key-to-array map; an array
and shape alone do not identify a spatial field. Periodic tiling is legitimate
only when explicitly part of that map.

ALPS's inspected `coordinate_as_parameter` overload assigns a vertex its
stored coordinates and a bond the midpoint of its stored endpoint coordinates.
[Pinned graph helper](https://github.com/ALPSim/ALPS/blob/02bb0b0b641e2ee34667948f9d223ced260663ec/src/alps/lattice/graph_helper.h#L68-L122)

On a ring, stored endpoints 3 and 0 have midpoint 3/2; the lifted endpoints
3 and 4 have midpoint 7/2. Our inference is to require the coefficient's
evaluation point and lift explicitly. This is a distinction between physical
conventions, not a package defect or a blanket statement about every ALPS path.

### Fermionic signs belong to a defined embedding

TeNPy's high-level coupling routines infer JW strings from local metadata,
whereas its lower-level term insertion methods require the caller to handle
them. `add_local_term` uses signed ordering before inserting strings.
[CouplingModel](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.models.model.CouplingModel.html),
[term ordering source](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/networks/terms.py#L253-L314)

The existing F3 split already addresses the underlying obligation: define local
parity and the model reference embedding, then require a complete signed basis
map for implementation reordering. A coupling must retain its written product
order. A backend's automatic-string option cannot supply missing source
conventions, and adding strings twice changes the action.

### Successful construction is weaker than definition validation

The inspected TeNPy `add_coupling` deliberately returns for an all-zero
strength before validating local operator names.
[Pinned model source](https://github.com/tenpy/tenpy/blob/f08212bc972e0a08d123209288a0941379119963/tenpy/models/model.py#L1187-L1195)

That convenience is compatible with a numerical constructor. Our input audit
has a different purpose: undeclared operators, slots or fields must be exposed
even at a parameter value where their contributions vanish. Similarly, an
empty domain does not validate a body's references by failing to execute it.
Declaration checking precedes numerical simplification.

### Defaults must become visible expressions

ALPS's named operators, site/bond type bindings and parameter defaults are
useful authoring conveniences. Importing them requires resolving the actual
type/default choices, not retaining `J#` as unexplained physics.
[Hamiltonian descriptions](https://alps.comp-phys.org/documentation/intro/modeldef/hamiltonian/)

Our candidate term blocks add arithmetically. Replacing a subset of couplings
therefore requires a final piecewise coefficient or an explicit difference
correction. Library defaults or overwrite conventions must not silently
change that meaning. The same rule applies to compressed field tables.

## Reconciliation with the existing design

Hu's standard already requires geometry, local spaces, coefficient dependence,
term domains, operator order, counting, boundary actions and adjoints. Its
position-dependent parameter allowance should be preserved, not rediscovered
as a new disorder-specific extension. Our existing draft already distinguishes
physical versus representation order and arbitrary interactions versus a
selected neighbor domain.

The remaining problem was connecting these obligations in structured data.
The honeycomb support program defines translated records, but its lattice and
factor constructors remain shorthands, and its row-keyed fields do not close
the general field interface. The square three-block excerpt describes more
general fields without supplying the full connected input. Neither alone
demonstrates the joint boundary.

The resulting candidate in the owning draft therefore specifies geometry,
factor assignment, local-space-qualified operator references, occurrence
records, coefficient key maps and complete term expressions together. A
[literal finite square example](../design/examples/square-lattice-coupling-definition.md)
supplies all of these bindings for inspection. Compact family generators must
produce the same objects; the finite example is not a requirement to list all
terms of every proposed family.

This amendment does not add a solver, choose a package, qualify modular-data
extraction or complete the generic expression language. It prepares a concrete
interface review before implementation work with the numerical maintainer.

## Bounded checks of the connected candidate

The reviewed square JSON has SHA-256
`325e4d26669b8f4248b73e5f9781f5c235a2c77e2c519295051f49ebbc4d78e5`.
A disposable walker reads its literal geometry, factor/local-space bindings,
periodic lifts, boundary unitaries, fields and term expressions. It composes
the graded local matrices directly. A separately written occupation-action
oracle transcribes the displayed coordinate formula and coefficient functions
without reading the JSON domains or term expressions. Both use exact SymPy
arithmetic; this is a comparison of construction methods, not two independent
arithmetic libraries or a qualified general verifier.

| Check | Result and scope |
|---|---|
| Source definition | All 12 hopping lifts match the coordinate source; 31 contributions, including adjoints, are retained before combination |
| Full finite action | All 4,096 entries on the 64-state full Fock space agree exactly; H is Hermitian and fermion-even |
| Identifier independence | Consistent renaming of declared geometry/factor/local-space/operator/domain/record/member/field/parameter/unit identifiers preserves H; changing ordered basis labels without reordering also preserves H |
| Missing or inconsistent definitions | Missing factors, local spaces and field entries; extra field entries; nonreal values of a declared real field; incorrect key types, members, winding dimensions, duplicate occurrence IDs and local grades are rejected |
| Inactive branches | Undefined operators at zero strength, undefined members in an empty domain and an unknown expression constructor in an empty domain are rejected |
| General coupling semantics | A new occurrence with existing endpoints adds its full contribution; moving a physical site field changes H; one explicit three-member density record adds exactly one contribution |
| Basis transport | Signed local exchange agrees with the transported H while leaving physical field keys fixed; omitting its sign is detected |
| Boundary transport | A cycle unitary diag(1,i) agrees with an independently applied annihilation phase -i per winding; deleting a relevant winding is detected at that boundary setting |

Two blind spots are retained explicitly. First, identity cycle actions make
the Hamiltonian action insensitive to a winding error, although the source-lift
comparison can detect it. Second, complete reversal of six fermion modes gives
the basis phase `(-1)^(N*(N-1)/2)`. For this number-conserving H that phase is
constant within each coupled particle-number sector, so signed and unsigned
full-reversal comparisons both agree. The initial attempted unsigned-reversal
negative control therefore failed to discriminate the error. The local-exchange
control above resolves that blind spot; no full-reversal result is counted as
evidence that signs may be omitted.

The two package-inspired arithmetic examples also distinguish source indices
1,2,3 from array indices 0,1,2 for a negative open-chain step, and representative
midpoint 3/2 from lifted midpoint 7/2. These are checks of the stated conventions,
not execution of TeNPy or ALPS. The derived binding view is generated from the
same JSON and identifies its hash. No eigensolver, phase inference, randomized
ensemble or generic compact-family interpreter is exercised.
