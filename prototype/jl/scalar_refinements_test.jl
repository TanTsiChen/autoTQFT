#!/usr/bin/env julia
include(joinpath(@__DIR__, "src", "ScalarRefinements.jl"))
using .ScalarRefinements
using Nemo, Test

const S = ScalarRefinements
const G = S.GaugeClasses
const I = S.ScalarIdentity
const C = I.CanonicalIdentity
const Q = S.SpecIO.Exact.QQb
const ScalarIdentity = I
include(joinpath(@__DIR__, "scalar_identity_test_layouts.jl"))
const L = ScalarIdentityTestLayouts

function refine(document)
    document isa AbstractString && (document = S.Verify.load_spec_document(document))
    layout = L.layout(String.(document["labels"]), String(document["unit"]),
        [row for row in document["N"] if row[4] > 0])
    scalar_refinements(document, layout)
end

ids(groups) = sort!([g["identity"]["id"] for g in groups])
coordinates(children, labels) = [[S.Verify.Exact.serialize_qqbar(c[l]) for l in labels] for c in children]

function compute(directory, name, labels, unit, N, F, R)
    path = joinpath(directory, name * ".json")
    S.SpecIO.emit_spec(labels, unit, N, F, path; rtab=R, ring="refinement-control", cat=name)
    refine(path)
end

@testset "exact residual gauge index" begin
    # Independent determinantal divisors, not an SNF replay of the solver.
    for a in -2:2, b in -2:2, c in -2:2, d in -2:2
        matrix = Nemo.matrix(Nemo.ZZ, 2, 2, [a,b,c,d])
        expected = a*d-b*c != 0 ? nothing :
            a == b == 0 ? (c == d == 0 ? BigInt(1) : nothing) :
            BigInt(div(gcd(a,b), gcd(gcd(a,b),gcd(c,d))))
        @test G.residual_gauge_order(matrix, [1], [2]) == expected
        @test G.residual_gauge_order(matrix, [1,2], [2]) == 1
    end
    @test G.residual_gauge_order(Nemo.zero_matrix(Nemo.ZZ,0,0), Int[], Int[]) == 1
    n = big(2)^40
    matrix = Nemo.matrix(Nemo.ZZ,4,2,[n,0,0,n,1,0,0,1])
    @test G.residual_gauge_order(matrix,[1,2],[3,4]) == big(2)^80
    @test G.residual_gauge_order(matrix,[1,2],[1,2]) == 1
    @test_throws BoundsError G.residual_gauge_order(matrix,[5],[1])
end

