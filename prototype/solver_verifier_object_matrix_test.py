"""Exact genuine-multiplicity control for the typed object executor."""

import copy
import os
from pathlib import Path
import subprocess
import tempfile
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import closed_object as EXECUTOR
from autotqft.verification import local_batch as BATCH
from solver_verifier_object_executor_test import _exercise_retention, rejects


HERE = os.path.dirname(os.path.abspath(__file__))


def tensor_controls():
    from autotqft.completion import representations as REP
    from autotqft.completion import deligne as PRODUCT
    from autotqft.backends import julia_process as PROCESS
    from autotqft.realization import category_input

    z2 = dict(schema="spec@v3", indexing="multiplicity@v2", labels=["1", "x"], unit="1",
        ring="Z2", cat="control", N=[["1", "1", "1", 1], ["1", "x", "x", 1],
        ["x", "1", "x", 1], ["x", "x", "1", 1]],
        F={"x|x|x|x|1|1|1|1|1|1": {"rat": [1, 1]}},
        R={"x|x|1|1|1": {"rat": [1, 1]}}, unrecognised=[], multiplicity_free=True)
    a4 = REP.alternating_four()
    product = PRODUCT.product_spec(a4, z2)
    examples = {"a4": a4, "product": product,
        "twisted": PRODUCT.product_spec(REP.alternating_four(twisted=True), z2, braided=False),
        "m4": PRODUCT.product_spec(a4, a4), "pointed": PRODUCT.product_spec(z2, z2),
        "nested": PRODUCT.product_spec(product, z2),
        "diagonal": PRODUCT.product_spec(z2, z2, simple_pairs=[["1", "1"], ["x", "x"]]),
        "false-factor": PRODUCT.product_spec(dict(z2, F={next(iter(z2["F"])): {"rat": [2, 1]}}),
                                             z2, braided=False)}
    with tempfile.TemporaryDirectory(prefix="tensor-fusion-controls-") as temporary:
        root = Path(temporary)
        for name, spec in examples.items():
            (root / (name + ".json")).write_bytes(CI.canonical_bytes(spec))
        native = root / "controls.jl"
        native.write_text('''
include(joinpath(ARGS[1], "src", "Verify.jl"))
include(joinpath(ARGS[1], "test_support", "MatrixPresentationFixtures.jl"))
using .MatrixPresentationFixtures, Nemo, Test
load(name)=Verify._load_matrix_spec_envelope(joinpath(ARGS[2],name*".json"))
fusion(x;kw...)=Verify._verify_fusion_category_v2_loaded(x;kw...)
braid(x)=Verify._verify_braided_after_fusion_v2_loaded(x)
function relabel(x, names)
    labels,u,n,f,r=x.data
    sigma=Dict(zip(labels,names))
    mapkey(key)=map(a->sigma[a],key)
    merge(x,(data=(names,sigma[u],Dict(mapkey(k)=>v for (k,v) in n),
        Dict(mapkey(k)=>v for (k,v) in f),Dict(mapkey(k)=>v for (k,v) in r)),))
end
@testset "complete tensor fusion proof and unchanged braiding" begin
    for name in ("product","twisted","m4","pointed","nested")
        data=load(name); original=deepcopy(data); events=[]
        result=fusion(data;progress=e->push!(events,e))
        @test result[1]==:PROVED && occursin("complete tensor factorization",result[2])
        @test fusion(data;progress=e->error("broken observer"))==result
        @test any(e->e.phase=="TENSOR_ASSOCIATOR_COORDINATES" && e.state=="RETURNED" &&
            e.completed==sum(length,values(data.data[4])),events)
        name=="twisted" || @test braid(data)[1]==:PROVED
        # Removing only the label hint selects the original complete proof.
        plain=relabel(data,["object-$i" for i in eachindex(data.data[1])])
        @test Verify._try_tensor_fusion(plain)===nothing
        @test fusion(plain)[1]==:PROVED
        @test data==original
    end
    for names in (["1*1","1*x","x*1","x*x"], # Cartesian names, nonproduct N
                  ["1*1","1*x","x*1","y*y"], # incomplete Cartesian set
                  ["1*1","[\\"1\\",\\"1\\"]","x*1","x*x"], # aliased hints
                  ["[*1","[bad","1*x","x*x"]) # malformed JSON is only a bad hint
        data=relabel(load("a4"),names)
        @test Verify._try_tensor_fusion(data)===nothing
        @test fusion(data)[1]==:PROVED
    end
    diagonal=load("diagonal")
    @test Verify._try_tensor_fusion(diagonal)===nothing
    @test fusion(diagonal)[1]==:PROVED
    false_factor=load("false-factor"); events=[]
    @test fusion(false_factor;progress=e->push!(events,e))[1]==:DISPROVED
    @test any(e->e.phase=="TENSOR_FACTOR_1",events) # factorization alone is not a proof
    pointed=load("pointed")
    for block in values(pointed.data[4]), key in keys(block)
        saved=block[key]
        try
            block[key]=saved+1
            @test fusion(pointed)[1]==:DISPROVED
        finally
            block[key]=saved
        end
    end
    product=load("product")
    # An explicit auxiliary route retains its own replay/fallback contract.
    explicit=fusion(product;splitting_basis=Dict())
    @test explicit[1]==:PROVED && !occursin("tensor factorization",explicit[2])
    for choose in (iszero, !iszero)
        bad=deepcopy(product)
        base,index=first((base,index) for (base,block) in bad.data[4]
                         for (index,value) in block if choose(value))
        bad.data[4][base][index]+=1
        @test fusion(bad)[1]==:DISPROVED
    end
    missing=deepcopy(product); block=first(values(missing.data[4])); delete!(block,first(keys(block)))
    @test fusion(missing)[1]==:INPUT_INCOMPLETE
    redundant=deepcopy(product)
    redundant.data[4][("1*1","3*1","3*x","3*x","3*1","3*x")]=Dict((1,1,2,1)=>Verify.QQb(1))
    @test fusion(redundant)[1]==:INPUT_INVALID
    badR=deepcopy(product); badR.data[5][("1*x","1*x","1*1")][(1,1)]=Verify.QQb(2)
    @test fusion(badR)[1]==:PROVED
    @test braid(badR)[1]==:DISPROVED
    # A valid, nonfactorized Hom basis must retain the generic positive route.
    labels,u,n,f,r=product.data; Q=Verify.QQBAR
    gauge=Dict(key=>identity_matrix(Q,m) for (key,m) in n if m>0)
    gauge[("3*x","3*x","3*1")]=matrix(Q,[Q(2) Q(1);Q(0) Q(1)])
    gf,gr=gauge_tables(labels,u,n,f,r,gauge)
    gauged=merge(product,(data=(labels,u,n,gf,gr),))
    @test Verify._try_tensor_fusion(gauged)===nothing
    @test fusion(gauged)[1]==:PROVED
    @test braid(gauged)[1]==:PROVED
end
''', encoding="utf-8")
        command = PROCESS.configured_julia_command(dict(os.environ), native, Path(HERE) / "jl", root,
                                                  repo=Path(HERE).parent)
        subprocess.run(command, check=True, env=dict(os.environ))
        # The ordinary public proof and retained reader need no new certificate,
        # receipt protocol, constructor replay or current-source lock.
        destination = root / "complete-result"
        assert EXECUTOR.main(["verify", str(root / "m4.json"), str(destination),
                              "--profile", "braided_fusion_category"]) == 0
        execution = EXECUTOR.reopen_closed_execution(destination)
        assert execution.receipt["body"]["outcome"] == "PROVED"
        _exercise_retention(execution)
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("retained read ran a process")), \
                mock.patch.object(BATCH, "snapshot_implementation", side_effect=AssertionError("current-source lock")):
            assert category_input.export_category_input(destination)["complete_presentation"] == examples["m4"]
    print("COMPLETE_TENSOR_PROOF_PASS exact_factors=true full_NF_NFR=true generic_fallback=true public_retention=true")


