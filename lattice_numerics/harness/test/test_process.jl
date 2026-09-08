# Only same-environment harness fixtures use this command. Real numerical
# workers and tests of unavailable environments keep their explicit settings.
function test_julia_cmd()
  active = Base.active_project()
  project = active === nothing ? String[] : ["--project=$(dirname(abspath(active)))"]
  command = Cmd(vcat(String.(Base.julia_cmd().exec), project))
  # Freeze the effective depot before a fixture changes its working directory.
  depot = join(abspath.(DEPOT_PATH), Sys.iswindows() ? ';' : ':')
  command = addenv(command, "JULIA_DEPOT_PATH" => depot)
  # CLI flags select this child; the local environment also covers descendants
  # that start Julia again. An explicit descendant --project still takes priority.
  return active === nothing ? command :
    addenv(command, "JULIA_PROJECT" => dirname(abspath(active)))
end
