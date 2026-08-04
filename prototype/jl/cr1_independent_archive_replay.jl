#!/usr/bin/env julia
"""Fresh, content-bound independent replay of one fixed CR-1 archive target.

This executable independently validates CR-1 archive bytes, the fixed profile
registry, embedded references, dependency extraction, and the scalar or A1
cross-document route.  It does not recompute category algebra and grants no
scientific, category-identity, admission, writer, release, or product authority.
"""
module CR1IndependentArchiveReplay

import SHA
import Libdl

export ReplayBoundaryRejected, main

struct ReplayBoundaryRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::ReplayBoundaryRejected) =
    print(io, error.message)

_reject(message) = throw(ReplayBoundaryRejected(String(message)))

const EXPECTED_INDEPENDENT_READER_SHA256 =
    "6c07c1689cf4c0414766a1a468188aabdbd3df3cac03ed0c8ae265e88d19d16c"
const EXPECTED_CANONICAL_IDENTITY_SHA256 =
    "d259957cf6b11e0d356529f605ecb05e6732b703b3d3437d54d4f9aa00e72e7d"
const EXPECTED_RECEIPT_SCHEMA_SHA256 =
    "f09c9554495aaaaf4a590fbb487072b63614e8d9db820dc340411c50410ae082"
const EXPECTED_PROJECT_TOML_SHA256 =
    "7a42115c361ecb7b07a1730d433aa05a8cfcc63a5f5bb26bad0b8ef9181371c5"
const EXPECTED_MANIFEST_TOML_SHA256 =
    "cf539c9613515c851b95ecf04b25c2e7025ca45befd0594486bc882d6ded37dd"
const EXPECTED_CANONICAL_IDENTITY_BYTE_COUNT = 15_666
const EXPECTED_INDEPENDENT_READER_BYTE_COUNT = 202_178
const EXPECTED_RECEIPT_SCHEMA_BYTE_COUNT = 15_127
const EXPECTED_PROJECT_TOML_BYTE_COUNT = 196
const EXPECTED_MANIFEST_TOML_BYTE_COUNT = 11_193
const EXPECTED_JULIA_VERSION = v"1.12.6"

function _capture_preverified_source(path, logical_name, expected_sha256)
    selected = abspath(String(path))
    (ispath(selected) || islink(selected)) ||
        _reject(logical_name * " is missing before module loading")
    islink(selected) &&
        _reject(logical_name * " is a symbolic link before module loading")
    isfile(selected) ||
        _reject(logical_name * " is not a regular file before module loading")
    io = try
        Base.Filesystem.open(
            selected, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                      Base.JL_O_NOFOLLOW)
    catch error
        _reject(logical_name * " could not be opened before module loading: " *
                sprint(showerror, error))
    end
    raw = try
        isfile(io) || _reject(logical_name * " opened as a non-regular file")
        read(io)
    finally
        close(io)
    end
    digest = bytes2hex(SHA.sha256(raw))
    digest == expected_sha256 ||
        _reject(logical_name * " differs from its compiled audited SHA-256")
    (
        path = selected,
        logical_name = String(logical_name),
        raw = raw,
        byte_count = length(raw),
        sha256 = digest,
    )
end

struct SourceTreeMeasurement
    name::String
    path::String
    entrypoint::String
    entry_count::Int
    byte_count::Int
    sha256::String
end

function _update_tree_digest_field!(context, value)
    raw = Vector{UInt8}(codeunits(String(value)))
    SHA.update!(context, Vector{UInt8}(codeunits(string(length(raw)))))
    SHA.update!(context, UInt8[0x3a])
    SHA.update!(context, raw)
    nothing
end

function _measure_tree_file(path, label)
    io = try
        Base.Filesystem.open(
            path, Base.JL_O_RDONLY | Base.JL_O_CLOEXEC |
                  Base.JL_O_NOFOLLOW)
    catch error
        _reject(label * " could not be opened without following links: " *
                sprint(showerror, error))
    end
    context = SHA.SHA2_256_CTX()
    count = 0
    buffer = Vector{UInt8}(undef, 1 << 20)
    try
        isfile(io) || _reject(label * " opened as a non-regular file")
        while !eof(io)
            read_count = readbytes!(io, buffer)
            read_count == 0 && break
            SHA.update!(context, @view buffer[1:read_count])
            count += read_count
        end
    finally
        close(io)
    end
    (byte_count=count, sha256=bytes2hex(SHA.digest!(context)))
end

function _measure_package_source_tree(spec)
    package_id = Base.PkgId(Base.UUID(spec.uuid), spec.name)
    entrypoint_path = Base.locate_package(package_id)
    entrypoint_path === nothing &&
        _reject(spec.name * " package source is not locatable")
    root = dirname(dirname(entrypoint_path))
    islink(root) && _reject(spec.name * " package root is a symbolic link")
    isdir(root) || _reject(spec.name * " package root is not a directory")
    relative_entrypoint = replace(relpath(entrypoint_path, root), '\\' => '/')
    relative_entrypoint == spec.entrypoint ||
        _reject(spec.name * " package entrypoint changed")

    rows = NamedTuple[]
    for (directory, directories, files) in
            walkdir(root; topdown=true, follow_symlinks=false)
        sort!(directories)
        sort!(files)
        for leaf in vcat(directories, files)
            path = joinpath(directory, leaf)
            info = lstat(path)
            relative = replace(relpath(path, root), '\\' => '/')
            if islink(path)
                push!(rows, (
                    kind="symlink", path=relative, executable=false,
                    byte_count=0, digest=readlink(path)))
            elseif isfile(path)
                measured = _measure_tree_file(
                    path, spec.name * " package source " * relative)
                push!(rows, (
                    kind="file", path=relative,
                    executable=(info.mode & 0o111) != 0,
                    byte_count=measured.byte_count,
                    digest=measured.sha256))
            elseif isdir(path)
                push!(rows, (
                    kind="directory", path=relative, executable=false,
                    byte_count=0, digest=""))
            else
                _reject(spec.name * " package tree has a special file")
            end
        end
    end
    sort!(rows; by=row -> (row.path, row.kind))
    context = SHA.SHA2_256_CTX()
    _update_tree_digest_field!(
        context, "autotqft-runtime-source-tree@v1")
    for row in rows
        _update_tree_digest_field!(context, row.kind)
        _update_tree_digest_field!(context, row.path)
        _update_tree_digest_field!(context, row.executable ? "1" : "0")
        _update_tree_digest_field!(context, string(row.byte_count))
        _update_tree_digest_field!(context, row.digest)
    end
    measurement = SourceTreeMeasurement(
        spec.name, root, relative_entrypoint, length(rows),
        sum(row.byte_count for row in rows),
        bytes2hex(SHA.digest!(context)))
    measurement.entry_count == spec.entry_count &&
        measurement.byte_count == spec.byte_count &&
        measurement.sha256 == spec.sha256 ||
        _reject(spec.name *
                " package source tree differs from compiled audited content")
    measurement
