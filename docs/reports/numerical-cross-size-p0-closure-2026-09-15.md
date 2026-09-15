# Finite ED cross-size scientific closure

This work closes the selected numerical P0 sequence around useful finite-size
science: comparable physical inputs, competing low-energy manifolds, justified
measurements, independent interpretation checks and a received source version.
It continues the [periodic qualification](numerical-periodic-ed-qualification-2026-09-14.md)
and [scientific measurement delivery](numerical-ed-science-closure-2026-09-14.md).
It does not require a new large-size certification run or a thermodynamic phase
verdict. The scientific objective remains two-dimensional intrinsic topological
order; a finite spectrum alone is not that verdict.

The retained work key is `numerical-cross-size-p0-ylfbvgy4`. Evaluator controls
and expected answers stay outside the numerical role's research input. There
is no new eigensolver, scheduler, role, public tool or model-specific production
path in this increment.

## 1. Comparable physical families

The retained spinless-fermion calculation contains 3x2, 3x3, 4x3, 6x2 and 5x3
tori with selected-sector dimensions 66, 816, 10,626, 10,626 and 142,506.
The first two spectra are complete; the others retain 16 low-energy states.
The review checks the Hamiltonian definition, parameters, periodic boundaries,
one particle per six physical factors, physical factor order and original
archive bindings. Shapes are the varying physical input, not an excuse to
combine different fillings or Hamiltonians.

The equal-area 6x2/4x3 comparison changes shape and shortest cycle at fixed site
and particle counts. The 3x3/4x3/5x3 sequence holds the width at three; it is
not growth in both physical directions. Neither group justifies an automatic
two-dimensional thermodynamic fit. The existing analysis retains this
distinction, explicit fitting assumptions when selected, and the original
sector and spectral-coverage scope.

## 2. Candidate manifolds, gap uncertainty and local physics

The review retains competing q=1,2,3,4 prefixes rather than selecting q from a
gap ratio. A q that cuts an unresolved degeneracy or lacks sufficient precision
does not gain supported state observables from having been requested. The
one-dimensional q=1 scalar local projection is vacuous. Splitting, exterior
separation, lowest-index support and state precision remain different evidence.

For q=3, the following are finite measurements in the original energy units.
The final column is a new measurement of the **same** norm-one number operator
at physical factor `(cell=(0,0), basis=b0)` on each retained frame:

| Shape | Internal splitting | Raw exterior separation | Trace-centered projected number norm |
| --- | ---: | ---: | ---: |
| 3x2 | 0.0337295 | 0.0383163 | 0.1313531 |
| 3x3 | 0.0584799 | 0.0246387 | 0.0286117 |
| 4x3 | 0.0180726 | 0.0229307 | 0.0181497 |
| 6x2 | 0.0015253 | 0.0372949 | 0.1204669 |
| 5x3 | 0.0177337 | 0.0308223 | 0.0269007 |

The original two-cell regions also cover the same bounded parity-even local
operator algebra. On 6x2 one unit-norm witness has deviation 0.8402867; on 4x3
the induced-norm upper estimate for that entire local algebra is 0.5326040.
The separation is stronger evidence than comparing two differently optimized
witnesses: within the retained frames and their floating estimates, the thin
q=3 span is more locally distinguishable. Its narrower band and smaller MES
overlap defect do not reverse this finding. These are not certified bounds on
an exact bulk ground space.

The full local-algebra intervals overlap between 4x3 and 5x3, so their separate
optimized witnesses alone do not order the worst-case distinction. The new
fixed number operator nevertheless has a resolved finite increase from
0.0181497 to 0.0269007. Independent occupation-bit actions reproduce all twenty
new q-prefix projections; no diagonalization is repeated.

Gap uncertainty also changes the interpretation. The 5x3 raw q=3 exterior
separation has returned-pair interval approximately
`[0.0308222697, 0.0308222727]`, but the retained coverage-limited interval is
`[0.0044701088, 0.0308222727]`. It overlaps the 4x3 interval near 0.0229307062.
The raw increase therefore does not establish an increase of the supported
exterior gap, much less a bulk gap. The slight splitting decrease and the
number-operator increase are separate finite observations.

