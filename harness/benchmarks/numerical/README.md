# Numerical research benchmarks

The benchmark catalog has five testsets, listed in [sets.json](sets.json):

| Testset | Catalog | Manifest | Entries | Prepared | Pending | Scope |
| --- | --- | --- | ---: | ---: | ---: | --- |
| set-1 | [Original controls](set-1/README.md) | [cases.json](set-1/cases.json) | 6 | 6 | 0 | Four topological candidates and two gapped Ising controls; retained finite ED and matched ED/DMRG studies have been received. |
| set-2 | [Finite-system literature models](set-2/README.md) | [cases.json](set-2/cases.json) | 10 | 10 | 0 | Ten model families, including square-spin 208-A and case-209's received local constraints. Retained finite-scope receiving remains distinct from a fresh campaign. |
| set-3 | [Flat-band-projected models](set-3/README.md) | [cases.json](set-3/cases.json) | 2 | 0 | 2 | Kagome and honeycomb fermions at filling 1/3, with the interaction projected into the lowest flattened band. |
| set-4 | [iDMRG-dependent reference extraction](set-4/README.md) | [cases.json](set-4/cases.json) | 1 | 1 | 0 | Kagome exchange/chirality, previously set-2/case-004; the cited S/T extraction starts from iDMRG. |
| set-5 | [Selected SU(2)-DMRG capability studies](set-5/README.md) | [cases.json](set-5/cases.json) | 3 | 3 | 0 | Triangular chiral spin, kagome Heisenberg at J2=J3=0.5, and square chiral spin at J2=0, Jchi=1; their selected SU(2)-DMRG reference studies are deferred from the first-release benchmark. |

Each set owns its catalog and manifest. Prepared inputs consist of
`model.json` and `physical_conditions.json`; pending entries have no placeholder
Hamiltonian files. The directory layout is:

```text
numerical/
  README.md
  sets.json
  set-1/  README.md, cases.json, case-ID/{model,physical_conditions}.json
  set-2/  README.md, cases.json, case-ID/{model,physical_conditions}.json
  set-3/  README.md, cases.json
  set-4/  README.md, cases.json, case-ID/{model,physical_conditions}.json
  set-5/  README.md, cases.json, case-ID/{model,physical_conditions}.json
```

The catalog contains 22 parameter entries in 20 model families, with 20
prepared physical-input pairs and two pending projected models. The triangular
spin case and the kagome Heisenberg J2=J3=0.5 parameter point moved from set 2
to set 5 on 2026-10-24. Square-spin 208-B moved unchanged to set-5/503 on
2026-10-26. Square-spin 208-A and the kagome J2=J3=0.6 ED reference stay in
set 2. Set 1 is unchanged. Within each set, related models are grouped by
primary paper and physical family. IDs start with the testset number; A/B
suffixes distinguish the agreed parameter points, not repeated measurements.

## Current and historical identifiers

