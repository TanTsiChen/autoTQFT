"""Adversarial controls for the native ring-result -> debug-KB boundary.

These tests do not grant release or product authority.  They ensure that the
historical debug writer cannot silently turn an unsafe reference, incomplete
F/R table, parent mismatch, duplicate coordinate, or classifier-tag drift into
a category-shaped KB object.
"""

import copy
import hashlib
import json
import os
import tempfile

import jsonschema

import db_schema as DBS
import kb_ingest as KI
from db_schema_test import _ring_result_solved
from kb_ingest_test import (
    _bind_z2_object,
    _semion_positive_row,
    _semion_spec,
)


def _write_json(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, sort_keys=True)


def _rejects(action, label):
    try:
        action()
    except (ValueError, OSError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("unsafe native ingest was accepted: " + label)


def _install_debug_kb(root):
    kb = os.path.join(root, "kb")
    os.makedirs(os.path.join(kb, "objects"))
    os.makedirs(os.path.join(kb, "registry"))
    released_registry = json.load(open(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "kb",
        "registry", "profiles.json"), encoding="utf-8"))
    _write_json(os.path.join(kb, "registry", "profiles.json"), {
        "schema": "profiles-registry@v1",
        "current": KI.RULESET,
        "rulesets": {
            KI.RULESET: released_registry["rulesets"][KI.RULESET]},
    })
    open(os.path.join(kb, "events.jsonl"), "w", encoding="utf-8").close()
    return kb


def _case(root, ordinal):
    ring = "R2_NATIVE_%03d" % ordinal
    run = os.path.join(root, "run_%03d" % ordinal)
    os.makedirs(run)
    result = _bind_z2_object(_ring_result_solved())
    result["ring"] = ring
    result["f_classes"][0]["spec"] = "parent.json"
    result["braidings"] = [_semion_positive_row("child.json")]
    parent = _semion_spec(ring, "parent", braided=False)
    child = _semion_spec(ring, "child", braided=True)
    result_path = os.path.join(run, "ring_result.json")
    parent_path = os.path.join(run, "parent.json")
    child_path = os.path.join(run, "child.json")
    _write_json(result_path, result)
    _write_json(parent_path, parent)
    _write_json(child_path, child)
    return {
        "ring": ring,
        "run": run,
        "result": result,
        "parent": parent,
        "child": child,
        "result_path": result_path,
        "parent_path": parent_path,
        "child_path": child_path,
    }


def _rewrite(case, *, result=None, parent=None, child=None):
    if result is not None:
        _write_json(case["result_path"], result)
    if parent is not None:
        _write_json(case["parent_path"], parent)
    if child is not None:
        _write_json(case["child_path"], child)


def _vec_positive_row(spec_name):
    return {
        "f_k": 1, "k": 1, "spec": spec_name,
        "verdict": "MTC_pseudounitary",
        "detail": (
            "rank=1 e^{2πic/8}={a1: 1.00000} pseudo_unitary=true; "
            "full unitarizability unresolved"),
        "seconds": 0.1, "rank": 1,
        "twist_h": [0.0], "twist_h_exact": ["0"],
        "twist_h_by_label_exact": {"1": "0"},
        "gauss": [1.0, 0.0], "gauss_phase_exact": "0",
        "central_charge_mod_8_exact": "0",
        "pseudo_unitary": True, "unitarizability": "UNRESOLVED",
        "spherical_structure": "PROVED",
        "spherical_structure_origin": "canonical_from_pseudounitarity",
        "ribbon_structure": "PROVED",
        "ribbon_structure_origin":
            "canonical_spherical_structure_plus_braiding",
        "muger_center_kind": "trivial",
        "muger_center_simple_labels": ["1"],
        "global_dimension": "{a1: 1.00000}",
        "fp_global_dimension": "{a1: 1.00000}",
    }