The hard-core-boson 4x4 result from four fixed-size momentum windows likewise
remains partial. Its returned q=2 separation near 0.5592484 does not establish
an increase over the supported 4x3 value near 0.5326190: the retained 4x4
coverage-limited lower endpoint is zero. The original all-momentum request is
still unrun. It can answer a selected spectral question later; it is not an
implementation-release prerequisite merely because that size is larger.

## 3. Actual numerical research selects discriminating measurements

An actual `gpt-6-astra`/`max` numerical role uses the ordinary shared launcher
on immutable numerical commit `1a5742b1`. Its task contains the physical
Hamiltonian, an 8 GB research allocation and three bound prior studies. It is
an informed continuation, not an independent blind repetition. Supplier
declarations say no target answers were supplied, but the original history
already contains theoretical alternatives; that exposure remains explicit.

The role completes nine retained-state measurements and one five-geometry
comparison in 944.814 seconds, using neither of its two allowed new ED runs.
The physical family has hard-core bosons at one particle per four physical
sites, distinct from the fermion family above. Requested k, returned count and
the analyzed q are kept separate. Failed native attempts and uncertain larger
lowest-index coverage remain attached to the original states.

The consequential new observations are:

- On 4x3, the q=2 states have translation characters `(0,0)` and `(pi,0)`.
  On equal-area 6x2 both have `(0,0)`. Literal physical permutations measure
  these characters; the tool's spatial-action interface does not turn a
  microscopic translation into modular S or T.
- The role then selects the density channel
  `D_Q = sum_(x,y,s) (-1)^x (n_(x,y,s)-1/4)` and evaluates full physical
  density products before projection. For `S_Q = <D_Q^2>_connected/24`,
  the two eigenstate values are `(0.1845151, 0.1868815)` on 4x3 and
  `(0.0197581, 0.3818744)` on 6x2. Their similar mixed-pair averages conceal
  the strong difference between the thin-system pure columns.
- On 4x3 only about 0.74% of the first state's equal-time density weight in
  this channel lies inside the pair. Products of projected density matrices
  would discard the much larger contribution outside it. A weak equal-time
  pole is not a bound on low-frequency susceptibility or all ordering channels.
- The two retained column MES are measured individually without a new search
  or Gram repair. Their density modulation reaches 99.95% of the maximum
  available inside the pair, although the absolute amplitude is only about
  0.00755 around density 1/4. They are coherent, nonorthogonal finite states
  with energy spread, not stationary broken-symmetry ground states. Their
  near-balanced overlap with the other cut consequently has a concrete
  finite momentum-cat explanation in addition to a topological interpretation.

Independent occupation-bit number/product actions and bosonic permutations on
the original support reproduce the nine measurements. Product/covariance
matrix errors are below `3e-15`; permutation matrix errors are below `4e-14`.
An all-anchor calculation of the structure factors agrees with the role's
symmetry-reduced origin sums within `3e-12`. Original MES coefficient bytes
are reused exactly. All 128 numerical files remain unchanged; the independent
review takes 0.878 seconds and makes no Hamiltonian action or eigensolver call.

This is useful scientific judgment: it identifies a competing mechanism,
limits the evidential weight of an earlier observation and selects bond/current
spectral weight and growing-width geometry as discriminators. It neither
forces a topological fit nor treats every unresolved limit as a reason to
repeat ED. One informed continuation does not establish universal autonomous
research competence or measured transfer to unseen models. The result and its
review can be reused as experience; no new mandatory agent instruction is
introduced.

## 4. Independent positive and adverse two-dimensional controls

The evaluator compares two LxL periodic families at L=2 and L=3: a toric-code
edge-qubit Hamiltonian and two independent Ising ferromagnets on the same two
factors per cell. With the declared normalization both have four ground states,
zero internal splitting and exterior gap four. These matched low-energy
summaries are not a claim that the entire spectra coincide.

Local physics separates them. The toric ground span has vanishing one-site
trace-centered operator projection to the checked precision; the ordered
span has a norm-one Z witness with deviation one. Thus cross-size agreement
of q, splitting and gap does not identify intrinsic order.

