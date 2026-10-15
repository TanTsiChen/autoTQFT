# Round 2 B2: defects, boundaries, and physical modular invariants

This is a new card search, with the round-1 weakly-integral/Witt program excluded.
Inputs are read-only. The supplied 115-ring canon is based-ring evidence only;
it does not establish associators, braidings, algebra structures, or physical realizability.

The completed ledger has **21 cards**: 14 refuted, 3 known, 3 trivial, and one
provisional survivor. C15 proposes `M(C_A) <= L(A) M(C)` for the full boundary
fusion category, where `L(A)` counts the condensate's simple summands with
multiplicity. It passes 15 complete boundary-ring checks, including five
exceptional cases beyond the elementary simple-current argument. There is no
general proof and no certified novelty claim. The candidate's first unresolved
parameter slice is a length-two noninvertible algebra in a multiplicity-free
bulk; this report identifies no globally smallest open category.

Run every Python computation in the requested environment:

```bash
<activate the local Python environment>
```

Reproduce the datasets from the repository root:

```bash
<activate the local Python environment>
python scripts/build_data.py
python scripts/exceptional.py
python scripts/audit_results.py
```

`scripts/exact.py` implements rational cyclotomic arithmetic, SU(2) fusion,
SU(3) affine Weyl folding with Gelfand--Tsetlin weights, and based-ring checks.
`scripts/build_data.py` generates the SU(2) ADE invariants, E6/E8 and resolved
D-even boundary fusion rings, SU(3) conformal branching fixtures, finite group
centralizer counts, the D(S3) Verlinde ring, binary pointed boundaries, and TY
Fourier/indicator controls. `scripts/exceptional.py` derives G2 modular data
from its Weyl group and tests exceptional boundary fusion and induction.

`scripts/audit_results.py` replays the saved induction identities and checks the
five exceptional rings by scalar associativity sums. It also audits the 21
card fields, verdict counts, final-message length, and TeX citation keys. It
writes `flagship_evidence.json`, `coverage.json`, `document_audit.json`, source
hashes, and a JSON-file hash manifest. All three commands completed in
`<local-python-env>`.

The small final message is maintained in `final_message.txt`, rather than an
additional summary Markdown file. Mathematical findings belong in `CARDS.md`
and `FLAGSHIP.tex`. Detailed exact records are in `results/`.

Evidence is deliberately separated: a named category or algebra construction
is taken from the cited literature, while its displayed integer fusion rules,
branching identities, and cyclotomic equalities are replayed here. No pentagon
or algebra-associativity solver is claimed. SU(3)_21 has dimensions, twists,
and conformal branching only; its full fusion tensor is not computed.
The 115 canon rings are independently checked as rings and do not test the
existence or universal behavior of any condensate.

Literature access and inspection limits are recorded in `results/literature.json`.
The TeX source is delivered. A local MiKTeX compilation attempt timed out after
20 seconds without producing a PDF; `results/latex_check.json` records that
limitation. Source citation checks passed, but they are not a TeX compilation.
