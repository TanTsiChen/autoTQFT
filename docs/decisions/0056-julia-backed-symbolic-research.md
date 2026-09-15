# 0056 - Julia-backed symbolic Hamiltonian research

**Status:** accepted backend direction and Phase 1 scope, 2026-09-10;
implementation and qualification remain open; no performance, solvability,
category, phase or product result follows from this decision

**Builds on:**
[ADR 0052](0052-python-first-control-plane-and-native-exact-backend-boundaries.md),
[ADR 0054 (DSH host)](0054-dsh-proposal-host-and-plugin-program-contracts.md),
and [ADR 0055](0055-category-to-lattice-research-and-incremental-ed-design.md)

## Context

The finite operator research implementation already supports sparse tensor
relations, adjoints, graded embeddings and real linear coefficient searches.
The research role can retain short confined Python calculations, while the
numerical consumer has exact commuting-Pauli counting primitives. These are
useful foundations, but they do not yet provide a parameter-aware symbolic
research program with checked branches and reusable AI-written tools.

The intended program lets an LLM investigate a supplied finite Hamiltonian,
develop analysis tools and submit precise mathematical claims to separate
checking. The main gaps are parameter assumptions and exceptional values,
checked transformations, complete finite solvability accounting, and immutable
tool reuse across compatible sessions.

The existing Julia environment already declares Nemo, Hecke and Singular,
with AbstractAlgebra among their dependencies. The broader Julia ecosystem
also supplies quantum operator and stabilizer packages. SageMath is a credible
alternative with a broad integrated Python-facing mathematical environment.
No matched complete-path Julia/SageMath performance comparison supports this
decision; it selects a development direction from capability and integration
fit.

## Decisions

### D1 - Select Julia for the symbolic research backend

Build a `symbolic-study` program with Julia mathematical kernels and confined
Julia experimental tools. Python continues to own task preparation, contracts,
process control, program integration, research retention and evidence. Reuse
the existing DSH host and worker; do not introduce another agent platform or
move orchestration and canonical state into Julia.

This applies ADR 0052's exact-kernel boundary and extends its D3 scope to
confined, untrusted Julia calculations and reusable research tools for this
program. Promotion into a trusted kernel still requires proposition-scoped
review and qualification. The extension does not authorize unrelated Julia
control frameworks or a repository-wide migration.

### D2 - Start with explicit exact domains and selected packages

Use Nemo/AbstractAlgebra and selected Singular algorithms for exact
coefficients, matrices and polynomial problems. Evaluate QuantumAlgebra.jl for
operator derivations and QuantumClifford.jl for stabilizer primitives.
Symbolics.jl and SymbolicUtils.jl may support expression and rewrite research;
full OSCAR is optional when a selected problem needs its additional integration.

Julia is the accepted backend choice, while new package versions, cross-package
conversions and supported domains are qualified on the pilot. Package names,
symbolic declarations and successful simplification carry no independent
verification authority. Explicitly retain parity, species, basis, adjoint,
coefficient-domain and parameter-branch conventions.

### D3 - Phase 1 is an executable, qualified research program

Phase 1 includes parameter-aware finite algebra and physical correspondence,
both physical-only and target-aware session modes, confined tool execution,
immutable version reuse, separate scoped checks, and complete finite
commuting-Pauli analysis. Preserve compatibility with `lattice-model@v2` by
putting symbolic selections and assumptions in a separate study specification.

The deciding pilot covers complete outputs for exceptional parameter values,
fermionic signs, a finite periodic toric-code stabilizer analysis, and an
actual LLM-written conserved-operator tool that is separately checked and reused
in a fresh compatible session. The
[original implementation qualification](../reports/symbolic-study-phase1-qualification-2026-09-11.md)
owns the detailed acceptance requirements.

### D4 - Preserve the current finite operator baseline during qualification

Keep the current implementation and its consumers as the baseline for their
supported constant-coefficient domain. New branch claims need their own
mathematical checks; agreement at concrete substitutions does not prove a
parameter-domain identity or completeness. Compare complete finite operators,
solution spaces and outcome accounting rather than selected successful values.

Use an independently constructed small exact matrix for stabilizer checks.
Shared native libraries or a replay of the same implementation do not become
independent mathematics because their host languages differ. Do not migrate
the canonical category verifier or rewrite completed evidence in Phase 1.
Any later replacement of a baseline consumer requires a reviewed, measured,
proposition-scoped cutover.

### D5 - AI tool development remains separate from check authority

The agent may write, test, revise, retain and reuse immutable experimental
tools. Its tests and outputs supply research candidates; they do not qualify
new checkers or assign checked status. Keep selected source, dependencies,
context provenance, inputs, outputs and failures through the existing research
mechanism. Target-aware artifacts, descriptions and dependency closures cannot
enter a physical-only session through a later import.

Qualify Julia confinement and runtime/cache behavior before executing
model-written code. No dynamic installation of that code into the host process
is authorized. Unsupported, unresolved, resource-limited and failed attempts
remain distinct from mathematical negatives. Measure complete-path costs and
qualify internal progress before known-long work under the operating policy.

## Alternatives and trade-offs

| Alternative | Benefit | Reason it is not the selected primary backend |
| --- | --- | --- |
| SymPy-centered extension | Least change to the existing Python algebra and executor; useful generic symbolic expressions | Julia better matches the intended combination of exact native kernels, specialized quantum algebra and reusable computational tools. Preserve SymPy's current implementation as the qualification baseline. |
| SageMath | Broad integrated exact algebra, a Python-facing API and mature mathematical documentation | Introduces another substantial runtime with overlapping native dependencies; quantum research interfaces and safe tool reuse still require implementation. It remains an optional scoped comparator. |
| Julia with the full OSCAR environment immediately | Broad integrated algebra in the selected language | Add that breadth when a concrete calculation needs it; the existing smaller exact stack is sufficient to begin qualification. |
| A new AI-native evolution framework | Automated proposal and optimization of research code | The existing host can establish authoring, checking and reuse. An additional evolution framework is optional after an actual research need appears. |

Julia adds package integration, compilation/startup costs and a new confined
execution path. Exact algebra in Julia and SageMath can call the same native
libraries, so a language choice alone guarantees neither faster algebra nor
independent assurance. Both require explicit treatment of exceptional
parameter values; neither automatically supplies complete branch coverage or
an arbitrary-size solvability theorem.

Package capability references are the official
[Nemo](https://github.com/Nemocas/Nemo.jl),
[AbstractAlgebra](https://github.com/Nemocas/AbstractAlgebra.jl),
[QuantumAlgebra](https://github.com/jfeist/QuantumAlgebra.jl),
[QuantumClifford](https://github.com/QuantumSavory/QuantumClifford.jl) and
[SageMath](https://doc.sagemath.org/html/en/index.html) documentation.
These references motivate selection; qualification binds actual versions and
does not inherit correctness or performance claims from project descriptions.

## Consequences and preservation

The [symbolic-study design](../design/symbolic-study.md) owns the maintained
implementation requirements. The roadmap owns scheduling and status owns
implemented facts. The selected direction is compatible with Python control,
the existing physical model contract and independent theory/numerical roles.
Earlier ADRs and completed scientific evidence retain their meaning except for
the explicitly bounded ADR 0052 D3 extension above. No new package is qualified
or installed by this documentation decision.
