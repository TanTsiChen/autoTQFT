"""Focused controls for the independent Julia/Nemo FP replay."""

include(joinpath(@__DIR__, "anyonwiki_fp_dimensions_independent.jl"))

function must_fail(action)
    try
        action()
    catch error
        error isa IndependentFPRejected || rethrow()
        return
    end
    error("malformed independent FP input was accepted")
end

phi = (QQBar(1) + root(QQBar(5), 2)) / 2
@assert parse_tex("\\phi") == phi
@assert parse_tex("2 + \\phi") == 2 + phi
@assert parse_tex("\\frac{\\sin(3\\pi/7)}{\\sin(\\pi/7)}") ==
    sinpi(QQBar(3) / 7) / sinpi(QQBar(1) / 7)
@assert parse_tex(
    "\\text{Root}\\left[x^3-x^2-2 x+1,3\\right]") ==
    maximum([value for value in roots(
        Verify.QQBAR, root_polynomial("x^3-x^2-2x+1")) if isreal(value)])
@assert parse_tex(
    "\\frac{\\sum\\limits_{k = 1}^7 " *
    "\\sin( (2k - 1)\\pi/17 )^2}{\\sin(\\pi/17)^2}") ==
    sum(sinpi(QQBar(2 * k - 1) / 17)^2 for k in 1:7) /
    sinpi(QQBar(1) / 17)^2

@assert nearest_decimal(phi, "1.61803") == 5
@assert real_root_identity(phi) == Dict(
    "minimal_polynomial_coefficients" => [1, -1, -1],
    "root_index" => 2,
    "root_order" => "ascending_real_roots_exact@v1",
)
must_fail(() -> nearest_decimal(QQBar(3) / 2, "1."))
must_fail(() -> nearest_decimal(phi, "1.70000"))
must_fail(() -> parse_tex("\\cos(\\pi/7)"))
must_fail(() -> parse_tex("\\text{Root}[x^2+1,1]"))
must_fail(() -> parse_tex("\\sqrt{-1}"))

labels, unit, tensor = parse_multtab(
    "1,1,1,1\n1,2,2,1\n2,1,2,1\n2,2,1,1\n2,2,2,1\n",
    "FR_2_1_0_2")
page = """
# Fusion Rules

\\begin{array}{|ll|}
\\hline
\\mathbf{1} & \\mathbf{2}\\\\
\\mathbf{2} & \\mathbf{1}+\\mathbf{2}\\\\
\\hline
\\end{array}

# Frobenius-Perron Dimensions
"""
@assert parse_page_fusion(page, "FR_2_1_0_2") == tensor
@assert Verify.verify_based_ring(labels, unit, tensor)[1] == :PROVED
dimensions = Verify.perron_dims(labels, unit, tensor)
@assert dimensions == Dict("1" => QQBar(1), "2" => phi)
@assert real_root_identity(sum(dimensions[a]^2 for a in labels)) == Dict(
    "minimal_polynomial_coefficients" => [1, -5, 5], "root_index" => 2,
    "root_order" => "ascending_real_roots_exact@v1")
unit_labels, unit_name, unit_tensor = parse_multtab("1,1,1,1", "FR_1_1_0_1")
@assert Verify.verify_based_ring(unit_labels, unit_name, unit_tensor)[1] == :PROVED
@assert Verify.perron_dims(unit_labels, unit_name, unit_tensor) == Dict("1" => QQBar(1))
@assert real_root_identity(QQBar(1)) == Dict(
    "minimal_polynomial_coefficients" => [1, -1], "root_index" => 1,
    "root_order" => "ascending_real_roots_exact@v1")
must_fail(() -> parse_multtab("1,1,1,1\n1,1,1,1", "FR_1_1_0_1"))
bad = copy(tensor)
bad[("1", "2", "2")] = 2
@assert Verify.verify_based_ring(labels, unit, bad)[1] == :DISPROVED

mktempdir() do directory
    ring = "FR_2_1_0_2"
    mkpath(joinpath(directory, "pages", "FRPages"))
    mkpath(joinpath(directory, "pages", "Lists"))
    write(joinpath(directory, "pages", "FRPages", ring * ".md"), page)
    write(joinpath(directory, "pages", "Lists", "losmffr.md"),
        "{% link pages/FRPages/" * ring * ".md %}")
    saved_args = copy(ARGS)
    try
        for invalid in ([ring, ring], ["FR_2_1_0_999"], ["../outside"])
            empty!(ARGS)
            append!(ARGS, [directory; invalid])
            must_fail(main) # Before trying to read any absent CSV input.
        end
    finally
        empty!(ARGS)
        append!(ARGS, saved_args)
    end
end

println(
    "anyonwiki_fp_dimensions_independent_test=PASS " *
    "separate_parser_qqbar strict_half_ulp based_ring explicit_selection")
