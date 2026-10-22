"""Bounded full-F controls and original rank11 seed-domain audit.

No full research chart is loaded or reconstructed. Keep one small result;
original complete-category proofs and stopped research archives are read-only.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import resource
import sys
import time
from unittest.mock import patch

from autotqft.backends import exact_algebraic as ALG
from autotqft.evidence import category as CATEGORY, exact_json as JSON
from autotqft.verification import category as VERIFY
from autotqft.verification.category_test import field_a4
from matrix_controls import mixed_gauge
from propagation import generation, reconstruct


def key(raw):
    parts = raw.split("|")
    return tuple(parts[:6]) + tuple(map(int,parts[6:]))


def complete_control(spec, generator, *, spectator=1):
    """The constructor receives only N and the selected first-label seed."""
    start = time.monotonic()
    decode = ALG.LiteralDecoder(spec.get("coefficient_field"))
    expressions = {key(k):decode(v) for k,v in spec["F"].items() if k.split("|")[0] == generator}
    field = ALG.Field(expressions.values())
    seed = {k:field(v) for k,v in expressions.items()}
    fusion = {tuple(row[:3]):row[3] for row in spec["N"]}
    stages = []
    solve_start = time.monotonic()
    found, steps = reconstruct(spec["labels"],spec["unit"],fusion,[generator],seed,field.K,
        copy=spectator,observe=lambda phase,done,total:stages.append([phase,done,total])
            if phase == "coordinates" and done == total else None)
    seconds = time.monotonic()-solve_start
    # Only the external control now reads withheld values, never reconstruct().
    original = {key(k):field(decode(v)) for k,v in spec["F"].items()}
    if found != original:
        raise ValueError("whole reconstructed F differs from the independent original")
    encoded = {"|".join(map(str,k)):ALG.serialize(v,field=field.K) for k,v in found.items()}
    candidate = dict(spec,F=encoded,R={})
    return candidate, dict(generator=generator, spectator_choice=spectator,
        seed_coordinates=len(seed), complete_coordinates=len(found), steps=steps,
        stages=stages, solve_seconds=seconds, control_seconds=time.monotonic()-start,
        every_original_value_equal=True)


def actual_seed_coverage(archives):
    # Reuse the existing selective archive owner. Never execute historical
    # whole-chart loaders or copy the original inputs into this result.
    from obstruction_audit import selected
    from seed_compatibility import SOURCES, FIELD
    start = time.monotonic()
    name = "data/nrw-rank11-13-1-v1.json"
    dense = selected(archives/"member-19.tar.gz",[name])[name]["N"]
    labels = tuple(range(len(dense)))
    N = {(a,b,c):v for a,p in enumerate(dense) for b,row in enumerate(p)
         for c,v in enumerate(row) if v}
    if len(labels) != 11 or max(N.values()) != 4:
        raise ValueError("wrong research input")
    sources = selected(archives/"member-13.tar.gz",SOURCES)
    values = {}
    source_counts = {}
    for name,raw in sources.items():
        if raw["N"] != dense or raw["field"] != FIELD:
            raise ValueError("original source field or fusion mismatch")
        source_counts[name] = len(raw["F"])
        for text,value in raw["F"].items():
            k = tuple(map(int,text.split("|")))
            if k in values and values[k] != value:
                raise ValueError("different original values for one coordinate")
            values[k] = value
    expected, counts, blocks = set(), {}, {}
    for a,b,c,d in product(labels,repeat=4):
        if 0 in (a,b,c):
            continue
        left = [(e,i,j) for e in labels for i in range(1,N.get((a,b,e),0)+1)
                for j in range(1,N.get((e,c,d),0)+1)]
        right = [(f,k,l) for f in labels for k in range(1,N.get((b,c,f),0)+1)
                 for l in range(1,N.get((a,f,d),0)+1)]
        if len(left) != len(right):
            raise ValueError("fusion path dimensions disagree")
        counts[a] = counts.get(a,0) + len(left)*len(right)
        if left:
            blocks[a] = blocks.get(a,0)+1
        if a == 1:
            expected.update((a,b,c,d,e,f,i,j,k,l) for e,i,j in left for f,k,l in right)
    return dict(rank=11,max_multiplicity=4,source_counts=source_counts,
        supplied_generator_coordinates=len(values),expected_generator_coordinates=len(expected),
        missing=len(expected-values.keys()),extra=len(values.keys()-expected),
        nonunit_F_coordinates=sum(counts.values()),nonunit_blocks=sum(blocks.values()),
        first_label_counts=counts,first_label_blocks=blocks,
        generation_steps=generation(labels,0,N,[1]),seconds=time.monotonic()-start,
        field_binding_checked=True,source_invertibility_checked=False,
        original_F_algebra_checked=False,full_research_completion_run=False)


def run(h27, archives):
    start = time.monotonic()
    with patch("subprocess.Popen",side_effect=AssertionError("cold input read launched a process")):
        spec = json.loads(CATEGORY.read(h27)["complete_spec_raw"])
    controls, positive = [], None
    for generator,spectator in (("X1",1),("X1",3),("X2",1)):
        candidate, report = complete_control(spec,generator,spectator=spectator)
        controls.append(report)
        positive = candidate
    _, a4 = field_a4()
    for doc in (a4,mixed_gauge(a4)):
        _, report = complete_control(doc,"3")
        controls.append(report)
    print("whole-F reconstruction and basis/copy controls passed",file=sys.stderr,flush=True)
    native_start = time.monotonic()
    checked = VERIFY.verify(JSON.source_bytes(positive),braided=False,deadline=time.monotonic()+120)
    if checked.outcome != "PROVED":
        raise ValueError(checked.checks)
    # A rescaled generator block is still invertible; the propagated answer
    # need not be a category. No local completion verdict is trusted here.
    from matrix_controls import Trees
    calc = Trees(a4)
    seed = {k:(2*v if k[:4] == ("3",)*4 else v) for k,v in calc.F.items() if k[0] == "3"}
    wrong,_ = reconstruct(calc.labels,calc.unit,calc.N,["3"],seed,calc.K)
    bad = dict(a4,F={"|".join(map(str,k)):ALG.serialize(v,field=calc.K) for k,v in wrong.items()},R={})
    adverse = VERIFY.verify(JSON.source_bytes(bad),braided=False,deadline=time.monotonic()+120)
    if adverse.outcome != "DISPROVED" or "pentagon" not in adverse.checks[-1]["detail"]:
        raise ValueError(adverse.checks)
    native_seconds = time.monotonic()-native_start
    print("independent complete verification and adverse pentagon passed",file=sys.stderr,flush=True)
    actual = actual_seed_coverage(archives)
    if actual["missing"] or actual["extra"]:
        raise ValueError("actual rank11 seed is not complete at its declared coordinate domain")
    return dict(scope="Experimental complete-F propagation from fixed generator seeds; not seed existence, new category or verifier adoption",
        complete_controls=controls,positive_verification=checked.checks,
        adverse_verification=adverse.checks,native_seconds=native_seconds,
        actual_rank11=actual,total_seconds=time.monotonic()-start,
        # Python parent only; native child peak memory is not measured here.
        peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=="darwin" else 1024),
        original_inputs_read_only=True,new_category_DB=False,model_invocations=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--h27",type=Path,required=True)
    parser.add_argument("--archives",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    result = run(args.h27,args.archives)
    with args.output.open("x",encoding="utf-8") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")
    print(json.dumps(result,allow_nan=False))
