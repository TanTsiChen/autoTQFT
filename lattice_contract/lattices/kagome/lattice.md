# Kagome Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact three-site kagome coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `kagome` |
| Accepted aliases | kagome net, corner-sharing-triangle lattice in this convention |
| Spatial dimension | 2 |
| Primitive-cell basis size | 3 |
| Basis labels in canonical order | `A`, `B`, `C` |

The length unit is the nearest-neighbor distance.

## Primitive vectors

\[
\mathbf a_1=(2,0),\qquad
\mathbf a_2=(1,\sqrt3),
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=(1,0),\qquad
\boldsymbol\tau_C=\left(\frac12,\frac{\sqrt3}{2}\right).
\]

## Cell-to-position map

Every site has

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha,
\qquad \alpha\in\{A,B,C\}.
\]

## Canonical site ordering

```text
basis_index(A) = 0
basis_index(B) = 1
basis_index(C) = 2
site(i,j,alpha) = 3*(i + Lx*j) + basis_index(alpha)
```

Other orderings require an explicit bijection.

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

### `NN`

`NN` is undirected and exact once. For each anchor cell, include the six
unordered rows below and do not generate their reverses.

| Source | Destination | `(di,dj)` |
|---|---|---:|
| `A` | `B` | `(0,0)` |
| `A` | `C` | `(0,0)` |
| `B` | `C` | `(0,0)` |
| `A` | `B` | `(-1,0)` |
| `A` | `C` | `(0,-1)` |
| `B` | `C` | `(1,-1)` |

Every row has Euclidean length one. A collision-free torus has exactly
`6*Ncell` NN supports; every site is incident on four of them.

### Triangle supports

The counterclockwise up-pointing support is

```text
UP_TRIANGLE_CCW(i,j) = [A(i,j), B(i,j), C(i,j)]
```

and the counterclockwise down-pointing support is

```text
DOWN_TRIANGLE_CCW(i,j) = [A(i,j), B(i-1,j), C(i,j-1)]
```

There is exactly one support of each orientation per cell. Cyclic rotations or
reversals do not add supports.

### `HEXAGON_CCW`

For every anchor cell,

```text
[
  C(i,j),
  B(i,j),
  A(i+1,j),
  C(i+1,j),
  B(i,j+1),
  A(i,j+1)
]
```

is counterclockwise around

\[
\mathbf h(i,j)=i\mathbf a_1+j\mathbf a_2
+\left(\frac32,\frac{\sqrt3}{2}\right).
\]

There is exactly one such hexagon per cell. Each NN edge belongs to one named
triangle and one named hexagon.

## Finite system

Use the cell domain

\[
0\le i<L_x,\qquad 0\le j<L_y.
\]

- On an open patch, keep a relation only when every displayed site is present.
- On the standard torus, reduce cells modulo `(Lx,Ly)` without changing basis
  labels.
- Require `Lx >= 2` and `Ly >= 2` for every listed NN, triangle, and hexagon
  support to retain distinct vertices and the stated per-cell counting. A
  smaller quotient is outside these support-class conventions.

Point-group restrictions appear in [symmetries.md](symmetries.md).

## Convention notes

- `a1` points along positive x and `a2` is 60 degrees counterclockwise from
  it, so `(a1,a2)` is positively oriented.
- `A`, `B`, and `C` are respectively the left, right, and upper vertices of
  `UP_TRIANGLE_CCW(0,0)`.
- Support orientation is Cartesian counterclockwise. Reflections reverse it.
- Rotated drawings are equivalent only after applying the explicit basis and
  cell maps in the symmetry file.
