# Z14 shared coefficient-evaluator differential

Date: 2026-09-05

## Outcome

The preregistered PRES6 differential is positive at its fixed scope. Commit
`8d7f9cb8442783bbd9eea89baa6455c127b54bb7` extracts one private
coefficient-generic evaluator from the existing grouped Cuntz multiplication
owner, and the ordinary `QQBar` wrapper consumes that same evaluator. It adds
no second Cuntz element type, arithmetic framework, public backend selector,
schema, cache, checkpoint, or resume surface.

On the unchanged Z14 six-pair workload, every one of the 331 selected exact
coefficients replayed into `QQBar` exactly. The diagonal `1 x 1` result retained
28 terms in both representations; off-diagonal `1 x 15` through `1 x 19`
remained literal exact zero. The number-field off-diagonal core was 828.56x
faster than the same-run `QQBar` core, peak RSS stayed below the preregistered
PRES5 observation, and the worker reported zero swaps.

This accepts the shared evaluator only. It is not compiler-level field
selection, a complete Z14 compile, a verifier result, a category, a model
result, a resume unit, a release, or a product action.

## Fixed boundary

- code commit: `8d7f9cb8442783bbd9eea89baa6455c127b54bb7`
- exact-invariant input: 7,032 bytes, SHA-256
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`
- external probe SHA-256:
  `7c417b2132ed9b5aeacdb46edf3a08e63e0ed0c3df0e0fe7dc9591cab873ffa2`
- fixed pairs: diagonal `1 x 1`; off-diagonal `1 x 15` through `1 x 19`
- coefficient home: existing `embedded_relative_candidate@v1`, degree 48
- denominator: 8,428 operand occurrences and 331 distinct non-rational
  coefficients

The probe ran from an exact detached safe copy in one visible `tmux` worker
with one tail watcher. Three operational launch failures were excluded before
science execution; none produced a scientific result. The accepted worker
returned pipeline exit code zero and left no compute process.

## Exact and performance differential

| Pair | `QQBar` seconds | Number-field seconds | Retained terms |
| --- | ---: | ---: | ---: |
| 1 x 1 | 0.375 | 0.351 | 28 |
| 1 x 15 | 30.154 | 0.047 | 0 |
| 1 x 16 | 42.985 | 0.047 | 0 |
| 1 x 17 | 39.611 | 0.047 | 0 |
| 1 x 18 | 39.103 | 0.048 | 0 |
| 1 x 19 | 43.847 | 0.047 | 0 |
| **Five off-diagonal pairs** | **195.699** | **0.236** | **all exact zero** |

The resulting speedup is 828.56x, above the fixed 5x retention threshold.
Relative construction took 5,176.398 seconds; exact coordinate replay took
183.229 seconds. The script-measured total was 5,603.501 seconds, while whole
process wall time was 5,774.62 seconds. Maximum RSS was 8,680,554,496 bytes,
below the 9,703,620,608-byte PRES5 gate, and `/usr/bin/time -l` reported zero
swaps.

The focused Cuntz control covers ordinary grouped `QQBar`, exact cancellation,
and a quadratic-number-field image. The later clean frozen P1-R121 development
gate also includes this commit and passed in 224.70 seconds with
2,812,690,432-byte peak RSS and zero swaps. The candidate therefore preserves
the current short exact and repository-wide development boundaries as well as
the fixed Z14 differential.

## Observability finding

Construction exposed merge returns at ordinals 28, 32, 81, 134, 186, 238,
295, and 330 of 330, followed by coordinate batches at 64, 128, 192, 256,
320, and 331 of 331. This was sufficient to distinguish active field
construction, coordinate replay, pair evaluation, and terminal return.

The remaining local black box is one native Nemo/FLINT factorization call.
The progress callback cannot report inside that call, and its dynamic throttle
can suppress a `STARTED` event just before a long factorization. Observed gaps
were minutes rather than hours and the process remained compute-active. This
limitation should be recorded in the next fixed experiment, not answered by a
second monitor, hot patch, partial checkpoint, or verbose per-factor log.

The complete 9,311-byte accepted log has SHA-256
`47d74130adb312797e75d1eb569887f4eb880c6f2eda4f53dd8f5b2424642f10`.
It remains outside the repository.

## Next boundary

The next separately preregistered P1-A node may use one exact coefficient home
inside the existing compiler for the complete 28-by-28 rho-orthogonality
block. It must preserve the ordinary `QQBar` result as an exact differential,
bind the complete fixed denominator, compare every scalar exactly, expose
construction and block progress, and retain explicit time, RSS, and swap
gates. It must not add a public backend framework or persist partial compiler
state.

Only a positive terminal block result may admit one fresh complete Z14 compile.
Any resulting spec still has to materialize complete `N/F/R`, pass the
qualified exact verifier, receive SP2 identity, publish atomically, and reopen
before it counts as a category.