def splitting_controls():
    from autotqft.completion import representations as REP
    from autotqft.backends import julia_process as PROCESS
    from autotqft.realization import category_input
    import sympy as S

    labels = ["0:1", "0:1p", "0:1pp", "0:3"]
    original, original_data = REP.quantum_double(labels, group="A4", with_construction_data=True)
    intertwiners = REP._double_intertwiners
    def complex_basis(*args):
        result = intertwiners(*args)
        maps, field = result[2], result[4]
        first, second = maps[("0:3",) * 3]
        maps[("0:3",) * 3] = [first, second + first * field.from_sympy((-1 + S.sqrt(-3)) / 2)]
        return result
    with mock.patch.object(REP, "_double_intertwiners", complex_basis):
        spec, data = REP.quantum_double(labels, group="A4", with_construction_data=True)
    basis = {"simple_modules": [{"label": row["label"], "vector_space_dimension": row["vector_space_dimension"]}
                                for row in data["simple_modules"]], "fusion_basis": data["fusion_basis"]}
    raw, basis_raw = CI.canonical_bytes(spec), CI.canonical_bytes(basis)
    subject = REFERENCE.build("splitting-basis-complex-a4", "spec@v3", raw)
    with tempfile.TemporaryDirectory(prefix="complete-splitting-controls-") as temporary:
        root = Path(temporary)
        for name, document in (("spec", spec), ("basis", basis), ("wrong-basis", original_data)):
            (root / (name + ".json")).write_bytes(CI.canonical_bytes(document))
        native = root / "controls.jl"
        native.write_text('''
include(joinpath(ARGS[1], "src", "Verify.jl"))
import JSON
loaded=Verify._load_matrix_spec_envelope(joinpath(ARGS[2],"spec.json"))
data=JSON.parsefile(joinpath(ARGS[2],"basis.json"))
wrong=JSON.parsefile(joinpath(ARGS[2],"wrong-basis.json"))
cert=Verify._check_complete_splitting_basis(loaded,data)
@assert (cert.channels,cert.triple_blocks,cert.scalar_equalities)==(19,94,1728)
events=[]
verified=Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=data,progress=e->push!(events,e))
@assert verified[1]==:PROVED && occursin("complete splitting basis",verified[2])
@assert any(e->e.phase=="COMPLETE_SPLITTING_BASIS" && e.state=="RETURNED",events)
@assert !any(e->e.phase in ("MATRIX_ASSOCIATOR_INVERTIBILITY","MATRIX_PENTAGON_COUNT","MATRIX_PENTAGON"),events)
@assert Verify._verify_braided_after_fusion_v2_loaded(loaded)[1]==:PROVED
@assert Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=wrong)==Verify._verify_fusion_category_v2_loaded(loaded)
@assert Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=data,progress=e->error("observer"))==verified
count=0
for block in values(loaded.data[4]), key in keys(block)
    saved=block[key]
    try
        block[key]=saved+1
        @assert Verify._try_complete_splitting_basis(loaded,data)===nothing
        global count+=1
    finally
        block[key]=saved
    end
end
@assert count==123
bad_bases=[]
for (field,value) in (("tensor_basis_order","right index first"),("injection_convention","projection"),("indexing","unknown"))
    bad=deepcopy(data); bad["fusion_basis"][field]=value; push!(bad_bases,bad)
end
for mutate in (
    bad->(bad["simple_modules"][end]["vector_space_dimension"]=false),
    bad->(bad["simple_modules"][end]["vector_space_dimension"]=0),
    bad->push!(bad["fusion_basis"]["channels"],deepcopy(first(bad["fusion_basis"]["channels"]))),
    bad->pop!(bad["fusion_basis"]["channels"][end]["injections"][1]),
    bad->(bad["fusion_basis"]["channels"][1]["injections"][1][1][1]=Dict("rat"=>[1,0])))
    bad=deepcopy(data); mutate(bad); push!(bad_bases,bad)
end
bad=deepcopy(data)
for channel in bad["fusion_basis"]["channels"], matrix in channel["injections"], row in matrix, i in eachindex(row)
    row[i]=Dict("rat"=>[0,1])
end
push!(bad_bases,bad) # All triple equalities would be zero; binary invertibility must reject.
bad=deepcopy(data)
channel=only(row for row in bad["fusion_basis"]["channels"] if row["labels"]==["0:3","0:3","0:3"])
channel["injections"][2]=deepcopy(channel["injections"][1]); push!(bad_bases,bad)
for bad in bad_bases
    @assert Verify._try_complete_splitting_basis(loaded,bad)===nothing
    @assert Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=bad)==Verify._verify_fusion_category_v2_loaded(loaded)
end
for bad in (nothing, [], Dict(), Dict("simple_modules"=>false),
        merge(data,Dict("simple_modules"=>vcat(data["simple_modules"],[first(data["simple_modules"])]))),
        merge(data,Dict("fusion_basis"=>merge(data["fusion_basis"],Dict("channels"=>[])))))
    @assert Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=bad)==Verify._verify_fusion_category_v2_loaded(loaded)
end
unit=loaded.data[2]; x="0:3"; key=(unit,x,x,x,x,x)
singular=deepcopy(loaded)
block=singular.data[4][(x,x,x,unit,x,x)]
@assert length(block)==4
for index in keys(block)
    block[index]=Verify.QQb(0)
end
@assert Verify._try_complete_splitting_basis(singular,data)===nothing
empty!(events)
rejected=Verify._verify_fusion_category_v2_loaded(singular;splitting_basis=data,progress=e->push!(events,e))
@assert rejected[1]==:DISPROVED && occursin("associator not invertible",rejected[2])
@assert any(e->e.phase=="MATRIX_ASSOCIATOR_INVERTIBILITY" && e.state=="FAILED",events)
redundant=deepcopy(loaded)
redundant.data[4][key]=Dict((1,1,1,1)=>Verify.QQb(1),(1,1,2,1)=>Verify.QQb(0))
@assert Verify._verify_fusion_category_v2_loaded(redundant;splitting_basis=data)==verified
redundant.data[4][key][(1,1,2,1)]=Verify.QQb(1)
@assert Verify._verify_fusion_category_v2_loaded(redundant;splitting_basis=data)[1]==:INPUT_INVALID
missing=deepcopy(loaded); block=first(values(missing.data[4])); delete!(block,first(keys(block)))
@assert Verify._verify_fusion_category_v2_loaded(missing;splitting_basis=data)[1]==:INPUT_INCOMPLETE
broken=deepcopy(loaded); block=first(values(broken.data[5])); block[first(keys(block))]=Verify.QQb(0)
@assert Verify._verify_fusion_category_v2_loaded(broken;splitting_basis=data)[1]==:PROVED
@assert Verify._verify_braided_after_fusion_v2_loaded(broken)[1]==:DISPROVED
println("COMPLETE_SPLITTING_NATIVE_PASS coordinates=123 complex_gauge=true input_prefix=true full_R=true fallback=true")
''', encoding="utf-8")
        command = PROCESS.configured_julia_command(dict(os.environ), native, Path(HERE) / "jl", root,
                                                  repo=Path(HERE).parent)
        subprocess.run(command, check=True, env=dict(os.environ))
        destination = root / "complete-result"
        with mock.patch.object(BATCH, "validate_kernel_batch", wraps=BATCH.validate_kernel_batch) as validate:
            assert EXECUTOR.main(["verify", str(root / "spec.json"), str(destination),
                "--profile", "braided_fusion_category", "--splitting-basis", str(root / "basis.json")]) == 0
        execution = EXECUTOR.reopen_closed_execution(destination)
        assert execution.receipt["body"]["outcome"] == "PROVED"
        args, kwargs = validate.call_args
        changed = copy.deepcopy(args[0])
        changed["results"][0]["splitting_basis_sha256"] = "0" * 64
        rejects(lambda: BATCH.validate_kernel_batch(changed, *args[1:], **kwargs), "substituted splitting bytes")
        rejects(lambda: BATCH.validate_kernel_batch(*args, **(kwargs | {"splitting_evidence": None})), "unrequested basis")
        refs = RECEIPT.artifact_references(execution.receipt)
        certificate_ref, = [ref for ref in refs.values() if ref["artifact_schema"] == EXECUTOR.SPLITTING_BASIS_SCHEMA]
        assert execution.artifact_bytes(certificate_ref["artifact_id"]) == basis_raw
        _exercise_retention(execution)
        # A valid splitting proof can bypass the proposed coordinate map,
        # but never makes a malformed supplied field an acceptable input.
        for polynomial in (["-1/1", "0/1", "1/1"], ["-2/1", "0/1", "1/1"]):
            coordinates = CI.canonical_bytes({"fields": [{"polynomial": polynomial,
                "root": {"rat": [1, 1]}}], "values": []})
            rejected = EXECUTOR.execute_closed_presentation(subject, raw, "braided_fusion_category",
                splitting_basis_raw=basis_raw, coefficient_home_raw=coordinates)
            assert rejected.receipt["body"]["outcome"] == "IMPLEMENTATION_FAILURE"
            _exercise_retention(rejected)
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("retained category ran a process")), \
                mock.patch.object(BATCH, "snapshot_implementation", side_effect=AssertionError("current-source lock")):
            assert category_input.export_category_input(destination)["complete_presentation"] == spec
        for label, value in (("malformed", b"{"), ("wrong-coherent-basis", CI.canonical_bytes(original_data))):
            fallback = EXECUTOR.execute_closed_presentation(subject, raw, "braided_fusion_category",
                                                            splitting_basis_raw=value)
            assert fallback.receipt["body"]["outcome"] == "PROVED", label
            _exercise_retention(fallback)
        missing = copy.deepcopy(spec)
        del missing["F"][next(iter(missing["F"]))]
        missing_raw = CI.canonical_bytes(missing)
        incomplete = EXECUTOR.execute_closed_presentation(REFERENCE.build("missing-F", "spec@v3", missing_raw),
            missing_raw, "braided_fusion_category", splitting_basis_raw=basis_raw)
        assert incomplete.receipt["body"]["outcome"] == "INPUT_INCOMPLETE"
        _exercise_retention(incomplete)
        bad = copy.deepcopy(spec)
        bad["R"][next(iter(bad["R"]))] = {"rat": [0, 1]}
        bad_raw = CI.canonical_bytes(bad)
        disproved = EXECUTOR.execute_closed_presentation(REFERENCE.build("wrong-R", "spec@v3", bad_raw),
            bad_raw, "braided_fusion_category", splitting_basis_raw=basis_raw)
        assert disproved.receipt["body"]["outcome"] == "DISPROVED"
        _exercise_retention(disproved)
        nf = copy.deepcopy(spec)
        nf["R"] = {}
        nf_raw = CI.canonical_bytes(nf)
        fusion = EXECUTOR.execute_closed_presentation(REFERENCE.build("complete-NF", "spec@v3", nf_raw),
            nf_raw, "fusion_category", splitting_basis_raw=basis_raw)
        assert fusion.receipt["body"]["outcome"] == "PROVED"
        _exercise_retention(fusion)
        with mock.patch.object(BATCH.LocalVerificationCampaignSession, "_state",
                side_effect=BATCH.LocalVerificationCampaignUnavailable("controlled runtime failure")):
            unavailable = EXECUTOR.execute_closed_presentation(subject, raw, "braided_fusion_category",
                                                               splitting_basis_raw=basis_raw)
        assert unavailable.receipt["body"]["outcome"] == "IMPLEMENTATION_FAILURE"
        _exercise_retention(unavailable)
    assert original != spec
    print("COMPLETE_SPLITTING_PUBLIC_PASS full_NF_NFR=true fallback=true full_R=true evidence=true consumer=true")


