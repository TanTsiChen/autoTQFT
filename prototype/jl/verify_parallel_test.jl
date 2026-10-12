# Complete exact block parallelism, scratch ownership and adverse controls.
# Run with --threads=1 and --threads=4. Serial and parallel execution consume
# the same mathematical functions/inputs; the public verifier is checked too.
using Test, Nemo
import JSON
include(joinpath(@__DIR__, "src", "Verify.jl"))
using .Verify
const EB = Verify.EquationBlocks
const PIO = Verify.SpecIO
const NTHREADS = Threads.nthreads(:default)

@testset "cheap scalar and matrix blocks preserve complete predicates" begin
    mktempdir() do root
        rank = 6
        label(a) = string(mod(a,rank))
        spec = Dict("schema"=>"spec@v3", "indexing"=>"scalar@v1",
            "labels"=>label.(0:rank-1), "unit"=>label(0),
            "N"=>[[label(a),label(b),label(a+b),1] for a in 0:rank-1 for b in 0:rank-1],
            "F"=>Dict(join(label.((a,b,c,a+b+c,a+b,b+c)),"|")=>Dict("rat"=>[1,1])
                for a in 1:rank-1 for b in 1:rank-1 for c in 1:rank-1),
            "R"=>Dict(join(label.((a,b,a+b)),"|")=>Dict("rat"=>[1,1])
                for a in 1:rank-1 for b in 1:rank-1))
        path=joinpath(root,"cyclic.json")
        write(path,JSON.json(spec))
        for (operation, phase, total) in (
                (Verify.ClosedScalar.verify_fusion_extension,"SCALAR_PENTAGON",rank^5),
                (Verify.ClosedScalar.verify_braiding,"SCALAR_HEXAGON",2rank^4))
            loaded=Verify._load_complete_category(path)[2]
            for threads in unique([1,NTHREADS])
                events=[]
                @test operation(loaded;threads=threads,progress=e->push!(events,e))[1]==:PROVED
                terminal=only(filter(e->e.phase==phase && e.state=="RETURNED",events))
                @test terminal.completed==terminal.total==total
            end
            # Several failing blocks must retain the original traversal's first
            # counterexample; the complete positive denominator stays unchanged.
            table=phase=="SCALAR_PENTAGON" ? loaded.data[4] : loaded.data[5]
            for key in keys(table)
                table[key]*=Verify.QQBAR(2)
            end
            serial=operation(loaded;threads=1)
            @test serial[1]==:DISPROVED
            @test operation(loaded;threads=NTHREADS)==serial
        end
        # Matrix encoding of the same pointed input must keep its own complete
        # supported-coordinate denominator, without a rank/multiplicity switch.
        spec["indexing"]="multiplicity@v2"
        spec["F"]=Dict(key*"|1|1|1|1"=>value for (key,value) in spec["F"])
        spec["R"]=Dict(key*"|1|1"=>value for (key,value) in spec["R"])
        write(path,JSON.json(spec))
        for (operation, phase, total, table_index) in (
                ((loaded;options...)->Verify._verify_matrix_equations(
                    loaded,Verify.QQBAR,nothing;pentagon_count=rank^4,options...),
                    "MATRIX_PENTAGON",rank^4,4),
                ((loaded;options...)->Verify._verify_matrix_hexagons(
                    loaded,Verify.QQBAR;options...),"MATRIX_HEXAGON",2rank^3,5))
            loaded=Verify._load_matrix_spec_envelope(path)
            original=deepcopy(loaded.data)
            for threads in unique([1,NTHREADS])
                events=[]
                @test operation(loaded;threads=threads,progress=e->push!(events,e))[1]==:PROVED
                terminal=only(filter(e->e.phase==phase && e.state=="RETURNED",events))
                @test terminal.completed==terminal.total==total
                if phase=="MATRIX_PENTAGON"
                    @test terminal.strict_unit_identities==rank^4-(rank-1)^4
                end
            end
            @test loaded.data==original
            for block in values(loaded.data[table_index]), index in keys(block)
                block[index]*=Verify.QQBAR(2)
            end
            serial=operation(loaded;threads=1)
            @test serial[1]==:DISPROVED
            @test operation(loaded;threads=NTHREADS)==serial
        end
    end
