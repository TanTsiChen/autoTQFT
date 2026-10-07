"""Whole cyclic matrix consumer and Python/native source-orbit qualification.

Run on a frozen checkout with a fresh external output root. The small Z3
controls are calibration, not discovery. No complete high-rank rerun is hidden
in this test. The old Julia orbit algorithm supplies the comparison values.
"""

import argparse
import copy
import json
from itertools import permutations, product
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.completion import cyclic_near_group as COMPLETION
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.identity import cyclic_near_group as IDENTITY
from autotqft.identity import spine as SPINE
from autotqft.verification import cyclic_near_group as SOURCE_PARENT
from autotqft.backends import category_execution as EXECUTION
from autotqft.verification import category as VERIFY
from autotqft.evidence import category_record as RECORD
from autotqft.realization.category_input import export_category_input
from autotqft.evidence import category as CATEGORY_PROOF


class CompletionCoordinatesTest(unittest.TestCase):
    def test_candidate_paths_belong_to_caller_not_native_checkout(self):
        runtime = SimpleNamespace(command=lambda *args: args)
        with patch.object(COMPLETION, "PROTOTYPE", Path("/unused-checkout/prototype")), \
                patch.object(COMPLETION.JuliaProcessRuntime, "from_environment", return_value=runtime), \
                patch.object(COMPLETION.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run, \
                patch.object(FILES, "read_regular", return_value=b"unverified candidate") as read:
            self.assertEqual(COMPLETION.complete("source.json", "spec.json"), b"unverified candidate")
            args = run.call_args.args[0]
            self.assertEqual(args[1:3], (Path.cwd() / "source.json", Path.cwd() / "spec.json"))
            self.assertEqual(run.call_args.kwargs["cwd"], Path("/unused-checkout"))
            read.assert_called_once_with(Path.cwd() / "spec.json")

    def test_malformed_or_wrong_arithmetic_refuses_before_launch(self):
        with patch.object(COMPLETION.subprocess, "run", side_effect=AssertionError("unexpected process")):
            for raw in (b"", b"[]", b'{"fields":[],"fields":[]}', b'{"fields":[0.1]}', {}):
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    COMPLETION.complete("source", "output", coefficient_home_raw=raw)
            with self.assertRaises(ValueError):
                    COMPLETION.complete("source", "output", coefficient_arithmetic="qqbar",
                                    coefficient_home_raw=b'{"fields":[],"values":[]}')

    def test_exact_coordinate_text_is_forwarded_without_identity_encoding(self):
        runtime = SimpleNamespace(command=lambda *args: args)
        with patch.object(COMPLETION.JuliaProcessRuntime, "from_environment", return_value=runtime), \
                patch.object(COMPLETION.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run, \
                patch.object(FILES, "read_regular", return_value=b"unverified candidate"):
            for raw in (b'{"fields":[],"values":[]}', b'{ "fields": [],\n "values": [] }'):
                COMPLETION.complete("source", "output", coefficient_home_raw=raw)
                self.assertEqual(run.call_args.kwargs["input"], raw)


class SourceSchemaTest(unittest.TestCase):
    """Input-shape controls only; the native owner checks source equations."""

    def test_math_fields_required_research_annotations_optional(self):
        from jsonschema import Draft202012Validator, ValidationError
        from referencing import Registry, Resource

        schemas = COMPLETION.PROTOTYPE / "schemas"
        cyclic = CI.loads_exact_json((schemas /
            "cyclic_near_group_exact_invariants_v1_candidate.schema.json").read_text())
        abelian = CI.loads_exact_json((schemas /
            "abelian_near_group_exact_invariants_v1_candidate.schema.json").read_text())
        registry = Registry().with_resource(cyclic["$id"], Resource.from_contents(cyclic))
        for schema in (cyclic, abelian):
            Draft202012Validator.check_schema(schema)
            validator = Draft202012Validator(schema, registry=registry)
            properties = schema["properties"]["body"]["properties"]
            body = dict(family=properties["family"]["const"],
                equation_profile=properties["equation_profile"]["const"],
                order=1, multiplicity=1, a=[dict(rat=[1, 1])],
                b=[dict(rat=[0, 1])], c=dict(rat=[1, 1]))
            is_abelian = schema is abelian
            if is_abelian:
                body.update(order=4, multiplicity=4, group_orders=[2, 2],
                    pairing=[[dict(rat=[1, 1])] * 4] * 4,
                    a=body["a"] * 4, b=body["b"] * 4)
            else:
                body["pairing_parameter"] = 0
            # Shape validation is not a certificate for these placeholder b values.
            domain = "abelian" if is_abelian else "cyclic"
            source = dict(schema=schema["properties"]["schema"]["const"], body=body,
                artifact_id=f"{domain}-near-group-exact-invariants-sha256-" + "0" * 64)
            validator.validate(source)
            for metadata in ({"proposal_origin": {"producer_kind": "research_method"}},
                    {"source_firewall": {"exact_literature_solution_values_available_to_proposer": True}},
                    dict(authority="untrusted claim", ansatz_key=None, source_branch=None,
                         compiler_input_complete=False, category_coordinate_closure_assertion="claimed",
                         authorities={"category_validity_authority": True})):
                validator.validate(dict(source, body=dict(body, **metadata)))
            for field in schema["properties"]["body"]["required"]:
                incomplete = dict(body)
                del incomplete[field]
                with self.subTest(domain=domain, field=field), self.assertRaises(ValidationError):
                    validator.validate(dict(source, body=incomplete))
            for patch_data in (dict(order=True), dict(multiplicity=0), dict(a=["approximate"]),
                               dict(equation_profile="another theorem"), dict(unknown_math=1)):
                with self.subTest(domain=domain, patch=patch_data), self.assertRaises(ValidationError):
                    validator.validate(dict(source, body=dict(body, **patch_data)))


class SourceIdentityBindingTest(unittest.TestCase):
    def test_only_the_proved_source_can_supply_an_orbit(self):
        source = dict(group_orders=[])
        subject = REFERENCE.build("source-view-control", "spec@v3", b"{}")
        proof = dict(complete_presentation_reference=subject, result_reference={},
                     complete_spec_raw=b'{"labels":[],"unit":"g0","N":[]}')
        with patch.object(CATEGORY_PROOF, "near_group_source", return_value=source) as parent, \
                patch.object(IDENTITY, "source_orbit", return_value={}) as orbit, \
                patch.object(SOURCE_PARENT, "check_cyclic_fusion_structure",
                             side_effect=ValueError("optional coordinates unavailable")):
            result = IDENTITY.inspect_source_parent(proof)
            self.assertEqual(result["source"], source)
            self.assertIsNone(result["invertible_objects"])
            parent.assert_called_once_with(proof)
            orbit.assert_called_once_with(source)
            orbit.reset_mock()
            parent.side_effect = ValueError("no source theorem")
            with self.assertRaises(ValueError):
                IDENTITY.inspect_source_parent(proof)
            orbit.assert_not_called()


class CyclicFusionStructureTest(unittest.TestCase):
    """Synthetic N-only controls; none is a category-verification fixture."""

    def inputs(self, n):
        # Arbitrary labels, with the unit out of first position.
        group = ["object-%d" % i for i in range(n)]
        labels = ["noninvertible", *reversed(group)]
        data = dict(cyclic_orders=[n], label_coordinates={a: [i] for i, a in enumerate(group)})
        rows = []
        for a, b, c in product(labels, repeat=3):
            if a == b == "noninvertible":
                value = n if c == "noninvertible" else 1
            elif "noninvertible" in (a, b):
                value = int(c == "noninvertible")
            else:
                value = int(c == group[(group.index(a) + group.index(b)) % n])
            if value:
                rows.append([a, b, c, value])
        return dict(schema="spec@v3", labels=labels, unit=group[0], N=rows), data

    def check(self, spec, data):
        return SOURCE_PARENT.check_cyclic_fusion_structure(
            spec["labels"], spec["unit"], spec["N"], data, "noninvertible")

    def test_complete_N_with_arbitrary_names_and_dense_independent_controls(self):
        for n in (1, 3, 5, 13):
            spec, data = self.inputs(n)
            check = self.check(spec, data)
            self.assertEqual(check["checked_products"], (n + 1) ** 2)
            self.assertEqual(check["checked_nonzero_rows"], n * n + 3 * n + 1)
            self.assertEqual(check["data"], data)
            self.assertEqual(check["noninvertible_self_multiplicity"], n)
            # This predicate does not consume or certify any F/R data.
            altered = dict(spec, F={"unassessed": {"rat": [37, 1]}}, R={})
            self.assertEqual(self.check(altered, data)["data"], data)
            lookup = {tuple(row[:3]): row[3] for row in spec["N"]}
            zeros = [[*key, 0] for key in product(spec["labels"], repeat=3) if key not in lookup]
            for extra in (zeros[:1], zeros):
                dense = dict(spec, N=list(reversed(spec["N"] + extra)))
                original = copy.deepcopy(dense)
                result = self.check(dense, data)
                self.assertEqual(result, check)
                self.assertEqual(dense, original)

    def test_zero_rows_do_not_hide_malformed_or_duplicate_coordinates(self):
        spec, data = self.inputs(3)
        zero = ["object-0", "object-0", "object-1", 0]
        for extra in ([zero, zero], [zero, [*zero[:3], 1]],
                      [["unknown", *zero[1:]]], [[*zero[:3], False]],
                      [[*zero[:3], 0.0]], [[*zero[:3], -1]], [zero[:3]]):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.check(dict(spec, N=spec["N"] + extra), data)

    def test_missing_extra_duplicate_wrong_multiplicity_and_wrong_group_law(self):
        spec, data = self.inputs(3)
        for mode in ("missing", "extra", "duplicate", "wrong-product", "wrong-rho", "bool", "zero"):
            changed = copy.deepcopy(spec)
            if mode == "missing":
                changed["N"].pop()
            elif mode == "extra":
                changed["N"].append(["object-0", "object-0", "object-1", 1])
            elif mode == "duplicate":
                changed["N"][-1] = list(changed["N"][0])
            else:
                row = next(r for r in changed["N"] if r[:3] == (
                    ["noninvertible"] * 3 if mode == "wrong-rho" else ["object-0"] * 3))
                if mode == "wrong-product":
                    row[2] = "object-1"
                else:
                    row[3] = {"wrong-rho": 2, "bool": True, "zero": 0}[mode]
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.check(changed, data)

    def test_bad_maps_wrong_unit_and_copy_isolation(self):
        spec, data = self.inputs(3)
        for value in ([0], [3], [True], [1.0], [1, 0]):
            changed = copy.deepcopy(data)
            changed["label_coordinates"]["object-1"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.check(spec, changed)
        for orders in ([True], [0], [2], [1, 3], []):
            with self.subTest(orders=orders), self.assertRaises(ValueError):
                self.check(spec, dict(data, cyclic_orders=orders))
        check = self.check(spec, data)
        wrong = copy.deepcopy(spec)
        wrong["unit"] = "object-1"
        with self.assertRaises(ValueError):
            self.check(wrong, data)
        check["data"]["label_coordinates"]["object-1"] = [0]
        self.assertEqual(self.check(spec, data)["data"], data)

    def test_math_has_no_proof_or_serialization_dependency(self):
        spec, data = self.inputs(3)
        renamed = {a: a + "e\u0301" for a in spec["labels"] if a != "noninvertible"}
        renamed["noninvertible"] = "noninvertible"
        spec = dict(labels=[renamed[a] for a in spec["labels"]], unit=renamed[spec["unit"]],
                    N=[[*(renamed[a] for a in row[:3]), row[3]] for row in spec["N"]])
        data["label_coordinates"] = {renamed[a]: x for a, x in data["label_coordinates"].items()}
        expected = self.check(spec, data)
        for options in ({}, dict(indent=2, ensure_ascii=False)):
            self.assertEqual(self.check(CI.loads_source_json(json.dumps(spec, **options).encode()), data), expected)
        program = '''
import json, sys
for name in ("autotqft.verification.closed_object", "autotqft.verification.receipt",
             "autotqft.evidence.category", "autotqft.evidence.category_record",
             "autotqft.search", "autotqft.backends.category_execution",
             "autotqft.backends.julia_process"):
    sys.modules[name] = None
from autotqft.verification.cyclic_near_group import check_cyclic_fusion_structure
spec, data = json.load(sys.stdin)
result = check_cyclic_fusion_structure(spec["labels"], spec["unit"], spec["N"], data, "noninvertible")
assert result["status"] == "passed" and "subject" not in result
'''
        result = subprocess.run([sys.executable, "-B", "-c", program],
            input=json.dumps([spec, data]).encode(), capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_empty_product_is_the_trivial_group(self):
        spec, data = self.inputs(1)
        data = dict(cyclic_orders=[], label_coordinates={spec["unit"]: []})
        self.assertEqual(self.check(spec, data)["noninvertible_self_multiplicity"], 1)


class AbelianSourceOrbitTest(unittest.TestCase):
    """Finite mathematics controls, not synthetic category-validity claims."""

    def test_complete_automorphisms_against_independent_label_and_matrix_enumeration(self):
        actual = set(SPINE.abelian_automorphisms([2, 2]))
        expected = {p for p in permutations(range(4)) if p[0] == 0 and
                    all(p[x ^ y] == (p[x] ^ p[y]) for x, y in product(range(4), repeat=2))}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), 6)
        actual = set(SPINE.abelian_automorphisms([4, 4]))
        expected = {tuple((a*x+b*y) % 4 + 4*((c*x+d*y) % 4) for y in range(4) for x in range(4))
                    for a, b, c, d in product(range(4), repeat=4) if (a*d-b*c) % 2}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), 96)
        self.assertEqual(len(list(SPINE.abelian_automorphisms([2, 4]))), 8)
        self.assertEqual(list(SPINE.abelian_automorphisms([])), [(0,)])

    def test_whole_source_orbit_pulls_pairing_a_and_b_together(self):
        body = dict(group_orders=[2, 2],
            pairing=[[dict(rat=[4*i+j, 1]) for j in range(4)] for i in range(4)],
            a=[dict(rat=[i, 1]) for i in range(4)], b=[dict(rat=[i+4, 1]) for i in range(4)],
            c=dict(rat=[1, 1]))
        reference = IDENTITY.source_orbit(body)
        self.assertEqual(reference["orbit_size"], 6)
        for p in SPINE.abelian_automorphisms([2, 2]):
            pulled = dict(body, a=[body["a"][i] for i in p], b=[body["b"][i] for i in p],
                          pairing=[[body["pairing"][i][j] for j in p] for i in p])
            self.assertEqual(IDENTITY.source_orbit(pulled), reference)
        for change in (dict(group_orders=[4, 4]), dict(group_orders=[True, 4]),
                       dict(group_orders=[2, 3]), dict(group_orders=[4, 2]),
                       dict(pairing=[[0]]), dict(a=[]), dict(b=[])):
            with self.assertRaises(ValueError):
                IDENTITY.source_orbit(dict(body, **change))
        changed = dict(body, c=dict(rat=[-1, 1]))
        self.assertNotEqual(IDENTITY.source_orbit(changed), reference)

    def test_complete_noncyclic_N_and_wrong_cyclic_relabel(self):
        labels = ["x0", "x1", "x2", "x3", "r"]
        rows = [[labels[a], labels[b], labels[a ^ b], 1] for a, b in product(range(4), repeat=2)]
        for a in labels[:4]:
            rows.extend([[a, "r", "r", 1], ["r", a, "r", 1], ["r", "r", a, 1]])
        rows.append(["r", "r", "r", 4])
        data = dict(cyclic_orders=[2, 2], label_coordinates={a: [i % 2, i // 2]
                    for i, a in enumerate(labels[:4])})
        check = SOURCE_PARENT.check_cyclic_fusion_structure(labels, "x0", rows, data, "r")
        self.assertEqual((check["checked_products"], check["checked_nonzero_rows"]), (25, 29))
        self.assertEqual(check["predicate"], "complete_N_equals_abelian_near_group_n_equals_order")
        with self.assertRaises(ValueError):
            SOURCE_PARENT.check_cyclic_fusion_structure(labels, "x0", rows,
                dict(cyclic_orders=[4], label_coordinates={a: [i] for i, a in enumerate(labels[:4])}), "r")


REFERENCE_PROGRAM = r'''
repo, output = ARGS
include(joinpath(repo, "prototype/jl/src/Verify.jl"))
using .Verify: SpecIO, CoefficientFields
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupCuntzCategory.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupInvariantTarget.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupInvariantArtifact.jl"))
include(joinpath(repo, "prototype/jl/src/CyclicNearGroupCorollary5Equivalence.jl"))
C = CyclicNearGroupCuntzCategory
A = CyclicNearGroupInvariantArtifact
O = CyclicNearGroupCorollary5Equivalence
primary = C.z3_plus_3_invariants()
conjugate = C.z3_plus_3_invariants(conjugate_system=true)
indices = [1,3,2]
pulled = merge(primary, (pairing=primary.pairing[indices,indices],
    a=primary.a[indices], b=primary.b[indices], source_branch="automorphism-control"))
delta = (C.Q(1) + sqrt(C.Q(5))) / 2
trivial = (order=1, multiplicity=1, delta=delta, pairing=reshape([C.Q(1)],1,1),
    a=[C.Q(1)], b=[-inv(delta)], c=C.Q(1))
for (name, invs, p) in [("primary",primary,1), ("pulled",pulled,1),
        ("conjugate",conjugate,2), ("trivial",trivial,0)]
    document = A.build_exact_invariant_artifact(invs; pairing_parameter=p)
    orbit = O.canonical_exact_invariant_orbit(document)
    encoded = Dict("canonical_tuple"=>orbit.canonical_tuple,
        "canonical_sha256"=>orbit.canonical_sha256,
        "automorphism_denominator"=>orbit.automorphism_denominator,
        "orbit_size"=>orbit.orbit_size)
    for (suffix,value) in [("source",document),("orbit",encoded)]
        open(joinpath(output,name*"."*suffix*".json"),"w") do io
            print(io,Verify.SpecIO.canonical_json(value))
        end
    end
    name=="pulled" && continue
    home=A.validate_exact_invariant_artifact(document;
        coefficient_arithmetic=:relative_field).coefficient_home
    wire=Verify.CoefficientFields.coefficient_home_coordinates(home;
        encode_scalar=Verify.Exact.serialize_qqbar)
    open(joinpath(output,name*".coordinates.json"),"w") do io
        print(io,Verify.SpecIO.canonical_json(wire))
    end
    name=="primary" || continue
    reopened=Verify.CoefficientFields.coefficient_home_from_coordinates(wire;
        decode_scalar=Verify.SpecIO.rebuild_exact,
        progress=(args...;kwargs...)->error("coordinate observer failure"))
    @assert Verify.CoefficientFields.coefficient_home_coordinates(reopened;
        encode_scalar=Verify.Exact.serialize_qqbar)==wire
    @assert A.validate_exact_invariant_artifact(document;
        coefficient_arithmetic=:relative_field,proposed_coefficient_home=reopened,
        progress=e->error("source observer failure")).document==document
    changed=copy(invs.b);changed[2]+=1
    bad=A.encode_exact_invariant_artifact(merge(invs,(b=changed,));
        pairing_parameter=p,ansatz_key="bad-source",producer_kind="exact_solver",
        producer_ruleset="matching-coordinate-mutation-control")
    coordinates=copy(home.val2field)
    coordinates[changed[2]]=home.val2field[invs.b[2]]+1
    coordinates[conj(changed[2])]=home.val2field[conj(invs.b[2])]+1
    proposed=Verify.CoefficientFields.CoefficientHome(home.route,home.field,
        home.embedding_root,coordinates,nothing)
    bad_wire=Verify.CoefficientFields.coefficient_home_coordinates(proposed;
        encode_scalar=Verify.Exact.serialize_qqbar)
    for (suffix,value) in [("bad-source",bad),("bad-coordinates",bad_wire)]
        open(joinpath(output,name*"."*suffix*".json"),"w") do io
            print(io,Verify.SpecIO.canonical_json(value))
        end
    end
end
'''


COMPLETENESS_PROGRAM = r'''
using JSON, Test
include(joinpath(ARGS[1], "prototype/jl/src/Verify.jl"))
document = JSON.parsefile(ARGS[2])
@test (length(document["N"]),length(document["F"]),length(document["R"])) == (19,263,0)
# An explicit zero is still a required coordinate, not sparse absence.
zero_key = first(k for (k,v) in document["F"] if v == Dict("rat"=>Any[0,1]))
missing = deepcopy(document)
delete!(missing["F"],zero_key)
empty_fusion = deepcopy(document)
empty!(empty_fusion["N"]); empty!(empty_fusion["F"])
mktempdir() do output
    for (name,changed) in (("missing-zero",missing),("empty-fusion",empty_fusion))
        path = joinpath(output,name*".json")
        open(path,"w") do io; print(io,Verify.SpecIO.canonical_json(changed)); end
        outcome = first(Verify.verify_fusion_category_v2(path))
        @test outcome != :PROVED
        name == "missing-zero" && @test outcome == :INPUT_INCOMPLETE
    end
end
println("COMPLETE_CYCLIC_INPUT_CONTROLS_PASS")
'''


def must_fail(callback):
    try:
        callback()
    except (ValueError, OSError, RuntimeError):
        return
    raise AssertionError("expected rejection")


def construct_and_prove(source_path, root, environment):
    """Exercise the ordinary construction, verification and retention owners."""
    root = Path(root)
    root.mkdir(exist_ok=False)
    mathematical_source = root / "source.json"
    FILES.write_bytes_new(mathematical_source, CI.source_bytes(
        CATEGORY_PROOF.source_coordinates(CI.loads_source_json(FILES.read_regular(source_path)))))
    raw = COMPLETION.complete(mathematical_source, root / "spec.json", environment=environment)
    proof = EXECUTION.verify_record(raw, braided=False,
        near_group_source=FILES.read_regular(mathematical_source), environment=environment)
    assert proof.outcome == "PROVED", proof.body["checks"]
    (root / "verification").mkdir()
    return RECORD.retain(proof, root / "verification" / RECORD.FILE)



def source_theorem_controls(root, environment):
    """Actual public theorem proofs, nonresults and algebra-free original reads."""
    from autotqft.realization.category_input import export_category_input
    root = Path(root)
    source_raw = (root / "primary" / "source.json").read_bytes()
    spec_raw = (root / "primary" / "spec.json").read_bytes()
    coordinates = (root / "primary.coordinates.json").read_bytes()
    spec = CI.loads_canonical_document(spec_raw)
    zero_key = next(k for k, v in spec["F"].items() if v == {"rat": [0, 1]})
    wrong = copy.deepcopy(spec)
    wrong["F"][zero_key] = {"rat": [1, 1]}
    missing = copy.deepcopy(spec)
    del missing["F"][zero_key]
    unit = copy.deepcopy(spec)
    unit["F"]["|".join([spec["unit"]] * 6 + ["1"] * 4)] = {"rat": [2, 1]}
    source_bad = CI.source_bytes(CATEGORY_PROOF.source_coordinates(
        CI.loads_source_json((root / "primary.bad-source.json").read_bytes())))
    cases = (("positive", spec_raw, source_raw, "PROVED"),
             ("ordinary", spec_raw, None, "PROVED"),
             ("wrong-F", CI.canonical_bytes(wrong), source_raw, "UNRESOLVED"),
             ("missing", CI.canonical_bytes(missing), source_raw, "INPUT_INCOMPLETE"),
             ("unit", CI.canonical_bytes(unit), source_raw, "INPUT_INVALID"),
             ("source", spec_raw, source_bad, "UNRESOLVED"))
    results = []
    for name, raw, source, outcome in cases:
        execution = EXECUTION.verify_record(raw, braided=False, environment=environment,
            near_group_source=source,
            coefficient_coordinates=coordinates if name == "positive" else None)
        assert execution.outcome == outcome, (name, execution.body["checks"])
        assert execution.witnesses.get("near_group_source") == source
        target = root / ("source-proof-" + name)
        target.mkdir()
        RECORD.retain(execution, target / RECORD.FILE)
        results.append((target, execution))
    before = {path: path.read_bytes() for target, _ in results
              for path in target.rglob("*") if path.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("algebra on original read")):
        for target, execution in results:
            reopened = RECORD.reopen(target / RECORD.FILE)
            assert reopened.raw == execution.raw
            if target.name == "source-proof-positive":
                assert CATEGORY_PROOF.near_group_source(CATEGORY_PROOF.read(target)) == \
                    CATEGORY_PROOF.source_coordinates(CI.loads_canonical_document(source_raw))
            else:
                must_fail(lambda: CATEGORY_PROOF.near_group_source(CATEGORY_PROOF.read(target)))
        for target, _ in results:
            if target.name in {"source-proof-positive", "source-proof-ordinary"}:
                received = export_category_input(target)
                assert received["complete_presentation"] == spec
                assert received["identity_status"] == "not_computed"
            else:
                must_fail(lambda: export_category_input(target))
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert (root / "primary" / "source.json").read_bytes() == source_raw
    assert (root / "primary" / "spec.json").read_bytes() == spec_raw
    with patch("subprocess.Popen", side_effect=AssertionError("launch")):
        refused = VERIFY.verify(spec_raw, braided=False,
            near_group_source=source_raw, splitting_basis=b"{}")
    assert refused.outcome == "UNSUPPORTED"
    assert refused.checks[-1]["stage"] == "intake"
    print("PUBLIC_SOURCE_THEOREM_AND_NONRESULT_CONTROLS_PASS", flush=True)


def source_method_controls(root, *, output=None):
    """A confined scripted method uses the actual intake/proof/feedback chain.

    Reuse the full Z3 control prepared above; this is interface qualification,
    not another construction, an LLM experiment or evidence of discovery.
    """
    import base64
    from autotqft import dshworker as WORKER
    from autotqft.realization.category_input import export_category_input
    from autotqft.search.presented import FUSION
    from autotqft.search.programs import validate as VALIDATE
    root = Path(root)
    spec = CI.loads_canonical_document((root / "primary" / "spec.json").read_bytes())
    source = CATEGORY_PROOF.source_coordinates(CI.loads_canonical_document(
        (root / "primary.source.json").read_bytes()))
    coordinates = CI.loads_canonical_document((root / "primary.coordinates.json").read_bytes())
    bad_source = CATEGORY_PROOF.source_coordinates(CI.loads_canonical_document(
        (root / "primary.bad-source.json").read_bytes()))
    conjugate = dict(near_group_source=CATEGORY_PROOF.source_coordinates(
        CI.loads_canonical_document((root / "conjugate.source.json").read_bytes())),
        coefficient_coordinates=CI.loads_canonical_document((root / "conjugate.coordinates.json").read_bytes()))
    program = ("import json\ndef construct(p):\n    value = " + repr(dict(near_group_source=source,
               coefficient_coordinates=coordinates)) + "\n    if p['kind'] == 'conjugate':\n"
               "        value = " + repr(conjugate) + "\n"
               "    with open('conjugate.json' if p['kind'] == 'conjugate' else 'primary.json') as f:\n"
               "        value['spec'] = json.load(f)['spec']\n    if p['kind'] == 'bad':\n"
               "        value['near_group_source'] = " + repr(bad_source) + "\n"
               "        del value['coefficient_coordinates']\n    return value\n")
    statement = dict(subject="Complete normal-gauge Z3 near-group N/F with optional exact source evidence",
        assumptions=["The input is one complete supplied matrix presentation in the construction gauge."],
        theorem_dependencies=["Qualified finite-abelian near-group source reconstruction theorem"],
        input_domain=dict(description="Conjugate, repeated and false-source controls", parameter_schema={
            "type": "object", "required": ["kind"], "additionalProperties": False,
            "properties": {"kind": {"enum": ["primary", "conjugate", "bad"]}}}),
        output_profile=FUSION.PRESENTATION_PROFILE, max_rank=4,
        intended_benefit="Use existing method intake and feedback for complete source-theorem proofs.")
    worker = WORKER.Worker(root / "source-method" if output is None else output, "method-development")
    def call(verb, **parameters):
        return worker.dispatch("method-development." + verb, parameters)
    call("propose_method", name="source-proof", statement=statement, python_source=program,
         rationale="Qualify source-witness intake without giving a method validity authority.")
    inputs = {name + ".json": RECORD.reference(RECORD.reopen(
        root / name / "verification" / RECORD.FILE))["artifact_id"] for name in ("primary", "conjugate")}
    with patch.dict(os.environ, AUTOTQFT_RETAINED_ROOTS=os.pathsep.join(
            str(root / name) for name in ("primary", "conjugate"))):
        run = call("run_method", name="source-proof", slots=4, input_files=inputs,
                   parameters=[{"kind": kind} for kind in ("primary", "conjugate", "primary", "bad")])
    assert [row["classification"] for row in run["experiments"]] == ["candidate_written"] * 4
    validations = [call("validate", candidate_record_id=row["candidate_record_id"])
                   for row in run["candidates"]]
    assert [row["verification_outcome"] for row in validations] == ["PROVED"] * 3 + ["UNRESOLVED"]
    assert [row["outcome"] for row in validations] == ["verifier_positive"] * 3 + ["unresolved"]
    assert all(row["identity"]["status"] == "not_computed" for row in validations)
    assert all(row["retained_root"] for row in validations[:3]) and validations[3]["retained_root"] is None
    proof_roots = {worker.run_root / row[key] for row in validations
                   for key in ("retained_root", "complete_verification_root") if row[key]}
    before = {path: path.read_bytes() for proof_root in proof_roots
              for path in proof_root.rglob("*") if path.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("algebra on method result read")):
        feedback = call("feedback", name="source-proof")
        assert [row["outcome_class"] for row in feedback["experiments"]] == [
            "complete_verified_identity_unresolved"] * 3 + ["unresolved"]
        keys = [row["candidate_record_id"] for row in run["candidates"]]
        selection = dict(candidate_record_ids=keys[:3], categorical_profile="fusion_category")
        assert call("feedback", name="source-proof", selected_partition=selection)["selected_partition"]["status"] == "PAIR_REQUIRED"
        selection["identity_method"] = "near_group_source"
        view = call("feedback", name="source-proof", selected_partition=selection)["selected_partition"]
        assert view["status"] == "COMPLETE" and sorted(map(len, view["classes"])) == [1, 2]
        assert view["source_theorem_partition"]["plan"]["selected_member_count"] == 2
        assert not view["global_identity_computed"] and not view["novelty_assessed"]
        assert not worker.ledger.get("matrix_comparisons")
        assert call("feedback", name="source-proof", selected_partition=dict(
            selection, candidate_record_ids=keys[2::-1]))["selected_partition"] == view
        identical = call("feedback", name="source-proof", selected_partition=dict(
            selection, candidate_record_ids=[keys[0], keys[2]]))["selected_partition"]
        assert identical["status"] == "COMPLETE" and identical["source_theorem_partition"] is None
        for bad in (dict(selection, candidate_record_ids=keys), dict(selection, identity_method="unqualified"),
                    dict(selection, categorical_profile="braided_fusion_category")):
            try:
                call("feedback", name="source-proof", selected_partition=bad)
            except WORKER.WorkerRefused as exc:
                assert exc.cls == "invalid_request"
            else:
                raise AssertionError("invalid source partition accepted")
        # Test only the join: even a complete theorem graph cannot suppress a
        # contradictory recorded pair. No synthetic comparison is persisted.
        read_root, ledger, parent = VALIDATE._matrix_read_context(worker.run_root)
        ledger = dict(ledger, matrix_comparisons=[dict(ordinal=i, categorical_profile="fusion_category",
            endpoints=[dict(candidate_record_id=key) for key in keys[:2]], outcome="DISTINCT") for i in (1, 2)])
        with patch.object(VALIDATE, "_matrix_read_context", return_value=(read_root, ledger, parent)), \
             patch.object(VALIDATE, "_read_matrix_comparison", side_effect=[
                 {"outcome": "DISTINCT"}, {"outcome": "EQUIVALENT"}]) as reads:
            must_fail(lambda: VALIDATE.read_matrix_partition(worker.run_root, **selection))
            assert reads.call_count == 2
        for index, row in enumerate(validations):
            proof = RECORD.reopen(worker.run_root / row["complete_verification_root"] / RECORD.FILE)
            proof_source = (source, conjugate["near_group_source"], source, bad_source)[index]
            assert proof.witnesses["near_group_source"] == CI.source_bytes(proof_source)
            assert proof.outcome == row["verification_outcome"]
        received = export_category_input(worker.run_root / validations[0]["retained_root"])
        assert received["complete_presentation"] == spec
        assert received["identity_status"] == "not_computed"
        positive = RECORD.reopen(worker.run_root / validations[0]["complete_verification_root"] / RECORD.FILE)
        for changed_source in (None, bad_source):
            changed = CI.loads_source_json(positive.raw)
            if changed_source is None:
                changed["body"]["witnesses"].pop("near_group_source")
            else:
                changed["body"]["witnesses"]["near_group_source"] = base64.b64encode(
                    CI.source_bytes(changed_source)).decode("ascii")
            must_fail(lambda: RECORD.CategoryRecord.load(CI.source_bytes(changed)))
    assert all(path.read_bytes() == raw for path, raw in before.items())
    print("GENERATED_METHOD_SOURCE_PROOF_AND_FEEDBACK_PASS", flush=True)


def source_braiding_controls(root, environment, *, output=None):
    """The source theorem proves only N/F; R still needs the ordinary checks."""
    from autotqft.search.programs.method_development.kit import root_of_unity
    root = Path(root)
    source = (root / "trivial" / "source.json").read_bytes()
    spec = CI.loads_canonical_document((root / "trivial" / "spec.json").read_bytes())
    rho, = [label for label in spec["labels"] if label != spec["unit"]]
    spec["R"] = {"|".join((rho, rho, output, "1", "1")): root_of_unity(10, exponent)
                 for output, exponent in ((spec["unit"], 6), (rho, 3))}
    for mode in ("positive", "wrong-R"):
        if mode == "wrong-R":
            spec["R"] = {key: {"rat": [1, 1]} for key in spec["R"]}
        raw = CI.canonical_bytes(spec)
        proof = EXECUTION.verify_record(raw, braided=True, environment=environment, near_group_source=source)
        fusion, braiding = proof.body["checks"][1:]
        assert fusion["stage"] == "fusion" and fusion["outcome"] == "PROVED"
        assert "source theorem" in fusion["detail"]
        assert proof.outcome == ("PROVED" if mode == "positive" else "DISPROVED")
        assert braiding["stage"] == "braiding" and "hex" in braiding["detail"]
        target = (root if output is None else Path(output)) / ("source-braided-" + mode)
        target.mkdir()
        RECORD.retain(proof, target / RECORD.FILE)
        with patch("subprocess.Popen", side_effect=AssertionError("algebra on braided read")):
            assert RECORD.reopen(target / RECORD.FILE).raw == proof.raw


    print("SOURCE_THEOREM_DOES_NOT_REPLACE_BRAIDING_CHECKS_PASS", flush=True)


def qualify_noncyclic_control(root, environment):
    """One actual complete public V4+4 consumer, including retained reads."""
    root = Path(root)
    root.mkdir(exist_ok=False)
    program = r'''
repo, output = ARGS
include(joinpath(repo,"prototype/jl/src/SpecIO.jl"))
include(joinpath(repo,"prototype/jl/src/CoefficientFields.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupCuntzCategory.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupInvariantTarget.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupInvariantArtifact.jl"))
C, A = CyclicNearGroupCuntzCategory, CyclicNearGroupInvariantArtifact
Q=C.Q; i=sqrt(Q(-1)); r=sqrt(Q(2)); coords=vec(collect(Iterators.product(0:1,0:1)))
invs=(order=4,multiplicity=4,group_orders=(2,2),delta=2+2r,
    pairing=[Q(-1)^sum(x.*y) for x in coords,y in coords],
    a=[i^(-x[1]^2-x[2]^2+2x[2]) for x in coords],
    b=[-inv(2+2r),(-1-i)/(2r),(-1+i)/(2r),Q(1)/2],c=Q(1),source_branch="V4-public-control")
firewall=Dict("exact_literature_solution_values_available_to_proposer"=>true)
document=A.build_exact_invariant_artifact(invs;ansatz_key="V4-control",
    producer_kind="deterministic_constructor",producer_ruleset="complete-public-control",
    source_firewall=firewall)
A.write_exact_invariant_artifact(joinpath(output,"source.json"),document)
'''
    subprocess.run(JuliaProcessRuntime.from_environment(environment).command(
        "-e", program, COMPLETION.PROTOTYPE.parent, root), env=environment, check=True)
    # Resolve the existing exact-number contract locally, never over the network.
    from jsonschema import Draft202012Validator
    from referencing import Registry, Resource
    schemas = COMPLETION.PROTOTYPE / "schemas"
    schema = CI.loads_exact_json((schemas / "abelian_near_group_exact_invariants_v1_candidate.schema.json").read_text())
    cyclic_schema = CI.loads_exact_json((schemas / "cyclic_near_group_exact_invariants_v1_candidate.schema.json").read_text())
    registry = Registry().with_resource(cyclic_schema["$id"], Resource.from_contents(cyclic_schema))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, registry=registry).validate(
        CI.loads_canonical_document((root / "source.json").read_bytes()))
    proof = construct_and_prove(root / "source.json", root / "result", environment)
    original = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("recorded theorem read")):
        reopened = RECORD.reopen(root / "result" / "verification" / RECORD.FILE)
        parent = CATEGORY_PROOF.read(root / "result" / "verification")
        result = IDENTITY.inspect_source_parent(parent)
        received = export_category_input(root / "result" / "verification")
        assert reopened.raw == proof.raw
        assert result["source"] == CATEGORY_PROOF.source_coordinates(
            CI.loads_canonical_document((root / "source.json").read_bytes()))
        assert result["source_orbit"]["automorphism_denominator"] == 6
        assert result["invertible_objects"]["data"]["cyclic_orders"] == [2, 2]
        assert received["presentation_summary"]["completeness"] == "complete_N_F"
        assert received["identity_status"] == "not_computed"
        counts = {key: len(received["complete_presentation"][key]) for key in ("N", "F", "R")}
        assert counts == dict(N=29, F=698, R=0)
        isolated = IDENTITY.inspect_source_parent(parent)
        isolated["invertible_objects"]["data"]["cyclic_orders"][0] = 99
        assert IDENTITY.inspect_source_parent(parent) == result
    assert all(p.read_bytes() == raw for p, raw in original.items())
    print("COMPLETE_NONCYCLIC_PUBLIC_CONSUMER_PASS", counts, flush=True)
    return result


