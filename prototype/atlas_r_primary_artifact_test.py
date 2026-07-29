"""Adversarial controls for the ADR 0034 proposal-only R slice."""

import copy
from fractions import Fraction
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_n_primary_artifact as N
import atlas_n_primary_artifact_test as N_TEST
import atlas_r_primary_artifact as R
import atlas_subject_artifact_registry_v5 as SUBJECTS
import atlas_validator_component_registry_v5 as COMPONENTS
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_artifact_v4 as IDENTITIES


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
A4_LEGACY = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
A4_GAUGE_DRIVER = os.path.join(
    HERE, "jl", "atlas_r_gauged_fixture_v3_driver.jl")


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid R artifact behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _rat(value):
    value = Fraction(value)
    return {"rat": [value.numerator, value.denominator]}


def _compact_blob(parent, entries):
    return {
        "schema": R.BLOB_SCHEMA,
        "encoding_profile": R.STRICT_UNIT_ENCODING,
        "f_logical_presentation": copy.deepcopy(parent),
        "indexing_profile": R.INDEXING_PROFILE,
        "fusion_space_basis_profile": R.FUSION_SPACE_BASIS,
        "source_basis_profile": R.SOURCE_BASIS,
        "target_basis_profile": R.TARGET_BASIS,
        "braiding_direction": R.BRAIDING_DIRECTION,
        "unit_reconstruction": R.UNIT_RECONSTRUCTION,
        "gauge_action": R.GAUGE_ACTION,
        "value_language": R.VALUE_LANGUAGE,
        "coordinate_order": R.COORDINATE_ORDER,
        "omitted_coordinate_semantics": R.STRICT_UNIT_OMISSION,
        "entries": copy.deepcopy(entries),
    }


def _dense_blob(compact):
    universe, values = R._decode_document(compact)
    dense = copy.deepcopy(compact)
    dense["encoding_profile"] = R.DENSE_ENCODING
    dense["omitted_coordinate_semantics"] = R.DENSE_OMISSION
    dense["entries"] = [
        R._entry_from_key(key, values[key]) for key in universe]
    return dense


def _pointed_r_entries(order, value):
    labels = ["g%d" % item for item in range(order)]
    return [
        {
            "a": labels[a],
            "b": labels[b],
            "c": labels[(a + b) % order],
            "source_row": 1,
            "target_column": 1,
            "value": value(a, b),
        }
        for a in range(1, order) for b in range(1, order)
    ]


def _pointed_f(order, f_value):
    n_parent, n_proposition = F_TEST._pointed_n(order)
    document = F_TEST._compact_blob(
        n_parent, F_TEST._pointed_entries(order, f_value))
    decoding = F.decode_f_blob(_raw(document))
    proposition = F.build_validity_proposition(
        decoding["logical_presentation"], n_proposition)
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _a4_gauged_exact_spec():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for the A4 control")
    with tempfile.TemporaryDirectory() as temporary:
        output = os.path.join(temporary, "a4-gauged-exact.spec.json")
        subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                A4_GAUGE_DRIVER,
                A4_LEGACY,
                output,
            ],
            cwd=REPO,
            check=True)
        with open(output, encoding="utf-8") as handle:
            return DBS.validate_spec_v3(json.load(handle))


