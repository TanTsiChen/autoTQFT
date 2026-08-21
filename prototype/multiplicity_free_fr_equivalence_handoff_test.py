#!/usr/bin/env python3
"""Focused, no-Julia controls for the scalar F/R fibre handoff."""

import copy

import canonical_identity as CI
import multiplicity_free_fr_equivalence_handoff as HANDOFF
import solver_verifier_complete_based_ring_isomorphism as FIBRE


ONE = {"rat": [1, 1]}
MINUS_ONE = {"rat": [-1, 1]}


def _group_spec(labels, unit, multiply):
    rows = []
    tensor = {}
    for a in labels:
        for b in labels:
            c = multiply(a, b)
            rows.append([a, b, c, 1])
            tensor[(a, b, c)] = 1
    fkeys, rkeys, _vertices, _fm, _jm = HANDOFF.C7._coordinate_data(
        labels, unit, tensor)
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "focused-handoff-control",
        "cat": "focused-handoff-control",
        "labels": labels,
        "unit": unit,
        "N": rows,
        "F": {"|".join(key): copy.deepcopy(ONE) for key in fkeys},
        "R": {"|".join(key): copy.deepcopy(ONE) for key in rkeys},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _zn(order):
    labels = [str(index) for index in range(order)]
    return _group_spec(
        labels, "0",
        lambda left, right: str((int(left) + int(right)) % order))


def _v4():
    labels = ["0", "a", "b", "c"]
    vector = {"0": (0, 0), "a": (1, 0), "b": (0, 1), "c": (1, 1)}
    inverse = {value: key for key, value in vector.items()}
    return _group_spec(
        labels, "0",
        lambda left, right: inverse[
            (vector[left][0] ^ vector[right][0],
             vector[left][1] ^ vector[right][1])])


def _subject(spec):
    return HANDOFF._based_ring_subject(spec)


def _fibre(left, right):
    return FIBRE.enumerate_complete_fibre(_subject(left), _subject(right))


def _must_reject(action, label):
    try:
        action()
    except HANDOFF.MultiplicityFreeFRHandoffRejected:
        return
    raise AssertionError(label)


