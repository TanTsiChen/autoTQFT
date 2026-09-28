"""Whole cyclic matrix consumer and Python/native source-orbit qualification.

Run on a frozen checkout with a fresh external output root. The small Z3
controls are calibration, not discovery. No complete high-rank rerun is hidden
in this test. The old Julia orbit algorithm supplies the comparison values.
"""

import argparse
import copy
import hashlib
from itertools import permutations, product
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.completion import cyclic_near_group as COMPLETION
from autotqft.evidence import cyclic_near_group as EVIDENCE, exact_json as CI, files as FILES
from autotqft.identity.cyclic_near_group import canonical_source_orbit
from autotqft.identity import spine as SPINE
from autotqft.verification import cyclic_near_group as SOURCE_PARENT


class CompletionCoordinatesTest(unittest.TestCase):
    def test_noncanonical_or_wrong_arithmetic_refuses_before_launch(self):
        with patch.object(COMPLETION.subprocess, "run", side_effect=AssertionError("unexpected process")):
            for raw in (b"", b"[]", b'{"fields":[],"fields":[]}', b'{ "fields":[]}', {}):
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    COMPLETION.complete("source", "output", coefficient_home_raw=raw)
            with self.assertRaises(ValueError):
                COMPLETION.complete("source", "output", coefficient_arithmetic="qqbar",
                                    coefficient_home_raw=b'{"fields":[],"values":[]}')


