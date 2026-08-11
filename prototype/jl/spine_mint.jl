#!/usr/bin/env julia
# spine_mint: legacy ADR 0016 D5/D7 candidate-orbit computation over the
# historical debug KB. Current routing rejects negative/nonterminal/unknown
# records, but routing is not local validity, category admission, current-view
# selection, or product authority. The public Python short-spine writer is
# compatibility-only, so these JSONL rows cannot mutate the product.
#   F level : exact-deduped F-tables -> COMPLETE kernel-monomial gauge invariants -> merged
#             under the exactly-enumerated Aut(N);
#   R level : (N, F, R) under the SAME group -- the R gauge action stacks onto the same vertex
#             variables, JOINT kernel invariants decide braided equivalence (D2).
# D5 keys are canonical (pattern, ORDERED invariants) minimized over the Aut sweep of a single
# member -- member-subset independent, collision-free.  D3: no fingerprints anywhere.
# Usage: julia --project=<env> spine_mint.jl [ring ...]        (default: every ring in the KB)
# Env: KB_DIR (default repo kb/), RESULTS_JSONL (spine records out; logs never carry data).
# Implementation: src/Spine.jl (shared with spine_edges.jl).
include(joinpath(@__DIR__, "src", "Spine.jl"))
Spine.main(String.(ARGS))
