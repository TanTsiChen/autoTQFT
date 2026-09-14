---
name: program-symbolic-study
description: Investigate a prepared finite Hamiltonian using exact Julia algebra, develop and reuse experimental tools, and retain separately checked structured findings in a symbolic-study session.
---

# Finite symbolic research

Use `autotqft_symbolic_study_describe` to inspect the fixed context mode,
subject, resources and budgets. `read` returns complete resources in pages;
follow `next_offset` when present. The subject contains ordered finite spaces,
local matrices, the Hamiltonian `H`, coupling assumptions and its physical
anchor. Names are neutral identifiers. Selected target context is available
only in a prepared target-aware session; imports cannot change the mode.

Choose calculations that address the supplied question. There is no mandatory
sequence of algebra tests. Preserve conjectures and failed approaches alongside
successful calculations, and state which parameter conditions each result uses.

## Calculations and exact checks

`write` creates a mutable `.txt`, `.json` or `.md` draft. `calculate` executes
a Julia code draft, a JSON `input` object and explicitly selected resource
dependencies. Read `input.json` for `{"subject": ..., "input": ...}`. Write
declared output files under `ENV["RESEARCH_OUTPUT"]`. Julia/Nemo/JSON and the
frozen library files listed by `describe` are available; there is no package
installation, network, child process or arbitrary host-file access.

Create source with `write(name="calculation.txt", text="...")`, then call
`calculate(code="calculation.txt", input={}, outputs=["result.json"])`.
The `code` and `tests` arguments select draft names. An ordinary calculation
can start with:

```julia
using JSON
include("src/SymbolicScalars.jl")
include("src/SymbolicOperators.jl")
payload = JSON.parsefile("input.json")
```

Use the exact library paths from `describe.kernel_files`. Calculations load
their payload explicitly; retained-tool tests receive `research_input`.

`check` sends a `query` to the separate built-in kernel. A query has
`operation` (`check`, `solve`, `transform`, `stabilizers`, `projected_paths`, `quadratic`, or `decompose`), optional new `operators`,
`relations`, `unknown`, `specialization`, `equal`, `nonzero`, `branches`, `ordering` and `budgets`.
It cannot replace `H` or change the prepared finite spaces.

When `physical_parameter_scope` is present, the operator parameters describe a
formal algebraic extension of the supplied physical family. Original model
conditions remain explicit; they are not automatically imposed on kernel
searches or orderings. `physical-domain.json` records whether an explicit
specialization satisfies them. Partial substitutions and whole-domain physical
coverage remain unresolved. Interpret algebraic results within that scope;
outside-domain outcomes do not accept or refute the physical candidate.

Operator expressions are `0`, `1`, a defined name, or a single operation:
`local: [zero_based_factor, operator_name]`, `sum`, `product`,
`scale: [scalar, operator]`, `adjoint`, `commutator: [left,right]`, or
`anticommutator: [left,right]`. Relations have `left` and `right`.

Scalars are integers or structured operations: `rational: [integer,integer]`,
`symbol: name`, `constant: i|sqrt2`, `add`, `mul`, `inv`, `pow: [value,integer]`,
`conj`, `re`, `im`, or four rational `algebraic` coordinates in the power basis
of `zeta8=exp(i*pi/4)`. Formula strings are display only. Keep the reported
nonzero conditions, including denominators cancelled in the final expression.

For `solve`, supply `unknown: {name, basis, coefficient_domain}` with real or
complex coefficients. The result separates coefficient freedom from distinct
operator freedom and uses real free coordinates for conjugate-linear problems.
`branches: univariate` investigates exceptional rational linear factors for one
remaining real parameter and reports any unresolved loci. Specializing a generic
solution does not replace solving the exceptional branch.
`branches: affine` partitions rational affine exceptional factors across
multiple real parameter coordinates, including intersections, and re-solves
the original constraints on every branch. `equal` lists affine scalar
expressions set to zero; a complex equality sets both its real and imaginary
parts to zero. Retain `equal_conditions`, `nonzero_conditions`, pending domains
and unresolved nonlinear loci. An empty parameter domain establishes no
physical result.

For `transform`, supply `transformation: {kind, map, source_hamiltonian,
target_hamiltonian}` as explicit row matrices. `kind` is `unitary` or `isometry`.
Source correspondence, adjoint inverse identities, compression and invariance
are separate results. A valid compression need not be an invariant reduction.

