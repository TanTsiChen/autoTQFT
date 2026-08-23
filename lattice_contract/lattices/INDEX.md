# Lattice Definitions

**Audience:** authors and reviewers selecting a canonical lattice geometry
**Status:** active
**Purpose:** route stable lattice IDs to complete normative coordinate and symmetry definitions

This directory is a geometry-only reference library. A lattice name is not a
definition: a consumer must cite the selected `lattice.md`, the named support
class it uses, the finite quotient, and any candidate symmetry map it invokes.
No entry in this index asserts that a Hamiltonian preserves a listed symmetry.

## Canonical labels and relation rows

Every site has the label

\[
s=(i,j,\alpha),\qquad i,j\in\mathbb Z,
\]

and position

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha.
\]

In a relation table, a row with source `alpha`, destination `beta`, and
displacement `(di,dj)` means

\[
(i,j,\alpha)\longrightarrow(i+\mathrm{di},j+\mathrm{dj},\beta)
\]

for every allowed anchor cell `(i,j)`.

- A **directed** class contains exactly the displayed arrows. Its reverse is
  absent unless a definition explicitly includes or names it.
- An **undirected** class treats the displayed endpoints as an unordered pair.
  Each table row is a canonical representative, and its reverse must not be
  generated again.
- A **unary** class contains displayed singleton sites exactly once. Direction,
  reversal, and endpoint order do not apply.
- A cyclic support is the displayed ordered tuple. Cyclic rotations and the
  reversed tuple are not additional supports.

On an open patch, retain a support only when all its sites are present. On the
standard torus, reduce cell coordinates modulo `(Lx,Ly)`. The lower bounds in
each lattice file are part of the named catalog convention: below them, quotient
collisions can identify rows, arrows, or vertices, so a consumer must supply a
new explicit support definition rather than silently deduplicate this one.

## Catalog

| Canonical ID | Basis sites | Geometry | Definition | Candidate symmetries |
|---|---:|---|---|---|
| `square` | 1 | square Bravais lattice | [lattice](square/lattice.md) | [symmetries](square/symmetries.md) |
| `honeycomb` | 2 | two-site honeycomb net | [lattice](honeycomb/lattice.md) | [symmetries](honeycomb/symmetries.md) |
| `checkerboard` | 2 | crossed-square checkerboard net | [lattice](checkerboard/lattice.md) | [symmetries](checkerboard/symmetries.md) |
| `kagome` | 3 | corner-sharing-triangle kagome net | [lattice](kagome/lattice.md) | [symmetries](kagome/symmetries.md) |
| `triangular` | 1 | triangular Bravais lattice | [lattice](triangular/lattice.md) | [symmetries](triangular/symmetries.md) |
| `lieb` | 3 | edge-centered square (Lieb) net | [lattice](lieb/lattice.md) | [symmetries](lieb/symmetries.md) |

## Adding a lattice

Add one independent directory and register both files above. Its `lattice.md`
must define identity, exact primitive vectors, every basis position, the
cell-to-position map, basis order, every named relation with orientation and
exact-once counting, the finite domain, quotient-collision bounds, and all
convention-sensitive choices. Its `symmetries.md` must define each candidate's
site action, affine real-space action and origin, order, finite-size condition,
and boundary applicability. Keep every entry confined to exact geometry.
