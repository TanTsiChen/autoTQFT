#!/usr/bin/env julia
"""Cross-stack exact-root regression helper.

`emit OUTDIR` solves the Ising Pentagon system from N alone, orders every
solution by canonical exact F content, emits spec@v3 bytes, and verifies every
file independently.

`spine OBJECT_DIR SPEC_DIR RESULTS_JSONL` reconstructs the Python-ingested KB
payloads and their source specs as exact QQBar tables, compares them entry by
entry, and runs the ordinary spine reader/mint core.

The Python orchestrator is `../spec_v3_e2e_test.py`.
"""

mode = isempty(ARGS) ? "" : ARGS[1]

if mode == "emit"
    length(ARGS) == 2 ||
        error("usage: spec_v3_e2e_driver.jl emit OUTDIR")
    include(joinpath(@__DIR__, "src", "Solve.jl"))
    using .Solve
    import JSON, Nemo

    outdir = ARGS[2]
    mkpath(outdir)
    labels = ["1", "p", "s"]
    unit = "1"
    Nd = Dict{Tuple{String,String,String},Int}(
        key => 1 for key in (
            ("1", "1", "1"),
            ("1", "p", "p"),
            ("1", "s", "s"),
            ("p", "1", "p"),
            ("s", "1", "s"),
            ("p", "p", "1"),
            ("p", "s", "s"),
            ("s", "p", "s"),
            ("s", "s", "1"),
            ("s", "s", "p")))
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    outcome = Solve.solve_pentagon(labels, unit, Nc)
    outcome isa Solve.PentagonSolved ||
        error("Ising exact solver did not return PentagonSolved")

    candidates = Dict{String,Any}[]
    scratch = mktempdir()
    for (index, table) in enumerate(outcome.solutions)
        path = joinpath(scratch, "candidate_$index.json")
        Solve.emit_spec(
            labels, unit, Nd, table, path;
            ring = "R3_V3E2E",
            cat = "ordering-candidate")
        push!(candidates, JSON.parsefile(path))
    end
    sort!(candidates; by = doc -> Solve.canonical_json(doc["F"]))
    length(candidates) == length(outcome.solutions) ||
        error("canonical Ising solution ordering lost a table")

    saw_nonrational = Ref(false)
    for (index, doc) in enumerate(candidates)
        doc["cat"] = "cat_$index"
        path = joinpath(outdir, "solved_$index.json")
        open(path, "w") do io
            write(io, Solve.canonical_json(doc))
        end
        verdict = Solve.Verify.verify_fusion_category(path)
        verdict[1] == :PROVED ||
            error("solver-emitted spec failed exact verification: $(verdict[1])")
        for value in values(doc["F"])
            haskey(value, "coeffs") &&
                (saw_nonrational[] = true)
            (haskey(value, "re") || haskey(value, "im")) &&
                error("production v3 output contains a legacy numeric selector")
        end
    end
    saw_nonrational[] ||
        error("Ising v3 control did not exercise a non-rational exact root")
    println(
        "spec_v3_e2e emit: ",
        length(candidates),
        " solver tables verified")

elseif mode == "spine"
    length(ARGS) == 4 ||
        error(
            "usage: spec_v3_e2e_driver.jl spine " *
            "OBJECT_DIR SPEC_DIR RESULTS_JSONL")
    include(joinpath(@__DIR__, "src", "Spine.jl"))
    using .Spine
    import JSON

    object_dir, spec_dir, results_path = ARGS[2:4]
    spec_files = sort!(
        filter(
            name -> occursin(r"^solved_[0-9]+\.json$", name),
            readdir(spec_dir)))
    isempty(spec_files) &&
        error("no solver-emitted specs were supplied")
    records = Tuple[]
    for (index, spec_file) in enumerate(spec_files)
        entry_file =
            "SOLVED__R3_V3E2E__$(index).json"
        entry_path = joinpath(object_dir, entry_file)
        isfile(entry_path) ||
            error("missing ingested KB parent $entry_file")
        entry = JSON.parsefile(entry_path)
        spec = JSON.parsefile(joinpath(spec_dir, spec_file))
        payload = entry["payload"]["object"]
        payload["F"] == spec["F"] ||
            error("Python ingestion rewrote an exact F value object")
        from_entry =
            Spine._table(payload["F"], Val(6))
        from_spec =
            Spine._table(spec["F"], Val(6))
        from_entry == from_spec ||
            error("spine and spec readers reconstructed different exact F tables")
        push!(records, (:parent, index, entry))
    end

    ENV["RESULTS_JSONL"] = results_path
    minted = Spine.mint_ring("R3_V3E2E", records)
    minted > 0 ||
        error("spine reader emitted no exact F spine")
    rows = [
        JSON.parse(line)
        for line in eachline(results_path)
        if !isempty(strip(line))]
    any(
        row -> get(row, "kind", "") == "spine" &&
               get(row, "level", "") == "F",
        rows) ||
        error("spine output contains no F-level identity")
    println(
        "spec_v3_e2e spine: ",
        length(records),
        " ingested tables reconstructed; ",
        minted,
        " spines minted")

else
    error(
        "usage: spec_v3_e2e_driver.jl " *
        "emit OUTDIR | spine OBJECT_DIR SPEC_DIR RESULTS_JSONL")
end