def _callpoint_one_faults(handoff, candidate, fibre):
    validate_route = HANDOFF.validate_handoff
    build_route = HANDOFF.build_handoff
    checked = 0
    pairs = (
        ("CI.loads_exact_json", HANDOFF.CI, "loads_exact_json",
         HANDOFF, "_PRODUCTION_CI_LOADS_EXACT_JSON"),
        ("CI.canonical_json", HANDOFF.CI, "canonical_json",
         HANDOFF, "_PRODUCTION_CI_CANONICAL_JSON"),
        ("CI.canonical_bytes", HANDOFF.CI, "canonical_bytes",
         HANDOFF, "_PRODUCTION_CI_CANONICAL_BYTES"),
        ("jsonschema.Draft202012Validator", HANDOFF.jsonschema,
         "Draft202012Validator", HANDOFF,
         "_PRODUCTION_JSONSCHEMA_VALIDATOR_CLASS"),
        ("hashlib.sha256", HANDOFF.hashlib, "sha256",
         HANDOFF, "_PRODUCTION_HASHLIB_SHA256"),
        ("DBS.validate_spec_v3", HANDOFF.DBS, "validate_spec_v3",
         HANDOFF, "_PRODUCTION_DBS_VALIDATE_SPEC_V3"),
        ("C7._coordinate_data", HANDOFF.C7, "_coordinate_data",
         HANDOFF, "_PRODUCTION_C7_COORDINATE_DATA"),
        ("FIBRE.replay_result", HANDOFF.FIBRE, "replay_result",
         HANDOFF, "_PRODUCTION_FIBRE_REPLAY_RESULT"),
        ("_reject", HANDOFF, "_reject",
         HANDOFF, "_PRODUCTION_REJECT"),
        ("_copy_exact", HANDOFF, "_copy_exact",
         HANDOFF, "_PRODUCTION_COPY_EXACT"),
        ("_canonical_bytes", HANDOFF, "_canonical_bytes",
         HANDOFF, "_PRODUCTION_CANONICAL_BYTES"),
        ("_sha256", HANDOFF, "_sha256",
         HANDOFF, "_PRODUCTION_SHA256"),
        ("_schema_validator", HANDOFF, "_schema_validator",
         HANDOFF, "_PRODUCTION_SCHEMA_VALIDATOR"),
        ("_handoff_id", HANDOFF, "_handoff_id",
         HANDOFF, "_PRODUCTION_HANDOFF_ID"),
        ("_based_ring_subject", HANDOFF, "_based_ring_subject",
         HANDOFF, "_PRODUCTION_BASED_RING_SUBJECT"),
        ("_validate_complete_scalar_braided_presentation", HANDOFF,
         "_validate_complete_scalar_braided_presentation", HANDOFF,
         "_PRODUCTION_VALIDATE_PRESENTATION"),
        ("_presentation_envelope", HANDOFF, "_presentation_envelope",
         HANDOFF, "_PRODUCTION_PRESENTATION_ENVELOPE"),
        ("_body", HANDOFF, "_body",
         HANDOFF, "_PRODUCTION_BODY"),
        ("_build_handoff_core", HANDOFF, "_build_handoff_core",
         HANDOFF, "_PRODUCTION_BUILD_HANDOFF_CORE"),
        ("_validate_handoff_core", HANDOFF, "_validate_handoff_core",
         HANDOFF, "_PRODUCTION_VALIDATE_HANDOFF_CORE"),
        ("_require_production_callpoints", HANDOFF,
         "_require_production_callpoints", HANDOFF,
         "_PRODUCTION_REQUIRE_PRODUCTION_CALLPOINTS"),
        ("_bind_public_routes", HANDOFF, "_bind_public_routes",
         HANDOFF, "_PRODUCTION_BIND_PUBLIC_ROUTES"),
        ("build_handoff", HANDOFF, "build_handoff",
         HANDOFF, "_PRODUCTION_BUILD_HANDOFF"),
        ("validate_handoff", HANDOFF, "validate_handoff",
         HANDOFF, "_PRODUCTION_VALIDATE_HANDOFF"),
    )
    for label, direct_owner, direct_name, alias_owner, alias_name in pairs:
        direct = getattr(direct_owner, direct_name)
        alias = getattr(alias_owner, alias_name)
        for targets in (
                ((direct_owner, direct_name),),
                ((alias_owner, alias_name),),
                ((direct_owner, direct_name), (alias_owner, alias_name))):
            entered = []

            def forged(*_args, **_kwargs):
                entered.append(True)
                raise AssertionError("forged callpoint entered")

            try:
                for owner, name in targets:
                    setattr(owner, name, forged)
                _must_reject(
                    lambda: validate_route(handoff),
                    label + " replacement was accepted")
                assert entered == []
                checked += 1
            finally:
                setattr(direct_owner, direct_name, direct)
                setattr(alias_owner, alias_name, alias)

    # Exercise the build-to-validate edge itself, not only the public-route
    # guard reached through a saved validate closure.
    direct = HANDOFF.validate_handoff
    alias = HANDOFF._PRODUCTION_VALIDATE_HANDOFF
    for targets in (
            ((HANDOFF, "validate_handoff"),),
            ((HANDOFF, "_PRODUCTION_VALIDATE_HANDOFF"),),
            ((HANDOFF, "validate_handoff"),
             (HANDOFF, "_PRODUCTION_VALIDATE_HANDOFF"))):
        entered = []

        def forged_validate(*_args, **_kwargs):
            entered.append(True)
            raise AssertionError("forged build validator entered")

        try:
            for owner, name in targets:
                setattr(owner, name, forged_validate)
            _must_reject(
                lambda: build_route(candidate, candidate, fibre),
                "forged build-to-validate edge was accepted")
            assert entered == []
            checked += 1
        finally:
            HANDOFF.validate_handoff = direct
            HANDOFF._PRODUCTION_VALIDATE_HANDOFF = alias
    assert checked == 75


