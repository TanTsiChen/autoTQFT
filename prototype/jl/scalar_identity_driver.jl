#!/usr/bin/env julia

"""Compute exact SP2 identities of upstream-verified scalar spec@v3 inputs.

This internal driver consumes canonical N layouts from the qualified Python
identity owner. It materializes the complete exact presentation and computes only
its scalar ``Aut(N) ⋉ Gauge`` identity without rechecking coherence. The
scalar-refinement profile additionally checks its parent and complete child
sets. Neither profile compares a catalogue or grants admission, release,
writer or product authority.
"""

if length(ARGS) == 4 && ARGS[2] == "scalar_refinements"
    include(joinpath(@__DIR__, "src", "ScalarRefinements.jl"))
    const SpecIO = ScalarRefinements.SpecIO
    const ScalarIdentity = ScalarRefinements.ScalarIdentity
else
    include(joinpath(@__DIR__, "src", "SpecIO.jl"))
    include(joinpath(@__DIR__, "src", "ScalarIdentity.jl"))
end

using .SpecIO
using .ScalarIdentity

const OUTPUT_SCHEMA =
    "causal-survivor-scalar-identity-kernel@v2-candidate"
const PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
const PROGRESS_SCHEMA =
    "scientific-operational-progress-event@v1-candidate"

function _emit_progress(payload)
    try
        phase = String(payload.phase)
        state = String(payload.state)
        has_total = hasproperty(payload, :total) &&
            hasproperty(payload, :completed)
        total = has_total ? max(1, Int(payload.total)) : 1
        completed = has_total ? Int(payload.completed) : 1
        ordinal = state == "STARTED" ? 1 :
            min(total, max(1, state == "FAILED" ? completed + 1 : completed))
        batched = hasproperty(payload, :unit_id)
        event = Dict{String,Any}(
            "schema" => PROGRESS_SCHEMA,
            "lane" => batched ? "sp2_identity_batch" : "scalar_identity",
            "context" => batched ? "BATCH_KERNEL" : "ONE_COMPLETE_CATEGORY",
            "phase" => phase,
            "unit_kind" => batched ? String(payload.unit_kind) :
                phase == "EXACT_SPEC_VALUE_RECONSTRUCTION" ?
                "EXACT_VALUE" : "IDENTITY_STAGE",
            "unit_id" => batched ? String(payload.unit_id) : "subject",
            "unit_ordinal" => batched ? Int(payload.completed) : ordinal,
            "unit_count" => total,
            "state" => state,
            "scientific_authority" => false,
            "execution_authority" => false,
            "resume_authority" => false,
            "standalone_authority" => false,
        )
        for (key, value) in pairs(payload)
            key in (
                :phase, :state, :scientific_authority,
                :execution_authority, :resume_authority,
                :standalone_authority, :unit_kind, :unit_id,
                :unit_ordinal, :unit_count) && continue
            event[String(key)] = value
        end
        write(stderr, PROGRESS_PREFIX)
        write(stderr, ScalarIdentity.encode(event))
        write(stderr, "\n")
        flush(stderr)
    catch
        nothing
    end
end

