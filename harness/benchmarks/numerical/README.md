# Numerical research benchmarks

The benchmark catalog has four testsets, listed in [sets.json](sets.json):

| Testset | Catalog | Manifest | Entries | Prepared | Pending | Scope |
| --- | --- | --- | ---: | ---: | ---: | --- |
| set-1 | [Original controls](set-1/README.md) | [cases.json](set-1/cases.json) | 6 | 6 | 0 | Four topological candidates and two gapped Ising controls; retained finite ED and matched ED/DMRG studies have been received. |
| set-2 | [Finite-system literature models](set-2/README.md) | [cases.json](set-2/cases.json) | 11 | 11 | 0 | Additional real-space models with finite-system reference evidence, including case-014's received local constraints. Fresh campaign qualification remains incomplete. |
| set-3 | [Flat-band-projected models](set-3/README.md) | [cases.json](set-3/cases.json) | 2 | 0 | 2 | Kagome and honeycomb fermions at filling 1/3, with the interaction projected into the lowest flattened band. |
| set-4 | [iDMRG-dependent reference extraction](set-4/README.md) | [cases.json](set-4/cases.json) | 1 | 1 | 0 | Kagome exchange/chirality, previously set-2/case-004; the cited S/T extraction starts from iDMRG. |

Each set owns its catalog and manifest. Prepared inputs consist of
`model.json` and `physical_conditions.json`; pending entries have no placeholder
Hamiltonian files. The directory layout is:

```text
numerical/
  README.md
  sets.json
  set-1/  README.md, cases.json, case-NNN/{model,physical_conditions}.json
  set-2/  README.md, cases.json, case-NNN/{model,physical_conditions}.json
  set-3/  README.md, cases.json
  set-4/  README.md, cases.json, case-NNN/{model,physical_conditions}.json
```

The 20 catalog entries represent 20 distinct candidates, with 18 prepared
physical-input pairs. Models already in set 1 are not also listed in set 2.
The former duplicate entries have the following canonical locations:

| Former entry | Canonical entry | Model |
| --- | --- | --- |
| set-2/case-001 | set-1/case-002 | Honeycomb hard-core boson, filling 1/2 |
| set-2/case-007 | set-1/case-004 | Honeycomb spinless fermion, filling 1/3 |
| set-2/case-012 | set-1/case-003 | Checkerboard hard-core boson, filling 1/4 |

Existing studies retain their original case identifiers, inputs and results;
the mapping above identifies their current catalog membership. Removing a
duplicate catalog entry does not cancel a running study or discard its evidence.
Other case numbers remain stable: 008/009 moved to set 3 and 004 moved from
set 2 to set 4; the unidentified honeycomb Z2 entry 013 is excluded.
Numbering gaps do not denote missing files.

## Published methods and topological evidence

Each set records the corresponding papers' methods, geometries, sizes, bond
dimensions and extracted observables: [set 1](set-1/literature.md),
[set 2](set-2/literature.md), [set 3](set-3/literature.md), and
[set 4](set-4/literature.md). These are evaluator references, not prescribed
simulation parameters or claims about this project's results.

Set 4 separates cases whose cited benchmark topological extraction relies on
iDMRG, without a verified finite-ED/finite-DMRG extraction of that result.
Constructing a finite torus from an infinite MPS still belongs to that route.
A paper that also uses iDMRG does not erase its independently demonstrated
finite-system results; mixed-method entries identify each observable's route.
This classification does not add iDMRG to the current numerical tools or imply
that finite methods could never work. Newly verified reference paths can change
the classification. Unknown methods are marked unverified, not guessed.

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
acceptance programs. Case IDs are local to their testset; identify an evaluator
record by both set and case. Paths are relative to their containing manifest.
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

The [roadmap](../../../docs/ROADMAP.md) owns the scientific release scope.
Full E2E acceptance covers every model in testsets 1 and 2 under the
[release boundary](../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).
Numerical correctness requires the applicable literature ED/finite-size-DMRG
topological data at accuracy sufficient for identification, not identical
paper precision. The evaluator reconciles the physical subject, finite method,
observable and conventions; runtime numerical inputs remain target-blind.
Selected cases can qualify a focused repair but cannot stand for that complete
scope. Repairs develop general capabilities; benchmark-specific hints and
implementation recipes remain prohibited by the
[shared validation rule](../../../PROJECT_CONTINUITY.md#periodic-scientific-focus-review).
Review actual state accuracy, low-energy coverage, geometry and gap reasoning,
degeneracy origin, applicable TEE/MES/S/T, useful finite judgment and stopping.
Literature expectations are references, not values to fit. Opposing controls
need sufficient conventional-physics evidence, not compulsory expensive
topological measurements. A missing T or unclassified TQFT is not by itself
evidence against intrinsic order.

Scientific qualification is documented under each set and in the
[receiving report](../../../docs/reports/numerical-contract-benchmarks-publication-2026-10-10.md#physical-input-and-qualification).
Original studies keep their recorded identities, evidence and limitations;
reorganizing the catalog neither reruns nor upgrades them.

Complete campaigns test integrated research planning on a clean reviewed
candidate. Focused numerical and real-agent tests qualify local changes; a
long campaign must not suspend independent development. Existing qualification
is retained at its producing source, not silently promoted to a new release.