end

const PACKAGE_SOURCE_SPECS = (
    (
        name="AbstractAlgebra",
        uuid="c3fe647b-3220-5bb0-a1ea-a7954cac585d",
        version=v"0.50.1",
        manifest_git_tree_sha1="2623cbda15ba22aaeeaf8904b73d12a6e21f5047",
        entrypoint="src/AbstractAlgebra.jl",
        entry_count=355,
        byte_count=3_438_326,
        sha256="22e734def284374128c97228238c00af1fd2e36a7b17971728e73cf0c469fb43"),
    (
        name="FLINT_jll",
        uuid="e134572f-a0d5-539d-bddf-3cad8db41a82",
        version=v"301.600.0+0",
        manifest_git_tree_sha1="2e37c236c0c3e714b540ecc6220e547464845349",
        entrypoint="src/FLINT_jll.jl",
        entry_count=26,
        byte_count=27_960,
        sha256="3a497626a1df9868cd50195a0d1e173fd81a1600754ba83160d6b0baa423b3c0"),
    (
        name="JLLWrappers",
        uuid="692b3bcd-3c85-4b1f-b108-f13ce0eb3210",
        version=v"1.8.0",
        manifest_git_tree_sha1="7204148362dafe5fe6a273f855b8ccbe4df8173e",
        entrypoint="src/JLLWrappers.jl",
        entry_count=23,
        byte_count=38_958,
        sha256="a4d2165d395a4dfa7aaa6fa7ddb915fd03361057e44cbf8363036a6c40314dce"),
    (
        name="MacroTools",
        uuid="1914dd2f-81c6-5fcd-8719-6d5c9610ff09",
        version=v"0.5.16",
        manifest_git_tree_sha1="1e0228a030642014fe5cfe68c2c0a818f9e3f522",
        entrypoint="src/MacroTools.jl",
        entry_count=38,
        byte_count=59_167,
        sha256="7a94846fa1211668df8698f66a1d44ec2450225305228172b1861038feafe957"),
    (
        name="Nemo",
        uuid="2edaba10-b0f1-5616-af89-8c11ac63239a",
        version=v"0.56.1",
        manifest_git_tree_sha1="10c4cc66207e5fe215c4fe381d25d1e89269378a",
        entrypoint="src/Nemo.jl",
        entry_count=315,
        byte_count=4_105_896,
        sha256="43259fb319ada6561b9f3607fc94aa8a2b9392de6208cdf6d36959c7fb99eeef"),
    (
        name="OpenBLAS32_jll",
        uuid="656ef2d0-ae68-5445-9ca0-591084a874a2",
        version=v"0.3.33+2",
        manifest_git_tree_sha1="8b492aefdd20fb9dc1ebc377ff7e5fa1591c9acc",
        entrypoint="src/OpenBLAS32_jll.jl",
        entry_count=26,
        byte_count=26_576,
        sha256="a82cf47298ca9082fa3cccf5fde28584c21221f6f05e265636c3958e6ab0ddab"),
    (
        name="PrecompileTools",
        uuid="aea7be01-6a6a-4083-8856-8a6e6704d82a",
        version=v"1.3.4",
        manifest_git_tree_sha1="edbeefc7a4889f528644251bdb5fc9ab5348bc2c",
        entrypoint="src/PrecompileTools.jl",
        entry_count=69,
        byte_count=69_804,
        sha256="158479ff11ed3abc7d4255363139207f5970100e4adea1fddd07d130a3089a18"),
    (
        name="Preferences",
        uuid="21216c6a-2e73-6563-6e65-726566657250",
        version=v"1.5.2",
        manifest_git_tree_sha1="8b770b60760d4451834fe79dd483e318eee709c4",
        entrypoint="src/Preferences.jl",
        entry_count=54,
        byte_count=69_993,
        sha256="cb2e2e01c85a2db3091d00bf512f2b41d3937a135201c916c08745eea136720a"),
    (
        name="RandomExtensions",
        uuid="fb686558-2515-59ef-acaa-46db3789a887",
        version=v"0.4.4",
        manifest_git_tree_sha1="b8a399e95663485820000f26b6a43c794e166a49",
        entrypoint="src/RandomExtensions.jl",
        entry_count=27,
        byte_count=89_797,
        sha256="6bdc51e30c3de4bb96003e380cc8d1d0006664606ac52745a50b1e9eec2268f8"),
)

const _PRELOADED_PACKAGE_SOURCE_TREES =
    [_measure_package_source_tree(spec) for spec in PACKAGE_SOURCE_SPECS]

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

