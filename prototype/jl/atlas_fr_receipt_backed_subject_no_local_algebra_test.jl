#!/usr/bin/env julia

"""Run the receipt-backed C7 kernel with local category algebra made fatal.

This focused adversarial harness includes the production driver, replaces the
two scalar certification entrypoints with fail-closed sentinels, and then runs
the unchanged production `main`.  A successful result therefore proves that
the receipt-backed C7 execution did not silently rerun pentagon or hexagon.
"""

include(joinpath(@__DIR__, "atlas_fr_receipt_backed_subject_driver.jl"))

for function_name in (
        :_certify_scalar_fusion_loaded,
        :_certify_scalar_braided_loaded)
    function_object = getfield(Verify, function_name)
    for method in collect(methods(function_object))
        Base.delete_method(method)
    end
end

@eval Verify begin
    function _certify_scalar_fusion_loaded(_loaded)
        error(
            "receipt-backed C7 crossed its boundary into local fusion " *
            "certification")
    end

    function _certify_scalar_braided_loaded(_loaded)
        error(
            "receipt-backed C7 crossed its boundary into local braided " *
            "certification")
    end
end

main()
