# Physical entropy method qualification — 2026-10-12

This numerical-owner unit addresses part of #150/#152. It adds an ordinary
physical-window selector and on-demand method notes, qualifies existing entropy
operations on explicit geometries, and compares methods on retained interacting
states. It introduces no solver, research controller, physical threshold or
automatic TEE classifier.

## Why this unit

The next useful question was whether existing states could supply better
independent entanglement evidence, rather than another larger state preparation
or an additional MES search. The earlier campaigns already calculated accurate
finite KP values. Their geometry and the interpretation of those values were
the incomplete responsibilities.

The input geometry owns positions and periodic images; the state basis owns
factor order; ED/native MPS own different contractions; research owns the
physical method and interpretation. `Geometry.window(bounds)` stays at the
first boundary. It samples actual basis positions in a lifted half-open
cell-coordinate box, including periodic seams, and returns factor indices,
image cells, full-period axes and contact with the open reference-cell box.
It neither treats arbitrary Hamiltonian bonds as a spatial mesh nor certifies
discrete connectivity or a bulk scale regime. Full-period windows remain
available for raw measurements and are explicitly distinguishable from a
contractible parent rectangle.

There is no new entropy optimizer in the maintained implementation. Existing
Schmidt operations and standard SciPy routines suffice for the focused
two-dimensional coefficient-space experiment. Its small research script is
retained as evidence, not adopted as a second MES engine.

## Exact and adverse controls

- Actual basis offsets, skew primitive vectors, nonzero origin, alternative
  factor order, periodic image shifts by hundreds of cells, empty samples,
  full-period strips and open-reference-box contact are checked independently
  of the selector using explicit rational image enumeration.
- An exact 18-qubit toric star-group state gives a KP value
  **0.693147180559945 = log(2)**. Every constituent entropy agrees with
  independent integer entropy counts through both ED and native MPS. Passive
  tensor reordering and translating the lifted patch preserve the result.
- A full-period wrapping partition can accidentally give the **same** KP
  scalar on this state. Agreement with a target constant does not prove the
  disk premise. The full-period geometry is exposed separately.
- Exact binary-linear-code rank entropies check rectangular LW annuli on
  32- and 72-qubit tori without constructing exponential vectors. The annular
  B region has two disconnected pieces; the half-combination is log(2).
- Locally distinguishable ferromagnetic product rays and their coherent cat
  state give a Renyi-2 torus contrast **log(2)** as well. Both ED and native MPS
  contractions reproduce it. The existing short-range cluster-state control
  also has a positive microscopic KP value. Neither scalar is an automatic
  intrinsic-order verdict.