const RECEIPT_SCHEMA = "cr1-independent-archive-replay-receipt@v1-candidate"
const RECEIPT_CANONICALIZER = "autotqft-exact-json@v1"
const RECEIPT_DIGEST_ALGORITHM = "sha256"
const RECEIPT_TAG = "autotqft-cr1-independent-archive-replay-receipt@v1"
const RECEIPT_PREFIX = "cr1-independent-archive-replay-sha256-"
const RECEIPT_AUTHORITY =
    "independent_cr1_archive_and_route_replay_observation_no_category_" *
    "algebra_no_scientific_verdict_no_admission_no_writer"
const PROCESS_MODEL =
    "standalone_new_julia_interpreter_no_parent_capability_verdict_or_" *
    "scientific_cache"
const EXPECTED_PROFILE_REGISTRY_ID =
    "closed-artifact-profile-registry-sha256-" *
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262"
const EXPECTED_RUNTIME_ID =
    "atlas-runtime-contract-v2-sha256-" *
    "6a5798d0e20f76019ecec14a0c97846897bce7b25c850b4e5ca91b221c906a55"
const EXPECTED_PROFILE_DESCRIPTOR_COUNT = 30
const EXPECTED_BUILTIN_EXACT_JSON_PROFILE_COUNT = 22

struct ReplayTarget
    name::String
    evidence_scope::String
    manifest_id::String
    root_ids::Vector{String}
    route_root_id::String
    route_root_schema::String
    artifact_count::Int
    dependency_occurrence_count::Int
    profile_counts::Dict{String,Int}
end

function _profile_count_dict(rows)
    result = Dict{String,Int}()
    for (schema, count) in rows
        haskey(result, schema) && _reject("compiled profile count is repeated")
        count >= 1 || _reject("compiled profile count is not positive")
        result[String(schema)] = Int(count)
    end
    result
end

const CURRENT_A1_TARGET = ReplayTarget(
    "current_a1_runtime_archive",
    "cr1-current-a1-archive-profile-and-route-replay@v1",
    "closed-artifact-closure-manifest-sha256-" *
    "c7401a40acfee82a239fc048f015d1b164154c43f3fcea05522a0f36cee47a94",
    ["closed-artifact-receipt-assembly-sha256-" *
     "03cc06e6f5fcd520d6ea1996247c4e3a1971032f94701e98f89acf199b969d87"],
    "a1-symmetry-receipt-root-v2-sha256-" *
    "e78dda084f4364901a03cf1818d45c1f64c0e18dcabcde81f9fb02a28c5f2ae0",
    "scientific-a1-symmetry-receipt-root@v2-candidate",
    93,
    120,
    _profile_count_dict((
        ("atlas-runtime-contract@v2-candidate", 1),
        ("closed-artifact-profile-registry@v1-candidate", 1),
        ("closed-artifact-receipt-assembly@v1-candidate", 1),
        ("closed-artifact-receipt-state@v1-candidate", 1),
        ("complete-exact-nfr-presentation@v1", 1),
        ("exact-runtime-attestation@v1", 1),
        ("implementation-source@v1", 5),
        ("json-document-source@v1", 5),
        ("json-schema-source@v1", 19),
        ("julia-source@v1", 9),
        ("python-source@v1", 38),
        ("scientific-a1-symmetry-receipt-root@v1-candidate", 1),
        ("scientific-a1-symmetry-receipt-root@v2-candidate", 1),
        ("scientific-closed-object-implementation@v1-candidate", 1),
        ("scientific-closed-object-kernel@v1-candidate", 1),
        ("scientific-proposal-origin@v1-candidate", 1),
        ("scientific-solver-proposal-bundle@v1-candidate", 1),
        ("scientific-solver-request@v1-candidate", 1),
        ("scientific-verification-receipt@v1-candidate", 1),
        ("symmetry-a1-s1-primary-output@v1", 1),
        ("symmetry-construction-ruleset@v1-candidate", 1),
        ("symmetry-constructor-parameter@v1-candidate", 1),
    )))

const REPRESENTATIVE_SCALAR_TARGET = ReplayTarget(
    "representative_scalar_runtime_archive",
    "cr1-representative-scalar-archive-profile-and-route-replay@v1",
    "closed-artifact-closure-manifest-sha256-" *
    "c033915c41d4376eb517c40f060e256cae791a383b036197beac971f4cd1061b",
    ["closed-artifact-receipt-assembly-sha256-" *
     "c1beea9de2f09cb0af0eeb41e8ee27432579f8d71c1419c24336fa8a4b6cf250"],
    "scalar-category-receipt-chain-v2-sha256-" *
    "0e899f533e712424bc7ec46bbb502813ff51356f4819e7ce786d1e8fa533f6ef",
    "scientific-scalar-category-receipt-chain-root@v2-candidate",
    118,
    173,
    _profile_count_dict((
        ("atlas-runtime-contract@v2-candidate", 1),
        ("closed-artifact-profile-registry@v1-candidate", 1),
        ("closed-artifact-receipt-assembly@v1-candidate", 1),
        ("closed-artifact-receipt-state@v1-candidate", 1),
        ("complete-exact-n-presentation@v1", 1),
        ("complete-exact-nf-presentation@v1", 1),
        ("complete-exact-nfr-presentation@v1", 1),
        ("exact-runtime-attestation@v1", 2),
        ("implementation-source@v1", 7),
        ("json-document-source@v1", 6),
        ("json-schema-source@v1", 22),
        ("julia-source@v1", 13),
        ("python-source@v1", 45),
        ("scientific-braided-child-implementation@v1-candidate", 1),
        ("scientific-braided-child-kernel@v1-candidate", 1),
        ("scientific-closed-object-implementation@v1-candidate", 1),
        ("scientific-closed-object-kernel@v1-candidate", 1),
        ("scientific-proposal-origin@v1-candidate", 2),
        ("scientific-scalar-category-proposal-output@v1-candidate", 2),
        ("scientific-scalar-category-receipt-chain-root@v1-candidate", 1),
        ("scientific-scalar-category-receipt-chain-root@v2-candidate", 1),
        ("scientific-solver-proposal-bundle@v1-candidate", 2),
        ("scientific-solver-request@v1-candidate", 2),
        ("scientific-verification-receipt@v1-candidate", 2),
    )))

