# Independent receiving of a fixed-partial-F obstruction

19 October 2026, on theory baseline `12d02164f`. This finite research-receiving
unit changes no production mathematics, acceptance rule, constructor or host.
It does not restart the stopped UMTC campaign or undertake issue #344 P&D.

## Question and result

The stopped rank-11 campaign reported an obstruction to extending one **early,
fixed-gauge partial F table**. The earlier replay reconstructed its equations
but reused the original research arithmetic/kernel. Is that obstruction valid
under an independent implementation, and what mathematical input does it need?

**Yes, for this exact partial table.** The new checker reads eight selected
original files directly from their cold archives, without extraction. It uses
SymPy arithmetic in `Q[z]/Phi_35(z)` and the embedding `z=exp(2*pi*i/35)`;
Arb certifies real signs, not approximate vanishing. It imports no stopped
research source, old verifier, saved linear-equation coefficients, elimination
algorithm or success flag.

It recomputes all multiplicity contractions of five pentagon entries for
inputs `(1,1,2,2)` and output `1`. The equation indices in the original list
are `0,1,3,4,26`. There are 27 contraction terms, using **34 fixed F values**
from the original 4,944-coordinate partial table and four unfilled coordinates:

```text
F(1,h,2; 1)[2,1; 1,1,1,1], h = 7,8,9,10.
```

The bracket notation lists the two intermediate labels followed by the four
vertex multiplicity indices, all in the retained source-row convention. An
absent F value is an unconstrained variable, never zero. No R, metric or
modular-data assumption enters this local contradiction.

The recorded nonzero row scales and a common nonzero radical for the unknowns
reduce these equations to a `5 x 4` linear system over `Q(zeta_35)`. Its
coefficient rank is **4**, while its augmented rank is **5**. The weighted
combination eliminates all four unknowns and reproduces the negative of the
recorded right-hand-side residual. Its exactly computed squared norm has the
certified enclosure

```text
[3.747472706413871740225260271599830476569903743190259939257350554e-5
 +/- 8.44e-69].
```

This is inconsistent even if the missing F values are allowed in a larger
field or in C: the nonzero exact residual does not restrict unknowns to the
base field. Each of the five four-row subsets instead has coefficient and
augmented rank 4. Thus the five equations form a minimal inconsistent subset
**among these selected equations**, not a globally smallest obstruction.

## Dependencies and adverse checks

- All 14,641 associativity entries of the supplied N are checked exactly.
- All 246 declared radicands are exactly real and positive in the declared
  embedding. All 44 supplied normalization relations have independently checked
  square identities and positive branches. Recorded interval strings and
  certification Booleans are not trusted.
- The 34 fixed values come from 22 pilot, two remaining-gauge and ten repaired
  mixed-extension coordinates. The rotation file contributes radical
  normalization premises but no F coordinate to these five entries. Exact
  coordinate/source lists are retained in the result.
- Releasing **each of the 34 fixed values in turn** into a fresh independent
  variable prevents this particular weighted certificate from cancelling all
  unknowns. This identifies its fixed-data dependence. It does not prove that
  changing any one value repairs the table, or that another contradiction
  would disappear.
- Five individually altered equation weights fail cancellation. Negative
  radical branches, a false radical square relation and an inexact coefficient
  are rejected. Missing coordinates remain symbolic, including quadratic
  occurrences; known zero and unknown are tested separately.
- A separate binary-fusion-tree matrix implementation checks the contraction
  formula against **all 1,846 entries** of a multiplicity-two control. Its F
  values are deliberately rational and incoherent, yielding 1,233 nonzero
  residues; comparison therefore cannot pass merely by returning zero. The
  four indexing/arithmetic tests pass in 0.264 s. They use no native subprocess.

The original-file audit completed in **9.857 s**, including archive reading,
all exact checks, ranks and single-coordinate release controls; peak RSS was
122,929,152 bytes. The first author run exposed an experimental Python
`int / ANP` type error, corrected to field-one division before the successful
run. It was not a mathematical failure or a production defect.

## Meaning and finite stopping point

One cannot complete this fixed early table merely by filling its holes:
at least one of the 34 stated fixed values must change (with the stated N,
coefficient embedding and convention held fixed). This is useful construction
feedback and a small independently replayable negative result.

It is **not** proof that the fusion ring is noncategorifiable, that a later
corrected/common-gauge table fails, that any complete category is new, or that
the campaign obtained a UMTC. No later table or full category was checked.
The contradiction itself was already a campaign result; this unit adds
independent original-data receiving, explicit dependencies and subset ranks,
not a claimed new theorem. Independent reviewer approval is still distinct
from the author's second implementation.

This unit was chosen over another known-family scaling control because it
closed an actual assurance gap in a failed construction. Stop here: do not
generalize the checker into a new framework or use it to start billions of
pentagon checks. A future construction study must name a distinct unresolved
question and identify which fixed data it changes. The separate #352 historical
retention dispositions remain open; the selected producer/transfer repairs do
not need repeating. The conditional generator-pentagon shortcut remains
unadopted.

## Replay and retention

