# Numerical measurement sources and DMRG simplification

Reviewed: 2026-09-18.

The PR #52 source/precision findings and optional-cache admission regression
are repaired locally. The same source contract is integrated into the later
numerical correlation consumer. This is a developer correctness and reuse
delivery, not a new autonomous research episode or a topological-phase result.
PR #52 was still draft at `e19393ff` when checked; receiving and publication
remain separate.

## Source repair

The physical union columns were reconstructed correctly, but a redundant member
`plan` supplied the identity and precision metadata used by entropy comparisons.
Changing that bookkeeping anchor could reject a valid same-state comparison or
attribute its accuracy to a different sector. The earlier prefix-only correction
did not cover this case.

New measurements declare exactly one existing source:

| Source | Request |
| --- | --- |
| One saved ED frame or MPS | `plan` |
| A compared ED union | `sector_analysis` |
| An ordered MPS candidate span | `candidate_plans` |
| Previously measured MES bases | `mes_bases` |

MES references already bind their source count: callers omit `qs` and repeated
plan/candidate selectors. Cross-size union comparisons take the union references
directly in `sector_analyses`, without an anchor-to-union map. Tool guidance and
the shared comparison/report consumers use these forms.

Entropy state identity follows the nonzero coefficients of the original saved
run/column coordinates. Each contributing source keeps its own sector, precision
and selected-column residuals. Complete union coverage remains separate; a
coherent superposition receives no invented combined accuracy certificate.
Equal energies or independent runs do not imply the same pure state. This is
coordinate identity, not a universal physical-state equivalence algorithm.

The later correlation consumer records the ordered frame columns and separate
source-frame diagnostics alongside its selected state or projector. It does not
assign an entire union or candidate span to one run. Completed older comparisons
retain their original recorded views; new analysis can use the corrected source
binding without changing those completed records.

## Bounded DMRG simplification

- MES overlap analysis reuses the saved coefficient and normalized Gram matrices.
  Compatible coordinates and conditioning are checked. Missing old metrics stay
  unavailable; incompatible metrics are refused. Physical-action projection
  still contracts the actual states and operators.
- Connecting a task to C validates resources without performing a discarded,
  unselected ED preflight. Actual experiment planning retains its method-specific
  estimate. An explicitly requested preview remains available.
- Fresh MPS chain-prefix and explicit-region entropies share physical/parity
  semantics. Canonical prefixes use saved Schmidt values, with one canonicality
  check per request. Old diagnostics without parity evidence keep that limitation.
- Optional operator memoization shrinks or disables itself as mandatory workspace
  grows. A 129 MiB allocation again admits the 16-state control that the previous
  fixed cache reserve rejected. Real insufficient-memory refusals remain intact.

The audit found no project-owned DMRG eigensolver or additional automatic
parameter controller in these owners. TeNPy, warm starts, independent starts,
orthogonality references, Gram metrics, physical contractions, scalar summaries
and retained tensor files each have distinct purposes. Planning and frozen
compute-side compilation are not interchangeable. A smaller duplicate local-word
compilation opportunity remains unmodified pending evidence of material cost;
this does not justify a persistent cache or another operator framework.

## Runtime and numerical evidence

Evidence root: `WORK/numerical-source-repair-v1wqaoda/`.

The isolated implementation passes 308 focused controls. The combined source
`b30002c8` passes **338 controls** in 111.469 seconds, peak child RSS
479,870,976 bytes. They include actual ED/DMRG calculations, public job execution,
all seven finite local-space families, physical-region measurements, toric S/T,
complex nonorthogonal candidate metrics, wrong-state/relative-phase negatives,
unequal source precision, immutable history and the cache admission regression.
The final canonicality reuse cleanup separately passes 18 physical-measurement
controls in 7.205 seconds. These are focused development claims, not universal
solver or DMRG correctness guarantees.