class SourceIdentityBindingTest(unittest.TestCase):
    def test_only_the_proved_source_can_supply_an_orbit(self):
        source = dict(schema=COMPLETION.SOURCE_SCHEMA, artifact_id="source")
        raw = CI.canonical_bytes(source)
        spec_raw = b'{}'
        subject = EVIDENCE.REFERENCE.build("closed-presentation-sha256-" +
            hashlib.sha256(spec_raw).hexdigest(), "spec@v3", spec_raw)
        proof = SimpleNamespace(receipt=dict(receipt_id="proof", body=dict(subject=subject,
            proposition_profile="fusion-category-validity@v1", outcome="PROVED")),
            artifact_bytes=lambda key: spec_raw)
        generation = dict(schema=COMPLETION.GENERATION_SCHEMA)
        with patch.object(COMPLETION, "validate_generation", return_value=source), \
                patch.object(SOURCE_PARENT, "source_theorem_parent", return_value=source) as parent, \
                patch.object(EVIDENCE, "canonical_source_orbit", return_value={}) as orbit:
            EVIDENCE._identity(raw, spec_raw, generation, proof)
            parent.assert_called_once_with(proof)
            orbit.assert_called_once_with(source)
            orbit.reset_mock()
            for checked in (dict(source, artifact_id="other"), ValueError("no source theorem")):
                parent.side_effect = checked if isinstance(checked, Exception) else None
                parent.return_value = checked
                with self.subTest(checked=checked), self.assertRaises(ValueError):
                    EVIDENCE._identity(raw, spec_raw, generation, proof)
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

    def check(self, spec, data, *, subject=None):
        raw = CI.canonical_bytes(spec)
        subject = subject or EVIDENCE.REFERENCE.build("fusion-structure-control", "spec@v3", raw)
        return SOURCE_PARENT.check_cyclic_fusion_structure(raw, subject, data, "noninvertible")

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
                self.assertEqual(dict(result, subject=check["subject"]), check)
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

    def test_bad_maps_changed_subject_and_copy_isolation(self):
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
            self.check(wrong, data, subject=check["subject"])
        check["data"]["label_coordinates"]["object-1"] = [0]
        self.assertEqual(self.check(spec, data)["data"], data)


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
        body = dict(order=4, multiplicity=4, group_orders=[2, 2],
            family="finite_abelian_near_group_n_equals_order",
            equation_profile="evans_gannon_finite_abelian_n_equals_order@v1",
            pairing=[[dict(rat=[4*i+j, 1]) for j in range(4)] for i in range(4)],
            a=[dict(rat=[i, 1]) for i in range(4)], b=[dict(rat=[i+4, 1]) for i in range(4)],
            c=dict(rat=[1, 1]))
        def source(b):
            return dict(schema=COMPLETION.ABELIAN_SOURCE_SCHEMA, body=b,
                artifact_id="abelian-near-group-exact-invariants-sha256-" + hashlib.sha256(
                    b"autoTQFT\0abelian-near-group-exact-invariants@v1\0" + CI.canonical_bytes(b)).hexdigest())
        reference = canonical_source_orbit(source(body))
        self.assertEqual(reference["orbit_size"], 6)
        for p in SPINE.abelian_automorphisms([2, 2]):
            pulled = dict(body, a=[body["a"][i] for i in p], b=[body["b"][i] for i in p],
                          pairing=[[body["pairing"][i][j] for j in p] for i in p])
            self.assertEqual(canonical_source_orbit(source(pulled)), reference)
        for change in (dict(group_orders=[4, 4]), dict(group_orders=[True, 4]),
                       dict(group_orders=[4]), dict(group_orders=[2, 3], order=6),
                       dict(group_orders=[4, 2], order=8),
                       dict(pairing=[[0]]), dict(multiplicity=True)):
            with self.assertRaises(ValueError):
                canonical_source_orbit(source(dict(body, **change)))
        changed = dict(body, c=dict(rat=[-1, 1]))
        self.assertNotEqual(canonical_source_orbit(source(changed)), reference)

    def test_complete_noncyclic_N_and_wrong_cyclic_relabel(self):
        labels = ["x0", "x1", "x2", "x3", "r"]
        rows = [[labels[a], labels[b], labels[a ^ b], 1] for a, b in product(range(4), repeat=2)]
        for a in labels[:4]:
            rows.extend([[a, "r", "r", 1], ["r", a, "r", 1], ["r", "r", a, 1]])
        rows.append(["r", "r", "r", 4])
        raw = CI.canonical_bytes(dict(schema="spec@v3", labels=labels, unit="x0", N=rows))
        subject = EVIDENCE.REFERENCE.build("V4-N-only-control", "spec@v3", raw)
        data = dict(cyclic_orders=[2, 2], label_coordinates={a: [i % 2, i // 2]
                    for i, a in enumerate(labels[:4])})
        check = SOURCE_PARENT.check_cyclic_fusion_structure(raw, subject, data, "r")
        self.assertEqual((check["checked_products"], check["checked_nonzero_rows"]), (25, 29))
        self.assertEqual(check["predicate"], "complete_N_equals_abelian_near_group_n_equals_order")
        with self.assertRaises(ValueError):
            SOURCE_PARENT.check_cyclic_fusion_structure(raw, subject,
                dict(cyclic_orders=[4], label_coordinates={a: [i] for i, a in enumerate(labels[:4])}), "r")


REFERENCE_PROGRAM = r'''
repo, output = ARGS
include(joinpath(repo, "prototype/jl/src/Verify.jl"))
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
    a=[C.Q(1)], b=[-inv(delta)], c=C.Q(1), source_branch="trivial-control")
for (name, invs, p) in [("primary",primary,1), ("pulled",pulled,1),
        ("conjugate",conjugate,2), ("trivial",trivial,0)]
    document = A.build_exact_invariant_artifact(invs; pairing_parameter=p,
        ansatz_key=name, producer_kind="deterministic_constructor",
        producer_ruleset="complete-matrix-calibration@v1")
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


def retained_source_binding_controls(root):
    """Real proved parents cannot acquire an identity from another source.

    Reuse complete retained proofs, not a new native run. Both a different
    valid source and an invalid source can have internally consistent generation
    metadata; neither is the source/F theorem selected by the original proof.
    """
    from autotqft.realization.category_input import export_category_input
    root = Path(root)
    original = {p: p.read_bytes() for name in ("primary", "conjugate")
                for p in (root / name).rglob("*") if p.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("algebra on source-identity read")), \
            tempfile.TemporaryDirectory(prefix="cyclic-source-binding-") as temporary:
        primary = EVIDENCE.inspect_retained_result(root / "primary")
        retained = Path(temporary) / "positive"
        assert EVIDENCE.retain_completed(root / "primary", root / "primary" / "verification",
                                        retained) == primary["identity"]
        assert EVIDENCE.inspect_retained_result(retained) == primary
        for name, source_path in (("other-valid", root / "conjugate" / "source.json"),
                                  ("invalid", root / "primary.bad-source.json")):
            source_raw = source_path.read_bytes()
            source = CI.loads_canonical_document(source_raw)
            generation = CI.loads_canonical_document(primary["generation_raw"])
            generation.update(exact_invariant_artifact_id=source["artifact_id"],
                exact_invariant_byte_count=len(source_raw),
                exact_invariant_sha256=hashlib.sha256(source_raw).hexdigest())
            generation_raw = CI.canonical_bytes(generation)
            # The old metadata checks alone accept both substitutions.
            assert COMPLETION.validate_generation(source_raw, primary["complete_spec_raw"], generation) == source
            forged = dict(primary["identity"],
                source=EVIDENCE.REFERENCE.build(source["artifact_id"], source["schema"], source_raw),
                construction=EVIDENCE.REFERENCE.build("cyclic-generation-sha256-" +
                    hashlib.sha256(generation_raw).hexdigest(), generation["schema"], generation_raw),
                source_orbit=canonical_source_orbit(source))
            if name == "other-valid":
                assert forged["source_orbit"] != primary["identity"]["source_orbit"]
            changed = Path(temporary) / name
            changed.mkdir()
            for filename, raw in (("source.json", source_raw), ("generation.json", generation_raw),
                                  ("spec.json", primary["complete_spec_raw"]),
                                  ("IDENTITY.json", CI.canonical_bytes(forged))):
                FILES.write_bytes_new(changed / filename, raw)
            shutil.copytree(root / "primary" / "verification", changed / "verification")
            must_fail(lambda: EVIDENCE.reopen(changed))
            must_fail(lambda: EVIDENCE.inspect_retained_result(changed))
            rejected = Path(temporary) / (name + "-retained")
            must_fail(lambda: EVIDENCE.retain_completed(changed, changed / "verification", rejected))
            assert not rejected.exists()
            # Refusing an unsupported identity must not refute its unchanged N/F.
            received = export_category_input(changed / "verification")
            assert received["complete_presentation"] == CI.loads_canonical_document(primary["complete_spec_raw"])
            assert received["identity_status"] == "not_computed"
    assert all(path.read_bytes() == raw for path, raw in original.items())
    print("RETAINED_SOURCE_IDENTITY_BINDING_PASS", flush=True)


def source_theorem_controls(root, environment):
    """Actual public theorem proofs, nonresults and algebra-free original reads."""
    from autotqft.realization.category_input import export_category_input
    root = Path(root)
    source_raw = (root / "primary.source.json").read_bytes()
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
    source_bad = (root / "primary.bad-source.json").read_bytes()
    cases = (("positive", spec_raw, source_raw, "PROVED"),
             ("ordinary", spec_raw, None, "PROVED"),
             ("wrong-F", CI.canonical_bytes(wrong), source_raw, "UNRESOLVED"),
             ("missing", CI.canonical_bytes(missing), source_raw, "INPUT_INCOMPLETE"),
             ("unit", CI.canonical_bytes(unit), source_raw, "INPUT_INVALID"),
             ("source", spec_raw, source_bad, "UNRESOLVED"))
    results = []
    for name, raw, source, outcome in cases:
        subject = EVIDENCE.REFERENCE.build("source-proof-" + name, "spec@v3", raw)
        execution = EVIDENCE.CLOSED.execute_closed_presentation(
            subject, raw, "fusion_category", environment=environment,
            near_group_source_raw=source,
            coefficient_home_raw=coordinates if name == "positive" else None)
        assert execution.receipt["body"]["outcome"] == outcome
        references = EVIDENCE.CLOSED.RECEIPT.artifact_references(execution.receipt)
        retained = [ref for ref in references.values()
                    if ref["artifact_schema"] in EVIDENCE.CLOSED.NEAR_GROUP_SOURCE_SCHEMAS]
        assert len(retained) == int(source is not None)
        if source is not None:
            assert execution.artifact_bytes(retained[0]["artifact_id"]) == source
        target = root / ("source-proof-" + name)
        EVIDENCE.CLOSED.persist_closed_execution(execution, target)
        results.append((target, execution))
    before = {path: path.read_bytes() for target, _ in results
              for path in target.rglob("*") if path.is_file()}
    with patch("subprocess.Popen", side_effect=AssertionError("algebra on original read")):
        for target, execution in results:
            reopened = EVIDENCE.CLOSED.reopen_closed_execution(target)
            assert reopened.receipt == execution.receipt
            assert reopened.artifact_ids == execution.artifact_ids
            if target.name == "source-proof-positive":
                assert SOURCE_PARENT.source_theorem_parent(reopened) == CI.loads_canonical_document(source_raw)
            else:
                must_fail(lambda: SOURCE_PARENT.source_theorem_parent(reopened))
        for target, _ in results:
            if target.name in {"source-proof-positive", "source-proof-ordinary"}:
                received = export_category_input(target)
                assert received["complete_presentation"] == spec
                assert received["identity_status"] == "not_computed"
            else:
                must_fail(lambda: export_category_input(target))
    assert all(path.read_bytes() == raw for path, raw in before.items())
    assert (root / "primary.source.json").read_bytes() == source_raw
    assert (root / "primary" / "spec.json").read_bytes() == spec_raw
    with patch.object(EVIDENCE.CLOSED, "_implementation_snapshot", side_effect=AssertionError("launch")), \
            patch("subprocess.Popen", side_effect=AssertionError("launch")):
        must_fail(lambda: EVIDENCE.CLOSED.execute_closed_presentation(
            cases[0][0], spec_raw, "fusion_category", near_group_source_raw=source_raw,
            splitting_basis_raw=b"{}"))
    print("PUBLIC_SOURCE_THEOREM_AND_NONRESULT_CONTROLS_PASS", flush=True)


def source_method_controls(root, *, output=None):
    """A confined scripted method uses the actual intake/proof/feedback chain.

    Reuse the full Z3 control prepared above; this is interface qualification,
    not another construction, an LLM experiment or evidence of discovery.
    """
    from autotqft import dshworker as WORKER
    from autotqft.evidence import finite_symmetry as BRIDGE
    from autotqft.realization.category_input import export_category_input
    from autotqft.search.presented import FUSION
    from autotqft.search.programs import validate as VALIDATE
    root = Path(root)
    spec = CI.loads_canonical_document((root / "primary" / "spec.json").read_bytes())
    source = CI.loads_canonical_document((root / "primary.source.json").read_bytes())
    coordinates = CI.loads_canonical_document((root / "primary.coordinates.json").read_bytes())
    bad_source = CI.loads_canonical_document((root / "primary.bad-source.json").read_bytes())
    conjugate = dict(near_group_source=CI.loads_canonical_document((root / "conjugate.source.json").read_bytes()),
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
    inputs = {name + ".json": EVIDENCE.CLOSED.reopen_closed_execution(
        root / name / "verification").receipt["receipt_id"] for name in ("primary", "conjugate")}
    with patch.dict(os.environ, AUTOTQFT_RETAINED_ROOTS=os.pathsep.join(
            str(root / name) for name in ("primary", "conjugate"))):
        run = call("run_method", name="source-proof", slots=4, input_files=inputs,
                   parameters=[{"kind": kind} for kind in ("primary", "conjugate", "primary", "bad")])
    assert [row["classification"] for row in run["experiments"]] == ["candidate_written"] * 4
    validations = [call("validate", candidate_record_id=row["candidate_record_id"])
                   for row in run["candidates"]]
    assert [row["verification_outcome"] for row in validations] == ["PROVED"] * 3 + ["UNRESOLVED"]
    assert [row["outcome"] for row in validations] == ["unresolved"] * 4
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
            execution = EVIDENCE.CLOSED.reopen_closed_execution(
                worker.run_root / row["complete_verification_root"])
            proof_source = (source, conjugate["near_group_source"], source, bad_source)[index]
            source_ref, = [ref for ref in EVIDENCE.CLOSED.RECEIPT.artifact_references(execution.receipt).values()
                           if ref["artifact_schema"] in EVIDENCE.CLOSED.NEAR_GROUP_SOURCE_SCHEMAS]
            assert execution.artifact_bytes(source_ref["artifact_id"]) == CI.canonical_bytes(proof_source)
        received = export_category_input(worker.run_root / validations[0]["retained_root"])
        assert received["complete_presentation"] == spec
        assert received["identity_status"] == "not_computed"
        positive = EVIDENCE.CLOSED.reopen_closed_execution(
            worker.run_root / validations[0]["complete_verification_root"])
        kernel = EVIDENCE.CLOSED.RECEIPT.recorded_kernel(
            positive.receipt, positive.artifact_bytes, schema=EVIDENCE.CLOSED.KERNEL_SCHEMA)
        for changed_source in (None, bad_source):
            must_fail(lambda: BRIDGE._proved_proof(positive.receipt["body"]["subject"],
                CI.canonical_bytes(positive.receipt), CI.canonical_bytes(kernel),
                categorical_profile="fusion_category", scalar_only=False,
                coefficient_coordinates=coordinates, near_group_source=changed_source))
    assert all(path.read_bytes() == raw for path, raw in before.items())
    print("GENERATED_METHOD_SOURCE_PROOF_AND_FEEDBACK_PASS", flush=True)


def source_braiding_controls(root, environment, *, output=None):
    """The source theorem proves only N/F; R still needs the ordinary checks."""
    from autotqft.search.programs.method_development.kit import root_of_unity
    root = Path(root)
    source = (root / "trivial.source.json").read_bytes()
    spec = CI.loads_canonical_document((root / "trivial" / "spec.json").read_bytes())
    rho, = [label for label in spec["labels"] if label != spec["unit"]]
    spec["R"] = {"|".join((rho, rho, output, "1", "1")): root_of_unity(10, exponent)
                 for output, exponent in ((spec["unit"], 6), (rho, 3))}
    for mode in ("positive", "wrong-R"):
        if mode == "wrong-R":
            spec["R"] = {key: {"rat": [1, 1]} for key in spec["R"]}
        raw = CI.canonical_bytes(spec)
        reference = EVIDENCE.REFERENCE.build("source-braided-" + mode, "spec@v3", raw)
        proof = EVIDENCE.CLOSED.execute_closed_presentation(reference, raw,
            "braided_fusion_category", environment=environment, near_group_source_raw=source)
        kernel = EVIDENCE.CLOSED.RECEIPT.recorded_kernel(
            proof.receipt, proof.artifact_bytes, schema=EVIDENCE.CLOSED.KERNEL_SCHEMA)
        assert kernel["fusion"]["outcome"] == "PROVED"
        assert "source theorem" in kernel["fusion"]["detail"]
        assert proof.receipt["body"]["outcome"] == ("PROVED" if mode == "positive" else "DISPROVED")
        assert "hex" in kernel["braided"]["detail"]
        target = (root if output is None else Path(output)) / ("source-braided-" + mode)
        EVIDENCE.CLOSED.persist_closed_execution(proof, target)
        with patch("subprocess.Popen", side_effect=AssertionError("algebra on braided read")):
            assert EVIDENCE.CLOSED.reopen_closed_execution(target).receipt == proof.receipt
    print("SOURCE_THEOREM_DOES_NOT_REPLACE_BRAIDING_CHECKS_PASS", flush=True)


def qualify_noncyclic_control(root, environment):
    """One actual complete public V4+4 consumer, including retained reads."""
    root = Path(root)
    root.mkdir(exist_ok=False)
    program = r'''
repo, output = ARGS
include(joinpath(repo,"prototype/jl/src/Verify.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupCuntzCategory.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupInvariantTarget.jl"))
include(joinpath(repo,"prototype/jl/src/CyclicNearGroupInvariantArtifact.jl"))
C, A = CyclicNearGroupCuntzCategory, CyclicNearGroupInvariantArtifact
Q=C.Q; i=sqrt(Q(-1)); r=sqrt(Q(2)); coords=vec(collect(Iterators.product(0:1,0:1)))
invs=(order=4,multiplicity=4,group_orders=(2,2),delta=2+2r,
    pairing=[Q(-1)^sum(x.*y) for x in coords,y in coords],
    a=[i^(-x[1]^2-x[2]^2+2x[2]) for x in coords],
    b=[-inv(2+2r),(-1-i)/(2r),(-1+i)/(2r),Q(1)/2],c=Q(1),source_branch="V4-public-control")
firewall=Dict(field=>false for field in A._FIREWALL_FIELDS)
firewall["exact_literature_solution_values_available_to_proposer"]=true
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
    result = EVIDENCE.run(root / "source.json", root / "result", environment=environment)
    read = EVIDENCE.inspect_retained_result(root / "result")
    assert read["completeness"] == "complete_N_F"
    assert read["presentation_summary"]["stored_coordinate_counts"] == dict(N=29, F=698, R=0)
    assert result["source_orbit"]["automorphism_denominator"] == 6
    assert result["construction"]["artifact_schema"] == COMPLETION.ABELIAN_GENERATION_SCHEMA
    assert read["construction_context"]["structures"][0]["data"]["cyclic_orders"] == [2, 2]
    proof = EVIDENCE.CLOSED.reopen_closed_execution(root / "result" / "verification")
    assert proof.receipt["body"]["outcome"] == "PROVED"
    source_ref, = [ref for ref in proof.receipt["body"]["execution_trace"][0]["evidence_artifacts"]
                   if ref["artifact_schema"] == COMPLETION.ABELIAN_SOURCE_SCHEMA]
    assert proof.artifact_bytes(source_ref["artifact_id"]) == read["source_raw"]
    with patch("subprocess.Popen", side_effect=AssertionError("recorded theorem read")):
        assert EVIDENCE.CLOSED.reopen_closed_execution(root / "result" / "verification").receipt == proof.receipt
    generation = CI.loads_canonical_document(read["generation_raw"])
    for mutation in (dict(schema=COMPLETION.GENERATION_SCHEMA), dict(complete_F_coordinate_emission=False),
                     dict(F_coordinate_count=1), dict(exact_invariant_artifact_id="wrong-source")):
        must_fail(lambda: COMPLETION.validate_generation(read["source_raw"], read["complete_spec_raw"],
                                                        dict(generation, **mutation)))
    original = {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}
    with patch.object(subprocess, "run", side_effect=AssertionError("recorded read launched algebra")):
        assert EVIDENCE.reopen(root / "result") == result
        assert EVIDENCE.inspect_retained_result(root / "result") == read
        retained = EVIDENCE.retain_completed(root / "result", root / "result" / "verification",
                                            root / "retained")
        assert retained == result
    assert all((root / path).read_bytes() == raw for path, raw in original.items())
    isolated = EVIDENCE.inspect_retained_result(root / "result")
    isolated["construction_context"]["structures"][0]["data"]["cyclic_orders"][0] = 99
    assert isolated["identity"] == result
    print("COMPLETE_NONCYCLIC_PUBLIC_CONSUMER_PASS", read["presentation_summary"]["stored_coordinate_counts"],
          flush=True)
    return result


def selected_partition_controls(inputs, root):
    """Consume complete theorem parents; never reconstruct source, F or metrics."""
    executions = [e for _, e in inputs]
    selected = [dict(subject=execution.receipt["body"]["subject"],
        parent_receipt=EVIDENCE.RECEIPT.document_reference(execution.receipt))
        for _, execution in inputs]
    with patch.object(SOURCE_PARENT, "source_theorem_parent",
            side_effect=AssertionError("incomplete selection reached proof consumption")):
        for bad in (executions[:1], executions+executions[:1], [{}, {}]):
            must_fail(lambda: EVIDENCE.selected_source_partition(selected, bad))
        must_fail(lambda: EVIDENCE.selected_source_partition(selected+selected[:1], executions))
    with patch("subprocess.Popen", side_effect=AssertionError("partition launched algebra")), \
            patch.object(EVIDENCE.CLOSED, "_implementation_snapshot", side_effect=AssertionError("current code")):
        result = EVIDENCE.selected_source_partition(selected, executions)
        assert EVIDENCE.selected_source_partition(reversed(selected), reversed(executions)) == result
        for source_raw, execution in inputs:
            assert SOURCE_PARENT.source_theorem_parent(execution) == CI.loads_canonical_document(source_raw)
            must_fail(lambda: SOURCE_PARENT.source_theorem_parent(execution.receipt))
            references = EVIDENCE.RECEIPT.artifact_references(execution.receipt)
            selected_refs = [ref for ref in references.values() if ref['artifact_schema'] in
                {*EVIDENCE.CLOSED.NEAR_GROUP_SOURCE_SCHEMAS, 'spec@v3', EVIDENCE.CLOSED.KERNEL_SCHEMA}]
            assert len(selected_refs) == 3
            for ref in selected_refs:
                store = {key: execution.artifact_bytes(key) for key in execution.artifact_ids}
                store[ref['artifact_id']] += b' '
                broken = EVIDENCE.CLOSED.ClosedObjectExecution(CI.canonical_bytes(execution.receipt), store)
                must_fail(lambda: SOURCE_PARENT.source_theorem_parent(broken))
    assert result["plan"]["status"] == "COMPLETE"
    assert result["plan"]["selected_member_count"] == 2
    assert sorted(map(len,result["plan"]["classes"])) == [1,1]
    assert len(result["pair_facts"]) == 1 and result["pair_facts"][0][2] == "DISTINCT"
    assert result["mathematical_ruleset"] == "complex-linear-fusion-equivalence@v1"
    assert result["selected_scope_only"] is True
    path = root / "selected-partition.json"
    FILES.write_bytes_new(path, CI.canonical_bytes(result))
    assert CI.canonical_bytes(EVIDENCE.selected_source_partition(selected, executions)) == path.read_bytes()
    print("COMPLETE_SELECTED_SOURCE_PARTITION_PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output")
    parser.add_argument("--reference-repo", default=str(EVIDENCE.COMPLETION.PROTOTYPE.parent))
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
        orbits[name] = canonical_source_orbit(source)
        assert orbits[name] == expected
        source["body"]["b"].pop()
        must_fail(lambda: canonical_source_orbit(source))
    assert orbits["primary"] == orbits["pulled"]
    assert orbits["primary"]["canonical_tuple"] != orbits["conjugate"]["canonical_tuple"]
    partition_inputs = []
    for name in ("trivial", "primary", "conjugate"):
        result = EVIDENCE.run(root / (name + ".source.json"), root / name, environment=env)
        assert result["source_orbit"] == orbits[name]
        spec_raw = (root / name / "spec.json").read_bytes()
        spec = CI.loads_canonical_document(spec_raw)
        assert tuple(len(spec[key]) for key in ("N", "F", "R")) == (
            (5, 5, 0) if name == "trivial" else (19, 263, 0))
        generation = CI.loads_canonical_document((root / name / "generation.json").read_bytes())
        coordinate_raw = (root / (name + ".coordinates.json")).read_bytes()
        transported = root / (name + ".coordinate-spec.json")
        proposed_generation = COMPLETION.complete(root / (name + ".source.json"), transported,
            coefficient_home_raw=coordinate_raw, environment=env)
        assert transported.read_bytes() == spec_raw and proposed_generation == generation
        assert (root / (name + ".coordinates.json")).read_bytes() == coordinate_raw
        generation["general_matrix_pentagon_verifier_executed"] = True
        must_fail(lambda: EVIDENCE.COMPLETION.validate_generation(
            (root / name / "source.json").read_bytes(), spec_raw, generation))
        before = {p.relative_to(root / name): p.read_bytes()
                  for p in (root / name).rglob("*") if p.is_file()}
        with patch.object(EVIDENCE.COMPLETION, "complete", side_effect=AssertionError("reconstruction")), \
                patch.object(EVIDENCE.CLOSED, "execute_closed_presentation", side_effect=AssertionError("algebra")), \
                patch.object(EVIDENCE.CLOSED, "_implementation_snapshot", side_effect=AssertionError("current source")), \
                patch("subprocess.Popen", side_effect=AssertionError("process on retained read")):
            assert EVIDENCE.reopen(root / name) == result
            inspected = EVIDENCE.inspect_retained_result(root / name)
            assert inspected["identity"] == result
            assert inspected["complete_spec_raw"] == spec_raw
            assert inspected["source_raw"] == (root / name / "source.json").read_bytes()
            assert inspected["generation_raw"] == (root / name / "generation.json").read_bytes()
            assert inspected["complete_presentation_reference"] == result["subject"]
            assert inspected["completeness"] == "complete_N_F"
            assert inspected["verification_receipt"]["receipt_id"] == result["verification_receipt_id"]
            assert inspected["verification_receipt"]["body"]["proposition_profile"] == "fusion-category-validity@v1"
            assert inspected["verification_receipt"]["body"]["outcome"] == "PROVED"
            assert inspected["presentation_summary"]["completeness"] == "complete_N_F"
            assert inspected["presentation_summary"]["stored_coordinate_counts"] == {
                key: len(spec[key]) for key in ("N", "F", "R")}
            structure, = inspected["construction_context"]["structures"]
            assert structure["role"] == "invertible_objects"
            assert len(structure["data"]["label_coordinates"]) == len(spec["labels"]) - 1
            assert "rho" not in structure["data"]["label_coordinates"]
            assert structure["checks"][0]["subject"] == result["subject"]
            assert structure["checks"][0]["checked_nonzero_rows"] == len(spec["N"])
            assert inspected["construction_context"]["relations"] == []
            retained = root / (name + "-retained")
            assert EVIDENCE.retain_completed(root / name, root / name / "verification", retained) == result
            assert before == {p.relative_to(retained): p.read_bytes()
                              for p in retained.rglob("*") if p.is_file()}
        assert before == {p.relative_to(root / name): p.read_bytes()
                          for p in (root / name).rglob("*") if p.is_file()}
        execution = EVIDENCE.CLOSED.reopen_closed_execution(root / name / "verification")
        source_raw = (root / name / "source.json").read_bytes()
        # The ordinary family entrypoint must retain the exact source as a
        # verifier input; construction success alone cannot prove its output.
        source_ref, = [ref for ref in execution.receipt["body"]["execution_trace"][0]["evidence_artifacts"]
                       if ref["artifact_schema"] == COMPLETION.SOURCE_SCHEMA]
        assert execution.artifact_bytes(source_ref["artifact_id"]) == source_raw
        assert SOURCE_PARENT.source_theorem_parent(execution) == CI.loads_canonical_document(source_raw)
        assert before == {p.relative_to(root / name): p.read_bytes()
                          for p in (root / name).rglob("*") if p.is_file()}
        if name != "trivial":
            partition_inputs.append((source_raw, execution))
        print("COMPLETE_MATRIX_AND_REOPEN_PASS", name, flush=True)
    selected_partition_controls(partition_inputs, root)
    retained_source_binding_controls(root)
    coordinates = CI.loads_canonical_document((root / "primary.coordinates.json").read_bytes())
    for mode in ("unknown-key", "missing-images", "wrong-field", "wrong-image", "bad-source"):
        changed = copy.deepcopy(coordinates)
        source_path = root / "primary.source.json"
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
            source_path = root / "primary.bad-source.json"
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
        "-e", COMPLETENESS_PROGRAM, EVIDENCE.COMPLETION.PROTOTYPE.parent,
        root / "primary" / "spec.json"), env=env, check=True)
    with tempfile.TemporaryDirectory(prefix="cyclic-retention-controls-") as temporary:
        temp = Path(temporary)
        for name in ("source.json", "spec.json", "generation.json", "IDENTITY.json"):
            target = temp / name
            shutil.copytree(root / "primary", target)
            with (target / name).open("ab") as handle:
                handle.write(b" ")
            must_fail(lambda: EVIDENCE.reopen(target))
            must_fail(lambda: EVIDENCE.inspect_retained_result(target))
        partial = temp / "partial"
        shutil.copytree(root / "primary", partial)
        (partial / "IDENTITY.json").unlink()
        must_fail(lambda: EVIDENCE.reopen(partial))
        must_fail(lambda: EVIDENCE.inspect_retained_result(partial))
        wrong_proof = temp / "wrong-proof"
        shutil.copytree(root / "primary", wrong_proof)
        shutil.rmtree(wrong_proof / "verification")
        shutil.copytree(root / "conjugate" / "verification", wrong_proof / "verification")
        must_fail(lambda: EVIDENCE.reopen(wrong_proof))
        must_fail(lambda: EVIDENCE.inspect_retained_result(wrong_proof))
        for name in ("source.json", "spec.json", "generation.json", "wrong-proof"):
            rejected = temp / ("reject-" + name)
            damaged = temp / name
            must_fail(lambda: EVIDENCE.retain_completed(damaged, damaged / "verification", rejected))
            assert not rejected.exists()
        absent = temp / "absent-proof"
        must_fail(lambda: EVIDENCE.retain_completed(root / "primary", absent, temp / "absent-result"))
        assert not (temp / "absent-result").exists()
        incomplete = temp / "incomplete-generation"
        incomplete.mkdir()
        for name in ("source.json", "spec.json"):
            shutil.copyfile(root / "primary" / name, incomplete / name)
        generation = CI.loads_canonical_document((root / "primary" / "generation.json").read_bytes())
        generation["complete_F_coordinate_emission"] = False
        FILES.write_bytes_new(incomplete / "generation.json", CI.canonical_bytes(generation))
        must_fail(lambda: EVIDENCE.retain_completed(
            incomplete, root / "primary" / "verification", temp / "incomplete-result"))
        assert not (temp / "incomplete-result").exists()
        partial_result = temp / "interrupted-retention"
        write_new = FILES.write_bytes_new
        def interrupt_identity(path, raw):
            if path.name == "IDENTITY.json":
                raise OSError("interrupted before terminal identity")
            return write_new(path, raw)
        with patch.object(FILES, "write_bytes_new", side_effect=interrupt_identity):
            must_fail(lambda: EVIDENCE.retain_completed(
                root / "primary", root / "primary" / "verification", partial_result))
        assert not (partial_result / "IDENTITY.json").exists()
        must_fail(lambda: EVIDENCE.reopen(partial_result))
        must_fail(lambda: EVIDENCE.retain_completed(
            root / "primary", root / "primary" / "verification", root / "primary"))
        with patch.object(EVIDENCE.COMPLETION, "complete", side_effect=RuntimeError("backend failure")):
            must_fail(lambda: EVIDENCE.run(root / "primary.source.json", temp / "failure", environment=env))
        assert not (temp / "failure" / "IDENTITY.json").exists()
        must_fail(lambda: EVIDENCE.run(root / "primary.source.json", root / "primary", environment=env))
        for raw in (b'{"a":1,"a":1}', b'{"a":1.2}', b'{ "a":1}', b'[]'):
            must_fail(lambda: CI.loads_canonical_document(raw))
        link = temp / "source-link"
        link.symlink_to(root / "primary.source.json")
        must_fail(lambda: FILES.read_regular(link))
    qualify_noncyclic_control(root / "noncyclic", env)
    print("cyclic_near_group_test: full N/F, independent orbit differential, root-last and no-algebra retain/reopen PASS")


if __name__ == "__main__":
    main()
