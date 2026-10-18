#= Bounded representation experiment; not a category-product writer.

Re-express the complete A4 control in Q(zeta_84), apply a diagonal vertex
gauge, and compare the current canonical intake with direct power coordinates.
The latter invokes the existing complete native predicates, not a new verifier.
It does not qualify Python intake, retained evidence or downstream consumers.

The separate `retained INPUT CONDUCTOR` mode converts an existing complete
matrix input through a checked embedded cyclotomic field, without modifying
the input or copying it into the output directory. It emits field data and
the existing arithmetic witness for field_intake_consumer.py, which performs
the complete public caller comparison. Conversion alone proves no category.
=#
using Nemo, JSON
include(joinpath(ARGS[1], "prototype/jl/src/Verify.jl"))
const CF = Verify.CoefficientFields
const EX = Verify.Exact
const out = ARGS[2]

function measured(action, name)
    println(stderr, "START ", name); flush(stderr)
    result = @timed action()
    println(stderr, "RETURN ", name, " seconds=", result.time,
        " allocated_bytes=", result.bytes); flush(stderr)
    result
end

function require(ok, message)
    ok || error(message)
end

function retained_input(path, conductor)
    # Reuse a complete original input read-only. The representation conversion
    # is measured separately and never substitutes for the public verification.
    original = Verify.SpecIO.load_spec_document(path)
    loaded = Verify._load_matrix_spec_envelope(path)
    labels, unit, N, F, R = loaded.data
    alphabet = unique(vcat([v for b in values(F) for v in values(b)],
                         [v for b in values(R) for v in values(b)],
                         [Verify.QQBAR(0),Verify.QQBAR(1)]))
    append!(alphabet, conj.(copy(alphabet)))
    unique!(alphabet)
    prepared = measured("retained_field_coordinates") do
        CF.coefficient_home_from_descriptor(alphabet, Dict("cyclotomic"=>conductor))
    end
    home = prepared.value
    K, root = home.field, home.embedding_root
    for v in alphabet
        degree(v)==1 && (home.val2field[v]=K(QQ(EX.serialize_qqbar(v)["rat"]...)))
    end
    coordinate(v) = home.val2field[v]
    for v in alphabet
        require(CF.embedded_value_equals(K,root,coordinate(v),v),
                "retained coefficient image changed")
    end
    transported = measured("retained_field_encode") do
        f = Dict(k=>Dict(i=>coordinate(v) for (i,v) in b) for (k,b) in F)
        r = Dict(k=>Dict(i=>coordinate(v) for (i,v) in b) for (k,b) in R)
        Verify.SpecIO.matrix_spec(labels,unit,N,f;rblocks=r,coefficient_field=(K,root))
    end
    auxiliary = CF.coefficient_home_coordinates(home;encode_scalar=EX.serialize_qqbar)
    field_path = joinpath(out,"production-field-control.json")
    auxiliary_path = joinpath(out,"canonical-coordinates.json")
    write(field_path,JSON.json(transported.value))
    write(auxiliary_path,JSON.json(auxiliary))
    Nv(a,b,c)=get(N,(a,b,c),0)
    largest=maximum(sum(Nv(a,b,e)*Nv(e,c,d) for e in labels)
        for a in labels,b in labels,c in labels,d in labels)
    println(JSON.json(Dict("scope"=>"representation conversion, not category verification",
        "rank"=>length(labels),"maximum_multiplicity"=>maximum(values(N)),
        "field_degree"=>degree(K),"largest_associator_block"=>largest,
        "F"=>length(original["F"]),"R"=>length(original["R"]),
        "unique_values_and_conjugates"=>length(alphabet),
        "pentagon_coordinates"=>Verify._matrix_pentagon_equation_count(labels,Nv),
        "canonical_bytes"=>filesize(path),"field_bytes"=>filesize(field_path),
        "auxiliary_bytes"=>filesize(auxiliary_path),
        "field_setup_seconds"=>prepared.time,"field_encode_seconds"=>transported.time)))
end

