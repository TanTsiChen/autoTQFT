# Exact category coordinates for the bosonic and fermionic sectors

This calculation starts from the previously certified rank-six unitary fusion
category and its spherical tube algebra. It makes the rank-26 bosonic category
and its rank-16 super-modular subcategory available for explicit multi-anyon
calculations. Object labels remain the centre IDs of the original certificate.
The vacuum is ID 7 and the distinguished fermion is ID 30.

## Status and scope

All 26 simple-object half-braidings have been recovered exactly. Their unit and
coherence conditions pass for every parent simple object: 3,616 coherence blocks
and 1,369,152 scalar coordinates. All 676 ordered tensor products and 5,336
nonzero fusion spaces are now supplied with complete bases: 8,784 basis vectors,
containing 672,569 nonzero exact coordinates. The compressed basis files occupy
40,597,676 bytes. Of the ordered pairs, 603 were constructed independently and
73 were obtained by braiding transport.
All 5,336 R blocks have been exported and checked exactly. Balancing holds in
every fusion space, and the double-braiding traces reproduce all 676 entries of
the previously certified bosonic S matrix, with the orientation convention
specified below. The first end-to-end F/R check also reproduces previously
obtained braid invariants. The final coordinate checks and all three
corruption controls have passed.

The representation is deliberately compact. The rank-26 category has 207,704
nonempty F blocks, up to dimension 308, containing 191,574,272 dense scalar
slots. Instead of storing this entire table, the package stores the simple
objects and all fusion inclusions and generates any requested F block exactly.
Its 5,336 R blocks contain 20,912 scalar slots, stored in full in 483,892
compressed bytes.
For the rank-16 sector the corresponding counts are 53,432 F blocks,
23,983,632 dense F slots, and 1,952 R blocks with 5,480 scalar slots.

## Exact inputs and field

The input certificate is [rprime4-topological](certificates/rprime4-topological/certificate.md).
No proposed external modular table is an input to the coordinate construction.
The parent data and centre decomposition are bound by the certificate manifest.
The new half-braiding data are in
[rank26-centre-all26-20261108.json](source-data/rank26-centre-all26-20261108.json).
The complete fusion-basis file inventory and hashes are in the
[bundle manifest](source-data/rank26-category-data-20261108/fusion-bases-manifest.json).
The complete braiding inventory is in the
[R-symbols manifest](source-data/rank26-category-data-20261108/R-symbols-manifest.json).
Separate [bosonic](source-data/rank26-category-data-20261108/bosonic-fusion-data.json)
and [fermionic](source-data/rank26-category-data-20261108/fermionic-fusion-data.json)
views include the full fusion rules, object IDs, duals and twists. Their maximum
fusion multiplicities are nine and eight, respectively.

All arithmetic takes place in

$$K=\mathbb Q(w),\qquad w^8-w^4+1=0,\qquad
L=K[v]/(v^2-\Delta).$$

The exact value of $\Delta$ is stored with the half-braidings. A scalar is encoded
as a pair $[a,b]$ representing $a+bv$, with eight rational coordinates for each
coefficient in powers of $w$. The embedding can be fixed by
$w=\exp(\pi i/12)$ and the principal complex square root for $v$.
Changing the sign of $v$ exchanges centre IDs 26 and 27, and IDs 47 and 48.

## Construction and acceptance conditions

