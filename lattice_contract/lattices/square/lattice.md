# Square Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact square Bravais-lattice coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `square` |
| Accepted aliases | square Bravais lattice, simple square lattice |
| Spatial dimension | 2 |
| Primitive-cell basis size | 1 |
| Basis labels in canonical order | `A` |

The length unit is the nearest-neighbor spacing.

## Primitive vectors

\[
\mathbf a_1=(1,0),\qquad
\mathbf a_2=(0,1).
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0).
\]

## Cell-to-position map

The canonical site and position maps are

\[
s=(i,j,A),\qquad
\mathbf r(i,j,A)=i\mathbf a_1+j\mathbf a_2=(i,j).
\]

## Canonical site ordering

For the finite cell domain below, the reference zero-based ordering is

```text
basis_index(A) = 0
site(i,j,A) = i + Lx*j
```

Another ordering is valid only with an explicit bijection to these labels.

## Neighbor and support classes

### `SITE`

For every anchor cell, `SITE` contains the unary support

```text
[A(i,j)]
```

exactly once. Direction, reversal, and endpoint order do not apply to a unary
support. A torus contains exactly `Ncell` `SITE` supports. `SITE_A` is an exact
alias because `A` is the only basis label.

### Derived edge objects

The square cellulation has two anchor-keyed one-cell classes. For every
integer cell `(i,j)`, define

```text
HORIZONTAL_EDGE(i,j): A(i,j) -> A(i+1,j)
VERTICAL_EDGE(i,j):   A(i,j) -> A(i,j+1)
```

The displayed positive direction names each edge object; it does not add a
second object with the reverse direction. The endpoint sets and midpoints are

\[
\begin{aligned}
\partial\operatorname{HORIZONTAL\_EDGE}(i,j)
  &=\{A(i,j),A(i+1,j)\},
&\mathbf m_H(i,j)&=\left(i+\frac12,j\right),\\
\partial\operatorname{VERTICAL\_EDGE}(i,j)
  &=\{A(i,j),A(i,j+1)\},
&\mathbf m_V(i,j)&=\left(i,j+\frac12\right).
\end{aligned}
\]

`EDGE` is the disjoint union of `HORIZONTAL_EDGE` and `VERTICAL_EDGE`. On the
standard torus it contains exactly `2*Ncell` edge objects. The anchor and edge
class are part of an object's identity: at circumference two, two distinct
edge objects can have the same unordered endpoint set and must not be
deduplicated.

### `STAR_INCIDENT_EDGES`

For every vertex `A(i,j)`, define the four-edge support

```text
[
  HORIZONTAL_EDGE(i,j),
  HORIZONTAL_EDGE(i-1,j),
  VERTICAL_EDGE(i,j),
  VERTICAL_EDGE(i,j-1)
]
```

The list order is the canonical factor order, not a cyclic orientation. There
is one anchored star support per vertex. On a torus with `Lx,Ly >= 2`, all
four entries are distinct edge objects.

### `PLAQUETTE_BOUNDARY_EDGES_CCW`

The edge-resolved counterclockwise boundary of the elementary plaquette
anchored at `(i,j)` is

```text
[
  HORIZONTAL_EDGE(i,j),
  VERTICAL_EDGE(i+1,j),
  HORIZONTAL_EDGE(i,j+1),
  VERTICAL_EDGE(i,j)
]
```

The traversal orientations relative to the positive edge-label orientations
are respectively `(+1,+1,-1,-1)`. There is one such support per cell. Cyclic
shifts and reversal do not add supports. On a torus with `Lx,Ly >= 2`, the
four boundary entries are distinct edge objects.

### `NN`

`NN` is an **undirected, exact-once** relation. For every anchor `(i,j,A)`,
include the following unordered pairs and do not generate their reverses:

| Source | Destination | `(di,dj)` | Geometric vector |
|---|---|---:|---|
| `A` | `A` | `(1,0)` | `a1` |
| `A` | `A` | `(0,1)` | `a2` |

Thus every infinite-lattice nearest-neighbor edge occurs once. On a
collision-free torus with `Ncell=Lx*Ly`, `NN` has exactly `2*Ncell` supports
and every site has four incident nearest-neighbor edges. On an open rectangle,
it has exactly `(Lx-1)*Ly + Lx*(Ly-1)` supports.

### `NNN`

`NNN` is an undirected, exact-once diagonal relation with canonical rows

| Source | Destination | `(di,dj)` | Geometric vector |
|---|---|---:|---|
| `A` | `A` | `(1,1)` | `a1+a2` |
| `A` | `A` | `(1,-1)` | `a1-a2` |

Reverse rows are not generated. A collision-free torus has exactly
`2*Ncell` such supports.

### `SQUARE_PLAQUETTE_CCW`

For every cell `(i,j)`, define one oriented elementary plaquette

```text
[A(i,j), A(i+1,j), A(i+1,j+1), A(i,j+1)]
```

The order is counterclockwise in the stated Cartesian frame. There is one
anchored plaquette per cell on the torus; cyclic rotations and the clockwise
tuple are not additional supports.

## Finite system

The standard finite cell domain is

\[
0\le i<L_x,\qquad 0\le j<L_y,
\]

with positive integers `Lx` and `Ly`.

- Open boundaries keep only supports whose endpoints all lie in the domain.
- The standard torus identifies `(i+Lx,j,A)` with `(i,j,A)` and
  `(i,j+Ly,A)` with `(i,j,A)`.
- `HORIZONTAL_EDGE`, `VERTICAL_EDGE`, `EDGE`, `STAR_INCIDENT_EDGES`,
  `SQUARE_PLAQUETTE_CCW`, and `PLAQUETTE_BOUNDARY_EDGES_CCW` retain their
  anchor-keyed definitions for `Lx,Ly >= 2`. When a circumference is two,
  parallel edge objects with equal unordered endpoint sets remain distinct.
- For the site-pair classes `NN` and `NNN` to retain their infinite-lattice
  undirected exact-once multiplicities after periodic identification, require
  `Lx >= 3` and `Ly >= 3`. At circumference two, a positive displacement can
  coincide with its reverse; a consumer needing those site-pair channels must
  state a separate multiplicity-preserving quotient convention.

Additional restrictions for point-group maps are stated in
[symmetries.md](symmetries.md).

## Convention notes

- `a1` points right and `a2` points up, so the Cartesian orientation is
  `a1` followed counterclockwise by `a2`.
- Reflected or rotated drawings do not change this definition; their labels
  must be translated back through an explicit site map.
- `NN` is a set of unordered supports, not a list containing both arrow
  directions. Any directed use must declare its chosen orientation separately.
