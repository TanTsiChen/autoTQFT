#!/usr/bin/env julia

# Run the fixed development-push Julia propositions in one runtime without
# merging their namespaces or scientific responsibilities.  Each included
# file remains its own test body and fails the process normally.  The modules
# only amortize Julia/package startup; they do not share verdicts, caches, or
# mutable test globals.

module MatrixEquivalenceSuite
Base.include(@__MODULE__, joinpath(@__DIR__, "matrix_equivalence_test.jl"))
end

module RingRunnerContractSuite
Base.include(@__MODULE__, joinpath(@__DIR__, "ring_runner_v2_contract_test.jl"))
end

module BasedRingGateSuite
Base.include(@__MODULE__, joinpath(@__DIR__, "gate_test.jl"))
end

module C4CompletenessSuite
Base.include(@__MODULE__, joinpath(@__DIR__, "c4_test.jl"))
end

println("development_push_scientific_kernel: ALL PASS")
