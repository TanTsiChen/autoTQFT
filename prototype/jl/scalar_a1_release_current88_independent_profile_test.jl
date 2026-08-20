#!/usr/bin/env julia
"""Focused adversarial controls for the additive current88 Julia reader."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentCurrent88Replay.jl"))
using .ScalarA1ReleaseIndependentCurrent88Replay

const C = ScalarA1ReleaseIndependentCurrent88Replay
const IR = C.IR

function _canonical_file_document(path)
    raw = read(path)
    if !isempty(raw) && raw[end] == 0x0a
        raw = raw[1:end-1]
    end
    IR.parse_exact_json_bytes(raw), raw
end

function _rejects(action, label)
    try
        action()
    catch error
        error isa Union{
            C.Current88ReplayRejected,C.L83.Layer83ReplayRejected,
            C.L80.Layer80ReplayRejected,C.L70.Layer70ReplayRejected,
            C.L66.Layer66ReplayRejected,C.L62.Layer62ReplayRejected,
            C.L58.Layer58ReplayRejected,C.L49.Layer49ReplayRejected,
            C.L37.Layer37ReplayRejected} &&
            return
        rethrow()
    end
    error("invalid current88 profile accepted: " * label)
end

function main()
    registry, _registry_raw = _canonical_file_document(joinpath(
        @__DIR__, "..", "scalar_a1_release_current_profile_registry_v1_candidate.json"))
    C.validate_current88_registry(registry)
    @assert length(registry["body"]["profiles"]) == 88

    current33 = deepcopy(registry)
    current33["body"]["profiles"] = Any[
        row for row in current33["body"]["profiles"]
        if row["artifact_schema"] in C._CURRENT_CR1_SCHEMAS]
    current33["registry_id"] = C.CURRENT_CR1_PROFILE_REGISTRY_ID
    C.validate_current33_registry(current33)
    @assert length(current33["body"]["profiles"]) == 33

    for (filename, artifact_id, validator) in (
            ("identity_domain_registry_current_candidate.json",
             C._IDENTITY_ARTIFACT_ID, C._validate_identity_registry),
            ("atlas_subject_artifact_current_candidate.json",
             C._SUBJECT_ARTIFACT_ID, C._validate_subject_registry),
            ("atlas_validator_component_current_candidate.json",
             C._COMPONENT_ARTIFACT_ID, C._validate_component_registry))
        path = joinpath(@__DIR__, "..", filename)
        raw = read(path)
        document = C._parse_json_line(raw, filename)
        validator(document, raw, artifact_id)
    end

    cr1, cr1_raw = _canonical_file_document(joinpath(
        @__DIR__, "..", "atlas_cr1_runtime_contract_current_candidate.json"))
    _validated_cr1, cr1_occurrences = C._validate_current_cr1_runtime(
        cr1, cr1_raw, C._CURRENT_CR1_RUNTIME_ID)
    @assert length(cr1_occurrences) == 65
    @assert count(row -> row.role == "runtime_component_registry_snapshot",
                  cr1_occurrences) == 1

    qualification, _qualification_raw = _canonical_file_document(joinpath(
        @__DIR__, "..",
        "solver_verifier_category_v2_release_qualification_direct_runtime_candidate.json"))
    C._validate_current_qualification_runtime(qualification)
    @assert length(C._current_qualification_occurrences(
        qualification, C._CURRENT_QUALIFICATION_RUNTIME_ID)) == 259

    descriptor = only(
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] == IR.RUNTIME_CONTRACT_SCHEMA)
    changed_descriptor = deepcopy(descriptor)
    changed_descriptor["dependency_rules"] = [
        row for row in changed_descriptor["dependency_rules"]
        if row["role"] != "runtime_component_registry_snapshot"]
    _rejects(
        () -> C._validate_current_runtime_descriptor(changed_descriptor),
        "missing typed current component snapshot role")

    changed_cr1 = deepcopy(cr1)
    changed_cr1["body"]["scientific_authority"] = true
    changed_cr1["runtime_id"] = C._CURRENT_CR1_RUNTIME_PREFIX * C._sha256(
        IR.canonical_stream_bytes(Any[
            C._CURRENT_CR1_RUNTIME_TAG, changed_cr1["body"]]))
    _rejects(
        () -> C._validate_current_cr1_runtime(
            changed_cr1, IR.canonical_stream_bytes(changed_cr1),
            changed_cr1["runtime_id"]),
        "promoted CR-1 scientific authority")

    changed_qualification = deepcopy(qualification)
    changed_qualification["body"]["release_authority"] = true
    changed_qualification["runtime_id"] = C.L83._runtime_content_id(
        changed_qualification["body"])
    _rejects(
        () -> C._validate_current_qualification_runtime(
            changed_qualification),
        "promoted qualification release authority")

    archive = joinpath(
        @__DIR__, "..", "..", ".autotqft", "runs",
        "scalar-a1-current-terminal-20260815")
    manifest_id =
        "closed-artifact-closure-manifest-sha256-" *
        "1cfea2a3576af8517a96a97bc89d5783953b06e8e8e39754c410a57124ef90be"
    if isdir(archive)
        manifest_path = joinpath(
            archive, "roots",
            IR.archive_address_filename("manifest", manifest_id, ".json"))
        manifest = IR.validate_closure_manifest(
            IR.parse_exact_json_bytes(read(manifest_path)))
        route_references = Any[
            reference for reference in manifest["body"]["artifact_index"]
            if reference["artifact_schema"] == C.L80.ROUTE_SCHEMA]
        @assert length(route_references) == 4
        route_documents = Any[]
        route_bodies = Any[]
        for reference in route_references
            artifact_id = String(reference["artifact_id"])
            raw = read(joinpath(
                archive, "objects",
                IR.archive_address_filename("artifact", artifact_id, ".bin")))
            document = IR.parse_exact_json_bytes(raw)
            body = C._validate_current_route(document)
            @assert document["route_manifest_id"] == artifact_id
            occurrences = C._current_route_occurrences(document, artifact_id)
            @assert length(occurrences) ==
                2 + body["source_artifact_count"] +
                body["additional_artifact_count"] + body["role_count"]
            @assert count(
                row -> row["artifact_schema"] in C._CURRENT_PROVENANCE_SCHEMAS,
                body["source_artifact_index"]) == 3
            push!(route_documents, document)
            push!(route_bodies, body)
        end
        @assert Set((String(body["route"]), String(body["category_level"]))
                    for body in route_bodies) == Set((
            ("scalar_category", "F"), ("scalar_category", "R"),
            ("a1_symmetry", "F"), ("a1_symmetry", "R")))

        function remint_route(document)
            changed = deepcopy(document)
            _id_field, domain, namespace, _body_schema =
                C.L80._DOCUMENT_PROFILES[C.L80.ROUTE_SCHEMA]
            identity = C.CI.mint_identity(
                domain, namespace, changed["canonical_identity"]["payload"])
            changed["canonical_identity"] = identity
            changed["route_manifest_id"] = identity["id"]
            changed
        end

        route = first(route_documents)
        changed_profile = deepcopy(route)
        changed_source = changed_profile["canonical_identity"]["payload"][
            "source_artifact_index"]
        current_index = findfirst(
            row -> row["artifact_schema"] in C._CURRENT_PROVENANCE_SCHEMAS,
            changed_source)
        changed_source[current_index]["artifact_schema"] =
            "unregistered-flat-current-profile@v1"
        changed_profile["canonical_identity"]["payload"][
            "source_artifact_accounting_sha256"] = C._sha256(
                IR.canonical_stream_bytes(changed_source))
        changed_profile = remint_route(changed_profile)
        _rejects(
            () -> C._validate_current_route(changed_profile),
            "unregistered current route source profile")

        changed_route_accounting = deepcopy(route)
        changed_route_accounting["canonical_identity"]["payload"][
            "source_artifact_accounting_sha256"] = repeat("0", 64)
        changed_route_accounting = remint_route(changed_route_accounting)
        _rejects(
            () -> C._validate_current_route(changed_route_accounting),
            "changed current route source accounting")

        changed_role = deepcopy(route)
        changed_body = changed_role["canonical_identity"]["payload"]
        changed_body["role_bindings"][1]["artifact"] =
            changed_body["source_profile_registry"]
        changed_body["role_binding_accounting_sha256"] = C._sha256(
            IR.canonical_stream_bytes(changed_body["role_bindings"]))
        changed_role = remint_route(changed_role)
        _rejects(
            () -> C._validate_current_route(changed_role),
            "mistyped current route role target")

        archive_references = Dict(
            String(reference["artifact_id"]) => Dict{String,Any}(reference)
            for reference in manifest["body"]["artifact_index"])
        archive_bytes = Dict{String,Vector{UInt8}}()
        for artifact_id in keys(archive_references)
            archive_bytes[artifact_id] = read(joinpath(
                archive, "objects", IR.archive_address_filename(
                    "artifact", artifact_id, ".bin")))
        end
        control_documents = Dict{String,Any}()
        component_raw = archive_bytes[C._COMPONENT_ARTIFACT_ID]
        component_registry = C._parse_json_line(
            component_raw, "focused current component registry")
        C._validate_component_registry(
            component_registry, component_raw, C._COMPONENT_ARTIFACT_ID)
        control_documents[C._COMPONENT_ARTIFACT_ID] = component_registry
        current_cr1 = IR.parse_exact_json_bytes(
            archive_bytes[C._CURRENT_CR1_RUNTIME_ID])
        C._validate_current_cr1_runtime(
            current_cr1, archive_bytes[C._CURRENT_CR1_RUNTIME_ID],
            C._CURRENT_CR1_RUNTIME_ID)
        control_documents[C._CURRENT_CR1_RUNTIME_ID] = current_cr1

        current_runtimes = Dict{String,Any}()
        @assert [C._CURRENT_CONTROL_RUNTIME_SPECS[schema].occurrence_count
                 for schema in C._CURRENT_CONTROL_RUNTIME_ORDER] ==
            [137, 5, 4, 4, 4, 4, 4]
        for schema in C._CURRENT_CONTROL_RUNTIME_ORDER
            spec = C._CURRENT_CONTROL_RUNTIME_SPECS[schema]
            reference = only(
                row for row in manifest["body"]["artifact_index"]
                if row["artifact_schema"] == schema)
            artifact_id = String(reference["artifact_id"])
            @assert artifact_id == spec.runtime_id
            document = IR.parse_exact_json_bytes(archive_bytes[artifact_id])
            C._validate_current_control_runtime(document, registry)
            occurrences = C._current_control_runtime_occurrences(
                document, artifact_id, registry)
            @assert length(occurrences) == spec.occurrence_count
            @assert document["runtime_id"] == artifact_id
            current_runtimes[schema] = document
            control_documents[artifact_id] = document
        end
        C._validate_current_control_runtime_stack(
            archive_references, archive_bytes, control_documents, registry)

        function remint_runtime(document, spec)
            changed = deepcopy(document)
            changed["runtime_id"] = spec.prefix * C._sha256(
                IR.canonical_stream_bytes(Any[spec.tag, changed["body"]]))
            changed
        end

        historical_registries = Dict(
            C.L37.RUNTIME_SCHEMA => C.L37.LAYER37_PROFILE_REGISTRY_ID,
            C.L49.C6_RUNTIME_SCHEMA => C.L49.LAYER47_PROFILE_REGISTRY_ID,
            C.L49.ASSURANCE_RUNTIME_SCHEMA => C.L49.LAYER49_PROFILE_REGISTRY_ID,
            C.L58.RUNTIME_SCHEMA => C.L58.LAYER58_PROFILE_REGISTRY_ID,
            C.L62.RUNTIME_SCHEMA => C.L62.LAYER62_PROFILE_REGISTRY_ID,
            C.L66.RUNTIME_SCHEMA => C.L66.LAYER66_PROFILE_REGISTRY_ID,
            C.L70.RUNTIME_SCHEMA => C.L70.LAYER70_PROFILE_REGISTRY_ID,
        )
        for schema in C._CURRENT_CONTROL_RUNTIME_ORDER
            spec = C._CURRENT_CONTROL_RUNTIME_SPECS[schema]
            changed = deepcopy(current_runtimes[schema])
            changed["body"]["profile_registry"]["registry_id"] =
                historical_registries[schema]
            changed = remint_runtime(changed, spec)
            _rejects(
                () -> C._validate_current_control_runtime(changed, registry),
                "historical registry substituted into current " * spec.stage)
        end

        admission_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[C.L62.RUNTIME_SCHEMA]
        changed_registry = deepcopy(current_runtimes[C.L62.RUNTIME_SCHEMA])
        changed_registry["body"]["profile_registry"]["registry_id"] =
            "closed-artifact-profile-registry-sha256-" * repeat("0", 64)
        changed_registry = remint_runtime(changed_registry, admission_spec)
        _rejects(
            () -> C._validate_current_control_runtime(
                changed_registry, registry),
            "unknown registry substituted into current admission Runtime")

        c6_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[C.L49.C6_RUNTIME_SCHEMA]
        changed_binding = deepcopy(current_runtimes[C.L49.C6_RUNTIME_SCHEMA])
        changed_binding["body"]["profile_component_binding"] = deepcopy(
            current_runtimes[C.L49.ASSURANCE_RUNTIME_SCHEMA]["body"][
                "profile_component_binding"])
        changed_binding = remint_runtime(changed_binding, c6_spec)
        _rejects(
            () -> C._validate_current_control_runtime(changed_binding, registry),
            "another current scope binding substituted into current C6 Runtime")

        changed_registry_binding = deepcopy(
            current_runtimes[C.L49.C6_RUNTIME_SCHEMA])
        payload = deepcopy(changed_registry_binding["body"][
            "profile_component_binding"]["payload"])
        payload["current_registry"] = deepcopy(C._CURRENT_ATLAS_SOURCE_REFERENCE)
        changed_registry_binding["body"]["profile_component_binding"] =
            C.CI.mint_identity(C._CURRENT_DESCRIPTOR_DOMAIN, "VC", payload)
        changed_registry_binding = remint_runtime(
            changed_registry_binding, c6_spec)
        _rejects(
            () -> C._validate_current_control_runtime(
                changed_registry_binding, registry),
            "another component registry substituted into current C6 binding")

        c7_spec = C._CURRENT_CONTROL_RUNTIME_SPECS[C.L70.RUNTIME_SCHEMA]
        changed_source = deepcopy(current_runtimes[C.L70.RUNTIME_SCHEMA])
        pop!(changed_source["body"]["components"])
        changed_source = remint_runtime(changed_source, c7_spec)
        _rejects(
            () -> C._validate_current_control_runtime(changed_source, registry),
            "missing current independent-C7 stage-local source")

        changed_base = deepcopy(current_runtimes[C.L62.RUNTIME_SCHEMA])
        changed_base["body"][admission_spec.base_field]["artifact_id"] =
            "atlas-native-n-context-runtime-sha256-" * repeat("0", 64)
        changed_base = remint_runtime(changed_base, admission_spec)
        _rejects(
            () -> C._validate_current_control_runtime(changed_base, registry),
            "another predecessor substituted into current admission Runtime")

        changed_authority = deepcopy(current_runtimes[C.L58.RUNTIME_SCHEMA])
        changed_authority["body"]["scientific_authority"] = true
        changed_authority = remint_runtime(
            changed_authority,
            C._CURRENT_CONTROL_RUNTIME_SPECS[C.L58.RUNTIME_SCHEMA])
        _rejects(
            () -> C._validate_current_control_runtime(
                changed_authority, registry),
            "promoted current native Runtime authority")

        cr1_sources = C._resolved_current_source_rows(
            current_cr1["body"]["components"], archive_references,
            archive_bytes, "focused current CR-1 Runtime")
        successor_sources = C._resolved_current_source_rows(
            current_runtimes[C.L37.RUNTIME_SCHEMA]["body"]["components"],
            archive_references, archive_bytes,
            "focused current successor Runtime")
        dependency_sources = Dict{String,Any}()
        for (name, source) in cr1_sources
            C._merge_current_source!(
                dependency_sources, name, source, "focused current CR-1")
        end
        for (name, source) in successor_sources
            C._merge_current_source!(
                dependency_sources, name, source, "focused current successor")
        end
        successor_component = current_runtimes[C.L37.RUNTIME_SCHEMA]["body"][
            "profile_component_binding"]["payload"]["component"]
        dependency_paths = C._validate_current_control_dependency_closure(
            successor_component, dependency_sources,
            "focused current successor")
        missing_dependency_sources = copy(dependency_sources)
        delete!(missing_dependency_sources, first(dependency_paths))
        _rejects(
            () -> C._validate_current_control_dependency_closure(
                successor_component, missing_dependency_sources,
                "focused incomplete successor"),
            "missing one of 179 transitive profile-compiler sources")

        changed_bytes = copy(archive_bytes)
        alias_id = C._CURRENT_COMPONENT_SOURCE_REFERENCE["artifact_id"]
        changed_bytes[alias_id] = copy(changed_bytes[alias_id])
        changed_bytes[alias_id][1] = xor(changed_bytes[alias_id][1], 0x01)
        _rejects(
            () -> C._validate_current_control_runtime_stack(
                archive_references, changed_bytes, control_documents, registry),
            "changed current component alias bytes")

        frozen_validators = Dict(
            C.L37.RUNTIME_SCHEMA => C.L37._validate_runtime,
            C.L49.C6_RUNTIME_SCHEMA => C.L49._validate_c6_runtime,
            C.L49.ASSURANCE_RUNTIME_SCHEMA => C.L49._validate_assurance_runtime,
            C.L58.RUNTIME_SCHEMA => C.L58._validate_runtime,
            C.L62.RUNTIME_SCHEMA => C.L62._validate_runtime,
            C.L66.RUNTIME_SCHEMA => C.L66._validate_runtime,
            C.L70.RUNTIME_SCHEMA => C.L70._validate_runtime,
        )
        for schema in C._CURRENT_CONTROL_RUNTIME_ORDER
            _rejects(
                () -> frozen_validators[schema](current_runtimes[schema]),
                "frozen reader accepted current " *
                    C._CURRENT_CONTROL_RUNTIME_SPECS[schema].stage)
        end

        receipt_references = Any[
            reference for reference in manifest["body"]["artifact_index"]
            if reference["artifact_schema"] == C.L58.ADMISSION_RECEIPT_SCHEMA]
        @assert length(receipt_references) == 4
        for reference in receipt_references
            artifact_id = String(reference["artifact_id"])
            raw = read(joinpath(
                archive, "objects",
                IR.archive_address_filename("artifact", artifact_id, ".bin")))
            receipt = IR.parse_exact_json_bytes(raw)
            projection = C._validate_current_admission_receipt(receipt)
            @assert projection["identity"]["id"] == artifact_id
            occurrences = C._current_receipt_occurrences(receipt, artifact_id)
            @assert length(occurrences) == 1
            @assert only(occurrences).role == "admitted_record"
        end

        manifest_references = Any[
            reference for reference in manifest["body"]["artifact_index"]
            if reference["artifact_schema"] ==
                C.L58.ADMISSION_MANIFEST_SCHEMA]
        @assert length(manifest_references) == 4
        manifest_projections = Any[]
        manifest_documents = Any[]
        for reference in manifest_references
            artifact_id = String(reference["artifact_id"])
            raw = read(joinpath(
                archive, "objects",
                IR.archive_address_filename("artifact", artifact_id, ".bin")))
            document = IR.parse_exact_json_bytes(raw)
            projection = C._validate_current_admission_manifest(document)
            @assert projection["identity"]["id"] == artifact_id
            @assert length(projection["receipts"]) in (1, 2)
            @assert length(projection["records"]) ==
                length(projection["receipts"])
            @assert length(projection["edges"]) in (0, 1)
            occurrences = C._current_manifest_occurrences(document, artifact_id)
            @assert length(occurrences) == length(projection["receipts"])
            @assert all(row -> row.role == "admission_receipt", occurrences)
            push!(manifest_projections, projection)
            push!(manifest_documents, document)
        end
        @assert sort([length(row["records"]) for row in manifest_projections]) ==
            [1, 1, 2, 2]
        @assert sort([length(row["edges"]) for row in manifest_projections]) ==
            [0, 0, 1, 1]

        function remint_manifest(document)
            changed = deepcopy(document)
            identity = C.CI.mint_identity(
                C.L58._MANIFEST_DOMAIN, "RM",
                changed["canonical_identity"]["payload"])
            changed["canonical_identity"] = identity
            changed["manifest_id"] = identity["id"]
            changed
        end

        two_record_index = findfirst(
            row -> length(row["records"]) == 2, manifest_projections)
        two_record_manifest = manifest_documents[two_record_index]
        changed_edge = deepcopy(two_record_manifest)
        changed_edge["canonical_identity"]["payload"][
            "dependency_edge_index"][1]["role"] = "not_support_dependency"
        changed_edge = remint_manifest(changed_edge)
        _rejects(
            () -> C._validate_current_admission_manifest(changed_edge),
            "changed current admission dependency edge")

        cycle_records = Dict{String,Any}(
            "record-a" => nothing, "record-b" => nothing)
        cycle_edges = Any[
            Dict{String,Any}(
                "dependency_record" => Dict{String,Any}("id" => "record-a"),
                "dependent_record" => Dict{String,Any}("id" => "record-b")),
            Dict{String,Any}(
                "dependency_record" => Dict{String,Any}("id" => "record-b"),
                "dependent_record" => Dict{String,Any}("id" => "record-a")),
        ]
        _rejects(
            () -> C._validate_current_manifest_acyclic(
                cycle_records, cycle_edges),
            "cyclic current admission dependency graph")

        changed_accounting = deepcopy(two_record_manifest)
        changed_accounting["canonical_identity"]["payload"][
            "dependency_accounting_sha256"] = repeat("0", 64)
        changed_accounting = remint_manifest(changed_accounting)
        _rejects(
            () -> C._validate_current_admission_manifest(changed_accounting),
            "changed current admission dependency accounting")

        changed_receipt_accounting = deepcopy(two_record_manifest)
        changed_receipt_accounting["canonical_identity"]["payload"][
            "receipt_accounting_sha256"] = repeat("0", 64)
        changed_receipt_accounting = remint_manifest(changed_receipt_accounting)
        _rejects(
            () -> C._validate_current_admission_manifest(
                changed_receipt_accounting),
            "changed current admission receipt accounting")

        changed_runtime = deepcopy(two_record_manifest)
        runtime = C.L58._identity_reference(
            changed_runtime["canonical_identity"]["payload"]["runtime_contract"],
            "focused current manifest runtime")
        runtime["payload"]["contract"]["contract_version"] =
            "unreviewed-arbitrary-runtime"
        runtime = C.CI.mint_identity(
            C._CURRENT_ATLAS_RUNTIME_DOMAIN, "RC", runtime["payload"])
        changed_runtime["canonical_identity"]["payload"]["runtime_contract"] =
            C.L58._identity_ref(runtime)
        changed_runtime = remint_manifest(changed_runtime)
        _rejects(
            () -> C._validate_current_admission_manifest(changed_runtime),
            "arbitrary current admission Runtime")

        first_reference = first(receipt_references)
        first_raw = read(joinpath(
            archive, "objects", IR.archive_address_filename(
                "artifact", first_reference["artifact_id"], ".bin")))
        first_receipt = IR.parse_exact_json_bytes(first_raw)
        projection = C._validate_current_admission_receipt(first_receipt)
        changed_assurance = deepcopy(projection["assurance"])
        changed_assurance["payload"]["complete_support_accounting"] = false
        changed_assurance = C.CI.mint_identity(
            C.L58._ASSURANCE_DOMAIN, "AB", changed_assurance["payload"])
        _rejects(
            () -> C._validate_current_assurance_identity(
                changed_assurance, projection["record_identity"]),
            "changed current assurance accounting")
    end

    println(
        "scalar_a1_release_current88_independent_profile_test: exact " *
        "33/88-profile registry validation, three flat semantic-interface " *
        "artifacts, 65-occurrence current CR-1 Runtime, 259-occurrence " *
        "qualification Runtime, exact current 40/50/52/61/65/69/73 profile " *
        "control-Runtime stack with 137/5/4/4/4/4/4 occurrences, typed " *
        "component scopes, stage-local bytes, common 179-path dependency " *
        "closure, and predecessor chain, four current release routes and " *
        "admission receipts when the retained archive is present, four exact " *
        "current admission manifests, and adversarial no-authority/profile/" *
        "binding/source/base/accounting controls passed")
end

main()
