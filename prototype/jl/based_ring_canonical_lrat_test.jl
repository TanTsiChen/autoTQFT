#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "BasedRingCanonicalLRAT.jl"))
using .BasedRingCanonicalLRAT

function expect_rejected(clauses, variables, proof)
    path, handle = mktemp()
    try
        write(handle, proof)
        close(handle)
        try
            check_lrat_rup(clauses, variables, path)
        catch error
            error isa Exception || rethrow()
            return
        end
        error("malformed LRAT proof was accepted")
    finally
        isopen(handle) && close(handle)
        isfile(path) && rm(path)
    end
end

clauses = [[1], [-1]]
path, handle = mktemp()
try
    write(handle, "3 0 1 2 0\n")
    close(handle)
    replay = check_lrat_rup(clauses, 1, path)
    replay["sha256"] ==
        "2e9bf73f333fd3624376d1eb676ce8d6240ba39924936c22bc1a522bfb01b8cc" ||
        error("logical LRAT digest changed")
    replay["line_count"] == 1 || error("LRAT line count changed")
    replay["final_clause_id"] == 3 || error("LRAT final ID changed")
finally
    isopen(handle) && close(handle)
    isfile(path) && rm(path)
end

for malformed in (
        "",
        "3 0 1 2 0",
        "3 0 1 2 0\r\n",
        "3 0 -1 0\n",
        "2 0 1 2 0\n",
        "3 1 -1 0 1 2 0\n",
        "3 1 1 0 1 2 0\n",
        "3 0 1 0\n",
        "3 0 1 1 2 0\n",
        "3 0 1 2 0\n3 d 1 0\n",
        "2 d 1 1 0\n3 0 2 0\n",
        "2 d 1 0\n3 0 1 2 0\n",
        "2 d 9 0\n3 0 1 2 0\n")
    expect_rejected(clauses, 1, malformed)
end
expect_rejected([[1, -1], [1], [-1]], 1, "4 0 1 2 3 0\n")

# Input IDs stay exact even when a DIMACS clause repeats a literal.  The
# propagation semantics collapses the duplicate without rewriting the proof.
path, handle = mktemp()
try
    write(handle, "3 0 1 2 0\n")
    close(handle)
    check_lrat_rup([[1, 1], [-1]], 1, path)
finally
    isopen(handle) && close(handle)
    isfile(path) && rm(path)
end

println("based-ring LRAT independent Julia tests: PASS")
