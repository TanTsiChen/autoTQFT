#!/usr/bin/env julia
"""Replay a finite manifest of pointed quadratic specs in the canonical verifier.

The manifest is test-only input with rows ``{"path": ..., "expected": ...}``.
It supplies no parameter formula or answer to the verifier.  Every path is
parsed independently by ``Verify.verify_braided``.
"""

include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
import JSON

function main()
    length(ARGS) == 1 || error(
        "usage: pointed_quadratic_verifier_driver.jl MANIFEST.json")

    manifest = JSON.parsefile(ARGS[1])
    manifest isa AbstractDict ||
        error("pointed quadratic manifest is not an object")
    Set(keys(manifest)) == Set(["schema", "expected_counts", "rows"]) ||
        error("pointed quadratic manifest fields changed")
    manifest["schema"] ==
        "pointed-quadratic-verifier-manifest@test-v1" ||
        error("pointed quadratic manifest schema changed")
    expected_counts = manifest["expected_counts"]
    expected_counts isa AbstractDict ||
        error("pointed quadratic expected counts changed")
    Set(keys(expected_counts)) == Set(["PROVED", "DISPROVED"]) ||
        error("pointed quadratic expected count fields changed")
    all(value isa Integer && value >= 0 for value in values(expected_counts)) ||
        error("pointed quadratic expected count values changed")
    rows = manifest["rows"]
    rows isa AbstractVector ||
        error("pointed quadratic manifest rows changed")
    length(rows) == sum(values(expected_counts)) ||
        error("pointed quadratic manifest denominator changed")

    proved = 0
    disproved = 0
    for (ordinal, row) in enumerate(rows)
        row isa AbstractDict || error("manifest row $ordinal is not an object")
        Set(keys(row)) == Set(["path", "expected"]) ||
            error("manifest row $ordinal fields changed")
        path = row["path"]
        expected = row["expected"]
        path isa String || error("manifest row $ordinal path changed")
        expected in ("PROVED", "DISPROVED") ||
            error("manifest row $ordinal expectation changed")
        result = Verify.verify_braided(path)
        observed = String(result[1])
        observed == expected || error(
            "manifest row $ordinal expected $expected, observed $observed")
        if observed == "PROVED"
            proved += 1
        else
            disproved += 1
        end
    end
    proved == expected_counts["PROVED"] ||
        error("pointed quadratic proved denominator changed")
    disproved == expected_counts["DISPROVED"] ||
        error("pointed quadratic negative denominator changed")
    println(
        "pointed_quadratic_verifier_driver: PASS proved=", proved,
        " disproved=", disproved)
end

main()