The KP/LW interpretation follows
[Kitaev–Preskill](https://arxiv.org/abs/hep-th/0510092) and
[Levin–Wen](https://arxiv.org/abs/cond-mat/0510613). The tests qualify finite
measurements and their stated geometry, not a universal theorem for every
discrete region.

## Retained interacting-state experiment

Reuse the existing honeycomb hard-core-boson states from the pinned benchmark.
No eigensolver or DMRG job was launched and no original state was modified.
The two selected columns have Gram errors below 4.3e-15. In each region, the
Renyi-2 contrast searches both extrema over coherent normalized rays in the
same two-dimensional span, with two independent optimizer seeds and a direct
Schmidt evaluation of the returned rays.

| Retained instance | Hilbert-sector dimension | First axial contrast | Second axial contrast |
| --- | ---: | ---: | ---: |
| 12 sites, 3 particles | 220 | 1.5284424410 | 0.3749771207 |
| 24 sites, 6 particles | 134,596 | 0.6910391780 | 0.7055534391 |

Under the complete Abelian topological-manifold and common-boundary premises,
the reference contrast is log(2); the 24-site ratios are **0.99696** and
**1.01790**. This is the torus Renyi-2 contrast discussed by
[Zhu–Sheng–Haldane](https://arxiv.org/abs/1305.2255), not the single-disk
log(D). The very different 12-site axial observations remain visible and are
not forced to the reference.

On the same 24-site columns, the tested small rectangular KP partition gives
**0.0311624 / 0.0302959**; larger partitions give
**0.4286256 / 0.4412617** and, after displacement,
**0.3880786 / 0.4055835**. Each pair refers to the two original columns.
These numbers show finite region dependence, not a measured plateau.
One attempted small displacement leaves an elementary region empty and is
reported as such before calling the subtraction.

Cached purity and direct Schmidt entropies agree within **1.07e-14** across
the 16 extremum/seed checks. Eight matched 12-site native-MPS measurements
agree with their ED observations within **4.22e-15**. The two retained-state
experiments took approximately **0.15 s** and **0.80 s**, respectively, in
the qualified local environment. These timings exclude original state
preparation and are not a machine-independent performance claim.

The practical result is that useful independent entropy information was
already present in the retained states. Repeating microscopic KP subtractions
or merely increasing state accuracy would not address the method distinction.
Conversely, the conventional control prevents replacing one unreliable
scalar criterion with another.

## Focused agent receiving

The generic numerical role receives the two retained interacting instances
and an independent nine-site two-product-ray control. Inputs include physical
geometry, the saved state coordinates and recorded energies, with anonymous
observation labels. No model name, target phase, desired constant, selected cut
or prescribed entropy method is supplied. The question asks what independent
entanglement information can improve the assessment, permitting ordinary
scientific Python and existing operations, without new state preparation.
The library and notes are frozen separately from the writable research outputs.

The agent chooses 27 torus cuts across these observations and searches both
entropy extrema. It adds local distinguishability, displaced/circular KP
patches, an LW candidate, and cut-sensitive MES overlaps. Its geometry analysis
explicitly labels the spatial nearest-neighbor mesh assumption instead of
presenting it as the Hamiltonian's interaction graph. It records why several
sampled bands or annuli do not have the intended discrete topology. These
research scripts remain experiments, not general geometry or optimizer APIs.

The 24-site principal-cut contrasts reproduce the observations above. Other
sampled cuts span about 0.610--0.772 after excluding the disconnected diagonal
construction, so the near-log(2) agreement is conditional finite evidence, not
cut-independent accuracy. Circular KP patches also vary with radius, location
and the coherent state. The conventional control remains locally
distinguishable despite its exact log(2) entropy contrast. The agent explicitly
separates that explanation from a topological candidate.

Independent receiving uses direct sparse partial traces, rather than the
agent's purity cache or the public Schmidt implementation:

- All **54** returned entropy extrema agree within **5.50e-13**.
- **105** component von Neumann entropies, covering all seven terms and five
  rays of one KP partition per observation, agree within **1.78e-14**.
- All **84** saved KP/LW combinations have the recorded unions and signs.
- All **42** frozen input/library files remain unchanged.

This is retained-state method/interpretation qualification. The Hamiltonian
and its physical-condition contract are deliberately not supplied in this
focused task; the agent cannot reverify spectral coverage or promote measured
population support into the model's imposed filling. Native MPS qualification
in this unit is the matched deterministic contraction above, not an autonomous
DMRG study. Full Hamiltonian-to-feedback qualification remains separate.

The written assessment preserves positive finite evidence for a topological
candidate in the 24-site span, identifies the conventional product/cat
explanation separately, and does not assign a universal entropy constant.
It stops further retained-state sampling because more optimizer iterations
cannot enlarge the available bulk region or restore missing spectral scope.
It also derives conditional three-cut spin branches as isolated analysis;
those do not independently qualify a microscopic T operation. Receiving of the
separately proposed #261 operation and downstream comparison is not claimed.
The agent reaches a successful terminal in **951.29 s**, with no eigensolver,
DMRG or pending numerical job. Its complete trajectory is retained; the
final input check repeats the unchanged-file result. This elapsed time includes
method research, scientific code and report preparation, not just contractions.

## Scope and retained evidence

The reproducible experiment, source bindings, original-array checks and
results are in `WORK/numerical-topo-followthrough-20261012-U2Kt8o/`:
`entropy_methods_probe.py`, `entropy-method-results.json`,
`entropy-methods-probe.log`, `check_entropy_agent.py`,
`entropy-agent-focus/` and the affected-test logs. The focused-agent records
include the original question, frozen library, input bindings, complete
trajectory, research scripts, observations and independent receiving results.
The **90 affected tests pass**. Original
studies remain in their existing owner locations. This unit contains no new
large wavefunction archive; temporary scientific calculations use fresh output
roots and retain only their necessary small evidence.

Remaining work is explicit: a window does not qualify every sampled KP/LW
union, pinched geometry or finite-width regime; the new focused agent
qualification does not replace a Hamiltonian-to-feedback E2E; comparison and
lattice-feedback receiving remain separate. #150, #152 and #136 stay open.
