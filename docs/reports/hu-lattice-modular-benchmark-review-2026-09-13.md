# Hu lattice models as modular-measurement benchmarks

This dated review selects concrete scientific reproduction targets for the
existing ED implementation. It reviews source definitions, literature,
measurement applicability and planning arithmetic; it performs no new
many-body diagonalization and changes no solver or research policy.

Remote inspection found the repository's `hu/lattice-numerics-architecture`
at `56a6453184ce96c776026b6634668535b87c01af` and the corresponding fork
branch at `8b42e38563427beb07d4c484e061ae4c5a901449`. Their model,
lattice-contract, common geometry and observable files have no differences.
The numerical consumer inspected here is `c0710ccc`; its kernels retain
`39559a7d`. The received `c7706ff2` consumer has the same relevant interface
limitations.

## Models and reference scope

The [four-model index](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/INDEX.md)
contains the following useful benchmarks. Fillings below are particles per
unit cell, with two sites per cell in the three hopping models. A model
family does not imply topological order at every parameter or finite size.

| Model | Selected reference input | Modular objective |
| --- | --- | --- |
| Toric code | Periodic square edge spins, positive star/plaquette couplings | Exact ground span, noncontractible loops and supplied microscopic S/T actions. Existing numerical qualifications already cover this physical family. |
| Honeycomb hard-core boson | 4x4 cells, 32 sites, 8 particles; filling 1/2; t=1, t'=0.60, t''=-0.58, phase=0.4 pi, V1=0 | MES and S; a physical sixfold rotation supplies additional spin/T information, subject to conventions and surviving ambiguity. |
| Honeycomb spinless fermion | 4x6 cells, 48 modes, 8 particles; filling 1/3; same hoppings, V1=1 | Three-state candidate band, fermionic MES and finite S. The selected profile has no T oracle. |
| Checkerboard hard-core boson | 4x5 cells, 40 sites, 5 particles; filling 1/4; t=-1, t'=1/(2+sqrt(2)), t''=-1/(2+2sqrt(2)), phase=pi/4, V1=8, V2=0 | Four-state candidate band, two-cut MES and complex finite S. The selected profile has no T oracle. |

