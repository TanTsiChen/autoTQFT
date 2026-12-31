# Prepare physical inputs

[Numerical agent benchmarks](README.md) · [Documentation](../../../docs/README.md)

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

---

[Numerical agent benchmarks](README.md) · [Next · Assess a study](evaluation.md)
