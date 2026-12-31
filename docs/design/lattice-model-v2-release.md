# Lattice model v2: release and numerical handoff

This is the first executable lattice-model contract prepared for release.
The format is **`lattice-model@v2`** because `lattice-model@v1` already names a
historical structural skeleton. V2 defines a physical operator mechanically;
it is suitable for human, LLM and programmatic authors and numerical consumers.
It does not include an autonomous proposer or an ED/DMRG solver.

**On this page**

- [Release contents and authority](#release-contents-and-authority)
- [Quick start](#quick-start)
- [Concrete authoring acceptance: square fermion](#concrete-authoring-acceptance-square-fermion)
- [Validation](#validation)
- [Numerical consumer boundary](#numerical-consumer-boundary)
- [Scope and compatibility](#scope-and-compatibility)

## Release contents and authority

| Item | Entry |
|---|---|
| Physical meaning and supported operations | [Normative specification](lattice-model-contract-draft.md) |
| Machine-readable grammar | [JSON Schema](../../harness/contracts/lattice-model.v2.schema.json) |
| Authoritative validation and interpretation | `autotqft.lattice.interpret`, reached by the `validate` or `model` command |
| Exact input reader | `autotqft.lattice.load`; rejects duplicate keys and nonfinite literals, preserves written decimals |
| Human authoring guidance | [Worksheet](lattice-model-authoring-template.md) |
| Model examples | [Square fermion](../../harness/contracts/examples/lattice-v2/square-fermion.json), [honeycomb fermion](../../harness/contracts/examples/lattice-v2/honeycomb-fermion.json), [edge qubits](../../harness/contracts/examples/lattice-v2/edge-qubits.json), [binary cell](../../harness/contracts/examples/lattice-v2/binary-cell.json) |
| Executable acceptance checks | `autotqft.lattice.interpretation_test`, `target_handoff_example_test`, `release_test` |

Schema validation checks grammar. Interpretation also checks references,
dimensions, assignments, field coverage, exact arithmetic and boundary maps.
Both can accept a faithfully defined Hamiltonian that is physically a poor
candidate or incorrectly transcribed from a formula. Formula comparison and
numerical assessment retain their separate obligations.

## Quick start

Run from the repository root in a Python 3.12 environment with SymPy 1.14.0.
JSON Schema conformance tests additionally use jsonschema 4.26.0; numerical
packages and Julia are not required for this contract's focused tests.

```sh
export PYTHONPATH=prototype
python -B -m autotqft.lattice --version
python -B -m autotqft.lattice validate harness/contracts/examples/lattice-v2/square-fermion.json
python -B -m autotqft.lattice model harness/contracts/examples/lattice-v2/square-fermion.json --render
python -B -m autotqft.lattice model harness/contracts/examples/lattice-v2/square-fermion.json --render --resolved
python -B -m autotqft.lattice couplings harness/contracts/examples/lattice-v2/square-fermion.json
python -B -m unittest autotqft.lattice.interpretation_test autotqft.lattice.target_handoff_example_test autotqft.lattice.release_test
```

`validate` exits 0 after mechanical interpretation and reports the input
format, factor/term counts and full dimension when finite. Exit 2 indicates
an input/definition error, including unsupported formats; diagnostics go to
stderr. `geometry` and `local` inspect individual components and are not
substitutes for validating the whole model. `couplings` prints all resolved
placements with scalar display strings. Python consumers use the exact scalar
objects, not those strings. No command solves an eigenproblem.

The compact view contains definitions and counts. `--resolved` additionally
prints all retained supports, raw cells, representative factors, windings and
operator contributions. It does not silently truncate a large output.

## Concrete authoring acceptance: square fermion

The [source formula](examples/square-lattice-coupling-definition.md#source-definition-and-changes)
defines six spinless fermion factors with complex nonuniform hopping, a fixed
onsite field and one exceptional density pair. The
[v2 input](../../harness/contracts/examples/lattice-v2/square-fermion.json)
retains the same physical definition. Its
[compact view](../../harness/contracts/examples/lattice-v2/square-fermion.md)
and [resolved view](../../harness/contracts/examples/lattice-v2/square-fermion-resolved.md)
expose these bindings:

| Formula detail | Mechanical binding and review consequence |
|---|---|
| One factor at each `(x,y)`, ordered by `x+3*y` | Basis `A`, space `F`, shape `(3,2)` and the default coordinate-0-fast reference order |
| Steps `(1,0)` and `(0,1)` from every representative | Two explicit offset rows in `hops`; IDs only identify those rows |
| `-tau_b c_dag(u_b) c(v_b) + h.c.` | Ordered `c_dag@from * c@to`, occurrence-keyed `tau`, and whole `hc`; the written term moves a particle from `to` to `from` |
| Two vertical channels on circumference two | Both `(y,(x,0))` and `(y,(x,1))` occurrences survive, with different raw endpoints/windings and coefficients |
| `(mu+W*xi_r)n_r` | Literal plus sign and representative-factor-keyed `xi`; no implicit chemical-potential convention |
| One pair `((0,0),(2,1))` | One absolute `records` entry; it is not repeated over all cells |
| Full finite sum | 12 hopping occurrences plus 12 adjoints, 6 onsite contributions and 1 exceptional pair: 31 before combining equal actions |

On this torus the exceptional pair is an explicit extra coupling; its raw
separation does not establish a thermodynamic notion of long range. The
contract permits arbitrary offsets and records without assigning a range class.

For example, the matrix element moving the sole particle from `(0,1)` to
`(0,0)` receives both vertical channels:

```math
\langle 1_{(0,0)}|H|1_{(0,1)}\rangle
=-\tau_{(0,0),y}-\overline{\tau_{(0,1),y}}
=-69/17+i/19
```

in reference energy units. Endpoint deduplication loses one contribution.
Reversing a complex hopping without conjugating its coefficient also changes H.

The release tests compare all 64 full-Fock-space columns with the independent
coordinate formula for three authoring forms: compact patterns, explicit
records, and manually expanded Hermitian conjugates. They also detect six
grammatically valid but physically changed transcriptions: reversal without
conjugation, an onsite sign change, misplaced disorder values, `hc` on an
already self-adjoint term, translation of the exceptional pair, and endpoint
deduplication. These are controlled authoring trials; autonomous LLM conversion
accuracy has not been measured.

## Validation

The first-version checks were run on 2026-09-07 with Python 3.12,
SymPy 1.14.0 and jsonschema 4.26.0:

| Check | Result and scope |
|---|---|
| Focused repository tests | 42 passed: 19 interpreter, 12 target/request handoff, and 11 release tests |
| Isolated contract copy | The 30 interpreter/release tests passed using only the lattice core, schema and necessary fixtures; every imported project module came from that copy and belonged to `autotqft.lattice` |
| Candidate preservation | All five v2 examples retain the predecessor's physical definition and resolved contributions; historical input/view/report bytes were preserved |
| Repository G0/G1 gate | `scripts/prepush_suites.sh` passed, including structural checks, privacy controls and the current scientific kernel |
| Documentation and source review | Local links, embedded JSON, generated-view/source bindings and scoped privacy checks passed |

The isolated run is a subset of the focused suite, not 30 additional distinct
tests. It verifies that physical interpretation needs no theory checkout,
category database or ED/DMRG package. Target handoff tests intentionally consume
separate public theory interfaces in the full repository. These software checks
do not supply new finite-size phase evidence.

## Numerical consumer boundary

The public entry is small:

```python
from autotqft.lattice import interpret, load

model = interpret(load("harness/contracts/examples/lattice-v2/square-fermion.json"))
factors = model.geometry.factors
contributions = model.terms

# This example has 64 states; full matrices are only a small conformance tool.
basis = list(model.full_basis())
reference = model.matrix(basis)
```

A consumer can build its sparse matrix, matrix action or MPO directly from
the resolved contributions. The reference dense matrix is not the production
interface and is not a required intermediate for a large system.

| Input to the consumer | Meaning and responsibility |
|---|---|
| `geometry.factors`, positions and `assignment` | Physical factor identities and reference order; provide the map to the backend's actual basis, including fermionic phases |
| `spaces` | Complete local definitions; names such as `c` or `X` are not package operator-string specifications |
| `terms[i].coefficient` | Exact SymPy scalar before local boundary transport and global JW action; numerical conversion and precision belong to the consumer |
| `terms[i].operators` | Ordered placements: reference factor index, local-space/operator IDs, winding and adjoint flag; do not reorder without the correct transformation |
| `spaces[p.space].action(p.operator, local_state, p.winding, p.adjoint)` | Local action including boundary conjugation and the selected local adjoint; global graded embedding still needs its parity prefix |
| `terms[i].source`, `generated_adjoint` | Origin and whether `hc` generated this contribution; adjoints are already expanded in `model.terms`, so do not add them again |
| `column(ket)` | Exact full action on one reference product ket, useful for independent construction comparisons |
| `matrix(basis)` | Restriction of the completed action, `J_dagger H J`; not a certificate of an invariant block or spectral coverage |

Use the backend's natural implementation and check the mapped action against
the reference on suitable small inputs. A selected particle sector,
implementation order, precision and solver settings belong to the
numerical request/adapter. Complete compound actions precede projection unless
an equivalent shortcut is established. No target category or expected GSD is
needed to construct H.

The prior [hu worker conformance](../reports/lattice-ed-input-conformance-2026-09-07.md)
checks a small diagonal consumer. A broader offdiagonal/intercell consumer is
the next numerical integration case, not a condition for using this physical
contract. Hu's ED implementation and xiao's later DMRG work retain their own
ownership. The contract release does not claim a general backend adapter or
an executed category-to-ED realization study.

## Scope and compatibility

V2 supports repeated reference cells with rectangular finite quotients,
explicit and translated supports, nonuniform local spaces, finite matrices,
general ordered products,
keyed coefficients, frozen disorder and supported cycle conjugations. It
imposes no translation symmetry, number conservation, finite interaction
range, fixed body order, or a fixed numerical dimension bound. All physical
local spaces must be explicitly finite. General canonical bosons with unbounded
onsite occupation are not supported until numerical representation/truncation
and its scientific qualification are established; fixed total particle number
alone does not enable the input. The retained
[ordinary-boson example](../../harness/contracts/examples/lattice-v2/ordinary-boson.json)
is an unsupported-input control, not an authoring template. No automatic cutoff
or replacement by a finite physical model is performed.

Arbitrary surface gluing, inter-factor boundary permutations, nonorthonormal
local bases, time-dependent H definitions, arbitrary user code and unrestricted
infinite-basis transition rules are outside this version. Exact comparisons
that remain undecided are explicit errors. Lower-level occupation-action
experiments do not extend the supported contract.

The candidate predecessor remains readable under its own marker. V2 examples
retain its source digest, and compatibility tests check unchanged physical
definitions and resolved contributions. Historical v1 inputs remain with
their original structural validator; missing operator/support definitions
prevent a label-only migration. Current proposal authors should use v2.

The physical model, proposal rationale, category predictions, numerical or
experimental protocols, and evidence remain separately linked. New observable
requirements do not automatically add model fields. This release provides
the physical handoff, not a scientific database release or experimental result.
