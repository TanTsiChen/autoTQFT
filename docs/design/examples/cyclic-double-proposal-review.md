# Cyclic-double calibration for the category-to-lattice chain

This maintained example defines the untwisted cyclic quantum double of order
three, with order two as a normalization control. Together with the
[toric-code reference study](../../reports/full-chain-reference-study-2026-09-08.md),
it serves as a calibration case for the complete category-to-lattice-to-evidence
chain. The executable
[sample](../../../prototype/autotqft/realization/cyclic_double_example.py)
generates physical definitions for review; it is claim-scoped and is not a
live general category-conditioned proposer. Its role as a calibration case
does not qualify unexecuted numerical stages or establish a new microscopic
realization. Concrete interfaces and numerical extensions retain their own
incremental review.

**On this page**

- [Calibration coverage and the proposal mainline](#calibration-coverage-and-the-proposal-mainline)
- [Exact category input and the construction relation](#exact-category-input-and-the-construction-relation)
  - [Preserve the modular convention](#preserve-the-modular-convention)
- [Microscopic space and local operators](#microscopic-space-and-local-operators)
- [Mechanical output and independent checks](#mechanical-output-and-independent-checks)
- [Numerical calibration and reuse](#numerical-calibration-and-reuse)

The existing [construction-backend responsibilities](../../THEORY_AND_REALIZATION_CONTRACTS.md#8-lattice-construction-backend-contract)
and [proposal/assembly handoff](../category-proposal-input.md#proposal-and-assembly-consumer)
remain the design owners. No new contract, global proposal strategy, or ED
implementation is proposed here. The
[route design](../realization-protocol.md#construction-capabilities-and-complementary-outputs)
keeps general interacting lattice proposals as the mainline; this controlled
constructor supplies a reference and a possible deformation anchor. The
[roadmap](../../ROADMAP.md#parallel-category-to-lattice-development) owns
implementation priority.

## Calibration coverage and the proposal mainline

| Case | Existing category support | What it tests | Role |
| --- | --- | --- | --- |
| Untwisted Z3 quantum double | Public `search.pointed_quadratic.Z3_Z3`, parameter `p00-q1`; complete N/F/R can enter the existing verifier and retained reader | Three-state local space; oriented inverse operators that Z2 cannot distinguish; full group averages; roots and exact normalization | Selected calibration case alongside toric code |
| Double semion | Public `pointed_quadratic.V4`, parameter `p13-q0`, has twists 1, i, -i, 1 and nontrivial F | Nontrivial associator input, cocycle/string-net construction and a separate input-to-center relation | Optional additional coverage when an associator-sensitive consumer needs it; requires a reviewed microscopic construction and conventions |
| General direct or mechanism-guided proposal | Existing [LLM research and proposal tools](../../../prototype/autotqft/realization/lattice_program.py), independent checks and feedback/revision loop | Models beyond the selected exact-construction domain and conditional effective-model arguments | Scientific mainline; tool availability does not establish a proposed mechanism, phase or new realization |

Z3 adds calibration coverage using complete category and group-algebra
mathematics that already have repository owners. Moving from order two to
order three stays within a known construction family; it does not demonstrate
open model proposal or a new realization family. Further exact constructors
are selected for a missing validation need, not as a prerequisite for general
proposal development.
The double-semion label above describes the displayed quadratic data, not a
newly verified lattice model. A string-net construction consumes fusion data
and produces its center; that relation must be supplied separately.
[Levin and Wen, Section IV.2 and Appendix A](https://arxiv.org/abs/cond-mat/0404617v2)
provides the alternative construction context.

## Exact category input and the construction relation

Use the existing constructor with `p_parameters=[0,0]`, `q01_parameter=1`.
Its nine labels have the following explicit witness; names carry no inferred
physical semantics:

| Label | Flux f | Charge q |
| --- | ---: | ---: |
| 0 | 0 | 0 |
| e1 | 1 | 0 |
| 2e1 | 2 | 0 |
| e2 | 0 | 1 |
| 2e2 | 0 | 2 |
| e1+e2 | 1 | 1 |
| e1+2e2 | 1 | 2 |
| 2e1+e2 | 2 | 1 |
| 2e1+2e2 | 2 | 2 |

With omega=exp(2*pi*i/3), the complete presentation is

```text
(f,q) * (f',q') = (f+f', q+q') mod 3
F = 1 on every admissible associator coordinate
R((f,q),(f',q')) = omega^(f*q')
theta_(f,q) = omega^(f*q)
```

There are 81 nonzero fusion entries, 512 stored nonunit F entries and 64 stored
nonunit R entries. Unit coordinates are fixed by the source format. The
existing exact category writer, verifier, identity and retained reader remain
responsible for category evidence. `match_output` separately checks all N/F/R
against the explicit coordinate witness. It accepts no category name as proof
and performs no implicit gauge or relabeling search.

The mathematical input to the lattice construction is **Vec(Z3)** with trivial
associator; the intended bulk output is **Z(Vec(Z3))**. The nine-object target
is not itself the three-object fusion input. In this matched presentation,
the standard one-dimensional positive fusion-space metric and trivial
duality maps give d=1 and the displayed ribbon twists. These additional
structures are a construction-specific interpretation, not a generic
consequence of the retained reader.

The previously retained rank-nine `p11-q0` control has the same fusion rules
and F=1, but its R table differs. Its quadratic trace is omega^(f*f+q*q), whose
normalized Gauss sum is -1; the selected target's sum is +1. It must not be
substituted merely because its rank and group match. Failure of this
construction matcher means no match under the declared witness, not invalid
category data or a general lattice-realization obstruction.

### Preserve the modular convention

Let B_ab=R(a,b)*R(b,a)/3 be the normalized positive-monodromy matrix, and
Theta=diag(theta_a). The existing
[EGNO convention binding](../../SCIENTIFIC_REFERENCES.md#egno_modular_s_twist_projective_datatensor_categories_2015_sections_8_13_8_17)
pairs B with Theta^(-1) as modular-group generators; see
[Proposition 8.17.2](https://math.mit.edu/~etingof/egnobookfinal.pdf#page=249).
Alternatively, complex-conjugate B pairs with Theta. These choices must be
labelled before comparison with a numerical geometry/path convention.

For this target, B^2=C and (B*Theta^(-1))^3=C, where C maps each anyon to its
dual. But (B*Theta)^3=I, and C is not I. An initial diagnostic that combined
positive B and Theta with the wrong relation failed; the explicit paired
conventions pass exactly. The previous real, self-dual V4 example cannot expose
this distinction. No category, root embedding or physical model was changed
to satisfy the check. This reuses the repository's existing convention design;
it does not introduce a new modular-data contract or a measured S/T result.

## Microscopic space and local operators

Use a square reference cell with a horizontal edge at (1/2,0) and a vertical
edge at (0,1/2). Every edge carries an orthonormal basis |g>, g=0,1,2, with
the complete tensor-product space retained. No gauge-sector projection is
part of the physical Hilbert-space definition.

```text
X|g> = |g+1 mod 3>
Z|g> = omega^g |g>
Z X = omega X Z
X = [[0,0,1], [1,0,0], [0,1,0]]
Z = diag(1, (-1+i*sqrt(3))/2, (-1-i*sqrt(3))/2)
```

The generator constructs every X^k and Z^k matrix from the order, including
their inverses and identities. The square-cell choice, shape and couplings
are proposal choices, not properties forced by the target category.

For a cell r and positive coordinate directions ex,ey, define

```text
U_r = X_h(r) X_h(r-ex)^(-1) X_v(r) X_v(r-ey)^(-1)
V_r = Z_h(r) Z_v(r+ex) Z_h(r+ey)^(-1) Z_v(r)^(-1)
P_r = (I + U_r + U_r^2)/3
Q_r = (I + V_r + V_r^2)/3
H   = -sum_r P_r - sum_r Q_r
```

P is the gauge average and Q projects onto zero oriented flux. Their Hermitian
projector properties and compatibility matter: simply placing the non-Hermitian
U and V into the Z2 Pauli formula would change the physical definition.
[Kitaev, Section 4, Eqs. (9)--(14)](https://arxiv.org/abs/quant-ph/9707021v1)
is the construction source.
`scientific-ref:Kitaev_cyclic_double_construction@arxiv_quant_ph_9707021v1`
Our vertex generator uses the inverse group element relative to the paper's
arrow convention, which permutes the complete average. The Hamiltonian differs
from the paper's positive penalty convention by -(Nv+Np)*I. No string/ribbon
operator or braiding measurement is generated by this sample.

## Mechanical output and independent checks

The sample produces ordinary `lattice-model@v2`: explicit local matrices,
oriented support offsets and 2*n term definitions, each with coefficient -1/n.
The k=0 identity contributions are included once per vertex and face. All
powers are enumerated; adding `hc` would double-count adjoints already present
in the group sum. Shape (2,2) has eight local factors and dimensions 256 for
n=2 and 6561 for n=3. Other shapes >=2 can be defined without allocating a basis
or matrix; the sample's chosen order/geometry domain does not constrain the
general contract.

The independent formula acts on integer edge configurations, without reading
generated supports or matrices. It averages modular shifts around each vertex
and uses a Boolean zero-flux test at each face. The declared reference factor
index is 2*(x+Lx*y)+direction, with h=0 and v=1. Whole-column comparison checks
the actual operator in that basis, including periodic seams and constant
terms. Matching spectra alone would not discharge this obligation.

The order-two regression requires

```text
H_generated = H_released_toric/2 - (Nv+Np)*I/2
```

at the released zero-field Jv=Jp=1 point. This explicitly accounts for the
projector-versus-Pauli normalization. Other controls cover label renaming with
a supplied witness, nonmatching category data, missing R, duplicate coordinates,
local clock/shift algebra, Hermitian idempotence, and erroneous inverse or
missing-average terms. All generated vertex/face overlaps also pass the exact
Weyl-exponent commutation condition on two selected cellulations. Selected-state tests are labelled as such; they do not
stand in for a complete 6561-column qualification.

The [executed review qualification](../../reports/cyclic-double-proposal-review-2026-09-08.md)
records the actual complete category, model files, all-column comparisons and
nonmatching retained-category control. Execution qualifies these bounded
mechanisms; current numerical coverage and open work remain in
[status](../../../STATUS.md) and the roadmap.

## Numerical calibration and reuse

To extend this calibration through numerical feedback, bind the checked
physical file to an existing capable numerical consumer, preserving basis,
coverage and residual checks. Under the stated ribbon interpretation the
theory predicts torus dimension nine, total quantum dimension three and conditional
TEE constant ln(3). These predictions stay outside the physical contract;
numerical selection must retain competing low-energy interpretations.

The first spectral study should state the tested size/geometry, low-energy
splitting, isolation gap, coverage and quality. Scaling, stability, larger
local probes and anyon-sensitive measurements follow the actual missing
evidence and cost. S/T and TEE require their existing applicability checks.
A single exact-model control is not an automated phase-discovery result.

Reuse the demonstrated category input/output relation, proposal/assembly
bindings and independent conformance where a concrete consumer needs them.
The general proposer must also admit candidates without a quantum-double
construction witness, including noncommuting Hamiltonians. Direct,
LLM-assisted and mechanism-guided proposals retain the existing method-neutral
checks; these two samples do not establish one preferred proposal algorithm
or justify a universal constructor registry or formula translator.
