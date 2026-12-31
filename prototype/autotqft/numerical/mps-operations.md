# Native finite-MPS operations

Use these notes when preparing or measuring native finite MPS. The calling
question and [common research role](README.md#research-role) own scientific
choices. Numerical defaults and native argument meanings remain with each
operation; memory planning is described in [resource requirements](resource-requirements.md).

[DMRG](../../../docs/numerics/dmrg.md) · [Modular data](../../../docs/numerics/modular-data.md) · [Python reference](README.md#operations)

<details>
<summary><strong>Prepare, optimize and retain MPS</strong></summary>

## Physical model and initial state

DMRG constructs its input with `hamiltonian.mpo(model, charges=..., moduli=...)`.
It shares physical interpretation, Hermiticity and declared-charge checks with
ED, but does not instantiate an ED Hamiltonian or run its global realness proof.
TeNPy builds the MPO first. If its tensor buffers are complex with exactly zero
imaginary parts, native block conversion stores them as float64. Genuine complex
entries are retained even when small; source-evaluation residue is handled once
at the input boundary, not by a second tolerance on MPO tensors. A real physical
operator can have a complex MPO representation, so taking each tensor's real
part is not a general conversion. Read the returned `model.H_MPO.dtype` for its
actual arithmetic and storage. No MPO-to-dense conversion occurs in production.

The returned `model.lat` carries the already ordered native sites. Physical
geometry and regions come from the input contract's `geometry` and
`ProductBasis`, not this `TrivialLattice`. Periodic physical couplings remain
in the finite MPO; open tensor-chain ends do not imply open physical boundaries.
The carrier's artificial unit cell has no physical ring width. Independently
constructed native lattice models can also be passed directly to `mps.solve`.

For a cold DMRG start, native `MPS.from_product_state` uses the constructed
MPO's ordered sites. Choose its `dtype` independently: `float64` for a real
trial state or `complex128` to allow complex tensors, including with a real MPO.
At fixed bond dimension these trial spaces can have different variational
accuracy. A real start with real updates also cannot reveal a nonzero expectation
of a purely imaginary Hermitian observable; that zero alone does not exclude
symmetry breaking. Consider the representation when the observed preparation
or physical question warrants it, without making complex starts compulsory.
This choice does not change the Hamiltonian or its real storage, and
`mps.solve` preserves the supplied trial dtype or promotes it when needed.
The chosen local digits determine the physical
charge sector; native `chargeL` only sets a virtual-boundary convention. For an
explicit alternative seed, `MPS.perturb` accepts a finite `N_steps` and a
`trunc_params.chi_max` ceiling without requiring that bond to be reached. It
acts in place; use a copy when retaining the source. With `close_1=False`, native
code selects real or complex random gates from the MPS dtype and canonicalizes
afterwards. These are available operations, not mandatory research stages or a
fixed initialization recipe. A useful retained MPS can pass directly to
`mps.solve`, which works on its own copy and does not randomize it. Native sweep
stability still needs comparison with the physical energy and relevant evidence.

For a product of normalized, internally entangled finite blocks, native
`MPS.from_product_mps_covering(blocks, index_map, bc='finite')` combines the blocks
at their specified positions in the current tensor chain. Prepare native copies
with `canonical_form()` first; in TeNPy 1.1.1, form conversion alone can leave
charge-leg ordering incompatible when blocks occupy nonadjacent sites.
Each block's sites must already follow its increasing target positions. If
reordering is needed, use the existing [explicit reorder operation](#regional-entropy-and-rearrangement)
with selected truncation parameters and retain its diagnostics, then supply the
sorted positions. Do not rely on this constructor's implicit permutation:
TeNPy 1.1.1 can map an unsorted block incorrectly, and that path does not expose
truncation controls. No new constructor is needed.

At interleaved positions, this constructor combines **ordinary tensor
amplitudes**; it does not insert exchange signs between fermionic blocks. If
the intended state is a product of block-ordered fermionic creation operators,
first cover adjacent ranges in that block order, then apply the existing
explicit graded reorder to the combined MPS and its physical `ProductBasis`.
Use the returned basis for subsequent measurements. This distinction also
matters when each block has even particle number: occupied modes within two
interleaved blocks can still cross. It is a coordinate convention, not a new
initialization requirement or a defect in the native amplitude-product operation.

Do not concatenate raw `_B` buffers and relabel their forms: subsequent
canonicalization normalizes the represented ray but does not restore a different
intended ray. Check a newly constructed representation against its intended
small-block amplitudes.

## Solve progress and retained states

`mps.solve(..., observer=..., stop_requested=...)` exposes native local-update
and sweep progress. An optional zero-argument stop callback is checked at native
sweep boundaries and returns the current prepared state normally, after native
cleanup. A command can use `stop_requested=lambda: Path('stop').exists()` so the
researcher can request a scientific stop and retain that MPS. Save the returned
state using `mps.save`; its `stopped_by_request` diagnostic does not establish
convergence. This differs from C's process termination. Neither memory forecasts
nor walltime automatically create such a request.

Native calls can also mutate their option dictionaries. For example, `perturb`
adds native configuration and truncation objects, so retain the plain requested
settings separately when writing a JSON research record:

```python
from copy import deepcopy

requested = {'N_steps': steps, 'trunc_params': {'chi_max': initial_bond}}
initial.perturb(deepcopy(requested), close_1=False)
# `requested` still contains the original plain settings for the record.
```

Save a completed MPS with `mps.save`. A later report/JSON error can be repaired
using that state; it does not require another DMRG solve.

The returned diagnostics are native Python/NumPy data, not already a JSON
record. Valid diagnostics can include `max_hours=inf` and an undefined first
`Delta_E=NaN`. For selected small records, use the explicit output conversion:

```python
import json
from autotqft.numerical.records import json_values

text = json.dumps(json_values(diagnostics), allow_nan=False)
```

Finite values are unchanged; complex components remain explicit and nonfinite
diagnostics become the strings `"NaN"`, `"Infinity"` or `"-Infinity"`.
Native integer mapping keys such as `chi_list` sweep numbers use their decimal
JSON spelling; colliding keys are rejected instead of dropping an entry.
This does not make them finite measurements or convergence evidence. Unsupported
native objects must be recorded through their own meaningful fields; they are
not silently stringified. Keep wavefunctions/MPS in their binary state files.

A retained MPS restarts the variational state, not the previous engine's
environments or adaptive settings. Each `mps.solve` constructs a new native
engine. In TeNPy 1.1.1, local Lanczos `P_tol` defaults to `1e-14`; native DMRG
can update it from the measured truncation error after a sweep. The returned
`diagnostics['options']` contains the effective settings at return, not their
history within the run. When investigating continuation cost or accuracy,
distinguish this reset from changing `N_max`
or bond dimension. Explicit native settings remain available; iteration-cap
hits or elapsed time alone do not establish which precision is adequate.

`mps.solve` and `mps.load` finish with one native
`canonical_form()`, using its defaults `renormalize=True` and `cutoff=0`. This prepares
the same variational ray for a group of measurements; it does not add DMRG sweeps
or certify convergence. Reuse the returned native MPS for entropy, local
observables and other measurements. For independently constructed or modified
native tensors, call the same native method once before measurement. Form tags
alone are not evidence of accurate Schmidt data. Read-only measurement does not
repeat preparation; operations such as rearrangement prepare their
changed working state when needed. Saving only serializes the supplied state.
Preparation normalizes the tensor representation and retains the same physical
ray; native `state.norm` metadata is unchanged. It modifies the in-memory object,
not its file; use a native copy when the caller also needs the original representation.

</details>

<details>
<summary><strong>Measure local operators and target excited states</strong></summary>

## Local operators and correlations

Native `MPS.expectation_value` and `MPS.correlation_function` take registered
operator names or `tenpy.linalg.np_conserved.Array` objects, not plain NumPy
matrices or lists of those matrices. The generic sites from `hamiltonian.mpo`
do not promise names such as `N` or `Sz`; compiler names such as `op0` have no
fixed physical meaning. Inspect an existing operator or register the intended
one using native `Site.add_op`, which already owns dense-to-native conversion.

Obtain the local matrix in double precision from the physical input or a
checked formula, as in [local observable arithmetic](ed-operations.md#local-observable-arithmetic).
Match it to the actual retained `ProductBasis` and site index, including after
rearrangement. For an even, charge-homogeneous local observable whose `matrix`
is already in that site's current physical basis:

```python
site = state.sites[site_index]
site.add_op('measured_local', matrix, need_JW=False, permute_dense=False)
value = state.expectation_value('measured_local', sites=[site_index])[0]
# site.get_op('measured_local') is the corresponding native array.
```

Choose a fresh descriptive name once, then reuse it for later measurements.
For measurements on several sites, register the applicable matrix at each
site. Native charge checks still apply: an operator mixing different charge
changes may need its separate homogeneous components. For new odd fermionic
operators use the appropriate `need_JW=True`; native correlations then supply
their Jordan-Wigner strings. The JW-complete compiled terms used by
`mps_moments` have a different, already-expanded convention.

Registration changes the available site operators, not the MPS tensors. These
measurements use the prepared state without another solve or canonicalization;
native `MPS.expectation_value` reports a normalized-ray expectation, ignoring
stored `state.norm`. A measurement argument error can be repaired against the
saved state without repeating its DMRG preparation.

## Candidate spaces and excited-state searches

`mps.solve(..., orthogonal_to=references)` uses TeNPy's native projected search.
The references are the actual supplied rays. A stable constrained minimum can
be orthogonal to an inaccurate reference yet have a substantial physical
Hamiltonian residual. Refining the reference and then reusing the candidate
as initialization is available without a new search API. Independent seeds,
native mixer settings and physically motivated candidate transformations are
other choices when the observations justify them; none establishes coverage
by itself. A useful transformed ray need not come from a symmetry, but its
energy must be measured with the same physical Hamiltonian.

Keep candidate dependence, state accuracy and low-energy coverage distinct.
Use native overlaps for the Gram matrix and native `MPOEnvironment` for cross
energies with the complete operator explicitly represented
(`model.H_MPO.explicit_plus_hc=False`, as returned by `hamiltonian.mpo`).
TeNPy's implicit Hermitian-conjugate shortcut is for expectations, not arbitrary
cross matrix elements. Its `full_contraction` **omits** stored MPS norms,
whereas `MPS.overlap` includes them:

```python
from tenpy.networks.mpo import MPOEnvironment

Gij = bra.overlap(ket)
Hij = (bra.norm.conjugate() * ket.norm
       * MPOEnvironment(bra, model.H_MPO, ket).full_contraction(0))
```

For independent columns, `scipy.linalg.eigh(H, G)` gives Ritz values in that
span; dependent columns require selecting independent directions first. These
are variational values, not certified spectral indices or a physical gap.
Residual/variance evidence and changes under useful refinement help separate
an inaccurate ray from a missing low direction. Use small complete ED when
qualifying a search or constructed measurement. No fixed manifold rank,
mandatory variance calculation or universal physical threshold is implied.

</details>

<details>
<summary><strong>Check the energy variance</strong></summary>

## Optional energy variance

When a research question only needs selected matrix elements,
`mps_moments.product_matrix_elements(bra, mpo, ket, insertions, shift=E)`
returns each `coefficient_j * <bra|O_j (H-E)|ket>` in the supplied native
`TermList` order, including both stored MPS norms and tensor phases. The
insertions are selected ordered local products, with any JW strings already
included; they need not sum to H. Register operators as above. No adjoint is
applied automatically: a test ray `phi_j = O_j.dagger() @ bra` corresponds to
this matrix element. An empty product is identity.

This shares the complete physical H environment and product prefixes, without
constructing or truncating transformed MPS. Query its operation-specific
workspace with `mps_memory.product_matrix_elements_requirements(bra_or_path,
mpo, ket_or_path, insertions)`; account separately for other retained work.
Selected components can diagnose an inaccurate state, but small components
can miss a large residual in untested directions. They are not the full
variance or an accuracy certificate. Selection, any test-space Gram matrix
and physical interpretation belong to the research calculation. This optional
operation does not replace the full moments below or require a diagnostic
before every continuation.

Native `MPO.variance` measures an optional state-accuracy diagnostic. For a
large MPO and state bond, its double-MPO contraction can need substantially
more workspace than energy or the preceding solve. Small variance alone does
not establish a ground state, its spectral index or manifold completeness.

`mps_moments.variance` is an explicit alternative using cached native exterior
environments and local products. It does no truncation or state solve. Obtain
matching complete terms from the same MPO constructor; their charge splitting
and JW strings are already included:

```python
from autotqft.numerical import hamiltonian, mps, mps_moments

native, terms = hamiltonian.mpo(physical, charges=charges, moduli=moduli,
                              return_terms=True)
state, basis = mps.load(state_path)
result = mps_moments.variance(state, native.H_MPO, terms, observer=observe)
```

The caller supplies the same physical basis/conditions as the retained state.
An independently changed MPO requires matching terms; no second compilation
checks equality during measurement. The operation centers H using the measured
real energy, then returns raw complex energy/variance and finite-loop progress.
It neither clips roundoff nor turns a reference tolerance into a physical gate.
Prepare independently modified native tensors once, as above. Neither read-only
route repeats canonicalization or modifies the original state file.

Identical initial sequences of local factors share their exact partial
contraction. A branch retains only its completed input; the largest remaining
continuation is consumed iteratively. No intermediate state is truncated and
no Hamiltonian terms are omitted. `contracted_sites` counts the shared product
site contractions; `term_support_sites` gives the summed support lengths before
sharing. Neither count includes native exterior-environment construction.
Sharing saves repeated work but retains some branch inputs, so use the matching
memory query rather than an estimate recorded for a previous implementation.

The local-product route can reduce peak workspace at a cost in total time;
it is not automatically selected and does not replace native variance. Count
its retained state, MPOs, native environment caches and contraction workspace
with `mps_memory.local_variance_requirements(state_or_path, native.H_MPO, terms)`.
This metadata query covers that operation and, for a path, load preparation;
it does not include a completed solve or reserve the different native variance
route. Other work retained by a custom command needs separate accounting.
A small-state or one-bond measurement does not qualify arbitrary larger-bond
cost. The current controls and remaining cost/consumer scope are
tracked by [#153](https://github.com/TanTsiChen/autoTQFT/issues/153) and the
[shared-prefix qualification](../../../docs/reports/numerical-moment-prefix-2026-10-27.md).

For several candidate rays, `mps_moments.second_moment(bra, mpo, ket, terms,
shift=energy_shift)` measures the raw bilinear element of `(H-energy_shift)**2`
between the original MPS. It includes both stored norms, unlike normalized-ray
`variance`. Native `MPS.norm` is real; encode complex phases in the tensors
(public `mps_mes.combine` does this), not in complex norm metadata. This keeps
the overlap, Hamiltonian and second-moment matrices in the same convention.
Use one common real shift near the energies of interest. The method
reuses the same local-product contraction, without forming a coherent sum,
applying H to an MPS or truncating. Native `MPO.variance` remains an alternative
for an individual state; this pairwise route is not an automatic replacement.

Together with the overlap and Hamiltonian matrices, these second moments allow
full physical residuals of Ritz combinations to be evaluated in coefficient
space. A small residual of the projected eigenproblem does not measure leakage
outside that span. Function help gives the formula. Keep complex values and
`sum_abs_terms` as numerical diagnostics; no clipping, physical acceptance bar
or ground-space count is imposed. Ill-conditioned combinations can amplify
matrix-element error and still need suitable independent checks. Accuracy of
a selected span does not establish coverage of the lowest states.

Native contractions can leave small anti-Hermitian parts in measured G, H and
second-moment matrices. Requiring bitwise Hermiticity rejects valid rounded
observations. Preserve the raw matrices and report their anti-Hermitian defects
and numerical scales. If using the Hermitian part for a Hermitian eigensolve,
record that choice and its discrepancy; it does not establish measurement
accuracy or justify a substantial inconsistency. Hamiltonian-construction
checks and receiving measured matrices have different inputs and purposes.

Residual squares and exterior-leakage forms are **positive semidefinite**, not
strictly positive. An exact eigenray or invariant span legitimately gives zero.
This differs from the positive-definite Gram premise of an independent-column
generalized eigensolve. Subtraction can also leave a signed roundoff-scale
value. Retain it: do not assert strict positivity or unconditionally clip it.
If a raw squared value is negative, leave its real square-root display unset
and inspect the contraction and cancellation diagnostics. A substantial negative
value is an inconsistency to investigate, not a residual norm. Likewise a zero
splitting or reference variance leaves a relative comparison undefined; it must
not discard the absolute observations. An energy-centering change should not
turn an otherwise usable measurement into a failed scientific result.

Plan a chosen pair using
`mps_memory.local_second_moment_requirements(bra_or_path, mpo, ket_or_path, terms)`.
It accounts for both states and their actual charge blocks. Other states or
concurrent pairs retained by the caller need their actual combined occupation;
do not sum the workspaces of sequential matrix entries. These tools support
the subspace-accuracy investigation in [#328](https://github.com/TanTsiChen/autoTQFT/issues/328),
without qualifying a particular candidate manifold or requiring this diagnostic
for every study.

</details>

<details>
<summary><strong>Measure entropy and Schmidt spectra</strong></summary>

## Regional entropy and rearrangement

`region` contains integer positions in the retained `ProductBasis`.
`basis.factors` contains physical `(cell, site_name)` labels instead; convert a
physical selection with `region = basis.indices(physical_factors)`. After a
rearrangement, repeat the lookup on the returned basis. This is a coordinate
lookup, not a judgment of TEE/MES geometry; see the
[physical-coordinate notes](entanglement.md#physical-coordinates-in-numerical-calls).

`mps.entropy(psi, basis, region=...)` returns one `entropy_nats` and the actual
`method`; `n=1` selects von Neumann entropy, `n=2` selects Renyi-2. A nonzero
overall `psi.norm` cancels from this normalized-ray quantity. No entropy spectrum
or purity is computed implicitly. The default uses stored bond values where
applicable, otherwise native `segment` or `segment2` by comparing region and
boundary dimensions. These native contractions preserve charge blocks and add
no truncation. Select `method` explicitly when needed; this simple route choice
is not a memory estimate. For a planned command,
`mps_memory.entropy_requirements(state_or_path, basis, region=region, method=method)`
requires an explicit `method` (`bond`, `segment`, `segment2` or `swap`); it has
no automatic default. Pass the same selected method to `mps.entropy` and, for
`swap`, the same `trunc_params` to both calls.
Disconnected fermion modes retain their graded cut
through native swaps; ordinary tensor partial trace can describe a different
subsystem even at fixed particle number. Only the swap path accepts
`trunc_params` and returns rearrangement diagnostics. Its adjustable native
`chi_max` defaults to `max(psi.chi)`, the current chain's largest bond, including
when the dict is empty or only supplies another parameter. This uses the
supplied MPS, not a previous DMRG request or producer record. The chosen cap is
visible in the `mps_reorder_start` event and returned `rearrangement.trunc_params`.
To select another measurement cap, use
`mps.entropy(psi, basis, region=region, method='swap', trunc_params={'chi_max': measurement_chi})`.
An explicit `chi_max=None` removes that cap; other omitted settings keep their
native defaults. For no requested truncation, explicitly set `chi_max`,
`svd_min` and `trunc_cut` to `None` in that dict.

Use `help(mps)` for the shared DMRG/swap/compression truncation controls and
`help(mps.entropy)` for this operation's default and override. They retain
[TeNPy's parameter meanings](https://tenpy.readthedocs.io/en/v1.1.1/reference/tenpy.linalg.truncation.truncate.html).
The default cap is a starting setting, not an entropy accuracy claim: a new
chain ordering can require greater bond even for the same physical state.
Compare actual target measurements when refinement is useful, retaining their
settings and approximation diagnostics alongside the scalar entropy or finite
TEE combination. Discarded weight is not an entropy-error certificate. Physical
region selection, sufficiency of precision and interpretation remain caller
responsibilities; no automatic increase or physical acceptance threshold is added.

For subsequent native calculations on the rearranged state, use
`cut, ordered_basis, diagnostics = mps.prepare_cut(psi, basis, region=region, trunc_params=options)`.
The requested region moves to the prefix in its original internal order; the
complement also remains ordered. The returned native copy preserves site
operators and has its cut at `diagnostics['bond']`. Save it with the returned
physical basis. This explicit operation never substitutes the complement, so
independently prepared candidates use the same coordinates. Entropy's swap
route reuses this operation; direct regional entropy needs no such preparation.
For a general coordinate order use
`changed, ordered_basis, diagnostics = mps.reorder(psi, basis, order, trunc_params=options)`.
Plan that operation with
`mps_memory.reorder_requirements(state_or_path, order, trunc_params=options)`.
The estimate takes no `basis`; execution moves its physical labels with the
tensors. This differs from the entropy estimator, which does need `basis` for
its graded region/complement choice. The [planning call table](resource-requirements.md#measurement-planning-calls)
shows the selected-operation boundaries.
Output site `j` is input site `order[j]`; physical labels move with the tensors.
This is a passive coordinate change, not a physical symmetry action. Both
operations use the same native graded swaps, truncation controls and progress.
After actual exchanges they prepare the returned chain once with native
`canonical_form(cutoff=0)`, including when discarded weight is zero: a zero
Schmidt direction can otherwise make a later native gauge conversion divide by
zero. Identity order needs no additional preparation.

## Finite Schmidt spectra

For an actual chain-prefix cut of a prepared native MPS, use
`mps.schmidt_spectrum(psi, bond=bond)`. It reads the native Schmidt probabilities
and returns `entanglement_energies = -2*log(Schmidt values)` in nats, retaining
their bond order. An exact zero Schmidt value has infinite energy; a positive
value can retain finite energy even when its squared probability underflows.
Use the usual
`records.json_values` conversion for a strict-JSON diagnostic. This is an
explicit measurement, not an extra cost attached to ordinary entropy or DMRG.
For another physical subsystem, first use `prepare_cut` and retain its physical
basis, actual swap settings and truncation observations.

`physical_charges` sums native site charges on `range(bond)`, accounting for
tensor and outer-boundary charge offsets. Raw virtual charges from
`psi.entanglement_spectrum(by_charge=True)` may have a different origin after
a native charge-gauge change. The returned names and moduli retain native
units; for example a spin-half site's conserved `Sz` can be encoded as `2*Sz`.
With no conserved charges the labels have zero columns. Do not infer a missing
symmetry, momentum or topological sector from the virtual index or its order.

Finite-cylinder momentum resolution additionally needs the actual transverse
symmetry acting on the chosen Schmidt space, its compatibility with the cut,
and its action within degenerate levels. TeNPy's `compute_K` only accepts
infinite MPS; it is not a finite-state implementation. Charge-resolved spectra
remain usable without momentum labels. Spectral degeneracy, including that of
a conventional cat state, alone does not identify intrinsic order. Interpret
finite spectra with the prepared state's physical sector, geometry, numerical
quality and relevant competing explanations; this operation makes no phase verdict.

For an explicit permutation made of successive contiguous physical blocks,
`mps_symmetry.permuted_prefixes(psi, basis, blocks)` measures its partial action
at each block boundary. For example, `[(2,0,1), (5,3,4)]` shifts two three-site
groups; output position receives the listed input factor. Construct these lists
from actual physical coordinates. Arbitrary consecutive chain groups need not
be transverse rings. Blocks may stop before the end of the chain.

The iterator returns `bond`, `probabilities` and a native charge-block
`weighted_action = diag(s) @ L.conj().T @ T_prefix @ L @ diag(s)`, with left
Schmidt vectors L and values s in native bond order. It contracts native tensors
without changing the state, swapping sites, truncating, or dividing a measured
action by tiny Schmidt values. Fermionic grading follows the declared physical
basis. The trace gives the normalized partial-permutation expectation. Large
blocks cost the product of their physical dimensions times boundary bonds;
consume each result before proceeding if retaining all matrices is unnecessary.

This supplies a missing finite partial-action matrix, not an equivalent of
infinite `compute_K` or a momentum classifier. TeNPy's whole-chain translated
overlap returns a scalar; native site permutations provide a separate explicit
state-action route. For momentum interpretation, establish the actual symmetry
and its compatibility with the reduced state; examine leakage/commutation and
the conditioning of the selected spectrum. A nonsymmetric input can produce a
nonnormal weighted matrix whose weak eigenvalues are sensitive even when its
entries are accurate. Do not divide by tiny probabilities to assign their
phases or repair the matrix into a desired spectrum. Native charge blocks can
be diagonalized separately with standard linear algebra; retain the physical
charge origin from `schmidt_spectrum`, the operation convention and raw results.

</details>

<details>
<summary><strong>Find minimally entangled states</strong></summary>

## Coherent states and MES

Use native `MPS.add` and `MPS.overlap` for coherent sums and overlaps. Addition
preserves complex coefficients and the stored norms; it can enlarge bonds and
has its own native SVD cutoff. Before adding compatible candidate copies, native
`candidate.gauge_total_charge(candidate.get_total_charge())` aligns internal
tensor charge conventions without changing physical amplitudes or the sector.
Equal physical total charge alone need not make those internal conventions
equal after swaps/canonicalization. Ordinary entropy and overlap do not need
this addition-specific preparation. Different physical sectors are not silently
converted. `mps_mes.combine(states, coefficients)` performs this native
preparation/addition on private copies, retaining the coefficients and norm.

`mps_mes.minimize_entropy(states, basis, region=..., n=2)` searches complex rays in
the supplied finite MPS span. It prepares each cut once with the same adjustable
`trunc_params`, builds a native orthonormal working frame and caches the small
Renyi-2 contraction tensor. SciPy searches coefficient space; there is no
whole-chain reconstruction on each optimizer iteration or return. The result
contains ordinary native `frame` states, their reordered `basis`, candidate
`coordinates`, actual overlaps, entropies and optimizer/rearrangement diagnostics.
Save frame states with `mps.save` and coordinates with NumPy when needed;
no special MES archive or producer session is required. Coordinates refer to
the returned frame, not the original input MPS. Optional starting `initial`
coefficients, however, refer to the original inputs including their stored norms.

Explicit `n=1` selects von Neumann minimization instead. It uses the same
prepared physical span. Native cross environments give the Gram matrices of
its left/right Schmidt bases; their positive-semidefinite square roots construct
charge-resolved coefficient blocks once. Each evaluation combines these blocks
and uses SciPy SVD for entropy and its analytic derivative, without rebuilding
a whole-chain MPS. There is no inverse transformation of an ill-conditioned
cache or additional Schmidt truncation. Native addition still prepares the
stable working frame and can enlarge its bonds.
Use `mps_memory.mes_requirements(..., n=1)` for this selected path. Numerical
addition and swap truncation remain separate from entropy order and optimizer
tolerance. Measuring `mps.entropy(..., n=1)` after an S2 search does not optimize S1.

### Plan and run a selected MES search

`mes_requirements` takes the candidate states as its only positional argument;
it reads their native shapes and charges, without a physical `basis` argument.
The actual measurement takes `basis` to interpret the physical coordinates and
fermionic grading. Select the integer chain positions in `region` from that
basis, and use the same entropy order and rearrangement options in both calls:

```python
from autotqft.numerical import mps_memory, mps_mes

# states are native candidates in the same physical basis and charge sector.
search_options = dict(region=region, n=entropy_order,
                      trunc_params=measurement_options)
requirement = mps_memory.mes_requirements(states, **search_options)
# Run in the selected measurement command, with its estimated resources.
result = mps_mes.minimize_entropy(states, basis, **search_options)
```

For a separate planning command, the estimator also accepts native MPS file
paths in place of `states`, without loading their amplitudes. The measurement
loads the candidates with `mps.load` and uses their common recorded basis.
Planning does not solve states, choose a physical cut or establish a valid
low-energy space. A planning-call error does not require repeating completed
state preparation; correct the call and reuse the retained candidates.

Both searches return `n`, `search_constraint='full_span'`, `entropy_nats` in
each attempt, and the corresponding `renyi2_nats` or `von_neumann_nats`.
Timing separates preparation, optimization and the objective/gradient time
within optimization; do not add nested times. An unfinished optimizer return
still contains its actual rays. Continue selected attempts using the returned
frame and coordinates as ordinary inputs, preserving already useful results.
There is no automatic orthogonal-complement search or phase verdict.

For cross-cut S observations, retain the selected MES coordinates **and their
actual native frames**. A coefficient-only dot product between independent
searches is not their physical overlap. The frames can differ in both chain
order and gauge. Align them explicitly with `mps.reorder`, then use native
contractions and ordinary small-matrix multiplication. For example, with MES
results `a`, `b` and selected column indices `ia`, `ib`:

```python
order = [b['basis'].factors.index(f) for f in a['basis'].factors]
aligned = [mps.reorder(s, b['basis'], order, trunc_params=measurement_options)
           for s in b['frame']]
cross = mps.overlap(a['frame'], a['basis'],
                    [s for s, _, _ in aligned], aligned[0][1])
raw = a['coordinates'][:, ia].conj().T @ cross @ b['coordinates'][:, ib]
representative = modular.phase_fixed_overlap(raw)
```

Read the returned rearrangement diagnostics and the selected rays' actual
Gram matrices. If alignment truncates, the finite overlaps and normalization
can change; refine from the original frames when needed. Small self-Gram or
canonical defects alone do not establish correct cross overlaps. Preserve raw
complex entries and finite nonorthogonality: do not orthogonalize the selected
MES rays or replace the observed matrix by a nearest unitary/target matrix.
These operations need no full ket or additional state solve.

</details>

<details>
<summary><strong>Check physical transformations</strong></summary>

## Physical actions and candidate checks

For an explicitly justified factor action, `mps.permute` keeps the output
physical basis fixed; `mps.reorder` instead moves coordinate labels with the
tensors. Both use the same native swaps and exposed truncation controls.
Additional gates use TeNPy's `apply_local_op`/`apply_local_term`; prepare the
changed chain with native canonical form before the next group of measurements.
Contract the original and transformed rays with `mps.overlap`, retain their
actual Gram matrices, and supply the raw action matrix and justified cycle word
to `modular.from_action`. Its `word` and `vacuum` arguments record hypotheses;
accepting those inputs does not certify their physical meaning. There is no
automatic rotation-to-T rule. Leakage
estimated from a difference of Gram matrices loses relative accuracy near zero;
retain that resolution limit rather than interpreting roundoff as a positive
leakage or certified exact preservation. Nonorthogonal MES rays need their
actual source metric, not an identity-metric substitution.

For a justified Hamiltonian path, native inter-frame overlaps can also feed
`modular.subspace_parallel_transport`. Those frames must be orthonormal in
their actual native metric and expressed in matching physical coordinates. Keep MPS solve
accuracy and any alignment truncation distinct from path-step refinement.
Open transport needs no endpoint identification. To obtain a closed operation,
supply its actual endpoint identification; the small-matrix operation neither
constructs that physical path nor certifies it as a modular transformation.

Reconstruct a selected ray with `mps_mes.combine(result['frame'],
result['coordinates'][:, column])`; independent native entropy uses the returned
`basis` and prefix `range(result['bond'])`. This is useful for a new contraction
route or a questioned numerical result; search does not repeat all those full
MPS sums automatically. Addition's native `cutoff=1e-15`, swap truncation and
optimizer `gradient_tolerance=1e-8` serve different operations. Native sums can
enlarge bonds. If rearrangement changes the evidence, refine from the original
states, not previously truncated cuts. A small canonical defect does not bound
that truncation's entropy bias.

Optimizer success alone does not establish a minimum, independent MES rays,
completeness or topological order. All attempts, including stationary maxima
and flat families, remain observations; use restarts, entropies, overlaps and
relevant refinement to select useful candidates. This tool neither forces the
MES rays orthogonal nor selects the physical low-energy subspace. Cross-cut S
and applicable physical-action extraction use the separate compositions above;
complete autonomous research qualification remains separate.

For physical region/cycle selection, cut comparisons and conditional modular
interpretation, consult the [entanglement notes](entanglement.md). The ED/MPS
implementations differ; a coefficient-only cross-cut dot product is not a native
MPS overlap.

</details>
