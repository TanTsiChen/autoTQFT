# Blind remeasurement of original numerical states

This increment closes a reproduced continuation defect: a new numerical role
could read an earlier study's spectra but could not measure its saved states.
It therefore sometimes repeated ED for an already computed instance. The change
uses the existing physical input, blind history, archived frames, measurement
verbs and frozen analysis. It introduces no scheduler, registry or target-aware
numerical execution mode.

## Delivered behavior

The trusted task preparer optionally receives the original completed numerical
run. Its public reader verifies the complete study and original C collection,
where applicable. Only arrays bound by the exact blind-history export are copied
into the prepared input. Arbitrary extra files, changed bindings and another
study's identity are refused. Source archives and prior analyses stay unchanged.

The numerical role sees historical identifiers such as `history/s0001/p0001`
and explicit state availability. Existing measurement, transport, size and
sector operations can use these identifiers. Original plan definitions,
factor ordering, conserved-sector selection, double precision and spectral
coverage remain attached to the original bytes. An unavailable historical
array does not cause a solver invocation. The same physical data can support
new numerical questions; a new study freezes its own interpretation.

`max_runs: 0` is a valid numerical allocation for such research. Old solver
attempts stay in history and do not become new computations. The target
comparison consumer can follow a new observation back to an original frame,
including TEE and hypothesis-conditioned spectral/size comparisons. It still
cannot execute a numerical measurement or choose a new solver allocation.

## Qualification

The affected numerical-program and study-handoff suites passed 101 controls.
Separate partial-study, historical-frame and original C collection checks
passed 33 controls; the historical-frame tests overlap the first group.
New controls use actual dimensions 4 and 16. They include:

- new local and entanglement observations, repeated history transfer and a
  separate zero-run analysis, with Hamiltonian compilation and solvers disabled;
- original partial frames retaining their unresolved index coverage and
  double-precision state/quality records;
- complete versus missing conserved-sector unions, with no state loading;
- transport joining historical and current frames with original path bindings;
- corrupted arrays, an incorrect source identity, undeclared extra files and
  readable spectra whose states were not supplied;
- a new TEE measurement and spectral/size views reaching frozen target
  comparison without a new eigensolve;
- original C task results and producer ledgers remaining unchanged.

Two affected actual DSH composition controls passed: historical remeasurement
with zero new ED allocation, and the existing comparison/feedback/blind
continuation. These use scripted models and real workers; they qualify the
interface, not autonomous scientific judgment. Their run manifest and public
reader retain zero new solver attempts for remeasurement.

A separate test attempt exposed a broken transitive dependency in a shared
local DSH installation. Its failure log is retained. An independently installed
copy of the same dependency lock passed the affected controls. Existing
`research_loop.preflight` now loads `dsh --help`, in addition to checking the
executable, launcher import and role schemas. This detects that local failure
before inference without accessing credentials, making a network request or
submitting a job. It is not a runtime service or an automatic retry mechanism.

## Limits

Array copying adds disk storage and I/O; this increment does not implement a
shared storage service. Earlier text-only archives can lack ancestral states,
which remain explicitly unavailable. Loading original states preserves their
producer qualification; it does not independently revalidate an eigensolver.
Historical solver options remain data, not newly executable policy. A retained
or computed observable still needs its physical applicability and finite-size
limitations assessed. No phase, alternative TQFT or database admission follows
from a successful role, a positive finite gap or a matched expected dimension.

See the [numerical input boundary](../design/numerical-input.md) and the
[conditional ED screening results](conditional-ed-screening-results-2026-09-13.md).
