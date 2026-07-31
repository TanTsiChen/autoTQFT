# Modular-S Post-Processing Contract

## Scope and status

This workflow extracts one convention-fixed numerical Modular-S matrix from a
completed DMRG candidate ground-state subspace. It is run only after an
explicit request.

This is an algorithm contract, not a promoted implementation. The generated
implementation must pass a small end-to-end validation before processing
production tensors.

The calculation is exact with respect to the stored MPS contractions where the
contract says "exact contraction"; its scientific result remains subject to
finite `Dmax`, finite-system, ground-subspace selection, optimizer, and
conditioning errors.

## Run placement

Reuse the completed run at
`lattice_numerics/work/<model>/dmrg/<run_id>/`. Place generated
post-processing source under
`lattice_numerics/work/<model>/dmrg/<run_id>/generated/`, workflow events
under `lattice_numerics/work/<model>/dmrg/<run_id>/logs/`, temporary files
under `lattice_numerics/work/<model>/dmrg/<run_id>/scratch/`, and validated
extensions under `lattice_numerics/work/<model>/dmrg/<run_id>/outputs/`. Do
not create a parallel model directory or a tracked implementation.

## Required input contract

The base run must already satisfy
`lattice_numerics/library/dmrg/WORKFLOW.md`. Its HDF5 and JSON sidecar must:

- share the same run stem;
- agree on `state_count`, the HDF5 `physical_energies` array, the JSON
  `physical_energies_sorted` array, and all `states/state_NNNN` MPS objects;
- contain a nonempty `numerical_ground_group.sorted_indices` array;
- map every selected index to a distinct, valid 1-based sorted position;
- contain a validated `mps_lattice_specification`; and
- have no unresolved base-run validation error.

Use `numerical_ground_group.sorted_indices` in its JSON array order. If the
subspace selection is ambiguous, inconsistent, or scientifically disputed,
stop and request a decision rather than selecting states silently.

## Stage 1: generation

Generate one Julia post-processing entry point from this contract, the model
geometry, the base result schema, and the selected resource profile. Record a
`generation` workflow event.

The source must:

- import only directly used packages;
- read the base artifacts by repository-root-relative run path;
- preserve the input component order;
- implement the contractions and conventions below;
- keep large Gram, SWAP-kernel, and MES work arrays in memory or run scratch;
- write no user name, host name, credential, personal path, or absolute path;
  and
- update the HDF5 and JSON sidecar through a rollback-safe transaction.

## Stage 2: flow check

Record a `flow_check` event and verify before the expensive contraction:

1. The HDF5 and JSON files are readable and refer to the same base run.
2. `state_count`, `physical_energies`, all selected `states/state_NNNN`
   objects, the selected component positions, and
   `mps_lattice_specification` are present.
3. Every selected position is unique and lies in `1:state_count`.
4. Each selected MPS has the expected site count and compatible local spaces.
5. Every generated cut contains valid 1-based MPS indices, with disjoint
   `A_sites` and `B_sites` whose union is the complete site table.
6. Matrix dimensions implied by the selected subspace size are internally
   consistent.
7. A real Gram-matrix Cholesky test and the required linear solve return
   finite arrays of the expected shape.
8. Estimated memory accommodates the four-layer contraction environment and
   estimated storage accommodates a temporary output pair.

A flow-check failure is an operational or input-validation result. It is not a
statement that a Modular-S matrix does not exist.

Run a valid small smoke calculation with the same generated source and
algorithm settings before production. Use the explicitly selected local or
remote resource; no scheduler or cluster is assumed by this contract.

## Stage 3: ordered ground-state basis

For every component position `p`, read:

- HDF5 object `states/state_NNNN`, where `NNNN` is `p` padded to four digits;
  and
- HDF5 `physical_energies[p]`.

Cross-check the energy against JSON `physical_energies_sorted[p]` and the
candidate record selected by the discovery/sorted permutation. Let the ordered
MPS basis be \(\{|\psi_i\rangle\}_{i=1}^{M}\). Preserve this order in all input
mappings and in
`modular_s_analysis.input.ground_state_hdf5_positions`.

