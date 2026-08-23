# Lieb-Lattice Geometric Candidate Symmetries

**Audience:** authors classifying geometric candidates for a Lieb-lattice specification
**Status:** active
**Purpose:** provide normative exact affine actions and finite-boundary applicability

These maps act on [lattice.md](lattice.md) and are not Hamiltonian-preservation
claims. The point-group origin is the `A` site

\[
\mathbf c=\mathbf r(0,0,A)=(0,0),
\]

so each point action is `r -> R*r`.

## Translations

| Name | Site action | Real-space action | Order | Standard-torus requirement |
|---|---|---|---|---|
| `T1` | `(i,j,alpha) -> (i+1,j,alpha)` | `r -> r+a1` | infinite; `Lx` on the torus | any positive `Lx,Ly` |
| `T2` | `(i,j,alpha) -> (i,j+1,alpha)` | `r -> r+a2` | infinite; `Ly` on the torus | any positive `Lx,Ly` |

## Rotations

| Name | Explicit site action | Matrix `R` | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `C4` | `A(i,j) -> A(-j,i)`; `B(i,j) -> C(-j,i)`; `C(i,j) -> B(-j-1,i)` | `[[0,-1],[1,0]]` | 4 | `Lx=Ly` |
| `C2` | `A(i,j) -> A(-i,-j)`; `B(i,j) -> B(-i-1,-j)`; `C(i,j) -> C(-i,-j-1)` | `[[-1,0],[0,-1]]` | 2 | any `Lx,Ly` |

Here `C2=C4^2`.

## Mirrors

| Name | Explicit site action | Matrix `R` and axis | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `Mx` | `A(i,j) -> A(i,-j)`; `B(i,j) -> B(i,-j)`; `C(i,j) -> C(i,-j-1)` | `diag(1,-1)`, x axis | 2 | any `Lx,Ly` |
| `My` | `A(i,j) -> A(-i,j)`; `B(i,j) -> B(-i-1,j)`; `C(i,j) -> C(-i,j)` | `diag(-1,1)`, y axis | 2 | any `Lx,Ly` |
| `Md` | `A(i,j) -> A(j,i)`; `B(i,j) -> C(j,i)`; `C(i,j) -> B(j,i)` | `[[0,1],[1,0]]`, line `y=x` | 2 | `Lx=Ly` |

`C4` and `Mx` generate `D4`. The pure rotation subgroup is geometrically named
`C4`, although it is isomorphic to `Z4`.

## Finite-boundary applicability

The table conditions are necessary and sufficient for the displayed maps to
descend to the standard cell torus. They assume undecorated geometric
periodicity. Boundary phases, twists, or other operator identifications need a
separate invariance check.

On an open patch, a point operation is available only when the retained site
set is invariant under its action about the stated `A`-site origin. The
standard uncentered rectangular cell window is generally not invariant under
the negative-coordinate maps. Primitive translations are unavailable on a
finite open patch.

Also impose `Lx,Ly >= 2` for the support topology and counts in
[lattice.md](lattice.md).