Use the configured theory environment and a disposable output destination:

```sh
"$AUTOTQFT_PYTHON" -B docs/reports/evidence/umtc-campaign-2026-10-18/obstruction_audit.py "$THEORY_ARCHIVE" --output "$AUDIT_OUTPUT"
PYTHONPATH="prototype:docs/reports/evidence/generator-pentagon-2026-10-19" \
  "$AUTOTQFT_PYTHON" -B docs/reports/evidence/umtc-campaign-2026-10-18/obstruction_audit_test.py
```

`THEORY_ARCHIVE` denotes the retained `stopped-theory-members-20261017` directory;
`AUDIT_OUTPUT` must not exist. The original inputs remain in `member-14.tar.gz`
(six selected certificate/equation/F files), `member-13.tar.gz` (one radical
descent file) and `member-19.tar.gz` (N). The checker names each selected member
explicitly. These private archives are not publication artifacts.

Retain the two claim-scoped scripts and
[compact result](evidence/umtc-campaign-2026-10-18/obstruction-independent.json).
No expanded archive, checkout, environment copy or duplicate category DB was
created; original bytes remain read-only. This is not authorization to delete
other archived research or its replay obligations. The maintained core and
its complete-category consumers are unchanged; no full native/release suite
or live-agent experiment is claimed.

The ordinary common development gate, source-lifecycle inventory, task ledger,
scoped privacy scan and diff checks pass. The new scripts, compact result and
report total about 45 kB; no large scientific output or transient staging
directory was retained. Remote publication and independent review are separate.

## Nonzero dependency check — 20 October

A bounded author-side follow-up checked an additional logical distinction:
the declared radical relations prove the cancellations used above, but need
not be a complete presentation of every possible relation. A nonempty symbolic
remainder alone would therefore not prove a coefficient nonzero.

Replaying the unchanged original-file audit with an observer on `combination`
showed that all nonconstant coefficients left by the 34 single-coordinate
releases are single radical monomials: 59 coefficients total. For each
`c * sqrt(product r_i)`, the exact value `c * conjugate(c) * product r_i`
passed `Radicals.positive`. Every release has at least one such coefficient.
Thus these particular nonzero claims do not assume completeness of the radical
normal form. The original contradiction and ranks 4/5 also passed again.

This check took 10.833 s with 121,896,960 B peak RSS, used the existing eight
original files without extraction and wrote no persistent output. No production
change, stronger exclusion, new category, novelty or independent-review claim
follows. The check does not establish that releasing one coordinate suffices
to make the entire table coherent.

## Executable dependency qualification — 20 October

The finite followthrough on received baseline `da817578a` makes that nonzero
argument part of the replay. Both the altered-weight adverses and the
single-coordinate release checks now certify each remaining nonconstant
coefficient by its exact monomial squared norm and a rigorously positive
enclosure. A symbolic remainder with more than one unreconciled radical
monomial is refused as unproved, not accepted as nonzero. No complete
presentation of the radical relations is assumed.

The discriminating negative control omits the relation between `sqrt(8)` and
`sqrt(2)`: `sqrt(8) - 2 sqrt(2)` then has nonempty symbolic support although its
value is zero. The old support-only test would accept that support; the new
check refuses it, and adding the verified relation reduces it to zero.
Complex-coefficient norms, zero coefficients and constant-versus-variable
scope have separate controls. The former original-data result was not
refuted: its coefficients pass the stronger executable check.

All six focused tests pass in 0.281 s, including all 1,846 independent
multiplicity-two tree comparisons (1,233 nonzero residues). Original rank-11
replay passes in 9.692 s with 122,634,240 B peak RSS: 59 certified nonzero
coefficients across all 34 releases, and unchanged coefficient/augmented
ranks 4/5. It reads the same eight archived inputs without extraction and
writes no new result copy. The historical compact result remains unchanged.

This closes the selected assurance gap in the claim-scoped audit, not a
production-verifier defect, broader exclusion, repaired complete F table,
new category or independent reviewer acceptance. The five selected equations
and the original categorical scope remain unchanged. No further table search,
core arithmetic layer, known-family rerun or campaign is triggered.

The ordinary common development gate passes locally, including its bounded
shared numerical controls; no remote job or new scientific environment was
needed. Scientific-reference, lifecycle, task-ledger, scoped privacy and diff
checks pass. This local followthrough has not been published or independently
reviewed.

## Selected-source review delivery — 20 October

