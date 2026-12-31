# ED vector and measurement operations

The [common research role](README.md#research-role) and [ED research notes](ed-research.md)
explain scientific choices. These notes describe existing callable operations,
not a mandatory pipeline.

[Exact diagonalization](../../../docs/numerics/solvers.md) · [Testset 1](../../../examples/testset-1/README.md) · [Python reference](README.md#operations)

<details>
<summary><strong>Prepare and retain eigenstates</strong></summary>

## Physical inputs and ordinary arrays

Use modules under `autotqft.numerical`. Inspect `help` on
the operation you need. Select columns with ordinary slicing and form explicit
coherent combinations with ordinary coefficients. Energy differences, plots,
fits and further analyses can be ordinary numerical scripts over saved results;
their assumptions and uncertainty remain part of the analysis.

## Retaining states and small result records

Use the existing output converter for selected observations, including physical
factor tuples, NumPy diagnostics and complex matrices. After
`energies, columns, diagnostic = ed.solve(action, count)` on `H.basis` with
physical row `indices`, retain the small record even when no pair converged:

```python
import json
from pathlib import Path
from autotqft.numerical import records, vectors

if columns.shape[1]:
    vectors.save('states.npz', columns, H.basis, indices=indices)
summary = {
    'energies': energies,
    'diagnostic': diagnostic,
    'physical_factors': H.basis.factors,
    'gram': columns.conj().T @ columns,
}
text = json.dumps(records.json_values(summary), allow_nan=False, indent=2)
with Path('spectrum.json').open('x') as stream:
    stream.write(text + '\n')
```

The returned column count can be smaller than requested, including zero.
An empty return has diagnostics but no state archive; it does not establish
an empty physical sector or an absence of low-energy states. Use the actual
return and progress to decide subsequent work, without restarting completed
sectors merely because a later sector or output step failed.

Use fresh names for subsequent calculations or recovery. Retain this small
solve record before optional custom analyses that may fail. Large states stay
in their native files. Do not pass heterogeneous records to NumPy type
inference or silently stringify unsupported objects; the common converter
dispatches containers before scalars and preserves explicit nonfinite diagnostics.
If a later output or analysis fails, inspect the files actually retained and
reload available states to recover the quantities they support without another
solve. A saved subset cannot recover unretained levels, iteration history or
the original full spectrum. Preserve that limitation and the original failed
command separately from the scientific quality of the retained states.

</details>

<details>
<summary><strong>Measure a local operator</strong></summary>

## Local observable arithmetic

Reuse the local operators in the interpreted physical input when they express
the requested measurement. For a finite local space:

```python
import numpy as np

local = model.spaces[model.assignment[site_index]]
matrix = np.asarray(local.matrix(operator_id), dtype=np.complex128)
```

This preserves the declared local basis and amplitudes. It is a local matrix,
not a many-body action: boundary winding and fermionic grading still belong to
the physical operator construction. A Hermitian probe expressed in the lattice
contract can use the existing `Hamiltonian` action and ordinary contractions;
no eigensolve is needed to measure it on retained columns.

For new numerical formulas, convert integer labels **before** floating
arithmetic. For example, a bosonic annihilation amplitude can use:

```python
from autotqft.numerical.precision import double_array

n = double_array(occupations, 'occupation values', real=True)
amplitudes = np.sqrt(n)
```

Keep the original integer labels for indexing. NumPy can evaluate `sqrt` on
small integer arrays in half or single precision; later multiplication by
double-precision states, or casting the result, cannot restore those digits.
The same boundary applies to intermediate products and other floating
functions. Validate new measurement code against appropriate small references
or independently computable identities before interpreting its output.

</details>

<details>
<summary><strong>Resolve translations and momenta</strong></summary>

## Translation analysis of retained columns

First establish the physical translation symmetry, including boundary and charge
conditions. `H.translations(axes, **selection)` checks ordinary translation of H
and the selected support; magnetic or gauge-compensated translations need their
actual physical action. A periodic geometry alone is insufficient.

`vectors.permute(V, basis, order, indices=rows)` applies an explicit active
factor permutation, including fermionic signs. Output factor j receives input
factor `order[j]`; return values include the image's physical row indices. Use
those indices in `vectors.project(V, images, basis, indices=rows,
image_indices=image_rows)`. It returns the raw overlap, Gram matrices and direct
distance of each image from span(V), without assigning symmetry labels. This
tests closure of the selected frame, not whether each column is an eigenray.
Interpret a projected matrix as a representation only in an orthonormal frame
and with its closure error accounted for; a general V-dagger-T-V is not one.

For a proposed integer k on a cycle of length L, compute the direct physical
residual `norm(Tv - exp(2j*pi*k/L)*v) / norm(v)`, after aligning physical row
coordinates. Do not replace the allowed phase by an expectation value's modulus
or accept a rounded phase while this residual is large. For a closed degenerate
frame, standard small-matrix linear algebra can resolve symmetry eigenrays;
check every relevant generator on the resulting physical columns. Check H as
well: rotating distinct-energy states or projecting an inaccurate state can
produce symmetry eigenrays that are not the claimed energy eigenstates.

When an ordinary translation space is already available, its existing momentum
coordinates also project retained columns without a solve:

```python
action, coordinates = space.sector(k)
# V must use exactly coordinates.indices in the same physical order.
components = coordinates.expand(coordinates.compress(V))
weights = np.sum(abs(components)**2, axis=0) / np.sum(abs(V)**2, axis=0)
```

The components are unnormalized. Do not normalize a zero or unresolved tiny
component, and recheck the accuracy of any normalized ray used for science.
Projection can amplify an inaccurate component. Reuse existing coordinates when
appropriate; constructing a whole translation space is not required just to
inspect a few retained rays. Finite-group projection with an independently
checked physical action is another ordinary research calculation. Neither route
certifies all energy levels, finds irreducible components absent from the input,
or requires automatic window expansion. Preserve revised labels and their
diagnostics in the report consumed downstream rather than continuing to cite
superseded phase guesses.

## Composing an independently qualified action with momentum coordinates

For the structured Hamiltonian, `space.sector(k)` already constructs a direct
matrix-free momentum action. Its optional compiled path combines repeated small
local supports without dropping small coefficients; it does not build a many-body
matrix or change the selected states, symmetry proof or eigensolver.

A separately qualified `LinearOperator` A can instead use the same coordinates
through SciPy's existing composition. A must act on exactly `coordinates.indices`
in that order and represent the same translation-invariant physical operator:

```python
from scipy.sparse.linalg import LinearOperator

Q = LinearOperator((len(coordinates.indices), len(coordinates.sizes)),
    dtype=coordinates.amplitudes.dtype,
    matvec=lambda x: coordinates.expand(x.reshape(-1, 1)).ravel(),
    rmatvec=lambda x: coordinates.compress(x.reshape(-1, 1)).ravel(),
    matmat=coordinates.expand, rmatmat=coordinates.compress)
momentum_action = Q.H @ A @ Q
```

This composition expands each trial vector into the selected physical support.
Compare its complete construction/solve cost with the direct action. Check new
actions on independent small controls and receive resulting eigenvectors with
the physical action; coordinates do not validate an arbitrary replacement A.
Choosing which momentum blocks or levels answer the question remains research,
not a requirement to complete every block.

</details>

<details>
<summary><strong>Compute entropy and MES overlaps</strong></summary>

## Entropy

Select integer `region` positions with `basis.indices(physical_factors)` from
physical `(cell, site_name)` labels, using the basis saved with these vectors.
These positions differ from the many-body support rows passed as `indices`.
See the [physical-coordinate notes](entanglement.md#physical-coordinates-in-numerical-calls)
for rearranged states and geometric interpretation.

`vectors.entropy` returns a `states` list with both `entropy_nats` and
`renyi2_nats` in each item, from the same Schmidt calculation. Select a result
field; this ED operation has no `n` argument.

ED Schmidt entropy uses SciPy's native LAPACK `gesdd`, retrying `gesvd` only on
nonconvergence. Both failures remain an error; neither path changes the input
state, double precision or normalization criterion. This is a numerical default,
not another research setting.

## MES frames and cross-cut overlaps

`mes.minimize_entropy(..., n=2)` is the default Renyi-2 search.
Use `n=1` for an explicitly chosen von Neumann search. Both use SciPy
optimization; S1 contracts a native SVD derivative on the actual physical
Schmidt blocks and does not use the quartic purity cache. `contraction='cached'`
therefore belongs only to S2. This is different from `vectors.entropy`, which
measures both entropies of a fixed supplied ray.

An ED MES result retains an ordinary orthonormal `frame` array on the supplied
physical basis/support and complex candidate `coordinates`. Form selected rays
as `result['frame'] @ result['coordinates'][:, selected]`. The frame changes
coordinates within the supplied span; it does not orthogonalize the MES rays.
Their finite mutual overlaps remain measured observations. Save the frame with
`vectors.save` and the small coordinate array with NumPy when needed. No producer
or special MES archive is required. This avoids unstable inverse coefficients
on nearly dependent input columns; `input_frame_condition_number` reports that
input conditioning separately. Include the returned frame in retained memory.
For another optimization using these coordinates as starts, supply this returned
frame as the input columns. Two independently prepared frames need their actual
cross overlap: compute overlaps of the physical rays, or use
`C_left.conj().T @ (Q_left.conj().T @ Q_right) @ C_right` when both frames have
the same physical support. Equal dimensions or self-Gram matrices do not make
the middle factor the identity; `vectors.overlap` also handles distinct supports.

Physical regions, supported entropy/modular routes and cut comparison are
described in the [entanglement notes](entanglement.md). The selected solver
and measurement workspace are described in [resource requirements](resource-requirements.md).

</details>