The toric reference independently counts signed star orbits, holonomies and
all even excitation syndromes; the Ising reference enumerates its full
occupation-diagonal spectrum. Both energy histograms account for all states.
At L=2, standard complete Hermitian diagonalization agrees with these spectra
and complete ground spans. At L=3, dimension 262,144, generic production
Hamiltonian action checks the explicitly constructed ground states; there is
no new custom iterative eigensolver or claim of a large full-matrix solve.

This small control is executed and collected through minimal C: 0.809 seconds,
198,443,008 bytes sampled peak RSS, four allocated threads and 2 GB planned
memory. Small work need not occupy every allocated core. Together with the
earlier seven-local-space, ordinary/joint-sector, sparse/adaptive and modular
controls, this checks scientific interpretation without making an external
reference or a same-size cost pilot mandatory for every production request.

## 5. Version receiving and retained evidence

Numerical work receives committed full-chain `e7b62804` and then `255d5568`.
The merge keeps joint-sector source bindings, Chern measurements, historical
MES dependencies and actual compressed-frame limitations. Historical MES uses
the existing checked evidence reader; overlapping capability prose is reduced
without adding another adapter. Incoming task events are replayed through the
canonical writer, preserving the numerical ledger's original prefix.

The three actual modular, flux-refinement and new cross-size episodes reopen
through the combined public numerical consumer. Their exported histories
validate, reports regenerate without ED, and all 717 original numerical files
remain unchanged. This is numerical-owner receiving against the selected
shared source; full-chain-owner acceptance and publication remain separate.

Final qualification passes on the combined immutable source:

| Check | Result |
| --- | --- |
| Affected numerical, geometry, spectral-window, MES and history consumers | 251 tests, 58.527 s |
| Received scalar backend and confined lattice consumers | 39 tests, 12.044 s |
| TypeScript build and actual numerical host schemas | Pass |
| Full DSH consumer suite | 56 passed, one optional PDF-image test skipped, 67.84 s |
| Three actual numerical studies and exported histories | Publicly reopened; 717 files unchanged; no ED |
| Ordinary G0/G1 | Pass, 227.646 s; maximum child RSS 2,703,540,224 bytes |
| Frozen-source comparison | 621 executable/runtime files identical to the delivered checkout |
| Documentation links and privacy | 142 relative links resolve; scanner and 20-case self-test pass |

The final receiving environment contains the installed numerical dependencies
and the already qualified exact-arithmetic dependency: NumPy 2.5.1, SciPy
1.18.0, SymPy 1.14.0, python-flint 0.9.0, petsc4py 3.25.4 and slepc4py 3.25.1.
It is separate from existing research runtimes. Initial receiving attempts
exposed a missing launcher/work configuration, an external-package-path overlay
incompatible with confined imports, and missing python-flint in the standalone
numerical environment. Those operational failures are retained. The corrected
complete environment passes on unchanged scientific source; no mathematical
result is manufactured from the earlier failures. Preparation/read-path errors
and the corrected local snapshot inventory are retained separately as well.

The five P0 steps and the finite numerical developer version are closed.
The historical parallel-execution task is also reconciled with its completed
memory/monitoring successors; continued physical research is not a reason to
leave that engineering task in progress. Receiving the numerical branch does
not require QuSpin, a new module registration or another large benchmark.
The shared owner should receive the numerical delta relative to `255d5568`,
including ordinary momentum/charge unions, their physical measurements and
size analyses, periodic response, historical evidence and the scoped report.
Its accepting commit and any remote publication remain that owner's actions;
this numerical session does not change the concurrent checkout or publish it.

The retained local evidence includes:

- `analysis/joint-review.json`, `analysis/fermion-cases.json` and
  `analysis/matched-origin-number.json`;
- the C-collected `matched-controls/report.json` and individual control records;
- `size-research/attempt-01/report.md` and the original numerical analysis;
- `analysis/research-interpretation-review.json` and
  `analysis/combined-history-receiving.json`;
- immutable source snapshots, complete source comparison, check logs and all
  failed operational attempts.

The completed finite capability leaves explicit scientific questions: which
low-energy manifold survives a growing shortest-cycle sequence, whether local
ordering weight persists, whether adequate spectral coverage can be established
for a selected larger system, and when geometry permits asymptotic TEE or
physical modular extraction. These guide future experiments. They are not an
unbounded queue of new ED algorithms, per-size certifications or mandatory
TEE/MES/S/T bundles.
