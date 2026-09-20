"""Complete selected necessary-condition controls, not category-existence tests."""
import argparse
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
from itertools import product

from autotqft.backends import julia_process as BACKEND
import obstructions as PRIMARY
from autotqft.search import rings as L0

ROOT = Path(__file__).resolve().parent.parent
DRIVER = ROOT / "prototype" / "jl" / "obstructions.jl"


def request(spec):
    return {"labels": spec["basis_labels"], "unit": spec["unit_label"],
            "N": [[r["a"], r["b"], r["c"], r["n"]] for r in spec["fusion_coefficients"]]}


def compare(spec, result, target):
    primary = PRIMARY.check(spec, target=target)
    assert result["target"] == target
    assert result["outcome"] == primary["outcome"]
    conditions = {c["name"]: c for c in primary["conditions"]}
    assert result["commutative_fusion"] == conditions["commutative_fusion"]["passed"]
    assert result["d_number_decision"] == conditions["fpdim_is_d_number"]["passed"]
    assert result["failed_conditions"] == [c["name"] for c in primary["conditions"]
        if c["passed"] is False and (target != "fusion" or c["name"] != "commutative_fusion")]
    certificate = conditions["fpdim_is_d_number"].get("certificate")
    if certificate is not None:
        assert result["fp_minimal_polynomial_degree"] == certificate["degree"]
        assert result["fp_minimal_polynomial_coefficients"] == certificate["minimal_polynomial_coefficients"]
        assert result["coefficient_divisibility_checks"] == certificate["coefficient_divisibility_checks"]
    for prefix in ("near_group_equal_order", "ty_non_elementary_group"):
        assert result.get(prefix + "_witness") == conditions.get(
            prefix + "_has_no_braiding", {}).get("witness")


def near_group_spec(orders, multiplicity):
    """Full synthetic near-group N; existence is not assumed."""
    group = list(product(*(range(n) for n in orders)))
    label = {g: "g" + str(i) for i,g in enumerate(group)}
    x = "X"
    tensor = {}
    for a,b in product(group, repeat=2):
        c = tuple((u+v) % n for u,v,n in zip(a,b,orders))
        tensor[label[a],label[b],label[c]] = 1
    for g in label.values():
        tensor[g,x,x] = tensor[x,g,x] = tensor[x,x,g] = 1
    if multiplicity:
        tensor[x,x,x] = multiplicity
    return dict(schema_version="BasedRingPresentationSpec@v1",
        convention_version="autotqft-basedring-conventions@v0-draft",
        basis_labels=list(label.values())+[x], unit_label=label[group[0]],
        dual={**{label[g]: label[tuple(-v % n for v,n in zip(g,orders))] for g in group}, x:x},
        fusion_coefficients=[dict(a=a,b=b,c=c,n=n) for (a,b,c),n in sorted(tensor.items())])