const TARGETS = Dict(
    CURRENT_A1_TARGET.name => CURRENT_A1_TARGET,
    REPRESENTATIVE_SCALAR_TARGET.name => REPRESENTATIVE_SCALAR_TARGET,
)

const SOURCE_SPECS = (
    ("prototype/jl/cr1_independent_archive_replay.jl", "execution_driver"),
    ("prototype/jl/src/CanonicalIdentity.jl", "canonical_identity"),
    ("prototype/jl/src/CompleteEnvelopeIndependentReplay.jl", "independent_reader"),
    ("prototype/schemas/cr1_independent_archive_replay_receipt_v1_candidate.schema.json", "receipt_schema"),
)
const EXPECTED_AUDITED_SOURCE_CONTENT = Dict(
    "prototype/jl/src/CanonicalIdentity.jl" => (
        byte_count = EXPECTED_CANONICAL_IDENTITY_BYTE_COUNT,
        sha256 = EXPECTED_CANONICAL_IDENTITY_SHA256),
    "prototype/jl/src/CompleteEnvelopeIndependentReplay.jl" => (
        byte_count = EXPECTED_INDEPENDENT_READER_BYTE_COUNT,
        sha256 = EXPECTED_INDEPENDENT_READER_SHA256),
    "prototype/schemas/cr1_independent_archive_replay_receipt_v1_candidate.schema.json" => (
        byte_count = EXPECTED_RECEIPT_SCHEMA_BYTE_COUNT,
        sha256 = EXPECTED_RECEIPT_SCHEMA_SHA256),
)

struct FileMeasurement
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

_sha256(raw::AbstractVector{UInt8}) = bytes2hex(SHA.sha256(raw))
_canonical_sha256(value) = _sha256(IR.canonical_stream_bytes(value))
_path_exists(path) = ispath(path) || islink(path)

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

function _measure_file(logical_name, path)
    selected = abspath(String(path))
    io = _open_regular(selected, String(logical_name))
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
        String(logical_name), selected, count, bytes2hex(SHA.digest!(context)))
end

function _measurement_row(measurement::FileMeasurement)
    Dict{String,Any}(
        "logical_name" => measurement.logical_name,
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _assert_measurements_stable(measurements)
    for expected in measurements
        actual = _measure_file(expected.logical_name, expected.path)
        actual.byte_count == expected.byte_count &&
            actual.sha256 == expected.sha256 ||
            _reject(expected.logical_name * " changed during replay")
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
            "cr1_independent_archive_replay_receipt_v1_candidate.schema.json")),
        "project_toml" => abspath(joinpath(project_directory, "Project.toml")),
        "manifest_toml" => abspath(joinpath(project_directory, "Manifest.toml")),
    )
end

