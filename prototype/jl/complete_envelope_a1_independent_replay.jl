#!/usr/bin/env julia
"""Fresh, content-bound Julia replay of the frozen complete-envelope A1 root.

This executable is an evidence annex, not a member of the RuntimeContract it
checks.  It reads no prior verdict, replay receipt, capture summary, cache, or
caller-supplied scientific expectation.  Its only operational inputs are the
compact archive directory, the frozen oracle byte file, and a new output path.
"""
module CompleteEnvelopeA1IndependentReplay

import SHA

export ReplayBoundaryRejected, main

struct ReplayBoundaryRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::ReplayBoundaryRejected) =
    print(io, error.message)

_reject(message) = throw(ReplayBoundaryRejected(String(message)))

const EXPECTED_INDEPENDENT_READER_SHA256 =
    "d9e748c3de84cf154e266d9734bd98332f32a15daa13cbb89104d0fa116e0eca"
const EXPECTED_CANONICAL_IDENTITY_SHA256 =
    "d259957cf6b11e0d356529f605ecb05e6732b703b3d3437d54d4f9aa00e72e7d"
const EXPECTED_RECEIPT_SCHEMA_SHA256 =
    "800bd1cb01b41bd35f7b20e85f4210dd843f58479f5881a0837498f8529a3993"
const EXPECTED_PROJECT_TOML_SHA256 =
    "7a42115c361ecb7b07a1730d433aa05a8cfcc63a5f5bb26bad0b8ef9181371c5"
const EXPECTED_MANIFEST_TOML_SHA256 =
    "cf539c9613515c851b95ecf04b25c2e7025ca45befd0594486bc882d6ded37dd"
const EXPECTED_PROJECT_TOML_BYTE_COUNT = 196
const EXPECTED_MANIFEST_TOML_BYTE_COUNT = 11_193
const EXPECTED_JULIA_VERSION = v"1.12.6"

function _capture_preverified_source(path, label, expected_sha256)
    selected = abspath(String(path))
    (ispath(selected) || islink(selected)) ||
        _reject(label * " is missing before module loading")
    islink(selected) &&
        _reject(label * " is a symbolic link before module loading")
    isfile(selected) ||
        _reject(label * " is not a regular file before module loading")
    io = try
        Base.Filesystem.open(
            selected, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                      Base.JL_O_NOFOLLOW)
    catch error
        _reject(label * " could not be opened before module loading: " *
                sprint(showerror, error))
    end
    raw = try
        isfile(io) ||
            _reject(label * " opened as a non-regular file")
        read(io)
    finally
        close(io)
    end
    digest = bytes2hex(SHA.sha256(raw))
    digest == expected_sha256 ||
        _reject(label * " differs from its compiled audited SHA-256")
    (
        path = selected,
        logical_name = String(label),
        raw = raw,
        byte_count = length(raw),
        sha256 = digest,
    )
end

const _PRELOADED_CANONICAL_IDENTITY = _capture_preverified_source(
    joinpath(@__DIR__, "src", "CanonicalIdentity.jl"),
    "prototype/jl/src/CanonicalIdentity.jl",
    EXPECTED_CANONICAL_IDENTITY_SHA256)
const _PRELOADED_INDEPENDENT_READER = _capture_preverified_source(
    joinpath(@__DIR__, "src", "CompleteEnvelopeIndependentReplay.jl"),
    "prototype/jl/src/CompleteEnvelopeIndependentReplay.jl",
    EXPECTED_INDEPENDENT_READER_SHA256)

function _load_preverified_reader()
    mktempdir() do directory
        canonical_path = joinpath(directory, "CanonicalIdentity.jl")
        reader_path = joinpath(
            directory, "CompleteEnvelopeIndependentReplay.jl")
        for (path, source) in (
                (canonical_path, _PRELOADED_CANONICAL_IDENTITY),
                (reader_path, _PRELOADED_INDEPENDENT_READER))
            open(path, "w") do io
                write(io, source.raw)
                flush(io)
            end
            chmod(path, 0o400)
            read(path) == source.raw ||
                _reject(source.logical_name *
                        " changed while materializing measured bytes")
        end
        Base.include(@__MODULE__, reader_path)
    end
end

_load_preverified_reader()
using .CompleteEnvelopeIndependentReplay

const IR = CompleteEnvelopeIndependentReplay

const RECEIPT_SCHEMA =
    "complete-envelope-a1-independent-replay-receipt@v1-candidate"
