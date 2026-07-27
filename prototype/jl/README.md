# Julia/Oscar verifier

The exact-arithmetic verifier engine. Chosen over sympy/Sage after a layered benchmark: building a
primitive-element number field for the degree≥3 F-symbol frontier stalls in BOTH sympy
(`primitive_element`) and Sage (`number_field_elements_from_algebraics`) at >200s, while Hecke's
`compositum` builds it in ~0.5s and Nemo/Calcium `QQBar` decides `iszero` exactly. The SOLVER
lane is untrusted (propose/verify); the checker (`src/Verify.jl`) is the exact core whose
verdicts are the trusted E2 lane (ADR 0012); Lean stays the E4 apex; sympy is kept as an
independent E3 cross-check.
Driven from the Python lane by `ring_pipeline.py` / `verify_parallel.py` (contracts: `../schemas/`).

## Files
- `src/Exact.jl` — algebraic-number core: rebuild each F/R value as a Nemo `QQBar` from its integer minimal polynomial + numeric value (roots + nearest-selection), exact `iszero`.
- `src/Verify.jl` — the checker ladder (pentagon → hexagon → modular, exact over `QQBar`) + the MODULAR CLASSIFIER of ADR 0011 — type lattice, categorical dims, pseudo-unitarity flag.
- `src/Solve.jl` — typed pentagon outcomes, C4 global no-completion admission, triang.lib
  fallback, exact hexagons over a small-cyclotomic route plus a general
  embedded primitive-field fallback, and R4 completeness. Engine lanes: opt-in msolve engine
  (`AUTOTQFT_PENTAGON_ENGINE=msolve` — the untrusted proposer lane) and the presolve knife lane
  with its env knobs (`AUTOTQFT_PENTAGON_PRESOLVE`, `AUTOTQFT_PRESOLVE_BUDGET`,
  `AUTOTQFT_PRESOLVE_UNITS`, `AUTOTQFT_MSOLVE_DRYRUN`, `AUTOTQFT_PRESOLVE_STATS_ONLY`).
- `src/Enumerate.jl` — the L0 ring enumerator (docs/design/ring-enumerator.md): proposes the exact
  multiplicity-free rank-\(n\) list, one canonical representative per isomorphism class, with
  Aut(N) and a deterministic complete-run record. Durable subtree artifacts and independent
  cover replay are still required before the list is admitted as a released exhaustion result.
- `src/Presolve.jl` — the W1 structural-elimination knife: exact, bijective solitary-linear-term eliminations (vdim-preserving) iterated to fixpoint over sparse monomials BEFORE any engine sees the system.
- `src/MSolveEngine.jl` — msolve (F4 + FGLM rational parametrization) as an UNTRUSTED alternative 0-dim solver behind the same certify gates; pure subprocess + parse (`MSOLVE_BIN` env-located), all trust decisions stay in Solve.jl.
- `src/SparsePoly.jl` — the replayer's minimal exact multivariate polynomial layer (own monomial order, division, S-polynomials, standard-monomial count); the witness replay chain touches no Groebner engine.
- `src/Spine.jl` — the catalogue-identity core (ADR 0016 D5/D7): the canonical-key machinery shared by the `spine_mint.jl` and `spine_edges.jl` drivers.
- `src/Witness.jl` — replayable completeness witnesses (witness@v1): untrusted Singular-side emitter (cofactor lifts) + the trusted SparsePolys-side replayer checks (G ⊂ I, I ⊂ ⟨G⟩, Buchberger, the combinatorial claim).
- `src/GaugeClasses.jl` — kernel-invariant gauge classes, orbits.
- `verify_batch.jl` — verify every spec in a directory (used by `../db_verify_julia.py`).
- `witness_replay.jl` — the replay station: sweep a campaign's emitted witness@v1 files and replay EVERY one engine-free through the SparsePolys chain (rows via `RESULTS_JSONL`; exit 1 on any failed replay).
- `braided_result_replay.jl` — independently replay one strict
  multiplicity-free N-only `ring_result@v2`: reload and reverify every emitted
  F/R spec, replay the full F atlas and every hexagon field/count witness, and
  reconstruct the F-only plus joint `(F,R)` Aut(N)-by-Gauge membership
  partitions. Campaign admission runs `db_schema.validate_ring_result` first
  and then this fresh-process exact replay; neither check substitutes for the
  other.
