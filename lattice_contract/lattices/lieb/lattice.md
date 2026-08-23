# Lieb Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact three-site edge-centered-square coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `lieb` |
| Accepted aliases | Lieb net, edge-centered square lattice |
| Spatial dimension | 2 |
| Primitive-cell basis size | 3 |
| Basis labels in canonical order | `A`, `B`, `C` |

The square-cell edge length is one; the nearest-neighbor distance is one half.

## Primitive vectors

\[
\mathbf a_1=(1,0),\qquad
\mathbf a_2=(0,1),
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=\left(\frac12,0\right),\qquad
\boldsymbol\tau_C=\left(0,\frac12\right).
\]

## Cell-to-position map

The canonical position is

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha,
\qquad \alpha\in\{A,B,C\}.
\]

`A` is a square-grid vertex, `B` is the center of its right horizontal edge,
and `C` is the center of its upper vertical edge.

## Canonical site ordering

```text
basis_index(A) = 0
basis_index(B) = 1
basis_index(C) = 2
site(i,j,alpha) = 3*(i + Lx*j) + basis_index(alpha)
```

Another ordering must preserve an explicit bijection.

## Neighbor and support classes

### Unary site classes

For every anchor cell,

```text
SITE_A(i,j) = [A(i,j)]
SITE_B(i,j) = [B(i,j)]
SITE_C(i,j) = [C(i,j)]
```

and `SITE` is their disjoint union. Each basis-specific class contains
`Ncell` unary supports on the torus, while `SITE` contains `3*Ncell`. Every
singleton is generated once; direction, reversal, and endpoint order do not
apply.

### `NN_AB`

This directed A-to-B class contains

| Source | Destination | `(di,dj)` | Direction from `A` |
|---|---|---:|---|
| `A` | `B` | `(0,0)` | right |
| `A` | `B` | `(-1,0)` | left |

Its reverse arrows are absent. Forgetting arrow direction gives every
horizontal nearest-neighbor edge exactly once and `2*Ncell` supports on a
collision-free torus.

### `NN_AC`

This directed A-to-C class contains

| Source | Destination | `(di,dj)` | Direction from `A` |
|---|---|---:|---|
| `A` | `C` | `(0,0)` | up |
| `A` | `C` | `(0,-1)` | down |

Its reverse arrows are absent. Forgetting arrow direction gives every vertical
nearest-neighbor edge exactly once and `2*Ncell` supports on a collision-free
torus.

`NN` is the undirected union of the rows in `NN_AB` and `NN_AC`, without
adding reverse rows. It contains exactly `4*Ncell` supports. Every `A` site is
incident on four; every `B` or `C` site is incident on two.

### `SQUARE_PLAQUETTE_CCW`

The edge-resolved counterclockwise boundary of cell `(i,j)` is

```text
[
  A(i,j),
  B(i,j),
  A(i+1,j),
  C(i+1,j),
  A(i+1,j+1),
  B(i,j+1),
  A(i,j+1),
  C(i,j)
]
```

There is one such support per cell on the torus. Cyclic shifts and the reverse
tuple do not add supports.

## Finite system

Use

\[
0\le i<L_x,\qquad 0\le j<L_y.
\]

- Open patches retain only complete supports.
- The standard torus reduces `(i,j)` modulo `(Lx,Ly)` and keeps the basis
  label unchanged.
- Require `Lx >= 2` and `Ly >= 2` for the two NN rows in each direction and
  every plaquette vertex to remain distinct with the stated exact-once counts.
  Smaller quotients need a separate support convention.

Point-group restrictions are in [symmetries.md](symmetries.md).

## Convention notes

- `a1` points right and `a2` points up.
- `B` always denotes a horizontal-edge center and `C` a vertical-edge center.
- Cartesian counterclockwise order fixes the plaquette orientation.
- A 90-degree rotation exchanges `B` and `C`; it does not leave the basis
  labels individually fixed.
