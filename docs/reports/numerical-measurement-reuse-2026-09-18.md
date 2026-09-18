# Numerical measurement accounting and reuse

Reviewed: 2026-09-18. Executable: `79e9d0d6`, based on `f121f31f`.

The three demonstrated ED/MPS measurement findings from the necessity audit
are corrected and qualified locally. The changes remove duplicated work inside
an existing measurement; they do not add a solver, state registry, research
controller, agent instruction, or public tool request.

Evidence: `WORK/numerical-measurement-reuse-6d4u7trm/`. The original audit is
`WORK/numerical-necessity-audit-26mr8jp2/REVIEW.md`. Full-chain receiving and
remote publication remain separate.

## Implementation

The basic MPS measurement consumer previously added all retained-source load
estimates to a native contraction estimate that already included the current
state. Loading temporaries, resident states and contraction workspace were
mixed together, refusing some affordable requests. Admission now takes the
maximum of the loading and contraction phases. The native contraction estimate
includes all simultaneously resident input tensors and site operators; the
caller retains the diagnostic-history and text/workspace allowances. Existing
load multipliers, runtime allowance and allocator headroom remain. This is not
an RSS fit or a removal of the site-operator protection delivered in PR #49.

`mps.product_expectations` prepares one ordered physical word, checks its
contraction cost, and uses that action across the selected trials before
releasing it. Basic single-state products and refinement comparisons share
this path. A diagonal expectation request does not compute an entire transition
matrix. The existing standalone estimate remains available to actual planning
callers; execution no longer prepares and discards the same word for its own
estimate before preparing it again.

ED and MPS connected-product diagnostics reuse small projected matrices for
identical ordered words within the current immutable frame. MPS uses the Gram
diagonal already computed for that frame instead of contracting its norms for
each word. Keys retain literal operator order and physical factor indices.
The full physical product is still applied before projection; fermion strings,
repeated-site order and non-Hermitian transition elements are preserved.

Reuse is local and bounded. Its allowance is a limited part of the existing
conservative result-storage reservation, with matrix and key/entry storage
counted; it does not add a new admission floor. Long keys can reduce the cache
to zero. No native operator tensors or full state vectors are retained by this
memo after the request. Public scientific results and original source bindings
are unchanged; basic MPS resource reports now describe the corrected phases.
All approximate numerical work remains double precision.

## Qualification

Five initial focused controls pass after the implementation fix. The complete
affected set of **260 tests** passes in 66.725 seconds (67.642 seconds for the
process, peak child RSS 427,720,704 bytes). These include actual ED/DMRG runs,
all seven finite local-space families, complex and ordered fermion products,
nonunit candidate norms, source/history consumers, and existing physical
entropy/MES/action controls. The 128-dimensional local-space regression retains
the required native site-operator memory admission checks. Replacing the public
accounting function with the original `f121f31f` implementation reproduces both
single- and two-source budget refusals; the corrected implementation accepts
the same requests and agrees with independent full-vector measurements.

The standalone public-tool control reopens three original Hu-model studies,
imports their completed arrays through the history interface, and makes fresh
ED/MPS measurements. Solvers are explicitly forbidden in this receiving control;
the affected test suite supplies the new-solve coverage. It checks single-state
products, two-trial comparisons, connected products, tight allocations, disabled
reuse, and reopening the completed successor study.

| Original model | ED dimension | Connected requests | Distinct ED/MPS words evaluated | Largest same-state reference error |
| --- | ---: | ---: | ---: | ---: |
| Toric 2×2, 8 sites | 256 | 36 | 44 | 6.36e-15 |
| Honeycomb hard-core boson 2×2, N=2 | 28 | 36 | 44 | 6.94e-16 |
| Honeycomb fermion 3×2, N=2 | 66 | 78 | 90 | 3.61e-16 |

The eight-site cases previously executed 108 words for 36 connected products;
the twelve-site request would execute 234 words without reuse. Each one-state
MPS candidate frame now needs one native Gram overlap. Plain products prepare
8, 8 and 12 words respectively, also when sharing them across two refinement
trials. The audit's eight single-state words previously compiled 16 times.
For every model, disabling optional reuse returns the same complete native
measurement result. Unit controls also exercise the original allocation with
reuse disabled and preserve full matrix elements on multi-state frames.

Actual public budget edges, in bytes:

| Model | Corrected estimate | Allocation | Duplicated legacy estimate |
| --- | ---: | ---: | ---: |
| Toric | 340,218,494 | 340,991,614 | 341,764,734 |
| Hard-core boson | 340,195,231 | 340,973,535 | 341,751,839 |
| Fermion | 341,500,294 | 342,820,094 | 344,139,894 |

All three requests compute successfully. The full control takes 10.229 seconds,
peak child RSS 237,207,552 bytes. All 282 original files, 9,180,917 bytes, remain
unchanged. These small systems test mechanisms and correctness; they are not
new phase-identification studies or a requirement to qualify every new size.

A separate matched native timing control compares the original functions with
the corrected implementation on one immutable Hu hard-core-boson 2×2 MPS and
the complete 36-product request. After one warmup pair, three alternating pairs
give median times **0.7135 → 0.2517 seconds**, with exactly equal complete output.
This is one workload's observation, not a universal speedup or platform study.
Standard-library thread limits are four, set before numerical imports; small
operations may remain serial.

Four original completed numerical-agent episodes also reopen with native state
loading and solving forbidden: 241 files and 55,047,038 bytes remain unchanged,
covering 23 measurements and 18 derived analyses. No new scientific-agent episode
was run, so this delivery does not establish better autonomous decisions.

Frozen ordinary **G0/G1 passes** in 315.245 seconds, peak child RSS
2,630,615,040 bytes. The worker and passive watcher have ended. No stronger
release/profile gate or new all-size campaign was introduced.

The retained failed attempts are development evidence: an initial nested helper
name collided with a result variable and was corrected before the frozen commit.
Two standalone-driver attempts used the unnormalized proposal instead of the
bound physical input, then broadcast a column record against a vector. Both
driver mistakes were corrected in a fresh output root; production source and
original scientific evidence were unchanged during qualification.

## Scientific-focus review and remaining scope

This closes the three confirmed measurement findings. Source identity,
independent spectral coverage, residual/orthogonality checks, finite-size
interpretation and variational-state quality still answer different scientific
questions; they were not removed as apparent duplication. The audit of retained
agent traces provides no evidence for another research planner or additional
mandatory agent instructions.

Warm-start planning still loads a prior MPS before estimating its refinement.
Metadata-only planning is a possible later simplification, but the measured
load was about 0.074 seconds and MPO preparation dominated that control. No
currently blocked consumer or material planning cost justifies widening this
patch. Reconsider it when actual retained-state size or measured planning cost
makes the benefit clear; it is not a new release prerequisite.

Numerical development and scientific research remain distinct. This delivery
improves the correctness and cost of tools available to the numerical agent;
it does not select a new phase study, require a topological verdict, or change
when target hypotheses are disclosed.