@testset "complete scalar refinements and original mathematical values" begin
    original_path = joinpath(@__DIR__, "..", "fixtures", "scalar_refinement_z3.artifact.proposal.json")
    original_bytes = read(original_path)
    original = C.loads_exact_json(String(copy(original_bytes)))
    result = refine(original["parent_spec"])
    @test result.parents.fusion == original["parent_identities"]["fusion"]["canonical_identity"]
    @test result.parents.braided == original["parent_identities"]["braided"]["canonical_identity"]
    for kind in ("pivotal", "balanced")
        side = getproperty(result, Symbol(kind))
        raw = original["raw_children"][kind]
        complete = original["completeness_identity"]["payload"][kind]
        @test coordinates(side.coordinates, result.labels) == getindex.(raw,"coordinates")
        @test side.groups == original["quotient_children"][kind]
        @test side.point_count == complete["raw_child_count"] == 3
        @test side.smith_invariants == complete["smith_invariants"]
        @test sort!(length.(getindex.(side.groups,"raw_members"))) == [1,2]
        for group in side.groups, index in group["raw_members"]
            @test raw[index]["child"]["canonical_identity"] == group["identity"]
        end
    end
    @test result.pivotal.spherical == getindex.(original["raw_children"]["pivotal"],"spherical")
    @test result.balanced.ribbon == getindex.(original["raw_children"]["balanced"],"ribbon")
    @test count(!, result.balanced.ribbon) == 2 # Retain valid non-ribbon children.
    diagnostics = original["replay_diagnostics"]
    for key in ("fusion_stabilizer_label_actions", "braided_stabilizer_label_actions")
        old_key = replace(key,"_stabilizer"=>"_parent_stabilizer")
        @test result.forgetful[key] == diagnostics[old_key]
    end
    @test result.forgetful["forgetful_membership_witnesses"] == diagnostics["forgetful_membership_witnesses"]
    for key in ("balanced_child_orbits", "complete_action_lineage_witnesses", "orbit_lineage_witnesses")
        @test result.lineage[key] == diagnostics[key]
    end
    @test result.lineage["induced_pivotal_child_orbits"] == diagnostics["pivotal_child_orbits"]
    @test read(original_path) == original_bytes

    parent = S._verified_parent(original["parent_spec"])
    labels, unit, N, F, R = parent.labels, parent.unit, parent.Nd, parent.F, parent.R
    contexts = I.refinement_identity_context(labels, unit, N, F, R,
        L.layout(labels, unit, original["parent_spec"]["N"]))
    @test length(contexts.pivotal.minimizers) == 2
    @test length(contexts.balanced.minimizers) == 2
    for (kind, children) in ((:pivotal,result.pivotal), (:balanced,result.balanced))
        for group in children.groups, i in group["raw_members"]
            @test I.refinement_child_identity(kind, children.coordinates[i], contexts) == group["identity"]
        end
    end
    malformed = copy(first(result.pivotal.coordinates))
    malformed[unit] = Q(0)
    @test_throws ErrorException I.refinement_child_identity(:pivotal, malformed, contexts)
    delete!(malformed, unit)
    @test_throws ErrorException I.refinement_child_identity(:pivotal, malformed, contexts)
    @test_throws ErrorException I.refinement_child_identity(:unknown, first(result.pivotal.coordinates), contexts)
    incomplete = deepcopy(original["parent_spec"])
    empty!(incomplete["R"])
    @test_throws ErrorException refine(incomplete)
    incomplete = deepcopy(original["parent_spec"])
    incomplete["multiplicity_free"] = false
    @test_throws ErrorException refine(incomplete)

    @test S._check_partition(result.pivotal.groups, result.lineage["induced_pivotal_child_orbits"], 3)
    omitted = deepcopy(result.pivotal.groups)
    pop!(omitted[1]["raw_members"])
    @test_throws ErrorException S._check_partition(omitted, result.lineage["induced_pivotal_child_orbits"], 3)
    repeated = deepcopy(result.pivotal.groups)
    push!(repeated[1]["raw_members"], first(repeated[1]["raw_members"]))
    @test_throws ErrorException S._check_partition(repeated, result.lineage["induced_pivotal_child_orbits"], 3)
    @test_throws ErrorException S._assert_same_exact_child_set(result.pivotal.coordinates,
        vcat(result.pivotal.coordinates, [first(result.pivotal.coordinates)]), labels)
    omitted_lineage = deepcopy(result.lineage)
    pop!(omitted_lineage["orbit_lineage_witnesses"])
    @test_throws ErrorException S._check_lineage(omitted_lineage, result.balanced.groups, result.pivotal.groups)
    repeated_lineage = deepcopy(result.lineage)
    push!(repeated_lineage["orbit_lineage_witnesses"], first(repeated_lineage["orbit_lineage_witnesses"]))
    @test_throws ErrorException S._check_lineage(repeated_lineage, result.balanced.groups, result.pivotal.groups)
    wrong_class = deepcopy(result.balanced.groups)
    wrong_class[1]["classification"]["ribbon"] = !wrong_class[1]["classification"]["ribbon"]
    @test_throws ErrorException S._check_lineage(result.lineage, wrong_class, result.pivotal.groups)

    mktempdir() do directory
        # An arbitrary non-unit-modulus vertex gauge changes the displayed
        # tables, never the exact parent or complete child-orbit identities.
        gauge(a,b,c) = (a,b,c) == ("a","b","1") ? Q(2) : Q(1)
        Fg = Dict(k => begin a,b,c,d,e,f=k; v*gauge(a,b,e)*gauge(e,c,d)/(gauge(b,c,f)*gauge(a,f,d)) end for (k,v) in F)
        Rg = Dict((a,b,c) => v*gauge(a,b,c)/gauge(b,a,c) for ((a,b,c),v) in R)
        gauged = compute(directory,"gauge",labels,unit,N,Fg,Rg)
        @test gauged.parents == result.parents
        @test ids(gauged.pivotal.groups) == ids(result.pivotal.groups)
        @test ids(gauged.balanced.groups) == ids(result.balanced.groups)
        rename = Dict("1"=>"vac", "a"=>"p", "b"=>"q")
        renamed(table) = Dict(Tuple(rename[l] for l in k) => v for (k,v) in table)
        relabeled = compute(directory,"relabel",["q","vac","p"],"vac",renamed(N),renamed(F),renamed(R))
        @test relabeled.parents == result.parents
        @test ids(relabeled.pivotal.groups) == ids(result.pivotal.groups)
        @test ids(relabeled.balanced.groups) == ids(result.balanced.groups)
        reversed = G.reverse_braiding(R)
        @test G.reverse_braiding(reversed) == R
        @test reversed != R
        reverse_result = compute(directory,"reverse",labels,unit,N,F,reversed)
        @test reverse_result.parents.fusion == result.parents.fusion
        @test reverse_result.parents.braided != result.parents.braided
        @test isempty(intersect(ids(reverse_result.balanced.groups), ids(result.balanced.groups)))
        asymmetric = Dict(("a","b","1")=>Q(2), ("b","a","1")=>Q(3))
        @test G.reverse_braiding(asymmetric) == Dict(("a","b","1")=>inv(Q(3)), ("b","a","1")=>inv(Q(2)))
        bad_R = copy(R)
        delete!(bad_R,("a","b","1"))
        @test_throws KeyError G.reverse_braiding(bad_R)
        bad_R[("a","b","1")] = Q(0)
        @test_throws DivideError G.reverse_braiding(bad_R)
    end
end

@testset "rank-one empty coordinate universe" begin
    mktempdir() do directory
        result = compute(directory,"vec",["u"],"u",Dict(("u","u","u")=>1),
            Dict{NTuple{6,String},QQBarFieldElem}(),Dict{NTuple{3,String},QQBarFieldElem}())
        @test result.pivotal.point_count == result.balanced.point_count == 1
        @test length(result.pivotal.groups) == length(result.balanced.groups) == 1
        @test only(result.pivotal.spherical) && only(result.balanced.ribbon)
        @test length(result.lineage["orbit_lineage_witnesses"]) == 1
    end
end

@testset "empty exact refinement sets remain representable" begin
    inconsistent = [(row=Dict("u"=>1), constant=Q(c), channel=("u","u","u")) for c in (1,-1)]
    empty = S._solve_complete_refinement(["u"],inconsistent,"empty-control")
    @test isempty(empty.solutions) && isempty(empty.smith_invariants) && empty.point_count == 0
    @test S._assert_same_exact_child_set([], [], ["u"])
    @test S._check_partition([], [], 0)
    @test S._check_lineage(Dict("orbit_lineage_witnesses"=>[]), [], [])
end

println("COMPLETE SCALAR REFINEMENT TESTS PASS")
