# Perturbed spatial rotation and numerical action granularity

Frozen receiving source `fc4d8f54` passes a new finite physical-action
qualification and a separate matrix-free dispatch experiment. No numerical
algorithm or dispatch default changes in this increment. General numerical
release, useful thicker-region TEE and adiabatic modular-path qualification
remain open.

## Physical rotation and independent coordinates

The four square-torus inputs and retained arrays come from the
[perturbed-entanglement qualification](perturbed-entanglement-and-mes-direction-2026-09-12.md).
They have eight edge spins, dimension 256, interaction coefficients one,
`hx = 0, 1/20, 1/5, 4/5` and `hz = 3 hx / 5`. The actual geometry uses reversed
axis and factor order. No new ED or complete reference diagonalization is
performed. The existing complete QuSpin references retain their original
full-eigenbasis accuracy checks and source bindings.

The physical operation rotates vertices by `(x,y) -> (-y,x)`. A horizontal
edge becomes a vertical edge at `(-y,x)`; a vertical edge becomes the
unoriented horizontal edge at `(-y-1,x)`, with coordinates taken modulo two.
Thus the oriented cycle action is `[[0,-1],[1,0]]`. The generic physical-action
consumer receives a factor permutation derived from the actual edge positions.
Independently, the reference pushes occupied bits between integer-coordinate
sites in QuSpin's full basis. Every native local Z coordinate is checked when
joining the two factor orders.

The independent Hamiltonian commutes with that permutation, with zero
entrywise discrepancy. The action on all sixteen selected physical columns
is elementwise equal in the two implementations. Projection into each
retained four-dimensional span agrees with its complete-reference subspace
within `5.89e-15`; maximum leakage is `3.97e-12`. Twelve independent complex
frame rotations preserve covariance. Four deliberately incorrect local swaps
fail the subspace checks, and four additional phase controls preserve the
supplied physical phase rather than silently choosing a framing.

The relation between cylindrical MES and modular transformations is described
by [Zhang et al.](https://arxiv.org/html/1111.2342v2), including its physical
ground-span and cut assumptions. Here the tested object is the literal finite
spatial rotation, without an extra phase. Its numerical projection alone does
not establish thermodynamic modular data or determine T.

## Finite MES overlap is visible in the measured matrix

Both available cylindrical MES bases are examined at each of the first three
fields. All six measured bases retain their original nonorthogonality and
direction-error information. Raw sesquilinear rotation overlaps agree with
the independent QuSpin action within `2e-14`; no orthogonalization or anyon
label assignment is performed.

| hx | First-four bandwidth | Exterior gap | Largest deviation of MES rotation magnitudes from 1/2 |
| --- | ---: | ---: | ---: |
| 0 | 1.15e-14 | 4.000000 | 5.94e-11 |
| 1/20 | 0.010662 | 3.717578 | 0.000886 |
| 1/5 | 0.178256 | 2.910847 | 0.022252 |
| 4/5 | 3.032995 | 0.819761 | No retained complete cylindrical MES basis |

At all four fields the projected rotation has trace two and its square agrees
with the identity within `5.51e-15`. Those properties survive even in the last
case, where the four-state bandwidth is large and the cylindrical searches
provide no complete MES basis. They therefore cannot identify a topological
phase on their own. Size, gap, state and cut evidence remain necessary.

The four-case action assessment takes 0.21 seconds and peaks at 223 MB,
excluding the earlier ED/reference work. All 88 bound source files remain
unchanged. Evidence is in `perturbed-rotation-v1`, its retained success/failure
probes and `perturbed_rotation_control_v1.py` under the external numerical
release work root.

## Measured thread granularity

An independent dispatch probe uses the actual weak-field Hamiltonian at
2-by-3, 2-by-4 and 3-by-3, with one, two and eight input columns. It compares
the current 2-MiB minimum task payload with 512-KiB and 128-KiB alternatives,
under the same four-thread allocation. Three randomized variant orders and
five actions per order give 405 fixed-input action comparisons; every result
is elementwise identical. All physical arrays remain double precision.

On the shared host, a single 3-by-3 vector takes a median 19.39 ms under the
current one-worker choice and 31.35 ms with four workers. Two columns at
2-by-4 improve from 15.13 ms with one worker to 8.95 ms with two; eight columns
at 3-by-3 already use four workers and take approximately 39 ms in all variants.
Small 2-by-3 calls also show a regression when the finest setting starts an
additional worker.

The lower global thresholds are not adopted. Allocation of four CPU threads
does not imply that every narrow action benefits from four concurrent tasks.
The measurements support retaining the current single-vector behavior and
investigating multiple-column dispatch with other inputs and complete solver
costs before a policy change. They do not establish a universal speed ordering
or machine-specific core policy. Evidence is
`matrix-action-granularity-probe-v1/report.json`; its source input is unchanged.
