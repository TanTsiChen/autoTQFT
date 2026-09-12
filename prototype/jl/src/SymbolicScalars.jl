module SymbolicScalars

using Nemo

export Domain, scalar, encode, describe, conjugate, realpart, imagpart,
       restrict!, specialize, polynomial, constant, Nonresult, observe, charge!, measure!, contains_symbol

struct Nonresult <: Exception
    status::String
    reason::String
    counts::Dict{String,Int}
end
Nonresult(status,reason) = Nonresult(status,reason,Dict{String,Int}())
Base.showerror(io::IO, e::Nonresult) = print(io, e.reason)

contains_symbol(node) = node isa AbstractDict ? (haskey(node,"symbol") || any(contains_symbol,values(node))) :
                        node isa AbstractVector ? any(contains_symbol,node) : false

function observe(observer, phase; values...)
    observer === nothing && return
    try
        observer(Dict("phase" => phase, (string(k) => v for (k,v) in values)...))
    catch
        # Observation is not part of the mathematical computation.
    end
end

mutable struct Domain
    field
    zeta
    ring
    fractions
    names::Vector{String}
    variables::Vector
    parameters::Dict{String,String}
    symbols::Dict
    substitutions::Vector
    restrictions::Vector
    limits::Dict{String,Int}
    counts::Dict{String,Int}
    observer
end

function charge!(d::Domain, kind, amount=1)
    d.counts[kind] = get(d.counts, kind, 0) + amount
    d.counts[kind] <= d.limits[kind] ||
        throw(Nonresult("resource_limit", "Declared $kind budget exhausted.",copy(d.counts)))
end

function measure!(d::Domain,x)
    size=length(numerator(x))+length(denominator(x))
    d.counts["peak_scalar_terms"]=max(get(d.counts,"peak_scalar_terms",0),size)
    # Cumulative materialized numerator/denominator terms at scalar, operator
    # and elimination boundaries, not only terms parsed from the input AST.
    charge!(d,"scalar_terms",size)
    digits=1
    for p in (numerator(x),denominator(x)), c in coefficients(p), j in 0:3
        q=coeff(c,j)
        digits=max(digits,ndigits(BigInt(numerator(q))),ndigits(BigInt(denominator(q))))
    end
    d.counts["peak_coefficient_decimal_digits"]=max(get(d.counts,"peak_coefficient_decimal_digits",0),digits)
    return x
end

