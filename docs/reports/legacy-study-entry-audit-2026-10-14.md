# Numerical stack receiving and legacy Study entry audit

Status: local independent receiving completed for #280 → #281 → #283 → #284.
No actionable introduced defect was found in those deliveries. The old Study
entry still exposes four previously reported limitations; they are not repaired
by the new physical operations or by these PRs. No PR was merged, issue closed,
production entry retired or historical record rewritten by this audit.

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
   in the program, launcher and old whole-chain entry. New research continues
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