The standalone runtime control uses the previously qualified Hu toric and
honeycomb inputs through the public numerical tools and C. It launches 14 actual
jobs sequentially, allocates four threads per job before native imports, inspects
initialization and numerical progress, records 67 reviews and collects all jobs.
The run takes 202.271 seconds; the largest sampled job RSS is 252,395,520 bytes.
Every job is allocated 2 GiB under a 4 GiB pool. Small native operations need not
use all four threads.

| Model | ED dimension | Refined MPS energy error | Refined distance from the ED ground span | Prefix entropy error |
| --- | ---: | ---: | ---: | ---: |
| Toric 2x2 | 256 | 3.55e-15 | 1.47e-15 | 0 |
| Honeycomb hard-core boson 2x2, N=2 | 28 | 1.78e-15 | 1.31e-13 | 3.33e-16 |
| Honeycomb spinless fermion 3x2, N=2 | 66 | 2.66e-15 | 1.44e-7 | 2.22e-16 |

Each MPS refinement increases the declared bond cap from 2 to 16 using the saved
coarse state. The coarse energy errors are respectively 3.0, 1.64e-3 and 0.2054;
successful process return is not treated as convergence. Complete momentum
partitions match the unsplit charge-sector spectra within 7.11e-15. Prefix
entropies are checked against a direct full-ket SVD. Finite TEE subtraction,
candidate MES measurements and subsequent matrix-only overlap/history reuse
also run. Their one-candidate overlap is a source/reuse control, not topological
S or evidence of a complete ground manifold. Nontrivial toric S/T and complex
two-candidate checks belong to the focused controls above.

The first runtime attempt exposed an unnecessary reader dependency on native
arrays after a successful matrix-only MES calculation. That is fixed and
covered for both ED and MPS text-only history; the successful run uses
`7360c753`. Failed attempts and their logs remain retained. The later prefix
cleanup changes neither physical results nor source selection.

## Original evidence and interpretation exposure

The bounded scan covers 203 retained size-analysis files under WORK, excluding
source snapshots, environments and pool copies. It finds 44 entropy comparisons,
five union points and one misattributed point, in the original independent-review
reproducer. That reproducer has no frozen scientific analysis or role record.
Its corrected successor source is the contributing run at tolerance 1e-12 rather
than the anchor at 1e-9; the entropy scalar is unchanged. The scan does not make
claims about unrecorded reasoning or records outside its stated scope.

The original Hu entropy role and PR #52 nine-role E2E numerical result reopen
with 198 files / 2,150,345,883 bytes unchanged. Four later correlation roles reopen
on the combined implementation with 241 files / 55,047,038 bytes unchanged,
covering 23 measurements and 18 analyses. These checks forbid new solves,
Hamiltonian recompilation and native state loading. They establish reading and
source continuity, not independent new scientific observations.

## Qualification and handoff

Isolated ordinary G0/G1 passes at `e3e19c4c` in 319.757 seconds with peak child
RSS 2,548,695,040 bytes. The TypeScript build passes. Final combined G0/G1:
`321884c7` passes in 311.963 seconds, peak child RSS 2,692,710,400 bytes.
The isolated implementation ends at `358478bf`; the combined executable
source adds only the previously qualified correlation/reader feature and its
source adaptation. Source-bound evidence remains available under the work root.

Receive the isolated `fix/numerical-measurement-sources` increment on PR #52's
`e19393ff` base first. The numerical correlation branch already contains its
repairs and the additional correlation consumer adaptation; that later feature
delivery remains a separate receiving scope. No push, PR comment, merge or
scientific-result rewrite was performed in this unit.

Scientific-focus review: the change repairs a demonstrated state attribution
error and removes duplicate inputs, needless state contractions and unused
preflight work. It adds no source registry, solver algorithm, controller or new
scientific inference policy. Further numerical development should follow a
demonstrated unsupported consumer or correctness defect, not repeat all-size
qualification or complete an agent's research agenda on its behalf.