def main():
    identity_registry, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert IDENTITIES.registry_semantic_sha256() == (
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert identity_registry["activation"] == "proposal-only"
    assert identity_registry["product_authority"] is False
    assert identity_registry["compatibility_dispositions"][0]["status"] == (
        "compatibility_only_pending_item_accounted_migration")
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate R identity overlay was treated as released")
    changed_identity_registry = copy.deepcopy(identity_registry)
    changed_identity_registry["additional_entries"][0]["namespace"] = "PB"
    rejects(
        lambda: IDENTITIES.validate_registry(changed_identity_registry),
        "registered R identity entry semantics were mutable")

    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    subject_binding = SUBJECTS.r_binding(subject_registry)
    assert subject_binding["artifact_subject_binding_profile"] == (
        "local-braided-validity-precedes-claim-required-joint-equivalence@v1")
    assert subject_binding["semantic_subject_resolution"][1]["status"] == (
        "unresolved_general_matrix_equivalence_v2")
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate R subject/artifact overlay was treated as released")

    # The semion supplies a non-rational exact R root.  Dense and strict-unit
    # encodings are physically distinct but decode to the same complete
    # logical function and therefore the same local proposition.
    semion_f, semion_f_proposition = _pointed_f(
        2, lambda _a, _b, _c: _rat(-1))
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    compact_document = _compact_blob(
        semion_f,
        _pointed_r_entries(2, lambda _a, _b: positive_i))
    dense_document = _dense_blob(compact_document)
    compact_raw = _raw(compact_document)
    dense_raw = _raw(dense_document)
    compact = R.decode_r_blob(compact_raw)
    dense = R.decode_r_blob(dense_raw)
    R.validate_decoding(compact_raw, compact)
    R.validate_decoding(dense_raw, dense)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    assert compact["profile_validity_established"] is False
    assert compact["semantic_subject_minted"] is False
    assert compact["released_authority"] is False
    assert compact["product_authority"] is False

    reordered_document = copy.deepcopy(dense_document)
    reordered_document["entries"].reverse()
    reordered = R.decode_r_blob(_raw(reordered_document))
    assert reordered["physical_blob"]["id"] != compact["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], compact["logical_presentation"])

    semion_proposition = R.build_validity_proposition(
        compact["logical_presentation"], semion_f_proposition)
    assert semion_proposition["payload"]["outcome"] == "PROVED_VALID"
    replay = semion_proposition["payload"]["ordinary_and_independent_replay"]
    assert replay["ordinary"]["outcome"] == "PROVED"
    assert replay["independent"]["outcome"] == "PROVED"
    assert replay["semantic_equivalence_computed"] is False
    assert semion_proposition["payload"]["semantic_subject"] is None
    assert semion_proposition["payload"]["modularity_computed"] is False
    assert semion_proposition["payload"]["ribbon_refinement_computed"] is False
    assert semion_proposition["payload"][
        "semantic_identity_resolution"]["status"] == (
            "PENDING_CONTENT_BOUND_JOINT_FR_EQUIVALENCE_COMPONENT")
    rejects(
        lambda: R.semantic_subject_from_proposition(semion_proposition),
        "local validity minted a braided semantic subject without equivalence")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert component_registry["scope_completion"] == (
        "n-and-f-local-validity-plus-scalar-f-subject-and-r-local-"
        "validity-candidates-no-global-role-closed")
    assert {
        row["role"] for row in component_registry["supplemental_components"]
    } == {
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator",
    }
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="r_coordinates")
    primary_validator = COMPONENTS.resolve_component(
        "primary_artifact_validator", scope="r_coordinates")
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator",
        scope="braided_fusion_category_local_validity")
    component_decoding = parser(compact_raw)
    primary_validator(compact_raw, component_decoding)
    proposition_validator(semion_proposition)
    role_scopes = (
        ("artifact_parser", "r_coordinates"),
        ("primary_artifact_validator", "r_coordinates"),
        ("proposition_validator", "braided_fusion_category_local_validity"),
    )
    component_bindings = [
        COMPONENTS.component_binding(role, scope=scope)
        for role, scope in role_scopes]
    assert len({identity["id"] for identity in component_bindings}) == 3
    for identity, (role, scope) in zip(component_bindings, role_scopes):
        COMPONENTS.validate_component_binding(
            identity, role, scope=scope)
    rejects(
        lambda: COMPONENTS.resolve_component(
            "subject_and_parent_validator", scope="r_coordinates"),
        "unimplemented R semantic-subject component was resolved")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "artifact_parser", scope="f_coordinates"),
        "R-scoped component was resolved for F")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate R component overlay was treated as released")

    # Rank one has no independent nonunit R coordinate, but its complete
    # logical function contains the reconstructed unit identity coordinate.
    rank_one_f, rank_one_f_proposition = _pointed_f(
        1, lambda _a, _b, _c: _rat(1))
    rank_one = R.decode_r_blob(_raw(_compact_blob(rank_one_f, [])))
    rank_one_payload = rank_one["logical_presentation"]["payload"]
    assert rank_one_payload["independent_nonunit_coordinate_count"] == 0
    assert len(rank_one_payload["coordinates"]) == 1
    assert rank_one_payload["coordinates"][0]["value"] == _rat(1)
    assert R.build_validity_proposition(
        rank_one["logical_presentation"],
        rank_one_f_proposition)["payload"]["outcome"] == "PROVED_VALID"

    # Complete singular and invertible-but-hexagon-inconsistent tables are
    # mathematical counterexamples, not missing inputs or operational errors.
    singular_document = _compact_blob(
        semion_f, _pointed_r_entries(2, lambda _a, _b: _rat(0)))
    singular = R.decode_r_blob(_raw(singular_document))
    singular_proposition = R.build_validity_proposition(
        singular["logical_presentation"], semion_f_proposition)
    assert singular_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["ordinary"]["outcome"] == (
            "DISPROVED")
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["independent"]["outcome"] == (
            "DISPROVED")

    wrong_hexagon_document = _compact_blob(
        semion_f, _pointed_r_entries(2, lambda _a, _b: _rat(2)))
    wrong_hexagon = R.decode_r_blob(_raw(wrong_hexagon_document))
    wrong_hexagon_proposition = R.build_validity_proposition(
        wrong_hexagon["logical_presentation"], semion_f_proposition)
    assert wrong_hexagon_proposition["payload"]["outcome"] == "PROVED_INVALID"

    # A normalized asymmetric vertex-basis change simultaneously changes F
    # and R.  Both exact implementations accept the resulting nontrivial
    # rational presentation, exercising the declared relative gauge action.
    def cochain(a, b):
        if a == 0 or b == 0:
            return Fraction(1)
        return Fraction(2) if (a, b) == (1, 2) else Fraction(1)

    def gauged_f(a, b, c):
        return _rat(
            cochain(a, b) * cochain((a + b) % 3, c) /
            (cochain(b, c) * cochain(a, (b + c) % 3)))

    def gauged_r(a, b):
        return _rat(cochain(a, b) / cochain(b, a))

    z3_source_f, z3_source_f_proposition = _pointed_f(
        3, lambda _a, _b, _c: _rat(1))
    z3_gauged_f, z3_gauged_f_proposition = _pointed_f(3, gauged_f)
    z3_source = R.decode_r_blob(_raw(_compact_blob(
        z3_source_f,
        _pointed_r_entries(3, lambda _a, _b: _rat(1)))))
    z3_gauged = R.decode_r_blob(_raw(_compact_blob(
        z3_gauged_f, _pointed_r_entries(3, gauged_r))))
    assert z3_source["logical_presentation"]["id"] != (
        z3_gauged["logical_presentation"]["id"])
    assert R.build_validity_proposition(
        z3_source["logical_presentation"],
        z3_source_f_proposition)["payload"]["outcome"] == "PROVED_VALID"
    assert R.build_validity_proposition(
        z3_gauged["logical_presentation"],
        z3_gauged_f_proposition)["payload"]["outcome"] == "PROVED_VALID"

    # Vec(S3) has a complete valid trivial associator, but its noncommutative
    # fusion tensor forbids any braiding.  Rectangular source/target block
    # dimensions remain explicit even when their coordinate product is empty;
    # both replays must prove non-braidedness rather than report missing input.
    s3_n = N.decode_n_blob(_raw(N_TEST._dense_s3_group_ring()))
    s3_n_proposition = N.build_validity_proposition(
        s3_n["logical_presentation"])
    assert s3_n_proposition["payload"]["outcome"] == "PROVED_VALID"
    s3_f_universe = F._coordinate_universe(s3_n["logical_presentation"])
    s3_unit = s3_n["logical_presentation"]["payload"]["unit_label"]
    s3_f_document = F_TEST._compact_blob(
        s3_n["logical_presentation"], [
            F._entry_from_key(key, _rat(1))
            for key in s3_f_universe
            if s3_unit not in key[:3]
        ])
    s3_f = F.decode_f_blob(_raw(s3_f_document))
    s3_f_proposition = F.build_validity_proposition(
        s3_f["logical_presentation"], s3_n_proposition)
    assert s3_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    s3_r_universe = R._coordinate_universe(s3_f["logical_presentation"])
    s3_r_document = _compact_blob(
        s3_f["logical_presentation"], [
            R._entry_from_key(key, _rat(1))
            for key in s3_r_universe
            if key[0] != s3_unit and key[1] != s3_unit
        ])
    s3_r = R.decode_r_blob(_raw(s3_r_document))
    assert any(
        block["source_dimension"] != block["target_dimension"]
        for block in s3_r["logical_presentation"]["payload"][
            "braiding_blocks"])
    s3_r_proposition = R.build_validity_proposition(
        s3_r["logical_presentation"], s3_f_proposition)
    assert s3_r_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert s3_r_proposition["payload"][
        "ordinary_and_independent_replay"]["ordinary"]["outcome"] == (
            "DISPROVED")
    assert s3_r_proposition["payload"][
        "ordinary_and_independent_replay"]["independent"]["outcome"] == (
            "DISPROVED")

    # A non-diagonal GL(2) gauge of the independently constructed Rep(A4)
    # fixture produces a nonsymmetric R^{3,3}_3 block.  This catches hidden
    # transpose or reversed-gauge conventions in the genuine-multiplicity
    # path, while making no semantic equivalence claim.
    a4_spec = _a4_gauged_exact_spec()
    assert any(row[3] == 2 for row in a4_spec["N"])
    a4_parent, a4_parent_proposition = F_TEST._n_from_spec(a4_spec)
    a4_f_document = F.blob_document_from_spec_v3(a4_spec, a4_parent)
    a4_f = F.decode_f_blob(_raw(a4_f_document))
    a4_f_proposition = F.build_validity_proposition(
        a4_f["logical_presentation"], a4_parent_proposition)
    assert a4_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    a4_r_document = R.blob_document_from_spec_v3(
        a4_spec, a4_f["logical_presentation"])
    a4_r = R.decode_r_blob(_raw(a4_r_document))
    r333 = {
        (entry["source_row"], entry["target_column"]): entry["value"]
        for entry in a4_r["logical_presentation"]["payload"]["coordinates"]
        if (entry["a"], entry["b"], entry["c"]) == ("3", "3", "3")
    }
    assert r333[(1, 2)] != r333[(2, 1)]
    a4_proposition = R.build_validity_proposition(
        a4_r["logical_presentation"], a4_f_proposition)
    assert a4_proposition["payload"]["outcome"] == "PROVED_VALID"
    resolution = a4_proposition["payload"]["semantic_identity_resolution"]
    assert resolution["genuine_multiplicity"] is True
    assert resolution["computed"] is False
    assert resolution["status"] == (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2")

    incomplete = copy.deepcopy(compact_document)
    incomplete["entries"].pop()
    rejects(
        lambda: R.decode_r_blob(_raw(incomplete)),
        "nonunit R coordinate was omitted")
    duplicate = copy.deepcopy(compact_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    rejects(
        lambda: R.decode_r_blob(_raw(duplicate)),
        "logical R matrix coordinate was repeated")
    outside = copy.deepcopy(compact_document)
    outside["entries"][0]["source_row"] = 2
    rejects(
        lambda: R.decode_r_blob(_raw(outside)),
        "out-of-range R multiplicity index was accepted")
    wrong_unit = copy.deepcopy(dense_document)
    unit_entry = next(
        entry for entry in wrong_unit["entries"]
        if "g0" in (entry["a"], entry["b"]))
    unit_entry["value"] = _rat(0)
    rejects(
        lambda: R.decode_r_blob(_raw(wrong_unit)),
        "explicit R entry contradicted strict-unit reconstruction")
    hidden_semantics = copy.deepcopy(compact_document)
    hidden_semantics["omitted_coordinate_semantics"] = R.DENSE_OMISSION
    rejects(
        lambda: R.decode_r_blob(_raw(hidden_semantics)),
        "compact R omission semantics were changed")
    rejects(
        lambda: R.decode_r_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: R.decode_r_blob(
            b'{"schema":"atlas-r-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-r-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    # The transport adapter must reproduce the exact F parent rather than
    # accepting an R table next to a merely label-compatible associator.
    mismatched_spec = copy.deepcopy(a4_spec)
    first_f_key = next(iter(mismatched_spec["F"]))
    mismatched_spec["F"][first_f_key] = _rat(0)
    rejects(
        lambda: R.blob_document_from_spec_v3(
            mismatched_spec, a4_f["logical_presentation"]),
        "R transport accepted a different exact F parent")

    rejects(
        lambda: R.build_validity_proposition(
            compact["logical_presentation"], z3_source_f_proposition),
        "R validity used a different F proposition")
    tampered_logical = copy.deepcopy(compact["logical_presentation"])
    tampered_logical["payload"]["coordinates"][-1]["value"] = _rat(-1)
    rejects(
        lambda: R.validate_logical_presentation_identity(tampered_logical),
        "R logical identity payload changed without remint")
    tampered_proposition_payload = copy.deepcopy(semion_proposition["payload"])
    tampered_proposition_payload["outcome"] = "PROVED_INVALID"
    reminted_tamper = CI.mint_identity(
        semion_proposition["domain"], semion_proposition["namespace"],
        tampered_proposition_payload)
    rejects(
        lambda: R.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed exact R proposition replay")

    original_replay = R._run_replays
    try:
        R._run_replays = lambda _logical: {
            "schema": R.REPLAY_SCHEMA,
            "ordinary": {
                "checker": "mutation-ordinary",
                "outcome": "PROVED",
                "detail": "mutation"},
            "independent": {
                "checker": "mutation-independent",
                "outcome": "DISPROVED",
                "detail": "mutation"},
            "semantic_equivalence_computed": False,
            "released_authority": False,
            "product_authority": False,
        }
        rejects(
            lambda: R.build_validity_proposition(
                compact["logical_presentation"], semion_f_proposition),
            "ordinary/independent R disagreement was ignored")
    finally:
        R._run_replays = original_replay

    print(
        "atlas_r_primary_artifact_test: dense/strict-unit physical "
        "separation, complete scalar and genuine-multiplicity logical "
        "universes, two exact local-braiding replays, exact-root, relative "
        "gauge, rank-one, noncommutative Vec(S3), non-diagonal Rep(A4), and "
        "adversarial controls pass")


if __name__ == "__main__":
    main()
