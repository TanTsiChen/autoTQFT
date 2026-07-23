# MSolveEngine: msolve (F4 + FGLM rational parametrization) as an UNTRUSTED alternative
# 0-dim solver behind the SAME certify gates (the tooling-backend ladder; ADR 0008 layered
# assurance).  The binary is env-located (MSOLVE_BIN, default `msolve` on PATH), never
# vendored.  This module is PURE subprocess + parse: it returns the rational
# parametrization (w(t), w'(t), per-variable -v_i(t)/(den_i*w'(t)), linear form) and
# CLAIMS; exact QQBar reconstruction and all trust decisions live in the caller
# (Solve.jl).  Verdict discipline at this layer: an untrusted engine's "inconsistent"
# is a CLAIM (:empty_claimed), never a theorem; any surprise in the output shape is
# :parse_fail, never a guess.
module MSolveEngine

import JSON

msolve_bin() = get(ENV, "MSOLVE_BIN", "msolve")
available() = Sys.which(msolve_bin()) !== nothing

"provenance stamp for results/telemetry (advisory, never trust-chain)"
function version()
    try
        out = read(`$(msolve_bin()) -h`, String)
        m = match(r"version\s+([0-9.]+)", out)
        m === nothing ? "unknown" : m.captures[1]
    catch
        "unknown"
    end
end

"""Run `msolve -P 2` on a char-0 polynomial system (polys as strings in `varnames`).
Returns a NamedTuple (kind, ...) with kind one of:
  :param         -- 0-dim: (deg, vars, linform, w, wp, params) where w/wp/params carry
                    ASCENDING integer/rational coefficient vectors; params[i] = (coeffs, den)
  :empty_claimed -- msolve printed [-1] (an UNTRUSTED inconsistency claim)
  :posdim        -- msolve reports dimension > 0
  :parse_fail    -- unexpected output shape (raw text attached, truncated)
  :unavailable   -- binary missing"""
function solve_zero_dim(varnames::Vector{String}, polys::Vector{String}; timeout_s = 0)
    available() || return (kind = :unavailable,)
    dir = mktempdir()
    inp = joinpath(dir, "sys.ms"); outp = joinpath(dir, "out.txt")
    open(inp, "w") do fh
        write(fh, join(varnames, ","), "\n0\n", join(polys, ",\n"), "\n")
    end
    errp = joinpath(dir, "err.txt")
    cmd = `$(msolve_bin()) -f $inp -P 2 -o $outp`
    proc = run(pipeline(cmd; stdout = devnull, stderr = errp); wait = false)
    if timeout_s > 0
        t0 = time()
        while process_running(proc)
            time() - t0 > timeout_s && (kill(proc); return (kind = :parse_fail, raw = "TIMEOUT after $(timeout_s)s"))
            sleep(0.2)
        end
    else
        wait(proc)
    end
    if !success(proc)                                      # keep the engine's own words
        err = try first(strip(read(errp, String)), 400) catch; "" end
        return (kind = :parse_fail, raw = "msolve exit != 0: " * err)
    end
    txt = strip(read(outp, String))
    endswith(txt, ":") && (txt = txt[1:end-1])
    arr = try
        # JSON.jl >= 1.x auto-promotes big integer literals to BigInt (verified): the
        # ENORMOUS parametrization coefficients stay exact with the plain parse.
        JSON.parse(replace(txt, "'" => "\""))
    catch
        return (kind = :parse_fail, raw = first(txt, 400))
    end
    arr isa Vector || return (kind = :parse_fail, raw = first(txt, 400))
    arr == [-1] && return (kind = :empty_claimed,)
    (length(arr) >= 1 && arr[1] isa Integer && arr[1] > 0) && return (kind = :posdim, dim = arr[1])
    try
        arr[1] == 0 || return (kind = :parse_fail, raw = first(txt, 400))
        b = arr[2]
        nvars, deg, vars, linform, pblock = b[2], b[3], String.(b[4]), b[5], b[6]
        pblock[1] == 1 || return (kind = :parse_fail, raw = "multi-chart parametrization")
        inner = pblock[2]
        w, wp, params = inner[1], inner[2], inner[3]
        return (kind = :param, nvars = Int(nvars), deg = Int(deg), vars = vars,
                linform = linform, w = w[2], wp = wp[2],
                params = [(p[1][2], p[2]) for p in params])
    catch
        return (kind = :parse_fail, raw = first(txt, 400))
    end
end

end # module
