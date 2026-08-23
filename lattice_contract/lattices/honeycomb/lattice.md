# Honeycomb Lattice

**Audience:** authors and reviewers of geometry-complete lattice specifications
**Status:** active
**Purpose:** provide the normative exact two-site honeycomb coordinate and support convention

## Identity

| Field | Value |
|---|---|
| Canonical ID | `honeycomb` |
| Accepted aliases | honeycomb net; hexagonal lattice only when this two-site convention is cited |
| Spatial dimension | 2 |
| Primitive-cell basis size | 2 |
| Basis labels in canonical order | `A`, `B` |

The length unit is the nearest-neighbor distance.

## Primitive vectors

\[
\mathbf a_1=\left(\frac32,\frac{\sqrt3}{2}\right),\qquad
\mathbf a_2=\left(\frac32,-\frac{\sqrt3}{2}\right),
\]

## Basis positions

\[
\boldsymbol\tau_A=(0,0),\qquad
\boldsymbol\tau_B=(1,0).
\]

## Cell-to-position map

The canonical map is

\[
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha,
\qquad \alpha\in\{A,B\}.
\]

## Canonical site ordering

```text
basis_index(A) = 0
basis_index(B) = 1
site(i,j,alpha) = 2*(i + Lx*j) + basis_index(alpha)
```

Another ordering must retain an explicit bijection to `(i,j,alpha)`.

## Neighbor and support classes

### Unary site classes

For every anchor cell,

```text
SITE_A(i,j) = [A(i,j)]
SITE_B(i,j) = [B(i,j)]
```

and `SITE` is their disjoint union. Each sublattice class has exactly
`Ncell` unary supports on the torus, and `SITE` has `2*Ncell`. Every singleton
is generated once; direction, reversal, and endpoint order do not apply.

### `NN_AB`

`NN_AB` is a **directed A-to-B** class. For every `A(i,j)`, include exactly
these arrows:

| Source | Destination | `(di,dj)` | Displacement vector |
|---|---|---:|---|
| `A` | `B` | `(0,0)` | `(1,0)` |
| `A` | `B` | `(-1,0)` | \(\left(-1/2,-\sqrt3/2\right)\) |
| `A` | `B` | `(0,-1)` | \(\left(-1/2,\sqrt3/2\right)\) |

The B-to-A reverses are not members and are not generated separately. Ignoring
arrow direction, these rows enumerate every nearest-neighbor edge exactly
once. A collision-free torus has exactly `3*Ncell` `NN_AB` arrows, where
`Ncell=Lx*Ly`; every site is incident on three such geometric edges.

### `THIRD_NEIGHBOR_AB`

`THIRD_NEIGHBOR_AB` is a directed A-to-B channel class for the physical
third-neighbor shell. For every `A(i,j)`, generate

| Source | Destination | `(di,dj)` | Displacement vector |
|---|---|---:|---|
| `A` | `B` | `(-1,-1)` | `(-2,0)` |
| `A` | `B` | `(-1,1)` | \((1,-\sqrt3)\) |
| `A` | `B` | `(1,-1)` | \((1,\sqrt3)\) |

Every displacement has length two in the nearest-neighbor length unit. The
B-to-A reverses are absent. On a collision-free torus this class contains
exactly `3*Ncell` channel records and enumerates every geometric third-neighbor
A-B edge once when direction is forgotten.

### Oriented next-nearest-neighbor classes

The counterclockwise classes below are directed. Each row selects one
orientation of an otherwise undirected same-sublattice next-nearest-neighbor
edge.

`NNN_A_CCW`:

| Source | Destination | `(di,dj)` |
|---|---|---:|
| `A` | `A` | `(1,0)` |
| `A` | `A` | `(0,-1)` |
| `A` | `A` | `(-1,1)` |

`NNN_B_CCW`:

| Source | Destination | `(di,dj)` |
|---|---|---:|
| `B` | `B` | `(1,-1)` |
| `B` | `B` | `(-1,0)` |
| `B` | `B` | `(0,1)` |

Each class has exactly `3*Ncell` arrows on a collision-free torus. Within one
class, every underlying same-sublattice NNN edge occurs once, in the displayed
direction. The opposite choices on `A` and `B` make both names mean
counterclockwise traversal of the same hexagon convention below.

