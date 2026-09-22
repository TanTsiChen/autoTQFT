# Sparse native MPO centering for energy variance

The optional finite-MPS variance measurement spent avoidable time constructing
the centered operator. Implementation `c288091c` uses TeNPy's existing sparse
MPO addition for the same real scalar shift. The unchanged native double-MPO
contraction then computes the same signed variance. No compression, lower
precision, custom solver, model-specific path or new user parameter is added.

## Observed cause and change

The original retained S3 3x3 measurement has maximum MPS bond 8, maximum MPO
bond 818 and local dimension 6. Its graph has 3,980,628 virtual-grid entries
but only 17,151 occupied entries. The installed native `plus_identity` walks
the complete grid. Its scalar indexing repeatedly deep-copies tensor blocks,
including when selecting an empty entry. An interrupted exploratory trace
identifies precisely that native call, before second-moment contraction.

The caller now represents the scalar shift with native `OnsiteTerms` and
`MPOGraph`, then uses native MPO addition. This preserves sparse blocks and
the original Hamiltonian, state, energy origin and normalization. The existing
memory estimate still includes the simultaneously resident MPOs and the larger
double-MPO workspace; it remains a requirement estimate rather than a limit.
The native interfaces are documented in the
[TeNPy MPO reference](https://tenpy.readthedocs.io/en/v1.1.0/reference/tenpy.networks.mpo.MPO.html).
The qualification uses the existing installed TeNPy 1.1.1 runtime and its actual
source; no package or environment is replaced.

Centering now has entry/return progress alongside the existing second-moment
events. The result adds `centering_elapsed_seconds` and
`second_moment_elapsed_seconds`. The existing `contraction_elapsed_seconds`
includes all measurement work after MPO compilation, including centering; the
earlier 3,178.955-second observation must not be attributed solely to the
double-MPO contraction. Failure remains visible without changing the source
state or returning a scientific result.

## Same-state production result

Evidence is under `WORK/numerical-variance-layout-tbydd6kc`. The final run uses
the existing clean numerical checkout at `c288091c`, four numerical threads,
the qualified environment and the original state. The state is selected by
the original `m0003.json` measurement's `state_reference`; no new solve or
state archive is produced.

| Quantity | Original retained measurement | Current production measurement |
| --- | ---: | ---: |
| Complete measurement | 3,212.448 s | 59.138 s |
| Work after MPO compilation | 3,178.955 s | 28.029 s |
| Centering | Not separately recorded | 0.207 s |
| Second moment | Not separately recorded | 27.586 s |
| Energy | 4.946020578263218 | 4.946020578263218 |
| Signed variance | 1.6262524123049416 | 1.6262524123049413 |

The variance difference is 2.22e-16; the original numerical diagnostic status
is unchanged. The whole receiving process takes 61.987 s and peaks at
11,297,964,032 bytes, below the retained approximately 17.1 GB forecast and
the current 32 GB development scope. The old 3.6 GB observation was a sample,
not an old peak; no memory-speedup comparison follows from it. These are an
original research measurement and a later same-state qualification, not a
controlled hardware/thread scaling study.

## Correctness and consumer qualification

Five focused controls pass in 6.158 s. They include complete ED comparisons
for seven local-space families, both real and complex actions, one- and
three-factor boundaries, nonunit stored norm, large exact energy origins,
small/large scales, conserved spaces and signed roundoff. A new failure control
checks that failed centering preserves the state and emits the existing failure
event. An auxiliary three-factor control built from the source's six-state
local algebra also passes complete 216-dimensional matrix/eigensystem checks;
ground, excited and real/complex superposition variance errors are at most
2.22e-16. This auxiliary control is not a periodic S3-family phase benchmark.

All 336 affected MPS, observable, public numerical, retained-job, execution and
handoff tests pass on `c288091c` in 194.032 s. This includes actual C variance
execution, reconnection and historical-state measurement. Five original
studies reopen 781 files and 35 jobs in 15.861 s with state loading, new solves
and current-runtime equality queries prohibited. The original successful jobs
and one original failure stay unchanged. G0/G1 passes in 448.287 s. The complete
qualification driver takes 658.853 s and peaks at 2,731,540,480 bytes; its costs
are separate from the production variance measurement above.

`production-result.json`, `final-result.json`, `final-original-studies.json`
and their logs retain the final checks. No implementation or validation item
remains open in this work unit.

The exploratory records remain explicit. The block-sorting branch was stopped
without a scientific result after the preceding centering bottleneck was
identified. A first sparse-centering comparison mistakenly loaded a historical
chi8 state rather than the original measurement's later chi8 state. Its failed
8.39e-8 comparison is invalid as a same-state test. Reading the existing source
reference corrects this developer probe, with the original comparison tolerance
unchanged; no production binding policy or agent instruction is added. The
source family also correctly rejects a proposed 2x1 control. It is not forced
past its declared family condition. The single-site test fixture was corrected
to use native `from_product_state`, since native `from_full` requires two sites.

## Scope and retained material

This closes the demonstrated variance preparation cost and improves visibility
of the actual numerical work. Variance remains an optional state diagnostic;
it does not identify an eigenvalue index, establish spectral coverage or replace
energy and target-observable refinement. Further model research belongs to the
numerical agent. The supported developer version and later full-chain receiving
remain separate responsibilities.

The work reuses existing source, runtime and scientific states. Only small
qualification scripts, logs, results and the necessary failed comparisons are
retained in its work directory. No source/environment tree, input staging or
MPS copy needs cleanup. The original studies and reusable reader/runtime helpers
remain dependencies for future receiving; all original evidence stays with its
existing owner.
