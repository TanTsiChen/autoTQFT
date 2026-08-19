using Test

include(joinpath(@__DIR__, "..", "src", "LatticeNumericsHarness.jl"))
import .LatticeNumericsHarness

@testset "LatticeNumericsHarness" begin
  include("unit/diagnostics.jl")
  include("unit/science_modules.jl")
  include("unit/science_gap_completion.jl")
  include("unit/campaign_orchestration.jl")
  include("unit/report_pipeline.jl")
  include("performance/report_pipeline_performance.jl")
  include("integration/cli_smoke.jl")
  include("integration/workflow_binding.jl")
  include("integration/report_validation.jl")
  include("integration/export_validation.jl")
  include("regression/scientific_fixtures.jl")
  include("regression/end_to_end_fci.jl")
end
