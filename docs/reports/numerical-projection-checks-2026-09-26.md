# Physical projection checks and finite-data precision

The public ED and native-MPS physical-action routes now both accept an
explicit empirical projection tolerance. Numerical span resolution and the
validity of the supplied physical gate no longer depend on that tolerance.
This closes the reproduced interface/rank-coupling item from the
[scientific-scope review](numerical-test-strategy-retrospective-2026-09-26.md#confirmed-interface-limitation-and-threshold-coupling).
It is a finite-tool correction, not complete autonomous-release acceptance.

## Change and scientific meaning

ED forwards the selected tolerance to the existing projection and optional
generator decomposition. Defaults remain unchanged: 1e-7 for explicit ED
vectors and 1e-6 for native overlap contractions. Results retain the selected
check, raw matrix, actual defects and the numerical singular-value threshold.

The ED rank uses the standard dimension-scaled binary64 SVD threshold.
Native rank uses its existing Gram roundoff and coordinate-error floor,
without the empirical tolerance term. Gram Hermiticity is checked against
floating/input uncertainty independently. A direction can remain resolved in
explicit vectors but become unresolved after contraction into a Gram matrix;
the tools preserve that information difference.

Native physical gates use the same 1e-9 unitarity/parity check as ED. The
native canonical check keeps its previous default 1e-6 independently of the
empirical projection tolerance. Thus a relaxed observation check cannot
authorize a nonunitary native gate or relax canonical precision. Invalid
gates retain failed measurements with no numerical result through the
existing public failure path.

No frame is orthogonalized to repair its MES interpretation; no raw overlap
is polar-corrected, rank or vacuum supplied from theory, or tolerance treated
as a certified error. Physical adequacy still depends on measured refinement,
conditioning, geometry, coverage and the discrimination being attempted.
The standard solvers, native defaults and research role are unchanged.

## Actual validation

All 296 affected tests pass in 64.02 seconds, covering topological arithmetic,
actual native MPS, public ED/MPS measurements, interpretation and retained
handoff. New and affected controls include:

- normalized near-parallel columns, true rank loss and known physical leakage;
- a Gram direction below binary64 resolution that direct vectors still resolve;
- rejection of malformed Gram data and nonunitary gates despite a loose
  projection check;
- cumulative gate norm drift, native compressed actions across seven finite
  local-space families, and exact toric physical S/relative-T controls;
- explicit ED generator tolerance, actual ED/MPS API behavior and unchanged
  stored measurements through public reopening.

The original Hu honeycomb finite 4x4 ED coordinate/action data and two native
MPS contraction records were independently reassessed in 2.60 seconds.
Eight ED and four MPS diagnostic cases retain rank two. ED raw projections
agree with the original physical projections within 5.31e-13; native raw
matrices and measured leakage are unchanged. Independent entry-ratio
arithmetic checks the relative twists. The original 206-file native study
reopens without loading states or repeating a solve, MES search or physical
action. This reuses the earlier full-coordinate and native-contraction
qualification; it does not replace those references or establish a new
physical phase.

The retained ED frame can pass a coarser empirical check while the measured
matrix remains identical. The selected native projections still fail even
at 0.02. These are diagnostic observations, not a recommendation of either
tolerance and not evidence that the underlying states became more accurate.

Evidence is under work key
`numerical-periodic-review-4vl6lg2m/p1-projection`. The qualified shared
environment and original scientific artifacts are reused; ordinary test
staging is cleaned. Source remains recoverable in Git. The initial test-only
expectations and private-helper call sites were corrected before the final
passing run. Ordinary G0/G1 passes on `fb7e19dd` in 1914.08 seconds. Actual C
collection confirms unchanged tracked source, stopped processes, the same
terminal result and a sampled peak of 3,790,618,624 bytes. The following
diagnostic correction retains its own delivery-head obligation.

## Next scope

Continue the existing quantity-level and physical-decision queue. Reuse
passed finite extraction controls and original Hu/Xiao evidence; test an
additional quantity only for an unmet claim or concrete numerical question.
General instructions must not prescribe the expected phase or next
calculation. Complete autonomous studies qualify planning, execution and
stopping, while independent focused development continues alongside them.

## Correctable physical-action requests

The following general-task run exposed a diagnostic gap. An ED circuit selected
two gate factors in descending order, contrary to the declared matrix-ordering
contract. The action owner correctly rejected it, but its ordinary `ValueError`
became a generic implementation failure. The agent received no explanation of
the correctable input. It independently isolated the gate ordering, corrected
the matrix convention and recovered the calculation. No erroneous physical
result or false scientific conclusion is established by this incident.

Intentional ED action rejections and native gate-unitarity/parity rejections
now use the existing typed unavailable-result path, retaining the concrete
reason and no physical result. Unexpected exceptions keep their implementation
failure handling and private diagnostic log. No new error framework, input
repair, gate reordering or relaxed physical check is introduced. An unavailable
measurement is not a verdict about its Hamiltonian or a stop for the study.

All 153 affected numerical tests pass in 33.70 seconds. Three actual C controls
pass in 9.81 seconds, including rejected-action collection after reconnection,
a corrected request using the same retained ED state, native MES actions and
compressed native actions. Public reopening preserves both failed and computed
records. The new unexpected-`ValueError` control confirms that private diagnostic
text is not exposed as an input remedy. Evidence is retained under the same
work key in `p1-action`; ordinary test staging is removed after completion.

The input audit also confirms that the completed task received neither a model
name nor a target answer: its physical JSON and rendered definition use the
existing neutral identifiers, and its research question is general. All twelve
input tests pass, including unchanged exact Hamiltonian action after relabelling.
The agent's recognition came from the physical definition and did not replace
actual ED and measurements. Free-text resources still require caller review;
the normalizer is not a semantic detector of hidden answers. The input contract
now removes stale wording about supplied target hypotheses and clarifies this
existing boundary. No model-specific harness or numerical tolerance is added.

The separate [autonomous-study assessment](numerical-p1-autonomous-qualification-2026-09-26.md)
records the actual scientific output, independent checks and remaining delivery
scope. A recognized Hamiltonian is not a numerical result.
