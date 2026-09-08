# Lattice contract draft: finite-instance walkthrough and action probes

**Date:** 2026-09-04
**Integration baseline:** `eb702e9c`
**Fork reference:** `liangdonghu/autoTQFT:hu/lattice-numerics-architecture`,
`f76c64bd20ecd3c07d985f71fd58b497d2cf600e`
**Scope:** authoring examples, manually transcribed finite actions, and independent small-reference comparisons; no Markdown interpreter, ED solve, or phase assessment

## Draft and input boundary

The [contract draft](../design/lattice-model-contract-draft.md) proposes an
authoritative English mathematical model and a checked derived finite view.
Its [template](../design/lattice-model-authoring-template.md) has two complete
physical examples:

- [Square-edge qubits](../design/examples/edge-qubit-family.md): arbitrary
  allowed rectangular periods, star/plaquette interactions, and X/Z fields.
- [Square spinless fermions](../design/examples/spinless-fermion-family.md):
  number-conserving hopping, density coupling, chemical potential, and twists.

These definitions are supplied with this change; they are not pre-existing
canonical model fixtures. The finite examples below manually resolve their
semantics. No parser read the Markdown and no generic author-to-code workflow
was tested. The references use different algebraic representations within
this one audit, not independently qualified implementations or reviewers.

## Edge-qubit instance

Bind family `square-edge-qubit-fields` to `Lx=Ly=2`, periodic boundaries,
the full physical Hilbert space, and `Je=Jm=1`, `hx=1/7`, `hz=1/11` in E0.
No stabilizer restriction is imposed. Select the implementation map
`k(h(x,y))=2*(x+2*y)`, `k(v(x,y))=2*(x+2*y)+1`, with state key
`sum_k b_k*2^k`. This bit convention is a representation choice.

There are eight factors, dimension 256, and 24 source occurrences: four
stars, four plaquettes, eight X fields, and eight Z fields. The ordered
supports and masks are:

| Anchor | Star factors | X mask | Plaquette factors | Z mask |
|---|---|---:|---|---:|
| `(0,0)` | `0,2,1,5` | 39 | `0,3,4,1` | 27 |
| `(1,0)` | `2,0,3,7` | 141 | `2,1,6,3` | 78 |
| `(0,1)` | `4,6,5,1` | 114 | `4,7,0,5` | 177 |
| `(1,1)` | `6,4,7,3` | 216 | `6,5,2,7` | 228 |

For a state key z, an X product flips `z xor mask`; a Z product contributes
`(-1)^popcount(z & mask)`. These rules, plus every single-edge field,
determine the complete finite action. No expected eigenvalue or degeneracy
enters this construction.

The probe compared `77*H` from a coordinate-loop/bit-action expansion against
Kronecker products on the independently hand-expanded support table. Every
one of the 65,536 entries agreed. The absolute sum of the 24 integer term
weights is 760, so accumulation cannot overflow int64; the entry magnitudes
were also checked below 1,000. Hermiticity passed. Halving one X-field
normalization was detected by the action comparison.

Changing only `hx=hz=0` defines a separate reference instance; its sixteen
zero field occurrences remain accounted for. Changing periods to `2 x 3`
gives twelve factors and dimension 4,096. These are elementary instance
counts, not additional executed matrix comparisons. C4 does not close on that
rectangular quotient, while the physical H remains defined. Neither change
supplies a modular extraction result.

## Fermion instances and quotient accounting

Bind family `square-spinless-fermion-t-v-mu` to `Lx=Ly=2`,
`t=1`, `V=1/2`, `mu=1/3` in E0, and `theta_x=pi/2`.
Use two instances: `theta_y=0` and `theta_y=pi`. The mode order is
`0=(0,0), 1=(1,0), 2=(0,1), 3=(1,1)`.

The physical study sector is Nf=2. For conformance alone the probe also
compares the full 16-dimensional Fock action. The six ascending sector keys
are `[3,5,6,9,10,12]`; comparison on that sector covers 36 entries.

Eight anchor/channel records generate sixteen directed hopping monomials
after adjoints, eight density products, and four chemical-potential terms:
28 source occurrences. The forward hopping coefficient for an endpoint with
windings `(wx,wy)` is `-i^wx * eta^wy`, where `eta=1` or `-1` for the
two y twists. Its adjoint has the conjugate coefficient and reversed order.

After justified aggregation, define `C_ab=c_a†c_b`. The complete finite H is