def selected_partition_controls(inputs, root):
    """Consume original complete theorem parents without new algebra."""
    with patch("subprocess.Popen", side_effect=AssertionError("partition launched algebra")), \
            patch.object(EXECUTION, "_sources", side_effect=AssertionError("current code")):
        parents = [CATEGORY_PROOF.read(path) for _, path in inputs]
        for bad in (parents[:1], parents+parents[:1]):
            must_fail(lambda: IDENTITY.selected_category_partition(bad))
        result = IDENTITY.selected_category_partition(parents)
        assert IDENTITY.selected_category_partition(reversed(parents)) == result
        for (source_raw, path), parent in zip(inputs, parents):
            assert CATEGORY_PROOF.near_group_source(parent) == \
                CATEGORY_PROOF.source_coordinates(CI.loads_canonical_document(source_raw))
            # One original record owns the input, source witness and full checks.
            # Altering any of them cannot inherit that record's proof binding.
            original = (path / RECORD.FILE).read_bytes()
            read_regular = RECORD.FILES.read_regular
            for field in ("input", "witnesses", "checks"):
                changed = CI.loads_source_json(original, allow_float=True)
                changed["body"][field] = None
                def altered(candidate, *args, **kwargs):
                    if Path(candidate) == path / RECORD.FILE:
                        return CI.source_bytes(changed)
                    return read_regular(candidate, *args, **kwargs)
                with patch.object(RECORD.FILES, "read_regular", side_effect=altered):
                    must_fail(lambda: CATEGORY_PROOF.read(path))
            assert (path / RECORD.FILE).read_bytes() == original
    assert result["plan"]["status"] == "COMPLETE"
    assert result["plan"]["selected_member_count"] == 2
    assert sorted(map(len,result["plan"]["classes"])) == [1,1]
    assert len(result["pair_facts"]) == 1 and result["pair_facts"][0][2] == "DISTINCT"
    assert result["mathematical_ruleset"] == "complex-linear-fusion-equivalence@v1"
    assert result["selected_scope_only"] is True
    path = root / "selected-partition.json"
    FILES.write_bytes_new(path, CI.canonical_bytes(result))
    assert CI.canonical_bytes(IDENTITY.selected_category_partition(parents)) == path.read_bytes()
    print("COMPLETE_SELECTED_SOURCE_PARTITION_PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument("--reference-repo", default=str(COMPLETION.PROTOTYPE.parent))
    args = parser.parse_args()
    root = Path(args.output).resolve()
    root.mkdir(exist_ok=False)
    env = dict(os.environ)
    subprocess.run(JuliaProcessRuntime.from_environment(env).command(
        "-e", REFERENCE_PROGRAM, args.reference_repo, root), env=env, check=True)
    orbits = {}
    for name in ("primary", "pulled", "conjugate", "trivial"):
        source = CI.loads_canonical_document((root / (name + ".source.json")).read_bytes())
        expected = CI.loads_canonical_document((root / (name + ".orbit.json")).read_bytes())
        orbits[name] = IDENTITY.source_orbit(CATEGORY_PROOF.source_coordinates(source))
        expected_tuple = CATEGORY_PROOF.source_coordinates(dict(body=expected["canonical_tuple"]))
        assert orbits[name] == dict(canonical_tuple=expected_tuple,
            automorphism_denominator=expected["automorphism_denominator"], orbit_size=expected["orbit_size"])
        source["body"]["b"].pop()
        must_fail(lambda: IDENTITY.source_orbit(CATEGORY_PROOF.source_coordinates(source)))
    assert orbits["primary"] == orbits["pulled"]
    assert orbits["primary"]["canonical_tuple"] != orbits["conjugate"]["canonical_tuple"]
    partition_inputs = []
    for name in ("trivial", "primary", "conjugate"):
        execution = construct_and_prove(root / (name + ".source.json"), root / name, env)
        spec_raw = (root / name / "spec.json").read_bytes()
        spec = CI.loads_canonical_document(spec_raw)
        assert tuple(len(spec[key]) for key in ("N", "F", "R")) == (
            (5, 5, 0) if name == "trivial" else (19, 263, 0))
        coordinate_raw = (root / (name + ".coordinates.json")).read_bytes()
        transported = root / (name + ".coordinate-spec.json")
        assert COMPLETION.complete(root / name / "source.json", transported,
            coefficient_home_raw=coordinate_raw, environment=env) == spec_raw
        assert transported.read_bytes() == spec_raw
        assert (root / (name + ".coordinates.json")).read_bytes() == coordinate_raw
        source_raw = (root / (name + ".source.json")).read_bytes()
        before = {p: p.read_bytes() for p in (root / name).rglob("*") if p.is_file()}
        with patch.object(EXECUTION, "_sources", side_effect=AssertionError("current source")), \
                patch("subprocess.Popen", side_effect=AssertionError("process on retained read")):
            reopened = RECORD.reopen(root / name / "verification" / RECORD.FILE)
            assert reopened.raw == execution.raw
            result = IDENTITY.inspect_source_parent(CATEGORY_PROOF.read(root / name / "verification"))
            assert result["source_orbit"] == orbits[name]
            assert result["source"] == CATEGORY_PROOF.source_coordinates(CI.loads_canonical_document(source_raw))
            assert result["subject"] == RECORD.input_reference(execution)
            assert result["parent_proof"] == RECORD.reference(execution)
            assert reopened.input_bytes == spec_raw
            received = export_category_input(root / name / "verification")
            assert received["complete_presentation"] == spec
            assert received["presentation_summary"]["completeness"] == "complete_N_F"
            assert received["identity_status"] == "not_computed"
            structure = result["invertible_objects"]
            assert structure["role"] == "invertible_objects"
            assert len(structure["data"]["label_coordinates"]) == len(spec["labels"]) - 1
            assert "rho" not in structure["data"]["label_coordinates"]
            assert structure["checks"][0]["subject"] == result["subject"]
            assert structure["checks"][0]["checked_nonzero_rows"] == len(spec["N"])
        assert all(p.read_bytes() == raw for p, raw in before.items())
        if name != "trivial":
            partition_inputs.append((source_raw, root / name / "verification"))
        print("COMPLETE_MATRIX_AND_REOPEN_PASS", name, flush=True)
    selected_partition_controls(partition_inputs, root)
    coordinates = CI.loads_canonical_document((root / "primary.coordinates.json").read_bytes())
    for mode in ("unknown-key", "missing-images", "wrong-field", "wrong-image", "bad-source"):
        changed = copy.deepcopy(coordinates)
        source_path = root / "primary" / "source.json"
        if mode == "unknown-key":
            changed["accepted"] = True
        elif mode == "missing-images":
            changed["values"] = []
        elif mode == "wrong-field":
            changed["fields"][0]["root"] = {"rat": [0, 1]}
        elif mode == "wrong-image":
            first, second = next((i,j) for i in range(len(changed["values"]))
                for j in range(i+1,len(changed["values"]))
                if changed["values"][i][1] != changed["values"][j][1])
            changed["values"][first][1] = changed["values"][second][1]
        else:
            source_path = root / "primary.bad-mathematics.json"
            FILES.write_bytes_new(source_path, CI.source_bytes(CATEGORY_PROOF.source_coordinates(
                CI.loads_source_json((root / "primary.bad-source.json").read_bytes()))))
            changed = CI.loads_canonical_document((root / "primary.bad-coordinates.json").read_bytes())
        rejected = root / (mode + ".must-not-exist.json")
        failures = []
        actual_run = subprocess.run
        def capture_failure(*arguments, **options):
            options["stderr"] = subprocess.PIPE
            result = actual_run(*arguments, **options)
            failures.append(result.stderr)
            return result
        with patch.object(COMPLETION.subprocess, "run", side_effect=capture_failure):
            must_fail(lambda: COMPLETION.complete(source_path, rejected,
                coefficient_home_raw=CI.canonical_bytes(changed), environment=env))
        FILES.write_bytes_new(root / (mode + ".stderr.log"), b"".join(failures))
        if mode == "bad-source":
            assert b"FOURIER" in b"".join(failures)
        assert not rejected.exists()
    print("COMPLETE_COORDINATE_TRANSPORT_AND_SOURCE_REFUSAL_PASS", flush=True)
    source_theorem_controls(root, env)
    source_method_controls(root)
    source_braiding_controls(root, env)
    subprocess.run(JuliaProcessRuntime.from_environment(env).command(
        "-e", COMPLETENESS_PROGRAM, COMPLETION.PROTOTYPE.parent,
        root / "primary" / "spec.json"), env=env, check=True)
    qualify_noncyclic_control(root / "noncyclic", env)
    print("cyclic_near_group_test: full N/F, independent orbit, ordinary proof, source binding and no-algebra reads PASS")


if __name__ == "__main__":
    main()
