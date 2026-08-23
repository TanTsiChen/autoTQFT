# Triangular Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact triangular Bravais-lattice coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `triangular` |
| Accepted aliases | triangular Bravais lattice; `triangle` only as a legacy alias for this definition |
| Spatial dimension | 2 |
| Primitive-cell basis size | 1 |
| Basis labels in canonical order | `A` |

The length unit is the nearest-neighbor spacing.

## Primitive vectors

\[
\mathbf a_1=(1,0),\qquad
\mathbf a_2=\left(\frac12,\frac{\sqrt3}{2}\right).
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0).
\]

## Cell-to-position map

Thus

\[
\mathbf r(i,j,A)=i\mathbf a_1+j\mathbf a_2.
\]

## Canonical site ordering

```text
basis_index(A) = 0
site(i,j,A) = i + Lx*j
```

An alternative ordering must give an explicit bijection.

## Neighbor and support classes

### `SITE`

For every anchor cell, `SITE` contains

```text
[A(i,j)]
```

exactly once. Direction, reversal, and endpoint order do not apply. A torus
contains exactly `Ncell` `SITE` supports. `SITE_A` is an exact alias because
`A` is the only basis label.

### `NN`

`NN` is undirected and exact once. Include these canonical rows and never add
their reverses:

| Source | Destination | `(di,dj)` | Geometric vector |
|---|---|---:|---|
| `A` | `A` | `(1,0)` | `a1` |
| `A` | `A` | `(0,1)` | `a2` |
| `A` | `A` | `(-1,1)` | `a2-a1` |

All three vectors have length one. A collision-free torus contains exactly
`3*Ncell` supports and each site is incident on six NN edges.

### Triangle supports

Define the counterclockwise supports

```text
UP_TRIANGLE_CCW(i,j) = [A(i,j), A(i+1,j), A(i,j+1)]
```

and

```text
DOWN_TRIANGLE_CCW(i,j) = [A(i+1,j), A(i+1,j+1), A(i,j+1)].
```

There is exactly one of each per cell on the torus. Cyclic shifts and reversed
tuples are not additional supports. Together the two classes enumerate every
elementary triangular face once.

## Finite system

Use

\[
0\le i<L_x,\qquad 0\le j<L_y.
\]

- Open patches keep only supports whose complete site set lies in the domain.
- The standard torus reduces `(i,j)` modulo `(Lx,Ly)`.
- Require `Lx >= 3` and `Ly >= 3` for all three undirected NN representatives
  and both face classes to retain the stated infinite-lattice exact-once
  interpretation. Smaller periodic quotients require a separately written
  support convention.

See [symmetries.md](symmetries.md) for point-group restrictions.

## Convention notes

- `a2` is 60 degrees counterclockwise from `a1`; the ordered primitive frame
  is positively oriented.
- The basis label `A` is retained even though this is a one-site Bravais
  lattice.
- Plaquette orientation is Cartesian counterclockwise. A reflected diagram
  reverses the displayed cyclic supports.
