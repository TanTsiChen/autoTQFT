#!/usr/bin/env julia

using TOML

include(joinpath(@__DIR__, "..", "harness", "src", "runtime", "RuntimeEnvironment.jl"))
using .RuntimeEnvironment

function prepare_runtime_main(args = ARGS)
    options = collect(args)
    authorized = "--allow-local-package-install" in options
    filter!(!=("--allow-local-package-install"), options)
    length(options) == 1 || throw(ArgumentError(
        "Usage: julia lattice_numerics/tools/prepare_runtime_environment.jl <request.toml> [--allow-local-package-install]"))
    root = readchomp(`git -C $(@__DIR__) rev-parse --show-toplevel`)
    request = TOML.parsefile(only(options))
    request_authorized = get(request, "allow_local_package_install", false)
    request_authorized isa Bool || throw(ArgumentError("allow_local_package_install must be a Boolean"))
    authorized = authorized || request_authorized
    specification = RuntimeEnvironmentSpec(
        profile_id = request["profile_id"], environment_id = request["environment_id"],
        language = request["language"], required_capabilities = request["required_capabilities"],
        packages = get(request, "packages", Dict{String,String}()),
        import_test = request["import_test"], functional_test = request["functional_test"],
    )
    result = prepare_runtime_environment(specification; repository_root = root,
        allow_local_package_install = authorized)
    TOML.print(stdout, result; sorted = true)
    return result["status"] == "AVAILABLE" ? 0 : 1
end

if abspath(PROGRAM_FILE) == @__FILE__
    try
        exit(prepare_runtime_main())
    catch error
        println(stderr, "Could not prepare the requested numerical software: ", sprint(showerror, error))
        exit(1)
    end
end
