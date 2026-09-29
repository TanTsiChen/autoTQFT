# Theory delivery: full-chain receiving and closeout

This is the action note for receiving the qualified category/TQFT increment,
not a new release policy or proof format. It supports the agent-facing
high-rank/genuine-multiplicity research chain. Detailed evidence remains in
the [existing delivery packet](theory-incremental-receiving-2026-09-24.md#receiver-quick-start);
the [roadmap](../ROADMAP.md#first-matrix-research-release) still owns M3 acceptance.
**Sender closeout is complete; this delivery is not yet independently accepted.**

## Source and ownership

| Item | Selected scope |
| --- | --- |
| Local delivery head | `1a54a203`, branch `refactor/theory-matrix-closeout-20260922`; not pushed. |
| Qualified implementation | `667a9f62`; `1a54a203` changes runtime guidance, receiving/status documentation and sender task records, not production or test code. |
| Shared main already received by theory | `b81dd3d2`; use the receiver's actual selected baseline when reviewing integration. |
| Last inspected full-chain source | `64e99a6e5` on `research/lattice-autonomy-post92-20260927`, with owner-held uncommitted work. Its earlier checks cover `7157bf46`, not this later delivery. |
| Receiving owner | Full-chain selects its integration branch/head and preserves its own changes. Theory co-reviews category semantics; numerical implementation stays with its owner. |

The two inspected histories diverge from `a115350a`. Full-chain retains five
commits absent by ancestry from the delivery, including startup repair
`3b6c282e` and its receiving reports. This is not a fast-forward replacement.
Preserve the startup behavior and receiving evidence while resolving shared
changes; do not copy the theory tree over a dirty worktree or infer that a
different commit identity means its behavior should be reimplemented.
Numerical/full-chain changes inherited from the integrated main baseline are
not new theory-owned increments. Preserve their owning receiving/publication
scope rather than republishing them as theory work or bypassing numerical receiving.

Read-only starting checks in the receiving repository:

```sh
git status --short
git show -s --format='%H %s' 1a54a203
git merge-base HEAD 1a54a203
git log --left-right --oneline HEAD...1a54a203
git diff --name-status HEAD...1a54a203
```

These inspect source; they authorize no merge, push or dirty-tree cleanup.
Do not import the sender's `tasks/checkpoint.json` or ledger as receiver task
state. Source synchronization is not acceptance, and acceptance is not publication.

## Receiving order and coherent scope

1. Select an integration point that preserves ongoing full-chain/numerical
   work. Review shared `dshworker.py`, public category readers/tests, launcher
   instructions and common-test selection against both owners' changes.
2. Receive the connected research capability with its required mathematical
   dependencies and instructions. Then receive other independent replacements
   and reconcile shared guidance. The three [existing responsibility batches](theory-incremental-receiving-2026-09-24.md#receiving-batches)
   are review scopes, not independent cherry-pick ranges.
3. Check the actual combined public consumers below, resolve concrete defects
   at the owning boundary, and record the receiving result. A pending unrelated
   owner decision need not block an independently sound accepted subset.

| Capability to receive | Connected implementation and dependency boundary |
| --- | --- |
| Complete method research | Proposal, confined Python/Julia execution, necessary completion, full NF/NFR verification, typed feedback/revision and retention use their existing owners. Include complete recorded inputs, tensor-basis helpers, coefficient-field and source-proof dependencies, original proof references and completed-attempt accounting. |
| Failure and history handling | Actual-stage/cause-chain fixes `df0eb29d`/`6dd38bbc`/`780c1fce`; history paging `3e316ed4`/`212def7d`. Pages must not replace complete outcome counts, finite-partition membership or host accounting. |
| Reports and tensor maps | `73b0191e` and `667a9f62`, with the skill correction in `1a54a203`: authorized original reports feed method inputs or exact witnesses; a same-proof self-map uses full C7 checking. Include both consumers and their tests/descriptions, not just the selector. |
| P1-R mathematical owners | Receive the Python primary-N replacement with identity/refinement consumers, and scalar-coordinate/action compiler `fbe5d855` with its consumers. Keep independent mathematical checks and justified native exact kernels. Reference-tool fresh-output changes travel with their callers. |

Earlier pending `4d964adc` and subsequent connected changes are included in
the packet; prior independent acceptance, including the published #93/#94
repair, keeps its actual narrower scope. There is no new numerical solver,
category schema, hash/version lock, memory system or general symmetry/gauging
operation in this receiving request.

## Consumer checks and scientific limits

Start with original reads and cheap boundary controls. Use existing tests and
the actual task/tool surface; do not build a second handoff harness or gate list.

| Consumer | What must remain true on the receiving source |
| --- | --- |
| Category to lattice task/worker | Complete matrix NF and NFR retain their distinct types, all zero/multiplicity entries, exact coefficients, original field/gauge, applicable auxiliary inputs and recorded construction information. Absent optional data remain absent, without constructor backfill. A partial presentation or nonresult cannot become a positive category input. |
| Confined method/reuse | Retained parents and authorized `{method_root, report_path}` inputs arrive unchanged; unavailable/ambiguous selections refuse before attempt/reuse mutation. New category outputs still require fresh complete proof. |
| Original-proof comparison | Good supplied self-map and ordinary two-parent witnesses take the existing exact path; a bad witness stays unresolved. Self-equality cannot approve the proposed map. Parent proof and target coordinates remain bound; reports have no proof authority. |
| Feedback/history/host accounting | Operational failures remain nonresults, distinct from mathematical rejection. Actual stage, reasons, failed/duplicate attempts and completed prefixes survive. Paging keeps complete totals; off-page report selection and reuse remain possible. |
| Retained scientific reads | Existing categories, proofs, reports/comparisons and affected task inputs reopen without re-completion, backend launch, current-source equality requirements or rewriting originals. Full-chain records the actual combined source used for its checks. |

Useful existing test owners are
`MethodDevelopmentAdvertisementTest`,
`MethodDevelopmentLoopTest.test_prior_report_inputs_share_selection_without_execution_or_authority`,
`test_complete_matrix_worker_proofs_and_negative_feedback` and
`test_selected_matrix_comparison` in
[method_development_test.py](../../prototype/autotqft/search/programs/method_development_test.py),
plus the existing public category/handoff/task and DSH consumers affected by
the receiver's actual diff. The native comparison regression is known-long
(about 800 seconds in the latest full NF/NFR run); do not mistake its small
test count for a cheap check. If rerun is needed, use the existing frozen-source,
tmux and original-evidence rules. A transport-only check does not require
re-proving unchanged parents or repeating every scientific campaign.

Complete NF/NFR alone does not establish a compatible positive metric,
ribbon/modular physical interpretation, lattice realization, global identity
or novelty. Keep the selected profile and unsupported/unknown meanings intact.
The S16, D(A4) and A2 studies remain scoped research evidence, not a requirement
to reproduce all cases, finish R4 enumeration or find a new category before
accepting these tools. No new live-model campaign is mandatory for this handoff.

## Existing qualification and retained dependencies

[Current candidate qualification](theory-incremental-receiving-2026-09-24.md#current-candidate-closeout--2026-09-29)
records ordinary G0/G1 on `667a9f62`: **976.27 seconds**, exit **0**, maximum
RSS **3,037,741,056 bytes**, zero swaps. It includes 37 common Worker/method
controls, 29 public research joins and the fixed native kernel. Separately,
20 method-boundary and 15 DSH profile/mount controls pass for the instruction
alignment. The complete optional suite and live models were not rerun.
The optional standalone skill validator lacked PyYAML; actual DSH mounting
passed and frontmatter was unchanged. These are sender results, not a gate
pass inherited by the receiver's combined head or independent acceptance.

`WORK` below means the configured shared local work storage. These original
roots are available and should be referenced in place, not copied into Git:

| Retained location | Use |
| --- | --- |
| `WORK/theory-candidate-closeout.BTJH1EVC` | Gate log/exit status, launch/read controls, before/after reads and closeout record; about 780 KiB. |
| `WORK/theory-report-input.k1FDbga2/qualified` | Original authorized report producer and later comparison consumer. |
| `WORK/theory-double-symmetry.f1pYIbGf/worker/verification` | Original complete D(A4) proofs used by report/self-map checks. |
| `WORK/fullchain-post98-e2e-i68hz8pl` | Published main-98 episode: three check reports and five lattice archives across ten roles. |
| `WORK/theory-input-layout.uAdJDNOU` | Shared navigation defect reproduction and bounded layout observations. |

Original-read controls preserve 26 theory files and complete full-chain values,
with writes, backend launch and current implementation-snapshot lookup refused.
The sender's frozen 93 MiB checkout and observer are already retired; source
is recoverable from Git. No sender worker needs that copy. Reused historical
drivers contain producing-source labels: record the receiver's actual source
separately, rather than treating those labels as fresh execution metadata.
Keep the original scientific evidence in its existing roots. Notify the creator
when additional staging dependencies end and clean new temporaries under the
existing lifecycle rules; originals are not deleted merely because receiving ends.
Credentials and machine-local provider/environment files are not delivery data.

## Open items and closeout response

- **Shared navigation:** `resource_read.text_page` exposes all dictionary
  `member_keys` outside text paging; the recorded complete F query returns
  about 318 KB even with a one-character page. Full-chain owns the in-progress
  shared-reader change. Repair/co-review it there, preserving complete keys,
  exact values, role authorization and original/task bytes. Do not call this
  item fixed or accepted until its actual consumer is checked. Other independent
  accepted capabilities need not wait. This is a usability defect, not a failed
  category proof. See the [reproduction and boundary](p1r-release-target-review-2026-09-21.md#public-input-layout-and-unpaged-navigation-metadata--2026-09-29).
- **Whole P1-R/M3:** owner-coordinated structural/scale work and remaining
  active-document semantic reconciliation are still open. Receiving this
  increment does not solve that gap or relax the existing release constraints.
- **Publication/product:** no push, PR, merge-to-main or M4 activation is
  requested by this note. Record any separately authorized publication apart
  from local consumer acceptance.

In the existing receiving report/task record, return the selected delivery,
actual combined head/branch and **accepting commit**, the capabilities accepted
or still open, checks actually executed/reused and their limits, concrete
defects and owners, and retained dependency/temporary-material disposition.
If only part is accepted, name that part; a synchronized checkout or passing
sender gate is not a substitute. Then synchronize the receiving status with
theory without rewriting its original scientific evidence or importing its
task history. This follows the [existing closeout agreement](../FULLCHAIN_PARALLEL_WORK.md#starting-and-closing-work),
not a new approval layer.