def near_group_controls():
    specs = []
    for orders in ((1,), (2,), (3,), (4,), (2,2), (5,), (2,4)):
        n = len(list(product(*(range(k) for k in orders))))
        for multiplicity in sorted({0, 1, n-1, n, n+1}):
            spec = near_group_spec(orders, multiplicity)
            assert PRIMARY.VBR.check(spec)["outcome"] == "PROVED"
            tensor = {(r["a"],r["b"],r["c"]):r["n"] for r in spec["fusion_coefficients"]}
            witness = PRIMARY.near_group_braiding_obstruction(spec["basis_labels"], spec["unit_label"], tensor)
            ty_blocked = multiplicity == 0 and any(order > 2 for order in orders)
            assert (witness is not None) == (n > 1 and (multiplicity == n or ty_blocked))
            if ty_blocked:
                assert witness["noninvertible_multiplicity"] == 0
                assert witness["nonselfinverse_labels"] == [a for a in spec["basis_labels"]
                    if a != "X" and spec["dual"][a] != a]
            specs.append(spec)
    for orders, multiplicity, condition in (
            ((2,2), 4, "near_group_equal_order_has_no_braiding"),
            ((4,), 0, "ty_non_elementary_group_has_no_braiding")):
        blocked = near_group_spec(orders, multiplicity)
        for target in PRIMARY.TARGETS:
            result = PRIMARY.check(blocked, target=target)
            assert (condition in {c["name"] for c in result["conditions"]}) == (target != "fusion")
            assert result["outcome"] == ("NO_CHEAP_OBSTRUCTION" if target == "fusion" else "OBSTRUCTED")
        # Relabel all coordinates, move the unit, and reorder sparse rows.
        renamed = copy.deepcopy(blocked)
        names = {a: "renamed-"+str(i) for i,a in enumerate(reversed(blocked["basis_labels"]))}
        renamed["basis_labels"] = [names[a] for a in reversed(blocked["basis_labels"])]
        renamed["unit_label"] = names[blocked["unit_label"]]
        renamed["dual"] = {names[a]:names[b] for a,b in blocked["dual"].items()}
        renamed["fusion_coefficients"] = [{**{k:names[r[k]] for k in ("a","b","c")},"n":r["n"]}
                                           for r in reversed(blocked["fusion_coefficients"])]
        assert PRIMARY.check(renamed)["outcome"] == "OBSTRUCTED"
        specs.append(renamed)
        for row in blocked["fusion_coefficients"]:
            bad = copy.deepcopy(blocked)
            bad["fusion_coefficients"].remove(row)
            if (row["a"],row["b"],row["c"]) == ("X","X","X"):
                assert PRIMARY.near_group_braiding_obstruction(bad["basis_labels"], bad["unit_label"],
                    {(r["a"],r["b"],r["c"]):r["n"] for r in bad["fusion_coefficients"]}) is None
            else:
                assert PRIMARY.check(bad)["outcome"] == "INPUT_INVALID"
    print("near-group R-only controls: PASS %d complete positive/negative-domain and relabelled N inputs; no fusion refutation" % len(specs))
    return specs


def run(path, target):
    return subprocess.run(BACKEND.configured_julia_command(
        os.environ, os.fspath(DRIVER), os.fspath(path), target, repo=os.fspath(ROOT)),
        cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, check=False)