function Domain(spec::AbstractDict; unknowns=0, limits=Dict(), observer=nothing, counts=Dict{String,Int}())
    Set(keys(spec)) <= Set(["field", "parameters", "specialization", "nonzero"]) ||
        throw(ArgumentError("Unknown scalar-domain field."))
    get(spec, "field", nothing) == "Q(zeta8)" ||
        throw(Nonresult("unsupported", "The exact field is Q(zeta8), zeta8=exp(i*pi/4)."))
    parameters = Dict{String,String}(get(spec, "parameters", Dict()))
    for (name, kind) in parameters
        occursin(r"^[A-Za-z][A-Za-z0-9_]*$", name) && kind in ("real", "complex") ||
            throw(ArgumentError("Parameters need distinct names and real/complex domains."))
    end
    defaults = Dict("scalar_nodes"=>200000, "scalar_terms"=>100000,
                    "products"=>1000000, "terms"=>16384, "branches"=>32,
                    "exponent"=>64, "rows"=>65536, "characters"=>65536)
    Set(keys(limits)) <= Set(keys(defaults)) || throw(ArgumentError("Unknown algebra budget."))
    for (key, value) in limits
        value isa Integer && !(value isa Bool) && value > 0 ||
            throw(ArgumentError("Algebra budgets are positive integers."))
        defaults[key] = value
    end
    K, z = cyclotomic_field(8, "zeta8")
    names = String[]
    for name in sort!(collect(keys(parameters)))
        append!(names, parameters[name] == "real" ? [name] : [name*".re", name*".im"])
    end
    append!(names, ["@q$j" for j in 1:unknowns])
    isempty(names) && push!(names, "@unused")
    R, generators = polynomial_ring(K, ["p$j" for j in eachindex(names)])
    F = fraction_field(R)
    variables = map(F, generators)
    symbols = Dict{String,elem_type(F)}()
    for name in keys(parameters)
        symbols[name] = parameters[name] == "real" ? variables[findfirst(==(name), names)] :
            variables[findfirst(==(name*".re"), names)] + F(z^2)*variables[findfirst(==(name*".im"), names)]
    end
    d = Domain(K, z, R, F, names, variables, parameters, symbols, copy(variables),
               elem_type(F)[], defaults, counts, observer)
    for (name, raw) in get(spec, "specialization", Dict())
        haskey(parameters, name) || throw(ArgumentError("Specialization of undeclared parameter."))
        contains_symbol(raw) && throw(ArgumentError("Specializations must be independent exact constants."))
        value = scalar(d, raw)
        constant(d, value) || throw(ArgumentError("Specializations must be exact constants."))
        if parameters[name] == "real"
            iszero(imagpart(d, value)) || throw(ArgumentError("Nonreal specialization of real parameter."))
            d.substitutions[findfirst(==(name), names)] = value
        else
            d.substitutions[findfirst(==(name*".re"), names)] = realpart(d, value)
            d.substitutions[findfirst(==(name*".im"), names)] = imagpart(d, value)
        end
    end
    for raw in get(spec, "nonzero", [])
        restrict!(d, scalar(d, raw))
    end
    return d
end

function polynomial(d::Domain, p, values=d.variables; conjugated=false)
    out = zero(d.fractions)
    for (c, powers) in zip(coefficients(p), exponent_vectors(p))
        a = conjugated ? sum(coeff(c,j)*d.zeta^(-j) for j in 0:3) : c
        out += d.fractions(a)*prod(values[j]^powers[j] for j in eachindex(powers))
    end
    return out
end

constant(d::Domain, x) = all(is_constant, (numerator(x), denominator(x)))
function specialize(d::Domain, x)
    a, b = polynomial(d, numerator(x), d.substitutions), polynomial(d, denominator(x), d.substitutions)
    iszero(b) && throw(ArgumentError("Specialization lies on an excluded denominator zero."))
    return a/b
end
conjugate(d::Domain, x) = polynomial(d, numerator(x); conjugated=true) /
                          polynomial(d, denominator(x); conjugated=true)
realpart(d::Domain, x) = (x + conjugate(d,x))/2
imagpart(d::Domain, x) = (x - conjugate(d,x))/(2*d.fractions(d.zeta^2))

function restrict!(d::Domain, x)
    iszero(x) && throw(ArgumentError("Zero denominator or inconsistent nonzero condition."))
    # Retain the uncancelled input restriction, even if a later product cancels it.
    if !constant(d,x) && !(x in d.restrictions)
        push!(d.restrictions, x)
    end
    return x
end

