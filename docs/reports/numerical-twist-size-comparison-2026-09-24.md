# Relative-twist comparisons across finite sizes

The existing numerical measurement comparison now accepts relative twists at
different sizes under an explicit physical column correspondence. It retains
every vacuum branch, the original operation direction, numerical quality and
unresolved interpretation. This closes a small analysis-tool gap; it does not
qualify a thermodynamic twist, full complex S across sizes or autonomous use.

## Scientific reason and contributor experience

The [Hu/Xiao review](numerical-honeycomb-mps-t-2026-09-22.md) established why the
original MES coefficients, raw physical action, operation direction and all
vacuum branches matter. Hu's reviewed finite ED results are existing positive
evidence. Xiao's raw T attempt lacked the required retained MES coefficients;
a missing compact T field is not a successful extraction. Their geometry and
conventions cannot become a universal production recipe. In particular, Hu's
square honeycomb action is not automatically defined on arbitrary rectangles.

The [original refinement comparison](numerical-topological-extraction-precision-2026-09-22.md)
uses actual physical ray overlaps at fixed geometry. Different sizes occupy
different Hilbert spaces, so that alignment has no cross-size meaning. The new
path instead consumes independently justified sector/column correspondence.
It does not choose labels from agreement with a target or the observed twists.

## Implementation and limits

`compare_measurements(quantity="relative_twists", comparison="size")` reuses
the original MES/action evidence and the existing phase-difference calculation.
The first sample defines the reference column order. Each later sample supplies
a complete `column_order` permutation. Hamiltonian, couplings, boundary family,
MES cycle and homology-action convention must agree. Restricted sources also
need a declared charge/filling and sector sequence. The method does not certify
that physical interpretation; its result says `caller_declared_not_verified`.

Every source is compared to the first at the requested complex-plane chord
tolerance. Missing vacuum anchors remain incomplete; stable phases do not
upgrade failed action checks or state quality. Geometry reporting distinguishes
fixed-width growth, growth in both directions and repeated shapes. The tool
loads no states and performs no new solve, physical overlap, automatic label
search or extrapolation. The report exposes empirical agreement and the
conditional correspondence without recomputing the measurement.

Self-review kept one public entry and the existing source/history reader. No
new schema family, binding layer, solver or controller is introduced. Full
complex S needs its own justified gauge/label comparison. More elaborate fit
models and DMRG sweep policy remain the separate roadmap questions.

## Qualification

| Claim | Evidence | Scope |
| --- | --- | --- |
| Correct phase comparison | Independent complex controls with two, three and four columns, arbitrary phases/permutations and different Hilbert dimensions; wrong correspondence, missing anchors and failed physical projections | Focused arithmetic, without assumed physical categories |
| Actual public computation and handoff | Full ED on four, six and eight qubits, MES optimization, literal logical action, independent physical Z labels, positive/wrong mappings, changed coupling/cycle controls, frozen reopening and text-only history | Ferromagnetic logical-action control, not intrinsic topological order |
| Existing native-MPS evidence survives | Retained Hu-model Q measurements from our earlier native-MPS study before/after refinement, independent phase-ratio arithmetic, declared correspondence obtained from separately measured ray overlaps, report and completed readers | Receiving at one physical size, not a new Hu size-scaling study |
| Affected numerical consumers remain usable | All 315 finite-size, topological, public numerical, native-MPS and handoff tests pass, with no skips; 83.881 s driver time | Includes the previous entropy-analysis increment; no autonomous claim |

The Hu-model MPS receiving check reproduces both original branch discrepancies,
`0.003552671699314608` and `0.0007252686656389091`. Both remain above the
unchanged `1e-4` goal, and both source interpretations remain unresolved.
All 19 protected original text artifacts are unchanged. No tensor loading,
physical measurement or new solve is performed. Repeated geometry remains one
size point, rather than becoming invented scaling evidence.

The wider test run caught a report regression: the new twist-specific agreement
field was incorrectly read for an existing entropy comparison. Restricting that
display to its actual quantity/comparison fixes the failure; the original
consumer test and the complete affected suite then pass. Earlier fixture
attempts requested local gates in compressed ED coordinates outside the
qualified action domain; the actual control uses small full ED instead. Test
driver/report-escaping failures are also retained. No scientific threshold or
production solver behavior was weakened to make these checks pass.

## Evidence and remaining boundary

Work key: `WORK/numerical-twist-size-5ft4eqto`. `source.json` and `source.patch`
retain base `40b45fc93dfebaaf451010e1a8365bde3ecd4752` plus the producing source,
including the preceding entropy/review increment. `check.py`, `tests.log` and
`result.json` retain the affected test run. `receive_hu.py`, `hu-receiving.json`
and `hu-receiving-report.md` retain original-evidence receiving, with the final
public study in `hu-receiving/`. The qualified runtime is reused; each numerical
process is configured for four threads before library imports. No new source
checkout, environment or large state archive is created.

Final-source receiving reopens 181 retained files and checks all four report
links without recomputation. After byte comparisons, 37,647,010 bytes of
duplicate input/failed-report staging are removed; the public study still
reopens and its eight retained files remain unchanged. Failed attempt logs,
recoverable source patches and original scientific evidence remain. Ordinary
test states are removed by their test owners. `close_unit.py` and
`closeout.json` record this lifecycle check; no active research input is removed.
The 26 changed-file privacy checks, source-lifecycle inventory, task-ledger
validation, whitespace check and 479 local documentation links also pass.

This is developer tool/integration qualification. The general-task autonomous
episode remains on its original frozen source, monitored separately, with no
developer scientific continuation. Useful selection and interpretation of the
new size comparison need general-task follow-through; a prescribed successful
call does not qualify that ability. Current priorities remain in the
[numerical release roadmap](../ROADMAP.md#numerical-topological-extraction-release).
