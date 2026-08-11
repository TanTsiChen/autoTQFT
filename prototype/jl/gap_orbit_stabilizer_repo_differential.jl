#!/usr/bin/env julia
# Focused repository-side differential for the proposal-only GAP V4 trial.
# This process never invokes GAP.  It consumes one canonical trial document,
# compares every finite action element with the current exact Julia routines,
# and runs the ordinary exact fusion and braided verifiers on all orbit points.

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve
using .GaugeClasses
import JSON, Nemo

length(ARGS) == 1 || error(
    "usage: gap_orbit_stabilizer_repo_differential.jl <trial.json>")

document = JSON.parsefile(ARGS[1])
document["schema"] ==
    "gap-v4-fr-orbit-stabilizer-trial@candidate-v1" ||
    error("wrong GAP orbit/stabilizer trial schema")
document["authority"] == Dict{String,Any}(
    "status" => "proposal-trial-only",
    "category" => false,
    "f_symbols" => false,
    "r_symbols" => false,
    "equivalence" => false,
    "orbit_completeness" => false,
    "identity" => false,
    "admission" => false,
    "release" => false,
    "writer" => false,
    "product" => false,
    "backend_completeness" => false,
    "executable_source_binding" => false) ||
    error("GAP orbit/stabilizer trial authority changed")
document["backend_proposal"]["outcome"] == "PROPOSAL" ||
    error("repository differential requires a completed GAP proposal")
document["independent_python_replay"]["outcome"] ==
    "PROVED_DIFFERENTIAL" ||
    error("repository differential requires the Python independent replay")

exported = document["backend_proposal"]["gap_export"]
fixture = exported["fixture"]
labels = ["1", "x", "y", "z"]
fixture["label_order"] == labels || error("V4 label order changed")
fixture["point_order"] == [1, 2, 3, 4] ||
    error("V4 point order changed")
bits = Dict(
    "1" => (0, 0), "x" => (1, 0),
    "y" => (0, 1), "z" => (1, 1))
label_by_bits = Dict(value => key for (key, value) in bits)
add(a, b) = label_by_bits[(
    xor(bits[a][1], bits[b][1]),
    xor(bits[a][2], bits[b][2]))]
Nd = Dict(
    (a, b, add(a, b)) => 1
    for a in labels for b in labels)

const Q = Solve.QQBAR
const QQ = Nemo.QQBarFieldElem
fkeys = NTuple{6,String}[]
for a in labels[2:end], b in labels[2:end], c in labels[2:end]
    e = add(a, b)
    f = add(b, c)
    d = add(e, c)
    push!(fkeys, (a, b, c, d, e, f))
end
rkeys = NTuple{3,String}[
    (a, b, add(a, b))
    for a in labels[2:end] for b in labels[2:end]]
label_at = Dict(index => label for (index, label) in enumerate(labels))
numeric_fkeys = [
    [findfirst(==(label), labels) for label in key]
    for key in fkeys]
numeric_rkeys = [
    [findfirst(==(label), labels) for label in key]
    for key in rkeys]
fixture["f_key_order"] == numeric_fkeys ||
    error("V4 F key universe changed")
fixture["r_key_order"] == numeric_rkeys ||
    error("V4 R key universe changed")

function point_tables(point)
    fvalues = point["f_values"]
    rvalues = point["r_values"]
    length(fvalues) == length(fkeys) ||
        error("incomplete exported F point")
    length(rvalues) == length(rkeys) ||
        error("incomplete exported R point")
    F = Dict{NTuple{6,String},QQ}(
        key => Q(Int(value))
        for (key, value) in zip(fkeys, fvalues))
    R = Dict{NTuple{3,String},QQ}(
        key => Q(Int(value))
        for (key, value) in zip(rkeys, rvalues))
    F, R
end

orbit_pairs = [point_tables(point) for point in exported["orbit"]]
length(orbit_pairs) == 3 || error("wrong exported orbit cardinality")
start_F, start_R = point_tables(fixture["start"])

position = Dict(label => index for (index, label) in enumerate(labels))
element_tuples = [
    Tuple(Int.(row["image_tuple"]))
    for row in exported["group"]["elements"]]
inverse_tuples = [
    Tuple(Int.(row["inverse_pullback_tuple"]))
    for row in exported["group"]["elements"]]
length(element_tuples) == 6 || error("wrong exported group cardinality")

# Current exact Aut(N) must agree as a set, never merely by order.
repo_automorphisms = GaugeClasses.ring_automorphisms(
    labels, "1", Nd)
repo_element_tuples = sort!([
    Tuple(position[sigma[label]] for label in labels)
    for sigma in repo_automorphisms])
sort(element_tuples) == repo_element_tuples ||
    error("GAP and current exact Julia Aut(N) differ element-for-element")