The three FCI profiles cite [Zhu, Sheng and Haldane](https://arxiv.org/pdf/1305.2255v1).
The paper provides the corresponding finite S calculations and uses the
honeycomb rotation overlap as a product U S^-1. Its U includes a common
central-charge phase. Thus an available physical rotation can precede a
general adiabatic Dehn-twist implementation; the rotation matrix itself must
retain its actual modular word. Selected fermion and checkerboard examples
provide S without a corresponding T extraction.

## Source conventions that matter

The models specify literal hopping arrows, adjoints, torus multiplicities and
the common site index `2*(x+Lx*y)+sublattice`. Reversing the phase arrows or
the oriented coordinate frame affects chirality-sensitive comparisons.
Fermionic actions and subsystem regrouping also require the occupied-mode
permutation sign. These definitions should be independently transcribed into
the existing generic Hamiltonian contract and compared on complete small
systems with QuSpin.

The [checkerboard MES oracle](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/oracles/mes_v1.toml)
retains nonzero overlap and a documented normalization discrepancy in the
paper. Four equal amplitudes have normalized magnitude 1/2; magnitude 1/4
has squared norm 1/4. The reported cut-I support has 16 sites and its
complement 24, while cut-II splits 20/20. Treating both as even halves would
change the experiment. The [finite S oracle](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/checkerboard_hardcore_boson/benchmarks/oracles/modular_s_v1.toml)
retains the published correction instead of replacing it with an ideal matrix.

The [honeycomb T oracle](https://github.com/liangdonghu/autoTQFT/blob/8b42e38563427beb07d4c484e061ae4c5a901449/lattice_numerics/models/honeycomb_hardcore_boson/benchmarks/oracles/modular_t_candidates_v1.toml)
is explicitly a candidate-set reference: vacuum/spin identification remains
ambiguous and the common phase unidentified. Its finite S reference is also
partly a cross-implementation, Lowdin-processed quantity, not simply a quoted
raw paper matrix. These distinct reference roles must survive reproduction.
Agreement with a preferred theoretical value cannot choose a branch or
replace a nonorthogonal measured MES basis.

## Available source is not a complete numerical replay

Hu's common MES and modular workflow manifests remain `specification_only`,
and its ED example index promotes no executable example. This does not mean
that the branch has no executable science: it has minimum clustering,
branch enumeration and modular diagnostics, together with historical run
summaries. The three FCI fixtures explicitly lack complete original production
packages; their regression regenerates compact reports without executing a
production eigensolver. Two mark benchmark eligibility `ineligible`, and the
legacy honeycomb boson fixture marks it `not_replayable_from_legacy_summary`.
Those records guide reproduction but do not establish a newly verified run.

## Gaps exposed in the current numerical consumer

The existing [measurement owner](../../prototype/autotqft/realization/numerical_program.py)
and [topological kernels](../../prototype/autotqft/realization/topological_observables.py)
already provide finite-space entropy, MES optimization and physical-action
projection. The reviewed examples identify three specific limitations:

1. Public `modular_s` accepts exactly three MES bases. There is no public
   two-cut comparison route matching the selected rectangular paper examples.
   Raw overlaps and their Gram matrices should be available in a common
   retained frame; interpretation as S requires the physical cycle, phase
   and label assumptions. Neither three cuts nor presumed anyon labels should
   be imposed on every experiment.
2. Explicit physical mapping-class and endpoint actions refuse compressed
   sector states. A generic physical-index action must preserve fermionic
   signs and expose amplitude leaving the supplied coordinate support or
   low-energy span. Projecting that amplitude away is not an implementation.
3. The public action label only admits `S` or `T`, although a rotation can
   realize a product of generators. The actual integer cycle matrix is
   retained, but a composite action cannot be named faithfully through that
   label. Extend the existing measurement representation minimally; no new
   model-specific measurement or research manager is needed.

Recent honeycomb HCB research already validates smaller interacting spectra,
local observables and finite MES measurements, as recorded in the
[autonomous-study report](numerical-autonomous-2d-qualification-2026-09-13.md).
It does not reproduce the reference-size S/T experiment. Candidate-q,
geometry, local distinguishability and MES studies should proceed together.

Symmetry use in previous tests has two different scopes. Production
`conserved_sectors` supports commuting charges diagonal in the physical product
basis: additive integer charges and product parity. Number, magnetization and
joint spinful-number controls compare complete block spectra and reconstructed
states with full diagonalization; pairing controls accept conserved parity
while refusing broken number conservation. Actual HCB research uses fixed
particle number, reducing the 24-site, six-particle calculation from 2^24
product states to 134,596 coordinates. It does not use momentum blocks.
Independent evaluator references do use translation blocks: the 5x2 HCB
reference retains their complete union spectrum, and the 4x3/6x2 references
resolve all twelve momentum sectors. Other evaluator controls use global
cyclic symmetry. These reference constructions are not a general production
symmetry interface.

The public `combine_spectra` currently accepts unrestricted lowest-index
coverage only when every nonempty sector supplies a complete spectrum.
It can report partial-sector observations but has no general acceptance route
based on qualified partial low-energy spectra. Requiring every eigenstate is
unnecessarily strong for a global low-energy objective. A production
translation decomposition needs a partial-spectrum merge with explicit
sector coverage, validated low-index evidence and sufficient window boundaries;
small residuals alone cannot supply that evidence. This is part of completing
the existing ED representation and analysis path, not a new eigensolver.

## Size and cost review

Exact binomial arithmetic gives the following fixed-number dimensions.
Storage is decimal GB, in complex128; the final column is one 256-column
array only, not a complete solver estimate.

| Input | Dimension | One vector GB | 256 columns GB |
| --- | ---: | ---: | ---: |
| Checkerboard 3x4, N=3 | 2,024 | 0.000032384 | 0.008290304 |
| Checkerboard 4x4, N=4 | 35,960 | 0.000575360 | 0.147292160 |
| Checkerboard 4x5, N=5 | 658,008 | 0.010528128 | 2.695200768 |
| Honeycomb HCB 4x4, N=8 | 10,518,300 | 0.168292800 | 43.082956800 |
| Honeycomb fermion 4x6, N=8 | 377,348,994 | 6.037583904 | 1,545.621479424 |

Calling the existing `adaptive_storage_estimate` at `c0710ccc`, with
complex128, its default chunk size/iteration setting and zero additional
matrix/reference storage, gives checkerboard 4x5 **28.866 GB for 4-to-8**
and **56.904 GB for 8-to-16**. For checkerboard 4x4 the corresponding
estimates are 1.760 GB and 3.341 GB. These include the current native allocator
and previous-window allowances but exclude Hamiltonian assembly, sector
construction, resident sparse matrices and measurements. They are planning
arithmetic, not measured RSS or fundamental ED lower bounds.

Consequently the attractive dimension does not yet admit a reference-size
checkerboard job within the shared 32 GB allocation. Complete representation,
workspace and measured cost review is required. Generic translation-sector
decomposition is a scientifically justified candidate; all relevant sector
coverage and physical reconstruction must be checked. Do not silently lower
the required low-energy window or discard recovery to fit an estimate.

The concrete recommended reproduction sequence is the checkerboard small
complete reference, intermediate 4x4 study, and budget-qualified 4x5 paper
input; then the honeycomb rotation route and the larger fermionic reference.
Existing toric controls remain regressions. This is a scientific benchmark
recommendation, not authorization of an oversized job or a new release gate.
Expected modular answers remain evaluator-side for autonomous studies, in
accordance with the accepted numerical-input policy. No contributor workflow
or mandatory disclosure stage is adopted by this review.
