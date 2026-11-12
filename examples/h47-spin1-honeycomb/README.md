# H47 / M129: spin-1 honeycomb finite-size results

This package publishes **our own numerical results** for the ordinary spin-1
honeycomb XY/DM model labelled **H47 / M129** in the proposal history. The original
construction target was non-Abelian SU(2)2. The most informative computed
low-energy spaces instead contain **two isolated low states**, with entanglement
interference consistent with an Abelian semion / bosonic Laughlin U(1)2
interpretation. This is a useful finite-size result even though it differs from
the original target.

The combined finite evidence gives substantial support for intrinsic topological
order. It does not establish a unique chirality or thermodynamic extrapolation.
This package does not claim a new topological order or certify model novelty.

**No external expert spectrum, PES, figure, orthogonalized S matrix or independent
recalculation is included or counted as support here.** All numerical evidence
below comes from the four project-generated numerical deliveries. In particular,
the displayed S estimate is our original complex three-cut result, with its
nonunitarity retained. Literature references describe methods, not additional
measurements on H47.

## Read the package

| Question | Entry |
|---|---|
| What is the complete Hamiltonian, lattice and parameter point? | [Model definition](MODEL.md), [machine-readable model](model.json), [physical conditions](physical_conditions.json) |
| What did the calculations find? | [Results and interpretation](RESULTS.md), [derived numeric summary](results.json) |
| Which original report supports each result? | The four study entries below |
| What is preserved, sanitized or absent? | [Export notes](EXPORT-NOTES.md), [file provenance](provenance.json), [array-reference index](array-availability.json) |
| What can be reproduced without new many-body computation? | [Reproduction and validation](REPRODUCE.md), [validation record](VALIDATION.md) |

## Main spectral result

All rows use the same microscopic couplings and field:
`t1=1, t2=0.6, t3=-0.58, phi=2*pi/5, h=2.3, U=V=0`.
Every site retains all three spin states. Filling is an observed ground-sector
choice, not an imposed physical restriction. Energies are in units of t1.
Both exterior gaps in this table are measured **above the upper low state E1**.

| Geometry | Sites | Selected N | E1-E0 | Neutral exterior gap | Unrestricted exterior gap |
|---|---:|---:|---:|---:|---:|
| 4x3 cells | 24 | 6 | 0.001399515 | 0.229824159 | 0.061076314 |
| Compact 12 cells, periods (2,2),(-2,4) | 24 | 6 | 0.002103444 | 0.241799975 | 0.066395130 |
| 4x4 cells | 32 | 8 | 0.006176307 | 0.236892255 | 0.063456507 |

Direct sector spectra and geometry-specific bounds address competition with
**all** physical magnetizations. The bounds retain their numerically qualified
lowest-state premises; they do not claim every sector was diagonalized or that
small residuals alone certify eigenvalue indices. These are ordinary qualified
finite numerical results, not formal many-body interval proofs.

![Own finite spectra and raw conditional S](figures/finite-results.png)

The figure is regenerated from retained JSON by [plot_results.py](plot_results.py).
Its matrix panels use the first stored three-cut branch, without selecting a
branch by closeness to the semion benchmark or repairing unitarity.

## Original studies and how to read their succession

| Study | Scientific contribution | Original numerical report |
|---|---|---|
| 01: initial study | 8/12/18/24-site spectra and controls; all-charge field selection; 24-site coherent observables and three-cut interference | [Initial report](evidence/01-initial/research_report.md) |
| 02: compact torus | New 24-site shape with increased shortest circumference; fresh bounds, local observables and MES; early, incomplete 32-site MPS | [Compact-geometry report](evidence/02-compact24/research_report_final.md) |
| 03: 32-site qualification | Subsequent ED and independent searches, all-charge comparison, coherent local observations, static responses and first physical cut | [32-site report](evidence/03-charge32/research_report_final.md) |
| 04: 32-site multiple cuts | Five physical cuts, an independently prepared-pair check, complex cross-cut overlaps and boundary sensitivity | [Multiple-cut report](evidence/04-cuts32/research_report_final.md) |

The reports preserve their **then-current** conclusions. Study 02's unresolved
32-site charge/rank assessment was subsequently addressed by study 03. Study
03's one-cut scope was subsequently expanded by study 04. Neither earlier
limitation is the final package status. The poorly converged intermediate MPS
states remain visible and are not substituted for the later ED evidence.

The original small 18-site sample is in a different commensurability situation:
its selected N=4 gives density 2/9, rather than 1/4. Its nine-state band is
preserved in the initial study but is not presented as ninefold topological
ground-state degeneracy. Small controls and less favorable results were not
discarded to produce the three main rows above.

## Present stopping point

The 24/32-site evidence is ready for scientific consumption and a scoped
showcase. More size growth, a complete phase diagram, formal lowest-index
certification and a full T calculation are not prerequisites for reporting it.
No new ED/DMRG calculation was run to create this package. The separately
stopped 72-site exploratory MPS branch does not supply reliable phase evidence
and is not folded into these results; it does not negate them either.

This is a result/data publication. It changes no search policy, solver,
background task, scientific acceptance threshold or canonical database.