The explicitly named reverse classes are clockwise:

`NNN_A_CW`:

| Source | Destination | `(di,dj)` |
|---|---|---:|
| `A` | `A` | `(1,-1)` |
| `A` | `A` | `(-1,0)` |
| `A` | `A` | `(0,1)` |

`NNN_B_CW`:

| Source | Destination | `(di,dj)` |
|---|---|---:|
| `B` | `B` | `(-1,1)` |
| `B` | `B` | `(1,0)` |
| `B` | `B` | `(0,-1)` |

`NNN_A_CW` is exactly the arrow reversal of `NNN_A_CCW`, and `NNN_B_CW` is
exactly the arrow reversal of `NNN_B_CCW`. Each reverse class separately has
`3*Ncell` arrows on a collision-free torus. Selecting a clockwise class does
not also select its counterclockwise partner; a consumer must cite every class
it uses.

### `HEXAGON_CCW`

For every cell `(i,j)`, the ordered six-site support is

```text
[
  A(i,j),
  B(i,j),
  A(i+1,j),
  B(i+1,j-1),
  A(i+1,j-1),
  B(i,j-1)
]
```

It is counterclockwise around the center

\[
\mathbf h(i,j)=i\mathbf a_1+j\mathbf a_2
+\left(\frac12,\frac{\sqrt3}{2}\right).
\]

There is exactly one anchored hexagon per cell. Cyclic shifts and reversal do
not add supports. Skipping every other vertex in this tuple gives exactly the
local arrow directions used by `NNN_A_CCW` and `NNN_B_CCW`.

## Finite system

The standard domain is

\[
0\le i<L_x,
\qquad 0\le j<L_y.
\]

- Open boundaries retain only supports whose complete endpoint or vertex set
  lies in the domain.
- The standard torus reduces both cell coordinates modulo `(Lx,Ly)` without
  changing `A` or `B`.
- `Lx >= 2` and `Ly >= 2` keep the NN and hexagon vertices distinct.
- Require `Lx >= 3` and `Ly >= 3` for the quotient supports of every directed
  NNN class to remain exact once without reverse collisions. The same bounds
  make all three `THIRD_NEIGHBOR_AB` rows distinct after quotienting.

### `GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`

For a standard torus with `Lx,Ly >= 2`, a consumer may instead cite the named
`GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY` convention. A channel record is
identified by `(support_class, table_row, anchor_cell)`. Generate the complete
record list on the integer lattice first and only then reduce endpoint cell
coordinates modulo `(Lx,Ly)`. Records that acquire equal reduced endpoints, or
that become reverses of one another, remain distinct. Each record contributes
separately; endpoint deduplication is forbidden.

Under this convention the generated counts remain `3*Ncell` for `NN_AB`,
`3*Ncell` for `THIRD_NEIGHBOR_AB`, and `3*Ncell` for each selected NNN arrow
class. The reduced multiplicities are:

- `NN_AB` has no endpoint collision for `Lx,Ly >= 2`.
- In `THIRD_NEIGHBOR_AB`, the first and third rows coincide when `Lx=2`, the
  first and second rows coincide when `Ly=2`, and all three coincide when
  `Lx=Ly=2`. Their multiplicities are therefore two, two, or three on the
  affected reduced ordered pair, respectively.
- In `NNN_A_CW` and `NNN_B_CCW`, the `(-1,0)` row becomes its own quotient
  reverse when `Lx=2`, the `(0,1)` row does so when `Ly=2`, and the `(1,-1)`
  row does so when both lengths are two. The reverse statements hold for the
  opposite arrow classes. A directed term and any separately specified
  adjoint must therefore be aggregated record by record.

Point-group size restrictions are in [symmetries.md](symmetries.md).

## Convention notes

- `a1` lies 30 degrees above the positive x axis and `a2` lies 30 degrees
  below it; `a1` followed by `a2` is clockwise. Counterclockwise support order
  is defined by the fixed Cartesian `(x,y)` frame, not by primitive-vector
  order.
- `A` precedes `B` in the basis order.
- All arrow names are literal. A reflected drawing reverses the `CCW` arrows
  unless its site and arrow map is applied explicitly.
- The dual triangular lattice is not the object called `honeycomb` here.
