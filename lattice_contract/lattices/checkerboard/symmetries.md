# Checkerboard-Lattice Geometric Candidate Symmetries

**Audience:** authors classifying geometric candidates for a checkerboard specification
**Status:** active
**Purpose:** provide normative exact affine actions and finite-boundary applicability

The maps below preserve the crossed-square geometry in
[lattice.md](lattice.md). They are candidate symmetries, not model claims.

All point operations use the center of `CROSSED_SQUARE_CCW(0,0)`,

\[
\mathbf c=\left(\frac12,\frac12\right),
\]

and act as `r -> c + R*(r-c)`.

## Translations

| Name | Site action | Real-space action | Order | Standard-torus requirement |
|---|---|---|---|---|
| `T1` | `(i,j,alpha) -> (i+1,j,alpha)` | `r -> r+a1` | infinite; `Lx` on the torus | any positive `Lx,Ly` |
| `T2` | `(i,j,alpha) -> (i,j+1,alpha)` | `r -> r+a2` | infinite; `Ly` on the torus | any positive `Lx,Ly` |

The primitive translations preserve which Cartesian squares are crossed. A
single Cartesian unit translation does not preserve that decoration and is not
one of these candidates.

## Rotations

| Name | Explicit site action | Matrix `R` | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `C4` | `A(i,j) -> B(j,-i)`; `B(i,j) -> A(j+1,-i)` | `[[0,-1],[1,0]]` | 4 | `Lx=Ly` |
| `C2` | `A(i,j) -> A(1-i,-j)`; `B(i,j) -> B(-i,-j-1)` | `[[-1,0],[0,-1]]` | 2 | any `Lx,Ly` |

Both rotate about `c`, and `C2=C4^2`.

## Mirrors

| Name | Explicit site action | Matrix `R` and axis | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `Mh` | `A(i,j) -> B(j,i-1)`; `B(i,j) -> A(j+1,i)` | `diag(1,-1)`, horizontal through `c` | 2 | `Lx=Ly` |
| `Mv` | `A(i,j) -> B(-j,-i)`; `B(i,j) -> A(-j,-i)` | `diag(-1,1)`, vertical through `c` | 2 | `Lx=Ly` |
| `Md` | `A(i,j) -> A(i,-j)`; `B(i,j) -> B(i,-j-1)` | `[[0,1],[1,0]]`, line `y=x` through `c` | 2 | any `Lx,Ly` |

`C4` and `Mh` generate `D4`. The pure rotation subgroup is geometrically named
`C4` even though it is isomorphic to `Z4`.

## Finite-boundary applicability

The standard torus uses only the primitive cell identifications. The size
conditions in the tables are necessary and sufficient for each displayed map
to descend to that quotient. They do not certify boundary phases, twists, or
other decorations, which must be checked separately.

For open boundaries, retain a point candidate only if the actual decorated
patch is invariant about `c` under its affine action. The uncentered standard
cell range is generally not invariant under the displayed negative-coordinate
maps. No nonempty finite open patch has either primitive translation as a
symmetry.

The collision-free exact-once interpretation of same-sublattice NNN and NNNN
supports additionally requires `Lx,Ly >= 3`, as stated in
[lattice.md](lattice.md). At `Lx,Ly >= 2`, a consumer may instead cite
`GENERATE_THEN_QUOTIENT_WITH_MULTIPLICITY`. The site maps above still descend
under their tabulated size conditions, but Hamiltonian invariance must then be
checked on the complete multiplicity-preserving channel records and their
coefficients, not on deduplicated endpoint pairs.