- `ring_runner.jl` — one ring end-to-end in process (rung-0 gate → verify present layers → solve missing layers → classify) → one `ring_result@v2` artifact.
- `hexagon_driver.jl` — per F-table spec, solve both hexagons, classify each braiding, report the derived twist fingerprint.
- `r4_certify.jl` — certify the solver's extracted count against the gauge-fixed pentagon ideal's distinct-solution count (in-process Singular vdim).
- `solver_validate.jl` — solve the pentagon from N alone over a rank range and compare counts against the corpus ("prove the known before the frontier").
- `class_orbit_rebaseline.jl` — partition solved candidates into gauge classes and fusion-ring-automorphism orbits (the corpus's counting semantics).
- `gate_test.jl` — rung-0 intake-gate tests: `verify_based_ring` verdicts, solver fail-closed behaviour, PROVED-path regression.
- `c4_test.jl` — engine-empty-is-candidate regression, plain and presolve-localized global
  NOCAT admission, M1/strata partition, spine gate, and tampered-trace rejection.
- `positive_completeness_test.jl` — locks the distinction between main-slice R4 and global
  positive-F coverage, including replayed vdim, replayed pivot-zero strata, bounded-ladder miss,
  nonterminal-verifier negative controls, and a presolve-localized positive-vdim witness whose
  Rabinowitsch factors are independently reconstructed (including a tampered-factor negative
  control). It also exercises the determinant-localized full-ideal chart atlas, tampered cover
  metadata, explicit Aut(N)-then-Gauge membership replay, and a constructed exact ideal with one
  genuinely surviving child chart. `ring_runner` enables the coverage fast path with
  `AUTOTQFT_GLOBAL_F_COVERAGE=1`; the stronger
  `AUTOTQFT_GLOBAL_F_COMPLETENESS=1` also requires an exact equivalence@v1 quotient certificate.
  `AUTOTQFT_F_COVERAGE_ROUTE=full_ideal_atlas` forces the complete atlas for an exact audit;
  `auto` uses the replayed empty-strata fast path first and falls back to the same atlas when a
  stratum survives or remains undecided.
  Positive-strata certification defaults to a deterministic `auto` cover: per-pivot for at most
  two residual non-M1 pivots, product-first with independently replayable per-pivot fallback
  otherwise. C4 retains its separately manifest-bound cover policy.
- `Project.toml` / `Manifest.toml` — the pinned environment (Nemo/Hecke/Calcium via FLINT), for
  reproducible certificates.
- `build_sysimage.jl`, `latest_sysimage.sh`, and
  `sysimage_runtime_fingerprint.jl` — optional startup acceleration. Selection
  requires the production Manifest and a machine-local runtime fingerprint
  (depot, Julia executable/version, OS, architecture). After moving a
  workspace, copied compiled caches and sysimages are not evidence and may
  contain old absolute paths: re-instantiate/precompile the pinned project and
  rebuild the image. Until then the resolver safely returns no image and Julia
  runs without `-J`.
- Input: JSON specs from `../export_spec.py` (Python recognition → {rat} | {minpoly, re, im} per symbol).

## Setup (once)

The authoritative end-to-end environment and migration procedure is
[`docs/INSTALL_AND_OPERATE.md`](../../docs/INSTALL_AND_OPERATE.md). The focused
Julia instantiation command is:

```
julia --project=. -e 'using Pkg; Pkg.instantiate()'   # fetches the pinned Nemo/Hecke/JSON
```

An optional sysimage must be built from an overlay containing
`PackageCompiler`, never by mutating this production Project/Manifest:

```bash
PROD_ENV="$PWD" OUT="<external-work>/sysimages" \
  julia --project="<external-work>/sysimage-overlay" build_sysimage.jl
```

The builder writes the runtime-fingerprint sidecar only after a successful
image build. `latest_sysimage.sh` refuses an image without a matching sidecar.

## Run
Single spec:
```
julia --project=. -e 'include("src/Verify.jl"); using .Verify; println(verify_modular("spec.json"))'
```
Whole corpus over a rank range (export + verify + aggregate):
```
python3 ../db_verify_julia.py 1-5 /path/to/batch_dir      # ANYONWIKI_DIR must be set
```