New manifests, input paths and evaluator references use the following IDs.
Historical studies retain their original identifiers, source inputs and results;
use these tables to locate their current catalog entries. All moved input pairs
are byte-for-byte unchanged. Renumbering neither reruns nor upgrades a study.
Both A and B inputs have separate completed studies in the nineteen-input
campaign at `50ae45a97`; receiving and remaining scientific gaps are recorded
in [release receiving #136](https://github.com/TanTsiChen/autoTQFT/issues/136#issuecomment-6384006385).
Existing B results do not qualify A.

The 2026-10-26 relocation maps **set-2/case-208-B to set-5/case-503**.
It changes the current first-release scope from seventeen inputs to sixteen.
Historical nineteen- and seventeen-input studies keep their recorded
identifiers, questions and conclusions. The ongoing 32-spin ED study under the
old 208-B identifier remains capability research for 503; it is not a
first-release dependency. No conclusion is upgraded by this move.

The 2026-10-24 relocation has the following immediate mapping. IDs in the
completed nineteen-input campaign and its dated reports are the **previous**
IDs below. Interpret them with their producing catalog/source; a bare number
is insufficient when comparing records across this transition.

| Previous entry, through the nineteen-input campaign | Current entry | Model |
| --- | --- | --- |
| set-2/case-209 | set-5/case-501 | Triangular chiral spin |
| set-2/case-210 | set-2/case-209 | Constrained kagome ring exchange |
| set-2/case-211-A | set-5/case-502 | Kagome Heisenberg, J2=J3=0.5 |
| set-2/case-211-B | set-2/case-210 | Kagome Heisenberg, J2=J3=0.6 |

The older identifiers preceding that campaign map directly to the current
catalog as follows.

| Previous catalog entry | Current entry | Physical model / parameter point |
| --- | --- | --- |
| set-1/case-001 | set-1/case-101 | Toric code |
| set-1/case-002 | set-1/case-102 | Honeycomb HCB, filling 1/2 |
| set-1/case-004 | set-1/case-103 | Honeycomb fermion, filling 1/3 |
| set-1/case-003 | set-1/case-104 | Checkerboard HCB, filling 1/4 |
| set-1/case-005 | set-1/case-105 | Ordered gapped square Ising |
| set-1/case-006 | set-1/case-106 | Disordered gapped square Ising |
| set-2/case-002 | set-2/case-201 | Checkerboard HCB, filling 1/2 |
| set-2/case-010 | set-2/case-202 | Checkerboard fermion, filling 1/3 |
| set-2/case-016 | set-2/case-203 | Checkerboard fermion, filling 1/5 |
| set-2/case-003 | set-2/case-204 | Square Kapit-Mueller HCB, filling 1/2 |
| set-2/case-011 | set-2/case-205 | Honeycomb Moore-Read boson, filling 1 |
| set-2/case-018 | set-2/case-206 | Square Moore-Read boson, filling 1 |
| set-2/case-015 | set-2/case-207 | Square Read-Rezayi boson, filling 3/2 |
| New parameter entry | set-2/case-208-A | Square spin: J1=1, J2=Jchi=0.5, counterclockwise triangles |
| set-2/case-005 | set-5/case-503 | Square spin: J1=1, J2=0, Jchi=1, clockwise triangles; subsequently numbered 208-B |
| set-2/case-006 | set-5/case-501 | Triangular chiral spin |
| set-2/case-014 | set-2/case-209 | Constrained kagome ring exchange |
| New parameter entry | set-5/case-502 | Kagome Heisenberg: J1=1, J2=J3=0.5 |
| set-2/case-017 | set-2/case-210 | Kagome Heisenberg: J1=1, J2=J3=0.6 |
| set-3/case-008 | set-3/case-301 | Projected kagome fermion, filling 1/3; pending input |
| set-3/case-009 | set-3/case-302 | Projected honeycomb fermion, filling 1/3; pending input |
| set-4/case-004 | set-4/case-401 | Kagome exchange/chirality; iDMRG-derived reference modular data |

Earlier set-2 duplicates 001, 007 and 012 map to set-1 cases 102, 103 and
104 respectively. Earlier set-2 entries 008/009 map to set-3 cases 301/302;
set-2 entry 004 maps to set-4 case 401. The unidentified honeycomb Z2 entry
013 remains excluded. Historical reports and frozen campaign inputs retain
their original paths; these are lookup mappings, not runtime compatibility
aliases or rewritten evidence.

## Published methods and topological evidence

The [literature asset database](literature-assets/README.md) and its
[linked model index](literature-assets/INDEX.md) retain the current testsets'
topological orders, lattice constructions, source versions and scoped
method/size/evidence records. Its initial asset view contains the 20 topological
parameter entries in 18 families; the two Ising controls remain in inventory
statistics but are excluded from that view. Prepared inputs, source-reported
physics and this project's reproductions remain separate facts.

Each set records the corresponding papers' methods, geometries, sizes, bond
dimensions and extracted observables: [set 1](set-1/literature.md),
[set 2](set-2/literature.md), [set 3](set-3/literature.md),
[set 4](set-4/literature.md), and [set 5](set-5/literature.md).
These are evaluator references, not prescribed simulation parameters or claims
about this project's results.

The [first-release scope](../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary)
excludes ES measurement, level counting and ES-based identification from
standard measurements and acceptance. Preserve the papers' ES results as
reference context and any project ES observations with their stated limits.
An absent ES comparison is not a missing first-release requirement; assess
the agreed identification target from the applicable standard data.

Set 4 separates cases whose cited benchmark topological extraction relies on
iDMRG, without a verified finite-ED/finite-DMRG extraction of that result.
Constructing a finite torus from an infinite MPS still belongs to that route.
A paper that also uses iDMRG does not erase its independently demonstrated
finite-system results; mixed-method entries identify each observable's route.
This classification does not add iDMRG to the current numerical tools or imply
that finite methods could never work. Newly verified reference paths can change
the classification. Unknown methods are marked unverified, not guessed.

Set 5 retains the specifically deferred triangular-spin, kagome J2=J3=0.5,
and square-spin J2=0, Jchi=1 benchmarks whose selected finite references use
non-Abelian SU(2) DMRG. The current
TeNPy route uses Abelian charges; it does not implement SU(2)-multiplet tensors.
This is an evaluator capability distinction, not a solver restriction or an automatic rule moving
every paper that uses SU(2) into set 5. Other set memberships remain as agreed.
Sets 1 and 2 now contain sixteen inputs (six plus ten). Under the
[release boundary](../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary),
flat-band-projected Hamiltonian computation for set 3, iDMRG for set 4 and
native SU(2) DMRG for set 5 are post-first-release capability development.
All three sets and these capabilities are excluded from both the first-release
development plan and acceptance; retaining their inputs and references does
not create an implementation or qualification requirement for that release.
The original nineteen inquiries remain evidence
under their original scope, including the relocated cases' unresolved results.

Sizes distinguish physical sites, unit cells and projected band orbitals.
Bond counts preserve the paper's symmetry convention: SU(2) multiplets are not
interchangeable with U(1) states. ED has no MPS bond dimension. "Not reported"
means the inspected text omits the value; "unverified" means the needed source
has not been checked. ES denotes entanglement spectrum; PES denotes particle
ES. Entropy differences between MES, cylinder intercepts and disk TEE are
different measurements. A paper's modular U is recorded as T only with its
convention stated. Absence of a reported observable does not prove that the
observable is impossible to obtain.

## Physical inputs

These manifests are data, not launchers, method selectors or scientific
acceptance programs. Case IDs identify the current testset as well as its
entry; retain both set and case when referring to historical evaluator records.
Paths are relative to their containing manifest.
A pair of null input paths means that the Hamiltonian and physical conditions
have not yet been prepared; that entry is not executable. Non-null paths refer
to ordinary `lattice-model@v2` Hamiltonians and separate explicit
`physical_conditions` documents.

Catalog membership, a prepared input and a scientifically qualified result are
different facts. A campaign explicitly records the cases it ran and the cases
left unprepared or untested; a runnable subset is not a whole-set pass.
Catalog inclusion does not enlarge every development test into a campaign.
Select cases by the [current capability gap](../../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
Set 1's six original models provide mature controls; their passes do not
qualify failures exposed by set 2 or other actual research. Conversely, no
testset is a mandatory replacement suite for every change. Original failure
validation, regression and transfer have distinct purposes. The evaluator
records that scope without disclosing model labels, expected answers or
successful parameter recipes to the scientific agent.

The six original inputs, now under `set-1/`, retain the exact physical bytes used in the
[native-capability campaign](../../../docs/reports/numerical-contract-benchmarks-publication-2026-10-10.md#physical-input-and-qualification).

All new autonomous benchmark studies use the same input boundary as an actual
lattice proposal:

```python
from autotqft.lattice.expressions import load
from autotqft.lattice.numerical_input import prepare_numerical_study

physical = prepare_numerical_study(load(model_path), load(conditions_path))
# Stage only physical["model"], physical["physical_conditions"], general
# research guidance and the qualified tools into a fresh research workspace.
```

The initial instance is a physical example, not a prescribed size schedule.
Research selects further instances and reevaluates extent-dependent conditions.
An empty charge list explicitly means unrestricted physical scope. A fixed
filling is part of the scientific problem, not a suggested solver sector.
Do not replace these inputs with a Hamiltonian implemented in a test driver.
Independent Hamiltonian implementations remain valuable evaluator controls.

The retained-input check lives in
`autotqft.lattice.numerical_input_test.NumericalInputChecks.test_retained_benchmarks_use_joint_physical_input`.
It checks joint preparation, selected exact Hamiltonian columns and preservation
of physical conditions after a size change for every distinct prepared input
across all sets. It is a transport regression test, not a substitute for
autonomous E2E qualification.

## Evaluator information

This section, all catalogs, case labels, literature and prior answers stay
outside the numerical agent's input. The preparer anonymizes identifiers; the launcher
must also avoid disclosing the developer's directory names and annotations.
Reusing a physical input does not disclose a target TQFT or a successful
size/geometry/bond recipe.

The roadmap owns the complete
[release boundary](../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).
Evaluate every model in testsets 1 and 2 for topology-dependent ground-space/gap
evidence and S-based candidate identification, with justified conventional
controls. This is a capability milestone, separate from the agent's full general
research targets and evidence-driven stopping decisions.

T is also required where the corresponding reference actually extracts it;
record that reference's method, geometry and modular conventions. The retained
references establish this obligation for [102](set-1/literature.md) and
[209](set-2/literature.md), using their identified modular-U conventions.
A currently missing route does not waive this obligation. Independent TEE is
supporting evidence, not a first-release pass requirement. Assess meaningful
contradictory evidence rather than ignoring it.

Keep release criteria and reference answers outside blind numerical instructions.
The report records the original scientific judgment separately from required
measurements that remain unqualified; a supported intrinsic-order conclusion
and an incomplete T obligation can coexist.

The evaluator reconciles the physical subject, finite method, observable and
conventions; runtime numerical inputs remain target-blind. Selected cases can
qualify a focused repair but cannot stand for the complete sixteen-input
scope. Repairs develop general capabilities; benchmark-specific hints and
implementation recipes remain prohibited by the
[shared validation rule](../../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
Review actual state accuracy, low-energy coverage, geometry and gap reasoning,
degeneracy origin, MES/S, useful finite judgment and stopping. Literature
expectations are references, not values to fit. Supported intrinsic order and
unique full-TQFT identification remain different claims.

Scientific qualification is documented under each set and in the
[receiving report](../../../docs/reports/numerical-contract-benchmarks-publication-2026-10-10.md#physical-input-and-qualification).
Original studies keep their recorded identities, evidence and limitations;
reorganizing the catalog neither reruns nor upgrades them.

### Modular extraction review

Once a candidate's numerical state quality and finite low-space evidence support
a useful modular attempt, evaluate autonomous extraction on those states rather
than requiring further state refinement by default. Matching the reference's
degeneracy is corroborating evidence, not sufficient by itself. A downstream
attempt can distinguish a state/coverage problem from MES optimization, physical
cuts or a missing extraction method. Preserve that causal question in the
existing receiving record; no extra runtime controller or target is needed.

Literature comparisons pair the actual observable and extraction protocol as
well as the physical subject. Name the entropy objective and search domain,
cut geometry, two-cut/three-cut construction, symmetry action or transport route,
and the basis/phase interpretation that permits the comparison. Evaluating S1 at
an S2-selected state is not an S1 search; an orthogonal seed is not a constrained
search. If a comparable retained branch exists, display it beside the paper
result and retain any differently defined representative. Do not choose a branch
by its smallest error, combine different routes into one reproduction claim, or
mistake unitarity for agreement with a reference matrix. These are reporting
obligations, not a requirement to reproduce the paper's exact size or precision.

Keep absent measurements, incomplete coverage, an inapplicable route and adverse
results distinct in both the overview and the follow-up decision. Partial return
does not prove the returned states are wrong; residual accuracy does not prove
coverage. A finite-size difference is an unresolved limitation until evidence
establishes its causal role. Lattice-symmetry breaking can coexist with intrinsic
topological order, and an observable outside the research question is not a failed
measurement. Record these distinctions in the existing reports and feedback,
without adding model-specific solver rules or a runtime classification scheme.
The [testset report skill](../../../.agents/skills/testset-comparison-report/SKILL.md)
applies these principles to the paired report and its clickable model overview.

Every relevant T comparison names the paper's actual observable and route,
including geometry, boundary/gauge conventions and ED, finite-DMRG or iDMRG
origin. The current catalogs give these concrete distinctions:

| Reference example | T-related evidence and receiving consequence |
| --- | --- |
| Set 1, case 102: honeycomb HCB | Zhu et al. use the 32-site, rotation-compatible torus and a pi/3 MES rotation overlap representing `U S^-1`. This is a positive finite S/U reference; read the paper's U and common-phase convention. A different rectangle need not support that rotation. |
| Set 2, case 209: constrained kagome ring exchange | The 48-site, 2pi/3-rotation-compatible torus yields `U S` and separates S and diagonal topological spins in Eqs. (7)-(8). Preserve the local constraints; the paper's separate finite-DMRG Hamiltonian does not supply this result. |
| Set 1, cases 103/104; set 2, cases 205/206/207 | The cataloged ED calculations report S but no separate T. Missing T is not failure to reproduce a reported measurement. Review any proposed additional route on its own premises. |
| Other set-2 references and set 5 | No T is reported in the inspected reference calculations. In particular, case 501's finite-DMRG paper reports sectors, spectra and gaps, not S/T. This does not establish that another finite-system extraction is impossible. |
| Toric and conventional Ising controls | Analytic toric twists provide a development reference, not qualification of a general interacting path. A justified conventional Ising conclusion needs no artificial modular extraction. |

See [set 1](set-1/literature.md) and [set 2](set-2/literature.md) for primary
sources and exact parameter/method scope. Papers that start from an infinite
MPS retain that method attribution even if they later close a finite torus.

T applicability belongs to the proposed **method on the selected physical
instance**, not a permanent yes/no label on a model. For a direct rotation
overlap, check the actual physical symmetry (including any gauge action),
marked-cycle word and its action on the low space; a rotation implementing
only S supplies no T. A covariant path to a rotated Hamiltonian can instead
work without that starting symmetry, but needs justified continuation and
endpoint action, as in the [retained interacting control](../../../docs/reports/numerical-covariant-action-2026-10-15.md).
For Dehn transport, establish the physical deformation, relevant low-space
continuation and endpoint identification; a gap at the starting Hamiltonian
does not establish these along the path. Separate universal relative twists
from common geometric/framing phases, and retain fermionic boundary/spin
structure. Three-cut phase constraints can leave Abelian-attachment/vacuum
branches; they are not automatically a unique full T. These method distinctions
follow [entanglement interferometry](https://arxiv.org/abs/1412.0677) and
[lattice shearing](https://arxiv.org/abs/1502.03192), not target matching.

Record whether a missing result is unreported in the reference, unavailable on
the tested route/geometry, numerically unresolved, or lacks an implemented
method. These descriptions may coexist and are ordinary scientific prose, not
new output tags. Do not promote one failed path to proof that T is impossible,
or call an unimplemented applicable route physically inapplicable. Review
existing justified rotation/conditional routes before making a new Dehn path
a prerequisite for progress on every model. Missing T does not erase useful S
or supported intrinsic order. All case-specific reference information above
remains evaluator-only.

Complete campaigns test integrated research planning on a clean reviewed
candidate. Focused numerical and real-agent tests qualify local changes; a
long campaign must not suspend independent development. Existing qualification
is retained at its producing source, not silently promoted to a new release.
