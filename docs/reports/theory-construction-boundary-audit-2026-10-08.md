# Theory construction and receiving boundary audit — 2026-10-08

The findings below record the earlier `308a2eb30` audit. They were repaired and
independently reviewed before PR #157 merged at `21538dcdc`; they are no longer
merge blockers. See the [repair and merge receipt](#repair-and-merge-receipt).

## Decision and scope

The complete mathematical core and its independent proof product should be
retained. The research-to-product boundary is not yet ready for acceptance:
the reported null-witness defect is confirmed, and a second reproducible
defect lets optional construction information prevent reuse of a valid category.
Neither reproduction invalidates the category proof. Both prevent useful
research from continuing through otherwise supported consumers.

This audit is against PR #157 at
`308a2eb30f3bf4d3bc18be56c3f9ffcbcc4fdd24`. It also compares the relevant
files with the live theory owner, whose committed head is `f741ec12c` but whose
working changes are not represented by that commit. Thirteen of fourteen
selected files are byte-identical, including the verifier, proof reader,
research-input reader, retained-input selector and method consumer. The
construction-information helper differs; its older owner version also fails
the partial-basis control described below. Do not substitute the owner's HEAD
for the audited publication snapshot.

The review follows complete input, construction, verification, retention,
original reading, method reuse and category-to-lattice handoff. It does not
requalify every mathematical algorithm, perform a new high-rank search or
run a live-model E2E. It changes no production implementation, owner working
tree or retained scientific database. The optional fermionic extension remains
a separate delivery from this core audit.

## Confirmed findings

### P2 — Research rereading gives null a different meaning from construction

Location: `prototype/autotqft/search/programs/validate.py:410–412`,
`read_validation_input`.

The input owner defines a null optional witness as not supplied. Construction
can therefore derive a binary splitting basis from representation coordinates
and pass that basis to the verifier. Rereading instead treats the presence of
the original field as an explicit supplied witness and compares null with the
derived basis. It rejects an unchanged, complete positive result.

The existing independent review demonstrated this on D(A4). This audit repeats
the same boundary with a smaller real construction: a complete matrix-indexed
C2 presentation restricted to its full simple set, with one-dimensional module
and splitting coordinates. The Worker constructs and verifies every case with
the native matrix verifier; no verification outcome is mocked.

| Original `splitting_basis` field | Native proof | Derived/supplied basis retained | Direct category export | `inspect_category_run` |
| --- | --- | --- | --- | --- |
| Omitted | PROVED | Yes | Succeeds | Succeeds |
| `null` | PROVED | Yes | Succeeds | Fails |
| Explicit correct basis | PROVED | Yes | Succeeds | Succeeds |

The failure is `complete proof changed its supplied mathematical witness`.
The proof has not changed. The same research-input reader is used by matrix
comparison of research occurrences; the original independent review covers
that affected consumer. This audit directly repeats the handoff failure.

This is a disagreement about provenance and input meaning, not a pentagon or
hexagon failure. The proof's actual mathematical input and the research
parameter that led to it are different objects. A reader must not interpret
an absent proposal witness as a claim that no derived witness was used.

### P2 — Optional construction enrichment can block mathematical input reuse

Locations:

- `prototype/autotqft/search/programs/retained.py:95–114`, `retained_roots`;
- `prototype/autotqft/evidence/construction.py:67–79`, `splitting_basis`;
- `prototype/autotqft/search/programs/method_development/verbs.py:933–947`,
  the public method-input consumer.

Selecting a retained category as a method input first reads its original proof
and original mathematical inputs. If there is no retained fusion witness, the
selector also attempts to derive one from optional construction information.
That helper assumes its representation data is a complete dictionary with
module dimensions. A valid optional record can contain an unsupported shape
or an incomplete research description. The attempted enrichment then raises
before the selected category reaches the method.

The proof is identical in all five controls below. It was produced by the real
native matrix verifier and retained through the official proof writer. Each
optional description was written through the construction-information writer;
no retained proof was edited or reminted to create a positive result.

| Optional construction information | Proof read, plain inventory and lattice export | Mathematical input selection | Real `run_method` |
| --- | --- | --- | --- |
| Absent | Succeed | Succeeds | Writes a candidate |
| `representation_data: null` | Succeed | Succeeds | Writes a candidate |
| Unrelated unfinished research note | Succeed | Succeeds | Writes a candidate |
| `representation_data: []` | Succeed | `AttributeError` | Same failure before execution |
| `representation_data: {fusion_basis: []}` | Succeed | `KeyError: simple_modules` | Same failure before execution |

The successful method executions use the actual confined Python backend and
read the selected parent file. They return complete candidate data; candidate
generation is not counted as a new proof. This control needs no LLM or large
category to exercise the affected public path.

The live owner's earlier helper tolerates the list case but reproduces the
partial-basis failure when reading the same original proof. Consequently the
boundary problem exists in both the owner line and the publication snapshot;
the latter additionally widens its trigger.

The optional construction record is deliberately not a representation theorem
or category-validity premise. Its supported typed projection may be unavailable
while its source bytes and the complete category remain useful. Simply adding
more exception types to `retained_roots` would be wrong: that handler skips the
entire category, turning the same coupling into an apparently empty input pool.

## Common cause and coverage gap

Both defects occur after the mathematical data have acquired a clear owner.
Downstream research adapters nevertheless reconstruct their own interpretation
of optional inputs:

1. The handoff reader reinterprets field presence instead of using the input
   owner's absence semantics.
2. The method-input selector promotes optional construction enrichment into a
   precondition for consuming an already proved mathematical input.

The reconstructed core no longer requires the old construction/receipt chain,
but these consumers still mix research origin, selected verifier input and
optional construction context. This is a substantive remaining boundary
defect; another null-specific branch alone would not complete the receiving
work.

Existing regression coverage tests the relevant components separately. Null
input controls predominantly use cases with no derived witness. Optional
metadata controls use scalar inputs, for which the matrix splitting helper
returns immediately. The missing combinations are null plus a derived matrix
witness, and incomplete optional context plus matrix method reuse. Passing
the separate tests therefore does not establish those joins.

## Boundaries that held in this review

Sixty selected existing tests passed in 30.527 seconds, with no skips. They
include independent direct mathematics and cold product reading with excluded
predecessor modules, original-byte protection, NF/NFR and conditional-parent
scope, operational nonresults, optional identity/context, real task/Worker
consumers, and construction/parameter semantic controls.

The relevant conclusions are bounded:

- Complete verification does not require a constructor, category identity or
  TQFT interpretation. A direct conditional R check does not become a complete
  NFR product without a positive, matching NF parent.
- Proof readers preserve original data and reject changed evidence; current
  construction code is not needed to reconstruct those proofs.
- Unavailable execution and incomplete mathematical input remain distinct from
  proved mathematical counterexamples in the selected controls.
- Physical interpretation does not supply missing category coherence. The
  coherent/incoherent control can have the same conditional derived physical
  data while the complete verifier correctly distinguishes them.
- Removing optional parser annotations works through proof, inventory,
  identity and lattice-task consumers. A separate proposed counterexample
  using nonempty `unrecognised` was ruled out: the original verifier correctly
  rejects it as unresolved input coordinates, so it is not a positive-proof
  consumer regression.

Explicitly requesting malformed mathematical witnesses must still be handled
at their mathematical boundary. A corrupted source binding must still fail.
Neither rule justifies making unrelated optional research metadata mandatory.
No additional confirmed actionable defect was found in the other inspected
boundaries. This is not a claim of complete theory release qualification or
of general high-rank/multiplicity performance.

## Recommended receiving correction

Preserve the current independent mathematical core. Correct the small set of
shared readers and selectors so the resulting path has these responsibilities:

```text
research parameter or direct complete input
  -> resolve actual mathematical data and selected witnesses
  -> exact verification
  -> original independent proof
  -> original mathematical input for downstream use

research provenance and optional construction information
  -> separately readable context and optional candidate witnesses
```

Use one meaning of optional absence when selecting explicitly supplied
witnesses, including during rereading. Retain the actual derived verifier input
in the proof. Preserve original source and proof bindings without rerunning a
constructor, rewriting records or inferring that a null field forbids a derived
witness.

Method reuse must retain access to original proved coordinates when optional
enrichment cannot be interpreted. A useful construction basis may still be
offered as an untrusted proposed accelerator. Its extraction must not become a
new validity gate or silently substitute for an original proof witness. Keep
explicit selection of representation data available for methods that want to
study that data. No additional framework, compatibility protocol or general
exception-swallowing layer is needed.

Theory owns these input/record and research-adapter corrections. Full-chain
receiving should verify the affected method and category-to-lattice consumers
on the corrected fixed head. Required controls are the two tables above plus
existing adverse witness, source-binding, NF/NFR and original-byte tests. Keep
both omission/null equivalence and rejection of genuinely changed non-null
inputs. These deterministic scientific joins can be tested through actual
Worker/CLI calls without waiting for a long autonomous research campaign.

Do not declare #157 merge-ready on the present audit. The evidence supports
repairing these consumer boundaries and their qualification, rather than
discarding the independently qualified core or beginning another repository
reconstruction plan. No fix, push, PR comment or merge was performed by this
audit.

## Local reproduction material

Small audit-only controls and results are retained under
`WORK/theory-boundary-audit-20261008-1mgvz329`:

| File | Purpose |
| --- | --- |
| `probe.py`, `results.json`, `probe.log` | Native matrix proof, optional-context variants and real method reuse |
| `null_join_probe.py`, `null-join/results.json`, `null-join.log` | Real construction/verification/handoff comparison for omitted, null and explicit bases |
| `owner_context_probe.py`, `owner-context-results.json` | Read-only applicability check against current theory-owner consumers |
| `focused.sh`, `focused.log`, `focused.exit` | Exact 60-test selection, passing output and exit status |
| `annotation_probe.py`, `annotation-controls/results.json` | Parser-annotation controls and rejected nonfinding |

The earlier `annotation_probe.log` records the exploratory assumption that was
disproved before the corrected control was run. It is not a reported product
defect. The retained directory is approximately 9.1 MiB and contains no source
checkout, environment copy, authentication material or copied production DB.
The active owner trees were not modified.

## Repair and merge receipt

PR #157's final reviewed head is
`3fd46638762999bff30bd8777bd577d77c70ac45`. The production repair at `a2e8f4f5`
aligns absent/null witness handling across construction and rereading, separates
proof intake from optional construction enrichment, and preserves selected-proof
handoff without making unrelated outcomes a prerequisite. Original proof and
non-null witness binding checks remain enforced. The later commits record
validation and update the affected test contract. The
[producer's chain audit](https://github.com/TanTsiChen/autoTQFT/blob/3fd46638762999bff30bd8777bd577d77c70ac45/docs/reports/theory-pr157-chain-audit-2026-10-08.md)
records the repaired joins and scope.

The producer reports 193 focused and cross-path tests passing without skips,
followed by the affected test correction and a passing ordinary native pre-push
gate on the final head. Independent reviews of that exact final head found no
remaining actionable defects. The [latest independent review](https://github.com/TanTsiChen/autoTQFT/pull/157#pullrequestreview-5457669281)
includes native controls and the rerun of its initially skipped check. These
checks do not establish a full repository release or a broad autonomous research
campaign.

With explicit user authorization, PR #157 merged on 2026-10-08 as
`21538dcdc33ded78c13b5726b5cd782278d1ca47`. GitHub reports it merged, and the
fetched main commit has the expected base and reviewed-head parents. Its tree
is byte-identical to the reviewed head (`git diff` is empty); no new test suite
was run solely for the merge. Both obsolete null-witness review threads were
resolved. The original audit and its reproduction material remain historical
evidence, not current refusal criteria.

This receipt does not integrate main into dirty owner worktrees or into the
newer full-chain working branch. That targeted consumer integration, the
separate optional interpretation in PR #158, DMRG receiving and joint
reconstruction qualification retain their own scope.