function _braided_kernel(orbit)
    output = Dict{String,Any}(
        "schema" => OUTPUT_SCHEMA,
        "profile_outcome" => "PROVED",
        "gauge_signature_schema" => ScalarIdentity.SCALAR_GAUGE_SIGNATURE_SCHEMA,
        "local_category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "reference_catalogue_loaded" => false,
        "pairwise_reference_comparison_computed" => false,
        "admission_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    merge!(output, orbit)
end

function _refinement_data(value)
    value isa ScalarIdentity.Nemo.QQBarFieldElem && return SpecIO.Exact.serialize_qqbar(value)
    value isa NamedTuple && return Dict(String(key)=>_refinement_data(item) for (key,item) in pairs(value))
    value isa AbstractDict && return Dict(key=>_refinement_data(item) for (key,item) in value)
    value isa Union{AbstractVector,Tuple} && return [_refinement_data(item) for item in value]
    value
end

function _within_root(root, value)
    value isa String && !isempty(value) || error("scalar batch input path is absent")
    direct = abspath(value)
    relative = relpath(direct, root)
    (relative == ".." || startswith(relative, "../") || startswith(relative, "..\\")) &&
        error("scalar batch input escapes its private root")
    isfile(direct) || error("scalar batch input is absent")
    realpath(direct) == direct || error("scalar batch input traverses a symlink")
    direct
end

function _batch(request_path, root; fusion_only=false)
    request = SpecIO.load_spec_document(request_path)
    request isa AbstractDict &&
        Set(keys(request)) == Set(["schema", "occurrence_ids", "n_groups"]) ||
        error("scalar batch request fields changed")
    request["schema"] == "causal-survivor-scalar-identity-batch-request@v1-candidate" ||
        error("scalar batch request schema changed")
    ids, groups = request["occurrence_ids"], request["n_groups"]
    ids isa AbstractVector && !isempty(ids) &&
        all(id -> id isa String && !isempty(id), ids) && length(Set(ids)) == length(ids) ||
        error("scalar batch occurrence identities are absent or repeated")
    groups isa AbstractVector && !isempty(groups) || error("scalar batch N groups are absent")
    declared, seen = Set(ids), Set{String}()
    results = Dict{String,Any}()
    for (group_index, group) in enumerate(groups)
        group isa AbstractDict && Set(keys(group)) == Set(["n_identity_id", "items", "layout"]) ||
            error("scalar batch N group fields changed")
        n_id, items = group["n_identity_id"], group["items"]
        n_id isa String && !isempty(n_id) || error("scalar batch N identity is absent")
        items isa AbstractVector && !isempty(items) || error("scalar batch N group is empty")
        _emit_progress((; phase="N_GROUP", state="STARTED", unit_kind="EXACT_N_GROUP",
            unit_id=n_id, completed=group_index, total=length(groups)))
        presentations, item_ids = Any[], String[]
        for item in items
            item isa AbstractDict && Set(keys(item)) == Set(["occurrence_id", "spec_path"]) ||
                error("scalar batch item fields changed")
            id = item["occurrence_id"]
            id isa String && id in declared && !(id in seen) ||
                error("scalar batch item identity is undeclared or repeated")
            push!(seen, id)
            push!(item_ids, id)
            push!(presentations, SpecIO.load(_within_root(root, item["spec_path"])).data)
        end
        offset = length(results)
        function progress(payload)
            if payload.phase == "OCCURRENCE"
                _emit_progress(merge(payload, (unit_kind="SP2_OCCURRENCE",
                    unit_id=item_ids[payload.completed],
                    completed=offset + payload.completed, total=length(ids))))
            else
                _emit_progress(merge(payload, (unit_kind="IDENTITY_STAGE", unit_id=n_id,
                    completed=hasproperty(payload, :completed) ? payload.completed : 1,
                    total=hasproperty(payload, :total) ? payload.total : 1)))
            end
        end
        kernels = ScalarIdentity.scalar_orbit_batch(presentations,
            ScalarIdentity.canonical_layout(group["layout"]);
            fusion_only=fusion_only, progress=progress)
        for (id, orbit) in zip(item_ids, kernels)
            results[id] = Dict{String,Any}("occurrence_id" => id,
                "kernel" => fusion_only ? orbit : _braided_kernel(orbit))
        end
        _emit_progress((; phase="N_GROUP", state="RETURNED", unit_kind="EXACT_N_GROUP",
            unit_id=n_id, completed=group_index, total=length(groups)))
    end
    seen == declared || error("scalar batch lost an occurrence")
    Dict{String,Any}(
        "schema" => "causal-survivor-scalar-identity-batch-kernel@v1-candidate",
        "occurrence_ids" => ids, "occurrence_count" => length(ids),
        "result_count" => length(results), "results" => Any[results[id] for id in ids],
        "diagnostics" => Dict{String,Any}(
            "n_domain_count" => length(groups),
            "orbit_context_construction_count" => length(groups),
            "categorical_profile" => fusion_only ? "fusion_category" : "braided_fusion_category",
            "identity_evaluation_count" => length(results),
            "one_process_for_complete_batch" => true,
            "n_context_reused_within_group" => true,
            "local_category_algebra_recomputed" => false,
            "pairwise_comparison_computed" => false,
            "catalogue_loaded" => false))
end

function main()
    if length(ARGS) in (3, 4) && ARGS[1] == "--batch"
        length(ARGS) == 3 || ARGS[4] == "fusion_category" || error("unsupported scalar batch profile")
        root = abspath(ARGS[3])
        isdir(root) && realpath(root) == root || error("scalar batch private root is invalid")
        result = _batch(_within_root(root, ARGS[2]), root; fusion_only=length(ARGS) == 4)
        write(stdout, ScalarIdentity.encode(result))
        return
    end
    length(ARGS) in (3, 4) && ARGS[end-1] == "--canonical-layout" ||
        error("internal scalar identity driver requires a prepared canonical N layout")
    profile = length(ARGS) == 4 ? ARGS[2] : "braided_fusion_category"
    profile in ("fusion_category", "braided_fusion_category", "scalar_refinements") ||
        error("unsupported scalar identity profile")
    layout = ScalarIdentity.canonical_layout(SpecIO.load_spec_document(last(ARGS)))
    if profile == "scalar_refinements"
        _emit_progress((; phase="COMPLETE_SCALAR_REFINEMENTS", state="STARTED"))
        result = ScalarRefinements.scalar_refinements(first(ARGS), layout)
        _emit_progress((; phase="COMPLETE_SCALAR_REFINEMENTS", state="RETURNED"))
        write(stdout, ScalarIdentity.encode(_refinement_data(result)))
        return
    end
    loaded = SpecIO.load(first(ARGS); progress = _emit_progress)
    labels, unit, multiplicities, f_table, r_table = loaded.data
    if profile == "fusion_category"
        isempty(r_table) || error("F-only identity requires an explicit empty R table")
        subject = ScalarIdentity.fusion_identity(
            labels, unit, multiplicities, f_table,
            layout; progress=_emit_progress)
        write(stdout, ScalarIdentity.encode(subject))
        return
    end
    orbit = ScalarIdentity.braided_orbit_fields(
        labels, unit, multiplicities, f_table, r_table,
        layout;
        progress = _emit_progress)
    write(stdout, ScalarIdentity.encode(_braided_kernel(orbit)))
end

main()
