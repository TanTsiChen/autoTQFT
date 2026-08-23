# Triangular-Lattice Geometric Candidate Symmetries

**Audience:** authors classifying geometric candidates for a triangular specification
**Status:** active
**Purpose:** provide normative exact affine actions and finite-boundary applicability

These are candidates of [lattice.md](lattice.md), not claims about a
Hamiltonian. The point-group origin is the site

\[
\mathbf c=\mathbf r(0,0,A)=(0,0),
\]

so every point action is linear: `r -> R*r`.

## Translations

| Name | Site action | Real-space action | Order | Standard-torus requirement |
|---|---|---|---|---|
| `T1` | `(i,j,A) -> (i+1,j,A)` | `r -> r+a1` | infinite; `Lx` on the torus | any positive `Lx,Ly` |
| `T2` | `(i,j,A) -> (i,j+1,A)` | `r -> r+a2` | infinite; `Ly` on the torus | any positive `Lx,Ly` |

## Rotations

Let

\[
R_{60}=\begin{pmatrix}\frac12&-\frac{\sqrt3}{2}\\
\frac{\sqrt3}{2}&\frac12\end{pmatrix},\qquad
R_{120}=R_{60}^2.
\]

| Name | Site action | Real-space action | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `C6` | `(i,j,A) -> (-j,i+j,A)` | `R60*r` | 6 | `Lx=Ly` |
| `C3` | `(i,j,A) -> (-i-j,i,A)` | `R120*r` | 3 | `Lx=Ly` |
| `C2` | `(i,j,A) -> (-i,-j,A)` | `-r` | 2 | any `Lx,Ly` |

Here `C3=C6^2` and `C2=C6^3`.

## Mirrors

| Name | Site action | Real-space action and axis | Order | Standard-torus requirement |
|---|---|---|---:|---|
| `M_a1` | `(i,j,A) -> (i+j,-j,A)` | `(x,y)->(x,-y)`, the `a1` axis | 2 | `Lx` divides `Ly` |
| `M_perp_a1` | `(i,j,A) -> (-i-j,j,A)` | `(x,y)->(-x,y)`, the axis perpendicular to `a1` | 2 | `Lx` divides `Ly` |

The six rotations and six mirrors form `D6`; `C6` and `M_a1` generate it. The
full group descends to the standard cell torus when `Lx=Ly`. The rotation
subgroup is named `C6`, although it is isomorphic to `Z6`.

## Finite-boundary applicability

The arithmetic conditions above are necessary and sufficient for the cell
maps to respect the standard periodic quotient. They assume undecorated
geometric periodicity; boundary phases, twists, or other operator data require
a separate invariance check.

An open patch admits a point action only if its site set is invariant about
the stated origin. A centered hexagonal patch may admit `D6`; the uncentered
rectangular cell range generally does not. Translations are not symmetries of a
nonempty finite open patch.

Use the `Lx,Ly >= 3` support-collision bound from
[lattice.md](lattice.md) whenever its named support classes are cited.