def main():
    old_kb, old_events = KI.KB, KI.EVENTS
    old_contract_gate = KI._native_category_contract_gate
    old_preflight = KI._preflight_native_specs
    try:
        with tempfile.TemporaryDirectory() as temporary:
            KI.KB = _install_debug_kb(temporary)
            KI.EVENTS = os.path.join(KI.KB, "events.jsonl")

            # A genuine complete semion closes N, F, and R, but the public
            # native path may not mint a kb-entry under the stale category
            # envelope/ruleset. The rest of this test fault-injects past that
            # release gate only to exercise the candidate adapter mechanics in
            # an isolated temporary KB; it grants no release authority.
            good = _case(temporary, 1)
            good["result"]["braidings"][0]["detail"] = (
                "producer-local diagnostic wording")
            good["result"]["braidings"][0]["twist_h"][1] += 1e-13
            good["result"]["gauge"] = {
                "n_classes": 1, "classes": [[999]]}
            good["result"]["f_classes"][0]["gauge_class"] = 1
            good["result"]["source"] = {
                "corpus": "producer-declared-untrusted-source"}
            _rewrite(good, result=good["result"])
            previous_anyonwiki = os.environ.get("ANYONWIKI_DIR")
            os.environ["ANYONWIKI_DIR"] = os.path.join(
                temporary, "ambient-source-must-not-be-read")
            try:
                preflight_calls = [0]

                def forbidden_preflight(*_args, **_kwargs):
                    preflight_calls[0] += 1
                    raise AssertionError(
                        "blocked public writer performed algebraic preflight")

                KI._preflight_native_specs = forbidden_preflight
                try:
                    try:
                        KI.ingest_ring_result(
                            good["result_path"], good["run"])
                    except KI.NativeIngestCategoryContractNotWritable:
                        pass
                    else:
                        raise AssertionError(
                            "stale KB category contract minted a positive entry")
                finally:
                    KI._preflight_native_specs = old_preflight
                assert preflight_calls == [0]
                assert open(KI.EVENTS, encoding="utf-8").read() == ""
                assert os.listdir(os.path.join(KI.KB, "objects")) == []
                KI._native_category_contract_gate = lambda: None
                KI.ingest_ring_result(good["result_path"], good["run"])
            finally:
                if previous_anyonwiki is None:
                    os.environ.pop("ANYONWIKI_DIR", None)
                else:
                    os.environ["ANYONWIKI_DIR"] = previous_anyonwiki
            parent_path = os.path.join(
                KI.KB, "objects", "SOLVED__%s__1.json" % good["ring"])
            parent_entry = json.load(open(parent_path, encoding="utf-8"))
            assert os.stat(parent_path).st_mode & 0o777 == 0o644
            assert parent_entry["gauge_class"] is None
            assert "source" not in parent_entry["provenance"]
            assert "f_quotient_scientific_sha256" not in \
                parent_entry["provenance"]
            child_path = os.path.join(
                KI.KB, "objects", "SOLVED__%s__1__R1.json" % good["ring"])
            child_entry = json.load(open(child_path, encoding="utf-8"))
            assert child_entry["classification"]["type"] == "MTC_pseudounitary"
            assert "source" not in child_entry["provenance"]
            assert "closed_loop" not in child_entry["grades"]
            assert child_entry["derived"]["twist_h_exact"] == ["0", "1/4"]
            assert "twist_h" not in child_entry["derived"]
            assert "gauss" not in child_entry["derived"]
            assert child_entry["provenance"]["exact_spec"]["r_logical_id"]
            assert child_entry["provenance"]["exact_spec"][
                "producer_classifier_record_sha256"]
            events_before = open(KI.EVENTS, encoding="utf-8").read()
            KI.ingest_ring_result(good["result_path"], good["run"])
            assert open(KI.EVENTS, encoding="utf-8").read() == events_before
            event = json.loads(events_before.strip().splitlines()[-1])
            assert len(event["run"]["dependency_artifacts"]) == 2

            # A rule-set name is not authority by itself.  Reusing the current
            # ID with a different body must fail before it can stamp a window.
            registry_path = os.path.join(
                KI.KB, "registry", "profiles.json")
            registry = json.load(open(registry_path, encoding="utf-8"))
            forged_registry = copy.deepcopy(registry)
            forged_registry["rulesets"][KI.RULESET] = {
                "profiles": {}, "verdict_types": {}}
            _write_json(registry_path, forged_registry)
            _rejects(
                lambda: KI.ingest_ring_result(
                    good["result_path"], good["run"]),
                "same rule-set ID with a different scientific body")
            _write_json(registry_path, registry)
            assert open(KI.EVENTS, encoding="utf-8").read() == events_before

            # Changing even provenance-relevant source bytes after the first
            # ingest is a hard address collision, not an idempotent skip.
            changed_parent = copy.deepcopy(good["parent"])
            changed_parent["cat"] = "same-F-new-source-bytes"
            _rewrite(good, parent=changed_parent)
            _rejects(
                lambda: KI.ingest_ring_result(good["result_path"], good["run"]),
                "mutated referenced bytes hidden by an existing ordinal address")
            assert open(KI.EVENTS, encoding="utf-8").read() == events_before

            # Rank one has a forced empty independent R universe.  Its F-only
            # parent and braided child may therefore be two distinct files
            # with exactly the same valid spec bytes.
            vec_run = os.path.join(temporary, "run_rank_one")
            os.makedirs(vec_run)
            vec_ring = "R1_NATIVE_101"
            vec_spec = {
                "schema": "spec@v3", "indexing": "scalar@v1",
                "ring": vec_ring, "cat": "Vec",
                "labels": ["1"], "unit": "1",
                "N": [["1", "1", "1", 1]], "F": {}, "R": {},
                "unrecognised": [], "multiplicity_free": True,
            }
            vec_result = _ring_result_solved()
            vec_result.update({"ring": vec_ring})
            vec_result["object"] = {
                "rank": 1, "labels": ["1"], "unit": "1",
                "N": [["1", "1", "1", 1]],
            }
            vec_result["f_classes"][0]["spec"] = "parent.json"
            vec_result["braidings"] = [_vec_positive_row("child.json")]
            vec_result_path = os.path.join(vec_run, "ring_result.json")
            _write_json(vec_result_path, vec_result)
            _write_json(os.path.join(vec_run, "parent.json"), vec_spec)
            _write_json(os.path.join(vec_run, "child.json"), vec_spec)
            KI.ingest_ring_result(vec_result_path, vec_run)
            assert os.path.exists(os.path.join(
                KI.KB, "objects", "SOLVED__%s__1__R1.json" % vec_ring))

            # multiplicity@v2 is a current exact verifier representation, not
            # legacy evidence.  The old debug KB payload/window is nevertheless
            # scalar-only, so it must receive a distinct typed no-ingest result
            # until object@umtc-mult-v1 and all consumers are implemented.
            mult_run = os.path.join(temporary, "run_matrix_representation")
            os.makedirs(mult_run)
            mult_ring = "R1_NATIVE_102"
            mult_spec = copy.deepcopy(vec_spec)
            mult_spec.update({
                "ring": mult_ring,
                "cat": "Vec_matrix_representation",
                "indexing": "multiplicity@v2",
            })
            mult_result = copy.deepcopy(vec_result)
            mult_result["ring"] = mult_ring
            mult_result["f_classes"][0]["spec"] = "parent.json"
            mult_result["braidings"] = [_vec_positive_row("child.json")]
            mult_result_path = os.path.join(mult_run, "ring_result.json")
            _write_json(mult_result_path, mult_result)
            _write_json(os.path.join(mult_run, "parent.json"), mult_spec)
            _write_json(os.path.join(mult_run, "child.json"), mult_spec)
            events_before_matrix = open(
                KI.EVENTS, encoding="utf-8").read()
            try:
                KI.ingest_ring_result(mult_result_path, mult_run)
            except KI.NativeIngestRepresentationNotWritable:
                pass
            except Exception as exc:  # noqa: BLE001
                raise AssertionError(
                    "matrix representation lost its typed no-ingest disposition") from exc
            else:
                raise AssertionError(
                    "matrix representation was mislabeled as scalar debug-KB data")
            assert open(KI.EVENTS, encoding="utf-8").read() == events_before_matrix

            # Repeat the representation boundary with a genuine N>1 fusion
            # universe (Rep(A4), N^3_{3,3}=2), rather than relying only on a
            # rank-one matrix encoding label.
            a4_legacy_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "fixtures", "mult_control_a4.spec.json")
            a4_legacy = json.load(open(a4_legacy_path, encoding="utf-8"))
            assert ["3", "3", "3", 2] in a4_legacy["N"]
            a4_run = os.path.join(temporary, "run_a4_representation")
            os.makedirs(a4_run)
            a4_ring = "A4_NATIVE_REPRESENTATION"
            a4_spec = {
                "schema": "spec@v3", "indexing": "multiplicity@v2",
                "ring": a4_ring, "cat": "Rep(A4)_presentation",
                "labels": a4_legacy["labels"], "unit": a4_legacy["unit"],
                "N": a4_legacy["N"], "F": {}, "R": {},
                "unrecognised": [], "multiplicity_free": False,
            }
            a4_result = _ring_result_solved()
            a4_result["ring"] = a4_ring
            a4_result["object"] = {
                "rank": len(a4_spec["labels"]),
                "labels": a4_spec["labels"], "unit": a4_spec["unit"],
                "N": a4_spec["N"],
            }
            a4_result["f_classes"][0]["spec"] = "a4_parent.json"
            a4_result_path = os.path.join(a4_run, "ring_result.json")
            _write_json(a4_result_path, a4_result)
            _write_json(os.path.join(a4_run, "a4_parent.json"), a4_spec)
            try:
                KI.ingest_ring_result(a4_result_path, a4_run)
            except KI.NativeIngestRepresentationNotWritable:
                pass
            else:
                raise AssertionError(
                    "genuine-multiplicity representation reached scalar KB payload")

            # The new-object transaction is recoverable at every process-crash
            # boundary without opening a second sequence or losing the
            # original full changed manifest.
            def transaction_fixture(label):
                parent = copy.deepcopy(parent_entry)
                child = copy.deepcopy(child_entry)
                parent["id"] = "SOLVED:TX_%s/1" % label
                child["id"] = "SOLVED:TX_%s/1/R1" % label
                child["parent_id"] = parent["id"]
                child["parent_payload_sha256"] = parent["payload_sha256"]
                entries = {
                    "TX_%s__00_parent.json" % label: parent,
                    "TX_%s__01_child.json" % label: child,
                }
                run = {
                    "artifact": "transaction-%s.json" % label,
                    "sha256": hashlib.sha256(label.encode()).hexdigest(),
                    "note": "native transaction crash control",
                }
                return run, entries

            original_publish = KI._publish_native_new_entry
            for crash_point in ("before_first", "after_first"):
                run, entries = transaction_fixture(crash_point)
                event_count = len(open(
                    KI.EVENTS, encoding="utf-8").readlines())
                calls = [0]

                def interrupted_publish(filename, entry, point=crash_point):
                    if point == "before_first" and calls[0] == 0:
                        calls[0] += 1
                        raise RuntimeError("simulated process crash before first object")
                    original_publish(filename, entry)
                    calls[0] += 1
                    if point == "after_first" and calls[0] == 1:
                        raise RuntimeError("simulated process crash after first object")

                KI._publish_native_new_entry = interrupted_publish
                try:
                    try:
                        KI._commit_native_new_plan(
                            run, "TX_%s" % crash_point, "OK",
                            copy.deepcopy(entries), copy.deepcopy(entries),
                            [entry["id"] for entry in entries.values()])
                    except RuntimeError:
                        pass
                    else:
                        raise AssertionError("simulated native crash did not interrupt")
                finally:
                    KI._publish_native_new_entry = original_publish
                interrupted = [json.loads(line) for line in open(
                    KI.EVENTS, encoding="utf-8").readlines()[event_count:]]
                assert len(interrupted) == 1
                assert interrupted[0]["op"] == "ingest-ring-result.intent"
                seq = interrupted[0]["seq"]
                if crash_point == "before_first":
                    divergent_name = sorted(entries)[0]
                    divergent_path = os.path.join(
                        KI.KB, "objects", divergent_name)
                    divergent = copy.deepcopy(entries[divergent_name])
                    divergent["id"] += "/divergent"
                    _write_json(divergent_path, divergent)
                    _rejects(
                        lambda: KI._commit_native_new_plan(
                            run, "TX_%s" % crash_point, "OK",
                            copy.deepcopy(entries), copy.deepcopy(entries),
                            [entry["id"] for entry in entries.values()]),
                        "divergent object under a pending native manifest")
                    os.unlink(divergent_path)
                missing_plan = {
                    filename: copy.deepcopy(entry)
                    for filename, entry in entries.items()
                    if not os.path.exists(os.path.join(
                        KI.KB, "objects", filename))
                }
                KI._commit_native_new_plan(
                    run, "TX_%s" % crash_point, "OK",
                    missing_plan, copy.deepcopy(entries),
                    [entry["id"] for entry in missing_plan.values()])
                recovered = [json.loads(line) for line in open(
                    KI.EVENTS, encoding="utf-8").readlines()[event_count:]]
                assert len(recovered) == 2
                assert recovered[1]["seq"] == seq
                assert recovered[1]["recovered_pending_intent"] is True
                assert recovered[1]["changed"] == sorted(
                    entry["id"] for entry in entries.values())

            run, entries = transaction_fixture("after_all")
            event_count = len(open(
                KI.EVENTS, encoding="utf-8").readlines())
            original_append = KI._append_native_event

            def interrupt_completion(event):
                if event.get("op") == "ingest-ring-result":
                    raise RuntimeError("simulated crash before completion event")
                original_append(event)

            KI._append_native_event = interrupt_completion
            try:
                try:
                    KI._commit_native_new_plan(
                        run, "TX_after_all", "OK",
                        copy.deepcopy(entries), copy.deepcopy(entries),
                        [entry["id"] for entry in entries.values()])
                except RuntimeError:
                    pass
                else:
                    raise AssertionError("completion-event crash did not interrupt")
            finally:
                KI._append_native_event = original_append
            seq = json.loads(open(
                KI.EVENTS, encoding="utf-8").readlines()[event_count])["seq"]
            KI._commit_native_new_plan(
                run, "TX_after_all", "OK", {}, copy.deepcopy(entries), [])
            recovered = [json.loads(line) for line in open(
                KI.EVENTS, encoding="utf-8").readlines()[event_count:]]
            assert len(recovered) == 2
            assert recovered[1]["seq"] == seq
            assert recovered[1]["recovered_pending_intent"] is True

            # Existing scientific dependencies are part of the transaction's
            # exact read set.  A replacement after intent leaves a recoverable
            # unfinished transaction; it can never produce a completion over
            # a child built from a different parent snapshot.
            run, entries = transaction_fixture("read_set")
            dependency_name, new_name = sorted(entries)
            dependency_path = os.path.join(
                KI.KB, "objects", dependency_name)
            _write_json(dependency_path, entries[dependency_name])
            desired = copy.deepcopy(entries)
            transaction = {new_name: copy.deepcopy(entries[new_name])}
            event_count = len(open(
                KI.EVENTS, encoding="utf-8").readlines())

            def replace_dependency_after_publish(filename, entry):
                original_publish(filename, entry)
                replacement = copy.deepcopy(entries[dependency_name])
                replacement["classification"]["detail"] = \
                    "simulated concurrent dependency replacement"
                _write_json(dependency_path, replacement)

            KI._publish_native_new_entry = replace_dependency_after_publish
            try:
                _rejects(
                    lambda: KI._commit_native_new_plan(
                        run, "TX_read_set", "OK", transaction, desired,
                        [entries[new_name]["id"]]),
                    "dependency replacement hidden by a completed transaction")
            finally:
                KI._publish_native_new_entry = original_publish
            interrupted = [json.loads(line) for line in open(
                KI.EVENTS, encoding="utf-8").readlines()[event_count:]]
            assert len(interrupted) == 1
            assert interrupted[0]["op"] == "ingest-ring-result.intent"
            assert interrupted[0]["read_set"][0]["filename"] == \
                dependency_name
            _write_json(dependency_path, entries[dependency_name])
            KI._commit_native_new_plan(
                run, "TX_read_set", "OK", {}, desired, [])
            recovered = [json.loads(line) for line in open(
                KI.EVENTS, encoding="utf-8").readlines()[event_count:]]
            assert len(recovered) == 2
            assert recovered[1]["seq"] == interrupted[0]["seq"]
            assert recovered[1]["read_set_sha256"] == \
                interrupted[0]["read_set_sha256"]
            assert recovered[1]["recovered_pending_intent"] is True

            # Planner-level payload integrity: a bool-for-integer change is
            # rejected both with its stale hash and after an attacker rehashes
            # the modified payload; open-ended authority additions also fail.
            collision_name = "TX_payload_collision.json"
            collision_path = os.path.join(KI.KB, "objects", collision_name)
            changed_boolean = copy.deepcopy(parent_entry)
            changed_boolean["payload"]["object"]["N"][0][3] = True
            _write_json(collision_path, changed_boolean)
            _rejects(
                lambda: KI._plan_native_entry(
                    {}, {}, os.path.dirname(collision_path),
                    collision_name, parent_entry),
                "stale payload digest after bool-for-integer mutation")
            changed_boolean["payload_sha256"] = hashlib.sha256(json.dumps(
                changed_boolean["payload"], sort_keys=True).encode()).hexdigest()
            _write_json(collision_path, changed_boolean)
            _rejects(
                lambda: KI._plan_native_entry(
                    {}, {}, os.path.dirname(collision_path),
                    collision_name, parent_entry),
                "rehashed bool-for-integer payload collision")
            forged_history = copy.deepcopy(parent_entry)
            forged_history["history"] = [{"release_authority": True}]
            _write_json(collision_path, forged_history)
            _rejects(
                lambda: KI._plan_native_entry(
                    {}, {}, os.path.dirname(collision_path),
                    collision_name, parent_entry),
                "untyped authority-field addition")

            cases = []

            def add(label, mutate, *, specs_dir=None):
                case = _case(temporary, len(cases) + 2)
                mutate(case)
                cases.append((label, case, specs_dir))

            add("missing positive spec", lambda c: os.unlink(c["child_path"]))

            def directory_spec(case):
                os.unlink(case["child_path"])
                os.mkdir(case["child_path"])
            add("directory used as a spec", directory_spec)

            def symlink_spec(case):
                outside = os.path.join(temporary, "outside-semion.json")
                _write_json(outside, case["child"])
                os.unlink(case["child_path"])
                os.symlink(outside, case["child_path"])
            add("symlink spec escape", symlink_spec)

            def absolute_spec(case):
                result = copy.deepcopy(case["result"])
                result["braidings"][0]["spec"] = case["child_path"]
                _rewrite(case, result=result)
            add("absolute spec reference", absolute_spec)

            def parent_escape(case):
                result = copy.deepcopy(case["result"])
                result["braidings"][0]["spec"] = "../child.json"
                _rewrite(case, result=result)
            add("parent-traversing spec reference", parent_escape)

            def nul_reference(case):
                result = copy.deepcopy(case["result"])
                result["braidings"][0]["spec"] = "child\0.json"
                _rewrite(case, result=result)
            add("NUL spec reference", nul_reference)

            def parent_carries_r(case):
                parent = copy.deepcopy(case["parent"])
                parent["R"] = copy.deepcopy(case["child"]["R"])
                _rewrite(case, parent=parent)
            add("F parent carries R data", parent_carries_r)

            def partial_f(case):
                parent = copy.deepcopy(case["parent"])
                parent["F"] = {}
                _rewrite(case, parent=parent)
            add("incomplete F coordinate universe", partial_f)

            def partial_r(case):
                child = copy.deepcopy(case["child"])
                child["R"] = {}
                _rewrite(case, child=child)
            add("rank-two child with missing R coordinate", partial_r)

            def extra_r(case):
                child = copy.deepcopy(case["child"])
                child["R"]["x|x|x"] = {"rat": [1, 1]}
                _rewrite(case, child=child)
            add("R coordinate outside the fusion universe", extra_r)

            def f_parent_drift(case):
                child = copy.deepcopy(case["child"])
                child["F"]["x|x|x|x|1|1"] = {"rat": [1, 1]}
                _rewrite(case, child=child)
            add("child binds a different complete F parent", f_parent_drift)

            def invalid_joined_f(case):
                parent = copy.deepcopy(case["parent"])
                child = copy.deepcopy(case["child"])
                parent["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
                child["F"]["x|x|x|x|1|1"] = {"rat": [2, 1]}
                _rewrite(case, parent=parent, child=child)
            add("complete joined F tables fail the pentagon replay", invalid_joined_f)

            def invalid_complete_r(case):
                child = copy.deepcopy(case["child"])
                child["R"]["x|x|1"] = {"rat": [1, 1]}
                _rewrite(case, child=child)
            add("complete R table fails the hexagon replay", invalid_complete_r)

            def stale_semion_profile_on_anti_semion(case):
                child = copy.deepcopy(case["child"])
                child["R"]["x|x|1"]["root_index"] = 1
                _rewrite(case, child=child)
            add(
                "valid anti-semion bytes retain a stale positive-semion profile",
                stale_semion_profile_on_anti_semion)

            def n_parent_drift(case):
                child = copy.deepcopy(case["child"])
                child["N"][-1] = ["x", "x", "x", 1]
                _rewrite(case, child=child)
            add("child binds a different N tensor", n_parent_drift)

            def ring_drift(case):
                child = copy.deepcopy(case["child"])
                child["ring"] = "R2_DIFFERENT"
                _rewrite(case, child=child)
            add("child binds a different ring id", ring_drift)

            def duplicate_pair_path(case):
                result = copy.deepcopy(case["result"])
                second = copy.deepcopy(result["braidings"][0])
                second["k"] = 2
                result["braidings"].append(second)
                _rewrite(case, result=result)
            add("two pair rows reuse one spec path", duplicate_pair_path)

            def duplicate_pair_content(case):
                second_path = os.path.join(case["run"], "child_second.json")
                with open(case["child_path"], "rb") as source:
                    raw = source.read()
                with open(second_path, "wb") as target:
                    target.write(raw)
                result = copy.deepcopy(case["result"])
                second = copy.deepcopy(result["braidings"][0])
                second.update({"k": 2, "spec": "child_second.json"})
                result["braidings"].append(second)
                _rewrite(case, result=result)
            add("two pair rows repeat exact spec bytes", duplicate_pair_content)

            def reversed_duplicate_content(case):
                duplicate_pair_content(case)
                result = json.load(open(case["result_path"], encoding="utf-8"))
                result["braidings"].reverse()
                _rewrite(case, result=result)
            add("row order changes no duplicate-content outcome", reversed_duplicate_content)

            def duplicate_f_index(case):
                parent2 = copy.deepcopy(case["parent"])
                parent2["cat"] = "parent-two"
                _write_json(os.path.join(case["run"], "parent_two.json"), parent2)
                result = copy.deepcopy(case["result"])
                result["f_classes"].append({
                    "k": 1, "spec": "parent_two.json", "verdict": "PROVED",
                })
                _rewrite(case, result=result)
            add("duplicate proved F index", duplicate_f_index)

            def duplicate_json_key(case):
                raw = open(case["child_path"], encoding="utf-8").read()
                raw = raw[:-1] + ',"cat":"duplicate"}'
                with open(case["child_path"], "w", encoding="utf-8") as handle:
                    handle.write(raw)
            add("duplicate JSON member in spec", duplicate_json_key)

            for label, case, alternate_specs in cases:
                before = open(KI.EVENTS, encoding="utf-8").read()
                _rejects(
                    lambda c=case, s=alternate_specs: KI.ingest_ring_result(
                        c["result_path"], s or c["run"]),
                    label)
                assert open(KI.EVENTS, encoding="utf-8").read() == before, label

            unrelated = _case(temporary, 100)
            other_directory = os.path.join(temporary, "unrelated_specs")
            os.makedirs(other_directory)
            _rejects(
                lambda: KI.ingest_ring_result(
                    unrelated["result_path"], other_directory),
                "caller-selected unrelated specs_dir")

            # A readable legacy spec is neither a valid current native input
            # nor a mathematical counterexample.  Preserve that distinction as
            # a typed compatibility disposition for ring_pipeline.
            for offset, schema in enumerate(("spec@v1", "spec@v2"), 101):
                legacy = _case(temporary, offset)
                legacy_child = copy.deepcopy(legacy["child"])
                legacy_child["schema"] = schema
                legacy_child.pop("indexing")
                _rewrite(legacy, child=legacy_child)
                try:
                    KI.ingest_ring_result(
                        legacy["result_path"], legacy["run"])
                except KI.NativeIngestCompatibilityOnly:
                    pass
                except Exception as exc:  # noqa: BLE001
                    raise AssertionError(
                        "%s lost its compatibility-only disposition" % schema
                    ) from exc
                else:
                    raise AssertionError(
                        "%s minted a current native category" % schema)

            # Empty independent R data are complete only for the rank-one
            # tensor-unit category; the same omission was rejected above at
            # rank two.
            rank_one = {
                "labels": ["1"], "unit": "1", "N": [["1", "1", "1", 1]],
                "schema": "spec@v3", "indexing": "scalar@v1",
                "ring": "R1_NATIVE", "cat": "Vec", "F": {}, "R": {},
                "unrecognised": [], "multiplicity_free": True,
            }
            n_logical = KI._n_logical_from_exact_spec(rank_one)
            f_logical = KI._decode_complete_f(rank_one, n_logical)
            r_logical = KI._decode_complete_r(rank_one, f_logical)
            assert r_logical["payload"]["independent_nonunit_coordinate_count"] == 0

            # The writer's admission vocabulary is the same frozen six-tag
            # set as the v2 validator.  This test is routing-only; scientific
            # realization tests for the six classes remain in Verify.jl.
            for tag in DBS.CURRENT_BRAIDED_TERMINAL_VERDICTS:
                classification = KI._native_classification({"verdict": tag})
                assert classification["type"] == tag
                assert classification["profile"] == (
                    "modular@v1" if tag == "MTC_pseudounitary"
                    else "braided@v1")
            _rejects(
                lambda: KI._native_classification(
                    {"verdict": "premodular"}, "modular@v1"),
                "nonmodular verdict routed through the modular profile")
            # Even a flat row carrying a separate PROVED unitarizability field
            # cannot upgrade its asserted MTC tag at this boundary.  In an
            # end-to-end ingest the fresh classifier comparison additionally
            # rejects that stale field for the current semion checker.
            assert KI._native_classification({
                "verdict": "MTC_pseudounitary",
                "pseudo_unitary": True,
                "unitarizability": "PROVED",
            })["type"] == "MTC_pseudounitary"
            for tag in (
                    "DISPROVED", "INPUT_INVALID", "GATE_FAILED",
                    "INPUT_INCOMPLETE", "UNRESOLVED", "UNSUPPORTED",
                    "ERROR", "future_scientific_tag"):
                _rejects(
                    lambda t=tag: KI._native_classification(
                        {"verdict": t}),
                    "nonpositive native classifier tag " + tag)

            # Existing debug entries are accepted only as complete,
            # type-sensitive JSON matches.  In particular Python's ordinary
            # True == 1 relation must not equate mathematical coordinates.
            reconstructed = {
                "N": [["1", "1", "1", 1]],
                "F": {"f": {"rat": [1, 1]}},
                "R": {"r": {"rat": [1, 1]}},
            }
            assert KI._exact_json_value_equal(
                reconstructed, copy.deepcopy(reconstructed))
            for path in ("N", "F", "R"):
                changed = copy.deepcopy(reconstructed)
                if path == "N":
                    changed["N"][0][3] = True
                else:
                    changed[path][path.lower()]["rat"][0] = True
                assert not KI._exact_json_value_equal(changed, reconstructed)
            enriched = copy.deepcopy(reconstructed)
            enriched["provenance"] = {"product_authority": True}
            assert not KI._exact_json_value_equal(enriched, reconstructed)

    finally:
        KI.KB, KI.EVENTS = old_kb, old_events
        KI._native_category_contract_gate = old_contract_gate
        KI._preflight_native_specs = old_preflight
    print(
        "kb_native_ingest_boundary_test: public no-mint gate plus isolated "
        "candidate semion/rank-one, strict-byte, transaction, and raw-tag controls pass")


if __name__ == "__main__":
    main()
