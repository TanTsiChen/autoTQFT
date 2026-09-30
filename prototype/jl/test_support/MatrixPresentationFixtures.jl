"""Untrusted exact matrix presentations shared by scientific qualification tests.

This module only constructs test inputs: complete gauge-transformed F/R tables,
exact literals and relabelled documents. It calls no category or C7 checker.
Those consumers, the independent dual-basis witness and all adverse controls
remain separate. Sharing an input generator is not independent assurance.
"""
module MatrixPresentationFixtures

using Nemo
import JSON
include(joinpath(@__DIR__, "..", "src", "Exact.jl"))
using .Exact: serialize_qqbar

export gauge_tables, exact_matrix_document, relabel_document, write_document, serialize_qqbar,
       scalar_blocks, scalar_grams

const Q = Nemo.QQBarField()

"""Present scalar fixture coordinates as one-dimensional multiplicity blocks."""
scalar_blocks(table, arity) = Dict(key => Dict(ntuple(_ -> 1, arity) => value) for (key, value) in table)
scalar_grams(table) = Dict(key => matrix(Q, 1, 1, [value]) for (key, value) in table)

function write_document(path, document)
    open(path, "w") do io
        JSON.print(io, document)
    end
    path
end

"""Preserve the template envelope and emit every supplied F/R coordinate exactly."""
function exact_matrix_document(template, fblocks, rblocks)
    document = deepcopy(template)
    document["schema"] = "spec@v3"
    document["indexing"] = "multiplicity@v2"
    encoded = Dict{QQBarFieldElem,Any}()
    for (name, blocks) in (("F", fblocks), ("R", rblocks))
        document[name] = Dict(
            join(vcat(collect(base), string.(collect(indices))), "|") =>
                get!(encoded, value) do
                    serialize_qqbar(value)
                end
            for (base, block) in blocks for (indices, value) in block)
    end
    document
end

"""Relabel all object coordinates, including the unit, without changing Hom indices."""
function relabel_document(document, target_to_source)
    source = deepcopy(document)
    labels = String.(source["labels"])
    Set(keys(target_to_source)) == Set(labels) ||
        error("relabel_document has the wrong domain")
    length(Set(values(target_to_source))) == length(labels) ||
        error("relabel_document is not injective")
    source["labels"] = [target_to_source[label] for label in labels]
    source["unit"] = target_to_source[String(source["unit"])]
    source["N"] = Any[
        Any[
            target_to_source[String(row[1])],
            target_to_source[String(row[2])],
            target_to_source[String(row[3])],
            row[4]]
        for row in source["N"]]
    function relabel_key(key, object_arity)
        parts = split(String(key), "|")
        length(parts) >= object_arity ||
            error("coordinate key is shorter than its object-label arity")
        join(
            vcat(
                [target_to_source[parts[index]]
                 for index in 1:object_arity],
                parts[(object_arity + 1):end]),
            "|")
    end
    source["F"] = Dict(
        relabel_key(key, 6) => value
        for (key, value) in source["F"])
    source["R"] = Dict(
        relabel_key(key, 3) => value
        for (key, value) in source["R"])
    source
end


"""Construct the complete target-basis gauge transform, with an optional source pullback."""
function gauge_tables(
        labels, unit, Nd, FM, RM, gauge;
        sigma = Dict(label => label for label in labels))
    Nv(a, b, c) = get(Nd, (a, b, c), 0)
    nonunit = [label for label in labels if label != unit]
    gauged_FM = Dict{
        NTuple{6,String},
        Dict{NTuple{4,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in nonunit, d in labels
        left = [
            (e, al, be)
            for e in labels
            for al in 1:Nv(a, b, e)
            for be in 1:Nv(e, c, d)]
        right = [
            (f, ga, de)
            for f in labels
            for ga in 1:Nv(b, c, f)
            for de in 1:Nv(a, f, d)]
        isempty(left) && continue
        Fblock = matrix(
            Q,
            [FM[(
                 sigma[a], sigma[b], sigma[c],
                 sigma[d], sigma[row[1]], sigma[col[1]])][
                 (row[2], row[3], col[2], col[3])]
             for row in left, col in right])
        Uleft = zero_matrix(Q, length(left), length(left))
        for row in eachindex(left), col in eachindex(left)
            er, alr, ber = left[row]
            ec, alc, bec = left[col]
            er == ec || continue
            Uleft[row, col] =
                gauge[(a, b, er)][alr, alc] *
                gauge[(er, c, d)][ber, bec]
        end
        Uright =
            zero_matrix(Q, length(right), length(right))
        for row in eachindex(right), col in eachindex(right)
            fr, gar, der = right[row]
            fc, gac, dec = right[col]
            fr == fc || continue
            Uright[row, col] =
                gauge[(b, c, fr)][gar, gac] *
                gauge[(a, fr, d)][der, dec]
        end
        transformed = Uleft * Fblock * inv(Uright)
        for (row, (e, al, be)) in enumerate(left),
            (col, (f, ga, de)) in enumerate(right)
            block = get!(
                gauged_FM, (a, b, c, d, e, f),
                Dict{NTuple{4,Int},QQBarFieldElem}())
            block[(al, be, ga, de)] =
                transformed[row, col]
        end
    end

    gauged_RM = Dict{
        NTuple{3,String},
        Dict{NTuple{2,Int},QQBarFieldElem}}()
    for a in nonunit, b in nonunit, c in labels
        n = Nv(a, b, c)
        n == 0 && continue
        raw = RM[(sigma[a], sigma[b], sigma[c])]
        block = matrix(
            Q,
            [raw[(row, col)]
             for row in 1:n, col in 1:n])
        transformed =
            gauge[(a, b, c)] *
            block *
            inv(gauge[(b, a, c)])
        gauged_RM[(a, b, c)] = Dict(
            (row, col) => transformed[row, col]
            for row in 1:n for col in 1:n)
    end
    gauged_FM, gauged_RM
end


end