The nonzero-assurance gap and its repair are tracked in
[issue #395](https://github.com/TanTsiChen/autoTQFT/issues/395). This delivery
contains the corrected audit from the outset; it does not change production
arithmetic or verification. Its review base includes
[PR #397](https://github.com/TanTsiChen/autoTQFT/pull/397) because the adversarial
test reuses that research's independent `Trees` implementation. This is a
test-source dependency, not reliance on the proposed pentagon reduction.

On the selected source, all six focused tests pass in 0.267 s, including
1,846 independent contractions and 1,233 nonzero residues. The eight-original
file replay again reconstructs the five equations with ranks 4/5, verifies
all 246 positive radicands and 44 relations, and certifies 59 nonzero release
coefficients. It takes 9.666 s and 120,274,944 B peak RSS, without archive
extraction or a new result copy. The historical compact result is unchanged.

The publication scope remains this fixed early table. Independent reviewers
need the named original archive members to repeat the original-data audit;
the small arithmetic and contraction controls run from repository source.
No complete category, later table, ring exclusion, novelty or independent
mathematical approval is claimed.

## Actual partial-data method consumer — 20 October

After receiving #405, a finite consumer qualification uses this original
rank-11/max-multiplicity-four problem instead of another known complete-category
control. The question is whether a reusable experimental method can derive and
return the obstruction from necessary mathematical input alone.

The [method](evidence/umtc-campaign-2026-10-18/obstruction_method.py) receives
34 original fixed F values, 12 needed positive radicands, N and the five chosen
pentagon coordinates: **24,636 compact JSON bytes**. It receives no stored
equation coefficients, row scales, elimination weights, ranks or conclusion.
Selection of this historical problem is informed, not a blind discovery
experiment. The driver checks the selected normalized values against the
original data and its verified radical relations.

The method regenerates all 27 contraction terms using the public pentagon
tool, derives row scales from coefficients and computes a left-nullspace
witness over `Q(zeta_35)` using SymPy. It finds ranks **4/5** and the same
certified nonzero squared norm. A separate contraction implementation replays
the returned weights against the original F values; the method and checker
share the already-audited radical arithmetic. This is independent equation
and certificate checking, not two independent arithmetic backends or reviewer
approval. Multi-monomial unresolved remainders are not assumed nonzero.

### Real intake gap and bounded repair

The first actual method invocation failed before computation: small parameters
are limited to 4 KiB, while `input_files` accepted only a completed category or
an existing framework finding. Ordinary external partial mathematical data
was neither. This reproduced adapter gap is tracked in
[#406](https://github.com/TanTsiChen/autoTQFT/issues/406).

The repair extends the existing file selector with `input_path` relative to
the current run or an explicitly authorized research root. It reuses existing
relative-path, regular-file, finite-JSON and confinement owners. Raw bytes
are frozen once per call and shared by its slots; parsed payloads are released.
Small parameters remain bounded. No data is embedded in source, no finding is
fabricated, and no new configuration, registry, source lock or mathematical
authority is added. Required originals stay under the creator's existing
scientific-input lifecycle, not an automatic per-attempt copy archive.

### Results and stopping boundary

The [actual consumer driver](evidence/umtc-campaign-2026-10-18/obstruction_method_consumer.py)
exercises confined execution, selected feedback, reading the method's original
report and unchanged source reuse from an authorized second run. Both executions
return the same untrusted certificate. No candidate, category verdict or
validation entry is created.

All five single-equation deletions return consistent selected systems.
Releasing the tested fixed coordinate produces a nonlinear, undecided system.
The independent checker rejects a changed weight, changed norm and the
original certificate after that fixed value is released. Actual confined
controls preserve consistent/undecided reports and classify an inexact F
coefficient as an implementation failure, not a mathematical refutation.

The retained [compact result](evidence/umtc-campaign-2026-10-18/obstruction-method-consumer.json)
records **0.218 s** for the original method invocation including input
preparation, **11.794 s** for the complete qualification including original
archive reads, and **130,269,184 B** parent peak RSS. This closes an intake
blocker; it is not a measured algebra speedup or general completion algorithm.
Twenty-six Python checks and 34 DSH policy/schema controls pass, including
the independent 1,846-entry tree comparison, raw-byte/Unicode/large-integer
preservation, authorized reuse, frozen multi-slot input, malformed UTF-8/JSON,
traversal/symlink refusal and confinement. The common development gate passes.

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" -B \
  docs/reports/evidence/umtc-campaign-2026-10-18/obstruction_method_consumer.py \
  "$ORIGINAL_ARCHIVES" "$FRESH_RESULT"
```

Only the small result and recoverable study source are retained. All generated
worker roots, staged inputs, method copies and temporary reports are disposed;
the three original archives are read-only and unchanged. This unit ends here:
no full-table/center solve, stopped-pool restart, model experiment, new theorem
or category, trusted-verifier adoption, #344 P&D or joint release is claimed.
The isolated publication source is based on the received #405 merge
`59b40a39c`. It extracts only the existing original-data reader from `audit()`;
the arithmetic, contractions and checks are unchanged. An original-file replay
before and after this extraction gives identical scientific fields, excluding
timing and RSS. No later local coordinate/phase research is included.

On this publication source, all 26 Python and 34 DSH checks pass again.
The actual consumer replay takes 12.061 s (0.244 s for the original confined
invocation), with 129,515,520 B parent peak RSS. Every scientific result matches
the retained compact result, excluding timing and RSS; the latter is preserved
unchanged. The existing original-file audit also passes in 10.503 s.
Publication and independent review do not claim a live-model experiment, full
release qualification or downstream research adoption. The reused publication
checkout is needed only through review/merge; its environment is reused, not
copied. Disposable repeat outputs are removed after result comparison.