\[
\begin{aligned}
H={}&(-1+i)(C_{01}+C_{23})+(-1-i)(C_{10}+C_{32})\\
 &-(1+\eta)(C_{02}+C_{20}+C_{13}+C_{31})\\
 &+n_0n_1+n_2n_3+n_0n_2+n_1n_3-\tfrac13\sum_{k=0}^3n_k.
\end{aligned}
\]

Each density coefficient is `2*V=1` because two anchored channels share its
unordered endpoints. At eta=-1 the y hopping cancels; the density terms do
not. Deduplicating by endpoint set before expansion changes this Hamiltonian.

For each instance, direct occupation actions update the CAR sign after each
rightmost-first operation. The independent reference uses Jordan-Wigner
matrices with Z on modes below k, c on mode k, and I above k, in the stated
bit order, inserted into the hand-aggregated expression above. SymPy exact
rational/complex arithmetic gave complete equality on all 256 full-space
entries and all 36 fixed-number entries. Hermiticity, `[H,N]=0`, and all
16 creation/annihilation CAR pairs and 16 annihilation CAR pairs passed.

| Mutation | theta_y=0 | theta_y=pi | Meaning |
|---|---|---|---|
| Omit fermionic grading in occupation actions | Detected | Not detected | The second instance cancels every nonadjacent-mode hopping; the surviving adjacent hoppings do not distinguish this error |
| Deduplicate density products by unordered endpoints | Detected | Detected | Both instances require the explicit parallel-channel multiplicity |

The initial probe assumed that the missing-grading mutation would be detected
at theta_y=pi and failed that assertion. Inspection identified the cancellation
above; adding theta_y=0 supplied a discriminating control. The final checks
explicitly retain the expected blind spot. A successful control point cannot
qualify a fault it does not exercise.

For the physical region A={0,2}, B={1,3}, the observation's A-then-B order is
`(0,2,1,3)`. Occupied modes {1,2} acquire a minus sign, as checked from
`c_1†c_2†=-c_2†c_1†`. Fixed-N coefficient-block dimensions are 1x1, 2x2,
and 1x1 for subsystem charges 0, 1, and 2. No entanglement value was computed.

## Proposed numerical requests, not executed work

These examples make the next handoff review concrete without requiring ED
development on the integration branch.

| Request | Inputs and bounded work | Required return |
|---|---|---|
| Small full-spectrum control | Edge `2 x 2` reference and perturbed instances; full 256-dimensional problem and complete states | Exact instance/compiled-action bindings, full coverage, residuals, orthogonality, and retained eigenvectors; no assumed ground-space rank |
| Fixed-charge control | Each fermion instance, Nf=2, full six-dimensional sector and states | Sector definition and dimension, number-preservation check, complete coverage within that sector, and reconstruction maps; no claim about other charges |
| Local/region follow-up | A selected numerically qualified candidate subspace; explicit operators and physical regions | Measured projections or entropy/purity with normalization, reconstruction, conditioning, and ambiguity; no target-derived replacement values |
| Discriminating follow-up | The actual surviving alternatives, available geometry/action/path, and extra cost | A scoped observation or the exact missing condition; intended, alternative, and unresolved assessments remain distinct |

An illustrative pilot request can cap a run at 512 MiB and 60 seconds, subject
to measured backend preflight establishing feasibility within those limits. This
is a proposed request value, not a universal gate or a run admission. For the
edge example, one complex128 vector is 4 KiB and a full 256-column state array
is 1 MiB; workspace and solver storage are additional. These exact payload
counts do not establish the backend's peak RSS or runtime. A resource stop
returns incomplete numerical evidence rather than a phase rejection.

The public toric-code target and three-fermion comparison from the
[input report](lattice-contract-input-and-consumer-probes-2026-09-04.md) may
guide a study's discriminator choices with their stated structure evidence.
They must remain indistinguishable when only their common S information is
available. The fermion example here has no target assignment. Assigning it
one later requires the corresponding physical/TQFT interpretation.

## Qualification and reproduction limits

The elementary support/action definitions and complete finite expressions
above reproduce the comparisons using the existing environment: CPython
3.12.13, NumPy 2.5.1, and SymPy 1.14.0. Probes used transient in-memory
arrays and wrote no category, model fixture, eigenstate, or canonical receipt.
The source examples and this report are retained design evidence.

These comparisons test whether the proposed contract exposes the information
needed to specify a finite action. They do not qualify a Markdown parser,
compiler family, solver, symmetry/MES/modular extractor, full automated chain,
or proposed low-energy phase. No fork implementation defect was repaired.