function _environment_row(logical_name, measurement)
    Dict{String,Any}(
        "logical_name" => String(logical_name),
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _content_row(measurement)
    Dict{String,Any}(
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _source_tree_row(spec, measurement)
    Dict{String,Any}(
        "name" => spec.name,
        "uuid" => spec.uuid,
        "version" => string(spec.version),
        "manifest_git_tree_sha1" => spec.manifest_git_tree_sha1,
        "entrypoint" => spec.entrypoint,
        "entry_count" => measurement.entry_count,
        "byte_count" => measurement.byte_count,
        "sha256" => measurement.sha256)
end

function _assert_source_tree_measurements_stable(measurements)
    length(measurements) == length(PACKAGE_SOURCE_SPECS) ||
        _reject("package source-tree measurement count changed")
    for (spec, expected) in zip(PACKAGE_SOURCE_SPECS, measurements)
        actual = _measure_package_source_tree(spec)
        actual.entrypoint == expected.entrypoint &&
            actual.entry_count == expected.entry_count &&
            actual.byte_count == expected.byte_count &&
            actual.sha256 == expected.sha256 ||
            _reject(spec.name * " package source tree changed during replay")
    end
    nothing
end

function _julia_executable_path()
    abspath(joinpath(Sys.BINDIR, Base.julia_exename()))
end

function _julia_sysimage_path()
    pointer = Base.JLOptions().image_file
    pointer == C_NULL && _reject("Julia process has no bound sysimage")
    abspath(unsafe_string(pointer))
end

function _native_library_kind(path)
    name = lowercase(basename(String(path)))
    occursin("flint", name) && return "flint"
    occursin("gmpxx", name) && return "gmpxx"
    occursin(r"libgmp[.-]", name) && return "gmp"
    occursin("mpfr", name) && return "mpfr"
    occursin("openblas64", name) && return "openblas64"
    occursin("openblas", name) && return "openblas32"
    nothing
end

function _measure_native_libraries()
    measurements = Dict{String,FileMeasurement}()
    file_names = Dict{String,String}()
    for path in Libdl.dllist()
        kind = _native_library_kind(path)
        kind === nothing && continue
        haskey(measurements, kind) &&
            _reject("runtime loaded more than one " * kind * " library")
        measurements[kind] = _measure_file(kind, path)
        file_names[kind] = basename(String(path))
    end
    expected = Set((
        "flint", "gmp", "gmpxx", "mpfr", "openblas32", "openblas64"))
    Set(keys(measurements)) == expected ||
        _reject("runtime native algebra library set changed")
    rows = Any[
        Dict{String,Any}(
            "logical_name" => kind,
            "file_name" => file_names[kind],
            "byte_count" => measurements[kind].byte_count,
            "sha256" => measurements[kind].sha256)
        for kind in sort(collect(keys(measurements)))]
    rows, [measurements[kind] for kind in sort(collect(keys(measurements)))]
end

function _measure_execution_bindings()
    paths = _candidate_paths()
    sources = [
        _measure_file(logical_name, paths[role])
        for (logical_name, role) in SOURCE_SPECS]
    sort!(sources; by = item -> item.logical_name)
    for source in sources
        expected = get(
            EXPECTED_AUDITED_SOURCE_CONTENT, source.logical_name, nothing)
        expected === nothing && continue
        source.byte_count == expected.byte_count &&
            source.sha256 == expected.sha256 ||
            _reject(source.logical_name *
                    " differs from its compiled audited content")
    end
    for (source, preloaded) in (
            (only(item for item in sources
                  if item.logical_name ==
                     "prototype/jl/src/CanonicalIdentity.jl"),
             _PRELOADED_CANONICAL_IDENTITY),
            (only(item for item in sources
                  if item.logical_name ==
                     "prototype/jl/src/CompleteEnvelopeIndependentReplay.jl"),
             _PRELOADED_INDEPENDENT_READER))
        source.byte_count == preloaded.byte_count &&
            source.sha256 == preloaded.sha256 ||
            _reject(source.logical_name *
                    " changed after measured-buffer module loading")
    end

    candidate_project = _measure_file(
        "prototype/jl/Project.toml", paths["project_toml"])
    candidate_manifest = _measure_file(
        "prototype/jl/Manifest.toml", paths["manifest_toml"])
    candidate_project.byte_count == EXPECTED_PROJECT_TOML_BYTE_COUNT &&
        candidate_project.sha256 == EXPECTED_PROJECT_TOML_SHA256 ||
        _reject("candidate Project.toml differs from compiled audited content")
    candidate_manifest.byte_count == EXPECTED_MANIFEST_TOML_BYTE_COUNT &&
        candidate_manifest.sha256 == EXPECTED_MANIFEST_TOML_SHA256 ||
        _reject("candidate Manifest.toml differs from compiled audited content")

    active_project_path = Base.active_project()
    active_project_path === nothing && _reject("Julia has no active project")
    active_project = _measure_file(
        "prototype/jl/Project.toml", active_project_path)
    active_manifest = _measure_file(
        "prototype/jl/Manifest.toml",
        joinpath(dirname(active_project_path), "Manifest.toml"))
    (active_project.byte_count, active_project.sha256) ==
        (candidate_project.byte_count, candidate_project.sha256) ||
        _reject("active Project.toml differs from candidate bytes")
    (active_manifest.byte_count, active_manifest.sha256) ==
        (candidate_manifest.byte_count, candidate_manifest.sha256) ||
        _reject("active Manifest.toml differs from candidate bytes")

    package_measurements = [
        _measure_package_source_tree(spec) for spec in PACKAGE_SOURCE_SPECS]
    for (spec, preloaded, measured) in zip(
            PACKAGE_SOURCE_SPECS, _PRELOADED_PACKAGE_SOURCE_TREES,
            package_measurements)
        measured.entrypoint == preloaded.entrypoint &&
            measured.entry_count == preloaded.entry_count &&
            measured.byte_count == preloaded.byte_count &&
            measured.sha256 == preloaded.sha256 ||
            _reject(spec.name *
                    " package source changed after module loading")
        package_id = Base.PkgId(Base.UUID(spec.uuid), spec.name)
        loaded_module = get(Base.loaded_modules, package_id, nothing)
        loaded_module isa Module ||
            _reject(spec.name * " package was not loaded from source")
        loaded_path = pathof(loaded_module)
        loaded_path !== nothing &&
            abspath(loaded_path) ==
                abspath(joinpath(measured.path, measured.entrypoint)) &&
            Base.pkgversion(loaded_module) == spec.version ||
            _reject(spec.name * " loaded package identity changed")
    end

    executable = _measure_file(
        "julia-executable", _julia_executable_path())
    sysimage = _measure_file("julia-sysimage", _julia_sysimage_path())
    native_library_rows, native_measurements = _measure_native_libraries()
    VERSION == EXPECTED_JULIA_VERSION ||
        _reject("Julia version differs from compiled audited version")
    options = Base.JLOptions()
    options.use_compiled_modules == 0 && options.use_pkgimages == 0 ||
        _reject("Julia package caches are enabled")
    isempty(Base.unsafe_load_commands(options.commands)) ||
        _reject("Julia -L/-e load or eval commands are forbidden")

    source_rows = [_measurement_row(item) for item in sources]
    implementation = Dict{String,Any}(
        "source_files" => source_rows,
        "source_bundle_sha256" => _canonical_sha256(source_rows),
        "non_driver_compiled_sha256_enforced" => true,
        "reader_loading_model" =>
            "compiled_sha_verified_private_exact_byte_copy_before_module_evaluation",
        "caller_selected_profile_handlers" => false,
        "language" => "Julia",
        "python_loaded" => false,
        "python_subprocess_consumed" => false,
        "archive_runtime_selected_reader" => false)
    environment = Dict{String,Any}(
        "julia_implementation" => "Julia",
        "julia_version" => string(VERSION),
        "kernel" => string(Sys.KERNEL),
        "architecture" => string(Sys.ARCH),
        "word_size_bits" => Sys.WORD_SIZE,
        "julia_threads" => Threads.nthreads(),
        "compiled_modules" => false,
        "package_images" => false,
        "julia_executable" => _content_row(executable),
        "julia_sysimage" => _content_row(sysimage),
        "project_toml" => _environment_row(
            "prototype/jl/Project.toml", candidate_project),
        "manifest_toml" => _environment_row(
            "prototype/jl/Manifest.toml", candidate_manifest),
        "package_source_trees" => Any[
            _source_tree_row(spec, measurement)
            for (spec, measurement) in
                zip(PACKAGE_SOURCE_SPECS, package_measurements)],
        "package_source_bundle_sha256" => _canonical_sha256(Any[
            _source_tree_row(spec, measurement)
            for (spec, measurement) in
                zip(PACKAGE_SOURCE_SPECS, package_measurements)]),
        "native_libraries" => native_library_rows)
    (
        implementation = implementation,
        environment = environment,
        measurements = vcat(
            sources,
            [candidate_project, candidate_manifest,
             active_project, active_manifest, executable, sysimage],
            native_measurements),
        package_measurements = package_measurements,
    )
end

function _profile_count_rows(counts::Dict{String,Int})
    Any[
        Dict{String,Any}(
            "artifact_schema" => schema,
            "count" => counts[schema])
        for schema in sort(collect(keys(counts)))]
end

function _input_document(target::ReplayTarget)
    Dict{String,Any}(
        "manifest_id" => target.manifest_id,
        "root_ids" => copy(target.root_ids),
        "profile_registry_id" => EXPECTED_PROFILE_REGISTRY_ID,
        "runtime_id" => EXPECTED_RUNTIME_ID,
        "expected_artifact_count" => target.artifact_count,
        "expected_dependency_occurrence_count" =>
            target.dependency_occurrence_count)
end

function _expected_result(target::ReplayTarget)
    Dict{String,Any}(
        "artifact_count" => target.artifact_count,
        "dependency_occurrence_count" => target.dependency_occurrence_count,
        "profile_descriptor_count" => EXPECTED_PROFILE_DESCRIPTOR_COUNT,
        "built_in_exact_json_profile_count" =>
            EXPECTED_BUILTIN_EXACT_JSON_PROFILE_COUNT,
        "observed_artifact_profiles" =>
            _profile_count_rows(target.profile_counts),
        "external_profile_handlers_used" => false,
        "embedded_references_exactly_bound" => true,
        "route_cross_document_semantics_replayed" => true,
        "bridge_identity_validation_requested" => true,
        "read_only_replay" => true,
        "category_algebra_recomputed" => false,
        "scientific_verdict_emitted" => false)
end

function _execute_target(archive_directory, target::ReplayTarget)
    resolved = IR.verify_archive(
        archive_directory, target.manifest_id;
        validate_identities = true)
    resolved.root_ids == target.root_ids ||
        _reject("archive roots differ from the compiled target")
    resolved.registry["registry_id"] == EXPECTED_PROFILE_REGISTRY_ID ||
        _reject("archive profile registry differs from the compiled target")
    length(resolved.registry["body"]["profiles"]) ==
        EXPECTED_PROFILE_DESCRIPTOR_COUNT ||
        _reject("archive profile descriptor count changed")
    length(IR._BUILTIN_EXACT_JSON_PROFILES) ==
        EXPECTED_BUILTIN_EXACT_JSON_PROFILE_COUNT ||
        _reject("compiled built-in exact-JSON profile count changed")
    length(resolved.references) == target.artifact_count ||
        _reject("archive artifact count differs from the compiled target")
    resolved.manifest["body"]["dependency_occurrence_count"] ==
        target.dependency_occurrence_count ||
        _reject("archive dependency count differs from the compiled target")
    !resolved.external_profile_handlers_used ||
        _reject("archive replay used a caller-selected profile handler")

    runtime = get(resolved.documents, EXPECTED_RUNTIME_ID, nothing)
    runtime isa AbstractDict &&
        get(runtime, "schema", nothing) == IR.RUNTIME_CONTRACT_SCHEMA &&
        get(runtime, "runtime_id", nothing) == EXPECTED_RUNTIME_ID ||
        _reject("compiled Runtime contract is not independently resolved")
    route_root = get(resolved.documents, target.route_root_id, nothing)
    route_root isa AbstractDict &&
        get(route_root, "schema", nothing) == target.route_root_schema ||
        _reject("compiled route root is not independently resolved")
    route_root_count = count(
        document isa AbstractDict &&
        get(document, "schema", nothing) == target.route_root_schema
        for document in values(resolved.documents))
    route_root_count == 1 ||
        _reject("archive route-root cardinality differs from the compiled target")

    observed = Dict{String,Int}()
    for reference in values(resolved.references)
        schema = String(reference["artifact_schema"])
        observed[schema] = get(observed, schema, 0) + 1
    end
    observed == target.profile_counts ||
        _reject("archive profile counts differ from the compiled target")
    _expected_result(target)
end

_receipt_id(body) = RECEIPT_PREFIX *
    _canonical_sha256(Any[RECEIPT_TAG, body])

function _process_document()
    Dict{String,Any}(
        "model" => PROCESS_MODEL,
        "startup_file_disabled" => true,
        "history_file_disabled" => true,
        "compiled_modules_disabled" => true,
        "package_images_disabled" => true,
        "parent_process_capability_consumed" => false,
        "prior_verdict_consumed" => false,
        "prior_replay_receipt_consumed" => false,
        "scientific_cache_consumed" => false,
        "caller_supplied_result_consumed" => false)
end

function _build_receipt(target, implementation, environment, result;
                        token=nothing)
    token === _FRESH_EXECUTION_TOKEN[] && token !== nothing ||
        _reject("only the standalone fresh-process entrypoint can mint a receipt")
    body = Dict{String,Any}(
        "authority" => RECEIPT_AUTHORITY,
        "target" => target.name,
        "implementation_binding" => implementation,
        "runtime_environment" => environment,
        "input_binding" => _input_document(target),
        "result" => result,
        "process" => _process_document(),
        "independent_implementation" => true,
        "independent_evidence" => true,
        "independent_evidence_scope" => target.evidence_scope,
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

function _validate_digest(value, label)
    value isa AbstractString &&
        occursin(r"\A[0-9a-f]{64}\z", String(value)) ||
        _reject(label * " is not a SHA-256 digest")
    String(value)
end

function _validate_measurement_row(value, label)
    row = _require_keys(
        value, ("logical_name", "byte_count", "sha256"), label)
    row["logical_name"] isa AbstractString &&
        !isempty(row["logical_name"]) ||
        _reject(label * " logical name is invalid")
    row["byte_count"] isa Integer && !(row["byte_count"] isa Bool) &&
        row["byte_count"] >= 1 ||
        _reject(label * " byte count is invalid")
    _validate_digest(row["sha256"], label * " digest")
    row
end

function _validate_content_row(value, label)
    row = _require_keys(value, ("byte_count", "sha256"), label)
    row["byte_count"] isa Integer && !(row["byte_count"] isa Bool) &&
        row["byte_count"] >= 1 ||
        _reject(label * " byte count is invalid")
    _validate_digest(row["sha256"], label * " digest")
    row
end

function _validate_receipt(receipt, target;
                           expected_implementation=nothing,
                           expected_environment=nothing)
    object = _require_keys(
        receipt,
        ("schema", "canonicalizer", "digest_algorithm", "receipt_id", "body"),
        "independent archive replay receipt")
    object["schema"] == RECEIPT_SCHEMA &&
        object["canonicalizer"] == RECEIPT_CANONICALIZER &&
        object["digest_algorithm"] == RECEIPT_DIGEST_ALGORITHM ||
        _reject("independent archive replay receipt protocol changed")
    body = _require_keys(
        object["body"],
        (
            "authority", "target", "implementation_binding",
            "runtime_environment", "input_binding", "result", "process",
            "independent_implementation", "independent_evidence",
            "independent_evidence_scope", "released_authority",
            "scientific_authority", "category_identity_authority",
            "equivalence_authority",
            "admission_authority", "writer_authority", "product_authority",
        ),
        "independent archive replay receipt body")
    body["authority"] == RECEIPT_AUTHORITY &&
        body["target"] == target.name &&
        body["independent_implementation"] === true &&
        body["independent_evidence"] === true &&
        body["independent_evidence_scope"] == target.evidence_scope ||
        _reject("independent archive replay scope or target changed")
    for flag in (
            "released_authority", "scientific_authority",
            "category_identity_authority", "equivalence_authority",
            "admission_authority", "writer_authority", "product_authority")
        body[flag] === false ||
            _reject("independent archive replay crossed " * flag)
    end

    implementation = _require_keys(
        body["implementation_binding"],
        (
            "source_files", "source_bundle_sha256",
            "non_driver_compiled_sha256_enforced", "reader_loading_model",
            "caller_selected_profile_handlers", "language",
            "python_loaded", "python_subprocess_consumed",
            "archive_runtime_selected_reader",
        ),
        "implementation binding")
    implementation["non_driver_compiled_sha256_enforced"] === true &&
        implementation["reader_loading_model"] ==
            "compiled_sha_verified_private_exact_byte_copy_before_module_evaluation" &&
        implementation["caller_selected_profile_handlers"] === false &&
        implementation["language"] == "Julia" &&
        implementation["python_loaded"] === false &&
        implementation["python_subprocess_consumed"] === false &&
        implementation["archive_runtime_selected_reader"] === false ||
        _reject("implementation binding crossed its fixed reader contract")
    source_rows = implementation["source_files"]
    source_rows isa AbstractVector && length(source_rows) == length(SOURCE_SPECS) ||
        _reject("implementation source closure has the wrong cardinality")
    logical_names = String[]
    for row in source_rows
        item = _validate_measurement_row(row, "implementation source row")
        logical_name = String(item["logical_name"])
        expected = get(
            EXPECTED_AUDITED_SOURCE_CONTENT, logical_name, nothing)
        if expected !== nothing
            item["byte_count"] == expected.byte_count &&
                item["sha256"] == expected.sha256 ||
                _reject(logical_name *
                        " differs from compiled audited content")
        end
        push!(logical_names, logical_name)
    end
    logical_names == sort(first.(collect(SOURCE_SPECS))) ||
        _reject("implementation source names differ from compiled closure")
    implementation["source_bundle_sha256"] ==
        _canonical_sha256(source_rows) ||
        _reject("implementation source bundle digest changed")
    expected_implementation === nothing ||
        implementation == expected_implementation ||
        _reject("receipt implementation differs from same-process measurements")

    environment = _require_keys(
        body["runtime_environment"],
        (
            "julia_implementation", "julia_version", "kernel",
            "architecture", "word_size_bits", "julia_threads",
            "compiled_modules", "package_images", "julia_executable",
            "julia_sysimage", "project_toml", "manifest_toml",
            "package_source_trees", "package_source_bundle_sha256",
            "native_libraries",
        ),
        "runtime environment")
    environment["julia_implementation"] == "Julia" &&
        environment["julia_version"] == string(EXPECTED_JULIA_VERSION) &&
        environment["kernel"] == string(Sys.KERNEL) &&
        environment["architecture"] == string(Sys.ARCH) &&
        environment["word_size_bits"] == Sys.WORD_SIZE &&
        environment["julia_threads"] isa Integer &&
        !(environment["julia_threads"] isa Bool) &&
        environment["julia_threads"] >= 1 &&
        environment["compiled_modules"] === false &&
        environment["package_images"] === false ||
        _reject("runtime environment changed")
    _validate_content_row(
        environment["julia_executable"], "runtime Julia executable")
    _validate_content_row(
        environment["julia_sysimage"], "runtime Julia sysimage")
    project_row = _validate_measurement_row(
        environment["project_toml"], "runtime Project.toml")
    manifest_row = _validate_measurement_row(
        environment["manifest_toml"], "runtime Manifest.toml")
    project_row == Dict{String,Any}(
        "logical_name" => "prototype/jl/Project.toml",
        "byte_count" => EXPECTED_PROJECT_TOML_BYTE_COUNT,
        "sha256" => EXPECTED_PROJECT_TOML_SHA256) ||
        _reject("runtime Project.toml differs from compiled content")
    manifest_row == Dict{String,Any}(
        "logical_name" => "prototype/jl/Manifest.toml",
        "byte_count" => EXPECTED_MANIFEST_TOML_BYTE_COUNT,
        "sha256" => EXPECTED_MANIFEST_TOML_SHA256) ||
        _reject("runtime Manifest.toml differs from compiled content")

    package_rows = environment["package_source_trees"]
    package_rows isa AbstractVector &&
        length(package_rows) == length(PACKAGE_SOURCE_SPECS) ||
        _reject("runtime package source-tree closure changed")
    for (row, spec, measurement) in zip(
            package_rows, PACKAGE_SOURCE_SPECS,
            _PRELOADED_PACKAGE_SOURCE_TREES)
        item = _require_keys(
            row,
            (
                "name", "uuid", "version", "manifest_git_tree_sha1",
                "entrypoint", "entry_count", "byte_count", "sha256",
            ),
            "runtime package source tree")
        item == _source_tree_row(spec, measurement) ||
            _reject(spec.name * " runtime package source binding changed")
    end
    package_rows == sort(
        collect(package_rows); by=row -> String(row["name"])) ||
        _reject("runtime package source rows are not canonical")
    environment["package_source_bundle_sha256"] ==
        _canonical_sha256(package_rows) ||
        _reject("runtime package source bundle digest changed")

    native_rows = environment["native_libraries"]
    native_rows isa AbstractVector && length(native_rows) == 6 ||
        _reject("runtime native algebra library closure changed")
    native_names = String[]
    for row in native_rows
        item = _require_keys(
            row, ("logical_name", "file_name", "byte_count", "sha256"),
            "runtime native library")
        logical_name = String(item["logical_name"])
        logical_name in (
            "flint", "gmp", "gmpxx", "mpfr", "openblas32",
            "openblas64") ||
            _reject("runtime native library role changed")
        item["file_name"] isa AbstractString &&
            !isempty(item["file_name"]) &&
            basename(String(item["file_name"])) == item["file_name"] ||
            _reject("runtime native library name is not path-free")
        _validate_content_row(Dict{String,Any}(
            "byte_count" => item["byte_count"],
            "sha256" => item["sha256"]), "runtime native library")
        push!(native_names, logical_name)
    end
    native_names == sort(unique(native_names)) ||
        _reject("runtime native library rows are not a canonical exact set")
    expected_environment === nothing || environment == expected_environment ||
        _reject("receipt environment differs from same-process measurements")

    body["input_binding"] == _input_document(target) ||
        _reject("receipt input differs from compiled frozen target")
    body["result"] == _expected_result(target) ||
        _reject("independent archive replay result changed")
    process = _require_keys(
        body["process"],
        (
            "model", "startup_file_disabled", "history_file_disabled",
            "compiled_modules_disabled", "package_images_disabled",
            "parent_process_capability_consumed",
            "prior_verdict_consumed", "prior_replay_receipt_consumed",
            "scientific_cache_consumed", "caller_supplied_result_consumed",
        ),
        "independent archive replay process")
    process == _process_document() ||
        _reject("independent archive replay process model changed")
    object["receipt_id"] == _receipt_id(body) ||
        _reject("independent archive replay receipt ID does not bind its body")
    object
end

function _ensure_output_absent(path)
    selected = abspath(String(path))
    _path_exists(selected) &&
        _reject("receipt output already exists; no prior receipt is consumed")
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

function _publish_receipt(path, receipt, target)
    output = _ensure_output_absent(path)
    raw = IR.canonical_stream_bytes(_validate_receipt(receipt, target))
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
        _fsync_directory(directory)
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
                _fsync_directory(directory)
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

function _require_fresh_entrypoint()
    abspath(PROGRAM_FILE) == abspath(@__FILE__) ||
        _reject("independent replay must be the Julia program entrypoint")
    options = Base.JLOptions()
    options.startupfile == 2 ||
        _reject("independent replay requires --startup-file=no")
    options.historyfile == 0 ||
        _reject("independent replay requires --history-file=no")
    options.use_compiled_modules == 0 ||
        _reject("independent replay requires --compiled-modules=no")
    options.use_pkgimages == 0 ||
        _reject("independent replay requires --pkgimages=no")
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
        "usage: cr1_independent_archive_replay.jl " *
        "TARGET_NAME ARCHIVE_DIRECTORY NEW_RECEIPT_OUTPUT")
    target_name, archive_directory, output_path = String.(arguments)
    target = get(TARGETS, target_name, nothing)
    target === nothing && _reject(
        "unknown target; expected current_a1_runtime_archive or " *
        "representative_scalar_runtime_archive")
    output = _ensure_output_absent(output_path)
    bindings = _measure_execution_bindings()
    result = _execute_target(archive_directory, target)
    _assert_measurements_stable(bindings.measurements)
    _assert_source_tree_measurements_stable(bindings.package_measurements)
    receipt = _build_receipt(
        target, bindings.implementation, bindings.environment, result;
        token=token)
    _validate_receipt(
        receipt, target;
        expected_implementation=bindings.implementation,
        expected_environment=bindings.environment)
    _publish_receipt(output, receipt, target)
    println(receipt["receipt_id"])
    receipt
end

end

if abspath(PROGRAM_FILE) == @__FILE__
    CR1IndependentArchiveReplay.main()
end
