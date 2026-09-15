# Public conserved-sector ED, 2026-09-12

This numerical increment extends the isolated receiving baseline `e83c3cc6`,
which is based on full-chain `2f92d1b2`. It does not change the lattice contract,
add a model-specific solver, or establish general release readiness. Active
full-chain adoption remains a separate receiving step.

## Implementation and scientific scope

The existing numerical tools accept explicit conserved integer sums and parity
products. Exact charge checks precede direct sector-coordinate generation.
Small sectors use complete Hermitian LAPACK; partial sectors use the existing
adaptive LOBPCG or optional PRIMME consumer. The original product indices,
physical factor order, full dimension, chosen label and conservation evidence
remain bound to plans, archives and reopened measurements. No full product
state is allocated to represent a sector. Sparse assembly, native work and
observable working arrays enter memory upper estimates.

Complete-sector gap estimates and subspace precision are explicitly scoped.
Global lowest indices remain unresolved: counting all charge dimensions does
not solve all charge sectors. Fixed filling, fixed particle number and full
space can have different ground states and gaps. Conditional sector scaling
declares its charge sequence and preserves each selection.

Local transition density matrices, ordered products, entropy, TEE and MES use
compressed physical coordinates directly. An entire fermionic word is compiled
before its final restriction; intermediate parity-changing factors are not
individually projected away. Microscopic mapping-class actions on compressed
frames remain unavailable pending qualification. No TEE or MES output acquires
a thermodynamic or phase conclusion from this interface change.

## Retained validation

Work key `numerical-ed-release-_jba1xca` retains original experiments, source
manifests, failures and logs. `sector-source-1-manifest.json` binds the exact
source used by `sector-c-1`; subsequent source edits are covered separately by
focused checks and are not retroactively attached to that experiment.

The affected 125-test run covers conserved sectors, seven baseline local-space
archives, partial/full physical-state measurements, public numerical tools,
old partial studies, finite-size consumers and strict eigenpair comparison.
Public compressed TEE testing found and repaired a missing memory argument in
the tool-to-kernel call. A public MES calculation and noncontiguous fermionic
cuts exercise the same retained coordinates. Old archives are not rewritten.
Another 110-test native/low-energy/archive regression run passes after the
complete-cost accounting correction; it overlaps the first run's archive
tests and is not an additional 110 distinct scientific models. The final
reference-assessor controls preserve explicit failure against adequate
conditioned references, including wrong indices and short native returns.
The ordinary G0/G1 development gate passes. Skill validation and all 214 local
relative documentation links checked in the changed documentation pass too;
none of these checks constitutes scientific release or admission.

The actual C control solves an open 32-site two-fermion chain, whose full
dimension is 2^32 and selected dimension is 496. Each job receives four threads
and 2 GiB. Independent one-body sine waves and two-body Slater determinants
provide all reference energies and eigenvectors. The comparison checks every
returned ordered energy and each complete eigenspace, with containment at a
cut degenerate boundary.

| Path | Returned states | Maximum energy error | Maximum eigenspace error |
| --- | ---: | ---: | ---: |
| Complete sector LAPACK | 496 | 9.77e-15 | 1.50e-12 |
| Adaptive LOBPCG | 12 | 3.11e-15 | 3.19e-11 |
| Adaptive PRIMME | 8 | 3.11e-15 | 3.47e-11 |

Both a contiguous half-chain cut and the noncontiguous even-site cut agree with
independent Gaussian ground-state entropy formulas; the largest absolute error
is 1.50e-13. Initialization and terminal progress pages reach EOF and remain
retained. All three jobs finish; sampled peaks are about 128 MiB. The analysis
reopens with both solve entrypoints disabled and all 62 retained files unchanged.
This free-particle control is not an interacting phase benchmark. Its small
sector does not establish multicore speedup, and different returned counts are
not a matched performance comparison.

## Precision audit and remaining release obligations

The original large-origin strict failures remain recorded. Separately
diagonalizing the same represented centered matrix with three LAPACK drivers
resolves both tested large-origin disagreements. The committed assessor
retains a two-driver conditioned-reference audit alongside the original test;
it changes neither cluster cuts nor tolerances and does not overwrite failure.

Fine qutrit spectra still exhibit disagreements in individual near-degenerate
directions. Some exceed disagreement between reference drivers; others are
below the precision justified by those references. A larger accurate span does
not make its internal individual eigenvectors correct. Neither these cases nor
all previously failing broad cohorts are closed by this increment.

General finite-space ED release requires continued lowest-k recovery and
false-acceptance qualification across fresh families and seeds, explicit
reference/state precision, global sector accounting when claiming unrestricted
spectra, matched complete-task cost tests, interacting two-dimensional
geometry/perturbation studies, qualified TEE/MES/S/T assumptions and transport,
and actual blind-agent follow-up experiments. Unsupported or inherently
unresolved questions must remain explicit; merely returning `unresolved`
everywhere is not useful numerical capability. Product/database publication
and scientific phase admission remain separate decisions.
