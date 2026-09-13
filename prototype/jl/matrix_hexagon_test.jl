#!/usr/bin/env julia
# Exact matrix-hexagon controls. Rep(A4) is constructed independently from
# explicit finite-group representations and the symmetric tensor-factor flip
# by the retained historical producer, now reproduced exactly by
# autotqft.completion.representations.alternating_four. This checker sees only
# the resulting exact F/R coordinates.
include(joinpath(@__DIR__, "src", "Verify.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Verify
using .GaugeClasses
using Nemo
using Test
import JSON

const Q = Nemo.QQBarField()
const FIXTURE = joinpath(
    @__DIR__, "..", "fixtures", "mult_control_a4.spec.json")

function write_doc(path, doc)
    open(path, "w") do io
        JSON.print(io, doc)
    end
    path
end

function exact_algnum(z)
    Zx, _ = Nemo.polynomial_ring(Nemo.ZZ, "t")
    mp = Nemo.minpoly(Zx, z)
    degree = Nemo.degree(mp)
    if degree == 1
        value = Nemo.QQ(
            -Nemo.coeff(mp, 0), Nemo.coeff(mp, 1))
        return Dict(
            "rat" => [
                BigInt(Nemo.numerator(value)),
                BigInt(Nemo.denominator(value))])
    end
    coeffs = [
        BigInt(Nemo.coeff(mp, i))
        for i in 0:degree]
    coeffs[end] < 0 &&
        (coeffs = [-coefficient for coefficient in coeffs])
    content = foldl(
        gcd, (abs(coefficient) for coefficient in coeffs);
        init = BigInt(0))
    content == 1 ||
        (coeffs = [div(coefficient, content)
                   for coefficient in coeffs])
    Dict(
        "coeffs" => coeffs,
        "root_order" => Verify.Exact.EXACT_ROOT_ORDER,
        "root_index" =>
            Verify.Exact.exact_root_index(coeffs, z))
end

function exact_matrix_doc(template, FM, RM)
    doc = deepcopy(template)
    doc["schema"] = "spec@v3"
    doc["indexing"] = "multiplicity@v2"
    doc["F"] = Dict(
        join(
            vcat(
                collect(base),
                string.(collect(indices))),
            "|") => exact_algnum(value)
        for (base, block) in FM
        for (indices, value) in block)
    doc["R"] = Dict(
        join(
            vcat(
                collect(base),
                string.(collect(indices))),
            "|") => exact_algnum(value)
        for (base, block) in RM
        for (indices, value) in block)
    doc
end

function gauge_tables(
        labels, unit, Nd, FM, RM, gauge;
        sigma = Dict(label => label for label in labels))
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    nonunit = [label for label in labels if label != unit]
    gauged_FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left = [
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        right = [
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        isempty(left) && continue
        Fblock = matrix(
            Q,
            [FM[(
                 sigma[a], sigma[b], sigma[c],
                 sigma[d], sigma[row[1]], sigma[col[1]])][
                 (row[2], row[3], col[2], col[3])]
             for row in left, col in right])
        Uleft = zero_matrix(Q, length(left), length(left))
        for row in eachindex(left), col in eachindex(left)
            er, alr, ber = left[row]
            ec, alc, bec = left[col]
            er == ec || continue
            Uleft[row, col] =
                gauge[(a, b, er)][alr, alc] *
                gauge[(er, c, d)][ber, bec]
        end
        Uright =
            zero_matrix(Q, length(right), length(right))
        for row in eachindex(right), col in eachindex(right)
            fr, gar, der = right[row]
            fc, gac, dec = right[col]
            fr == fc || continue
            Uright[row, col] =
                gauge[(b, c, fr)][gar, gac] *
                gauge[(a, fr, d)][der, dec]
        end
        transformed = Uleft * Fblock * inv(Uright)
        for (row, (e, al, be)) in enumerate(left),
            (col, (f, ga, de)) in enumerate(right)
            block = get!(
                gauged_FM, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarFieldElem}())
            block[(al, be, ga, de)] =
                transformed[row, col]
        end
    end

    gauged_RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        raw = RM[(sigma[a], sigma[b], sigma[c])]
        block = matrix(
            Q,
            [raw[(row, col)]
             for row in 1:n, col in 1:n])
        transformed =
            gauge[(a, b, c)] *
            block *
            inv(gauge[(b, a, c)])
        gauged_RM[(a, b, c)] = Dict(
            (row, col) => transformed[row, col]
            for row in 1:n for col in 1:n)
    end
    gauged_FM, gauged_RM
end

@testset "scalar embedding agrees with the scalar hexagon" begin
    work = mktempdir()
    scalar_doc = Dict{String,Any}(
        "schema" => "spec@v1",
        "ring" => "SEMION_MATRIX_EMBEDDING",
        "cat" => "control",
        "labels" => ["1", "s"],
        "unit" => "1",
        "N" => Any[
            Any["1", "1", "1", 1],
            Any["1", "s", "s", 1],
            Any["s", "1", "s", 1],
            Any["s", "s", "1", 1]],
        "F" => Dict(
            "s|s|s|s|1|1" =>
                Dict("rat" => Any[-1, 1])),
        "R" => Dict(
            "s|s|1" => Dict(
                "coeffs" => Any[1, 0, 1],
                "re" => 0.0,
                "im" => 1.0)),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    scalar_path = write_doc(
        joinpath(work, "semion-v1.json"), scalar_doc)
    scalar = Verify.verify_braided(scalar_path)
    @test scalar[1] == :PROVED
    lifted = deepcopy(scalar_doc)
    lifted["schema"] = "spec@v2"
    lifted["F"] = Dict(
        key * "|1|1|1|1" => value
        for (key, value) in lifted["F"])
    lifted["R"] = Dict(
        key * "|1|1" => value
        for (key, value) in lifted["R"])
    lifted_path = write_doc(
        joinpath(work, "semion-v2.json"), lifted)
    @test Verify.verify_braided_v2(lifted_path)[1] ==
          scalar[1]
end

@testset "order-three pullback direction" begin
    labels = ["1", "a", "b", "c"]
    unit = "1"
    bits = Dict(
        "1" => (0, 0), "a" => (1, 0),
        "b" => (0, 1), "c" => (1, 1))
    label_of = Dict(value => key for (key, value) in bits)
    product(x, y) = label_of[(
        xor(bits[x][1] == 1, bits[y][1] == 1) ? 1 : 0,
        xor(bits[x][2] == 1, bits[y][2] == 1) ? 1 : 0)]
    Nd = Dict(
        (a, b, product(a, b)) => 1
        for a in labels for b in labels)
    cocycle(a, b, c) =
        isodd(bits[a][1] * bits[b][1] * bits[c][1]) ?
            Q(-1) : Q(1)
    FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for a in labels, b in labels, c in labels
        unit in (a, b, c) && continue
        d = product(product(a, b), c)
        e = product(a, b)
        f = product(b, c)
        FM[(a, b, c, d, e, f)] =
            Dict((1, 1, 1, 1) => cocycle(a, b, c))
    end
    template = Dict{String,Any}(
        "schema" => "spec@v3",
        "indexing" => "multiplicity@v2",
        "ring" => "V4_ORDER_THREE_PULLBACK",
        "cat" => "control",
        "labels" => labels,
        "unit" => unit,
        "N" => Any[
            Any[a, b, product(a, b), 1]
            for a in labels for b in labels],
        "F" => Dict{String,Any}(),
        "R" => Dict{String,Any}(),
        "unrecognised" => Any[],
        "multiplicity_free" => true)
    work = mktempdir()
    source_path = write_doc(
        joinpath(work, "v4-source.json"),
        exact_matrix_doc(template, FM, Dict()))
    @test Verify.verify_fusion_category_v2(
              source_path)[1] == :PROVED

    cycle_sigma = Dict(
        "1" => "1", "a" => "b",
        "b" => "c", "c" => "a")
    inverse_sigma = Dict(
        value => key for (key, value) in cycle_sigma)
    pullback_F = Dict(
        base => deepcopy(FM[
            ntuple(index -> cycle_sigma[base[index]], 6)])
        for base in keys(FM))
    pullback_path = write_doc(
        joinpath(work, "v4-pullback.json"),
        exact_matrix_doc(template, pullback_F, Dict()))
    @test Verify.verify_fusion_category_v2(
              pullback_path)[1] == :PROVED

    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd)
    witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, nothing, pullback_F, nothing,
            cycle_sigma, gauge)
    @test witness[1] == :PROVED
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, nothing, pullback_F, nothing,
              inverse_sigma, gauge)[1] ==
          :DISPROVED
end

@testset "independently constructed braided Rep(A4)" begin
    @test Verify.verify_fusion_category_v2(FIXTURE)[1] ==
          :PROVED
    braided = Verify.verify_braided_v2(FIXTURE)
    @test braided[1] == :PROVED
    @test occursin("matrix hexagon", braided[2])

    labels, unit, Nd, FM, RM =
        Verify.load_spec_v2(FIXTURE)
    @test get(Nd, ("3", "3", "3"), 0) == 2
    @test RM[("3", "3", "3")] == Dict(
        (1, 1) => Q(0), (1, 2) => Q(1),
        (2, 1) => Q(1), (2, 2) => Q(0))
    for ((a, b, c), raw) in RM
        n = get(Nd, (a, b, c), 0)
        block = matrix(
            Q,
            [raw[(row, col)]
             for row in 1:n, col in 1:n])
        reverse_raw = RM[(b, a, c)]
        reverse = matrix(
            Q,
            [reverse_raw[(row, col)]
             for row in 1:n, col in 1:n])
        @test block * reverse == identity_matrix(Q, n)
    end

    work = mktempdir()
    template = JSON.parsefile(FIXTURE)
    exact = exact_matrix_doc(template, FM, RM)
    exact_path = write_doc(
        joinpath(work, "a4-exact-v3.json"), exact)
    @test Verify.verify_braided_v2(exact_path)[1] ==
          :PROVED

    # A non-diagonal GL(2) vertex-basis change exercises the full joint
    # F/R convention. The transformed R^{33}_3 is not symmetric, so a hidden
    # transpose or reversed gauge factor is detected.
    gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0)
    gauge[("3", "3", "3")] =
        matrix(Q, [Q(2) Q(1); Q(0) Q(1)])
    gauged_FM, gauged_RM =
        gauge_tables(labels, unit, Nd, FM, RM, gauge)
    gauged = exact_matrix_doc(
        template, gauged_FM, gauged_RM)
    gauged_path = write_doc(
        joinpath(work, "a4-gauged-v3.json"), gauged)
    @test Verify.verify_braided_v2(gauged_path)[1] ==
          :PROVED
    gauged_R333 = gauged_RM[("3", "3", "3")]
    @test gauged_R333[(1, 2)] !=
          gauged_R333[(2, 1)]

    identity_sigma = Dict(label => label for label in labels)
    matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, RM, gauged_FM, gauged_RM,
            identity_sigma, gauge)
    @test matrix_witness[1] == :PROVED
    @test matrix_witness[3]["f_blocks_checked"] > 0
    @test matrix_witness[3]["r_blocks_checked"] > 0
    @test matrix_witness[3]["claim_scope"] ==
          "positive orbit membership only"

    fusion_matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, nothing, gauged_FM, nothing,
            identity_sigma, gauge)
    @test fusion_matrix_witness[1] == :PROVED
    @test fusion_matrix_witness[3][
              "r_blocks_checked"] == 0

    identity_gauge = Dict(
        key => identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, identity_gauge)[1] ==
          :DISPROVED

    incomplete_gauge = copy(gauge)
    delete!(incomplete_gauge, ("3", "3", "3"))
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, incomplete_gauge)[1] ==
          :INPUT_INCOMPLETE

    singular_gauge = copy(gauge)
    singular_gauge[("3", "3", "3")] =
        matrix(Q, [Q(1) Q(0); Q(0) Q(0)])
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, singular_gauge)[1] ==
          :INPUT_INVALID

    unit_changing_sigma = copy(identity_sigma)
    unit_changing_sigma["1"] = "3"
    unit_changing_sigma["3"] = "1"
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              unit_changing_sigma, gauge)[1] ==
          :INPUT_INVALID

    mutated_target_R = deepcopy(gauged_RM)
    mutated_target_R[("3", "3", "3")][(1, 1)] += Q(1)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, mutated_target_R,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    mutated_target_F = deepcopy(gauged_FM)
    mutated_F_key = first(keys(mutated_target_F))
    mutated_F_entry =
        first(keys(mutated_target_F[mutated_F_key]))
    mutated_target_F[mutated_F_key][mutated_F_entry] += Q(1)
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, mutated_target_F, gauged_RM,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    zeta = Dict(
        "1" => Q(2), "1p" => Q(3),
        "1pp" => Q(5), "3" => Q(7))
    full_gauge = Dict(
        key => (
            zeta[key[1]] * zeta[key[2]] /
                zeta[key[3]]) * gauge[key]
        for key in keys(gauge))
    full_gauged_FM, full_gauged_RM =
        gauge_tables(
            labels, unit, Nd, FM, RM, full_gauge)
    @test full_gauged_FM == gauged_FM
    @test full_gauged_RM == gauged_RM
    normalized =
        GaugeClasses.normalize_matrix_gauge_units(
            labels, unit, Nd, full_gauge)
    @test normalized[1] == :PROVED
    normalized_gauge = normalized[3]
    @test all(
        normalized_gauge[key] ==
            identity_matrix(Q, multiplicity)
        for (key, multiplicity) in Nd
        if multiplicity > 0 &&
           (key[1] == unit || key[2] == unit))
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, gauged_FM, gauged_RM,
              identity_sigma, normalized_gauge)[1] ==
          :PROVED
    inconsistent_units = copy(full_gauge)
    inconsistent_units[("1", "3", "3")] =
        Q(3) * identity_matrix(Q, 1)
    @test GaugeClasses.normalize_matrix_gauge_units(
              labels, unit, Nd,
              inconsistent_units)[1] ==
          :INPUT_INVALID

    outer_sigma = Dict(
        "1" => "1", "1p" => "1pp",
        "1pp" => "1p", "3" => "3")
    sigma_gauged_FM, sigma_gauged_RM =
        gauge_tables(
            labels, unit, Nd, FM, RM, gauge;
            sigma = outer_sigma)
    sigma_gauged = exact_matrix_doc(
        template, sigma_gauged_FM, sigma_gauged_RM)
    sigma_gauged_path = write_doc(
        joinpath(work, "a4-outer-gauged-v3.json"),
        sigma_gauged)
    @test Verify.verify_braided_v2(
              sigma_gauged_path)[1] == :PROVED
    outer_matrix_witness =
        GaugeClasses.verify_matrix_parent_gauge_witness(
            labels, unit, Nd,
            FM, RM, sigma_gauged_FM, sigma_gauged_RM,
            outer_sigma, gauge)
    @test outer_matrix_witness[1] == :PROVED
    @test outer_matrix_witness[3]["relabeling"] ==
          [outer_sigma[label] for label in labels]
    @test GaugeClasses.verify_matrix_parent_gauge_witness(
              labels, unit, Nd,
              FM, RM, sigma_gauged_FM, sigma_gauged_RM,
              identity_sigma, gauge)[1] ==
          :DISPROVED

    wrong_joint = exact_matrix_doc(
        template, gauged_FM, RM)
    wrong_joint_path = write_doc(
        joinpath(work, "a4-wrong-joint-gauge.json"),
        wrong_joint)
    wrong_joint_verdict =
        Verify.verify_braided_v2(wrong_joint_path)
    @test wrong_joint_verdict[1] == :DISPROVED
    @test occursin("matrix hex", wrong_joint_verdict[2])

    missing = deepcopy(template)
    delete!(missing["R"], "3|3|3|2|1")
    missing_path = write_doc(
        joinpath(work, "a4-missing-R.json"), missing)
    @test Verify.verify_braided_v2(missing_path)[1] ==
          :INPUT_INCOMPLETE

    mutated = deepcopy(template)
    mutated["R"]["3|3|3|1|1"] = Dict("rat" => [1, 1])
    mutated_path = write_doc(
        joinpath(work, "a4-mutated-R.json"), mutated)
    mutated_verdict = Verify.verify_braided_v2(mutated_path)
    @test mutated_verdict[1] == :DISPROVED
    @test occursin("matrix hex", mutated_verdict[2])

    contradictory_unit = deepcopy(template)
    contradictory_unit["R"]["1|3|3|1|1"] =
        Dict("rat" => [2, 1])
    contradictory_unit_path = write_doc(
        joinpath(work, "a4-bad-unit-R.json"),
        contradictory_unit)
    @test Verify.verify_braided_v2(
              contradictory_unit_path)[1] ==
          :INPUT_INVALID
end

println("MATRIX HEXAGON TESTS PASS")
