# Local Hilbert Spaces

**Audience:** authors and consumers of Hamiltonian specifications
**Status:** active
**Purpose:** route canonical local-space IDs to complete basis and operator
definitions

This directory indexes local state spaces and their operator conventions. A
definition here supplies a local vector space, statistics, basis order,
operator algebra, adjoints, charges, and candidate internal symmetries. It
does not choose a lattice, Hamiltonian, boundary condition, numerical method,
benchmark, or phase.

## Definitions

| Class | Canonical local-space ID | Exact local dimension | Statistics | Definition |
|---|---|---:|---|---|
| Spin | `su2_spin_half` | \(2\) | spin | [`spins/su2_spin_half.md`](spins/su2_spin_half.md) |
| Spin | `su2_spin_one` | \(3\) | spin | [`spins/su2_spin_one.md`](spins/su2_spin_one.md) |
| Fermion | `spinless_fermion` | \(2\) | fermion | [`fermions/spinless_fermion.md`](fermions/spinless_fermion.md) |
| Fermion | `two_component_spin_half_fermion` | \(4\) | fermion | [`fermions/two_component_spin_half_fermion.md`](fermions/two_component_spin_half_fermion.md) |
| Fermion | `three_component_spin_one_fermion` | \(8\) | fermion | [`fermions/three_component_spin_one_fermion.md`](fermions/three_component_spin_one_fermion.md) |
| Boson | `spinless_boson` | \(\aleph_0\) | ordinary boson | [`bosons/spinless_boson.md`](bosons/spinless_boson.md) |
| Boson | `two_component_spin_half_boson` | \(\aleph_0\) | ordinary boson | [`bosons/two_component_spin_half_boson.md`](bosons/two_component_spin_half_boson.md) |
| Boson | `three_component_spin_one_boson` | \(\aleph_0\) | ordinary boson | [`bosons/three_component_spin_one_boson.md`](bosons/three_component_spin_one_boson.md) |
| Hard-core boson | `hardcore_boson` | \(2\) | hard-core boson | [`bosons/hardcore_boson.md`](bosons/hardcore_boson.md) |

Here \(\aleph_0\) means a countably infinite-dimensional exact local Hilbert
space. In particular, none of the three ordinary-boson entries has an
occupation cutoff.

## Shared notation and interpretation

- Units use \(\hbar=1\).
- Labels \(x,y\) distinguish abstract local factors. They carry no geometric
  meaning here; a Hamiltonian specification supplies any association with
  sites or orbitals.
- Operators on distinct ordinary tensor factors commute. Fermionic modes
  instead obey the canonical anticommutation relations across all components
  and all factors, as completed by the total mode-order convention in each
  fermion definition.
- A multicomponent basis uses the component order printed in its definition.
  Every finite fermion basis is listed in full. Every ordinary-boson basis is
  the full tensor-product Fock basis and is given an explicit enumeration.
- A listed internal symmetry is a candidate automorphism of the local-space
  data. A Hamiltonian preserves it only if every term and every boundary
  identification is invariant under its stated action.
- Charges name generators or grading operators available in the local space;
  listing a charge does not assert that a later Hamiltonian commutes with it.

## Ordinary bosons and finite representations

An occupation cutoff is not part of any ordinary-boson definition in this
index. A consumer that represents one of those exact spaces by a finite basis
must separately declare all of the following:

1. whether the bound is per component or on total local occupation;
2. the numerical value of the bound;
3. the retained basis and projected operator action; and
4. that the projected creation and annihilation matrices do not satisfy the
   exact canonical commutator at the cutoff boundary.

Use [`bosons/hardcore_boson.md`](bosons/hardcore_boson.md) only when the
two-state hard-core algebra is part of the exact physical definition. It is
not an alias for a truncated ordinary boson.

## Adding a definition

Add one English Markdown definition under the appropriate subject directory
and register it in the table above. The file must make the basis order,
operator normalization, cross-factor algebra, adjoints, charges, and symmetry
actions explicit. Do not introduce an executable registry or depend on another
repository module.