def graded_splitting_controls():
    """Full nontrivial associators, genuine multiplicity and mixed vector grades."""
    from itertools import product
    import sympy as S
    from autotqft.backends import exact_algebraic as ALGEBRAIC, julia_process as PROCESS
    from autotqft.completion import representations as REP
    from autotqft.completion import deligne as PRODUCT
    from autotqft.realization import category_input

    examples = {}
    for n in (2, 3):
        labels = list(map(str, range(n)))
        root = -1 if n == 2 else (-1 + S.sqrt(-3)) / 2
        values = [[[ALGEBRAIC.serialize(S.expand(root ** (a * ((b+c)//n))))
                    for c in range(n)] for b in range(n)] for a in range(n)]
        spec = dict(schema="spec@v3", indexing="multiplicity@v2", labels=labels, unit="0",
            ring="C%d" % n, cat="graded-control", N=[[str(a), str(b), str((a+b)%n), 1]
                for a, b in product(range(n), repeat=2)],
            F={"|".join(map(str, (a, b, c, (a+b+c)%n, (a+b)%n, (b+c)%n, 1, 1, 1, 1))): values[a][b][c]
               for a, b, c in product(range(1, n), repeat=3)},
            R={"1|1|0|1|1": ALGEBRAIC.serialize(S.I)} if n == 2 else {},
            unrecognised=[], multiplicity_free=True)
        basis = {"simple_modules": [{"label": a, "vector_space_dimension": 1} for a in labels],
            "fusion_basis": {"indexing": "multiplicity@v2", "channels": [
                {"labels": row[:3], "injections": [[[{"rat": [1, 1]}]]]} for row in spec["N"]]},
            "graded_associator": {"unit": 0, "multiplication_table": [[(a+b)%n for b in range(n)] for a in range(n)],
                "object_grades": {a: [int(a)] for a in labels}, "values": values}}
        examples["c%d" % n] = (spec, basis)
    # The public constructor's inverse-cocycle injection convention must reach
    # the theorem as the actual ambient associator, not be inverted a second time.
    spec, basis = REP.quantum_double(group="C3", cyclic_cocycle=1, with_splitting_basis=True)
    examples["cyclic-double"] = dict(spec, indexing="multiplicity@v2",
        F={k + "|1|1|1|1": v for k, v in spec["F"].items()},
        R={k + "|1|1": v for k, v in spec["R"].items()}), basis
    semion, semion_basis = examples["c2"]
    a4, data = REP.quantum_double(["0:1", "0:1p", "0:1pp", "0:3"], group="A4", with_construction_data=True)
    spec = PRODUCT.product_spec(a4, semion)
    basis = {"simple_modules": [{"label": a["label"] + "*" + q, "vector_space_dimension": a["vector_space_dimension"]}
             for a in data["simple_modules"] for q in ("0", "1")],
        "fusion_basis": {"indexing": "multiplicity@v2", "channels": [
            {"labels": [row["labels"][0] + "*" + str(p), row["labels"][1] + "*" + str(q),
                        row["labels"][2] + "*" + str((p+q)%2)], "injections": row["injections"]}
            for row in data["fusion_basis"]["channels"] for p, q in product(range(2), repeat=2)]},
        "graded_associator": copy.deepcopy(semion_basis["graded_associator"])}
    basis["graded_associator"]["object_grades"] = {row["label"]: [int(row["label"][-1])] * row["vector_space_dimension"]
                                                 for row in basis["simple_modules"]}
    examples["multiplicity"] = spec, basis
    # A normalized, non-conjugacy-invariant 2-cochain on the noncommutative S3
    # group gives an exact coboundary. Rescale EACH vector-grade row of J by b;
    # its coboundary is precisely the ambient associator needed for unchanged F.
    spec, data = REP.quantum_double(group="S3", with_construction_data=True)
    if spec["indexing"] == "scalar@v1":
        spec = dict(spec, indexing="multiplicity@v2", F={k + "|1|1|1|1": v for k, v in spec["F"].items()},
                    R={k + "|1|1": v for k, v in spec["R"].items()})
    table, e = data["group"]["multiplication_table"], data["group"]["identity_index"]
    order = len(table)
    cochain = lambda g, h: S.Rational(1 if e in (g, h) else 2 + (2*g+h)%3)
    grades = {row["label"]: row["basis_grading_indices"] for row in data["simple_modules"]}
    channels = copy.deepcopy(data["fusion_basis"]["channels"])
    for row in channels:
        a, b, _ = row["labels"]
        row["injections"] = [[[ALGEBRAIC.serialize(ALGEBRAIC.decode(v) * cochain(g, h)) for v in values]
            for (g, h), values in zip(product(grades[a], grades[b]), row.pop("injection"), strict=True)]]
    basis = {"simple_modules": [{"label": row["label"], "vector_space_dimension": row["vector_space_dimension"]}
                                for row in data["simple_modules"]],
        "fusion_basis": {"indexing": "multiplicity@v2", "channels": channels},
        "graded_associator": {"unit": e, "multiplication_table": table, "object_grades": grades,
            "values": [[[ALGEBRAIC.serialize(cochain(h, k)*cochain(g, table[h][k]) /
                       (cochain(table[g][h], k)*cochain(g, h))) for k in range(order)]
                        for h in range(order)] for g in range(order)]}}
    examples["mixed-grades"] = spec, basis
    with tempfile.TemporaryDirectory(prefix="graded-splitting-controls-") as temporary:
        folder = Path(temporary)
        for name, (spec, basis) in examples.items():
            for kind, doc in (("spec", spec), ("basis", basis)):
                (folder / (name + "-" + kind + ".json")).write_bytes(CI.canonical_bytes(doc))
        native = folder / "controls.jl"
        native.write_text('''
include(joinpath(ARGS[1],"src","Verify.jl"))
import JSON
using Test
load(name)=Verify._load_matrix_spec_envelope(joinpath(ARGS[2],name*"-spec.json"))
basis(name)=JSON.parsefile(joinpath(ARGS[2],name*"-basis.json"))
@testset "complete graded splitting proof" begin
    for name in ("c2","c3","cyclic-double","multiplicity","mixed-grades")
        loaded,data=load(name),basis(name); original=deepcopy(loaded); events=[]
        cert=Verify._check_complete_splitting_basis(loaded,data;progress=e->push!(events,e))
        @test cert.associator_group_order==length(data["graded_associator"]["values"])
        @test !isempty(events)
        empty!(events)
        full=Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=data,progress=e->push!(events,e))
        @test full[1]==:PROVED && occursin("checked graded associator",full[2])
        @test !any(e->e.phase in ("MATRIX_ASSOCIATOR_INVERTIBILITY","MATRIX_PENTAGON_COUNT","MATRIX_PENTAGON"),events)
        @test Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=data,progress=e->error("observer"))==full
        @test Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=Dict())[1]==:PROVED
        @test loaded.data==original.data
        strict=deepcopy(data); delete!(strict,"graded_associator")
        @test Verify._try_complete_splitting_basis(loaded,strict)===nothing
        if name!="c3"
            @test Verify._verify_braided_after_fusion_v2_loaded(loaded)[1]==:PROVED
        end
        if name=="cyclic-double"
            inverse=deepcopy(data)
            inverse["graded_associator"]["values"]=basis("c3")["graded_associator"]["values"]
            @test Verify._try_complete_splitting_basis(loaded,inverse)===nothing
        end
    end
    loaded,data=load("c3"),basis("c3")
    for mutate in (
        g->(g["unit"]=true), g->(g["unit"]=3),
        g->(g["multiplication_table"][2][2]=0),
        g->(g["multiplication_table"]=[[0,1,2],[1,0,0],[2,0,0]]),
        g->(g["object_grades"]["0"]=[1]), g->(g["object_grades"]["1"]=[false]),
        g->(g["object_grades"]["1"]=[2]), g->delete!(g["object_grades"],"1"),
        g->(g["values"][1][1][1]=Dict("rat"=>[2,1])),
        g->(g["values"][2][2][2]=Dict("rat"=>[0,1])),
        g->(g["values"][2][2][2]=Dict("rat"=>[2,1])),
        g->(g["values"][2][2][2]=Dict("rat"=>[1,0])), g->pop!(g["values"][2][2]))
        bad=deepcopy(data); mutate(bad["graded_associator"])
        @test Verify._try_complete_splitting_basis(loaded,bad)===nothing
        @test Verify._verify_fusion_category_v2_loaded(loaded;splitting_basis=bad)[1]==:PROVED
    end
    inverse=deepcopy(data)
    inverse["graded_associator"]["values"]=basis("c3")["graded_associator"]["values"][[1,3,2]]
    @test Verify._try_complete_splitting_basis(loaded,inverse)===nothing
    for raw in (nothing, false, [], Dict())
        bad=deepcopy(data); bad["graded_associator"]=raw
        @test Verify._try_complete_splitting_basis(loaded,bad)===nothing
    end
    wrong=deepcopy(loaded)
    block=first(values(wrong.data[4])); key=first(keys(block)); block[key]+=1
    @test Verify._try_complete_splitting_basis(wrong,data)===nothing
    @test Verify._verify_fusion_category_v2_loaded(wrong;splitting_basis=data)[1]==:DISPROVED
    @test Verify._verify_fusion_category_v2_loaded(load("multiplicity");splitting_basis=basis("multiplicity"))[1]==:PROVED
end
''', encoding="utf-8")
        subprocess.run(PROCESS.configured_julia_command(dict(os.environ), native, Path(HERE) / "jl", folder,
                                                       repo=Path(HERE).parent), check=True, env=dict(os.environ))
        destination = folder / "complete-result"
        assert EXECUTOR.main(["verify", str(folder / "multiplicity-spec.json"), str(destination),
            "--profile", "braided_fusion_category", "--splitting-basis", str(folder / "multiplicity-basis.json")]) == 0
        execution = EXECUTOR.reopen_closed_execution(destination)
        assert execution.receipt["body"]["outcome"] == "PROVED"
        _exercise_retention(execution)
        with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("retained read executed algebra")):
            assert category_input.export_category_input(destination)["complete_presentation"] == examples["multiplicity"][0]
    print("GRADED_SPLITTING_PASS complete_cocycles=true multiplicity=true mixed_grades=true public_NFR=true")


def main():
    certificate_path = os.path.join(
        HERE, "fixtures", "a4_neargroup_classification_certificate.json")
    certificate = CI.loads_exact_json(
        open(certificate_path, encoding="utf-8").read())
    presentation = certificate["classes"][0]["representative_spec"]
    raw = CI.canonical_bytes(presentation)
    subject = REFERENCE.build(
        "typed-closed-object-a4-matrix-control",
        "complete-exact-nf-presentation@v1", raw)

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_object_matrix_test: runtime unavailable; "
            "no scientific verdict")
        return
    execution = EXECUTOR.execute_closed_presentation(
        subject, raw, "fusion_category")
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "one_closed_presentation"
    assert body["verification_route_profile"] == (
        "exact-matrix-closed-object@v1")
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C4_global_coherence"]
    kernel_reference, = [ref for ref in body["execution_trace"][-1]["evidence_artifacts"]
                         if ref["artifact_schema"] == EXECUTOR.KERNEL_SCHEMA]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["indexing"] == "multiplicity@v2"
    assert kernel["fusion"]["outcome"] == "PROVED"
    assert kernel["categorical_profile"] == "fusion_category"
    assert kernel["braided"] is None
    # Use the existing native arithmetic constructor/codec, not a second
    # Python implementation of number fields or exact coordinate recognition.
    with tempfile.TemporaryDirectory(prefix="matrix-coordinate-control-") as temporary:
        source = Path(temporary) / "subject.json"
        source.write_bytes(raw)
        encoded = subprocess.run([
            os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
            "--project=" + os.environ["JULIA_VERIFY_PROJECT"], "-e", '''
include(joinpath(ARGS[1], "src", "Verify.jl"))
import JSON
loaded = Verify._load_matrix_spec_envelope(ARGS[2])
original = unique([v for block in values(loaded.data[4]) for v in values(block)])
inputs = unique(vcat(original, conj.(original), [Verify.QQb(0), Verify.QQb(1)]))
CF = Verify.CoefficientFields
home = CF.relative_coefficient_home(inputs; reduced=true, descriptor=false, keep_relative=true)
JSON.print(stdout, CF.coefficient_home_coordinates(home; encode_scalar=Verify.Exact.serialize_qqbar))
''', os.path.join(HERE, "jl"), str(source)], check=True, capture_output=True)
        coordinates = CI.loads_exact_json(encoded.stdout.decode("utf-8"))
        coordinate_raw = CI.canonical_bytes(coordinates)
        with mock.patch.object(BATCH, "_launch_worker", wraps=BATCH._launch_worker) as launch, \
                mock.patch.object(BATCH, "snapshot_implementation", wraps=BATCH.snapshot_implementation) as snapshot, \
                mock.patch.object(BATCH, "validate_kernel_batch", wraps=BATCH.validate_kernel_batch) as validate:
            transported = EXECUTOR.execute_closed_presentation(
                subject, raw, "fusion_category", coefficient_home_raw=coordinate_raw)
        assert launch.call_count == snapshot.call_count == validate.call_count == 1
        arguments, keywords = validate.call_args
        emitted = copy.deepcopy(arguments[0])
        emitted["results"][0]["coefficient_home_sha256"] = "0" * 64
        rejects(lambda: BATCH.validate_kernel_batch(emitted, *arguments[1:], **keywords),
                "worker silently substituted coordinate input")
        rejects(lambda: BATCH.validate_kernel_batch(*arguments, **(keywords | {"coefficient_evidence": None})),
                "worker used unrequested coordinates")
        transported_body = transported.receipt["body"]
        assert transported_body["outcome"] == "PROVED"
        assert transported_body["verification_route_profile"] == body["verification_route_profile"]
        assert transported_body["execution_trace"][1:] == body["execution_trace"][1:]
        assert not any(ref["artifact_schema"] == BATCH.CAMPAIGN_BATCH_SCHEMA
                       for ref in RECEIPT.artifact_references(transported.receipt).values())
        assert transported.artifact_bytes(kernel_reference["artifact_id"]) == execution.artifact_bytes(
            kernel_reference["artifact_id"])
        refs = [ref for ref in transported_body["execution_trace"][0]["evidence_artifacts"]
                if ref["artifact_schema"] == EXECUTOR.COEFFICIENT_COORDINATES_SCHEMA]
        assert len(refs) == 1
        assert transported.artifact_bytes(refs[0]["artifact_id"]) == coordinate_raw
        _exercise_retention(transported)
        braided = EXECUTOR.execute_closed_presentation(
            subject, raw, "braided_fusion_category", coefficient_home_raw=coordinate_raw)
        assert braided.receipt["body"]["outcome"] == "INPUT_INCOMPLETE"
        assert braided.receipt["body"]["execution_trace"][1]["outcome"] == "PROVED"

        missing = copy.deepcopy(presentation)
        del missing["F"][next(iter(missing["F"]))]
        missing_raw = CI.canonical_bytes(missing)
        missing_subject = REFERENCE.build("incomplete-matrix-control", "spec@v3", missing_raw)
        incomplete = EXECUTOR.execute_closed_presentation(
            missing_subject, missing_raw, "fusion_category", coefficient_home_raw=coordinate_raw)
        assert incomplete.receipt["body"]["outcome"] == "INPUT_INCOMPLETE"
        broken = copy.deepcopy(coordinates)
        broken["values"] = []
        for label, bad in (("missing-images", CI.canonical_bytes(broken)),
                           ("malformed", b'{"fields":[],"fields":[],"values":[]}')):
            failed = EXECUTOR.execute_closed_presentation(
                subject, raw, "fusion_category", coefficient_home_raw=bad)
            assert failed.receipt["body"]["outcome"] == "IMPLEMENTATION_FAILURE", label
            destination = Path(temporary) / label
            EXECUTOR.persist_closed_execution(failed, destination)
            with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("no reexecution")):
                assert EXECUTOR.reopen_closed_execution(destination).receipt == failed.receipt
        scalar = CI.canonical_bytes(dict(presentation, indexing="scalar@v1"))
        rejects(lambda: EXECUTOR.execute_closed_presentation(
            REFERENCE.build("wrong-route", "spec@v3", scalar), scalar,
            "fusion_category", coefficient_home_raw=coordinate_raw), "matrix coordinates on a scalar route")
    print(
        "solver_verifier_object_matrix_test: exact A4 N=2 matrix "
        "fusion-object receipt, exact coordinate transport, retained positives/nonresults "
        "and no solver/set/equivalence authority passed")
    splitting_controls()
    graded_splitting_controls()
    tensor_controls()


if __name__ == "__main__":
    main()
