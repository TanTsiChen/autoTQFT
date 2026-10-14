# ED vector and measurement operations

The [common research role](README.md#research-role) and [ED research notes](ed-research.md)
explain scientific choices. These notes describe existing callable operations,
not a mandatory pipeline.

## Physical inputs and ordinary arrays

Use modules under `autotqft.numerical`. Inspect `help` on
the operation you need. Select columns with ordinary slicing and form explicit
coherent combinations with ordinary coefficients. Energy differences, plots,
fits and further analyses can be ordinary numerical scripts over saved results;
their assumptions and uncertainty remain part of the analysis.

## Entropy

`vectors.entropy` returns a `states` list with both `entropy_nats` and
`renyi2_nats` in each item, from the same Schmidt calculation. Select a result
field; this ED operation has no `n` argument.

ED Schmidt entropy uses SciPy's native LAPACK `gesdd`, retrying `gesvd` only on
nonconvergence. Both failures remain an error; neither path changes the input
state, double precision or normalization criterion. This is a numerical default,
not another research setting.

## MES frames and cross-cut overlaps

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
