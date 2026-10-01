# MES, physical modular actions and interpretation

`mes` takes one region and explicit `mes_options` (`starts`, `seed`, optionally
`tolerance` and `max_iterations`). It searches Renyi-2 minima in one chosen
span and retains every attempt, isolated minimum and assembled candidate basis.
Inspect stationarity, curvature, repeat discovery and ambiguity, then change
search effort or cut when justified. A flat minimum manifold is unresolved;
one candidate basis does not prove exhaustive search or complete ground coverage.
Distinct isolated minima can have finite overlap. Inspect the retained Gram
matrix and singular values; do not orthogonalize the minima to make them pass.
Shallow minima also require direction precision: inspect `direction_error_estimate`
and each basis's independence margin. If stationarity limits a resolved curved
minimum, a tighter `mes_options.tolerance` on the same retained span and cut can
help. A direct/cached purity discrepancy instead concerns measurement
calculation, and a flat direction need not have an isolated minimum. Additional
independent starts address missing basins; keep earlier attempts when changing
search settings.
For an individual minimum's other measurements, select its single normalized
coefficient column. More minima than the span dimension retain multiple possible
bases, which require further physical and search evidence.
On a torus, retain the oriented primitive `boundary_cycle` for that physical cut.

`modular_s` consumes two or three retained `mes_bases`, each identified by
`measurement`, `basis_index` and complete `column_order`. They must refer to
the same physical source prefix and span. Current and bound historical MES
records are reusable. The first two cycles have oriented intersection +1. Two cuts
retain the raw and phase-fixed finite overlap, label/anchor ambiguity and unset
S; this is already useful conditional information. The three-cut route also
requires the third cycle to be their sum and each first column to be an Abelian
MES. It can return a conditional S estimate without identifying a vacuum.
Both routes retain their assumptions and measurement dependencies. A third cut
is not a prerequisite for every finite modular observation. Different branches require
separate analysis, not silently choosing the preferred matrix.
Measurements from earlier studies use their registered
`history/sNNNN/measurements/mNNNN.json` resource. The original physical frame,
prefix, basis choice and bytes remain bound; new ED or MES optimization is not
required merely to derive another observation from those same results.
Saved MPS coefficient and Gram matrices suffice for this overlap analysis,
including text-only history. Physical-action projection still needs the states.
For `modular_s`, `overlap_tolerance` (default `1e-7`) describes the finite
MES Gram-defect diagnostic. Source normalization/rank, phase anchors and
overlap solves retain their numerical defaults independently. Changing this
diagnostic changes neither the physical matrices nor their input validity;
it is not a physical error bound or a criterion for topological order.
Finite MES overlap produces a labelled finite estimate, with the original Gram
matrices, overlap conditioning and modular consistency errors. A poorly
conditioned overlap inversion is unresolved. Size/cut stability remains necessary
before interpreting that estimate as modular data.

`mapping_class` projects an explicitly supplied physical `action`: an ordered
list of factor permutations or parity-even unitary matrices on selected factors.
Steps act on ket columns in their listed order. In `factor_permutation`,
destination factor `i` receives source factor `order[i]`. Invert a geometric
old-to-new site map before supplying this array; otherwise it applies the
inverse permutation. The projected matrix is `V† A V`. Read the returned
`action_convention` and relate that actual action to the oriented cycles;
historical results without the field retain their original implementation and
convention evidence. Endpoint actions in `transport` use the same convention.
Declare `mapping_class` (including an explicit composite word when appropriate),
the integer `cycle_action` and `framing`.
One optional retained `mes_bases` selection reports the action in that MES
frame, including its finite Gram defect. This works for any supplied physical
action; it does not require a generator-decomposition hypothesis.
Gate matrices and physical states use the same graded factor order. Explicit
gate supports use increasing `factor_indices`; native MPS gates also require
contiguous supports. Reordering gate indices requires changing the matrix's
tensor coordinates as well; this is different from specifying a region set. Full
product-space frames support parity-even local
unitaries and permutations; compressed frames currently support permutations.
Inspect the MES Gram defect, actual leakage outside its span and raw overlap unitarity
separately. An SVD defines the span for the leakage diagnostic only; it does not
orthogonalize the reported minima or repair their raw matrix. A label does not prove
that the circuit realizes that mapping class. Phases are preserved; ordinary
overlaps and S alone do not determine T.
For an action physically justified as U*S^-1, `generator_product: 'U*S^-1'`
with exactly one retained `mes_bases` selection evaluates V† A V in that same
MES frame. It retains every possible vacuum-anchor decomposition and the
diagonal-U/positive-vacuum-row assumptions. Relative twist candidates leave the
common phase, framing, anyon labels and physical vacuum unresolved; top-level
S/T stay unset. Failed finite-frame checks remain diagnostic decompositions.
For a physically justified direct S action, `generator_product: 'S'` instead
fixes the same MES phases and one common action phase from each possible
positive vacuum row. It retains complete complex S and conditional dimension
candidates, with all original defects and vacuum choices. It supplies no
relative T or spins. These interpretations and raw actions share the existing
measurement, refinement, cross-size and separate target-comparison routes.
Establish the action direction explicitly: an overlap with the transformed
frame on the bra side uses the inverse ket action. Do not silently replace a
rotation by its inverse to match an expected matrix.

When physical evidence identifies a vacuum convention for an extracted modular
measurement, supply `modular_interpretations` to `analyze`: each entry names
`measurement`, its zero-based `vacuum_column`, and a `reason` explaining the
physical basis, action and vacuum identification. The tool delivers that
measurement's complex S, available relative twists and S-derived dimensions
in the frozen analysis. It neither refits the matrix nor upgrades its original
quality. Historical measurement IDs are accepted without reloading states.
Leave an unresolved vacuum unselected and explain the remaining alternatives;
do not choose by resemblance to an expected category. A direct S or three-cut
S measurement supplies no relative T. Raw candidate records keep all branches
and their diagnostics even when the analysis supports a particular branch.

