using Test

include(joinpath(@__DIR__, "..", "src", "LatticeNumericsHarness.jl"))
import .LatticeNumericsHarness

@testset "LatticeNumericsHarness" begin
  include("unit/diagnostics.jl")
  include("unit/science_modules.jl")
  include("unit/low_energy_manifold_candidates.jl")
  include("unit/science_gap_completion.jl")
  include("unit/modular_series.jl")
  include("unit/numerical_summary.jl")
  include("unit/numerical_summary_renderer.jl")
  include("unit/numerical_summary_validation.jl")
  include("unit/workspace_lifecycle.jl")
  include("unit/campaign_orchestration.jl")
  include("unit/capability_planning.jl")
  include("unit/method_planning.jl")
  include("unit/runtime_environment.jl")
  include("unit/report_pipeline.jl")
  include("performance/report_pipeline_performance.jl")
  include("performance/numerical_summary_performance.jl")
  include("integration/cli_smoke.jl")
  include("integration/numerical_summary_cli.jl")
  include("integration/workspace_lifecycle_cli.jl")
  include("integration/model_acceptance_cli.jl")
  include("integration/candidate_artifact_cli.jl")
  include("integration/candidate_summary_cli.jl")
  include("integration/workflow_binding.jl")
  include("integration/report_validation.jl")
  include("integration/export_validation.jl")
  include("regression/scientific_fixtures.jl")
  include("regression/end_to_end_fci.jl")
end