end


@testset "bounded iterator, private scratch, joined failures, inert observers" begin
    for threads in unique([1,NTHREADS])
        events = []
        progress = PIO.start_progress(e -> push!(events,e), "CONTROL", ()->500)
        visited = zeros(Int,500)
        # Each task's cache stores its own identity across yielding calls.
        result = EB.check_blocks(1:500; initialize=()->Ref{Any}(nothing),
                threads=threads, progress=progress) do scratch, block, tracker
            scratch[] === nothing && (scratch[] = current_task())
            scratch[] === current_task() || error("scratch crossed task ownership")
            yield()
            visited[block] += 1
            # Exercise a real paced worker publication, not only configuration
            # and the final counter. Do not wait fifteen minutes in the test.
            tracker.completed==0 && (tracker.last_report_ns=0)
            PIO.advance_progress!(tracker, (block,); block_dimension=7)
            nothing
        end
        @test result === nothing
        @test all(==(1), visited)
        PIO.finish_progress!(progress)
        @test last(events).completed == last(events).total == 500
        @test issorted([e.completed for e in events])
        @test only(filter(e -> e.orientation=="equation-blocks", events)).workers == threads
        pulses=filter(e->e.coordinate!==nothing,events)
        @test !isempty(pulses)
        @test all(e->e.block_dimension==7,pulses)
        @test all(e->length(e.coordinate)==1,pulses)
        @test any(e->e.observation_paced,pulses)
        @test EB.check_blocks((_,_,_)->error("empty traversal"), 1:0; threads=threads) === nothing
        @test EB.check_blocks((_,i,_)->i in (3,8) ? (:DISPROVED,string(i)) : nothing,
                             1:100; threads=threads) == (:DISPROVED,"3")
        @test_throws Exception EB.check_blocks((_,i,_)->i==2 ? error("worker failure") : nothing,
                                               1:20; threads=threads)
        @test_throws Exception EB.check_blocks((_,_,_)->nothing, 1:20;
                                               threads=threads, initialize=()->error("setup failure"))
        @test_throws Exception EB.check_blocks((_,_,_)->nothing,
            (i==3 ? error("iterator failure") : i for i in 1:10); threads=threads)
        broken = PIO.start_progress(e -> error("observer"), "CONTROL", ()->500)
        @test EB.check_blocks(1:500; threads=threads, progress=broken) do _,i,tracker
            PIO.advance_progress!(tracker,(i,))
            nothing
        end === nothing
    end
    @test_throws ArgumentError EB.check_blocks((_,_,_)->nothing, 1:1; threads=0)
    @test_throws ArgumentError EB.check_blocks((_,_,_)->nothing, 1:1; threads=NTHREADS+1)
    events=[]
    tracker=PIO.start_progress(e->push!(events,e),"SERIAL_ARITHMETIC",()->0)
    @test EB.check_blocks((_,_,_)->nothing, 1:0; progress=tracker, parallel_safe=false) === nothing
    @test last(events).workers==1
    @test EB.readonly_arithmetic(Verify.QQBAR)
    K,a=number_field(QQ["x"][2]^2-2,"a"; cached=false)
    @test EB.readonly_arithmetic(K)
    R,t=polynomial_ring(K,"t";cached=false)
    L,b=number_field(t^2-3,"b";cached=false)
    @test !EB.readonly_arithmetic(L)
    if NTHREADS>1
        admitted=Threads.Atomic{Int}(0)
        @test_throws Exception EB.check_blocks(1:2; threads=2) do _,i,_
            Threads.atomic_add!(admitted,1)
            while admitted[]<2
                yield()
            end
            i==2 && error("incomplete worker despite concurrent counterexample")
            (:DISPROVED,"first block")
        end
    end
end

function observed(operation, phase)
    events=[]
    result=operation(e->push!(events,e))
    terminal=filter(e->e.phase==phase && e.state=="RETURNED",events)
    if first(result)==:PROVED
        @test length(terminal)==1
        @test only(terminal).completed==only(terminal).total
    else
        @test isempty(terminal)
    end
    result
end