function main()
    original_path = joinpath(ARGS[1], "prototype/fixtures/mult_control_a4.spec.json")
    original_doc = Verify.SpecIO.load_spec_document(original_path)
    original = Verify._load_matrix_spec_envelope(original_path)
    labels, unit, N, F, R = original.data
    K, z = cyclotomic_field(84; cached=false)
    root = EX.standard_primitive_root(84)
    require(CF.is_faithful_embedding(K, root), "field embedding is not faithful")
    root_literal = EX.serialize_qqbar(root)
    sqrt3 = z^7 + z^-7
    omega = z^28
    function coordinate(raw)
        haskey(raw,"rat") && return K(QQ(raw["rat"]...))
        p, i = raw["coeffs"], raw["root_index"]
        p == [-3,0,1] && i == 2 && return sqrt3
        p == [-1,0,3] && i == 2 && return inv(sqrt3)
        p == [-1,0,27] && i == 2 && return inv(3sqrt3)
        p == [1,1,1] && return i == 1 ? omega^2 : omega
        p == [1,3,9] && return (i == 1 ? omega^2 : omega)/3
        error("unexpected fixture coefficient")
    end
    # Independent exact binding of this known fixture, not acceptance by name.
    for raw in unique(vcat(collect(values(original_doc["F"])),collect(values(original_doc["R"])) ))
        require(CF.embedded_value_equals(K,root,coordinate(raw),Verify.rebuild_exact(raw)),
            "fixture coordinate image differs")
    end
    positions = Dict(a => i for (i,a) in enumerate(labels))
    vertex(a,b,c,i) = unit in (a,b) ? one(K) :
        z^(12*mod(positions[a]+2positions[b]+3positions[c]+i,7))
    tables = Dict{String,Any}()
    for name in ("F","R")
        entries = Dict{String,typeof(z)}()
        for (key, raw) in original_doc[name]
            parts = split(key,'|')
            if name == "F"
                a,b,c,d,e,f = parts[1:6]
                al,be,ga,de = parse.(Int,parts[7:10])
                factor = vertex(a,b,e,al)*vertex(e,c,d,be) /
                    (vertex(b,c,f,ga)*vertex(a,f,d,de))
            else
                a,b,c = parts[1:3]
                al,be = parse.(Int,parts[4:5])
                factor = vertex(a,b,c,al)/vertex(b,a,c,be)
            end
            entries[key] = coordinate(raw)*factor
        end
        tables[name] = entries
    end
    # One field and complete coordinates, no per-value algebraic minimal polynomial.
    rational(q) = [BigInt(numerator(q)),BigInt(denominator(q))]
    code(v) = [rational(coeff(v,i)) for i in 0:degree(K)-1]
    compact = Dict("generator" => root_literal,
        "conjugate_generator" => code(inv(z)),
        "labels" => labels, "unit" => unit, "N" => original_doc["N"],
        "F" => Dict(k=>code(v) for (k,v) in tables["F"]),
        "R" => Dict(k=>code(v) for (k,v) in tables["R"]))
    compact_bytes = JSON.json(compact)
    measurements = Dict{String,Any}()
    record(name,r) = (measurements[name] = Dict("seconds"=>r.time,"allocated_bytes"=>r.bytes))
    function decode_coordinates(bytes)
        data = Verify.SpecIO.parse_exact_json(bytes)
        selected_root = Verify.rebuild_exact(data["generator"])
        P,x = polynomial_ring(QQ,"t";cached=false)
        p = minpoly(P,selected_root)
        field,g = number_field(p,"g";cached=false)
        require(CF.is_faithful_embedding(field,selected_root), "wrong embedding")
        function value(raw)
            require(length(raw)==degree(field),"coordinate length")
            require(all(q -> q isa Vector && length(q)==2 &&
                all(n -> n isa Integer && !(n isa Bool),q) && q[2]>0 &&
                gcd(q[1],q[2])==1,raw),"non-exact coefficient")
            field(P([QQ(q...) for q in raw]))
        end
        cg = value(data["conjugate_generator"])
        require(CF.embedded_value_equals(field,selected_root,cg,conj(selected_root)),
            "wrong conjugation")
        conjugate(v) = evaluate(P(v),cg)
        function blocks(name,nlabels,nindices)
            result = Dict{NTuple{nlabels,String},Dict{NTuple{nindices,Int},typeof(g)}}()
            for (key,raw) in data[name]
                parts=split(key,'|')
                base=Tuple(String.(parts[1:nlabels]))
                indices=Tuple(parse.(Int,parts[nlabels+1:end]))
                get!(result,base,Dict{NTuple{nindices,Int},typeof(g)}())[indices]=value(raw)
            end
            result
        end
        f,r = blocks("F",6,4),blocks("R",3,2)
        # Reuse the actual N/label owner. This prototype has no scientific
        # authority and does not substitute the fixed fixture for its input.
        shape=Dict(k=>data[k] for k in ("labels","unit","N","F","R"))
        shape["schema"]="spec@v3"; shape["indexing"]="multiplicity@v2"
        _,ls,u,ns,unknown,mf=Verify.SpecIO._load_common("", "spec@v3";
            expected_fields=Verify.SpecIO.SPEC_V3_FIELDS,document=shape)
        loaded=(data=(ls,u,ns,f,r),unrecognised=unknown,multiplicity_free=mf)
        alphabet=unique(vcat([v for block in values(f) for v in values(block)],
                            [v for block in values(r) for v in values(block)], [field(0),field(1)]))
        (loaded=loaded,field=field,conjugates=Dict(v=>conjugate(v) for v in alphabet))
    end
    decoded=measured(()->decode_coordinates(compact_bytes),"direct_decode")
    record("direct_decode",decoded)
    direct=decoded.value
    Nv(a,b,c)=get(N,(a,b,c),0)
    count=Verify._matrix_pentagon_equation_count(labels,Nv)
    function direct_check(data)
        loaded=data.loaded
        domain=Verify.check_matrix_fusion_domain(loaded)
        domain===nothing || return (fusion=domain,braiding=nothing)
        nf=Verify._verify_matrix_equations(loaded,data.field,nothing;pentagon_count=count,threads=1)
        nr=first(nf)==:PROVED ? Verify._verify_matrix_hexagons(loaded,data.field;threads=1) : nothing
        (fusion=nf,braiding=nr)
    end
    direct_result=measured("direct_complete_equations") do
        direct_check(direct)
    end
    record("direct_complete_equations",direct_result)
    require(first(direct_result.value.fusion)==:PROVED &&
        first(direct_result.value.braiding)==:PROVED,"direct complete predicates failed")
    # Full public canonical control, starting from precisely these same values.
    encoded=measured("canonical_encode") do
        mapped=Dict(v=>EX.serialize_qqbar(CF.embedded_value(K,root,v))
            for v in unique(vcat(collect(values(tables["F"])),collect(values(tables["R"])))))
        spec=deepcopy(original_doc)
        for name in ("F","R")
            spec[name]=Dict(k=>mapped[v] for (k,v) in tables[name])
        end
        spec
    end
    record("canonical_encode",encoded)
    canonical=JSON.json(encoded.value)
    path=joinpath(out,"canonical-control.json")
    write(path,canonical)
    # Fairer arithmetic control: current public intake may already receive the
    # same field. Do not attribute avoiding field discovery to a new codec.
    P=parent(defining_polynomial(K))
    alphabet=unique(vcat(collect(values(tables["F"])),collect(values(tables["R"])),[K(0),K(1)]))
    alphabet=unique(vcat(alphabet,[evaluate(P(v),inv(z)) for v in alphabet]))
    home=CF.CoefficientHome("probe",K,root,
        Dict{Nemo.QQBarFieldElem,Any}(CF.embedded_value(K,root,v)=>v for v in alphabet),nothing)
    auxiliary=CF.coefficient_home_coordinates(home;encode_scalar=EX.serialize_qqbar)
    auxiliary_path=joinpath(out,"canonical-coordinates.json")
    write(auxiliary_path,JSON.json(auxiliary))
    public=measured("canonical_native_verify") do
        Verify.verify_category(path;braided=true)
    end
    record("canonical_native_verify",public)
    require(first(public.value.fusion)==:PROVED && first(public.value.braiding)==:PROVED,
        "canonical native public verification failed")
    # No separate scientific result is minted by these prototype controls.
    damaged=deepcopy(direct.loaded)
    block=first(values(damaged.data[4]))
    index=first(keys(block)); block[index]+=1
    bad=direct_check(merge(direct,(loaded=damaged,)))
    require(first(bad.fusion)!=:PROVED,"changed F accepted")
    controls=Dict{String,Any}("altered_F"=>bad)
    for (name,change) in (
            ("wrong_generator", d->(d["generator"]["coeffs"][1]+=1)),
            ("wrong_conjugation", d->(d["conjugate_generator"][1][1]+=1)),
            ("short_coordinate", d->pop!(first(values(d["F"])))),
            ("inexact_coordinate", d->(first(values(d["F"]))[1][1]=1.5)),
            ("missing_F", d->delete!(d["F"],first(keys(d["F"])))),
            ("missing_R", d->delete!(d["R"],first(keys(d["R"])))),
            ("changed_N", d->(d["N"][1][4]+=1)),
            ("changed_R", d->(first(values(d["R"]))[1][1]+=1)))
        altered=JSON.parse(compact_bytes); change(altered)
        result=try
            direct_check(decode_coordinates(JSON.json(altered)))
        catch error
            (operational_or_input_error=string(typeof(error)),)
        end
        require(!hasproperty(result,:fusion) || first(result.fusion)!=:PROVED ||
            result.braiding===nothing || first(result.braiding)!=:PROVED,
            "adverse prototype control accepted: "*name)
        controls[name]=result
    end
    # Warm both implementations, then A/B/B/A; these are native-operation
    # costs only. They are not retained-public-caller speedup measurements.
    warm=Any[]
    Verify.verify_category(path;braided=true,coefficient_path=auxiliary_path)
    for kind in ("canonical","canonical_with_coordinates","direct",
                 "direct","canonical_with_coordinates","canonical")
        GC.gc()
        trial=measured("warm_"*kind) do
            kind=="direct" ? direct_check(decode_coordinates(compact_bytes)) :
                Verify.verify_category(path;braided=true,
                    coefficient_path=kind=="canonical" ? nothing : auxiliary_path)
        end
        require(first(trial.value.fusion)==:PROVED && first(trial.value.braiding)==:PROVED,
            "warm mathematical outcome changed")
        push!(warm,Dict("route"=>kind,"seconds"=>trial.time,"allocated_bytes"=>trial.bytes))
    end
    write(joinpath(out,"coordinate-control.json"),compact_bytes)
    # Optional follow-through against the maintained owner. Omitting this flag
    # retains the earlier feasibility experiment on its original fixed source.
    if length(ARGS)>2 && ARGS[3]=="public"
        function as_blocks(table,arity)
            result=Dict{Any,Any}()
            for (key,v) in table
                parts=split(key,'|')
                base=Tuple(String.(parts[1:arity]))
                index=Tuple(parse.(Int,parts[arity+1:end]))
                get!(result,base,Dict{Any,Any}())[index]=v
            end
            result
        end
        production=measured("common_field_encode") do
            Verify.SpecIO.matrix_spec(labels,unit,N,as_blocks(tables["F"],6);
                rblocks=as_blocks(tables["R"],3),coefficient_field=(K,root))
        end
        record("common_field_encode",production)
        destination=joinpath(out,"production-field-control.json")
        write(destination,JSON.json(production.value))
        qualified=Verify.verify_category(destination;braided=true)
        require(first(qualified.fusion)==first(qualified.braiding)==:PROVED,
            "maintained common-field public check failed")
    end
    println(JSON.json(Dict("rank"=>length(labels),"maximum_multiplicity"=>maximum(values(N)),
        "field_degree"=>degree(K),"F"=>length(tables["F"]),"R"=>length(tables["R"]),
        "pentagon_coordinates"=>count,"direct_result"=>direct_result.value,
        "public_result"=>public.value,"controls"=>controls,"warm_trials"=>warm,
        "canonical_bytes"=>sizeof(canonical),"auxiliary_bytes"=>filesize(auxiliary_path),
        "coordinate_bytes"=>sizeof(compact_bytes),
        "measurements"=>measurements,"public_direct_field_intake_qualified"=>false)))
end
if length(ARGS)==5 && ARGS[3]=="retained"
    retained_input(ARGS[4],parse(Int,ARGS[5]))
else
    main()
end
