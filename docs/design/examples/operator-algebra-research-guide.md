# Finite operator research tools

The implementation is the public `evaluate` function in
[`backends.operator_algebra`](../../../prototype/autotqft/backends/operator_algebra.py).
It accepts a caller-supplied exact scalar parser and has no category or
lattice-family dependency. The [DSH verbs](../../../prototype/autotqft/realization/lattice_program.py)
are thin research-role adapters.

These optional operations answer specified algebraic questions. They do not
require a completed lattice model or a solvable construction. A relation that
fails is a result about that relation, not a candidate or phase verdict.
The physical lattice contract, proposal submission and numerical roles are
unchanged. Finite, effective, asymptotic and perturbative statements must retain
their different scopes; this pilot implements only finite exact relations.

Write a JSON problem with the existing `write` tool. `algebra_check(problem=...)`
checks it; `algebra_solve(problem=...)` solves for one unknown linear operator;
`algebra_expand(problem=...)` exposes ordinary tensor expressions for named
operators, including parity strings. All accept `seconds` up to 60, default 30,
and retain complete inputs, kernel
source and results through the existing research-record writer. Budget failure
or unsupported input is a nonresult. None of these operations is compulsory.

The problem contains:

- `spaces`: named finite local spaces. Each has `operators`, mapping names to
  literal square matrices, and optional `parity`, one +1/-1 per basis state.
  Entries use the existing lattice scalar grammar: integers, written decimals,
  `{"rational":[p,q]}`, `{"complex":[re,im]}`, `sqrt`, `phase_pi`, `add`, etc.
- `sites`: the ordered list of local-space names. Odd components automatically
  receive the preceding parity factors; do not append a second JW string.
- `operators`: named expressions, required and nonempty for expansion and
  optional otherwise. Names mean only their definitions.
- `relations`: a nonempty list of `{"left": expression, "right": expression}`
  for check/solve. Omit this field for expansion; even an empty list is rejected
  so a request cannot appear to check constraints it does not evaluate.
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
The finite linear solver requires fixed exact coefficients. If a custom scalar
parser leaves free parameters in its matrix or right-hand side, it returns an
unresolved rank-stratum question instead of claiming complete branch coverage.
Parameterized expression expansion still works. General parameter derivations
use the existing confined mathematical calculation path with explicit conditions.

Exact constant arithmetic is not confined to a chosen number field. When
ordinary simplification cannot decide zero, the kernel asks SymPy for an exact
algebraic-number representation. Elimination uses the same zero test as operator
residuals. This handles different roots of unity without an order whitelist;
it does not use a numerical tolerance. Expressions outside the available exact
decision methods remain unresolved. These method limits do not restrict the
separate, open library/program calculation interface.

Output basis IDs are defined by the returned `local_basis_matrices` and ordered
`site_dimensions`. Residuals, expanded operators and solution directions are
sparse tensor sums in that explicit basis. No full many-body Hilbert matrix is
constructed. Each expanded operator has `terms` and `support`, the ordered-factor
indices on which some nonzero tensor term has a nonidentity basis element.
This is support in the supplied ordering, not a geometric locality verdict.

For dimension two the returned matrices define IDs `0,1,2,3` as `I,X,Y,Z`.
With local annihilation matrix `[[0,1],[0,0]]`, parity `[1,-1]` and three ordered
factors, expansion of `c_0^dag c_2` retains the middle `Z_1`; expansion of
`n_0 n_2` has support `[0,2]`. Products of any finite degree use the same
operation. The result is an **ordinary** tensor expression: do not grade it a
second time. Spinful and mixed spaces use their actual matrices and parities.
Expansion does not implement the inverse fermion-word transformation or select
a physical boundary/parity sector.

Finite factor counts, positive local dimensions and supplied linear spans have
no hard-coded size whitelist. Each query has explicit budgets of 100,000
canonical multiplication contributions and 8,192 intermediate
terms, in addition to its process budget. These are pilot tool limits, not
physical restrictions or lattice-contract requirements. Infinite occupation
spaces, family-size proofs, antiunitary action search and general nonlinear
completion are not implemented. A finite bosonic truncation proves only the
specified finite representation, not the untruncated CCR.
