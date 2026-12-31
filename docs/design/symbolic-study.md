# Mathematical tools for lattice construction research

**On this page**

- [Purpose and position](#purpose-and-position)
- [Reuse existing owners](#reuse-existing-owners)
- [Inputs and results](#inputs-and-results)
- [First reusable operation: expose the tensor expression](#first-reusable-operation-expose-the-tensor-expression)
- [Jordan--Wigner as a research tool](#jordan--wigner-as-a-research-tool)
- [Qualification and research value](#qualification-and-research-value)

## Purpose and position

Symbolic research helps the **lattice proposer** derive, inspect and change
constructions. It is an optional capability inside construction research, not
a required stage between category input, physical proposal and numerical study.
Success means a useful checked construction step or a reusable research method.
Exact spectra, software features and known-model reproduction are controls or
means, not the scientific objective.

The lattice proposer selects questions from its category input and research
history. Both exactly solvable and interacting, nonexactly solvable candidates
remain eligible. A mathematical worker may take a selected question without
becoming another coordinator. Generated programs and their self-tests remain
research material until independently qualified for their asserted claims.

This design replaces the Phase 1--4 feature roadmap as the development basis.
[ADR 0056](../decisions/0056-julia-backed-symbolic-research.md) and the original
[Phase 1](../reports/symbolic-study-phase1-qualification-2026-09-11.md) and
[continuation](../reports/symbolic-study-phases-2-4-qualification-2026-09-12.md)
reports retain their historical decisions, credit and qualification scopes.
The [contraction report](../reports/general-symbolic-research-contraction-2026-09-14.md)
records the completed consumer cut and its qualification.
The dedicated symbolic program and fixed-field producer have been removed.
`symbolic_evidence` preserves read-only access to completed research.
The [closeout review](../reports/symbolic-closeout-review-2026-09-15.md)
reassesses this implementation against the original proposal and actual
research. Removal of a whitelist alone does not demonstrate useful generality.

## Reuse existing owners

| Responsibility | Owner and boundary |
| --- | --- |
| Select questions, derive candidates, interpret feedback | Existing lattice proposer and `lattice_program`. No prescribed menu of solvable families. |
| Execute short calculations | Existing confined `calculate` and selected library/kernel calls. No second CAS, task manager or mandatory runtime. |
| Expand operators, check finite identities, solve a supplied linear span | `backends.operator_algebra` through existing research records. Its finite representation is one method's subject, not all of research. |
| Retain proposed methods, programs, failures and reuse | Existing construction principles, program retention and feedback. No separate symbolic knowledge base. |
| Assess a mathematical assertion independently | Existing scoped-check producer/consumer, preserving premises, residuals and unresolved cases. |
| Plan and execute numerical studies | Numerical owners, including resource and solver tools. Symbolic availability never gates ordinary numerical submission. |

No category-verifier change or lattice-contract extension is needed. Target-aware
construction history stays with lattice research and the selected comparison
role. The numerical owner controls any explicitly selected hypothesis exposure;
this tool layer adds no automatic transfer into numerical context.

## Inputs and results

Research can start from an operator, representation, algebraic ansatz,
transformation or effective-model derivation. Require a completed finite lattice
Hamiltonian only when the selected operation actually needs it. A finite
physical-model adapter is only useful for questions needing that particular
Hamiltonian; it is not a research ingress requirement.

Use existing expression vocabulary and established mathematical libraries.
Problem coefficients and dimensions must not be restricted by a fixed number
field, dimension whitelist or model name. Genuine mathematical premises remain
necessary: linear solving assumes a supplied linear span; ordinary JW uses
canonical fermion modes. Adding field-specific backends behind an `unsupported`
response does not establish generality.

The open research capability and a selected qualified operation have different
scope. Confined library calculations can address parameterized or categorical
questions before any finite Hamiltonian exists. The finite tensor tools below
are convenient methods for explicit representations; their constant-scalar
DSH grammar and real-linear solver do not define all permissible research.
A generated broader solver remains a research program with its own premises
and evidence. Promote it only after a useful application and independent
qualification of the proposed general domain, without adding a new research
role or prescribing a construction route.

Record the executed question, conventions, assumptions, transformed expressions
or complete residuals, and remaining obligations in the existing research record:

- Reject incompatible requested obligations or evaluate all of them. A positive
  result must never hide ignored relations, unknowns or branch requests.
- Distinguish finite representation identities, abstract identities, family-size
  results, approximate effective models and physical phase claims.
- Retain domain restrictions introduced by inverses. Generic parameter results
  do not cover exceptional points without checking those points.
- Specify projection, expansion order and assumptions for effective-model work.
  Selected virtual paths do not automatically give a complete effective
  Hamiltonian or a controlled low-energy approximation.
- Budget exhaustion gives a nonresult, never a mathematical cutoff or candidate
  refutation.

Readable formulas accompany mechanically defined expressions. Operator names
and basis IDs refer to supplied definitions, not implied string meanings.
Keep an auxiliary derivation's domain separate from the physical model's
domain. For example, a finite-order formula may exclude small periodic
quotients even when their microscopic Hamiltonians remain meaningful. Studying
those instances needs the applicable source definition and appropriate
analysis, not an implicit extension of the formula's validity.

## First reusable operation: expose the tensor expression

`algebra_expand` reuses the finite algebra behind `algebra_check` and
`algebra_solve`. It takes named local matrices, parity, an ordered factor list
and named operator expressions. Neither a Hamiltonian nor a category is
required. It returns ordinary tensor-product expressions with explicit basis
matrices and each operator's support. All parity strings are already included.
The [operator guide](examples/operator-algebra-research-guide.md) defines the
mechanical interface.

The implementation removes the former dimension, factor-count and linear-span
whitelists. Product, term and process budgets stay visible. DSH input uses the
lattice's exact constant grammar; the backend accepts a caller-supplied scalar
parser. Unresolved constant zero tests use SymPy's general exact algebraic-number
representation, also for elimination pivots; no preferred cyclotomic order or
floating-point tolerance decides an identity. An undecided nonalgebraic
constant remains unresolved. This does not supply a universal parameter solver. Parameter research
can continue through confined calculations and established libraries.

Graded-to-ungraded conversion, string inspection and ordinary qudit algebra use
the same operation. It neither creates a physical proposal nor chooses factor
order. `expanded` grants no locality, free-particle or phase-equivalence claim.

## Jordan--Wigner as a research tool

With ordered modes, basis `|0>, |1>` and `Z=1-2n`, use

```text
c_j     = (product_{k<j} Z_k) (X_j + i Y_j)/2
c_j^dag = (product_{k<j} Z_k) (X_j - i Y_j)/2.
```

The representation applies to arbitrary finite fermion polynomials, including
interactions. It does not turn interacting Hamiltonians into quadratic ones:

```text
n_i n_j = (I-Z_i)(I-Z_j)/4
c_i^dag c_{i+1} + h.c. = (X_i X_{i+1} + Y_i Y_{i+1})/2.
```

Nonadjacent hopping keeps the intervening string. One-dimensional finite-range,
parity-even terms can stay finite range; a two-dimensional local hopping term
can become a long spin string. Density interactions need not acquire strings.
Retain periodic closing bonds and parity sectors explicitly. Never replace a
parity operator by an eigenvalue without declaring and checking that sector.

The finite Fock-to-qubit identification preserves represented operators, spectra
and corresponding matrix elements. It does not preserve geometric locality or
automatically equate physical fermionic and bosonic topological orders.
Transform observables and symmetry actions with the Hamiltonian. Different
orderings can be explored and their resulting supports inspected. Introducing
extra gauge variables or constraints to restore locality is a distinct proposal.

The physical interpreter already implements the parity action;
`algebra_expand` exposes the ordinary tensor expression. Spinful or mixed local
spaces require explicit basis and parity. A graded qudit is not automatically a
canonical Fock space. A bidirectional fermion-word/Pauli-word interface remains
a possible adapter; the current expansion verb does not implement that inverse.
Prefer established implementations when an actual research episode needs it:
OpenFermion documents [JW](https://quantumai.google/reference/python/openfermion/transforms/jordan_wigner)
and its [inverse](https://quantumai.google/reference/python/openfermion/transforms/reverse_jordan_wigner);
[TeNPy](https://tenpy.readthedocs.io/en/latest/intro/JordanWigner.html) explains
ordering, strings and spinful conventions. This change adds no dependency.

## Qualification and research value

The smallest research cycle is a lattice-selected question, a calculation or
derivation, an independently checked assertion where useful, and a lattice
decision to apply, modify or abandon the idea. Existing research continuation
handles that cycle before or after a candidate. It does not insert an obligatory
symbolic stage. A later session may retrieve retained program bytes, execute
them on new inputs or revise them. Its new result keeps its own scope; the
program's earlier qualification is not a universal validity certificate.

A new analytical argument prompted by numerical feedback retains its own
subject, premises and review. An eigenvalue bound or sector-exclusion argument
is different from a computed spectrum. It does not rewrite a frozen study's
uncomputed instances, numerical coverage or earlier interpretation; subsequent
reasoning must name the additional evidence and its scope explicitly.

Exactly solvable and interacting constructions share this cycle. They can
inform one another through representation changes, projections, perturbations
or other mechanisms chosen by the lattice proposer. Stability is conditional:
the [local-perturbation stability theorem](https://arxiv.org/abs/1001.0344)
requires specific topological-order and interaction hypotheses; a perturbation
is not automatically in the same phase. A
[Schrieffer--Wolff derivation](https://arxiv.org/abs/1105.0675) defines its
subspace transformation and perturbative order. Formal coefficients, controlled
error estimates and numerical low-energy agreement are separate evidence.
These are mathematical boundaries, not a mandatory construction recipe.

Established libraries such as [SymPy's second-quantized algebra](https://docs.sympy.org/latest/modules/physics/secondquant.html)
provide building blocks rather than category-to-Hamiltonian answers. The
project does not recreate their general algebra as a new CAS. A specialized
kernel is justified by an actual unanswered question and a measured deficiency
of the available tools; its mathematical premises must stay explicit.

The same boundary applies when a selected construction uses category algebra,
modules or effective field theory rather than a finite operator representation.
A useful categorical relation or effective theory remains a research result
until the microscopic degrees of freedom, interactions and proposed
low-energy correspondence are supplied. Such calculations consume the public
complete category and its conventions; they do not create a competing
category verifier. Any newly produced category uses the existing complete
verification and identity boundary before a category-validity claim. An
episode may revise a retained method substantially or
reject its applicability. Record the actual change and evidence, rather than
requiring a tool invocation to count as reuse or promoting a single episode's
scalar decoder into a general interface.

The [microscopic follow-through](../reports/lattice-microscopic-followthrough-2026-09-15.md)
exercises this boundary with interacting hard-core and canonical-boson trials.
Feedback develops a general condition within a specified density-interaction
class using existing calculations and analytical reasoning. Exact subspace
invariance is a question selected for that mechanism, not a requirement on
all candidates or approximate low-energy constructions. The result remains
retained research; these episodes justify no additional symbolic platform.

Compare complete small operator actions against independently constructed
matrices, including interactions, wrong strings and boundary terms. Equal
spectra alone are insufficient. Exercise dimensions and coefficients beyond
old limits without allocating huge many-body matrices.

Correctness and research utility are separate. Actual lattice proposer selection,
changed derivations or candidates, independent checks and later reuse establish
utility. An assigned calculation can qualify a helper without proving autonomous
selection or framework discovery. Add capability for an actual construction
obstacle, not to complete a menu of spectra or named-model analyses.

The contraction report names affected consumers and historical readers. Remove
obsolete producers and exclusive tests when their consumers are retired or cut
over; do not preserve duplicate frameworks under compatibility wrappers.
