# Checkerboard Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact crossed-square checkerboard coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `checkerboard` |
| Accepted aliases | crossed-square checkerboard lattice; planar pyrochlore in this explicit convention |
| Spatial dimension | 2 |
| Primitive-cell basis size | 2 |
| Basis labels in canonical order | `A`, `B` |

The word “checkerboard” is convention-sensitive. This entry means the square
net whose alternating plaquettes carry both diagonals, with the exact cell
choice below.

## Primitive vectors

\[
\mathbf a_1=(1,1),\qquad
\mathbf a_2=(1,-1),
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=(1,0).
\]

## Cell-to-position map

Therefore

\[
\mathbf r(i,j,A)=(i+j,i-j),\qquad
\mathbf r(i,j,B)=(i+j+1,i-j).
\]

The underlying sites lie on the integer square grid. `A` sites have even
`x+y`, and `B` sites have odd `x+y`.

## Canonical site ordering

```text
basis_index(A) = 0
basis_index(B) = 1
site(i,j,alpha) = 2*(i + Lx*j) + basis_index(alpha)
```

Any alternative ordering must provide a bijection to these labels.

## Neighbor and support classes

### Unary site classes

For every anchor cell,

```text
SITE_A(i,j) = [A(i,j)]
SITE_B(i,j) = [B(i,j)]
```

and `SITE` is their disjoint union. Each basis-specific class has exactly
`Ncell` unary supports on the torus, while `SITE` has `2*Ncell`. Every
singleton is generated once; direction, reversal, and endpoint order do not
apply.

### `NN_AB` and `NN`

`NN_AB` consists of directed A-to-B rows:

| Source | Destination | `(di,dj)` | Cartesian direction |
|---|---|---:|---|
| `A` | `B` | `(0,0)` | right |
| `A` | `B` | `(-1,-1)` | left |
| `A` | `B` | `(0,-1)` | up |
| `A` | `B` | `(-1,0)` | down |

Reverse B-to-A arrows are absent. `NN` is the undirected relation obtained by
forgetting the arrow on exactly these rows; no reverse row is added. Thus every
edge of the underlying square net occurs exactly once. A collision-free torus
contains `4*Ncell` rows, and each site is incident on four `NN` edges.

### Crossed-square diagonals

`CROSS_DIAGONAL_A` is the undirected, exact-once row

```text
A(i,j) -- A(i+1,j)
```

and `CROSS_DIAGONAL_B` is

```text
B(i,j) -- B(i,j-1).
```

Their reverses are not generated. Each class contains exactly `Ncell`
supports on a collision-free torus. Their union, `CROSS_DIAGONAL`, contains
the two diagonals of every crossed square exactly once.

### Same-sublattice axis NNN classes

The four undirected, exact-once component classes are

```text
NNN_A_A1: A(i,j) -- A(i+1,j)
NNN_A_A2: A(i,j) -- A(i,j+1)
NNN_B_A1: B(i,j) -- B(i+1,j)
NNN_B_A2: B(i,j) -- B(i,j+1)
```

No reverse row is generated. `SAME_SUBLATTICE_NNN` is the union of these four
component classes and contains `4*Ncell` supports on a collision-free torus.
As undirected support sets, `CROSS_DIAGONAL_A` is an alias of `NNN_A_A1`, and
`CROSS_DIAGONAL_B` is an alias of `NNN_B_A2` after reversing and shifting its
anchor. The positive rows displayed above remain the canonical channel records
when their row identities matter.

### Same-sublattice NNNN classes

For each sublattice, take the two undirected positive representatives

```text
NNNN_A:
  A(i,j) -- A(i+1,j+1)
  A(i,j) -- A(i+1,j-1)

NNNN_B:
  B(i,j) -- B(i+1,j+1)
  B(i,j) -- B(i+1,j-1)
```

Reverse rows are absent. `SAME_SUBLATTICE_NNNN` is the union of `NNNN_A` and
`NNNN_B`. It contains `4*Ncell` supports on a collision-free torus.

### `CROSSED_SQUARE_CCW`

For every cell `(i,j)`, define

```text
[A(i,j), B(i,j), A(i+1,j), B(i,j-1)]
```

in counterclockwise order. These are respectively the lower-left,
lower-right, upper-right, and upper-left corners. The two named cross
diagonals above belong to this support. There is exactly one crossed square
per cell.

### `EMPTY_SQUARE_CCW`

The complementary uncrossed plaquette anchored by `(i,j)` is

```text
[B(i,j), A(i+1,j+1), B(i+1,j), A(i+1,j)]
```

in counterclockwise order. There is exactly one empty square per cell. Cyclic
rotations and reversals of either plaquette tuple are not additional supports.

## Finite system

Use

\[
0\le i<L_x,\qquad 0\le j<L_y.
\]

- Open boundaries keep only complete supports.
- The standard torus reduces `(i,j)` modulo `(Lx,Ly)` and retains the basis
  label.
- `Lx,Ly >= 2` keep the displayed NN and square vertices distinct.
- The undirected same-sublattice NNN and NNNN component classes retain their
  collision-free exact-once interpretation for `Lx,Ly >= 3`. At length two, a
  positive representative can coincide with its reverse or with another row.

### `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`

For a standard torus with `Lx,Ly >= 2`, the named
`GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY` convention retains the intended
channel list. A record is identified by `(support_class, table_row,
anchor_cell)`. Generate every record on the integer lattice before reducing
its endpoints modulo `(Lx,Ly)`, and retain every record after reduction even
when endpoint sets agree. Do not deduplicate by reduced endpoints.

The generated counts remain `4*Ncell` for `NN_AB`, `4*Ncell` for
`SAME_SUBLATTICE_NNN`, and `4*Ncell` for `SAME_SUBLATTICE_NNNN`. Their reduced
multiplicities are:

- `NN_AB` has no endpoint collision for `Lx,Ly >= 2`.
- When `Lx=2`, every reduced unordered support from `NNN_A_A1` or `NNN_B_A1`
  has multiplicity two. When `Ly=2`, the same holds for `NNN_A_A2` and
  `NNN_B_A2`. Both statements apply on a `2` by `2` torus.
- For `SAME_SUBLATTICE_NNNN`, every reduced unordered support has multiplicity
  two when exactly one circumference is two, and multiplicity four when both
  are two.

See [symmetries.md](symmetries.md) for additional size conditions.

## Convention notes

- The primitive vectors are orthogonal and have length \(\sqrt2\); `a1`
  followed by `a2` is clockwise in the fixed Cartesian frame.
- Crossed plaquettes are those whose lower-left corner is `A`. Translating the
  crossing pattern by one Cartesian grid step gives a different label
  convention and must be mapped explicitly.
- Plaquette orientation always refers to Cartesian counterclockwise order.
- The crossing lines are geometric supports joining existing corner sites;
  they do not introduce additional sites at their intersection.