const RECEIPT_CANONICALIZER = "autotqft-exact-json@v1"
const RECEIPT_DIGEST_ALGORITHM = "sha256"
const RECEIPT_TAG =
    "autotqft-complete-envelope-a1-independent-replay-receipt@v1"
const RECEIPT_PREFIX =
    "complete-envelope-a1-independent-replay-sha256-"
const RECEIPT_AUTHORITY =
    "independent_exact_byte_replay_observation_no_scientific_verdict_" *
    "no_admission_no_writer"
const CLAIM_SCOPE =
    "cr1-old-a1-archive-closure-and-complete-logical-root-byte-roundtrip@v1"
const PROCESS_MODEL =
    "standalone_new_julia_interpreter_no_parent_capability_verdict_or_" *
    "scientific_cache"

const EXPECTED_MANIFEST_ID =
    "closed-artifact-closure-manifest-sha256-" *
    "0c51db2b3620f5eae31b2ee240ba56d952e934e5e3453f93303599def92913e5"
const EXPECTED_LOGICAL_ROOT_ID =
    "complete-envelope-root-sha256-" *
    "3a21124c82d952cbfe60a871747476a8e1b061a3fe0765c0cfdc5fcd61335bdb"
const EXPECTED_RUNTIME_ID =
    "atlas-runtime-contract-v2-sha256-" *
    "6a5798d0e20f76019ecec14a0c97846897bce7b25c850b4e5ca91b221c906a55"
const EXPECTED_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"
const EXPECTED_ORACLE_BYTE_COUNT = 6_942_387_135
const EXPECTED_ORACLE_SHA256 =
    "9f7dc2ce95449e748c01cd6a1552e5581a3f9774317cecfca935420b363e2780"
const SOURCE_SPECS = (
    ("canonical_identity", "prototype/jl/src/CanonicalIdentity.jl"),
    ("execution_driver", "prototype/jl/complete_envelope_a1_independent_replay.jl"),
    ("independent_reader", "prototype/jl/src/CompleteEnvelopeIndependentReplay.jl"),
    ("receipt_schema", "prototype/schemas/complete_envelope_a1_independent_replay_receipt_v1_candidate.schema.json"),
)
const EXPECTED_AUDITED_SOURCE_CONTENT = Dict(
    "canonical_identity" => (
        byte_count = 15_666,
        sha256 = EXPECTED_CANONICAL_IDENTITY_SHA256),
    "independent_reader" => (
        byte_count = 80_546,
        sha256 = EXPECTED_INDEPENDENT_READER_SHA256),
    "receipt_schema" => (
        byte_count = 11_427,
        sha256 = EXPECTED_RECEIPT_SCHEMA_SHA256),
)

struct ExecutionTarget
    manifest_id::String
    root_ids::Vector{String}
    logical_root_id::String
    profile_registry_id::String
    runtime_id::Union{Nothing,String}
    oracle_byte_count::Int
    oracle_sha256::String
    artifact_count::Int
    dependency_occurrence_count::Int
    identity_node_count::Int
    root_direct_identity_occurrence_count::Int
    closure_identity_dependency_occurrence_count::Int
end

const FIXED_TARGET = ExecutionTarget(
    EXPECTED_MANIFEST_ID,
    sort([EXPECTED_RUNTIME_ID, EXPECTED_LOGICAL_ROOT_ID]),
    EXPECTED_LOGICAL_ROOT_ID,
    EXPECTED_PROFILE_REGISTRY_ID,
    EXPECTED_RUNTIME_ID,
    EXPECTED_ORACLE_BYTE_COUNT,
    EXPECTED_ORACLE_SHA256,
    121,
    586,
    58,
    1,
    524,
)

struct FileMeasurement
    role::String
    logical_name::String
    path::String
    byte_count::Int
    sha256::String
end

const _FRESH_EXECUTION_TOKEN = Ref{Any}(nothing)

function _require_dict(value, label)
    value isa AbstractDict || _reject(label * " is not an object")
    all(key -> key isa AbstractString, keys(value)) ||
        _reject(label * " has a non-string key")
    value
end

function _require_keys(value, expected, label)
    object = _require_dict(value, label)
    Set(String.(keys(object))) == Set(String.(expected)) ||
        _reject(label * " has the wrong field set")
    object
end

function _sha256(raw::AbstractVector{UInt8})
    bytes2hex(SHA.sha256(raw))
end

function _canonical_sha256(value)
    _sha256(IR.canonical_stream_bytes(value))
end

function _path_exists(path)
    ispath(path) || islink(path)