# The exported GAP right action uses the inverse image tuple as the repository
# pullback.  Recompute every one of the 3 x 6 edges with the actual relabelers.
action_table = exported["action_table"]
length(action_table) == 3 || error("wrong action-table row count")
for point_index in eachindex(orbit_pairs)
    F, R = orbit_pairs[point_index]
    for element_index in eachindex(element_tuples)
        inverse_tuple = inverse_tuples[element_index]
        sigma = Dict(
            labels[index] => label_at[inverse_tuple[index]]
            for index in eachindex(labels))
        Fimage = GaugeClasses.relabel_table(F, fkeys, sigma)
        Rimage = GaugeClasses.relabel_r_table(R, rkeys, sigma)
        target = Int(action_table[point_index][element_index])
        1 <= target <= length(orbit_pairs) ||
            error("action table target is outside the orbit")
        target_F, target_R = orbit_pairs[target]
        Fimage == target_F ||
            error("Julia F relabel edge differs from GAP action")
        Rimage == target_R ||
            error("Julia R relabel edge differs from GAP action")
    end
end

# Direct current-repository pullbacks of the start must produce exactly the
# same three raw F/R points, even though the GAP right-action bridge uses the
# inverse element on each named edge.
repo_raw_orbit = Set{Tuple}()
for sigma in repo_automorphisms
    Fimage = GaugeClasses.relabel_table(start_F, fkeys, sigma)
    Rimage = GaugeClasses.relabel_r_table(start_R, rkeys, sigma)
    push!(repo_raw_orbit, Tuple(vcat(
        [Fimage[key] for key in fkeys],
        [Rimage[key] for key in rkeys])))
end
exported_raw_orbit = Set(
    Tuple(vcat(
        [F[key] for key in fkeys],
        [R[key] for key in rkeys]))
    for (F, R) in orbit_pairs)
repo_raw_orbit == exported_raw_orbit ||
    error("Julia relabel orbit differs element-for-element")

# Current exact joint-gauge classification must see three distinct gauge
# classes and one complete Aut(N) orbit, with every one of the 18 edges replayed.
classification = GaugeClasses.classify_braided_orbits(
    orbit_pairs, fkeys, rkeys, labels, "1", Nd)
classification["certified"] === true ||
    error("current Julia braided orbit classifier did not certify the control")
sort!(sort!.(deepcopy(classification["classes"])); by = first) ==
    [[1], [2], [3]] ||
    error("current Julia joint-gauge classes changed")
sort!(only(classification["orbits"])) == [1, 2, 3] ||
    error("current Julia Aut(N) orbit changed")
length(classification["membership_witnesses"]) == 18 ||
    error("current Julia braided orbit edge census changed")
classification["membership_replay"]["replayed"] === true ||
    error("current Julia braided orbit replay failed")
classified_elements = sort!([
    Tuple(position[label] for label in row)
    for row in classification["automorphisms"]])
classified_elements == repo_element_tuples ||
    error("classifier Aut(N) list differs element-for-element")

# The actual parent stabilizer code must return all six fusion actions but only
# the same two F/R actions exported by GAP.
forgetful = GaugeClasses.classify_refinement_stabilizer_forgetful_map(
    start_F, start_R, fkeys, rkeys, labels, "1", Nd)
forgetful["certified"] === true ||
    error("current Julia parent-stabilizer replay failed")
fusion_stabilizer = sort!([
    Tuple(position[label] for label in row)
    for row in forgetful["fusion_stabilizer_label_actions"]])
braided_stabilizer = sort!([
    Tuple(position[label] for label in row)
    for row in forgetful["braided_stabilizer_label_actions"]])
exported_stabilizer = sort!([
    Tuple(Int.(row)) for row in exported["stabilizer_elements"]])
fusion_stabilizer == repo_element_tuples ||
    error("current Julia fusion stabilizer is not all Aut(N)")
braided_stabilizer == exported_stabilizer ||
    error("GAP and current Julia F/R stabilizers differ element-for-element")
length(braided_stabilizer) == 2 ||
    error("wrong current Julia F/R stabilizer order")

# Each raw point is a complete exact braided category.  These are the existing
# ordinary exact routines, not a replacement copied into this driver.
verified = mktempdir() do directory
    count = 0
    for (index, (F, R)) in enumerate(orbit_pairs)
        path = joinpath(directory, "v4-orbit-$(index).json")
        Solve.emit_spec(
            labels, "1", Nd, F, path;
            rtab = R,
            ring = "V4",
            cat = "GAP-V4-orbit-control")
        fusion = Solve.Verify.verify_fusion_category(path)
        braided = Solve.Verify.verify_braided(path)
        fusion[1] == :PROVED ||
            error("ordinary Julia fusion verifier rejected an orbit point")
        braided[1] == :PROVED ||
            error("ordinary Julia braided verifier rejected an orbit point")
        count += 1
    end
    count
end
verified == 3 || error("ordinary verifier coverage is incomplete")

println(
    "GAP_ORBIT_STABILIZER_REPO_DIFFERENTIAL|PROVED|",
    length(repo_element_tuples), "|",
    length(orbit_pairs), "|",
    length(braided_stabilizer), "|",
    length(classification["membership_witnesses"]), "|",
    verified)
