module CLIUserErrors

export CLIUsageError, CLIUserError, debug_enabled, format_user_error, print_user_error

struct CLIUsageError <: Exception
  reason::String
  example::String
end

"""A reviewed user-facing reason and recovery step, without underlying diagnostics."""
struct CLIUserError <: Exception
  reason::String
  next_step::String
end

Base.showerror(io::IO, exception::CLIUserError) = print(io, exception.reason)

plain_error_reason(exception::CLIUserError) = exception.reason
plain_error_next_step(exception::CLIUserError, fallback) = exception.next_step

function Base.showerror(io::IO, exception::CLIUsageError)
  print(io, exception.reason)
  isempty(exception.example) || print(io, "\nExample:\n  ", exception.example)
end

debug_enabled() = get(ENV, "LATTICE_NUMERICS_DEBUG", "") == "1"

function plain_error_reason(exception)
  exception isa CLIUsageError && return exception.reason
  original = sprint(showerror, exception)
  if startswith(original, "The model description") ||
     startswith(original, "The external model description") ||
     startswith(original, "The same model file was included twice") ||
     startswith(original, "Missing section:")
    return original
  end
  technical = lowercase(original)
  if occursin("does not exist", technical) || occursin("no such file", technical)
    return "A required input file could not be found."
  elseif occursin("json", technical) &&
         (occursin("parse", technical) || occursin("invalid", technical))
    return "An input file is not valid JSON."
  elseif occursin("same run", technical) ||
         occursin("same calculation", technical) ||
         occursin("different artifacts", technical)
    return "The selected result files do not belong to the same calculation."
  elseif occursin("sha-256", technical) || occursin("hash", technical)
    return "A saved file has changed or does not match the selected input."
  elseif occursin("schema", technical) || occursin("file format", technical)
    return "An input or saved result does not use the expected file format."
  elseif occursin("permission", technical) || occursin("access denied", technical)
    return "The command does not have permission to use one of the selected files."
  elseif occursin("outside", technical) ||
         occursin("path", technical) ||
         occursin("directory", technical)
    return "One of the selected file locations is not allowed for this command."
  end
  return "The command could not use the supplied input."
end

function plain_error_next_step(exception, fallback)
  exception isa CLIUsageError &&
    return "Provide the required arguments as shown in the example below."
  original = sprint(showerror, exception)
  technical = lowercase(original)
  startswith(original, "The same model file was included twice") &&
    return "Remove the duplicate model-file reference and try again."
  startswith(original, "Missing section:") &&
    return "Add the missing model section and try again."
  startswith(original, "The model description") &&
    return "Make the listed corrections to model.md and try again."
  startswith(original, "The external model description") &&
    return "Choose an existing model.md file and try again."
  (occursin("does not exist", technical) || occursin("no such file", technical)) &&
    return "Check the input-file path and try again."
  occursin("json", technical) &&
    (occursin("parse", technical) || occursin("invalid", technical)) &&
    return "Correct the JSON input and try again."
  (occursin("same run", technical) || occursin("same calculation", technical) ||
   occursin("different artifacts", technical)) &&
    return "Use result files from one calculation and try again."
  (occursin("sha-256", technical) || occursin("hash", technical)) &&
    return "Recreate the changed result file or select its matching input."
  (occursin("schema", technical) || occursin("file format", technical)) &&
    return "Use a result file created by the current project version."
  (occursin("permission", technical) || occursin("access denied", technical)) &&
    return "Check the file permissions and try again."
  (occursin("outside", technical) || occursin("path", technical) ||
   occursin("directory", technical)) &&
    return "Move the input into an allowed project location and try again."
  return fallback
end

function format_user_error(
  exception;
  action = "complete the command",
  next_step = "Check the input files and try again.",
  debug = debug_enabled(),
)
  lines = String[
    "Could not $(action).",
    "Reason: $(plain_error_reason(exception))",
    "Next step: $(plain_error_next_step(exception, next_step))",
  ]
  if exception isa CLIUsageError && !isempty(exception.example)
    push!(lines, "", "Example:", "  $(exception.example)")
  end
  debug && push!(lines, "Technical details: $(sprint(showerror, exception))")
  return join(lines, '\n')
end

function print_user_error(
  io,
  exception;
  action = "complete the command",
  next_step = "Check the input files and try again.",
  debug = debug_enabled(),
)
  println(io, format_user_error(
    exception;
    action = action,
    next_step = next_step,
    debug = debug,
  ))
  return nothing
end

end # module
