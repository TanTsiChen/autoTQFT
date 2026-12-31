# Previously reported diagnostics

[Numerical agent benchmarks](README.md) · [Documentation](../../../docs/README.md)

## Previously reported methods and topological evidence

The [literature asset database](literature-assets/README.md) and its
[full catalogue of 22 entries](literature-assets/INDEX.md) retain the current testsets'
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

---

[Numerical agent benchmarks](README.md) · [Next · Prepare physical inputs](physical-inputs.md)
