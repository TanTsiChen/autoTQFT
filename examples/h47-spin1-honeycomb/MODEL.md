# Complete physical definition: H47 / M129

## Local spin and Hamiltonian

At each site, use the complete spin-1 space with ordered basis
`|m=-1>, |m=0>, |m=+1>`. Define

```math
n_i=S_i^z+1,\qquad D_i=\frac{(S_i^z)^2+S_i^z}{2},\qquad
B_i=\frac{S_i^-}{\sqrt{2}}.
```

Thus both nonzero lowering matrix elements of B are **one**. The local space
is neither a spin-1/2/hard-core projection nor a truncated canonical boson:
the latter would have lowering amplitudes `1,sqrt(2)`. Here
`B^dagger B=n-D`, `B^3=0`. Low measured double occupancy does not change
this definition.

For a directed link i -> j, let J_ij multiply `B_j^dagger B_i`. Each link
occurrence is followed by exactly one Hermitian conjugate. The Hamiltonian is

```math
H=\frac12\sum_{i\to j}\left(J_{ij}S_j^+S_i^-+
J_{ij}^{*}S_i^+S_j^-\right)
+h\sum_i(S_i^z+1)
+\frac U2\sum_i\big[(S_i^z)^2+S_i^z\big]
+V\sum_{i\to j\in D_1}(S_i^z+1)(S_j^z+1).
```

The link contribution in conventional Cartesian spin notation is

```math
\operatorname{Re}J_{ij}(S_i^xS_j^x+S_i^yS_j^y)
-\operatorname{Im}J_{ij}(\mathbf S_i\times\mathbf S_j)_z.
```

This fixes the DM sign with the orientation below. Reversing the directed
link conjugates J. The field convention includes the additive constant h
per site, so the n=0 vacuum has zero energy. Do not compare absolute energies
against a convention that drops this constant without converting them.

## Honeycomb geometry and oriented links

Set the nearest-neighbor distance to one:

```math
\mathbf a_1=(\sqrt3/2,3/2),\quad
\mathbf a_2=(-\sqrt3/2,3/2),\quad
\mathbf r_A=\mathbf R,\quad \mathbf r_B=\mathbf R+(0,1).
```

Integer displacements below are in the `(a1,a2)` cell basis. For every cell,
retain these directed occurrences:

| Links | Source -> destination | Displacements | J_ij |
|---|---|---|---|
| D1, nearest neighbors | A -> B | (0,0), (-1,0), (0,-1) | -t1 |
| D2, next-nearest neighbors | A -> A | (1,0), (-1,1), (0,-1) | -t2 exp(+i phi) |
| D2, next-nearest neighbors | B -> B | (1,0), (-1,1), (0,-1) | -t2 exp(-i phi) |
| D3, third neighbors | A -> B | (-1,-1), (1,-1), (-1,1) | -t3 |

Finite periodic quotients retain **every lifted occurrence** and its conjugate,
including occurrences that fold onto the same pair on small tori. They are
not deduplicated or replaced by a minimum-image graph. Rectangular factor
order is `y,x,A/B`, with index `i=2*(Lx*y+x)+s`, `s=0,1`.

## Parameters and conserved quantity

```math
t_1=1,\quad t_2=\frac35,\quad t_3=-\frac{29}{50},\quad
\phi=\frac{2\pi}{5},\quad h=\frac{23}{10},\quad U=V=0.
```

The model contract stores these as `p0,p1,p2,p3,p4,p5,p6`; `p3=2/5` denotes
phi/pi, not phi itself. The supplied model's starting instance is 3x3 cells;
the 4x3 and 4x4 studies change the instance geometry, not its local operators
or couplings. All physical sites remain ungraded three-state spaces.

The conserved computational label is
```math
N=\sum_i n_i=\sum_i S_i^z+M,
```
where M is the number of sites. Its allowed values are 0 through 2M.
`physical_conditions.json` contains `charges: []`: all magnetizations compete.
At the main 24/32-site points the selected density N/M=1/4 is a result.

The initial study also retained single-change 2x2 controls at U=-3, t3=0,
and open y. Those are explicitly different physical instances, not additional
measurements at the main point. The separate attractive M128 proposal is not
relabeled as this M129 result.

## Finite instances supplied

- [Original model](model.json): full family and 3x3 starting instance.
- [Compact 24-site instance](evidence/02-compact24/compact12/instance_physical.json):
  periods `(2,2),(-2,4)` in the original primitive basis, represented using
  a three-cell supercell and shape `(2,2)`.
- [32-site instance](evidence/03-charge32/instance_44.json): 4x4 original cells.
- [32-site cut definitions](evidence/04-cuts32/cut_definitions.json): literal
  site lists, boundary winding, widths and crossed links.

Original literal/native action comparisons are retained in
[initial validation](evidence/01-initial/validation.json),
[compact preparation](evidence/02-compact24/preparation.json), and
[32-site action checks](evidence/03-charge32/ed_action_checks.json).
Model definitions and numerical support do not by themselves establish a
literature novelty claim.
