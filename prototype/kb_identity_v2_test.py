"""Proposal production-shape tests for full spine and event identities."""

import copy
import hashlib
import inspect
import itertools
import json
import os
import tempfile

import jsonschema
from sympy import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_form

import canonical_identity as CI
import canonical_gauge_lattice as CGL
import kb_identity_v2 as K2
import spine_origin as ORIGIN


HERE = os.path.dirname(os.path.abspath(__file__))
RELEASED_L0_WINDOW = {
    "categorical_rank_window_max": 6,
    "fusion_multiplicity_window_max": 1,
}


def rejects(function, label, contains=None):
    try:
        function()
    except (ValueError, CI.IdentityCollisionError, jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid full-identity KB input accepted: " + label)


def _quarantine_count(path):
    if not os.path.isdir(path):
        return 0
    return sum(
        os.path.isfile(os.path.join(path, name, "manifest.json"))
        for name in os.listdir(path))


def _l0_replay_for_identity(identity):
    payload = identity["payload"]
    leaf = {
        "schema": "l0-accepted-ring@v1",
        "rank": payload["rank"],
        "dual": [int(label) for label in payload["dual"]],
        "aut_order": payload["automorphism_order"],
        "pair_count": payload["dual_pair_count"],
        "canonical_cellvec": payload["canonical_cell_vector"],
        "N": payload["N"],
    }
    return {
        "schema": "l0-exhaustion-replay@v1",
        "plan_id": "L0P-sha256-" + "1" * 64,
        "plan_sha256": "2" * 64,
        "code_snapshot": "3" * 40,
        "enumerator_ruleset":
            "enum-multfree@v1-duality-frobenius-associativity-stabilizer",
        "rank": payload["rank"],
        "fusion_multiplicity_window_max": 1,
        "replayed_subtrees": 1,
        "accepted_ring_count": 1,
        "accepted_ring_encoding": "canonical-exact-json-lines@v1",
        "accepted_ring_list_sha256": hashlib.sha256(
            CI.canonical_bytes(leaf)).hexdigest(),
        "checks": {
            "deterministic_plan_rebuilt": True,
            "prefix_cover_exact": True,
            "all_subtrees_completed": True,
            "all_subtrees_freshly_replayed": True,
            "all_counters_reproduced": True,
            "all_accepted_leaf_digests_reproduced": True,
            "all_accepted_rings_rung0_proved": True,
            "accepted_ring_union_disjoint": True,
        },
        "scientific_exhaustion_claim": True,
        "claim_grade": "REPLAYED_EXHAUSTION",
        "rings": [leaf],
    }


def _released_l0_replay_control(
        *, replay_binding, replay_bytes, replay):
    assert replay_binding["sha256"] == hashlib.sha256(
        replay_bytes).hexdigest()
    return {
        "claim_grade": replay["claim_grade"],
        "replay_sha256": replay_binding["sha256"],
        "plan_id": replay["plan_id"],
        "plan_sha256": replay["plan_sha256"],
        "accepted_ring_list_sha256":
            replay["accepted_ring_list_sha256"],
    }


def _category_origin(identity, artifacts):
    replay = _l0_replay_for_identity(identity)
    raw = CI.canonical_bytes(replay)
    path = "l0/rank-%d/replay.json" % identity["payload"]["rank"]
    artifacts[path] = raw
    return ORIGIN.category_origin_for_replay(
        path,
        raw,
        replay,
        1,
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)


def _origin_validation(artifacts):
    return {
        "origin_artifact_loader": lambda path: artifacts[path],
        "l0_replay_validator": _released_l0_replay_control,
        "released_l0_window": RELEASED_L0_WINDOW,
        "symmetry_origin_validators": {},
    }


def main():
    # Independent Python/SymPy replay of ADR 0023's canonical saturated
    # gauge-character lattice.  Julia exercises the same controls through
    # Nemo/FLINT in spine_identity_v2_test.jl.
    lattice_controls = [
        (
            [[1, 0], [0, 1], [1, 1]],
            [[1, 1, -1]],
        ),
        (
            [[1], [-2]],
            [[2, 1]],
        ),
        (
            [[1, 0], [0, 1], [1, 1], [2, -1]],
            [[1, 1, -1, 0], [0, 3, -2, 1]],
        ),
        (
            [[1], [-2], [0]],
            [[2, 1, 0], [0, 0, 1]],
        ),
        (
            [[1, 0], [0, 1]],
            [],
        ),
        (
            [[], [], []],
            [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
        ),
    ]
    for exponent_matrix, expected_basis in lattice_controls:
        basis = CGL.canonical_saturated_left_kernel(
            exponent_matrix)
        assert basis == expected_basis
        assert CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, basis) == basis

    exponent_matrix, basis = lattice_controls[2]
    unimodular_mutation = [
        [
            basis[0][column] + 2 * basis[1][column]
            for column in range(len(basis[0]))
        ],
        [
            -basis[0][column] - basis[1][column]
            for column in range(len(basis[0]))
        ],
    ]
    assert CGL.canonicalize_saturated_left_kernel(
        exponent_matrix, unimodular_mutation) == basis
    rejects(
        lambda: CGL.canonicalize_saturated_left_kernel(
            exponent_matrix,
            [[2 * value for value in basis[0]], basis[1]]),
        "finite-index gauge-character sublattice",
        "nonsaturated")
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, unimodular_mutation),
        "noncanonical unimodular kernel basis",
        "row-Hermite")
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, [basis[0]]),
        "incomplete gauge-character kernel basis",
        "wrong rank")
    wrong = copy.deepcopy(basis)
    wrong[0][0] += 1
    rejects(
        lambda: CGL.validate_canonical_saturated_left_kernel(
            exponent_matrix, wrong),
        "non-annihilating gauge-character basis")

    # The nonrecursive saturation criterion is exact against an independent
    # Smith-invariant oracle.  Single rows cover composite HNF pivots with a
    # primitive trailing entry (for example [2, 1]); two-row ternary matrices
    # cover interacting pivot primes and dependent inputs after canonical HNF.
    saturation_trials = []
    for width in range(1, 5):
        saturation_trials.extend(
            [list(values)]
            for values in itertools.product(range(-2, 3), repeat=width)
            if any(values))
    saturation_trials.extend(
        [list(values[:3]), list(values[3:])]
        for values in itertools.product((-1, 0, 1), repeat=6)
        if any(values[:3]) and any(values[3:]))
    compared = 0
    for rows in saturation_trials:
        canonical = CGL.canonical_row_hnf(
            rows, ambient_dimension=len(rows[0]))
        if not canonical or not CGL._is_row_hnf(canonical):
            continue
        matrix = DomainMatrix(
            [[ZZ(value) for value in row] for row in canonical],
            (len(canonical), len(canonical[0])), ZZ)
        if int(matrix.rank()) != len(canonical):
            continue
        diagonal = smith_normal_form(matrix).to_Matrix()
        oracle = all(
            abs(int(diagonal[index, index])) == 1
            for index in range(len(canonical)))
        try:
            CGL._validate_saturated_row_lattice(canonical)
            observed = True
        except ValueError:
            observed = False
        assert observed is oracle, (rows, canonical, oracle, observed)
        compared += 1
    assert compared >= 1300

    # The large-coordinate SP2 path uses exactly the same integer
    # annihilation proposition, but its exponent matrix and HNF basis are both
    # structurally sparse.  Lock the sparse implementation against an
    # independent dense dot-product oracle over exhaustive small signed rows.
    for width in range(1, 5):
        for mask in range(1 << (2 * width)):
            matrix = [
                [
                    ((mask >> (2 * index)) & 3) - 1
                    for index in range(width)
                ],
                [1 if index % 2 == 0 else -1 for index in range(width)],
                [0 for _index in range(width)],
            ]
            trial_rows = [
                [left, right, zero]
                for left in (-2, -1, 0, 1, 2)
                for right in (-1, 0, 1)
                for zero in (0, 1)
            ]
            for trial in trial_rows:
                dense = all(
                    sum(
                        trial[row] * matrix[row][column]
                        for row in range(len(matrix))) == 0
                    for column in range(width))
                try:
                    CGL._validate_sparse_left_annihilation(
                        matrix, [trial], width)
                    sparse = True
                except ValueError:
                    sparse = False
                assert sparse is dense

    sparse_source = inspect.getsource(
        CGL._validate_sparse_left_annihilation)
    assert "if coefficient == 0" in sparse_source
    assert "if value != 0" in sparse_source

    spine_schema = json.load(open(os.path.join(
        HERE, "schemas", "spine_v2_proposal.schema.json")))
    event_v2_schema = json.load(open(os.path.join(
        HERE, "schemas",
        "kb_evidence_validity_event_v2_proposal.schema.json")))
    event_v3_schema = json.load(open(os.path.join(
        HERE, "schemas",
        "kb_evidence_validity_event_v3_proposal.schema.json")))

    controls = json.load(open(os.path.join(
        HERE, "fixtures", "spine_identity_v2_controls.json")))
    assert controls["schema"] == "spine-identity-controls@v3"
    labels = controls["labels"]
    unit = controls["unit"]
    tensor = controls["N"]
    f_signature = controls["canonical_f_orbit_signature"]
    joint_signature = controls[
        "canonical_joint_fr_orbit_signature"]

    # Identical exact presentations reuse the expensive permutation minimum,
    # while callers receive isolated mutable copies.  Cache eviction is only
    # a performance event and therefore cannot alter these exact bytes.
    K2._canonical_based_ring_cached.cache_clear()
    cached_first = K2.canonical_based_ring(labels, unit, tensor)
    after_first = K2._canonical_based_ring_cached.cache_info()
    cached_second = K2.canonical_based_ring(labels, unit, tensor)
    after_second = K2._canonical_based_ring_cached.cache_info()
    assert cached_first == K2._canonical_based_ring_uncached(
        labels, unit, tensor)
    assert after_first.misses == 1 and after_first.hits == 0
    assert after_second.misses == 1 and after_second.hits == 1
    assert cached_first == cached_second
    cached_first["labels"][0] = "caller-mutation"
    assert K2.canonical_based_ring(labels, unit, tensor) == cached_second
    reordered_cached = K2.canonical_based_ring(
        labels, unit, list(reversed(tensor)))
    assert reordered_cached == cached_second
    assert K2._canonical_based_ring_cached.cache_info().misses == 2

    based_ring_identity = K2.mint_based_ring_identity(
        labels, unit, tensor)
    assert based_ring_identity["id"] == controls["expected"]["BR"]
    K2.validate_based_ring_identity(based_ring_identity)

    # N-row order and simple-object names are presentation only.  The
    # historical short-ID implementation did not satisfy even the first
    # invariant.
    f_identity = K2.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature)
    assert f_identity["id"] == controls["expected"]["F"]
    reordered = K2.mint_spine_identity(
        "F", labels, unit, list(reversed(tensor)),
        canonical_f_orbit_signature=f_signature)
    assert reordered == f_identity
    renamed_tensor = [
        [
            "z" if label == "x" else label
            for label in row[:3]
        ] + [row[3]]
        for row in reversed(tensor)
    ]
    renamed = K2.mint_spine_identity(
        "F", ["z", "1"], "1", renamed_tensor,
        canonical_f_orbit_signature=f_signature)
    assert renamed == f_identity
    assert (
        f_identity["payload"]["based_ring_identity"] ==
        based_ring_identity)

    # A rank-three control exercises a genuine nontrivial dual-pair
    # permutation rather than only changing one non-unit object's spelling.
    z3_tensor = [
        ["1", "1", "1", 1],
        ["1", "a", "a", 1],
        ["1", "b", "b", 1],
        ["a", "1", "a", 1],
        ["b", "1", "b", 1],
        ["a", "a", "b", 1],
        ["a", "b", "1", 1],
        ["b", "a", "1", 1],
        ["b", "b", "a", 1],
    ]
    z3_identity = K2.mint_based_ring_identity(
        ["1", "a", "b"], "1", z3_tensor)
    z3_renamed_tensor = [
        [
            {"1": "1", "a": "v", "b": "u"}[label]
            for label in row[:3]
        ] + [row[3]]
        for row in reversed(z3_tensor)
    ]
    assert K2.mint_based_ring_identity(
        ["u", "1", "v"], "1", z3_renamed_tensor) == z3_identity
    assert z3_identity["payload"]["automorphism_order"] == 2
    z3_spine_identity = K2.mint_spine_identity(
        "F", ["1", "a", "b"], "1", z3_tensor,
        canonical_f_orbit_signature=f_signature)
    assert K2.mint_spine_identity(
        "F", ["u", "1", "v"], "1", z3_renamed_tensor,
        canonical_f_orbit_signature=f_signature) == z3_spine_identity

    # Identity arithmetic itself has no Int8/native-Int coefficient ceiling.
    large_coefficient = 2 ** 100
    large_identity = K2.mint_based_ring_identity(
        ["1", "x"], "1", [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
            ["x", "x", "x", large_coefficient],
        ])
    assert large_identity["id"] == (
        "BR2-sha256-"
        "48ddc70d4a24578e33d60a4e746da283dfb2a612458a59640665501e5999a879")

    changed_signature = K2.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature='[[1,0],[{"rat":[-1,1]}]]')
    assert changed_signature["id"] != f_identity["id"]
    rejects(
        lambda: K2.mint_spine_identity(
            "F", labels, unit, tensor,
            canonical_f_orbit_signature='[ 1 ]'),
        "noncanonical orbit-signature serialization")

    r_identity = K2.mint_spine_identity(
        "R", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    assert r_identity["id"] == controls["expected"]["R"]
    # Mirror the repeated based-ring operations used by one SP2 kernel
    # validation.  Only the source presentation and its canonical relabeling
    # are cache misses; all repeated full permutation minima are exact hits.
    K2._canonical_based_ring_cached.cache_clear()
    probe_based = K2.mint_based_ring_identity(labels, unit, tensor)
    probe_f = K2.mint_spine_identity(
        "F", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature)
    probe_r = K2.mint_spine_identity(
        "R", labels, unit, tensor,
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    K2.validate_spine_identity(probe_f, expected_level="F")
    K2.validate_spine_identity(probe_r, expected_level="R")
    assert K2.expected_f_parent_identity(probe_r) == probe_f
    assert K2.mint_based_ring_identity(labels, unit, tensor) == probe_based
    assert K2._canonical_based_ring_cached.cache_info().misses == 2
    assert K2._canonical_based_ring_cached.cache_info().hits >= 5
    nocat_identity = K2.mint_spine_identity(
        "NOCAT", labels, unit, tensor)
    assert nocat_identity["id"] == controls["expected"]["NOCAT"]
    provenance = {
        "artifact": "proposals/product/spine-records.jsonl",
        "sha256": "1" * 64,
        "ruleset_registry_sha256": "2" * 64,
    }
    origin_artifacts = {}
    origin = _category_origin(based_ring_identity, origin_artifacts)
    origin_by_based_ring_id = {
        based_ring_identity["id"]: origin,
    }
    origin_validation = _origin_validation(origin_artifacts)
    f_record = {
        "kind": "spine",
        "level": "F",
        "spine_id": "SP-" + "1" * 16,
        "ring": "R2_z2",
        "representative": "SOLVED:R2_z2/F-1",
        "members": ["SOLVED:R2_z2/F-1"],
        "orbit_size": 1,
        "aut_order": 1,
        "invariant_vector": [{"rat": [1, 1]}],
        "canonical_identity": f_identity,
    }
    r_record = {
        "kind": "spine",
        "level": "R",
        "spine_id": "SP-" + "2" * 16,
        "ring": "R2_z2",
        "parent_spine": f_record["spine_id"],
        "parent_spine_identity_id": f_identity["id"],
        "representative": "SOLVED:R2_z2/F-1/R-1",
        "members": ["SOLVED:R2_z2/F-1/R-1"],
        "orbit_size": 1,
        "invariant_vector": [{"rat": [-1, 1]}],
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "canonical_identity": r_identity,
    }
    documents = K2.spine_documents_from_records(
        [r_record, f_record],
        provenance,
        origin_by_based_ring_id,
        **origin_validation)
    by_level = {document["level"]: document for document in documents}
    assert by_level["R"]["parent_spine"] == by_level["F"]["spine_id"]
    assert (
        by_level["R"]["parent_canonical_identity"] ==
        by_level["F"]["canonical_identity"] ==
        K2.expected_f_parent_identity(r_identity))
    assert "SP-" + "1" * 16 not in CI.canonical_json(documents)
    rejects(
        lambda: K2.spine_documents_from_records(
            [r_record, f_record],
            provenance,
            {},
            **origin_validation),
        "spine conversion without a typed based-ring origin",
        "lacks a typed origin")
    rejects(
        lambda: K2.validate_spine_set(documents),
        "spine validation without released origin authority",
        "released category-coordinate window")

    # A present relation retains the target preimage and resolves it against
    # the complete set.  An absent relation also retains the preimage, so the
    # digest alone never identifies a hypothetical target.
    by_level["R"]["relations"] = [{
        "kind": "reverse_of",
        "other": r_identity["id"],
        "other_present": True,
        "other_canonical_identity": copy.deepcopy(r_identity),
    }]
    documents = [by_level["F"], by_level["R"]]
    K2.validate_spine_set(documents, **origin_validation)
    for document in documents:
        jsonschema.validate(document, spine_schema)

    missing_parent = copy.deepcopy(by_level["R"])
    missing_parent["parent_spine"] = "SP2-sha256-" + "0" * 64
    rejects(
        lambda: K2.validate_spine_set(
            [by_level["F"], missing_parent],
            **origin_validation),
        "missing full parent reference",
        "parent")

    # Merely resolving to a real F-level row is insufficient.  The parent
    # must be the exact F projection recomputed from the R object's own
    # based-ring and F-orbit envelope.
    wrong_parent = copy.deepcopy(by_level["F"])
    wrong_parent["canonical_identity"] = copy.deepcopy(changed_signature)
    wrong_parent["spine_id"] = changed_signature["id"]
    wrong_parent["representative"] = "SOLVED:R2_z2/F-wrong-parent"
    wrong_parent["members"] = ["SOLVED:R2_z2/F-wrong-parent"]
    wrong_parent_r = copy.deepcopy(by_level["R"])
    wrong_parent_r["parent_spine"] = changed_signature["id"]
    wrong_parent_r["parent_canonical_identity"] = copy.deepcopy(
        changed_signature)
    rejects(
        lambda: K2.validate_spine_set(
            [by_level["F"], wrong_parent, wrong_parent_r],
            **origin_validation),
        "wrong-but-present F parent",
        "exact F projection")

    wrong_relation_preimage = copy.deepcopy(by_level["R"])
    wrong_relation_preimage["relations"][0][
        "other_canonical_identity"] = copy.deepcopy(f_identity)
    rejects(
        lambda: K2.validate_spine_set(
            [by_level["F"], wrong_relation_preimage],
            **origin_validation),
        "relation address/preimage mismatch",
        "address/preimage")

    duplicate_membership = copy.deepcopy(by_level["F"])
    duplicate_membership["canonical_identity"] = changed_signature
    duplicate_membership["spine_id"] = changed_signature["id"]
    rejects(
        lambda: K2.validate_spine_set(
            [by_level["F"], duplicate_membership, by_level["R"]],
            **origin_validation),
        "same-level duplicate member assignment",
        "multiple same-level")

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "spines")
        quarantine = os.path.join(root, "quarantine")
        first = K2.publish_spine_set(
            documents, target, quarantine, **origin_validation)
        assert first == {
            "planned": 2, "published": 2, "idempotent": 0}
        repeat = K2.publish_spine_set(
            copy.deepcopy(documents),
            target,
            quarantine,
            **origin_validation)
        assert repeat == {
            "planned": 2, "published": 0, "idempotent": 2}
        before = {
            name: open(os.path.join(target, name), "rb").read()
            for name in os.listdir(target)
        }
        mutation = copy.deepcopy(documents)
        mutation[0]["ring"] = "R2_mutated"
        rejects(
            lambda: K2.publish_spine_set(
                mutation,
                target,
                quarantine,
                **origin_validation),
            "existing full-ID document mutation",
            "preserved as")
        assert {
            name: open(os.path.join(target, name), "rb").read()
            for name in os.listdir(target)
        } == before
        assert _quarantine_count(quarantine) == 1

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "spines")
        with open(target + ".publish.lock", "wb") as handle:
            handle.write(b"independent-writer-control")
        rejects(
            lambda: K2.publish_spine_set(
                documents, target, **origin_validation),
            "concurrent complete-set writer",
            "writer lock")
        assert not os.path.exists(target)

    event_body = {
        "schema": K2.EVENT_BODY_SCHEMA,
        "subject_id": "NOCAT:R2_z2",
        "subject_payload_sha256": "3" * 64,
        "evidence_validity": "INVALIDATED",
        "reason_code": "exact_counterexample",
        "evidence": [{
            "path": "prototype/fixtures/example.json",
            "sha256": "4" * 64,
            "profile": "fusion_category@v1",
            "outcome": "PROVED",
        }],
    }
    event = K2.mint_validity_event(event_body, seq=1)
    K2.validate_validity_event(event, expected_seq=1)
    jsonschema.validate(event, event_v2_schema)
    assert event["event_id"].endswith(
        event["canonical_identity"]["digest"])
    assert "seq" not in event["canonical_identity"]["payload"]

    # Log order and evidence presentation order are not scientific event
    # identity.  The outer event document retains the former; the identity
    # payload canonically sorts the latter.
    event_at_other_position = K2.mint_validity_event(event_body, seq=2)
    assert (
        event_at_other_position["canonical_identity"] ==
        event["canonical_identity"])
    evidence_reordering = copy.deepcopy(event_body)
    evidence_reordering["evidence"].append({
        "path": "prototype/fixtures/second.json",
        "sha256": "5" * 64,
        "profile": "fusion_category@v1",
        "outcome": "PROVED",
    })
    reversed_evidence = copy.deepcopy(evidence_reordering)
    reversed_evidence["evidence"].reverse()
    assert (
        K2.mint_validity_event(
            evidence_reordering, seq=1)["canonical_identity"] ==
        K2.mint_validity_event(
            reversed_evidence, seq=17)["canonical_identity"])

    # Event v3 replaces the v2 free subject string plus detached hash with
    # one complete expected identity envelope.  Both writer and consumer
    # resolve that envelope and replay the exact cited evidence bytes.
    evidence_documents = {
        "prototype/fixtures/exact-event-control.json": {
            "schema": "exact-event-evidence-control@v1",
            "profile": "exact-event-replay@v1",
            "outcome": "PROVED",
            "control": 1,
        },
        "prototype/fixtures/exact-event-control-2.json": {
            "schema": "exact-event-evidence-control@v1",
            "profile": "exact-event-replay@v1",
            "outcome": "PROVED",
            "control": 2,
        },
    }
    evidence_artifacts = {
        path: CI.canonical_bytes(document)
        for path, document in evidence_documents.items()
    }

    def replay_exact_event_evidence(raw):
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if (
                not isinstance(document, dict) or
                set(document) != {
                    "schema", "profile", "outcome", "control"} or
                document["schema"] !=
                    "exact-event-evidence-control@v1" or
                document["profile"] != "exact-event-replay@v1" or
                document["outcome"] != "PROVED" or
                not isinstance(document["control"], int) or
                isinstance(document["control"], bool)):
            raise ValueError("invalid exact event evidence control")
        return {
            "profile": document["profile"],
            "outcome": document["outcome"],
        }

    subject_resolver = {f_identity["id"]: copy.deepcopy(f_identity)}
    evidence_loader = lambda path: evidence_artifacts[path]
    evidence_validators = {
        "exact-event-replay@v1": replay_exact_event_evidence,
    }
    first_evidence_path = "prototype/fixtures/exact-event-control.json"
    v3_body = {
        "schema": K2.EVENT_V3_BODY_SCHEMA,
        "subject": K2.canonical_identity_reference(f_identity),
        "evidence_validity": "VALID",
        "reason_code": "exact_replay",
        "evidence": [{
            "path": first_evidence_path,
            "sha256": hashlib.sha256(
                evidence_artifacts[first_evidence_path]).hexdigest(),
            "profile": "exact-event-replay@v1",
            "outcome": "PROVED",
        }],
    }
    v3_event = K2.mint_validity_event_v3(v3_body, seq=1)
    K2.validate_validity_event_v3(
        v3_event,
        expected_seq=1,
        subject_resolver=subject_resolver,
        evidence_artifact_loader=evidence_loader,
        evidence_validators=evidence_validators)
    jsonschema.validate(v3_event, event_v3_schema)
    assert (
        v3_event["canonical_identity"]["payload"]["subject"][
            "canonical_identity"] ==
        f_identity)
    assert "seq" not in v3_event["canonical_identity"]["payload"]
    assert K2.mint_validity_event_v3(
        v3_body, seq=19)["canonical_identity"] == (
            v3_event["canonical_identity"])

    v3_two_evidence = copy.deepcopy(v3_body)
    second_evidence_path = (
        "prototype/fixtures/exact-event-control-2.json")
    v3_two_evidence["evidence"].append({
        "path": second_evidence_path,
        "sha256": hashlib.sha256(
            evidence_artifacts[second_evidence_path]).hexdigest(),
        "profile": "exact-event-replay@v1",
        "outcome": "PROVED",
    })
    v3_reversed_evidence = copy.deepcopy(v3_two_evidence)
    v3_reversed_evidence["evidence"].reverse()
    v3_order_a = K2.mint_validity_event_v3(
        v3_two_evidence, seq=1)
    v3_order_b = K2.mint_validity_event_v3(
        v3_reversed_evidence, seq=7)
    assert (
        v3_order_a["canonical_identity"] ==
        v3_order_b["canonical_identity"])
    K2.validate_validity_event_v3(
        v3_order_a,
        subject_resolver=subject_resolver,
        evidence_artifact_loader=evidence_loader,
        evidence_validators=evidence_validators)

    rejects(
        lambda: K2.mint_validity_event_v3(event_body, seq=1),
        "v3 detached subject string and payload hash",
        "invalid v3")
    mismatched_reference = K2.canonical_identity_reference(f_identity)
    mismatched_reference["id"] = changed_signature["id"]
    rejects(
        lambda: K2.validate_identity_reference(mismatched_reference),
        "identity reference address/envelope mismatch",
        "address/envelope")
    rejects(
        lambda: K2.validate_validity_event_v3(
            v3_event,
            subject_resolver={f_identity["id"]: changed_signature},
            evidence_artifact_loader=evidence_loader,
            evidence_validators=evidence_validators),
        "resolved v3 subject differs from embedded envelope",
        "differs from the expected envelope")
    rejects(
        lambda: K2.validate_validity_event_v3(
            v3_event,
            subject_resolver={},
            evidence_artifact_loader=evidence_loader,
            evidence_validators=evidence_validators),
        "unresolved v3 subject",
        "does not resolve")
    rejects(
        lambda: K2.validate_validity_event_v3(
            v3_event,
            subject_resolver=subject_resolver,
            evidence_artifact_loader=lambda _path: b"changed",
            evidence_validators=evidence_validators),
        "changed v3 evidence bytes",
        "bytes changed")
    rejects(
        lambda: K2.validate_validity_event_v3(
            v3_event,
            subject_resolver=subject_resolver,
            evidence_artifact_loader=evidence_loader,
            evidence_validators={}),
        "unregistered v3 evidence replay profile",
        "lacks a released validator")
    rejects(
        lambda: K2.validate_validity_event_v3(
            v3_event,
            subject_resolver=subject_resolver,
            evidence_artifact_loader=evidence_loader,
            evidence_validators={
                "exact-event-replay@v1": lambda _raw: {
                    "profile": "exact-event-replay@v1",
                    "outcome": "FAILED",
                },
            }),
        "v3 evidence replay outcome mismatch",
        "does not establish")

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "validity_events_v3.jsonl")
        quarantine = os.path.join(root, "quarantine")
        v3_validation = {
            "subject_resolver": subject_resolver,
            "evidence_artifact_loader": evidence_loader,
            "evidence_validators": evidence_validators,
        }
        first = K2.publish_validity_event_log_v3(
            [v3_event], target, quarantine, **v3_validation)
        assert first == {
            "events": 1, "published": True, "idempotent": False}
        raw = open(target, "rb").read()
        repeat = K2.publish_validity_event_log_v3(
            [copy.deepcopy(v3_event)],
            target,
            quarantine,
            **v3_validation)
        assert repeat == {
            "events": 1, "published": False, "idempotent": True}
        changed_body = copy.deepcopy(v3_body)
        changed_body["reason_code"] = "different_exact_reason"
        changed_event = K2.mint_validity_event_v3(
            changed_body, seq=1)
        rejects(
            lambda: K2.publish_validity_event_log_v3(
                [changed_event],
                target,
                quarantine,
                **v3_validation),
            "existing v3 event log mutation",
            "preserved as")
        assert open(target, "rb").read() == raw
        assert _quarantine_count(quarantine) == 1

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "validity_events_v3.jsonl")
        duplicate_v3_event = K2.mint_validity_event_v3(
            v3_body, seq=2)
        rejects(
            lambda: K2.publish_validity_event_log_v3(
                [v3_event, duplicate_v3_event],
                target,
                subject_resolver=subject_resolver,
                evidence_artifact_loader=evidence_loader,
                evidence_validators=evidence_validators),
            "same v3 scientific event at another sequence",
            "multiple sequence positions")
        assert not os.path.exists(target)

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "validity_events_v2.jsonl")
        quarantine = os.path.join(root, "quarantine")
        first = K2.publish_validity_event_log(
            [event], target, quarantine)
        assert first == {
            "events": 1, "published": True, "idempotent": False}
        raw = open(target, "rb").read()
        repeat = K2.publish_validity_event_log(
            [copy.deepcopy(event)], target, quarantine)
        assert repeat == {
            "events": 1, "published": False, "idempotent": True}
        mutated = copy.deepcopy(event)
        mutated["canonical_identity"]["payload"][
            "reason_code"] = "mutated"
        rejects(
            lambda: K2.publish_validity_event_log(
                [mutated], target, quarantine),
            "mutated event identity",
            "digest")
        assert open(target, "rb").read() == raw

    with tempfile.TemporaryDirectory() as root:
        target = os.path.join(root, "validity_events_v2.jsonl")
        rejects(
            lambda: K2.publish_validity_event_log(
                [event, event_at_other_position], target),
            "same scientific event repeated at another sequence",
            "multiple sequence positions")
        assert not os.path.exists(target)

    # Simulate a serialized caller losing the final hard-link race to an
    # identical complete log.  The no-overwrite writer re-enters exact-byte
    # idempotence instead of reporting a partial publication.
    original_link = K2.os.link
    try:
        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "validity_events_v2.jsonl")

            def concurrent_identical_link(source, destination):
                original_link(source, destination)
                raise FileExistsError(destination)

            K2.os.link = concurrent_identical_link
            raced = K2.publish_validity_event_log([event], target)
            assert raced == {
                "events": 1,
                "published": False,
                "idempotent": True,
            }
            assert open(target, "rb").read() == (
                CI.canonical_bytes(event) + b"\n")
    finally:
        K2.os.link = original_link

    # Deterministically exercise a true equal-full-digest/different-preimage
    # collision at both scientific writer boundaries.
    original_digest = CI._identity_digest
    CI._identity_digest = lambda _envelope: "a" * 64
    try:
        collision_a = K2.mint_spine_identity(
            "F", labels, unit, tensor,
            canonical_f_orbit_signature=f_signature)
        collision_b = K2.mint_spine_identity(
            "F", labels, unit, tensor,
            canonical_f_orbit_signature=joint_signature)
        assert collision_a["id"] == collision_b["id"]
        collision_based_ring = collision_a["payload"][
            "based_ring_identity"]
        collision_origin = _category_origin(
            collision_based_ring, origin_artifacts)
        collision_origins = {
            collision_based_ring["id"]: collision_origin,
        }
        record_a = dict(f_record, canonical_identity=collision_a)
        record_b = dict(
            f_record,
            spine_id="SP-" + "9" * 16,
            representative="SOLVED:R2_z2/F-2",
            members=["SOLVED:R2_z2/F-2"],
            canonical_identity=collision_b)
        docs = [
            K2.spine_document_from_record(
                record_a,
                provenance,
                {},
                collision_origins,
                **origin_validation),
            K2.spine_document_from_record(
                record_b,
                provenance,
                {},
                collision_origins,
                **origin_validation),
        ]
        rejects(
            lambda: K2.validate_spine_set(
                docs, **origin_validation),
            "forced full spine digest collision",
            "different canonical bytes")
        with tempfile.TemporaryDirectory() as root:
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: K2.publish_spine_set(
                    docs,
                    os.path.join(root, "spines"),
                    quarantine,
                    **origin_validation),
                "forced full spine digest collision at writer",
                "preserved as")
            assert _quarantine_count(quarantine) == 1
            assert not os.path.exists(os.path.join(root, "spines"))

        body_b = copy.deepcopy(event_body)
        body_b["subject_id"] = "NOCAT:R2_other"
        event_a = K2.mint_validity_event(event_body, seq=1)
        event_b = K2.mint_validity_event(body_b, seq=2)
        assert event_a["event_id"] == event_b["event_id"]
        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "validity-events.jsonl")
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: K2.publish_validity_event_log(
                    [event_a, event_b], target, quarantine),
                "forced full event digest collision",
                "preserved as")
            assert _quarantine_count(quarantine) == 1
            assert not os.path.exists(target)

        collision_v3_body_a = copy.deepcopy(v3_body)
        collision_v3_body_a["subject"] = (
            K2.canonical_identity_reference(collision_a))
        collision_v3_body_b = copy.deepcopy(collision_v3_body_a)
        collision_v3_body_b["reason_code"] = (
            "different_body_under_forced_digest")
        collision_v3_a = K2.mint_validity_event_v3(
            collision_v3_body_a, seq=1)
        collision_v3_b = K2.mint_validity_event_v3(
            collision_v3_body_b, seq=2)
        assert collision_v3_a["event_id"] == collision_v3_b["event_id"]
        with tempfile.TemporaryDirectory() as root:
            target = os.path.join(root, "validity-events-v3.jsonl")
            quarantine = os.path.join(root, "quarantine")
            rejects(
                lambda: K2.publish_validity_event_log_v3(
                    [collision_v3_a, collision_v3_b],
                    target,
                    quarantine,
                    subject_resolver={
                        collision_a["id"]: collision_a,
                    },
                    evidence_artifact_loader=evidence_loader,
                    evidence_validators=evidence_validators),
                "forced full v3 event digest collision",
                "preserved as")
            assert _quarantine_count(quarantine) == 1
            assert not os.path.exists(target)
    finally:
        CI._identity_digest = original_digest

    # The test never writes the fixed path above because validation rejects
    # the collision before publication.
    assert hashlib.sha256(
        CI.canonical_envelope_bytes(
            f_identity["domain"], "SP", f_identity["payload"])
    ).hexdigest() == f_identity["digest"]

    print(
        "kb_identity_v2_test: canonical N, full-preimage spine/event "
        "documents, reference closure, atomic sets, and collisions pass")


if __name__ == "__main__":
    main()
