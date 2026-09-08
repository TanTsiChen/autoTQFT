# Cyclic-double proposal review and finite conformance

Date: 2026-09-08. Branch: `integration/category-realization-loop`.
Construction source: `ab58f250`, following baseline integration `b8173653`.

## Result and pending decision

The [review sample](../design/examples/cyclic-double-proposal-review.md)
generates order-two and order-three quantum-double model definitions from the
cyclic order. It does not load a prewritten Hamiltonian. A complete rank-nine
category passes the existing exact writer and supplies a positive construction
match; a previously retained category with the same fusion rules does not
match. Both generated finite operators agree with an independent integer-group
formula on every basis column.

This is a concrete, executable choice for joint scientific review. The
recommendation is order-three generation first, followed by an
associator-sensitive double-semion construction. No live proposer, universal
construction registry, autonomous formula translator, numerical phase result
or database admission has been promoted. The existing physical contract and
theory/numerical implementations are unchanged. Production ED remains with
the numerical maintainer.

## Input, generation and evidence

The new `p00-q1` parameter is supplied through the public
`pointed_quadratic_z3_z3.CONSTRUCTOR`. Its complete presentation has nine
labels, 81 fusion entries, 512 nonunit F entries and 64 nonunit R entries.
The ordinary verifier checks all 59049 scalar pentagons and 13122 scalar
hexagons, followed by existing scoped identity and retained-result assembly.
The full category/export run took 29.62 seconds in this bounded control.

The retained result has ID
`finite-symmetry-verified-category-sha256-9919a53bf0f449fcc5e935cf84793b3c34fc39ab03ce663edf987567eb5fb174`
and result-file SHA-256
`57e793de51304a55d60aabca1adbc26a531264493deee41f488c8b86f3130ff9`.
Reopening and preparation through the public category exporter preserves all
13 files; a patched-process check confirms no native process during that reuse.

The declared (flux,charge) coordinates give F=1 and
R(a,b)=exp(2*pi*i*flux_a*charge_b/3). Complete matching against this formula
qualifies the chosen coordinate/gauge relation, not general gauge equivalence.
The three-state edge Hilbert space, oriented X/Z powers, gauge averages and
zero-flux projectors are generated into the existing v2 grammar. Their source
is [Kitaev, Section 4, Eqs. (9)--(14)](https://arxiv.org/abs/quant-ph/9707021v1),
with the explicit orientation and energy translations in the review document.

| Physical control | Full product dimension | Independent columns compared | Comparison and view preparation | Model-file SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Order two, 2 by 2 torus | 256 | 256 | 0.128 s | `286488fb03fc17fb1eaebbcd49b90d09307733f7cc1734a11fa27a9ba1cb3866` |
| Order three, 2 by 2 torus | 6561 | 6561 | 5.144 s | `732c5bf960c9225bc44cf5f29affe2ecc6967d728b5630a4ea3fa2a2bfa0eddb` |

The oracle uses modular integer shifts and a Boolean zero-flux condition; it
does not read the generator's support definitions or local matrices. No dense
matrix or eigensystem is needed for this comparison. The order-two result is
also compared against the released toric definition, with the required factor
one-half and constant -(Nv+Np)/2. These measured times do not estimate ED or
production proposal performance.

The existing `prepare_proposal` binds the category input, source definition,
generated physical bytes, assembly notes and proposed construction relation.
Independent conformance remains separate. Its generic construction-declaration
status is not rewritten into a phase verdict.

## Nonmatching valid category and modular conventions

The previously retained `p11-q0` category reopens successfully with all nine
files unchanged. It shares the target's fusion rules and trivial F but has a
different R table. Its normalized positive Gauss sum is -1, versus +1 for the
selected target, under the explicitly checked positive strict pointed
interpretations. A match based only on rank or fusion would be wrong.
The code reports a nonmatch under this construction witness; it supplies no
general obstruction to realizing that other category.

An initial additional diagnostic incorrectly paired positive-monodromy B
with Theta=diag(theta) while expecting (B*Theta)^3=C. It failed. The source
N/F/R, exact root embeddings and Hamiltonian were not changed. The repository's
existing [EGNO reference binding](../SCIENTIFIC_REFERENCES.md#egno_modular_s_twist_projective_datatensor_categories_2015_sections_8_13_8_17)
already specifies inverse twists; Proposition 8.17.2 confirms this convention.
The corrected checks retain these distinct statements:

```text
B^2 = C
(B * Theta^(-1))^3 = xi_minus * C
(conjugate(B) * Theta)^3 = xi_plus * C
(B * Theta)^3 = xi_plus * I
```

Both selected rank-nine categories satisfy their correctly paired relations,
all 81 balancing equations and S unitarity exactly. C is not I, so this control
detects an ambiguity hidden by the old real, self-dual V4 example. A regression
now retains that distinction. The initial failure is a convention diagnostic,
not category refutation or a failed lattice proposal. No lattice S/T matrix
has been computed. Absolute chiral lifts remain unselected; conditional
torus counts and TEE predictions remain outside the physical contract.

## Qualification and retained work

The focused tests cover complete target matching with renamed labels,
nonmatching valid construction data, missing R, invalid coordinate witnesses,
clock/shift algebra, Hermitian projector idempotence, every local zero-flux
configuration, all vertex/face overlaps on two cellulations, the order-two
normalization, selected order-three states, malformed inverse/average terms
and modular convention pairing. The complete order-three action comparison
is a separate explicitly counted qualification, not inferred from selected
test states.

The ordinary G0/G1 development gate passes on `ab58f250`; the physical generator
and matching code remain at those qualified bytes. The final follow-up adds
the convention regression and review documentation; all 65 combined focused
tests pass, including 11 construction/convention tests. Structural inventories,
scientific references, schema conformance, current-document links and scoped
privacy controls are checked separately. The broader category-input suite's
other constructors are not rerun merely for this review; this run uses an
actual new complete input and reopens the retained comparison category.

Persistent work key `lattice-proposer-review-20260908` retains:

- `category-z3-double`, `category-export.json` and source parameter/candidate;
- `physical/order-2.json`, `physical/order-3.json` and their generated views;
- `physical-qualification.json`, with every-column counts and model bindings;
- `proposal.json`, the exact source text and `handoff-qualification.json`;
- `modular-convention-control.json`, including the failed assumption's discriminator;
- the executed `qualify.py` and `handoff.py` scripts and their bindings; and
- focused, ordinary-gate, privacy and baseline-integration logs.

Baseline integration preserves both main `d6ddd5a2` and prior full-chain
`652fd817` as ancestors. The native append-only guard rejected an attempt to
resequence from the full-chain first parent. The completed merge was instead
prepared from main: its published ledger prefix is unchanged and the two
local event bodies are appended through the committed writer. No guard was
bypassed, published history rewritten, remote ref changed or unrelated
worktree edited.

The next action is the agreed construction review. After that decision, use
the demonstrated mechanism to define a bounded live proposer and bind a
separate staged numerical study. The review sample itself neither measures
a finite-size gap nor establishes an unknown candidate's low-energy TQFT.
