# Finite operator research tools: pilot interface

The implementation is the public `evaluate` function in
[`backends.operator_algebra`](../../../prototype/autotqft/backends/operator_algebra.py).
It accepts a caller-supplied exact scalar parser and has no category or
lattice-family dependency. The DSH verbs are thin research-role adapters.

These optional operations answer specified algebraic questions. They do not
require a completed lattice model or a solvable construction. A relation that
fails is a result about that relation, not a candidate or phase verdict.
The physical lattice contract, proposal submission and numerical roles are
unchanged. Finite, effective, asymptotic and perturbative statements must retain
their different scopes; this pilot implements only finite exact relations.

Write a JSON problem with the existing `write` tool. `algebra_check(problem=...)`
checks it; `algebra_solve(problem=...)` solves for one unknown linear operator.
Both accept `seconds` up to 60, default 30, and retain complete inputs, kernel
source and results through the existing research-record writer. Budget failure
or unsupported input is a nonresult. Neither operation is compulsory.

The problem contains:

- `spaces`: named finite local spaces. Each has `operators`, mapping names to
  literal square matrices, and optional `parity`, one +1/-1 per basis state.
  Entries use the existing lattice scalar grammar: integers, written decimals,
  `{"rational":[p,q]}`, `{"complex":[re,im]}`, `sqrt`, `phase_pi`, `add`, etc.
- `sites`: the ordered list of local-space names. Odd components automatically
  receive the preceding parity factors; do not append a second JW string.
- `operators`: optional named expressions. Names mean only their definitions.
- `relations`: a nonempty list of `{"left": expression, "right": expression}`.
- `unknown`, only for solve: `{"name":"Q","basis":[expression,...]}`. Its
  coefficients are real unknowns. Include both O and iO when that is the intended
  complex search space. All constraints must be linear in these coefficients.

An operator expression is 0, 1 (identity), a defined name, or exactly one of:

```json
{"local": [0, "A"]}
{"sum": ["H1", "H2"]}
{"product": ["A", "B"]}
{"scale": [{"rational": [1, 2]}, "A"]}
{"adjoint": "A"}
{"commutator": ["H", "Q"]}
{"anticommutator": ["A", "B"]}
```

Products use the written order (rightmost acts first). The commutator is AB-BA;
the anticommutator is AB+BA. These operations are explicitly selected, not
inferred from parity. Reference cycles and undefined names are invalid.
Operand collections are JSON arrays. `scale` has exactly two operands; an
extra operand, a mapping in place of an array, or a Boolean factor index is
invalid and must never be silently reinterpreted.

A complete one-factor check, with arbitrary user-chosen labels, is:

```json
{
  "spaces": {"s": {"operators": {"a": [[0,1],[1,0]], "b": [[1,0],[0,-1]]}}},
  "sites": ["s"],
  "operators": {"A": {"local": [0,"a"]}, "B": {"local": [0,"b"]}},
  "relations": [{"left": {"anticommutator": ["A","B"]}, "right": 0}]
}
```

To search, add an `unknown` with a defined basis and use that name in relations.
The known side can be a Hamiltonian, a proposed charge or any supplied operator.
The output describes the affine solution space, coefficient freedom and actual
operator freedom separately. Redundant basis coefficients and the zero operator
are not independent conserved quantities. There is no all-symmetry claim outside
the declared span, and no inference of integrability from a conserved quantity.

Output basis IDs are defined by the returned `local_basis_matrices` and ordered
`site_dimensions`. Residuals and solution directions are sparse tensor sums in
that explicit basis. No full many-body Hilbert matrix is constructed.

The initial computational profile supports 1--32 ordered factors, local
dimension 1--8, and at most 64 unknown real coefficients. Each query has explicit
budgets of 100,000 canonical multiplication contributions and 8,192 intermediate
terms, in addition to its process budget. These are pilot tool limits, not
physical restrictions or lattice-contract requirements. Infinite occupation
spaces, family-size proofs, antiunitary action search and general nonlinear
completion are not implemented. A finite bosonic truncation proves only the
specified finite representation, not the untruncated CCR.
