# Square-lattice spinless fermions with hopping, density interactions, and twists

**Audience:** human and AI authors, contract consumers, and reviewers
**Status:** complete physical definition within a draft contract; no numerical qualification
**Purpose:** exercise CAR, complex boundary phases, adjoints, periodic-channel multiplicity, and physical charge sectors

## 1. Identity and definition status

| Item | Definition |
|---|---|
| Family label | `square-spinless-fermion-t-v-mu` |
| Contract revision | [first contract draft](../lattice-model-contract-draft.md) |
| Author-declared definition status | `complete` |
| Physical description | One complex fermion mode per square-lattice vertex with directed nearest-step hopping and density interactions |

## 2. Definition dependencies

All physical definitions are inline. This example uses the CAR and boundary
action conventions present in the fork's local-space and Hamiltonian standard.
It is a separate contract stress case, not the fork's honeycomb FCI candidate
and not a proposed topological phase. A frozen handoff binds the exact model
and draft bytes independently of its selected instance and plan.

## 3. Geometry and legal instances

Vertices are `r=(x,y)`, with physical position `(x,y)` in lattice-spacing
units. Primitive vectors are `(1,0)` and `(0,1)`. Allowed periods are integers
`Lx,Ly >= 2`, with representatives `0 <= x < Lx`, `0 <= y < Ly`.
Only the twisted periodic boundaries defined below belong to this family.

The two directed support classes are
`(r,r+dx)` and `(r,r+dy)`, with `dx=(1,0)`, `dy=(0,1)`. Include one
record per representative anchor and each of these two channels; do not add
negative-step channels. Record pre-quotient endpoints before reducing them.
There are `2*Lx*Ly` such records. At circumference two, opposite anchors may
have the same unordered endpoints but different winding/phase data. Both
records contribute. Density terms consequently have parallel-channel
multiplicity as explicitly defined here. There are no self-loops at the
allowed periods.

## 4. Hilbert space and operators

The physical space is the full Fock space on `Ns=Lx*Ly` modes with normalized
vacuum. Each local space has ordered orthonormal basis `(|0>,|1>)`, with
`|1>=c†|0>` and

```text
c|0>=0, c|1>=|0>, c†|0>=|1>, c†|1>=0
n=c†c, n|b>=b|b>, c† is the adjoint of c, n†=n
{c_r,c_s†}=delta(r,s) I, {c_r,c_s}=0, {c_r†,c_s†}=0
```

Select mode order `ell(x,y)=x+Lx*y`. The global basis is
`|b>=prod_{k=0}^{Ns-1}(c_k†)^{b_k}|vac>` with the product written in
increasing k and `b_k in {0,1}`. Thus c_k or c_k† supplies the sign
`(-1)^(sum_{j<k} b_j)` when its action is nonzero. Products act on a ket
rightmost first, updating occupations and signs after each action.
An alternative implementation order requires a checked graded basis map.

There are no additional hard constraints or representation cutoffs. A finite
instance may study the full Fock space or a declared fixed-number sector
`Nf in {0,...,Ns}`. The latter defines the scope of the physical calculation;
it does not assert that its energy is globally minimal across other numbers.

## 5. Parameters and boundary rules

| Symbol | Meaning | Domain | Units | Dependence |
|---|---|---|---|---|
| `t` | Hopping strength | Positive real | Energy | Uniform in x/y channels |
| `V` | Density coupling | Real | Energy | Uniform in x/y channels |
| `mu` | Chemical potential | Real | Energy | Uniform on vertices |
| `theta_x,theta_y` | Boundary phases | Real, modulo `2*pi` | Dimensionless | One per cycle |
| `Lx,Ly` | Periods | Integers at least two | Cell counts | Instance choice |

Choose an energy unit `E0`; selected energy parameters are expressed in that
unit. No parameter or twist has an unspecified default. Reduce any endpoint
as `r=rbar+(wx*Lx,wy*Ly)` with integer windings and representative rbar.
Set `z=exp(i*(wx*theta_x+wy*theta_y))`. The complete boundary action is

```text
c_r = z c_rbar
c_r† = conjugate(z) c_rbar†
n_r = n_rbar
I_r = I_rbar
```

These U(1) actions preserve CAR and adjoints. The cycle actions commute, so
corner reduction is independent of the path. Apply them separately to every
factor of a displayed monomial. In particular, a wrapped annihilation endpoint
of `c_r† c_s` supplies z, and its generated adjoint supplies conjugate(z).

## 6. Hamiltonian terms and Hermiticity

Let `D` be all representative anchors and `Delta={dx,dy}` with the order
shown above. The complete Hamiltonian is

```math
H=-t\sum_{r\in D,\delta\in\Delta}
  \left(c_r^\dagger c_{r+\delta}+c_{r+\delta}^\dagger c_r\right)
  +V\sum_{r\in D,\delta\in\Delta}n_r n_{r+\delta}
  -\mu\sum_{r\in D}n_r.
```

| Term ID | Coefficient | Exact domain | Ordered product | Counting/adjoint rule |
|---|---|---|---|---|
| `hop` | `-t` | Every `(r,delta)` in `D x Delta` once | `c_r† c_(r+delta)` | Generate its adjoint once, reversing product order and conjugating the complete coefficient; no extra negative-step support |
| `density` | `V` | Every `(r,delta)` in `D x Delta` once | `n_r n_(r+delta)` | No extra adjoint or endpoint deduplication |
| `chemical` | `-mu` | Every r in D once | `n_r` | No extra adjoint |

Boundary reduction is as in Section 5. The paired hopping monomials are
adjoints with real t; distinct number operators commute and are Hermitian;
V and mu are real. Hence H is Hermitian. Every monomial is even and has zero
net particle-number change. The formula applies to every state in the full
Fock space, including empty and fully occupied configurations.

## 7. Nominated symmetries

The candidate universe contains only the following internal symmetries.
No spatial action or momentum-sector labels are nominated. These are local
analytic derivations, not qualification of a symmetry checker.

| Candidate and action | Availability | Status | Derivation |
|---|---|---|---|
| `U(phi)=exp(i*phi*N)`, `N=sum_r n_r`; c maps to `exp(-i*phi)c`, c† to `exp(i*phi)c†`, n unchanged | All admitted instances | `PRESERVED` | Every hopping factor pair has opposite charge; density/chemical terms are neutral; twists respect this action |
| `Pf=(-1)^N`; c and c† change sign, n unchanged | All admitted instances | `PRESERVED` | Every monomial is even; parity is determined by N in a fixed-number sector |

The consumer must check the actual resolved action before using a fixed-number
basis. Parity supplies no independent sector label when Nf is fixed.

## 8. Missing definitions

- Hamiltonian-defining missing items: `None`.
- Unresolved optional symmetry knowledge: spatial and antiunitary symmetries
  have not been nominated or classified. This does not block an unreduced
  fixed-number calculation and supplies no modular-action claim.