def main():
    z3 = _zn(3)
    z3_fibre = _fibre(z3, z3)
    assert z3_fibre["mapping_count"] == 2
    handoff = HANDOFF.build_handoff(z3, z3, z3_fibre)
    assert HANDOFF.validate_handoff(handoff) == handoff
    body = handoff["body"]
    assert body["routing_status"] == (
        "NONEMPTY_COMPLETE_N_FIBRE_EXACT_C7_REQUIRED")
    assert body["mapping_count"] == 2
    assert body["completeness_certificate"][
        "nonempty_fibre_interpreted_as_equivalence"] is False
    assert all(body[field] is False for field in HANDOFF._FALSE_AUTHORITIES)
    _callpoint_one_faults(handoff, z3, z3_fibre)

    # A changed exact F value leaves the same nonempty N fibre and therefore
    # still requires C7.  This is the central anti-collapse control.
    changed_f = copy.deepcopy(z3)
    changed_f["F"][next(iter(changed_f["F"]))] = MINUS_ONE
    changed = HANDOFF.build_handoff(changed_f, z3, z3_fibre)
    assert changed["body"]["routing_status"] == body["routing_status"]
    assert changed["body"]["candidate_presentation"]["sha256"] != (
        body["candidate_presentation"]["sha256"])

    z4 = _zn(4)
    v4 = _v4()
    empty_fibre = _fibre(z4, v4)
    assert empty_fibre["mapping_count"] == 0
    empty = HANDOFF.build_handoff(z4, v4, empty_fibre)
    assert empty["body"]["routing_status"] == (
        "EMPTY_COMPLETE_N_FIBRE_NO_C7_PAIR_EXECUTION")
    assert empty["body"]["category_equivalence_authority"] is False

    missing_r = copy.deepcopy(z3)
    missing_r["R"].pop(next(iter(missing_r["R"])))
    _must_reject(
        lambda: HANDOFF.build_handoff(missing_r, z3, z3_fibre),
        "missing complete R coordinate was accepted")

    unrecognised = copy.deepcopy(z3)
    unrecognised["unrecognised"] = ["unparsed-token"]
    _must_reject(
        lambda: HANDOFF.build_handoff(unrecognised, z3, z3_fibre),
        "unrecognised coordinate was accepted")

    noncanonical = copy.deepcopy(z3)
    noncanonical["R"][next(iter(noncanonical["R"]))] = {"rat": [2, 2]}
    _must_reject(
        lambda: HANDOFF.build_handoff(noncanonical, z3, z3_fibre),
        "noncanonical exact scalar was accepted")

    matrix = copy.deepcopy(z3)
    matrix["indexing"] = "multiplicity@v2"
    matrix["multiplicity_free"] = False
    _must_reject(
        lambda: HANDOFF.build_handoff(matrix, z3, z3_fibre),
        "matrix presentation entered the scalar route")

    forged_empty = copy.deepcopy(z3_fibre)
    forged_empty["complete_mapping_fibre"] = []
    forged_empty["mapping_count"] = 0
    _must_reject(
        lambda: HANDOFF.build_handoff(z3, z3, forged_empty),
        "forged empty N fibre was accepted")

    swapped_fibre = _fibre(v4, z4)
    _must_reject(
        lambda: HANDOFF.build_handoff(z4, v4, swapped_fibre),
        "reversed fibre direction was accepted")

    authority = copy.deepcopy(handoff)
    authority["body"]["category_equivalence_authority"] = True
    authority["handoff_id"] = HANDOFF._handoff_id(authority["body"])
    _must_reject(
        lambda: HANDOFF.validate_handoff(authority),
        "authority mutation was accepted")

    status = copy.deepcopy(handoff)
    status["body"]["routing_status"] = (
        "EMPTY_COMPLETE_N_FIBRE_NO_C7_PAIR_EXECUTION")
    status["handoff_id"] = HANDOFF._handoff_id(status["body"])
    _must_reject(
        lambda: HANDOFF.validate_handoff(status),
        "nonempty fibre was assigned the empty routing status")

    digest = copy.deepcopy(handoff)
    digest["body"]["candidate_presentation"]["sha256"] = "0" * 64
    digest["handoff_id"] = HANDOFF._handoff_id(digest["body"])
    _must_reject(
        lambda: HANDOFF.validate_handoff(digest),
        "presentation digest mutation was accepted")

    mapping = copy.deepcopy(handoff)
    mapping["body"]["mapping_count"] += 1
    mapping["handoff_id"] = HANDOFF._handoff_id(mapping["body"])
    _must_reject(
        lambda: HANDOFF.validate_handoff(mapping),
        "mapping-count mutation was accepted")

    bool_count = copy.deepcopy(handoff)
    bool_count["body"]["mapping_count"] = True
    bool_count["handoff_id"] = HANDOFF._handoff_id(bool_count["body"])
    _must_reject(
        lambda: HANDOFF.validate_handoff(bool_count),
        "bool-as-int mapping count was accepted")

    assert CI.canonical_bytes(HANDOFF.validate_handoff(handoff)) == (
        CI.canonical_bytes(handoff))
    print(
        "multiplicity-free F/R fibre handoff tests: PASS "
        "callpoint_one_faults=75 forged_entered=0")


if __name__ == "__main__":
    main()
