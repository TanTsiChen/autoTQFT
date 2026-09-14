"""Check one complete source/Cuntz/parent/metric correspondence.

The caller must resolve a separately positive category proof for these exact
parent bytes. This kernel neither repeats pentagons nor decides a category
pair. A failed correspondence or supplied metric is not nonexistence evidence.
"""

using SHA, Nemo
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupCuntzCategory.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantTarget.jl"))
include(joinpath(@__DIR__, "src", "CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(@__DIR__, "scientific_exact_verifier_progress.jl"))

function check_cyclic_source_parent(source_path, parent_path; progress=nothing)
    source_raw, parent_raw = read(source_path), read(parent_path)
    parent = Verify.SpecIO.parse_exact_json(String(copy(parent_raw)))
    parent["schema"] == "spec@v3" && parent["indexing"] == "multiplicity@v2" &&
        isempty(parent["R"]) || error("source/parent: expected a complete fusion-only matrix parent")
    built = CyclicNearGroupInvariantArtifact.construct_category_from_exact_invariant_artifact(
        source_path; ring=parent["ring"], category=parent["cat"],
        coefficient_arithmetic=:relative_field, progress=progress)
    category = built.category
    f_count = sum(length, values(category.F); init=0)
    tracker = Verify.SpecIO.start_progress(progress, "CUNTZ_SOURCE_PARENT_BYTES",
        () -> f_count + 2)
    mktempdir() do root
        path = joinpath(root, "complete.json")
        Verify.SpecIO.emit_matrix_spec(category.labels, category.unit,
            category.fusion, category.F, path; rblocks=category.R,
            ring=category.ring, cat=category.category,
            coordinate_advance=coordinate -> Verify.SpecIO.advance_progress!(tracker, coordinate))
        if read(path) != parent_raw
            Verify.SpecIO.fail_progress!(tracker, ("COMPLETE_BYTE_COMPARISON",))
            error("source/parent: complete constructed bytes differ from the supplied parent")
        end
    end
    Verify.SpecIO.advance_progress!(tracker, ("COMPLETE_BYTE_COMPARISON",))
    Verify.SpecIO.finish_progress!(tracker)
    # Byte equality binds these actual matrices to the supplied parent, not
    # merely to a family name or a self-reported generation record.
    gram = Dict(key => identity_matrix(Verify.QQBAR, n) for (key,n) in category.fusion)
    metric = Verify.verify_compatible_unitary_witness_v2(category.labels,
        category.unit, category.fusion, category.F, gram; progress=progress)
    first(metric) == :PROVED || error("source/parent: supplied identity metric did not prove isometry")
    read(source_path) == source_raw && read(parent_path) == parent_raw ||
        error("source/parent: inputs changed during replay")
    Dict("profile" => "cyclic-cuntz-source-parent-and-identity-metric@v1",
        "source_sha256" => bytes2hex(sha256(source_raw)),
        "source_byte_count" => length(source_raw),
        "subject_sha256" => bytes2hex(sha256(parent_raw)),
        "subject_byte_count" => length(parent_raw),
        "N_count" => length(category.fusion), "F_count" => f_count, "R_count" => 0,
        "metric_blocks_checked" => length(gram),
        "associator_blocks_checked" => metric[3]["associator_blocks_checked"],
        "complete_constructed_bytes_equal" => true, "compatible_unitarity" => true,
        "parent_verification_repeated" => false, "category_pair_decided" => false)
end

if abspath(PROGRAM_FILE) == @__FILE__
    length(ARGS) == 2 || error("usage: cyclic_near_group_source_parent_check.jl SOURCE.json PARENT.json")
    progress = ScientificExactVerifierProgress.verifier_progress_callback(
        "cyclic_near_group", "SOURCE_PARENT_METRIC_REPLAY", "complete-parent")
    result = check_cyclic_source_parent(ARGS...; progress=progress)
    print(Verify.SpecIO.canonical_json(result), "\n")
end
