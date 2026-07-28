#!/usr/bin/env julia
# Path-free observation of the pinned exact-algebra runtime.  Physical project,
# depot, executable, host, and user paths are deliberately excluded from the
# persistent artifact.  The caller separately requires the active Project and
# Manifest bytes to equal the repository-pinned environment.

module ExactRuntimeProbe

import Hecke
import JSON
import Nemo
import SHA
import Singular
import TOML

export observe_julia_runtime

const THREAD_VARIABLES = (
    "JULIA_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)

sha256hex(path) = bytes2hex(open(io -> SHA.sha256(io), path))

function manifest_version(manifest, name)
    deps = get(manifest, "deps", Dict{String,Any}())
    entry = get(deps, name, nothing)
    entry === nothing && return nothing
    row = entry isa AbstractVector ? only(entry) : entry
    String(row["version"])
end

function package_pair(manifest, name, module_value)
    pinned = manifest_version(manifest, name)
    pinned === nothing &&
        error("$name is absent from the pinned exact environment")
    Dict{String,Any}(
        "manifest" => pinned,
        "runtime" => string(Base.pkgversion(module_value)))
end

function observe_julia_runtime()
    project = Base.active_project()
    project === nothing && error("no active Julia project")
    manifest_path = joinpath(dirname(project), "Manifest.toml")
    isfile(manifest_path) || error("active Julia Manifest.toml is absent")
    manifest = TOML.parsefile(manifest_path)
    oscar_version = manifest_version(manifest, "Oscar")
    singular_jll_version = manifest_version(manifest, "Singular_jll")
    singular_jll_version === nothing &&
        error("Singular_jll is absent from the pinned manifest")
    packages = Dict{String,Any}(
        "Hecke" => package_pair(manifest, "Hecke", Hecke),
        "Nemo" => package_pair(manifest, "Nemo", Nemo),
        "Singular" => package_pair(manifest, "Singular", Singular),
        "Oscar" => oscar_version === nothing ?
            Dict{String,Any}(
                "manifest" => "NOT_IN_PINNED_MANIFEST",
                "runtime" => "NOT_IN_PINNED_PROJECT") :
            error(
                "Oscar unexpectedly entered the package-minimal exact " *
                "environment; update the runtime contract explicitly"))
    Dict{String,Any}(
        "julia_runtime" => Dict{String,Any}(
            "implementation" => "Julia",
            "version" => string(VERSION)),
        "oscar_environment" => Dict{String,Any}(
            "project_identity" =>
                "prototype/jl/Project.toml+Manifest.toml",
            "project_toml_sha256" => sha256hex(project),
            "manifest_toml_sha256" => sha256hex(manifest_path),
            "manifest_julia_version" =>
                String(manifest["julia_version"]),
            "package_versions" => packages),
        "singular_runtime" => Dict{String,Any}(
            "julia_package_version" =>
                string(Base.pkgversion(Singular)),
            "singular_jll_manifest_version" =>
                singular_jll_version),
        "platform" => Dict{String,Any}(
            "kernel" => string(Sys.KERNEL),
            "architecture" => string(Sys.ARCH),
            "word_size_bits" => Sys.WORD_SIZE),
        "thread_environment" => Dict{String,Any}(
            "julia_threads" => Threads.nthreads(),
            "variables" => Dict{String,Any}(
                name => get(ENV, name, "UNSET")
                for name in THREAD_VARIABLES)))
end

end

if abspath(PROGRAM_FILE) == @__FILE__
    print(ExactRuntimeProbe.JSON.json(
        ExactRuntimeProbe.observe_julia_runtime()))
end
