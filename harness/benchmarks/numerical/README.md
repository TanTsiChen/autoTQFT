# Numerical agent benchmarks

These studies evaluate how the numerical agent investigates a Hamiltonian
without access to the proposed topological order. The [Testset 1 example](../../../examples/testset-1/README.md)
uses six of the same inputs for direct calculations on small tori.
For results from autonomous studies, see the [numerical research reports](../../../docs/reports/README.md#numerical-methods-and-benchmarks).

[**All models by current case number**](../../../docs/numerics/benchmarks.md#model-catalogue) · [Previously reported calculations by testset](../../../docs/numerics/benchmarks.md#previously-reported-calculations) · [Agent results](../../../docs/numerics/benchmarks.md#agent-results)

| Numerical agent benchmarks | Topics |
| --- | --- |
| **[Model identifiers](#current-and-historical-identifiers)** | Current and historical case identifiers |
| <a id="published-methods-and-topological-evidence"></a>**[Previously reported diagnostics](reference-results.md)** | Methods and evidence reported in the literature |
| <a id="physical-inputs"></a>**[Prepare physical inputs](physical-inputs.md)** | Hamiltonians and physical constraints for numerical calculations |
| <a id="evaluator-information"></a><a id="modular-extraction-review"></a>**[Assess a study](evaluation.md)** | Evaluator information and modular data |

Start with the [catalog](sets.json) to select a problem. For each prepared
case, read the Hamiltonian and its physical conditions together. Follow
the [input preparation example](physical-inputs.md#physical-inputs) to pass the physical
problem to a numerical researcher. Keep [literature and evaluation material](evaluation.md#evaluator-information)
in the evaluator's workspace.

The table counts catalog entries and prepared inputs across five testsets.
An entry can contain more than one parameter choice or model variant.
To report performance, use the cases and results of the particular
campaign, with later single-model investigations identified separately.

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

<details>
<summary><strong>Look up earlier model identifiers</strong></summary>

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

</details>
