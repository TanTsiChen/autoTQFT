#= One rank-one original-field split, not a center/category constructor.

The original complete parent, half-braiding and spectral arguments are separate
premises. No absolute-field conversion or large tensor-crossing matrix is made.
Rows are input coordinates: inclusion is a row, projection is a column,
inclusion*projection=1 and projection*inclusion is the square's projector.
=#
using JSON, Nemo, Hecke

function solve_original(A,b,emit)
    K = base_ring(A)
    if K === QQ
        @assert !iszero(det(A)) "selected normalization minor is singular"
        return solve(A,b; side=:right)
    end
    middle = base_field(K)
    ground = base_field(middle)
    @assert degree(K) == degree(middle) == 2 && ground isa AbsSimpleNumField
    basis = [one(K),K(gen(middle)),gen(K),K(gen(middle))*gen(K)]
    coordinates(value) = [coeff(coeff(value,j),i) for j in 0:1 for i in 0:1]
    rebuild(values) = sum(K(values[i])*basis[i] for i in 1:4)
    size = nrows(A)
    @assert ncols(A) == size && nrows(b) == size && ncols(b) == 1
    restricted = zero_matrix(ground,4size,4size)
    rhs = zero_matrix(ground,4size,1)
    for i in 1:size
        values = coordinates(b[i,1])
        @assert rebuild(values) == b[i,1]
        for h in 1:4
            rhs[4(i-1)+h,1] = values[h]
        end
        for j in 1:size,k in 1:4
            product = A[i,j]*basis[k]
            values = coordinates(product)
            @assert rebuild(values) == product
            for h in 1:4
                restricted[4(i-1)+h,4(j-1)+k] = values[h]
            end
        end
        (i == 1 || i%4 == 0 || i == size) && emit("restriction_rows"; completed=i,total=size)
    end
    # Same complete restriction/Dixon algorithm as the qualified original
    # rho-point solve, without its campaign or historical input wrappers.
    denominator_all = foldl(lcm,(denominator(v) for v in Iterators.flatten((restricted,rhs)));init=ZZ(1))
    Ai,bi = denominator_all*restricted,denominator_all*rhs
    @assert all(isone(denominator(v)) for v in Ai) && all(isone(denominator(v)) for v in bi)
    emit("restricted_solve_enter"; dimension=4size,base_degree=degree(ground))
    answer = Hecke._solve_dixon(Ai,bi)
    emit("restricted_solve_return"; dimension=4size)
    @assert restricted*answer == rhs
    result = matrix(K,size,1,[rebuild([answer[4(i-1)+h,1] for h in 1:4]) for i in 1:size])
    @assert A*result == b
    result
end

function rank_one_split(M, eigenvalue, emit)
    K = base_ring(M)
    size = nrows(M)
    @assert ncols(M) == size
    shifted = M-eigenvalue*identity_matrix(K, size)
    # The selected first(size-1) minor is qualified as nonzero at the retained
    # place. Set the final coordinate to one, solve the nonsingular minor,
    # then check ALL original equations, including the omitted equation.
    minor = shifted[1:size-1,1:size-1]
    emit("right_solve_enter"; size=size-1)
    right = solve_original(minor,-shifted[1:size-1,size:size],emit)
    column = vcat(right,matrix(K,1,1,[one(K)]))
    @assert shifted*column == zero_matrix(K,size,1)
    emit("right_solve_return"; original_equations=size)
    emit("left_solve_enter"; size=size-1)
    left_part = solve_original(transpose(minor),-transpose(shifted[size:size,1:size-1]),emit)
    left = vcat(left_part,matrix(K,1,1,[one(K)]))
    @assert transpose(left)*shifted == zero_matrix(K,1,size)
    emit("left_solve_return"; original_equations=size)
    pairing = (transpose(left)*column)[1,1]
    @assert !iszero(pairing) "selected eigenvalue is not a simple semisimple root"
    row = inv(pairing)*transpose(left)
    @assert shifted*column == zero_matrix(K, size, 1)
    @assert row*shifted == zero_matrix(K, 1, size)
    @assert row*column == identity_matrix(K, 1)
    emit("eigenvectors_checked"; equations=2size+1)
    row, column
end

function decode(K, row)
    if K === QQ
        p,q = split(String(row), '/')
        return QQ(parse(BigInt,p), parse(BigInt,q))
    end
    P = parent(defining_polynomial(K))
    K(P([decode(base_ring(P), c) for c in row]))
end

function encode(value)
    parent(value) === QQ && return string(numerator(value), '/', denominator(value))
    degree_here = degree(defining_polynomial(parent(value)))
    last = findlast(i -> !iszero(coeff(value,i)), 0:degree_here-1)
    # A canonical zero still occupies one coefficient at each field level.
    [encode(coeff(value,i)) for i in 0:(last === nothing ? 0 : last-1)]
end

