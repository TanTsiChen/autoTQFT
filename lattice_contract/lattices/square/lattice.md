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
- For all catalog rows above to retain their stated infinite-lattice
  exact-once multiplicities after periodic identification, require
  `Lx >= 3` and `Ly >= 3`. Smaller periodic quotients are outside these named
  support-class conventions because a positive displacement can coincide with
  its reverse.

Additional restrictions for point-group maps are stated in
[symmetries.md](symmetries.md).

## Convention notes

- `a1` points right and `a2` points up, so the Cartesian orientation is
  `a1` followed counterclockwise by `a2`.
- Reflected or rotated drawings do not change this definition; their labels
  must be translated back through an explicit site map.
- `NN` is a set of unordered supports, not a list containing both arrow
  directions. Any directed use must declare its chosen orientation separately.