@testset "complete scalar and genuine-multiplicity equations, serial = parallel" begin
    mktempdir() do root
        scalar=Dict("schema"=>"spec@v3","indexing"=>"scalar@v1",
            "labels"=>["1","s"],"unit"=>"1",
            "N"=>Any[["1","1","1",1],["1","s","s",1],
                       ["s","1","s",1],["s","s","1",1]],
            "F"=>Dict("s|s|s|s|1|1"=>Dict("rat"=>[-1,1])),
            "R"=>Dict("s|s|1"=>PIO.serialize_qqbar(sqrt(Verify.QQBAR(-1)))))
        scalarpath=joinpath(root,"scalar.json")
        write(scalarpath,JSON.json(scalar))
        loaded=Verify._load_complete_category(scalarpath)[2]
        saved=deepcopy(loaded.data)
        for (op,phase) in ((Verify.ClosedScalar.verify_fusion_extension,"SCALAR_PENTAGON"),
                           (Verify.ClosedScalar.verify_braiding,"SCALAR_HEXAGON"))
            baseline=op(loaded;threads=1)
            @test first(baseline)==:PROVED
            @test observed(p->op(loaded;threads=NTHREADS,progress=p),phase)==baseline
            @test op(loaded;progress=e->error("observer"))==baseline
        end
        @test loaded.data==saved
        @test Verify.verify_category(scalarpath;braided=true).braiding[1]==:PROVED
        scalar["F"]["s|s|s|s|1|1"]=Dict("rat"=>[2,1])
        write(scalarpath,JSON.json(scalar))
        @test Verify.verify_category(scalarpath;braided=true).fusion[1]==:DISPROVED
        loaded=Verify._load_complete_category(scalarpath)[2]
        @test Verify.ClosedScalar.verify_fusion_extension(loaded;threads=1)==
              Verify.ClosedScalar.verify_fusion_extension(loaded;threads=NTHREADS)
    end
    path=joinpath(@__DIR__,"..","fixtures","mult_control_a4.spec.json")
    loaded=Verify._load_matrix_spec_envelope(path;read_only=true)
    saved=deepcopy(loaded.data)
    labels,unit,n,f,r=loaded.data
    @test maximum(values(n))>1
    count=Verify._matrix_pentagon_equation_count(labels,(a,b,c)->get(n,(a,b,c),0))
    for threads in unique([1,NTHREADS])
        @test observed(p->Verify._verify_matrix_equations(loaded,Verify.QQBAR,nothing;
            pentagon_count=count,threads=threads,progress=p),"MATRIX_PENTAGON")[1]==:PROVED
        @test observed(p->Verify._verify_matrix_hexagons(loaded,Verify.QQBAR;
            threads=threads,progress=p),"MATRIX_HEXAGON")[1]==:PROVED
    end
    @test loaded.data==saved
    @test Verify.verify_category(path;braided=true).braiding[1]==:PROVED
    bad=Verify._load_matrix_spec_envelope(path)
    for (base,block) in bad.data[4], index in keys(block)
        unit in base[1:3] || (block[index]*=Verify.QQBAR(2))
    end
    false_f=Verify._verify_matrix_equations(bad,Verify.QQBAR,nothing;
        pentagon_count=count,threads=1)
    @test first(false_f)==:DISPROVED
    @test occursin("pentagon",last(false_f)) # Not just a singularity rejection.
    @test Verify._verify_matrix_equations(bad,Verify.QQBAR,nothing;
        pentagon_count=count,threads=NTHREADS)==false_f
    # A complete nonzero scalar multiple of every nonunit R remains invertible
    # but violates the hexagon, rather than failing a table-shape precondition.
    bad=Verify._load_matrix_spec_envelope(path)
    for (base,block) in bad.data[5], index in keys(block)
        unit in base[1:2] || (block[index]*=Verify.QQBAR(2))
    end
    false_r=Verify._verify_matrix_hexagons(bad,Verify.QQBAR;threads=1)
    @test first(false_r)==:DISPROVED
    @test observed(p->Verify._verify_matrix_hexagons(bad,Verify.QQBAR;
        progress=p,threads=NTHREADS),"MATRIX_HEXAGON")==false_r
end
