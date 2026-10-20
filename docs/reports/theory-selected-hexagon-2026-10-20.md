# Optional selected matrix hexagons

20 October 2026, on received main `019c82296`. Theory-owned
[#411](https://github.com/TanTsiChen/autoTQFT/issues/411) addresses repeated
mathematical indexing in optional research, not missing native verification.
The [two earlier actual R-completion studies](theory-high-multiplicity-receiving-2026-09-25.md#f-actual-completion-research-and-independent-run-accounting)
already succeeded, each implementing matrix hexagons separately. This finite
unit reuses that calculation; it does not prescribe a research method or
implement issue #344 P&D.

## Boundary and mathematics

[`completion.hexagon`](../../prototype/autotqft/completion/hexagon.py) enumerates
selected full path pairs and signed products. It takes only labels, sparse
commutative fusion multiplicities and an optional ordered input/output selection.
It does not load category records, construct an ideal, solve, normalize units,
choose coefficients or grant validity. The existing method kit freezes the
same source for optional direct use and later reuse.

For source `((c a)_e b)_d` and target `(a (b c)_g)_d`, the two paths are:

```text
braid(c,a) ; F(a,c,b) ; braid(c,b)
F(c,a,b) ; braid(c,f) ; F(a,b,c)
```

Every intermediate simple and vertex-multiplicity channel is summed.
The inverse orientation replaces each `braid(x,y)` by `inverse(R(y,x))`.
`R_inverse` keys denote entries of that entire inverse matrix, not reciprocals
or transposed entries. A method introducing inverse entries as unknowns must
also impose the inverse matrix identities. Missing F/R values remain unknown
or errors, never zero. The generator neither supplies these constraints nor
establishes a category. The native complete verifier is unchanged and does
not call the new generator.

## Checks and actual consumer

Independent dense path-map composition agrees with all **836** entries across
three fusion tensors, including multiplicities two and three, both orientations
and unit positions. Arbitrary incoherent F and nonsymmetric invertible R keep
the comparison discriminating; using the inverse of the unreversed block
changes the answer. Dense/zero sparse encodings, domain ordering, invalid
fusion/selection and absent data have adverse controls. An initial draft
grouped coordinates differently from matrix row-major order; the independent
comparison found it and the generator was corrected before qualification.

The [experimental method](evidence/selected-hexagon-2026-10-20/method.py) and
[driver](evidence/selected-hexagon-2026-10-20/run.py) use known Rep(A4), rank four,
maximum multiplicity two. This modest control was chosen to test the actual
tool boundary, not another high-rank scaling exercise. A declared diagonal
channel-gauge change makes the 2-by-2 R block nonsymmetric. Three of its four
entries are withheld; no hidden answer, constructor or proof reaches the method.

The method extracts 178 forward equations, solves the 164 that are linear in
these unknowns (rank three), then substitutes into **all 356** forward and
inverse-opposite equations. It recovers `0, 1/2, 0`; only afterward does the
driver compare with the held-out values. Actual confinement, ordinary input
selection, complete candidate intake, independent native N/F/R verification,
read-only category export and frozen-method reuse pass. Native verification
checks all 1,846 pentagons and 356 hexagons, not just the linear subset.

Controls retain their different meanings:

- Unit-only equations have rank zero: underdetermined.
- Withholding all four R-block entries leaves linear rank three: this method
  is underdetermined; nonlinear branches were not solved or excluded.
- Changing a fixed R channel gives augmented rank four: inconsistent for those
  fixed inputs, not noncategorifiability of the fusion ring.
- Missing the R table is an input error.
- A complete but altered invertible R block passes fusion and fails the
  independent verifier's `hexR (3,3,3,1)` check.

The 21 focused tests also cover existing selected pentagons, exact-field and
tensor-basis helpers, confinement and recorded-source reuse. The small
[result](evidence/selected-hexagon-2026-10-20/result.json) records actual costs
and scientific outcomes: confined completion/intake takes 0.379 s, complete
verification and cold reading 16.976 s, and the whole control (including
reuse and the independent negative check) 35.218 s, with 102,170,624 B peak
parent RSS. These are bounded-control costs, not a speedup or scaling estimate.
The common development gate, lifecycle/reference checks and diff checks pass.
An initial driver name used an uppercase letter;
the existing method-name rule refused it before execution, and the driver
was corrected. No production name/permission rule was changed.

## Finite disposition

This is a locally qualified optional tool, not a general R solver, new category,
UMTC, live-model trial, performance speedup or whole-project release. The
experimental solver is retained as research/qualification source only; it is
not installed into completion or verification. Independent PR review and
publication remain separate.

Retain these small sources/result and the existing read-only fixture.
Temporary partial inputs, Worker/reuse histories and duplicate proof files
are cleaned on success or failure. No new category DB, frozen checkout,
environment copy, campaign or remote job is needed. The next task needs a
different concrete framework/scientific value, not another automatic extension
of this known control.
