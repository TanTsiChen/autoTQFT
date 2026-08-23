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

### Oriented next-nearest-neighbor classes

Both classes below are directed. Each row selects one orientation of an
otherwise undirected same-sublattice next-nearest-neighbor edge. Reverses are
clockwise arrows and are absent.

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
- Require `Lx >= 3` and `Ly >= 3` when citing the complete catalog including
  the directed NNN classes. At size two, a selected NNN arrow can coincide
  with its nominal reverse on the quotient, so the stated orientation contract
  is not available.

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
