# Numerical stack receiving and legacy Study entry audit

Status: the historical audit below completed independent receiving of
#280 → #281 → #283 → #284 and identified the old fresh-producing boundary.
Its implementation follow-up is now independently reviewed, merged as #290
at `9035dbb03` and numerically received. Numerical receiving closed
#139/#140/#146/#156 at the successor/retired-entry scope. The observations
below retain their original source and time; they are not current entry
instructions or a claim that the predecessor algorithms were repaired.

## Ordered receiving and the separate full-chain boundary

The receiver is `419d1265d`; its numerical operations, hosted research path and
role instructions match the numerical implementation at `01eaa647c`.
The remote heads were rechecked before completing this report.

| Order | Head / declared base | Independent receiving result |
| --- | --- | --- |
| [#280](https://github.com/TanTsiChen/autoTQFT/pull/280) | `01eaa647c` / `3c609dad7` | Shared explicit native solve settings agree between execution and requirement queries, before retained-state access. The host help correctly assigns prerequisite inspection to the caller and distinguishes CPU declarations from OS enforcement. No new research policy or scheduler. |
| [#281](https://github.com/TanTsiChen/autoTQFT/pull/281) | `0fe66247a` / `01eaa647c` | Documentation/task delta accurately retains interacting-MPS/MES qualification, source-state uncertainty, finite-cut effects and the limits of the unadopted whitening experiment. |
| [#283](https://github.com/TanTsiChen/autoTQFT/pull/283) | `35aa9764c` / `0fe66247a` | Documentation/task delta agrees with the actual blind ED follow-up and its original states. The useful finite two-sector interpretation remains conditional; missing T/independent TEE and ambiguous chirality are preserved. |
| [#284](https://github.com/TanTsiChen/autoTQFT/pull/284) | `9716ae228` / `35aa9764c` | Documentation/task delta agrees with both retained-MPS decision experiments. The agents separate state accuracy from the suitability of the candidate manifold and use complete small ED before further tensor refinement. |

These results include real-agent E2E evidence, not just scripted role choices.
The [full-chain receiving report](fullchain-science-followthrough-2026-10-13.md)
records the actual finite-solve, retained-MPS interpretation and lattice-feedback
episodes for #280/#281. The
[decision receiving report](fullchain-decision-receiving-2026-10-14.md)
records the #283/#284 trajectories, seven fresh calculation replay groups,
70 public text files, 68 report links and original state bindings. Those runs
use unchanged executable source. Repeating a large campaign for a
documentation-only successor would not supply a different implementation test.

The bounded conclusions are deliberately different. #283 supports a finite
two-sector interpretation with unresolved modular information. #284 finds
that improved state accuracy does not rescue the selected finite triplet.
Neither proves a bulk phase, general large-size ED/DMRG selection or release
#136. These particular #283/#284 assessments have not yet driven a new
target-aware comparison and lattice revision; that further consumer episode
is not silently included in their acceptance.

[#282](https://github.com/TanTsiChen/autoTQFT/pull/282) remains a separate
full-chain receiving branch: `b12450cfd` on #280. Its delta is the receiving
report, coordination guidance and task records. This audit does not add
numerical methods, theory increments or old Study repairs to it. Its remote
independent review names the older `39aa8e311` report head; that is not an
updated-head review of `b12450cfd`. The current composition still needs that
distinct publication review. #283/#284 had no remote review comments at this
check; their independent receiving here is local, with no remote posting or
merge claimed.

## Selected audit and concrete entry boundaries

The user-selected entry audit takes priority over allocating the next lattice
parameter-family study. Its purpose is to establish which old entry can still
produce work, which completed evidence and pending work still need consumers,
and whether the current scientific operations depend on either. It ends with
that disposition and executable evidence, not an unrequested compatibility
rewrite.

| Surface | Actual implementation | Present responsibility and consequence |
| --- | --- | --- |
| Current hosted research | [research_host.py](../../prototype/autotqft/realization/research_host.py), [research_loop.py](../../prototype/autotqft/realization/research_loop.py) `run_lattice_research` | The host supplies model, separate physical conditions and a target-answer-free question to ordinary-file numerical research. Comparison receives the target separately. An absent study callback returns a candidate; it does not fall back to Study. |
| Current scientific operations | [numerical/README.md](../../prototype/autotqft/numerical/README.md), `Hamiltonian`, `vectors`, `mps`, `mps_mes` | Consume physical definitions, explicit coordinates, arrays and native tensors. No Study, producing invocation, C job or target category is a scientific input. |
| Selectable old program | [program.json](../../integrations/dsh/programs/numerical-study/program.json), [dshworker.py](../../prototype/autotqft/dshworker.py), [launch.ts](../../integrations/dsh/packages/bundle/src/launch.ts) | The manifest still says `live-core`; Worker and launcher still accept a fresh `numerical-study` task. The executable route is broader than historical reading. |
| Operator discovery/dispatch | [operator_program.py](../../prototype/autotqft/realization/operator_program.py) `TRANSITIONS`, `transitions_for`, `_prepare_role_task` | Still advertises `numerical_initial` and `followup`, prepares old Study input and dispatches `numerical-study`. Include this explicit fresh-production route in the same cutover; preserve independent category/lattice/check/inventory duties. |
| Old whole-chain driver | [research_loop.py](../../prototype/autotqft/realization/research_loop.py) `run_loop`, `run_cohort`, CLI | The retained-driver docstring is clear, but `initial=True`, proposal input and CLI initial-study preparation can still start an old-format study. This is explicitly selectable, not the current host's default. |
| Old scientific creation | [numerical_program.py](../../prototype/autotqft/realization/numerical_program.py) `prepare_task`, `Session`, experiment/run/measure verbs | Still creates plans, solves and measurements. A fresh public Worker probe below confirms execution; it is not merely an unused import. |
| Historical scientific reads | [study_handoff.py](../../prototype/autotqft/realization/study_handoff.py) `reopen_numerical`, export/history; [comparison_program.py](../../prototype/autotqft/realization/comparison_program.py); [research_report.py](../../prototype/autotqft/realization/research_report.py) | Original spectra, arrays, measurements, history and comparison bindings remain consumable. Some readers import helpers from the same old Session module; deleting that module would break these duties. |
| Already submitted work | [numerical_jobs.py](../../prototype/autotqft/realization/numerical_jobs.py), old checkpoint continuation | A mixed checkpoint can contain an independently archived completed solve and an outstanding measurement. Reconnection must preserve the latter without requiring a retired producer for the former. This is narrower than authorizing new old-format studies. |

A nonempty physical-charge declaration is explicitly refused by
`study_handoff._legacy_numerical_model` at old whole-chain joins. This is the
correct H-only boundary: the retained Study path cannot silently claim to have
represented a new restricted physical problem. The ordinary host transfers H
and conditions together. Old direct experiment sectors remain computational
selections; they do not create a missing candidate-level physical declaration.

## Reproduced old behavior and successor behavior

The fresh legacy probe uses the existing 2×2 periodic binary-cell fixture:
eight two-level factors and a 256-dimensional full ED space. It constructs a
new task through the public Worker, solves it, measures it and cold-reopens its
retained evidence. These are boundary controls, not topological-order evidence.

| Existing issue | Fresh old-entry observation | Current physical-operation boundary |
| --- | --- | --- |
| [#139](https://github.com/TanTsiChen/autoTQFT/issues/139) | A valid one-ray MES result without a boundary cycle is computed. Selecting that retained ray for ordinary entropy is then refused by `_retained_mes_bases`, which requires physical cycles. | Selected saved columns or native coherent MPS can be measured directly. An ordinary cut does not require a modular cycle. The earlier native-MES receiving and the fresh coherent-state control cover this successor capability; they do not repair the old selector. |
| [#140](https://github.com/TanTsiChen/autoTQFT/issues/140) | Region `[0,3]` is computed; the same region written `[3,0]` is refused. | An entropy region is a set of physical factors. Current vector and native-MPS entropy agree for both enumerations; ordered physical actions remain a separate operation. |
| [#146](https://github.com/TanTsiChen/autoTQFT/issues/146) | Old `describe` and `inspect` expose `wall_seconds=3` and `review_after_seconds=1` under execution authorization `limits`. | Duration estimates and review scheduling are not scientific stop authority. The probe establishes the misleading old output, not a new observed agent stop or a C kill. An explicitly requested PBS scheduler walltime remains a real operational constraint. |
| [#156](https://github.com/TanTsiChen/autoTQFT/issues/156) | An explicit `matrix_free` fixed-N/momentum request is retained with `selected=sparse_verified_sector`; its estimate includes sparse assembly. | Current charge and translation actions are independently matrix-free. The small operation probe checks fixed-N action; the separately received translation/action qualification owns larger performance claims. |

All four issues remain open for numerical-owner review. Their earlier
successor receiving comments correctly distinguish current capability from
the old callable entry. These reproductions confirm that distinction. They
do not introduce new findings against #280–#284 or justify reopening accepted
new numerical kernels.

The present design debt is **incomplete entry retirement**, not evidence that
ordinary physical functions need a new Study adapter. The old program bundles
fresh research creation, scientific evidence reading and operational recovery
under one selectable label and Session implementation. Keeping the latter two
duties has also kept the former callable. A successful replacement calculation
therefore cannot, by itself, close an issue about an old public entry.

## Fresh tests and scientific limits

Eleven selected existing controls pass:

- Six original-result, historical remeasurement/comparison and checkpoint
  controls preserve completed work and request-error history without repeated
  solves.
- Two actual C-job continuation controls preserve mixed archived/pending work,
  allow retired producers to stay retired, and reject changed identity/evidence.
- Three request/host controls check shared incomplete-solve diagnostics,
  physical-condition transport and target-blind follow-up history.

The separate fresh public old-entry probe reproduces all four observations
above and cold-reopens 17 original files unchanged, with both old ED solve
functions forbidden during reopening. The C authorization observation prepares
a connection only; it submits no numerical job.

A second fresh process blocks imports of `autotqft.realization`,
`autotqft.dshworker` and `autotqft.execution`. It executes the current
3×2 nonuniform interacting spinless-fermion fixture, local occupation zero/one,
at fixed N=2 (full dimension 64, selected dimension 15). It checks the
Hamiltonian against the exact ordered-operator interpreter, explicit selected
column storage, coherent superposition, native MPO/MPS storage and reuse, and
an independently formed graded Schmidt matrix.

Both orderings of the disconnected region produce entropy
`0.6522430505615892`; the native coherent ray differs from the explicit vector
by at most `3.98e-16`. Original files remain unchanged. There is no Study
selector, category, cycle, producer or execution receipt in those scientific
calls. These are real finite calculations, not a new live-agent campaign, MPS
solve, topological claim or general performance qualification.

Small temporary probe states are removed after their controls. Audit scripts,
JSON receipts and logs remain under
`WORK/fullchain-study-entry-audit-20261014-*/`; previous real-agent originals
remain in their original receiving/research units. No proof collection, large
state archive or source checkout was duplicated.

The common development gate, scoped privacy check, task-ledger validation and
552 relative file-link checks pass. All 58 prior checkpoint completion entries
and the complete existing ledger prefix are preserved. No full release gate or
remote-site qualification was repeated.

## Handoff and minimal next change

The proposed next implementation boundary is one focused entry change, not a
second research framework or an automatic historical converter:

1. Full-chain owns stopping advertisement/creation of fresh old-format research
   in the program, launcher, operator transitions and old whole-chain entry. New research continues
   to use ordinary physical files. Make unsupported fresh-entry use explicit
   rather than silently changing its meaning.
2. Preserve completed historical reads, source validation, comparisons and
   intentionally selected historical-state reuse. Identify their actual helper
   dependencies before removing old creation code; do not re-solve, rewrite
   original bytes or require copying large payloads into new wrappers.
3. Preserve explicit recovery of already admitted work, including mixed
   completed/pending checkpoints. This narrow recovery duty must not become
   an indefinite fresh-Study authorization. Full-chain owns the retained
   handoff/recovery orchestration; numerics reviews the physical meaning and
   correctness of retained-state measurements. Neither responsibility requires
   adding a Study dependency to current scientific operations.
4. Joint receiving replays these small public paths plus existing unchanged
   actual ordinary-host E2E. A future change to the live scientific route needs
   matching real-agent E2E; an entry-only removal does not require repeating
   unrelated large solves. Numerical decides the remaining disposition of
   #139/#140/#146/#156 before closure.

This is a proposed, bounded follow-up; retirement is not implemented by this
report. The next lattice-family study can use the current independent path
without waiting for the legacy cleanup. Full-chain publication of #282,
numerical publication in its declared order, theory's separate ongoing
heavy-job work and clean-head release #136 remain distinct units.

## Publication closeout and owner handoff — 2026-10-14

The audit above used receiver source `419d1265d` and was accepted locally at
`a23a6c9ea`. The original ordered independent reviews now cover all four numerical
heads, and the authorized merges are complete:

| PR | Reviewed head | Main merge |
| --- | --- | --- |
| #280 | `01eaa647c` | `bfcab5935` |
| #281 | `0fe66247a` | `5e66d6b4c` |
| #283 | `35aa9764c` | `875a241bd` |
| #284 | `9716ae228` | `fdf23bdc1` |

The final merged tree equals reviewed `9716ae228`; original E2E, independent
scientific checks and their limitations are unchanged. #282 is independently
composed on that main at `5a3d9c288`, retaining only four full-chain receiving
files. Its forty original consumer text bindings freshly reopen. Its updated
head still requires independent review. This follow-up publishes the completed
lattice-family report, numerical-decision receiving and entry audit separately
above #282; it adds no scientific implementation.

Other completed owner deliveries remain separate:

- Theory #285, composed at `415a6f395`, receives the increments through
  `d0963cca4`. Fresh execution-free proof reading checks the 24 original source
  files, complete 1,846/356 equation counts and original progress/memory records.
  Original whole-resource PBS observations establish their finite admission
  result, without claiming an OS hard limit or current capacity. The theory
  worktree is untouched; its owner should receive the published descendant
  before another push from the earlier clean local head.
- Numerical #286 receives the Study boundary audit at `5630be572`; it does not
  retire any entry. #287 at `0e625ec36` separately receives fresh preparation
  and method decisions, with 42 passing state tests, 41 public file bindings
  and a fresh 295-group native physical-coordinate replay. #288 at `7106ef03c`
  separately receives on-demand help with 477 scientific comparison groups,
  twelve public files, three unchanged original arrays and completed-role
  recovery with inference forbidden. Original real-agent runs qualify their
  declared cases; source changes are documentation/docstrings only. These
  new heads all await independent publication review.

Publication and development proceed at explicit boundaries:

| Next unit | Owner and handoff | End condition |
| --- | --- | --- |
| Review completed packets | Review #282, theory #285, numerical #286 -> #287 -> #288, and this follow-up above #282 separately. | Independent review of each actual head; when parents merge, retain main's ledger prefix and formally replay only incoming events. No blanket merge or issue closure. |
| Completed fresh-entry disposition | #290 is merged at `9035dbb03` and numerically received. Numerical receiving closed #139/#140/#146/#156 at the finite successor/retired-entry scope. | Preserve named original reads and accepted-job recovery. No additional compatibility layer, repeated implementation or release #136 claim. |
| Consequential lattice research | Full-chain starts from the retained original family study decision; numerics chooses useful points, geometry, methods and precision. | A useful bounded numerical assessment or an explicit operational nonresult, followed by independent comparison and a consequential lattice decision. No prescribed parameter grid or target rank. |
| Remote deployment | Shared #259 remains draft for native confined-host receiving. Optional #251 is not a prerequisite for the qualified ordinary theory reservation. | Destination-specific actual receiving; theory and numerical environments/hosts remain separate. |
| Integrated numerical release | Numerical owner retains #136 and broader method/efficiency duties. | Fresh original six-model qualification on one clean integrated head and actual downstream consumers. Existing bounded studies are not relabeled as that release. |

The proposed merge order after independent reviews is #282, numerical
#286 -> #287 -> #288, theory #285, then this full-chain follow-up. Theory and
the numerical chain have no scientific dependency on each other; this order
only makes shared coordination merges explicit. Development need not wait for
every packet or release qualification. Remaining numerical-owned issues retain
the numerical owner's disposition; the four finite entry issues are already closed.

This receiving uses one existing checkout and tiny external audit receipts in
`WORK/fullchain-publication-20261014-872fzaiy/`. No scientific arrays, original
proofs, reference corpus or whole checkout are copied. Common gates run at the
actual outbound tips; source equality and focused original-data checks avoid
repeating unchanged large campaigns.


## Receiving after the merged entry cutover

The current composition receives main `9035dbb03` through the updated #282
head `efce46523`. The original reports and scientific products keep their
recorded scope; no scientific implementation is added by this PR. Main's
ledger prefix and both completed histories are preserved through the official
writer. The separate theory and numerical publications are not folded into
this full-chain report.

Fresh original-data receiving reopens the selected lattice `study` decision,
all twenty source bindings and its physical-only numerical preparation.
An independent exact two-dimensional control repeats thirty complete action
columns and thirty physical-handoff columns at three rational shear points,
with Hermiticity, gauge-corrected endpoint and adverse-geometry checks. No
state solve is performed by these conformance controls. Forty original
three-role delivery bindings in #282 also remain unchanged.

The next separately allocated unit has started the original physical inquiry
on clean frozen `5889c75dd`, using the current ordinary-file numerical host.
It will return actual numerical evidence to independent comparison and lattice
feedback. Parameter points, sizes, methods and precision remain numerical
research choices; no target rank or old spectrum enters its fresh input.
This publication does not claim a result from that ongoing unit or from the
integrated release #136 campaign.