end

function _open_regular(path, label)
    _path_exists(path) || _reject(label * " is missing")
    islink(path) && _reject(label * " is a symbolic link")
    isfile(path) || _reject(label * " is not a regular file")
    io = try
        Base.Filesystem.open(
            path, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                  Base.JL_O_NOFOLLOW)
    catch error
        _reject(label * " could not be opened without following links: " *
                sprint(showerror, error))
    end
    isfile(io) || (close(io); _reject(label * " opened as a non-regular file"))
    io
end

function _measure_file(role, logical_name, path)
    selected = abspath(String(path))
    io = _open_regular(selected, String(role))
    context = SHA.SHA2_256_CTX()
    count = 0
    buffer = Vector{UInt8}(undef, 1 << 20)
    try
        while !eof(io)
            read_count = readbytes!(io, buffer)
            read_count == 0 && break
            SHA.update!(context, @view buffer[1:read_count])
            count += read_count
        end
    finally
        close(io)
    end
    FileMeasurement(
        String(role), String(logical_name), selected,
        count, bytes2hex(SHA.digest!(context)))
end

function _measurement_row(measurement::FileMeasurement)
    Dict{String,Any}(
        "role" => measurement.role,
        "logical_name" => measurement.logical_name,
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _content_row(measurement::FileMeasurement)
    Dict{String,Any}(
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _assert_measurements_stable(measurements)
    for expected in measurements
        actual = _measure_file(expected.role, expected.logical_name, expected.path)
        actual.byte_count == expected.byte_count &&
            actual.sha256 == expected.sha256 ||
            _reject(expected.role * " changed during replay")
    end
    nothing
end

function _candidate_paths()
    project_directory = @__DIR__
    Dict{String,String}(
        "execution_driver" => abspath(@__FILE__),
        "independent_reader" => abspath(joinpath(
            project_directory, "src", "CompleteEnvelopeIndependentReplay.jl")),
        "canonical_identity" => abspath(joinpath(
            project_directory, "src", "CanonicalIdentity.jl")),
        "receipt_schema" => abspath(joinpath(
            dirname(project_directory), "schemas",
            "complete_envelope_a1_independent_replay_receipt_" *
            "v1_candidate.schema.json")),
        "project_toml" => abspath(joinpath(project_directory, "Project.toml")),
        "manifest_toml" => abspath(joinpath(project_directory, "Manifest.toml")),
    )
end

function _julia_executable_path()
    abspath(joinpath(Sys.BINDIR, Base.julia_exename()))
end

function _julia_sysimage_path()
    pointer = Base.JLOptions().image_file
    pointer == C_NULL && _reject("Julia process has no bound sysimage")
    abspath(unsafe_string(pointer))
end

function _measure_execution_bindings()
    paths = _candidate_paths()
    sources = [
        _measure_file(role, logical_name, paths[role])
        for (role, logical_name) in SOURCE_SPECS]
    sort!(sources; by = item -> (item.role, item.logical_name))
    for source in sources
        expected = get(EXPECTED_AUDITED_SOURCE_CONTENT, source.role, nothing)
        expected === nothing && continue
        source.byte_count == expected.byte_count &&
            source.sha256 == expected.sha256 || _reject(
            source.logical_name * " differs from its compiled audited SHA-256")
    end
    for (source, preloaded) in (
            (only(item for item in sources
                  if item.role == "canonical_identity"),
             _PRELOADED_CANONICAL_IDENTITY),
            (only(item for item in sources
                  if item.role == "independent_reader"),
             _PRELOADED_INDEPENDENT_READER))
        source.byte_count == preloaded.byte_count &&
            source.sha256 == preloaded.sha256 ||
            _reject(source.logical_name *
                    " changed after measured-buffer module loading")
    end

    candidate_project = _measure_file(
        "project_toml", "prototype/jl/Project.toml", paths["project_toml"])
    candidate_manifest = _measure_file(
        "manifest_toml", "prototype/jl/Manifest.toml", paths["manifest_toml"])
    candidate_project.byte_count == EXPECTED_PROJECT_TOML_BYTE_COUNT &&
        candidate_project.sha256 == EXPECTED_PROJECT_TOML_SHA256 ||
        _reject("candidate Project.toml differs from its compiled audited SHA-256")
    candidate_manifest.byte_count == EXPECTED_MANIFEST_TOML_BYTE_COUNT &&
        candidate_manifest.sha256 == EXPECTED_MANIFEST_TOML_SHA256 ||
        _reject("candidate Manifest.toml differs from its compiled audited SHA-256")
    active_project_path = Base.active_project()
    active_project_path === nothing && _reject("Julia has no active project")
    active_project = _measure_file(
        "active_project_toml", "prototype/jl/Project.toml",
        active_project_path)
    active_manifest_path = joinpath(dirname(active_project_path), "Manifest.toml")
    active_manifest = _measure_file(
        "active_manifest_toml", "prototype/jl/Manifest.toml",
        active_manifest_path)
    _content_row(active_project) == _content_row(candidate_project) ||
        _reject("active Project.toml differs from the candidate bytes")
    _content_row(active_manifest) == _content_row(candidate_manifest) ||
        _reject("active Manifest.toml differs from the candidate bytes")

    executable = _measure_file(
        "julia_executable", "julia-executable", _julia_executable_path())
    sysimage = _measure_file(
        "julia_sysimage", "julia-sysimage", _julia_sysimage_path())
    VERSION == EXPECTED_JULIA_VERSION ||
        _reject("Julia version differs from the compiled audited version")

    source_rows = [_measurement_row(item) for item in sources]
    implementation = Dict{String,Any}(
        "language" => "Julia",
        "source_bundle_sha256" => _canonical_sha256(source_rows),
        "source_files" => source_rows,
        "reader_loading_model" =>
            "compiled-sha-verified-private-exact-byte-copy-before-module-evaluation",
        "driver_binding_model" =>
            "measured-before-archive-replay-and-rehashed-after-oracle-comparison",
        "non_driver_compiled_sha256_enforced" => true,
        "python_loaded" => false,
        "python_subprocess_consumed" => false,
        "archive_runtime_selected_reader" => false)
    commands = Base.unsafe_load_commands(Base.JLOptions().commands)
    isempty(commands) ||
        _reject("Julia -L/-e load or eval commands are forbidden")
    environment = Dict{String,Any}(
        "project_toml" => _content_row(candidate_project),
        "manifest_toml" => _content_row(candidate_manifest),
        "active_project_bytes_match_candidate" => true,
        "julia_executable" => _content_row(executable),
        "julia_sysimage" => _content_row(sysimage),
        "julia_implementation" => "Julia",
        "julia_version" => string(VERSION),
        "manifest_julia_version" => string(EXPECTED_JULIA_VERSION),
        "kernel" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "word_size_bits" => Sys.WORD_SIZE,
        "julia_threads" => Threads.nthreads(),
        "eval_or_load_command_count" => 0,
        "startup_file" => false,
        "history_file" => false)
    measurements = vcat(
        sources,
        [candidate_project, candidate_manifest,
         active_project, active_manifest, executable, sysimage])
    (
        implementation = implementation,
        environment = environment,
        measurements = measurements,
    )
end

function _target_document(target::ExecutionTarget)
    Dict{String,Any}(
        "closure_manifest_id" => target.manifest_id,
        "manifest_root_ids" => copy(target.root_ids),
        "logical_root_id" => target.logical_root_id,
        "profile_registry_id" => target.profile_registry_id,
        "runtime_contract_id" => target.runtime_id,
        "oracle_exact_byte_count" => target.oracle_byte_count,
        "oracle_exact_sha256" => target.oracle_sha256)
end

function _validate_oracle_metadata(path, target::ExecutionTarget)
    selected = abspath(String(path))
    io = _open_regular(selected, "oracle byte stream")
    try
        stat(io).size == target.oracle_byte_count ||
            _reject("oracle file size differs from the compiled target")
    finally
        close(io)
    end
    selected
end

function _execute_target(archive_directory, oracle_path, target::ExecutionTarget)
    oracle = _validate_oracle_metadata(oracle_path, target)
    resolved = IR.verify_archive(
        archive_directory, target.manifest_id;
        validate_identities = false)
    resolved.root_ids == target.root_ids ||
        _reject("archive roots differ from the compiled target")
    resolved.registry["registry_id"] == target.profile_registry_id ||
        _reject("archive profile registry differs from the compiled target")
    length(resolved.references) == target.artifact_count ||
        _reject("archive artifact count differs from the compiled target")
    resolved.manifest["body"]["dependency_occurrence_count"] ==
        target.dependency_occurrence_count ||
        _reject("archive dependency count differs from the compiled target")
    !resolved.external_profile_handlers_used ||
        _reject("archive replay used an external profile handler")
    target.logical_root_id in resolved.root_ids ||
        _reject("compiled logical root is absent from the archive")
    if target.runtime_id !== nothing
        target.runtime_id in resolved.root_ids ||
            _reject("compiled Runtime root is absent from the archive")
        runtime = get(resolved.documents, target.runtime_id, nothing)
        runtime isa AbstractDict &&
            get(runtime, "runtime_id", nothing) == target.runtime_id ||
            _reject("compiled Runtime root is not independently resolved")
    end
    identity_count = count(
        reference["artifact_schema"] == IR.IDENTITY_NODE_SCHEMA
        for reference in values(resolved.references))
    identity_count == target.identity_node_count ||
        _reject("archive identity-node count differs from the compiled target")
    root = get(resolved.documents, target.logical_root_id, nothing)
    root isa AbstractDict || _reject("logical-root document is unresolved")
    root["body"]["identity_occurrence_count"] ==
        target.root_direct_identity_occurrence_count ||
        _reject(
            "logical-root direct occurrence count differs from the compiled target")
    closure_identity_dependency_count = count(
        edge["role"] in ("root_identity", "identity_dependency")
        for edge in resolved.manifest["body"]["dependency_occurrences"])
    closure_identity_dependency_count ==
        target.closure_identity_dependency_occurrence_count ||
        _reject(
            "closure identity-dependency count differs from the compiled target")
    root["body"]["expanded_root_byte_count"] == target.oracle_byte_count &&
        root["body"]["expanded_root_sha256"] == target.oracle_sha256 ||
        _reject("logical root differs from the compiled oracle accounting")

    # This is the sole complete expanded-stream traversal in the driver.
    comparison = IR.compare_logical_root_oracle(
        resolved, target.logical_root_id, oracle)
    comparison.exact_byte_match &&
        comparison.byte_count == target.oracle_byte_count &&
        comparison.sha256 == target.oracle_sha256 ||
        _reject("independent oracle comparison changed its exact result")
    !comparison.category_algebra_recomputed &&
        !comparison.scientific_authority &&
        !comparison.admission_authority &&
        !comparison.writer_authority &&
        !comparison.product_authority ||
        _reject("independent oracle comparison crossed its authority")
    Dict{String,Any}(
        "artifact_count" => target.artifact_count,
        "dependency_occurrence_count" =>
            target.dependency_occurrence_count,
        "identity_node_count" => target.identity_node_count,
        "root_direct_identity_occurrence_count" =>
            target.root_direct_identity_occurrence_count,
        "closure_identity_dependency_occurrence_count" =>
            target.closure_identity_dependency_occurrence_count,
        "complete_exact_byte_stream_compared" => true,
        "exact_byte_count" => comparison.byte_count,
        "exact_sha256" => comparison.sha256,
        "exact_byte_match" => true,
        "external_profile_handlers_used" => false,
        "bindings_stable_through_execution" => true)
end

function _receipt_id(body)
    RECEIPT_PREFIX * _canonical_sha256(Any[RECEIPT_TAG, body])
end

function _process_document()
    Dict{String,Any}(
        "process_model" => PROCESS_MODEL,
        "fresh_process" => true,
        "parent_process_capability_consumed" => false,
        "prior_verdict_consumed" => false,
        "prior_receipt_consumed" => false,
        "scientific_cache_consumed" => false,
        "caller_supplied_result_consumed" => false)
end

function _build_receipt(implementation, environment, result; token=nothing)
    token === _FRESH_EXECUTION_TOKEN[] && token !== nothing ||
        _reject("only the standalone fresh-process entrypoint can mint a receipt")
    body = Dict{String,Any}(
        "activation" => "proposal-only",
        "authority" => RECEIPT_AUTHORITY,
        "claim_scope" => CLAIM_SCOPE,
        "implementation_binding" => implementation,
        "runtime_environment" => environment,
        "input_binding" => _target_document(FIXED_TARGET),
        "result" => result,
        "process" => _process_document(),
        "independent_implementation" => true,
        "independent_evidence" => true,
        "independent_evidence_scope" => CLAIM_SCOPE,
        "category_algebra_recomputed" => false,
        "released_authority" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" => RECEIPT_SCHEMA,
        "canonicalizer" => RECEIPT_CANONICALIZER,
        "digest_algorithm" => RECEIPT_DIGEST_ALGORITHM,
        "receipt_id" => _receipt_id(body),
        "body" => body)
end

function _validate_content_row(value, label)
    row = _require_keys(value, ("byte_count", "sha256"), label)
    row["byte_count"] isa Integer && !(row["byte_count"] isa Bool) &&
        row["byte_count"] >= 0 || _reject(label * " byte count is invalid")
    row["sha256"] isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(row["sha256"])) ||
        _reject(label * " digest is invalid")
    row
end

function _validate_receipt(
        receipt; expected_implementation=nothing, expected_environment=nothing)
    object = _require_keys(
        receipt,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "independent replay receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == RECEIPT_CANONICALIZER &&
        object["digest_algorithm"] == RECEIPT_DIGEST_ALGORITHM ||
        _reject("independent replay receipt protocol changed")
    body = _require_keys(
        object["body"],
        (
            "activation", "authority", "claim_scope",
            "implementation_binding", "runtime_environment",
            "input_binding", "result", "process",
            "independent_implementation", "independent_evidence",
            "independent_evidence_scope", "category_algebra_recomputed",
            "released_authority", "scientific_authority",
            "category_identity_authority", "equivalence_authority",
            "admission_authority", "writer_authority", "product_authority",
        ),
        "independent replay receipt body")
    body["activation"] == "proposal-only" &&
        body["authority"] == RECEIPT_AUTHORITY &&
        body["claim_scope"] == CLAIM_SCOPE &&
        body["independent_evidence_scope"] == CLAIM_SCOPE ||
        _reject("independent replay receipt scope or authority changed")
    body["independent_implementation"] === true &&
        body["independent_evidence"] === true ||
        _reject("independent replay receipt lost its scoped evidence flags")
    for flag in (
            "category_algebra_recomputed", "released_authority",
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "writer_authority", "product_authority")
        body[flag] === false ||
            _reject("independent replay receipt crossed " * flag)
    end

    implementation = _require_keys(
        body["implementation_binding"],
        (
            "language", "source_bundle_sha256", "source_files",
            "reader_loading_model", "driver_binding_model",
            "non_driver_compiled_sha256_enforced",
            "python_loaded", "python_subprocess_consumed",
            "archive_runtime_selected_reader",
        ),
        "implementation binding")
    implementation["language"] == "Julia" ||
        _reject("independent implementation language changed")
    implementation["reader_loading_model"] ==
        "compiled-sha-verified-private-exact-byte-copy-before-module-evaluation" &&
        implementation["driver_binding_model"] ==
        "measured-before-archive-replay-and-rehashed-after-oracle-comparison" &&
        implementation["non_driver_compiled_sha256_enforced"] === true ||
        _reject("independent implementation loading or binding model changed")
    for flag in (
            "python_loaded", "python_subprocess_consumed",
            "archive_runtime_selected_reader")
        implementation[flag] === false ||
            _reject("independent implementation crossed " * flag)
    end
    source_rows = implementation["source_files"]
    source_rows isa AbstractVector && length(source_rows) == 4 ||
        _reject("independent source closure has the wrong cardinality")
    source_keys = Tuple{String,String}[]
    for row in source_rows
        item = _require_keys(
            row, ("role", "logical_name", "byte_count", "sha256"),
            "independent source row")
        item["role"] isa AbstractString &&
            item["logical_name"] isa AbstractString ||
            _reject("independent source row has an invalid name")
        _validate_content_row(Dict{String,Any}(
            "byte_count" => item["byte_count"],
            "sha256" => item["sha256"]), "independent source row")
        role = String(item["role"])
        expected = get(EXPECTED_AUDITED_SOURCE_CONTENT, role, nothing)
        if expected !== nothing
            item["byte_count"] == expected.byte_count &&
                item["sha256"] == expected.sha256 ||
                _reject(
                    "independent source row differs from compiled audited content")
        end
        push!(source_keys, (role, String(item["logical_name"])))
    end
    source_keys == sort(collect(SOURCE_SPECS)) ||
        _reject("independent source rows differ from the compiled source closure")
    implementation["source_bundle_sha256"] ==
        _canonical_sha256(source_rows) ||
        _reject("independent source bundle digest changed")
    expected_implementation === nothing ||
        implementation == expected_implementation ||
        _reject("receipt implementation differs from same-process measurements")

    environment = _require_keys(
        body["runtime_environment"],
        (
            "project_toml", "manifest_toml",
            "active_project_bytes_match_candidate", "julia_executable",
            "julia_sysimage", "julia_implementation", "julia_version",
            "manifest_julia_version", "kernel", "architecture",
            "word_size_bits", "julia_threads", "eval_or_load_command_count",
            "startup_file", "history_file",
        ),
        "runtime environment")
    for field in (
            "project_toml", "manifest_toml", "julia_executable",
            "julia_sysimage")
        _validate_content_row(environment[field], "runtime " * field)
    end
    environment["project_toml"] == Dict{String,Any}(
        "byte_count" => EXPECTED_PROJECT_TOML_BYTE_COUNT,
        "sha256" => EXPECTED_PROJECT_TOML_SHA256) ||
        _reject("receipt Project.toml differs from compiled audited content")
    environment["manifest_toml"] == Dict{String,Any}(
        "byte_count" => EXPECTED_MANIFEST_TOML_BYTE_COUNT,
        "sha256" => EXPECTED_MANIFEST_TOML_SHA256) ||
        _reject("receipt Manifest.toml differs from compiled audited content")
    environment["active_project_bytes_match_candidate"] === true &&
        environment["julia_implementation"] == "Julia" &&
        environment["julia_version"] == string(EXPECTED_JULIA_VERSION) &&
        environment["manifest_julia_version"] ==
        string(EXPECTED_JULIA_VERSION) &&
        environment["word_size_bits"] in (32, 64, 128) &&
        environment["julia_threads"] isa Integer &&
        environment["julia_threads"] >= 1 &&
        environment["eval_or_load_command_count"] == 0 &&
        environment["startup_file"] === false &&
        environment["history_file"] === false ||
        _reject("runtime environment crossed its exact execution contract")
    for field in ("julia_version", "kernel", "architecture")
        environment[field] isa AbstractString && !isempty(environment[field]) ||
            _reject("runtime environment " * field * " is invalid")
    end
    expected_environment === nothing || environment == expected_environment ||
        _reject("receipt environment differs from same-process measurements")

    body["input_binding"] == _target_document(FIXED_TARGET) ||
        _reject("receipt input differs from the compiled frozen target")
    result = _require_keys(
        body["result"],
        (
            "artifact_count", "dependency_occurrence_count",
            "identity_node_count", "root_direct_identity_occurrence_count",
            "closure_identity_dependency_occurrence_count",
            "complete_exact_byte_stream_compared", "exact_byte_count",
            "exact_sha256", "exact_byte_match",
            "external_profile_handlers_used",
            "bindings_stable_through_execution",
        ),
        "independent replay result")
    result == Dict{String,Any}(
        "artifact_count" => FIXED_TARGET.artifact_count,
        "dependency_occurrence_count" =>
            FIXED_TARGET.dependency_occurrence_count,
        "identity_node_count" => FIXED_TARGET.identity_node_count,
        "root_direct_identity_occurrence_count" =>
            FIXED_TARGET.root_direct_identity_occurrence_count,
        "closure_identity_dependency_occurrence_count" =>
            FIXED_TARGET.closure_identity_dependency_occurrence_count,
        "complete_exact_byte_stream_compared" => true,
        "exact_byte_count" => FIXED_TARGET.oracle_byte_count,
        "exact_sha256" => FIXED_TARGET.oracle_sha256,
        "exact_byte_match" => true,
        "external_profile_handlers_used" => false,
        "bindings_stable_through_execution" => true) ||
        _reject("independent replay result changed")

    process = _require_keys(
        body["process"],
        (
            "process_model", "fresh_process",
            "parent_process_capability_consumed", "prior_verdict_consumed",
            "prior_receipt_consumed", "scientific_cache_consumed",
            "caller_supplied_result_consumed",
        ),
        "independent replay process")
    process["process_model"] == PROCESS_MODEL &&
        process["fresh_process"] === true ||
        _reject("independent replay process model changed")
    for field in (
            "parent_process_capability_consumed", "prior_verdict_consumed",
            "prior_receipt_consumed", "scientific_cache_consumed",
            "caller_supplied_result_consumed")
        process[field] === false ||
            _reject("independent replay consumed " * field)
    end
    object["receipt_id"] == _receipt_id(body) ||
        _reject("independent replay receipt ID does not bind its body")
    object
end

function _ensure_output_absent(path)
    selected = abspath(String(path))
    _path_exists(selected) &&
        _reject("receipt output already exists; no prior verdict is consumed")
    directory = dirname(selected)
    _path_exists(directory) || _reject("receipt output directory is missing")
    islink(directory) && _reject("receipt output directory is a symbolic link")
    isdir(directory) || _reject("receipt output parent is not a directory")
    selected
end

function _fsync(io, label)
    result = ccall(:fsync, Cint, (Cint,), fd(io))
    result == 0 || _reject(label * " fsync failed")
    nothing
end

function _fsync_directory(path)
    io = try
        Base.Filesystem.open(
            path, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                  Base.JL_O_NOFOLLOW)
    catch error
        _reject("receipt directory could not be opened without links: " *
                sprint(showerror, error))
    end
    try
        _fsync(io, "receipt directory")
    finally
        close(io)
    end
    nothing
end

function _file_identity(path)
    info = lstat(path)
    (device = info.device, inode = info.inode)
end

function _path_has_identity(path, identity)
    try
        current = _file_identity(path)
        current.device == identity.device && current.inode == identity.inode
    catch
        false
    end
end

function _publish_receipt_with_directory_sync(
        path, receipt, directory_sync!::Function)
    output = _ensure_output_absent(path)
    raw = IR.canonical_stream_bytes(_validate_receipt(receipt))
    directory = dirname(output)
    temporary, io = mktemp(directory; cleanup=false)
    linked = false
    temporary_identity = nothing
    try
        write(io, raw)
        flush(io)
        _fsync(io, "receipt file")
        close(io)
        temporary_identity = _file_identity(temporary)
        _path_exists(output) &&
            _reject("receipt output appeared before publication")
        try
            Base.Filesystem.hardlink(temporary, output)
        catch error
            _reject("receipt publication refused an existing output: " *
                    sprint(showerror, error))
        end
        linked = true
        _path_has_identity(output, temporary_identity) ||
            _reject("receipt output identity changed during publication")
        rm(temporary)
        directory_sync!(directory)
        return output
    catch error
        isopen(io) && try
            close(io)
        catch
        end
        rollback_messages = String[]
        if linked && temporary_identity !== nothing &&
                _path_has_identity(output, temporary_identity)
            try
                rm(output)
            catch rollback_error
                push!(rollback_messages,
                      "owned output removal failed: " *
                      sprint(showerror, rollback_error))
            end
        end
        if linked
            try
                directory_sync!(directory)
            catch rollback_error
                push!(rollback_messages,
                      "rollback directory fsync failed: " *
                      sprint(showerror, rollback_error))
            end
        end
        if _path_exists(temporary)
            try
                rm(temporary)
            catch cleanup_error
                push!(rollback_messages,
                      "temporary cleanup failed: " *
                      sprint(showerror, cleanup_error))
            end
        end
        detail = isempty(rollback_messages) ? "" :
            "; " * join(rollback_messages, "; ")
        _reject("receipt publication did not complete durably: " *
                sprint(showerror, error) * detail)
    end
end

_publish_receipt(path, receipt) =
    _publish_receipt_with_directory_sync(path, receipt, _fsync_directory)

function _require_fresh_entrypoint()
    abspath(PROGRAM_FILE) == abspath(@__FILE__) ||
        _reject("independent replay must be the Julia program entrypoint")
    options = Base.JLOptions()
    options.startupfile == 2 ||
        _reject("independent replay requires --startup-file=no")
    options.historyfile == 0 ||
        _reject("independent replay requires --history-file=no")
    options.isinteractive == 0 ||
        _reject("independent replay cannot run interactively")
    isempty(Base.unsafe_load_commands(options.commands)) ||
        _reject("independent replay forbids Julia -L/-e load or eval commands")
    _FRESH_EXECUTION_TOKEN[] === nothing ||
        _reject("fresh execution token was already initialized")
    token = Ref{Nothing}()
    _FRESH_EXECUTION_TOKEN[] = token
    token
end

function main(arguments=ARGS)
    token = _require_fresh_entrypoint()
    length(arguments) == 3 || _reject(
        "usage: complete_envelope_a1_independent_replay.jl " *
        "ARCHIVE_DIRECTORY ORACLE_FILE NEW_RECEIPT_OUTPUT")
    archive_directory, oracle_path, output_path = String.(arguments)
    output = _ensure_output_absent(output_path)
    bindings = _measure_execution_bindings()
    result = _execute_target(archive_directory, oracle_path, FIXED_TARGET)
    _assert_measurements_stable(bindings.measurements)
    receipt = _build_receipt(
        bindings.implementation, bindings.environment, result; token=token)
    _validate_receipt(
        receipt;
        expected_implementation=bindings.implementation,
        expected_environment=bindings.environment)
    _publish_receipt(output, receipt)
    println(receipt["receipt_id"])
    receipt
end

end


if abspath(PROGRAM_FILE) == @__FILE__
    CompleteEnvelopeA1IndependentReplay.main()
end
