# Numerical research benchmarks

These are ordinary `lattice-model@v2` Hamiltonians and separate explicit
`physical_conditions` documents. `cases.json` lists the active cases; it is
data, not a launcher, method selector or scientific acceptance program.
The six initial inputs retain the exact physical bytes used in the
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
of physical conditions after a size change for every listed case. It is a
transport regression test, not a substitute for autonomous E2E qualification.

## Evaluator information

This section, case labels, literature and prior answers stay outside the
numerical agent's input. The preparer anonymizes identifiers; the launcher
must also avoid disclosing the developer's directory names and annotations.
Reusing a physical input does not disclose a target TQFT or a successful
size/geometry/bond recipe.

| Case | Developer identity | Physical scope |
| --- | --- | --- |
| case-001 | Toric code | Unrestricted |
| case-002 | Honeycomb hard-core boson | Particle number = unit-cell count / 2 |
| case-003 | Checkerboard hard-core boson | Particle number = unit-cell count / 4 |
| case-004 | Honeycomb spinless fermion | Particle number = unit-cell count / 3 |
| case-005 | Ordered gapped square Ising | Unrestricted |
| case-006 | Disordered gapped square Ising | Unrestricted |

The [roadmap](../../../docs/ROADMAP.md) owns the scientific release scope.
Review actual state accuracy, low-energy coverage, geometry and gap reasoning,
degeneracy origin, applicable TEE/MES/S/T, useful finite judgment and stopping.
Literature expectations are references, not values to fit. Opposing controls
need sufficient conventional-physics evidence, not compulsory expensive
topological measurements. A missing T or unclassified TQFT is not by itself
evidence against intrinsic order.

The seventh candidate, a finite kagome exchange/chirality model, is selected
and undergoing [qualification](../../../docs/reports/numerical-contract-benchmarks-publication-2026-10-10.md#ongoing-seventh-candidate).
It is not yet admitted to this set. It must expose a
consequential limitation of practical ED for the needed topological assessment
or classification, with a useful finite-DMRG alternative. An artificially
reduced allocation, a forced DMRG call or a literature label cannot qualify
it. Add its Hamiltonian and explicit conditions to this same directory and
`cases.json` only after fresh autonomous E2E and independent scientific
receiving pass. That receiving report records the actual scope and limitations;
it does not create a new runtime gate or a model-specific instruction.

Complete campaigns test integrated research planning on a clean reviewed
candidate. Focused numerical and real-agent tests qualify local changes; a
long campaign must not suspend independent development. Existing qualification
is retained at its producing source, not silently promoted to a new release.
