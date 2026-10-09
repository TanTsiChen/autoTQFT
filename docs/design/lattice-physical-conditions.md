# Physical conditions alongside a lattice Hamiltonian

This defines a physical charge question, separately from H, the proposed phase
and numerical choices. A parameter named N, an initial state or a computational
symmetry block does not specify the physical filling. Use actual operators and
explicit expressions; names carry no physics.

## Declaration

The JSON object has one required field, `charges`, an array of simultaneous
conditions. Each condition contains:

| Field | Meaning |
| --- | --- |
| `sum` | A nonempty map from assigned local-space IDs to their local-operator IDs. Sum each operator over every factor assigned to its space; unlisted spaces contribute zero. |
| `value` | An exact scalar expression in the model's existing grammar, including parameters and `extent` entries. It specifies the total charge, not density unless the expression includes the appropriate factor/cell count. |
| `modulus` | Optional positive integer. Omission or 1 means additive equality; a larger integer means equality modulo that integer. Modular conditions currently require integer local eigenvalues. |

For a local number operator `F.n`, one particle per three cells on a rectangular
two-dimensional instance is:

```json
{"charges":[{"sum":{"F":"n"},"value":{"multiply":[{"rational":[1,3]},{"extent":0},{"extent":1}]}}]}
```

An integer `value` fixes total number. For an explicit number-two question use
`value: 2`. Several entries can fix separate component populations. With
integer occupation operators, `modulus: 2` and `value: 0` select even parity;
without that modulus, value zero specifies exactly zero total occupation.
For magnetization, reference the defined diagonal spin operator and its actual
normalization. Two factors per cell do not make cell filling equal site filling.

`charges: []` explicitly imposes no charge restriction. Omitting the declaration
leaves the physical scope unspecified; it does not infer a restriction from
the formula's name, the target category or a solver block. A supplied declaration
must be an object; the JSON literal `null` is not a condition document.

## Interpretation and research scope

The current interpreter supports finite local spaces and diagonal operators
with exact rational eigenvalues. It converts a common denominator into integer
charge units without rounding the physical target. Reevaluate the same formula
at every selected size. A finite target outside those charge units requires a
compatible size or a changed physical question, not rounding. This does not
prove that a nonempty sector exists.

Charge operators act at zero boundary winding. Boundary transport still acts
on H and may spoil charge conservation; it must not redefine the local charge.
A numerical consumer must establish invariance before restricting H. Silently
replacing a nonconserving H by P H P changes the problem. A fixed-charge
excitation separation, charge-addition/removal gap and unrestricted gap are
different observations.

These definitions do not choose a numerical method, geometry schedule, solver
block, resource allocation or observable. More general charge representations
need a qualified interpreter; the finite profile does not restrict lattice
construction research. An incompatible seed size does not invalidate a family.

## Authoring and reuse

Write the JSON declaration as a draft and pass its identifier through the
`physical_conditions` argument of `propose`, alongside the model and source.
An exact registered resource identifier can be reused without retyping.
The attempted revision retains the original condition bytes even when the
definition is invalid. Read the returned resource identifiers when repairing
it; an overwritten editable draft is not the previous revision's question.
Omitting conditions on a later revision does not silently inherit them.

Successful submission retains the declaration; it does not establish physical
conservation or a phase. Finite numerical input preparation jointly transports
the original H and conditions to neutral identifiers. Never combine a renamed
H-only view with conditions using the original names.