## Stage 4: Cholesky orthonormalization

Compute the upper triangle of

\[
G_{ij}=\langle\psi_i|\psi_j\rangle
\]

and fill the lower triangle by Hermitian conjugation. Factor

\[
G=L L^\dagger
\]

using the complete input order, then obtain

\[
B=L^{-\dagger}
\]

with a linear solve. Define

\[
|\phi_a\rangle=\sum_i|\psi_i\rangle B_{ia}.
\]

Do not silently discard a direction, diagonal-shift the Gram matrix, or switch
to a pseudoinverse. If conditioning prevents the declared Cholesky procedure,
record diagnostics and stop for an explicit numerical-method decision.

## Stage 5: three geometric cuts

Generate cuts in the order

\[
(1,0),\quad(0,1),\quad(1,1).
\]

For each cut, record sorted 1-based `A_sites`, the complementary `B_sites`,
physical winding, paper winding, generation order, width, offset, and formula
role.

For `square_torus_edges` with even \(L_x=L_y=L\), use

\[
\begin{aligned}
A_{(1,0)}&=\{h_{x,y},v_{x,y}:0\le y<L/2\},\\
A_{(0,1)}&=\{h_{x,y},v_{x,y}:0\le x<L/2\},\\
h_{x,y}\in A_{(1,1)}
&\Longleftrightarrow (y-x)\bmod L\in\{1,\ldots,L/2\},\\
v_{x,y}\in A_{(1,1)}
&\Longleftrightarrow (y-x)\bmod L\in\{0,\ldots,L/2-1\}.
\end{aligned}
\]

For another geometry with an explicit fractional torus embedding, define for
\(\gamma=(p,q)\)

\[
\theta_\gamma(u,v)=\operatorname{mod}(q u-p v,1)
\]

and assign a site to \(A_\gamma\) when

\[
0\le\theta_\gamma<1/2.
\]

Use `width_fraction = 1/2` and `offset = 0`; all remaining sites form
\(B_\gamma\). If the geometry cannot support these conventions
unambiguously, stop rather than infer a cut from MPS order alone.

Record `physical_winding = (p,q)` and `paper_winding = (-p,q)`. Assign formula
roles

\[
U_1=U_{(0,1)},\qquad
U_2=U_{(1,0)},\qquad
U_3=U_{(1,1)}.
\]

## Stage 6: replica-SWAP kernels

Record a `calculation` event. For each region \(A\), compute

\[
Q^{(A)}_{ik;jl}
=\langle\psi_i\otimes\psi_k|
\operatorname{SWAP}_A
|\psi_j\otimes\psi_l\rangle
\]

by a complete four-layer MPS contraction.

On `B_sites`, contract bra replica 1 with ket replica 1 and bra replica 2 with
ket replica 2. On `A_sites`, contract bra replica 1 with ket replica 2 and bra
replica 2 with ket replica 1. Keep all virtual-link layers independent and
contract at full stored bond dimension along the MPS order.

Transform into the orthonormal basis:

\[
\widetilde Q_{ab;pq}
=\sum_{i,k,j,l}
\overline{B_{ia}}\,
\overline{B_{kb}}\,
Q_{ik;jl}
B_{jp}B_{lq}.
\]

The \(Q\) and \(\widetilde Q\) arrays are intermediate data and are not
canonical outputs.

## Stage 7: deterministic sequential MES search

Use the following declared baseline settings unless the user explicitly
requests and records different settings:

```text
optimizer = deterministic_projected_gradient
maxiter = 5000
grad_tol = 1e-9
objective_tol = 1e-12
step0 = 0.25
armijo = 1e-4
backtrack = 0.5
min_step = 1e-12
```

For each cut, find \(M\) columns sequentially. At column \(a\), minimize in the
orthogonal complement of earlier columns

\[
S_2(c)=-\log P(c),
\]

with

\[
P(c)=\operatorname{real}\left[
\sum_{r,s,t,u}
\bar c_r\bar c_s
\widetilde Q_{rs;tu}
c_t c_u
\right].
\]