Every required simple centre object has a parent summand of multiplicity one.
For its primitive central idempotent $e_A$, choosing such a boundary $z$ gives a
minimal idempotent $p=e_Ap_z$. The left ideal $\operatorname{Tube}(\mathcal C)p$
and its dual pairing give matrix units. Their diagonal sum is checked against
the certified $e_A$. The resulting half-braidings are then checked directly
against every parent associator, including all multiplicity indices.
The relation between tube matrix units and half-braidings follows the usual
centre construction; see [Grossman–Izumi, §2.2](https://ems.press/content/serial-article-files/36923).

For a pair $A,B$, centre morphisms $t^{AB}_{C,\mu}:C\to A\otimes B$ are
constructed by exact linear elimination or spherical averaging. Each candidate
map must commute with the half-braiding of the parent generator $X$. The code
checks that $X$ tensor-generates all six parent objects. Since the supplied
half-braidings are coherent, this intertwining condition extends to every
parent object. In every parent simple-object block, the combined inclusion
matrix must be square and exactly invertible. These checks establish both the
multiplicities and the completeness of the tensor decomposition.

For some reversed ordered pairs, a verified source basis is transported by the
explicit centre braiding: $t^{BA}_{C,\mu}=c_{A,B}t^{AB}_{C,\mu}$. The witness
binds the source pair by hash and records this construction. Replay checks
every transported coordinate against that formula and checks the complete
decomposition. Braiding naturality preserves the intertwining condition.
The transport procedure was additionally checked directly on a multiplicity-nine
example, against all 115,298 intertwining-equation rows.

Let $p^{AB}_{C,\mu}$ denote the corresponding projections from the inverse
decomposition matrices. The two bases for a triple fusion are

$$L_{e\mu\nu}=(t^{AB}_{e,\mu}\otimes\mathrm{id}_C)t^{eC}_{D,\nu},
\qquad
R_{f\kappa\lambda}=(\mathrm{id}_A\otimes t^{BC}_{f,\kappa})t^{Af}_{D,\lambda}.$$

With the parent associator written as a map from the right tree to the left
tree, the F coordinates are obtained from $L^{-1}\alpha R$. The R coordinates
are obtained from $p^{BA}_{C,\nu}c_{A,B}t^{AB}_{C,\mu}$. The program checks the
scalar extracted in every parent summand, rather than choosing one component
without checking the others. Computing symbols from explicit central objects
and fusion bases is also described in
[Mäurer–Thiel, §2.6](https://arxiv.org/html/2406.13438v3#S2.SS6).

Global pentagon and hexagon coherence follows by transporting the parent
associator and centre braiding through these complete decompositions.
This is a construction-based certificate. It must be distinguished from
enumerating all derived pentagon and hexagon equations. Selected explicit
equations and deliberate corruptions are used to test the coordinate exporter.

The [coordinate-check receipt](source-data/rank26-category-data-20261108/coordinate-checks.json)
records the final tests:

- Complete coverage of 676 ordered fusion pairs and 5,336 nonzero fusion spaces.
- All 26 twists recovered from the half-braidings, 52 strict-unit inclusions,
  fusion closure of the 16-object sector, and the fermion's self-exchange and
  monodromy with every bosonic-sector object.
- Explicit F blocks of dimensions 4, 8, 7 and 18, with both hexagons checked for
  each block; an explicit four-anyon pentagon and a multiplicity-nine R block.
- Recovery of the previously certified braid invariants.
- Rejection of a changed half-braiding entry, a changed fusion inclusion and a
  changed F entry. These corruption controls are separate from the successful
  checks on the unmodified data.

The full R export additionally verifies balancing in all 5,336 fusion spaces
and all 676 oriented S comparisons. All 73 transported basis witnesses are
replayed coordinate by coordinate. No floating-point tolerance is used in
these acceptance checks.

## Fermionic sector and conventions

The rank-16 category is the full subcategory centralizing the distinguished
fermion. Its fusion inclusions, F symbols and R symbols are restrictions of
those for the rank-26 category, with the same basis choices. All 16 types are
retained, including the vacuum and the local fermion. The specified rank-26
minimal modular extension is retained with the data.

These are exact inclusion bases, not an asserted orthonormal gauge. Ordinary
Euclidean matrix unitarity and squared entry magnitudes are therefore not the
appropriate tests or probabilities without the relevant positive inner
products. Categorical unitarity is inherited from the certified unitary parent
and its centre. A separate table of positive fusion-space Gram matrices is not
included; the package does not claim to provide an orthonormal gauge.

The parent certificate uses an oriented-torus convention for $S$. With the
braiding convention used here, the normalized trace of positive double
braiding of $a,b$ is $S_{a^*,b}$. This dual-label convention is kept explicit
when comparing R-derived data with the existing modular certificate.

Exported fusion-channel indices are zero-based. Object labels are the original
centre IDs, including the nonconsecutive labels of the selected subcategories.

## Programs

- [rank26_centre_coordinates.py](analysis/rank26_centre_coordinates.py): exact tube matrix units and half-braidings.
- [rank26_fusion_coordinates.py](analysis/rank26_fusion_coordinates.py): fusion spaces and complete decomposition checks.
- [rank26_average_fusion.py](analysis/rank26_average_fusion.py): spherical averaging with the same exact acceptance checks.
- [rank26_fr_coordinates.py](analysis/rank26_fr_coordinates.py): arbitrary F/R blocks and explicit coherence checks.
- [export_rank26_category_data.py](analysis/export_rank26_category_data.py): bosonic and fermionic data views.
- [check_rank26_category_package.py](analysis/check_rank26_category_package.py): sector checks and corruption controls.

For example, from this directory, with the parent certificate's `python-flint`
dependency available:

```sh
python analysis/export_rank26_category_data.py --sector bosonic --F 5 5 5 6 --output F5556.json
python analysis/export_rank26_category_data.py --sector fermionic --R 30 30 7 --output R_hh_vacuum.json
```

The exported examples are retained as
[F5556](source-data/rank26-category-data-20261108/examples/F_5_5_5_6.json) and
[the fermion self-exchange](source-data/rank26-category-data-20261108/examples/R_h_h_vacuum.json).
The [package inventory](source-data/rank26-category-data-20261108/coordinate-package-manifest.json)
binds the data, programs and parent certificate files by SHA-256. Paths are
relative to the manuscript directory, so the existing parent certificate must
be retained alongside this package.

All large calculations run on remote compute nodes. Execution metadata retained
in the [execution record](source-data/rank26-category-data-20261108/execution.json)
distinguishes declared resource limits from sampled CPU
and memory use. The initial 16-process fusion-basis batch reached a sampled
process-tree RSS sum of 21,305,298,944 bytes before it was stopped with its
checkpoints retained. The final eight-process completion and R export reached
2,647,027,712 and 3,312,160,768 bytes, respectively. RSS sums can count shared
pages repeatedly and are not exact simultaneous physical-memory peaks.
These measurements do not establish a sub-10-GB bound for the full calculation
or for exporting the largest F blocks.
