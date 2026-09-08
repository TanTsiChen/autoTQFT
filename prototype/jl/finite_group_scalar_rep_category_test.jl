#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "FiniteGroupScalarRepCategory.jl"))

using .Solve
using .FiniteGroupScalarRepCategory
using SHA

cases = [
    (
        name = "Rep(D6)",
        family = dihedral_irreducibles(3),
        labels = ["1", "e", "r1"],
        counts = (11, 24, 6),
        equations = (683, 258),
        dual_pair = ("e", "e"),
        fusion_sha256 =
            "f917105a91f10a19711ab8f411684af7cafec823dbef8478964b6eab6e8bc083",
        spec_bytes_sha256 = (
            1321,
            "8b4c8efc5ca15382938ae069a7465bd33cbba22051844c9d432807bb2a03a7b0"),
    ),
    (
        name = "Rep(D20)",
        family = dihedral_irreducibles(10),
        labels = ["x00", "x01", "x10", "x11",
                  "r1", "r2", "r3", "r4"],
        counts = (88, 991, 73),
        equations = (149312, 16640),
        dual_pair = ("x01", "x01"),
        fusion_sha256 =
            "23f3b5e13a6b0ec69ccd77a1d43e3e19220ba54740ae4ca7b210b1a140c93597",
        spec_bytes_sha256 = (
            39346,
            "a5336bc23f2743cb64bcf3f003a10669ac5b37edba6e9f65b90af5991d4c2fb0"),
    ),
    (
        name = "Rep(D26)",
        family = dihedral_irreducibles(13),
        labels = ["1", "e", "r1", "r2", "r3", "r4", "r5", "r6"],
        counts = (106, 1399, 91),
        equations = (289598, 23648),
        dual_pair = ("e", "e"),
        fusion_sha256 =
            "0f2c9c68e88d30cf527b05b34f13b636b960412e7d7a58388ce1dac137ff3c25",
        spec_bytes_sha256 = (
            51468,
            "0fc65862677caae82b806b68e131c0993867123480ff1e64005ddcb4e683899f"),
    ),
    (
        name = "Rep(Dic5)",
        family = dicyclic_irreducibles(5),
        labels = ["x0", "x1", "x2", "x3", "r1", "r2", "r3", "r4"],
        counts = (88, 991, 73),
        equations = (149312, 16640),
        dual_pair = ("x1", "x3"),
        fusion_sha256 =
            "7dfb011e322b566e3e72ac56e6853be74f2271eb7ff0b16206b9ea29b2f34260",
        spec_bytes_sha256 = (
            49756,
            "4fecc0aaacc2781e13811ce30448bedb692c16debc08cbdccf5943ef36a4b9c7"),
    ),
]

observations = String[]
mktempdir() do directory
    for case in cases
        category = construct_scalar_category(
            case.family;
            ring = case.name * "-fusion-ring",
            category = case.name * "-deterministic-CG-gauge")
        category.labels == case.labels ||
            error("$(case.name) label order changed")
        (length(category.fusion), length(category.F), length(category.R)) ==
            case.counts || error("$(case.name) N/F/R denominator changed")
        all(multiplicity == 1 for multiplicity in values(category.fusion)) ||
            error("$(case.name) scalar construction gained multiplicity")
        fusion_rows = [Any[a, b, c, multiplicity]
            for ((a, b, c), multiplicity) in
                sort(collect(category.fusion); by = pair -> pair[1])]
        bytes2hex(SHA.sha256(codeunits(Solve.canonical_json(fusion_rows)))) ==
            case.fusion_sha256 ||
            error("$(case.name) exact fusion rows changed")
        get(category.fusion, (
            case.dual_pair[1], case.dual_pair[2], category.unit), 0) == 1 ||
            error("$(case.name) exact dual pair changed")

        path = joinpath(directory, case.name * ".spec.json")
        Solve.emit_spec(
            category.labels, category.unit, category.fusion,
            category.F, path;
            rtab = category.R,
            ring = category.ring,
            cat = category.category)
        raw = read(path)
        (length(raw), bytes2hex(SHA.sha256(raw))) ==
            case.spec_bytes_sha256 ||
            error("$(case.name) exact N/F/R bytes changed")
        events = Any[]
        verification = Solve.Verify.verify_closed_scalar_object(
            path; progress = event -> push!(events, event))
        verification.fusion[1] == :PROVED ||
            error("$(case.name) failed the general pentagon verifier")
        verification.braided !== nothing &&
            verification.braided[1] == :PROVED ||
            error("$(case.name) failed the general hexagon verifier")
        verification.classification[1] == :symmetric ||
            error("$(case.name) did not classify as symmetric")
        starts = [(event.phase, event.total) for event in events
                  if event.state == "STARTED"]
        returns = [(event.phase, event.completed, event.total) for event in events
                   if event.state == "RETURNED"]
        classification_denominators = [
            ("MODULAR_CLASSIFICATION_PERRON_ROOTS",
             length(category.labels)),
            ("MODULAR_CLASSIFICATION_NORMS", 1),
            ("MODULAR_CLASSIFICATION_MUGER_CENTER", 1),
            ("MODULAR_CLASSIFICATION_CANONICAL_TWISTS", 1),
            ("MODULAR_CLASSIFICATION_TWIST_ORDERS", 1),
            ("MODULAR_CLASSIFICATION_TOTAL_DIMENSION", 1),
            ("MODULAR_CLASSIFICATION_MODULAR_DATA", 1),
            ("MODULAR_CLASSIFICATION_TWIST_PHASES", 1),
            ("MODULAR_CLASSIFICATION_S_DETERMINANT", 1),
        ]
        starts == vcat([
            ("EXACT_SPEC_VALUE_RECONSTRUCTION",
             case.counts[2] + case.counts[3]),
            ("SCALAR_PENTAGON", case.equations[1]),
            ("SCALAR_HEXAGON", case.equations[2]),
        ], classification_denominators) ||
            error("$(case.name) progress denominator changed")
        returns == vcat([
            ("EXACT_SPEC_VALUE_RECONSTRUCTION",
             case.counts[2] + case.counts[3],
             case.counts[2] + case.counts[3]),
            ("SCALAR_PENTAGON", case.equations[1], case.equations[1]),
            ("SCALAR_HEXAGON", case.equations[2], case.equations[2]),
        ], [(phase, total, total)
            for (phase, total) in classification_denominators]) ||
            error("$(case.name) progress closure changed")
        push!(observations,
            "$(case.name):$(join(case.counts, '/'))")
    end
end

print(
    "finite_group_scalar_rep_category_test: PASS ",
    join(observations, " "), " all_pentagon_hexagon=symmetric\n")
