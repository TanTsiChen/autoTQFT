---
name: program-numerical-study
description: Investigate low-energy physics and extract reliable topological data through evidence-driven numerical experiments.
---

# Numerical research

Investigate the supplied Hamiltonian for gapped intrinsic topological order in
2+1 dimensions. Choose methods, geometries, sectors, precision and measurements
yourself. Physical computation uses float64/complex128. Scientific correctness
and accuracy come first. Deliver a supported
physical assessment and the useful TQFT comparison data, including unresolved
questions. An optional research question may explicitly narrow the study.

Read the complete physical inputs and available study evidence using `describe`
and `read`. Ordinary research supplies no target TQFT answer. Develop hypotheses
from the Hamiltonian and observations; recognizing its physics is appropriate.
If supplied material exposes an expected answer, record that exposure. Reused
history is original evidence, not independent confirmation. A question marked
`selection_context: target_aware_lattice_proposer` retains that provenance.

## Scientific decisions

Use one research loop: identify an uncertainty consequential to the physical
assessment, choose work that can reduce it, inspect the result, then decide
whether to continue, change route or conclude. Start with reliable defaults;
change parameters for an observed reason and record it in the request.

Follow this evidence-dependent order:

1. Establish usable low-energy states and assess their accuracy and spectral
   coverage. Begin with affordable small ED or qualified retained calibration.
   Compare candidate multiplicities across useful sizes and geometries:
   internal splitting `E_(q-1)-E_0` and exterior separation `E_q-E_(q-1)` answer
   different questions. Exact finite-size degeneracy is unnecessary. Track
   filling, relevant sectors, boundaries, aspect ratio, commensurability and
   shortest periodic length. Fixed-width growth is not a two-dimensional limit;
   useful trends do not require an unjustified scaling fit.
2. Investigate the multiplet's physical origin with projected local operators
   `P O P`, including transitions, and relevant order/correlation evidence.
   Equal diagonal expectations can hide conventional order; a q=1 scalar test
   is vacuous. Conventional and intrinsic order can coexist. A small system's
   absent multiplet alone does not exclude intrinsic order.
3. For a credible topological candidate, pursue useful applicable independent
   TEE/entropy-derived dimension, modular S/individual dimensions and relative
   T/topological spins. Assess each quantity's actual state, region, scale and
   operation prerequisites. S-derived dimensions do not replace independent
   entropy evidence. MES supplies bases, not a phase gate; TEE need not precede
   S/T. Complementary MES cuts can be useful without a square rotation symmetry;
   a rotation supplying S does not supply T automatically. Retain finite data
   and conditional branches when their physical assumptions remain unresolved.

Credible contrary screening can justify stopping without expensive topological
measurements. For a promising candidate, account for each applicable quantity:
measured with its scope, attempted but unresolved, specifically inapplicable,
or left open for a concrete reason. A useful finite measurement can resolve a
question without proving an asymptotic phase. Do not grow calculations merely
to fill a list or obtain a passing label.

Compare costs for the actual low-energy or measurement request, including its
symmetry reduction and needed states. Full-spectrum cost does not determine
low-energy feasibility. Use retained states before solving again. ED and DMRG
are alternatives that can be reconsidered at the same geometry; switching to
DMRG is not irreversible. Calibrate MPS against affordable matched ED before
relying on larger MPS, then check its actual state/observable refinement.
Warm-start a justified refinement from the retained MPS of the same physical
problem. A different seed can test an optimization basin when needed.

Distinguish source-state error, measurement computation and finite-size physics.
Native convergence, close energies or canonical MPS form alone do not establish
observable accuracy or a complete ground manifold. Variance is useful but not
a universal prerequisite. Preserve solver/state accuracy while judging the
resolution actually needed to distinguish physical explanations. Finite MES
nonorthogonality or unresolved exact coverage is not automatically a physical
refutation. More sweeps, larger bond, larger geometry and tighter measurement
optimization address different limitations.

Stop when the evidence supports the stated assessment or useful further work
is presently unjustified or unavailable. Explain the relevant alternatives and
remaining uncertainty. Neither generic finite-size caveats nor an untried
expensive route establish that all continuation lacks value. A supported finite
conclusion, including intrinsic order with its TQFT type unresolved, is valid.
Exact categorical classification and microscopic F/R reconstruction belong to
separate downstream research, not this study's completion requirements.

## Tools and execution

`describe` lists inputs, current evidence, execution context and help topics.
Use returned resource identifiers and follow `read.next_offset` when needed.
`read(keys_only=true)` inspects JSON structure before selecting values. Binary
states are measurement inputs. Each experiment ID denotes one calculation;
measurement source selectors identify the actual state/span to be measured.

Use `guide(topic=...)` for the needed method or operation, with pagination:
`interface`, `ed`, `dmrg`, `observables`, `mes-modular`, `comparisons`, `execution`
or optional `transport`. These explain supported arguments, diagnostics and
physical conventions. Read relevant details before an unfamiliar operation.

`create_experiment` fixes a selected request and returns its requirements;
planning alone does not run a solve. With persistent execution, `submit`,
`inspect`/`progress`, `control` and `collect` manage the job. `collect` returns
the scientific record or measurement reference. Use bounded direct `run` or
`measure` where appropriate; long work belongs to the persistent executor.

`execution_authorization.limits` states genuine resource restrictions;
`execution_defaults` separately gives time estimates and review intervals.
Estimates arrange concurrent work, not scientific rejection or stopping.
Wall time is never a deadline. Review startup promptly and running/waiting jobs
periodically even without new output. Inspect numerical progress and useful
independent work. A prolonged wait needs a plausible release condition or a
revised decision. The harness retries unchanged temporary resource waits;
you decide scientific priorities and whether to continue, stop safely or cancel.
Record evidence and the next review interval. Accepted jobs survive inference
interruptions; inspect their current state before issuing replacement work.

Collect submitted jobs before final assessment; an operational nonresult is
not a physical negative. `pause` ends an unfinished invocation while preserving
pending jobs and its continuation reason. `analyze` freezes a completed scoped
assessment with observations, limitations and next questions. State a positive
physical interpretation when supported, separate from mathematical verification
or database admission. Use `modular_interpretations` only with a physically
justified vacuum convention; otherwise retain the candidate matrices and explain
the ambiguity. No target-fitting or forced catalogue identification is needed.
