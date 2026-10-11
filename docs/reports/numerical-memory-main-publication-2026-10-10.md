# Native MPS requirement estimation on main

This unit builds on MPS observations `e79b704c2` and supplies the independent
`mps_memory` implementation from `f74674032`. Its functions estimate selected
native solve or measurement operations from actual charge/shape metadata and
native allocation lifetimes. They do not admit jobs, select parameters, alter
numerical states or infer scientific feasibility.

All 28 allocation/composition controls pass on this assembly, including
metadata-only reads, mixer-aware bounds, retained operators/references,
LAPACK workspace queries, sequential phase maxima and repeated-order reuse.
The [derivation and retained comparison table](numerical-mps-memory-publication-2026-10-10.md)
preserve the original measured workloads, source and limits. Those larger-state
results are not represented as a fresh main-head research campaign.

C is an independent consumer of a complete requirement supplied by its caller;
the estimator imports no execution or research-host owner. Fixed runtime and
allocator allowances remain visible estimates rather than scientific thresholds.
Exact focused commands and logs remain in the split-delivery work record.
Fixtures clean temporary arrays; scientific states and larger ownership traces
remain in their original qualified locations.
