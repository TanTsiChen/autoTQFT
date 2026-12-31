# Environment profiles

[Scientific environments](../environments.md) · [Documentation](../../README.md)

`scripts/check_environment.py` accepts five explicit profiles:

| Profile | Checks |
|---|---|
| `core` | Python version/pins, Git root, external storage |
| `theory` | core plus Julia project/runtime/exact gate |
| `production` | theory plus absence of external-source variables |
| `external` | theory plus all configured pinned external snapshots |
| `formal` | core plus the pinned Lean build |

Source `.autotqft/env.local` for ordinary and blind work. That file clears
external-source variables. Enable external validation only through a separate
machine-local environment whose inputs match `sources/manifest.json`; see
[the source guide](../../../sources/README.md).
The `external` profile checks recorded snapshot bytes and separately replays
the Kac validation-derived artifact. It does not regenerate source universes
or require the current implementation to equal a historical producer hash.
Full source accounting and independent exact comparisons are scientific work
units, not implicit environment setup.

For a bounded scientific regression without all-source qualification, use the
[targeted FP comparison](../../../sources/README.md#targeted-fp-scientific-comparison)
with an explicitly checked AnyonWiki snapshot. This does not require the Kac
runtime or a complete external-union campaign. Keep that environment separate
from source-blind search.

Optional tool variables are documented in `.autotqft/env.local.example`:

- `GAP_BIN`
- `PARI_GP_BIN`
- `AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN`
- `AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN`

Never convert a missing optional executable, timeout, or resource exit into a
negative category or source verdict.

## Dependencies for exact calculations

The Python integer-kernel producer uses python-flint. Its complete certificate
checker explicitly selects sparse Gauss-Jordan, so installing this dependency
does not turn the checker into a second call to the native HNF algorithm.
Based-ring identity uses igraph/BLISS for exact coloured-tensor graph
automorphisms and SymPy for permutation-group operations. Both are ordinary
Python requirements, not a new service; N-only identity does not enumerate the
whole group. Complete F/R context still supplies every action. An unavailable
identity dependency cannot refute an otherwise complete verified category.
Qualify dependency changes in an isolated environment before selecting it in
this worktree's ignored local configuration; do not mutate another session's
environment or completed scientific data.

GAP, PARI/GP, LRAT tools, Lean, and a Julia sysimage are optional and
claim-scoped. Their absence is an unavailable capability, not a mathematical
failure.

---

[Scientific environments](../environments.md)