function scalar(d::Domain, node)
    charge!(d, "scalar_nodes")
    node isa Bool && throw(ArgumentError("Booleans are not exact coefficients."))
    node isa Integer && return measure!(d,d.fractions(node))
    node isa AbstractDict && length(node) == 1 ||
        throw(ArgumentError("A scalar is an integer or one structured operation."))
    op, value = only(node)
    F = d.fractions
    if op == "rational"
        value isa AbstractVector && length(value) == 2 || throw(ArgumentError("rational uses [numerator,denominator]."))
        all(v -> (v isa Integer && !(v isa Bool)) || (v isa String && occursin(r"^-?[0-9]+$",v)), value) ||
            throw(ArgumentError("Rational coordinates must be decimal integers."))
        a,b = [parse(BigInt,string(v)) for v in value]
        iszero(b) && throw(ArgumentError("Zero rational denominator."))
        return measure!(d,F(QQ(a,b)))
    elseif op == "symbol"
        haskey(d.symbols,value) || throw(ArgumentError("Undeclared scalar symbol."))
        return measure!(d,specialize(d,d.symbols[value]))
    elseif op == "constant"
        value == "i" && return measure!(d,F(d.zeta^2))
        value == "sqrt2" && return measure!(d,F(d.zeta-d.zeta^3))
        throw(Nonresult("unsupported", "Unsupported algebraic constant."))
    elseif op == "algebraic"
        value isa AbstractVector && length(value) == 4 || throw(ArgumentError("Q(zeta8) uses four rational coordinates."))
        c = [scalar(d,v) for v in value]
        all(x -> constant(d,x) && all(is_rational,coefficients(numerator(x))) &&
                 all(is_rational,coefficients(denominator(x))), c) ||
            throw(ArgumentError("Algebraic coordinates must be rational."))
        return measure!(d,sum(c[j+1]*F(d.zeta^j) for j in 0:3))
    elseif op in ("add", "mul")
        value isa AbstractVector || throw(ArgumentError("Scalar operands must be a list."))
        operands = [scalar(d,v) for v in value]
        out = op == "add" ? sum(operands; init=zero(F)) : prod(operands; init=one(F))
    elseif op == "pow"
        value isa AbstractVector && length(value) == 2 && value[2] isa Integer && !(value[2] isa Bool) ||
            throw(ArgumentError("pow uses [expression,integer]."))
        abs(value[2]) <= d.limits["exponent"] || throw(Nonresult("resource_limit","Exponent budget exhausted."))
        base = scalar(d,value[1])
        value[2] < 0 && restrict!(d,base)
        out = base^value[2]
    elseif op == "inv"
        out = inv(restrict!(d,scalar(d,value)))
    elseif op in ("conj", "re", "im")
        x = scalar(d,value)
        out = op == "conj" ? conjugate(d,x) : op == "re" ? realpart(d,x) : imagpart(d,x)
    else
        throw(Nonresult("unsupported", "Unsupported structured scalar operation: $op"))
    end
    return measure!(d,out)
end

rational_ast(x) = Dict("rational" => [string(numerator(x)),string(denominator(x))])
function field_ast(d, c)
    is_rational(c) && return rational_ast(QQ(c))
    return Dict("algebraic" => [rational_ast(coeff(c,j)) for j in 0:3])
end
function variable_ast(d,j)
    name = d.names[j]
    startswith(name,"@") && throw(ArgumentError("Internal coefficient variable escaped a result."))
    endswith(name,".re") && return Dict("re"=>Dict("symbol"=>name[1:end-3]))
    endswith(name,".im") && return Dict("im"=>Dict("symbol"=>name[1:end-3]))
    return Dict("symbol"=>name)
end
function poly_ast(d,p)
    terms = Any[]
    for (c,powers) in zip(coefficients(p),exponent_vectors(p))
        factors = Any[field_ast(d,c)]
        for j in eachindex(powers)
            powers[j] == 0 && continue
            v = variable_ast(d,j)
            push!(factors,powers[j] == 1 ? v : Dict("pow"=>[v,powers[j]]))
        end
        push!(terms,length(factors)==1 ? only(factors) : Dict("mul"=>factors))
    end
    return isempty(terms) ? 0 : length(terms)==1 ? only(terms) : Dict("add"=>terms)
end
function encode(d::Domain,x)
    a,b = poly_ast(d,numerator(x)),poly_ast(d,denominator(x))
    return isone(denominator(x)) ? a : Dict("mul"=>[a,Dict("inv"=>b)])
end
function describe(d::Domain,x)
    formula=string(x)
    for (j,name) in enumerate(d.names)
        formula=replace(formula,Regex("\\bp$j\\b")=>name)
    end
    return Dict("expression"=>encode(d,x),"formula"=>formula)
end

end