`stabilizers` analyzes the prepared `H`. It returns every canonical Pauli term,
independent generators, a basis generating all signed dependencies, every
character and its multiplicity, and the complete symbolic energy histogram.
The `minimization` field separately reports whether ground and gap ordering is
established. Its sign branches use `sign: -1|0|1`; all are intersected with the
input domain. A gap with `minimum_of` is the minimum of those positive scalar
expressions on that branch. `no_excited_level` means the whole finite spectrum
has one energy. Noncommuting terms limit this method, not all possible methods.
`ordering: affine` requests complete coupled ordering of rational affine
energies. Its feasible branches contain all ordered coincident-energy groups,
exact witnesses, equality/positivity conditions and complete multiplicities.
Set an explicit branch budget sufficient for the ordered-partition denominator
(four distinct expressions require 75 attempted orderings). A failed ordering
allocation leaves the complete stabilizer spectrum available with ordering
unresolved. The default Cartesian method remains useful for factorized spectra.
When `ordering` is explicitly requested, an incomplete ordering also leaves
the structured-request report unresolved; the complete spectrum remains in
the findings and does not depend on that separate ordering result.

`projected_paths` takes `paths: {reference, perturbation, constraints, order}`.
Reference and perturbation are operator expressions whose sum must equal `H`.
Each constraint is `{operator, eigenvalue}` with a signed Hermitian Pauli word
and eigenvalue +1 or -1; the constraints must commute and be consistent. The
reference must belong to their algebra. The result is a formal ordered path
sum, reduced modulo the constraints, with complete path accounting and visited
energy denominators. If the global reduced resolvent exists it equals
`P V (R V)^(order-1) P`, with `R=Q/(E0-H0)` and `Q=I-P`. Only visited
denominators are checked; `global_resolvent_domain` remains unestablished.
A visited resonance is unresolved. This does not select a ground space,
include folded terms, or establish convergence, a remainder bound or a phase.
It accepts nonuniform couplings and noncommuting perturbations without a
lattice-family selector, full character enumeration or Hilbert matrix.

`quadratic` takes `quadratic: {majoranas, parity, sectors, spectrum}`. Supply
ordered Majorana operator expressions and the actual parity expression
`(-i)^N gamma_0 ... gamma_(2N-1)`. Each sector has integer `parity: -1|1`,
a real skew row `matrix` A, and scalar `shift`, using
`H = shift + (i/4) sum_ab A_ab gamma_a gamma_b`. The checker tests all
adjoints/CAR, parity and projected Hamiltonian correspondences. Both sectors
are required for full coverage. `spectrum: true` also requests every state at
a constant specialization, with mode/vacuum parity and exact multiplicities.
Unresolved symbolic spectra do not invalidate an established symbolic mapping.
Nonrational real energies use `real_algebraic: {polynomial, root_index}`:
integer polynomial coefficients in ascending order and a zero-based index
among its distinct real roots in increasing order. Read this as exact data;
it is an output encoding, not an additional symbolic coefficient domain.

`decompose` takes `decomposition: {charge, sectors}`. Each sector supplies a
scalar `label` and a row `map` whose columns are vectors in the original
product basis. Supply all sectors, not just a low-energy block. The checker
tests charge conservation, orthonormality, cross-sector orthogonality, the
projector sum, charge labels and invariance, and returns every compressed H.
Finite dense matrix products use the declared `products` and `rows` budgets.

`numerical(check, request_binding, max_dimension, tolerance)` consumes a
successful full decomposition through the existing complete dense consumer.
It accepts only physical-only checks valid at the prepared physical anchor;
a changed coupling value needs a fresh prepared physical model. Every block
is diagonalized, all vectors are returned to the original basis, and ordinary
full-space residual, orthonormality and dimension checks run on the original H.
The retained numerical result is floating evidence, separate from exact
decomposition checking. Generated source and research text are not numerical
inputs. Retain failed applicability and quality outcomes as such.
This is a bounded complete-spectrum reference calculation inside symbolic
research. Long numerical studies use the separate numerical role and durable
execution tools; this verb introduces no production solver or scheduler.

The returned research record references full request, result and scoped-check
files. Read them before making a conclusion. A resource or execution failure
is neither a failed identity nor a nonexistence result.

## Experimental tools and findings

To retain a tool, write Julia source defining `research_tool(payload)` and a
separate tests draft. The payload has `subject` and the invocation's `input`.
`retain_tool` takes these drafts, a description, an `input_schema`, a
`test_input`, and optional dependency filename-to-resource mappings. The schema
must be inline, without `$ref` or `$dynamicRef` resolution. Tests run
after the source is included and receive `research_input`. They remain
self-authored development evidence. A revision creates a new immutable version.

`run_tool` takes an exact tool resource and a new input. It preserves the
selected source and dependencies, including across compatible prepared sessions;
there is no implicit latest version. Tool output can propose an operator or a
calculation, but cannot certify itself. Submit useful candidates through `check`.

`freeze` retains narrative `notes` and selected `checks`, each with its exact
`resource` and `request_binding` returned by the check. The narrative remains
unverified research; the attached checked propositions preserve their original
requests and conditions. A changed request needs a fresh check. Finite claims
provide no general integrability, arbitrary-size, thermodynamic-phase, category
or novelty conclusion.
