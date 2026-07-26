#!/usr/bin/env julia
# Sysimage builder (engineering-debt: startup amortization with REBUILD DISCIPLINE).
# Bakes the exact core {Singular, Nemo, Hecke, JSON, SHA} into a sysimage whose FILENAME carries
# the Manifest.toml sha256 prefix -- a stale image can never silently serve a changed
# environment (the "old code in the image vs new code in the repo" drift is structurally
# excluded: consumers resolve the image BY the current Manifest hash, or fall back to plain
# startup).  The image contains PACKAGES only, never our project code (src/*.jl are include()d
# per run, so verifier/solver changes never require a rebuild -- only env upgrades do).
#
# CAMPAIGN-ISOLATION discipline: run this ONLY in a campaign-free window, and ONLY from an
# OVERLAY env (a copy of the production Project/Manifest with PackageCompiler added to the
# COPY) -- the production env's Manifest never mutates. Pass the PRODUCTION env via PROD_ENV so
# the image is keyed by the PRODUCTION Manifest hash (what consumers actually run under).
#
# Usage: PROD_ENV=<prod-env-dir> OUT=<dir> julia --project=<overlay-env> build_sysimage.jl
# Writes: <OUT>/sysimage_<prod-manifesthash12>.so plus a machine-local runtime
# fingerprint. The latter prevents a copied image with embedded old depot or
# Julia paths from being selected after workspace migration.
# Consumers: JULIA_SYSIMAGE=$(sh latest_sysimage.sh <prod-env> <out-dir>) -> drivers add -J.
import Pkg
haskey(Pkg.project().dependencies, "PackageCompiler") || Pkg.add("PackageCompiler")
using PackageCompiler, SHA
include(joinpath(@__DIR__, "sysimage_runtime_fingerprint.jl"))

proj = get(ENV, "PROD_ENV", dirname(Base.active_project()))
mh = bytes2hex(open(io -> SHA.sha256(io), joinpath(proj, "Manifest.toml")))[1:12]
out = joinpath(get(ENV, "OUT", "."), "sysimage_$(mh).so")
precomp = joinpath(@__DIR__, "gate_test.jl")               # exercises load + solve + verify paths
println("building sysimage for Manifest ", mh, " -> ", out)
create_sysimage([:Singular, :Nemo, :Hecke, :JSON];       # SHA is a stdlib (already in base; not a project dep)
                sysimage_path = out,
                precompile_execution_file = precomp)
metadata = write_runtime_fingerprint(joinpath(proj, "Manifest.toml"), out)
println("SYSIMAGE BUILT: ", out)
println("RUNTIME FINGERPRINT: ", metadata)
