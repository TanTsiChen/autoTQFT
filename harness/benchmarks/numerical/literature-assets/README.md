# Testset literature asset database

[Browse all models](INDEX.md) or query the database built from
[catalogue.json](catalogue.json). The index starts with a table linking every
model to its section. The reviewed JSON is the editable source; SQLite, the
index and per-model exports are derived views.

The initial inventory covers all five current testsets: 22 parameter entries
in 20 model families. Excluding the ordered and disordered Ising controls
(`case-105`, `case-106`) leaves **20 initial topological-model asset entries in
18 families**. Eighteen have prepared physical-input pairs; projected cases
301 and 302 remain pending. Fourteen assets belong to first-release sets 1/2;
six belong to the deferred sets 3/4/5. Asset inclusion does not change the
[release boundary](../../../../docs/ROADMAP.md#first-release-benchmark-and-publication-boundary).

The seven order groups are literature labels, not seven certified equivalence
classes of TQFTs. They retain bosonic/fermionic distinctions and each model's
chirality scope. Bosonic Moore-Read at filling 1 is recorded as the full
SU(2)_2 order, not ordinary c=1/2 Ising; the four-sector Read-Rezayi entry is
not reduced to pure rank-two Fibonacci. No canonical category/N/F/R identity
is inferred from a phase label, degeneracy or approximate S matrix.

## Records and authority

| Record | What it owns |
| --- | --- |
| `sources` | Authors, title, DOI, exact inspected version, public URL, PDF byte count/SHA-256 and inspection limits. Retained PDFs live outside Git. |
| `orders` | Source-label grouping and interpretation limits. |
| `families`, `models` | Lattice model, selected parameter point, construction mechanism, microscopic/emergent statistics, physical-input hashes, historical identifiers, asset membership, input preparation and release scope. |
| `studies` | One scoped method/geometry/parameter attribution, including bond counts and symmetry units, applicability, paper locators and limitations. |
| `instances` | Physical sites, unit cells, particles, active projected orbitals and lowest-band states, with the source's geometry and explicit count conversions. Unreported counts stay null. |
| `evidence` | The observable, reported result and its source location. `reported` includes adverse evidence; it does not mean a positive phase verdict. |
| `model_absences` | Observables not reported in the inspected references. Absence is not impossibility. |

`initial_assets`, `order_summary` and `literature_evidence` are convenient SQL
views. Complete source/model/study records remain available in `record_json`;
the views do not replace their limits. A row from a joint size-scaling study
describes evidence from the series, not an independently fitted intercept at
each size. `applicability` distinguishes the selected reference from related
parameter scans, doped sectors, single-particle controls and incompletely
specified paper settings. Always retain it when comparing measurements.

The catalogue includes 15 inspected sources. Source inspection is not a claim
to digitize every point of every plot or to inventory every phase in each
paper. It covers the testset's target models, their relevant supporting and
adverse evidence, and identified related-parameter controls. The constrained
ring asset, for example, does not inherit DMRG evidence from the different
XXZ Hamiltonian discussed later in the same paper.

## Build and query

From the repository root, using a Python interpreter with the standard library:

```sh
python3 harness/benchmarks/numerical/literature_assets.py check
python3 harness/benchmarks/numerical/literature_assets.py summary
python3 harness/benchmarks/numerical/literature_assets.py build --output /tmp/testset-literature.sqlite
python3 harness/benchmarks/numerical/literature_assets.py index --output harness/benchmarks/numerical/literature-assets/INDEX.md
python3 harness/benchmarks/numerical/literature_assets.py export --case case-209 --output /tmp/case-209-literature.json
```

`check` verifies exact coverage of the owning set/case manifests, their hashes,
physical-input hashes and relational consistency. Supplying `--captures`
before the subcommand also checks the retained PDF files against their byte
bindings. These checks establish database consistency, not the papers' physics.
Rebuilding replaces a derived SQLite file atomically after integrity checks.

Example SQL:

```sql
-- Which topological models are initial assets?
SELECT case_id, model.label, order_label, input_status, release_scope
FROM initial_assets AS model ORDER BY case_id;

-- What method and size produced a reported modular result?
SELECT case_id, method, size_description, sites, particles,
       observable, summary, applicability, parameters_json, bond_json,
       version, url, locators_json
FROM literature_evidence WHERE observable IN ('S', 'T')
ORDER BY case_id, study_id, observable;

-- Distinguish physical embedding from an active projected Hilbert space.
SELECT DISTINCT case_id, sites, projected_orbitals, particles
FROM literature_evidence
WHERE case_id IN ('case-301', 'case-302')
  AND observable = 'low_energy_manifold';

SELECT * FROM order_summary;
SELECT * FROM model_absences WHERE case_id = 'case-501';
```

## Use as initial research assets

An asset preserves a useful construction, its physical definition and its
literature evidence. It can seed a literature-informed proposer, serve as a
known construction for comparison, or help an evaluator identify a capability
gap. `export` produces a self-contained ordinary reference document with the
model's source records and scoped studies; Ising controls cannot be exported
as topological assets. Prepared `model.json` and `physical_conditions.json`
remain the existing physical contracts, bound by SHA-256. Pending entries have
no fabricated Hamiltonian.

This database is not an admission service or an autonomous phase verdict.
An existing proposal still enters through the ordinary proposal/check/numerical
handoff. Blind numerical tasks receive their physical contracts, not these
labels, expected results or successful parameter recipes. Literature-informed
research may explicitly receive an export. No running campaign is silently
changed, and existing project numerical results retain their original evidence
and source bindings.

Keep these distinctions when consuming the data:

- Projected honeycomb case 302 has finite Laughlin-like signatures but an
  adverse thermodynamic-gap caveat in its own reference.
- Case 205's prepared parent Hamiltonian is defined; the detailed signed map
  to the later MES paper remains under [#442](https://github.com/TanTsiChen/autoTQFT/issues/442).
- Case 204 retains the printed-gap comparison caveat. [#443](https://github.com/TanTsiChen/autoTQFT/issues/443)
  is closed as not planned; matching the paper's last digits is not an active
  defect or release requirement.
- ES/PES and counting are retained as published context. They do not enter
  first-release standard measurements or acceptance.
- The 48-site modular result for case 401 is derived from iDMRG. A finite
  output torus does not change the method that generated its states.

## Research records and model provenance

This reviewed catalogue supplies the initial literature assets to the
[general lattice research database](../../../../docs/design/lattice-research-database.md).
That design owns the distinction between provenance, model relationships,
novelty and scoped scientific judgments. Literature, unknown-identity proposals,
failed construction research and subsequent evidence share its generic records.
The receiving adapter imports this catalogue without imposing its testset keys
or literature-label requirements on other research products. The seed catalogue
and original scientific evidence retain their own authority.

## Maintenance

Edit the JSON with the exact source version and measurement locator in hand.
Inspect adverse conclusions as well as supporting evidence. Separate records
when parameters, dimensions, symmetry units or numerical methods differ.
Keep missing values explicit; do not borrow a bond dimension or length from
an adjacent figure. The source catalogue commit identifies the physical-input
snapshot and is not a claim that these newly created database files existed
in that commit. It must contain every bound input and manifest at its declared
path with matching bytes. After relocating inputs, commit the move before
pinning the catalogue to a revision containing it; checking the working tree
alone does not establish that the declared snapshot is usable.

When a current manifest or physical input changes, review its correspondence
before updating hashes; the check intentionally refuses drift. Historical
identifiers require their producing catalogue context. Regenerate SQLite and
the index, inspect representative queries, and run:

```sh
python3 -m unittest discover -s harness/benchmarks/numerical -p literature_assets_test.py -v
python3 scripts/source_lifecycle_inventory.py --check
```

The tests exercise retained records, exclusion of controls, adverse bindings,
projected dimensions and method/parameter distinctions. They also extract the
declared Git snapshot and reopen the catalogue and exported physical inputs;
the referenced commit must therefore be available in the checkout's history.
They do not rerun ED, DMRG, MES optimization or full-chain research.