NATIVE_CONTROLS = r'''
include(ARGS[1])
using Test
import Nemo
const Q = Nemo.QQBarField()
const D = Obstructions._d_number_decision
@testset "exact independent obstruction core" begin
    for n in 1:20
        @test D(Q(n)).decision
    end
    @test D(2+sqrt(Q(2))).decision
    @test !D((1+sqrt(Q(13)))/2).decision
    @test_throws ArgumentError D(Q(0))
    @test_throws ArgumentError D(Q(1)/2)
    labels, tensor = ["1"], Dict(("1","1","1")=>BigInt(1))
    plain = Obstructions.check(labels, "1", tensor; target="fusion")
    events = Any[]
    @test Obstructions.check(labels, "1", tensor; target="fusion", progress=e->push!(events,e)) == plain
    @test Obstructions.check(labels, "1", tensor; target="fusion", progress=_e->error("observer")) == plain
    for phase in ("OBSTRUCTION_BASED_RING", "OBSTRUCTION_PERRON_DIMENSIONS", "OBSTRUCTION_D_NUMBER")
        @test any(e -> e.phase == phase && e.state == "STARTED", events)
        @test any(e -> e.phase == phase && e.state == "RETURNED" && e.completed == e.total, events)
    end
    @test_throws ArgumentError Obstructions.check(labels, "1", tensor; target="category")
    empty!(events)
    @test_throws ArgumentError Obstructions.check(labels, "1", Dict(("1","1","1")=>2); target="fusion", progress=e->push!(events,e))
    @test any(e -> e.state == "FAILED", events)
    @test_throws ArgumentError Obstructions.check(labels, "1", Dict(("1","1","1")=>true); target="fusion")
    # The process is disposable. Exercise actual absent-data and failure
    # branches without exposing a test-only kernel injection API.
    @eval Verify perron_dims(labels, unit, Nd; progress=nothing) = nothing
    @test Obstructions.check(labels, "1", tensor; target="fusion")["outcome"] == "UNRESOLVED"
    @eval Verify perron_dims(labels, unit, Nd; progress=nothing) = error("arithmetic unavailable")
    empty!(events)
    @test_throws ErrorException Obstructions.check(labels, "1", tensor; target="fusion", progress=e->push!(events,e))
    @test any(e -> e.phase == "OBSTRUCTION_PERRON_DIMENSIONS" && e.state == "FAILED", events)
end
'''


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-julia", action="store_true")
    args = parser.parse_args(argv)
    selected_near_groups = near_group_controls()
    if not args.run_julia:
        print("independent exact obstruction controls: UNRUN (select --run-julia)")
        return
    specs = []
    for rank in range(1, 8):
        doc = json.loads((ROOT / "rings" / ("rings_rank%d.json" % rank)).read_text())
        specs.extend(L0.based_ring_spec_from_l0_leaf(leaf) for leaf in doc["replay"]["rings"])
    for multiplicity in range(11):
        spec = copy.deepcopy(specs[1])
        x = next(a for a in spec["basis_labels"] if a != spec["unit_label"])
        spec["fusion_coefficients"] = [r for r in spec["fusion_coefficients"]
            if (r["a"], r["b"], r["c"]) != (x, x, x)]
        if multiplicity:
            spec["fusion_coefficients"].append({"a": x, "b": x, "c": x, "n": multiplicity})
        specs.append(spec)
    specs.extend(selected_near_groups)
    specs.append(json.loads((ROOT / "prototype" / "fixtures" / "vec_s3.json").read_text()))
    requests = [request(spec) for spec in specs]
    with tempfile.TemporaryDirectory(prefix="autotqft-obstruction-controls-") as root:
        path = Path(root) / "inputs.json"
        path.write_text(json.dumps(requests))
        for target in PRIMARY.TARGETS:
            print("independent obstruction target started", target, "complete_rings", len(specs), flush=True)
            completed = run(path, target)
            assert completed.returncode == 0, completed.stderr.decode()
            results = json.loads(completed.stdout)
            assert len(results) == len(specs)
            for spec, result in zip(specs, results):
                compare(spec, result, target)
            print("independent obstruction target returned", target, "complete_rings", len(specs), flush=True)
            assert results[-1]["outcome"] == ("NO_CHEAP_OBSTRUCTION" if target == "fusion" else "OBSTRUCTED")
            assert results[-1]["d_number_decision"] is True
            assert results[-1]["commutative_fusion"] is False
        invalid = []
        for multiplicity in (True, 1.0, 0, -1, "1"):
            bad = copy.deepcopy(requests[0]); bad["N"][0][3] = multiplicity
            invalid.append([bad])
        bad = copy.deepcopy(requests[0]); bad["N"].append(bad["N"][0])
        invalid.append([bad])
        bad = copy.deepcopy(requests[0]); bad["N"][0][0] = "absent"
        invalid.append([bad])
        bad = copy.deepcopy(requests[0]); bad["expected_result"] = {"outcome": "NO_CHEAP_OBSTRUCTION"}
        invalid.append([bad])
        invalid.extend([{}, [None], [{**requests[0], "unit": "absent"}]])
        for bad in invalid:
            path.write_text(json.dumps(bad))
            completed = run(path, "fusion")
            assert completed.returncode != 0 and not completed.stdout
        path.write_text("[]")
        assert run(path, "fusion").stdout == b"[]"
        assert run(path, "unknown").returncode != 0
        path.write_text('[{"labels":["1"],"unit":"1","unit":"2","N":[["1","1","1",1]]}]')
        assert run(path, "fusion").returncode != 0
        controls = Path(root) / "controls.jl"
        controls.write_text(NATIVE_CONTROLS)
        completed = subprocess.run(BACKEND.configured_julia_command(
            os.environ, os.fspath(controls), os.fspath(DRIVER), repo=os.fspath(ROOT)),
            cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, check=False)
        assert completed.returncode == 0, completed.stdout.decode()+completed.stderr.decode()
        print(completed.stdout.decode(), end="")
    print("independent exact obstruction controls: PASS all %d complete rings, all three targets, malformed inputs, exact certificates, unresolved/failure and observation controls" % len(specs))


if __name__ == "__main__":
    main()
