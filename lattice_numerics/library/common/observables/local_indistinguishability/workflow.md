# Local Indistinguishability Workflow

## Purpose

Test whether local operators distinguish or mix states in a candidate ground
space, providing a direct competing-order diagnostic beyond spectral
quasi-degeneracy.

## Applicability

A validated ground-space projector and common-basis state payload exist, the
lattice mapping is bijective, and local supports can be generated from the
normalized model's local degrees of freedom and Hamiltonian terms.

## Required artifacts

One `ground-space-v1`, its validated state payload, and the applicable
`lattice-mapping-v1`. User-supplied operator families are additional inputs and
remain distinct from mechanically generated families.

## Produced artifacts

One `local-indistinguishability-v1` recording each operator family, support
radius, count, diagonal spread, off-diagonal norm, normalized error, worst
operator, size dependence, and outcome.

## Algorithm stages

For ground-space projector `P`, dimension `q`, and each local operator `O`,
form

\[
M_O=POP,\qquad \bar O=\operatorname{Tr}(M_O)/q,
\]

and report

\[
\eta_O=\frac{\|M_O-\bar O I_q\|}{\max(\|O\|,\epsilon)}.
\]

Generate density, spin-component, bond-energy, plaquette, and local-interaction
families only when supported by model facts. Candidate conventional-order
operators may be added by the user. A candidate-topology file never chooses
the operator set.

## Numerical controls

The matrix norm, operator norm, positive normalization floor `epsilon`, support
radius, state-payload precision, and optional operator-family scope are
recorded. Support limits are physical-scope declarations; execution limits are
operational stops and cannot support a negative conclusion.

## Validation gates

Every projected operator uses the same ordered ground basis and lattice map;
family origins are recorded; matrix dimensions and finite values agree;
operator counts are complete for the declared support; and the reported worst
error is reproduced.

## Ambiguity and failure semantics

A persistent order-parameter-like distinction is `COMPETING_ORDER`, not proof
of one particular broken symmetry. Incomplete operator coverage, insufficient
sizes, state reconstruction error comparable to the signal, or resource
failure is `AMBIGUOUS` or `UNRESOLVED`.

## Resource model

Projection costs scale with the number and support of local operators and with
state-vector storage. Matrix-free application is preferred; a full many-body
operator matrix is not required.

## Benchmark hook

Benchmarks may compare sealed projected-operator statistics but cannot select
the operator family or remove a distinguishing operator.

## Composition examples

The global diagnosis uses this artifact to control ordinary symmetry breaking
before upgrading an isolated multiplet to topological support.

## Scientific source binding

Bravyi, Hastings, and Michalakis, arXiv:1001.0344v1, Section 2.2, TQO-1,
states `P O_A P = c P` for local operators under that paper's code-distance and
commuting-projector hypotheses. The equation motivates this diagnostic. The
workflow does not assume those hypotheses or treat a finite numerical error as
a theorem-level TQO test for a generic Hamiltonian.

## Implementation status

The common projection-analysis workflow remains `specification_only`; the ED
projection stage is separately registered and also unpromoted.
