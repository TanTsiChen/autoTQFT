#!/usr/bin/env julia
# Path-free observation of the configured exact-algebra runtime. Physical project,
# depot, executable, host, and user paths are deliberately excluded from the
# persistent artifact. Ordinary observations record interpreter and package
# versions; attempt resume can additionally bind the selected dependency bytes.

module ExactRuntimeProbe

import Hecke
import JSON
import Nemo
import Singular
import SHA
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

function observe_julia_runtime(; bind_dependencies=false)
    project = Base.active_project()
    project === nothing && error("no active Julia project")
    manifest_path = Base.project_file_manifest_path(project)
    manifest_path === nothing && error("active Julia manifest is absent")
    manifest_raw = read(manifest_path, String)
    manifest = TOML.parse(manifest_raw)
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
            Dict{String,Any}("manifest" => oscar_version, "runtime" => "NOT_LOADED"))
    environment = Dict{String,Any}(
        "project_identity" => "prototype/jl/Project.toml+Manifest.toml",
        "manifest_julia_version" => String(manifest["julia_version"]),
        "package_versions" => packages)
    if bind_dependencies
        environment["project_toml_sha256"] = bytes2hex(SHA.sha256(read(project)))
        environment["manifest_toml_sha256"] = bytes2hex(SHA.sha256(manifest_raw))
    end
    Dict{String,Any}(
        "julia_runtime" => Dict{String,Any}(
            "implementation" => "Julia",
            "version" => string(VERSION)),
        "oscar_environment" => environment,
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
        ExactRuntimeProbe.observe_julia_runtime(
            bind_dependencies=(ARGS == ["--bind-dependencies"]))))
end
