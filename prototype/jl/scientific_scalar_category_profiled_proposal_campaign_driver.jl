#!/usr/bin/env julia

"""One-request, diagnostic-only profiled scalar-F proposal worker.

This driver exists only for the R4_005 presolve experiment.  It validates an
exact source-blind environment before printing READY, writes the proposal to a
file so solver progress on stdout cannot corrupt JSON transport, and accepts
exactly one fusion request.  It grants no verdict or downstream authority.
"""

include(joinpath(@__DIR__, "scientific_scalar_category_proposal_campaign_driver.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
import SHA

const PROFILED_DRIVER_SCHEMA =
    "scientific-scalar-category-profiled-proposal-driver-profile@v1-candidate"
const PROFILED_READY = "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_READY"

_sha256hex(raw) = bytes2hex(SHA.sha256(raw))

function _read_exact_json(path)
    raw = read(path)
    # String(::Vector{UInt8}) may take ownership and empty the vector.  Keep
    # the original bytes intact for the exact canonical-byte comparison.
    document = JSON.parse(String(copy(raw)))
    Vector{UInt8}(codeunits(Solve._cjson(document))) == raw ||
        error("profiled proposal driver input is not canonical JSON")
    document
end

function _string_dict(value, label)
    value isa AbstractDict || error("$label is not an object")
    result = Dict{String,String}()
    for (key, item) in value
        key isa String && item isa String ||
            error("$label is not an exact string mapping")
        result[key] = item
    end
    result
end

function _string_vector(value, label)
    value isa AbstractVector || error("$label is not a list")
    all(item -> item isa String, value) ||
        error("$label is not an exact string list")
    result = String.(value)
    length(result) == length(unique(result)) || error("$label repeats a key")
    result == sort(result) || error("$label is not sorted")
    result
end

function _validate_profile(root, repository)
    profile_path = _campaign_path(
        root, joinpath(root, "child-profile.json"); must_exist = true)
    profile = _read_exact_json(profile_path)
    required = Set([
        "schema", "profile", "profile_environment", "profile_sha256",
        "registry_sha256", "scrub_keys", "thread_environment",
        "source_blind", "diagnostic_only", "solver_executed",
        "verifier_executed", "scientific_authority", "coverage_authority",
        "identity_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority"])
    profile isa AbstractDict && Set(keys(profile)) == required ||
        error("profiled proposal driver profile fields changed")
    profile["schema"] == PROFILED_DRIVER_SCHEMA ||
        error("profiled proposal driver schema changed")
    profile["profile"] ==
        "reviewed-exact-scalar-fr-presolve@v2-candidate" ||
        error("profiled proposal driver selected another solver profile")
    profile["source_blind"] === true &&
        profile["diagnostic_only"] === true &&
        profile["solver_executed"] === false &&
        profile["verifier_executed"] === false ||
        error("profiled proposal driver lifecycle flags changed")
    false_fields = (
        "scientific_authority", "coverage_authority", "identity_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority")
    all(field -> profile[field] === false, false_fields) ||
        error("profiled proposal driver crossed an authority boundary")

    installed = _string_dict(profile["profile_environment"], "profile environment")
    length(installed) == 14 || error("profiled solver environment is not 14-key")
    scrub_keys = _string_vector(profile["scrub_keys"], "profile scrub keys")
    threads = _string_dict(profile["thread_environment"], "thread environment")
    for (key, value) in installed
        get(ENV, key, nothing) == value ||
            error("profiled solver environment differs in child")
    end
    forbidden = setdiff(Set(scrub_keys), Set(keys(installed)))
    any(key -> haskey(ENV, key), forbidden) &&
        error("profiled proposal child retained a scrubbed source control")
    for (key, value) in threads
        get(ENV, key, nothing) == value ||
            error("profiled proposal child thread environment changed")
    end
    profile_rows = Any[[key, installed[key]] for key in sort(collect(keys(installed)))]
    profile_digest = _sha256hex(Vector{UInt8}(codeunits(Solve._cjson(Any[
        "autotqft-causal-proposal-solver-profile@v2", profile_rows]))))
    profile_digest == profile["profile_sha256"] ||
        error("profiled proposal child profile digest changed")
    registry_path = joinpath(repository, "prototype", "theory_boundary_registry.json")
    isfile(registry_path) && realpath(registry_path) == abspath(registry_path) ||
        error("profiled proposal child registry is absent or indirect")
    registry_digest = _sha256hex(read(registry_path))
    registry_digest == profile["registry_sha256"] ||
        error("profiled proposal child registry digest changed")
    profile, profile_digest, registry_digest
end

function _write_new_canonical(path, document)
    ispath(path) && error("profiled proposal durable leaf already exists")
    temporary = path * ".tmp"
    ispath(temporary) && error("profiled proposal temporary leaf already exists")
    handle = Base.Filesystem.open(
        temporary,
        Base.JL_O_WRONLY | Base.JL_O_CREAT | Base.JL_O_EXCL |
        Base.JL_O_CLOEXEC | Base.JL_O_NOFOLLOW,
        0o600)
    completed = false
    try
        write(handle, Solve._cjson(document))
        flush(handle)
        ccall(:fsync, Cint, (Cint,), fd(handle)) == 0 ||
            error("profiled proposal durable leaf fsync failed")
        completed = true
    finally
        close(handle)
        if !completed && isfile(temporary) && !islink(temporary)
            rm(temporary)
        end
    end
    mv(temporary, path)
end

function main_profiled_campaign()
    length(ARGS) == 1 || error(
        "usage: scientific_scalar_category_profiled_proposal_campaign_driver.jl SESSION_ROOT")
    session_root = realpath(ARGS[1])
    isdir(session_root) || error("profiled proposal session root is absent")
    repository = realpath(joinpath(@__DIR__, "..", ".."))
    profile, profile_digest, registry_digest =
        _validate_profile(session_root, repository)

    runtime = ExactRuntimeProbe.observe_julia_runtime()
    attestation = Dict{String,Any}(
        "schema" =>
            "scientific-scalar-category-profiled-proposal-startup-attestation@v1-candidate",
        "profile" => profile["profile"],
        "profile_sha256" => profile_digest,
        "registry_sha256" => registry_digest,
        "profile_environment" => profile["profile_environment"],
        "thread_environment" => profile["thread_environment"],
        "runtime" => runtime,
        "source_blind" => true,
        "diagnostic_only" => true,
        "scientific_authority" => false,
        "coverage_authority" => false,
        "identity_authority" => false,
        "admission_authority" => false,
        "release_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    _write_new_canonical(
        joinpath(session_root, "startup-attestation.json"), attestation)
    println(PROFILED_READY * " " * profile_digest * " " * registry_digest)
    flush(stdout)

    proposed = false
    for line in eachline(stdin)
        command = _campaign_command(line, session_root)
        request_id = command["request_id"]
        if command["command"] == "close"
            proposed || error("profiled proposal child closed before its sole request")
            println("AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED " * request_id)
            flush(stdout)
            return
        end
        !proposed || error("profiled proposal child received more than one request")
        command["mode"] == "fusion" ||
            error("profiled proposal experiment accepts scalar F only")
        request_id == "request-000001" ||
            error("profiled proposal experiment request identity changed")
        proposed = true
        result = proposal_request(command["mode"], command["input_path"])
        ispath(command["output_path"]) &&
            error("profiled proposal output appeared before write")
        _write_new_canonical(command["output_path"], result)
        println("AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT " * request_id)
        flush(stdout)
    end
    error("profiled proposal command stream ended without explicit close")
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main_profiled_campaign()