Choose the initial vector as the lowest-index coefficient-basis vector with a
nonzero projection into the current complement, then normalize the projection.
Use projected gradients and deterministic Armijo backtracking.

Fix each column's phase using its largest-magnitude coefficient, choosing the
lowest coefficient index on a tie, and make that coefficient positive real.
Stable-sort columns by

```text
(S2, phase_fixed_coefficient_real_imag_sequence)
```

Record purity, entropy, phase-fixing index, sorting key, iteration count,
convergence diagnostics, and all optimizer settings. Do not retain only a
preferred MES column.

## Stage 8: overlap phase convention

Construct

\[
X_{21}=U_2^\dagger U_1,\qquad
X_{23}=U_2^\dagger U_3,\qquad
X_{31}=U_3^\dagger U_1.
\]

Define

\[
\operatorname{phase}(z)=
\begin{cases}
0,&z=0,\\
\arg(z),&z\ne0.
\end{cases}
\]

For any overlap matrix \(X\), first set

\[
(D_R)_{jj}=e^{-i\operatorname{phase}(X_{1j})},
\qquad Y=XD_R,
\]

then set

\[
(D_L)_{ii}=e^{-i\operatorname{phase}(Y_{i1})},
\qquad \mathcal R(X)=D_LY.
\]

The order is first row, then first column. Record both phase vectors.

## Stage 9: Modular-S matrix

Compute exactly one direct convention-fixed matrix:

\[
S=
\left\{\mathcal R(U_2^\dagger U_1)\right\}^{-1}
\mathcal R(U_2^\dagger U_3)
\mathcal R(U_3^\dagger U_1).
\]

Implement the inverse action as a linear solve:

```julia
S = R21 \ (R23 * R31)
```

where `R21`, `R23`, and `R31` apply the convention above. Report conditioning
and finite-value diagnostics. Do not replace the solve with a pseudoinverse
without a separately reviewed method change.

## Stage 10: transactional output

Extend the base JSON with exactly one top-level `modular_s_analysis` object. It
records:

- source run and schema versions;
- ordered input HDF5 positions and physical energies;
- repository-root-relative generated-source path;
- cuts, windings, formula roles, and conventions;
- optimizer settings and convergence diagnostics;
- overlap phase vectors;
- Cholesky, orthonormality, conditioning, and final linear-solve diagnostics;
- real and imaginary arrays for \(S\);
- HDF5 object names;
- extension execution timings (the base result already contains the resource
  profile identifier and backend);
- execution terminal state; and
- output validation results.

The complete sidecar must validate against
`lattice_numerics/library/dmrg/schemas/dmrg-modular-s-result-v1.schema.json`.
Validation against the base result schema alone is not sufficient for a
Modular-S result.

Extend the base HDF5 with exactly:

- `modular_s/S_real`; and
- `modular_s/S_imag`.

They must have identical shape and combine elementwise to the JSON matrix.
Keep Gram matrices, Cholesky factors, SWAP kernels, and MES matrices out of the
canonical result.

Write a temporary HDF5/JSON pair on the same filesystem as the canonical pair.
Read back schemas, selected positions, matrix shapes, finite values, and
elementwise HDF5/JSON equality. Preserve a recoverable copy of the prior pair
until both replacements validate. Restore the prior pair if any replacement or
readback step fails.

Record an `output` workflow event only after successful readback.

## Completion semantics

Completion requires:

- a passed smoke run for the current generated source and settings;
- production terminal success;
- all required stages in order;
- validated input-state and geometry mappings;
- successful declared Cholesky and linear solves;
- convergence diagnostics for every MES column;
- two consistent HDF5 matrix arrays;
- one consistent JSON `modular_s_analysis`; and
- successful rollback-safe replacement and readback.

The final report must state finite-system, finite-`Dmax`, subspace-selection,
optimizer, and conditioning limitations. Failure, timeout, missing capacity, or
ill-conditioned input remains an explicit nonterminal or unresolved result,
not a scientific refutation.