function controls()
    emit = (phase; data...) -> nothing
    M = matrix(QQ, [3 1; 0 2])
    row, column = rank_one_split(M, QQ(2), emit)
    projector = column*row
    @assert projector == matrix(QQ, [0 -1;0 1])
    @assert projector^2 == projector && row*column == identity_matrix(QQ,1)
    for (A, eigenvalue) in ((identity_matrix(QQ,2),QQ(1)),
                           (matrix(QQ,[2 1;0 2]),QQ(2)),
                           (matrix(QQ,[3 1;-1 1]),QQ(2)), (M,QQ(4)))
        rejected = false
        try
            rank_one_split(A, eigenvalue, emit)
        catch err
            err isa AssertionError || rethrow()
            rejected = true
        end
        @assert rejected
    end
    P,t = polynomial_ring(QQ,"t")
    K,a = number_field(t^2-2,"a"; cached=false)
    P,u = polynomial_ring(K,"u")
    L,b = number_field(u^2-a,"b"; cached=false)
    for value in (L(0),L(3//7),b+L(a)/3,L(a))
        @assert decode(L,encode(value)) == value
    end
    P,v = polynomial_ring(L,"v")
    T,c = number_field(v^2+1,"c"; cached=false)
    x,y = T(a)+T(b)+c,one(T)+T(a)*T(b)+c
    basis = matrix(T,[1 x;y 1+x*y])
    changed = basis*matrix(T,[2 0;0 3])*inv(basis)
    row,column = rank_one_split(changed,T(2),emit)
    @assert column*row == basis*matrix(T,[1 0;0 0])*inv(basis)
    @assert row*column == identity_matrix(T,1)
    println("CONTROLS PASS: split, absent/repeated/defective roots, full restriction, tower coordinate roundtrip")
end

function main()
    ARGS == ["--controls"] && return controls()
    length(ARGS) == 4 || error("supply ORIGINAL_PARENT ORIGINAL_SOLUTION GROUP OUTPUT")
    parent_path, solution_path, group_text, output = ARGS
    ispath(output) && error("output already exists; preserve retained results")
    group = parse(Int,group_text)
    @assert 1 <= group <= 8
    started = time_ns()
    function emit(phase; data...)
        println(JSON.json((; phase, elapsed_seconds=(time_ns()-started)/1e9, data...)))
        flush(stdout)
    end
    home = JSON.parsefile(joinpath(parent_path,"9746ca0cee632f45f9bb41c13d72c80a53aa3e2aa21b93a01a96f0dda0dd0b64.bin"))
    source = JSON.parsefile(joinpath(parent_path,"00f832ac9c3c73b2f3a624b9cd26d23af0def509fcd9d86aff7ac0e998754294.bin"))["body"]
    solution = JSON.parsefile(solution_path)
    @assert source["order"] == source["multiplicity"] == 17 && source["pairing_parameter"] == 1
    @assert home["fields"] == solution["coefficient_fields"]
    K = QQ
    for (index, field) in enumerate(home["fields"])
        P,t = polynomial_ring(K,"t")
        # Original field/embedding qualification is retained, not re-proved here.
        K,_ = number_field(P([decode(K,v) for v in field["polynomial"]]),"a$index";
                           check=false, cached=false)
        emit("field_loaded"; completed=index,total=length(home["fields"]))
    end
    original(raw) = decode(K,only([v for (r,v) in home["values"] if r == raw]))
    z = original(source["a"][2])^15
    c = original(source["c"])
    @assert z^17 == 1 && z != 1 && c^3 == 1 && c != 1
    zp = [z^i for i in 0:16]
    x = [decode(K,v) for v in solution["x"]]
    @assert length(x) == 17 && all(!iszero,x)
    M = matrix(K,[x[j+1]*zp[mod(8+9i*i-(i+1)*j,17)+1] for i in 0:16,j in 0:16])
    eigenvalue = c*zp[mod(8group*group,17)+1]
    emit("matrix_assembled"; size=17,group)
    row,column = rank_one_split(M,eigenvalue,emit)
    inclusion = [encode(row[1,i]) for i in 1:17]
    projection = [encode(column[i,1]) for i in 1:17]
    @assert all(decode(K,inclusion[i]) == row[1,i] && decode(K,projection[i]) == column[i,1] for i in 1:17)
    result = Dict("status"=>"exact_paired_binary_split", "group_support"=>[group,17-group],
                  "coefficient_fields"=>home["fields"],"eigenvalue"=>encode(eigenvalue),
                  "rho_inclusion_row"=>inclusion,"rho_projection_column"=>projection,
                  "row_convention"=>"input-row/output-column; inclusion*projection=1",
                  "group_maps"=>"identity on each of the two one-dimensional group channels",
                  "scope"=>"One algebraic binary splitting under the retained central-square spectral proof. Not an orthonormal metric, complete half-braiding coordinates, center F/R, category or novelty proof.")
    encoded = JSON.json(result)
    open(output,"w") do io
        write(io,encoded)
    end
    emit("retained"; bytes=ncodeunits(encoded),elapsed_total_seconds=(time_ns()-started)/1e9,
         peak_rss_bytes=Sys.maxrss())
end

main()
