# Numerical binding-scope audit

The user requested this audit after the planned
[honeycomb native-MPS qualification](numerical-honeycomb-mps-t-2026-09-22.md).
That computation and its independent measurement receiving have completed.
The audit follows the actual ED/MPS request, C execution, retained-state
measurement, collection and analysis-read chain. It distinguishes scientific
identity from mutable scheduling settings; hashes are not numerical evidence.
The baseline is `f7ed4dfa`, with local evidence retained under
`WORK/numerical-honeycomb-mps-t-kuj1v7av`.

## Findings and dispositions

| Boundary | Purpose and disposition |
| --- | --- |
| Physical model, numerical request and retained ED/MPS inputs | Keep the selected inputs tied to the calculation. A warm-start MPS, exclusion state or ED sector cannot be replaced by another state with the same local identifier. |
| Selected MES coefficients and sector snapshots | Keep these dependencies. The same solver states can produce different physical measurements after a basis or sector-selection change. Earlier stale-MES reuse produced a wrong result, not merely an administrative mismatch. |
| Measurement reuse and collection | Keep source-content checks through the existing operation-scoped reader. It streams binary archives and checks each selected source once within the operation. Unrelated new observations do not change the selected measurement identity. |
| Whole `pool.json` binding | Remove it from new jobs. It conflated thread/memory capacity with the job's numerical execution. A live capacity change caused the original completed MPS solve to be marked failed at final validation. |
| Interpreter selection | Put the interpreter in the individual job request. Merely dropping the pool hash while continuing to choose Python from mutable pool settings would allow a different interpreter to execute an old request. The driver and every stage now use the recorded job interpreter. |
| Pool-capacity observation | Read current settings rather than keeping a stale constructor snapshot. A thread request exceeding the current pool capacity remains prepared for review; it can run unchanged when capacity becomes available. Existing reservations and running jobs remain intact after a capacity reduction. |
| First-stage source/runtime check | Remove the immediately repeated check. The worker already validates before entering the first stage; subsequent stages and the end of the long execution retain their checks. No new validation cache or wrapper is introduced. |
| Prepared-input listing | Use the input names from the just-validated request. Previously `prepared(..., load_inputs=False)` hashed every retained binary archive twice within one call, although it only needed to return their paths. The second full directory inventory is removed; the existing streaming-input control checks one archive read. |
| Runtime fingerprint | Keep the existing conservative execution/restart check for the qualified numerical environment. It records the installed environment, so changing packages in that environment can require a new prepared attempt. This is an attempt-reproducibility restriction, not a proof of accuracy or a completed-result validity rule. This audit adds no package allowlist or new environment manager. |
| Completed results and frozen analysis | Keep original scientific records and citations immutable. Their readers already bypass equality with the current installed runtime/pool. A new research question can reuse those records through the existing history/continuation interface; it does not require repeating the numerical solve. |

The concrete defect is operationally consequential: it wastes usable completed
work and can induce an unnecessary new solve. In the retained episode it did
not return an incorrect matrix or a false phase conclusion. The agent saw an
unavailable attempt, preserved it, and performed a separately recorded search.
The original failed execution and its completed native scientific output remain
unchanged. Both public C collection and the public computation reader reopen
that output; the native state is also independently readable. None of this
retroactively makes the episode wholly autonomous or the failed job successful.

The correction changes the existing C owner only. It does not add a scheduler,
recovery service, scientific identity scheme or model-specific measurement
path. Old prepared attempts retain their original frozen driver's contract;
old completed records remain readable without migration or rewritten hashes.
The numerical science and its precision checks are unchanged.

## Qualification

Three new controls pass through actual local execution, not just static
inspection or mocked submission:

- A prepared two-thread job survives a pool reduction, remains pending, and
  executes with the same request after capacity is restored.
- An actual complex128 Hermitian diagonalization and its second declared
  stage survive a live pool reduction below the running reservation. Both use
  the original Python and two-thread environment even when a different pool
  interpreter value is present. Energies and residuals satisfy their original
  double-precision checks.
- A changed numerical runtime is still rejected before a new attempt executes,
  while reading a completed result never asks for today's runtime identity.

These pass in 2.292 s. All 176 affected execution, retained-job and scientific-
handoff controls pass in 120.430 s with the complete numerical runtime. The
final version, including the one-read archive check, passes the same 176
controls in 125.765 s. These are qualification runs, not a timing comparison.
The original frozen-source reader reopens the six-experiment/17-measurement
study's 175 files and all 16 C jobs, retaining one failure. The changed reader
then reopens the same evidence in 4.468 s with state loading, solving and
current-runtime queries explicitly disabled. The original analysis, ledger,
every job result and all nine ED reference files (757,548,147 bytes) remain
unchanged. Final-source receiving after staging/cache/checkout cleanup repeats
the same checks in 5.084 s with no native states loaded, no solves and no runtime
identity queries. The scientific report records retained originals, deleted
duplicates and recoverable producing source.

Final-source G0/G1 passes in 489.925 s with 2.865 GB peak child RSS. Source
lifecycle, gate inventories, privacy self-tests and the ordinary scientific
kernel checks pass. All eight added local documentation links resolve, and
the nine changed files pass the scoped privacy scan. No new executable owner,
schema, numerical algorithm or scientific-role instruction is introduced.
This is local qualification on `improve/numerical-ed-mps-overlap` against
`f7ed4dfa`; independent receiving and remote publication remain separate.
