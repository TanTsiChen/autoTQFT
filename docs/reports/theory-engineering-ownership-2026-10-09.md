# Theory input and evidence ownership repair — 2026-10-09

## Scope and delivery state

This finite follow-up implements theory issues
[#167](https://github.com/TanTsiChen/autoTQFT/issues/167),
[#168](https://github.com/TanTsiChen/autoTQFT/issues/168),
[#169](https://github.com/TanTsiChen/autoTQFT/issues/169) and
[#170](https://github.com/TanTsiChen/autoTQFT/issues/170).
Baseline is `2a39fbbb586715e561449a9903a6448883b45d58`; its executable theory
owners match the received #164 main baseline `0499f0a96`. The research/report
publication #166 is separate and contains none of these fixes.
The independent repair publication branch is
`fix/theory-input-evidence-ownership-20261009`, based on merged main
`20d9512cc8e969e4936c465d1e643cf9b94e6bb0` (#165 and #166). Transferring the
fixes preserves all new full-chain changes and leaves the twelve repaired
production/test files identical to the locally qualified version.

Implementation, selected qualification, independent review, publication and
main receiving are complete in [PR #212](https://github.com/TanTsiChen/autoTQFT/pull/212),
merged as `8f468f28562083b9782ceebcf58ba29bd4c170a9`. Issues #167–#170 are closed.
This is not joint release acceptance. No original category/proof/DB, active
research source, numerical implementation or mathematical kernel changed.

## Whole-chain ownership and analogous cases

| Boundary | Repair and retained obligation |
| --- | --- |
| Research preparation → verification (#167) | Finish parsing/construction in one local preparation scope. Pass immutable input/witness bytes and required construction metadata; release otherwise unused parsed spec, parameter, auxiliary trees and constructor aliases before verification. The structured CLI and Worker share parameter preparation; direct supplied input has the same lifetime boundary. |
| Conditional double braiding (#168) | Scalar and matrix queries validate and account for all N/R coordinates without reading F. Exact double-braiding arithmetic is unchanged. Full category validity and strict-unit identities remain separate premises; this query cannot verify a category. |
| Candidate/proof → comparison (#169) | Parsing does not emit unused bytes. The consumer reuses the checked presentation/indexing, including retained-parent selection. Original candidate/proof values, scope and supplied witnesses still have to match. |
| Parsed category → public consumer (#169) | The optional abelian-label claim uses the already parsed spec and bound subject. Public comparisons share a typed JSON-value comparison rather than encoding both complete inputs. Boolean/integer/float distinctions, signed floating zero and opaque Unicode remain distinct. |
| Retained evidence (#170) | Load each original payload once into record-owned immutable bytes. Build checks bytes before encoding, without decoding its own output. Routine predicate diagnostics use `checks`; explicit `body` inspection still returns the original wire body. Original envelope format, addresses, parent closure and saved bytes are unchanged. |

The review followed direct and research entry, optional constructors, generic
and witnessed verification, NF-parent reuse, retention, comparison and category
export/handoff. Remaining independent original-input reads are necessary:
candidate and proof are distinct inputs; a fresh retained-record read checks
its original evidence rather than consulting an in-memory validity cache.
The archived comparison path still needs one indexing read because it has not
already parsed that presentation. The standalone bytes-to-group-label checker
remains useful when a caller does not already own a checked subject/spec pair.
No global cache, new evidence protocol, current-source lock, compatibility
wrapper or second verification authority was added.

## Regression and scientific checks

Five new tests were applied to unchanged baseline production source. They
reproduce all four issues: live preparation aliases, F-dependent N/R work,
unneeded input encoding/reparsing, repeated payload decoding, and duplicate
group-label export parsing. The same tests pass after repair. One test initially
reported a secondary unbound-local error after its intended build failure;
the test was corrected to terminate on that first failure, not suppress it.
The analogous structured CLI retention was independently reproduced by the
same lifetime test on baseline production source. Its repair reuses shared
parameter preparation and the existing record input-reference function, rather
than adding another CLI-specific cleanup or evidence-binding implementation.

Additional controls preserve malformed R/index/value rejection, scalar/matrix
double-braiding agreement, nontrivial and complex-gauge witnesses, original
proof/candidate mismatch, exact JSON types, malformed Base64, witness/parent
scope, immutable original products and operational nonresults. The typed JSON
comparison is checked against the previous encoding comparison on 256 nested
value pairs plus ordering and invalid-value controls.

The broader subcategory suite exposed a **pre-existing stale test assertion**:
it expected an ordinary floating representation annotation to be refused at
parameter construction. The failure is independently reproduced on baseline
production source. The corrected test preserves the annotation, refuses to
promote malformed optional representation data to a child witness, and adds an
actual inexact injection-coefficient control. Production exactness rules are
not relaxed, and global annotation restrictions are not restored.

The ordinary common development gate passes again after the shared-CLI repair,
including source lifecycle, privacy, scientific references, exact JSON,
complete-input outcomes and shared consumer controls. Qualification by owner:

| Selection | Result |
| --- | --- |
| Complete category core, batch and raw-input CLI | 54 tests pass in 23.099 s. |
| Public category input and actual handoff | 86 tests pass in 58.322 s. |
| Scalar construction/structure and matrix double braiding | Initial 34-test selection has 33 passes and the pre-existing annotation assertion described above. The corrected case passes in the final caller run; no failing case is relabelled a skip. |
| Native complete matrix core | 8 tests pass in 214.451 s, including NF/NFR, conditional R, coherence failures and operational errors. |
| Native matrix witness routes | 6 tests pass in 330.325 s. D(A4), rank 14/max-2, completes generic N/F/R in 56.414 s and splitting N/F/R in 24.256 s, with 62,317 F and 539 R coordinates preserved. |
| Native near-group source | 2 compound tests pass in 183.821 s: cyclic/noncyclic source premises, all F entries and false-source/unbound-F controls. |
| Final shared CLI/Worker preparation | The 20-test selection passes 19 cases in 100.194 s and identifies one disabled native opt-in. Explicitly enabling `AUTOTQFT_TEST_NATIVE_OBJECT_VERIFY=1` passes that remaining genuine-multiplicity CLI/handoff case in 15.077 s. This includes the corrected annotation case and real m=2 NF/NFR/coherence-failure Worker paths. |
| Extended matrix method/reuse/comparison | 9 tests pass in 924.914 s, including NF/NFR comparisons, certificate replay, reuse, independent complete-category retention, and typed failure feedback. |

Together these selections cover 213 distinct theory tests, all ultimately
passing; the corrected baseline assertion and explicitly enabled native test
retain their initial outcomes and separate passing reruns. The broader
native/consumer selection uses the first frozen repair source. The final scoped
rerun qualifies the later shared CLI preparation; it does not rerun unchanged
mathematical kernels merely because caller code was factored. Final source
review clarifies two record-storage docstrings without changing executable
behavior. No live-model research or full-domain/release qualification is claimed.
Five affected ownership, evidence and public-consumer tests also pass on the
final working tree in 17.304 s, with no skips; they are included in the distinct
count above. Final diff, lifecycle, ledger and 17-file privacy checks pass.

On the publication baseline `20d9512cc`, 105 affected tests pass without skips
in 175.692 s: both public category-input/handoff modules, the structured CLI
(native genuine-multiplicity case enabled), preparation ownership, real matrix
Worker NF/NFR and negative feedback, and retained-payload controls. This rerun
qualifies the actual joined consumer code from #165; it is a subset of the
213 distinct tests above, not another 105 independent propositions. The frozen
test input's twelve changed production/test files match the publication index.

## Fixed-workload phase measurements

Both versions use the same original received rank-8/max-multiplicity-14 NF input
with 46,559 F entries: 3,960,447 input bytes and 6,007,589 record bytes. Originals
are read-only. Intake stops immediately before verification with a sentinel;
it produces no fabricated proof. Reader/build tests check original byte equality
and corruption rejection. Wall timing is separate from allocation tracing.

| Operation | Before → after | Meaning and limit |
| --- | --- | --- |
| Live traced allocation at research verifier entry | 25,672,148 → 4,094,835 bytes | The 21,597,375-byte parsed input no longer overlaps verification. Preparation's measured peak remains 35,389,085 bytes; not a claim that preparation or total process peak fell by the same amount. |
| Candidate/proof comparison intake | 3 decodes + 3 encodes → 2 decodes + 0 encodes | Median 235.1 → 149.0 ms; traced peak 59.15 → 56.98 MB. The two required original inputs are still parsed and compared. |
| Public category-view comparison | 2 encodes → 0 | Median 37.6 → 38.7 ms: no demonstrated time improvement. Traced peak 11,152,292 → 4,768 bytes. |
| Original record read | 3 input decodes → 1 | Median 30.2 → 20.6 ms; retained traced allocation 16.53 → 10.52 MB; peak 25.77 → 24.04 MB. |
| Record build | 1 input decode → 0 | Median 19.2 → 14.0 ms; retained traced allocation 12.57 → 6.01 MB; peak 18.58 → 18.03 MB. Rebuilding the original scientific record remains byte-identical. |
| Scalar N/R query, separate pointed rank-24 control | 273.1 → 19.4 ms | 12,167 irrelevant F and 529 R entries. Same complete relation as matrix indexing; removing F no longer blocks this conditional query. |

Comparison medians use seven untraced repetitions; record medians use three;
the N/R control uses two. These are bounded shared-host observations, not
statistical speed guarantees or measured full-pentagon speedups. Python traced
allocation is not native/process RSS. C12 was not restarted.

A separate complete actual-research control uses Rep(A4), rank 4 with genuine
multiplicity 2: supplied input → research validation → native exact N/F/R →
retention → original-input join → public export/comparison. Before and after
both return `PROVED`, retain all original bytes and reopen without starting a
constructor/verifier. Whole-path wall time is 18.586 → 18.726 s: no demonstrated
speedup. Caller-plus-descendant RSS sampled every 0.5 s is 1.521 → 1.439 GB;
this one shared-host pair is not a measured universal memory reduction.
The high-rank D(A4) and source-witness regressions separately qualify their
science; phase improvements above must not be substituted for their full proofs.

## Independent review and merged closeout

The [independent review of `7c210c8cc`](https://github.com/TanTsiChen/autoTQFT/pull/212#issuecomment-6087334692)
finds no actionable regressions. All 145 selected tests pass without skips,
covering core/batch/raw CLI, public category consumers, preparation/comparison
ownership, scalar/matrix braiding, structured CLI with native opt-in, and
genuine-multiplicity Worker NF/NFR positive and coherence-failure cases. Exact
JSON, source lifecycle and diff checks pass. The reviewer corrected a mistyped
test-class selector; there was no production/test assertion failure.

PR #212 merged on 2026-10-09 as `8f468f285`. Its tree equals the reviewed head;
[post-merge repository CI](https://github.com/TanTsiChen/autoTQFT/actions/runs/37977616613)
passes. The local theory checkout receives that baseline. Issues #167–#170
are closed as completed, each with its specific fix, PR, review and measurement
references. No unchanged heavy verification is repeated merely for the merge.
There is no remaining implementation/review/merge wait for this bounded unit;
live-agent validation and whole-project release are not inferred from it.

[#171](https://github.com/TanTsiChen/autoTQFT/issues/171) remains open separately:
the full-chain owner coordinates waiting/cancellation versus compute lifetime.
This patch neither implements compute cancellation nor adds a universal
research deadline. The ongoing discovery goal, Multiplicity Laws author review,
other-owner reconstruction and joint release decisions are not completion
conditions for this bounded engineering repair.

Local reproducibility evidence is under
`WORK/theory-issue-repair-20261009-gILiohXB`: the finite measurement/test drivers,
`before.json`, `after.json`, `qualification.json`, `final-callers.json`,
`chain-before/results.json`, `chain-after/results.json`, `publication.json`
and per-group logs. Frozen
copies are temporary qualification inputs. After the baseline controls and
measurements finished, that source copy was reused as `final-source/` for the
shared CLI/Worker preparation tests; baseline source remains recoverable at
the declared Git commit. After those readers finished, `final-source/` was
reused for the publication-baseline consumer rerun, with the two retired
numerical-input locations removed from this temporary copy to match main.
The original `source/` qualification was not changed while running. After all
readers ended, both approximately 97 MiB source copies were moved to the system
Trash (recoverable), not retained as active checkouts. The work root retains
logs, measurements and `SOURCE_RECOVERY.md`: Git `8f468f285` plus the checked
source patches recover the actual qualification copies, including the two
earlier numerical-input locations. Original scientific products, environments
and active research are untouched. No credentials or local provider settings
belong in this delivery.
