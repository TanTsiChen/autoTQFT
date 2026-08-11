"""Adversarial controls for the ADR 0034 proposal-only F slice."""

import copy
import json
import os
import subprocess
import tempfile

import jsonschema

import atlas_f_primary_artifact as F
import atlas_n_primary_artifact as N
import atlas_subject_artifact_registry_v3 as SUBJECTS
import atlas_validator_component_registry_v3 as COMPONENTS
import canonical_identity as CI
import db_schema as DBS
import identity_domain_registry_artifact_v3 as IDENTITIES


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
A4_LEGACY = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")
A4_LIFT_DRIVER = os.path.join(HERE, "jl", "atlas_f_fixture_v3_driver.jl")
F_REPLAY_DRIVER = os.path.join(
    HERE, "jl", "atlas_f_primary_artifact_driver.jl")
R_REPLAY_DRIVER = os.path.join(
    HERE, "jl", "atlas_r_primary_artifact_driver.jl")


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid F artifact behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _matrix_key(entry):
    return "|".join(
        [entry[field] for field in ("a", "b", "c", "d", "e", "f")] +
        [str(entry[field]) for field in (
            "alpha", "beta", "gamma", "delta")])


def _pointed_n(order):
    labels = ["g%d" % value for value in range(order)]
    coefficients = []
    for a in range(order):
        for b in range(order):
            coefficients.extend(
                1 if c == (a + b) % order else 0
                for c in range(order))
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": labels[0],
        "dual_labels": [labels[(-value) % order] for value in range(order)],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }
    decoding = N.decode_n_blob(_raw(document))
    proposition = N.build_validity_proposition(
        decoding["logical_presentation"])
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _rat(value):
    return {"rat": [value, 1]}


def _zeta3(exponent):
    exponent %= 3
    if exponent == 0:
        return _rat(1)
    return {
        "coeffs": [1, 1, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2 if exponent == 1 else 1,
    }


def _pointed_entries(order, value):
    labels = ["g%d" % item for item in range(order)]
    entries = []
    for a in range(1, order):
        for b in range(1, order):
            for c in range(1, order):
                entries.append({
                    "a": labels[a],
                    "b": labels[b],
                    "c": labels[c],
                    "d": labels[(a + b + c) % order],
                    "e": labels[(a + b) % order],
                    "f": labels[(b + c) % order],
                    "alpha": 1,
                    "beta": 1,
                    "gamma": 1,
                    "delta": 1,
                    "value": value(a, b, c),
                })
    return entries


def _compact_blob(parent, entries):
    return {
        "schema": F.BLOB_SCHEMA,
        "encoding_profile": F.STRICT_UNIT_ENCODING,
        "n_logical_presentation": copy.deepcopy(parent),
        "indexing_profile": F.INDEXING_PROFILE,
        "fusion_space_basis_profile": F.FUSION_SPACE_BASIS,
        "source_path_order": F.SOURCE_PATH_ORDER,
        "target_path_order": F.TARGET_PATH_ORDER,
        "associator_direction": F.ASSOCIATOR_DIRECTION,
        "unit_reconstruction": F.UNIT_RECONSTRUCTION,
        "duality_rigidity_convention": F.DUALITY_RIGIDITY,
        "gauge_action": F.GAUGE_ACTION,
        "value_language": F.VALUE_LANGUAGE,
        "coordinate_order": F.COORDINATE_ORDER,
        "omitted_coordinate_semantics": F.STRICT_UNIT_OMISSION,
        "entries": copy.deepcopy(entries),
    }


def _dense_blob(compact):
    universe, values = F._decode_document(compact)
    dense = copy.deepcopy(compact)
    dense["encoding_profile"] = F.DENSE_ENCODING
    dense["omitted_coordinate_semantics"] = F.DENSE_OMISSION
    dense["entries"] = [
        F._entry_from_key(key, values[key])
        for key in universe
    ]
    return dense


def _coboundary_value(order, a, b, c):
    def cochain(x, y):
        if x == 0 or y == 0:
            return 1
        return -1 if (x, y) == (1, 1) else 1

    e = (a + b) % order
    f = (b + c) % order
    return _rat(
        cochain(a, b) * cochain(e, c) *
        cochain(b, c) * cochain(a, f))


def _a4_exact_spec():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for the A4 control")
    with tempfile.TemporaryDirectory() as temporary:
        output = os.path.join(temporary, "a4-exact.spec.json")
        subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                A4_LIFT_DRIVER,
                A4_LEGACY,
                output,
            ],
            cwd=REPO,
            check=True)
        with open(output, encoding="utf-8") as handle:
            return DBS.validate_spec_v3(json.load(handle))


def _dual_replay(driver, spec):
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise RuntimeError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for exact replay")
    with tempfile.TemporaryDirectory() as temporary:
        input_path = os.path.join(temporary, "input.spec.json")
        with open(input_path, "wb") as handle:
            handle.write(_raw(spec))
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                driver,
                input_path,
            ],
            cwd=REPO,
            check=True,
            capture_output=True,
            text=True)
        return json.loads(completed.stdout)


def _n_from_spec(spec):
    labels = spec["labels"]
    rank = len(labels)
    fusion = {tuple(row[:3]): row[3] for row in spec["N"]}
    coefficients = [
        fusion.get((a, b, c), 0)
        for a in labels for b in labels for c in labels
    ]
    duals = []
    for a in labels:
        candidates = [
            b for b in labels
            if fusion.get((a, b, spec["unit"]), 0) == 1
        ]
        assert len(candidates) == 1
        duals.append(candidates[0])
    assert len(coefficients) == rank ** 3
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": spec["unit"],
        "dual_labels": duals,
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }
    decoding = N.decode_n_blob(_raw(document))
    proposition = N.build_validity_proposition(
        decoding["logical_presentation"])
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def main():
    registry, _registry_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert IDENTITIES.registry_semantic_sha256() == (
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["compatibility_dispositions"][0]["status"] == (
        "compatibility_only_pending_item_accounted_migration")
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate F identity overlay was treated as released")
    changed_identity_registry = copy.deepcopy(registry)
    changed_identity_registry["additional_entries"][0]["namespace"] = "PB"
    rejects(
        lambda: IDENTITIES.validate_registry(changed_identity_registry),
        "registered F identity entry semantics were mutable")
    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    subject_binding = SUBJECTS.f_binding(subject_registry)
    assert subject_binding["artifact_subject_binding_profile"] == (
        "local-validity-precedes-claim-required-equivalence@v1")
    assert subject_binding["semantic_subject_resolution"][1]["status"] == (
        "unresolved_general_equivalence_v2")
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate F subject/artifact overlay was treated as released")
    changed_subject_registry = copy.deepcopy(subject_registry)
    changed_subject_registry["additional_replacement_bindings"][0][
        "logical_presentation_identity_profile"] = copy.deepcopy(
            changed_subject_registry["additional_replacement_bindings"][0][
                "physical_blob_identity_profile"])
    rejects(
        lambda: SUBJECTS.validate_registry(changed_subject_registry),
        "registered F artifact identity profiles were interchangeable")

    z2_parent, z2_parent_proposition = _pointed_n(2)
    compact_document = _compact_blob(
        z2_parent, _pointed_entries(2, lambda _a, _b, _c: _rat(1)))
    dense_document = _dense_blob(compact_document)
    compact_raw = _raw(compact_document)
    dense_raw = _raw(dense_document)
    compact = F.decode_f_blob(compact_raw)
    dense = F.decode_f_blob(dense_raw)
    F.validate_decoding(compact_raw, compact)
    F.validate_decoding(dense_raw, dense)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    assert compact["profile_validity_established"] is False
    assert compact["semantic_subject_minted"] is False
    assert compact["released_authority"] is False
    assert compact["product_authority"] is False

    reordered_document = copy.deepcopy(dense_document)
    reordered_document["entries"].reverse()
    reordered = F.decode_f_blob(_raw(reordered_document))
    assert reordered["physical_blob"]["id"] != compact["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], compact["logical_presentation"])

    compact_proposition = F.build_validity_proposition(
        compact["logical_presentation"], z2_parent_proposition)
    dense_proposition = F.build_validity_proposition(
        dense["logical_presentation"], z2_parent_proposition)
    assert CI.compare_identity_for_write(
        compact_proposition, dense_proposition)
    assert compact_proposition["payload"]["outcome"] == "PROVED_VALID"
    replay = compact_proposition["payload"][
        "ordinary_and_independent_replay"]
    assert replay["ordinary"]["outcome"] == "PROVED"
    assert replay["independent"]["outcome"] == "PROVED"
    assert replay["semantic_equivalence_computed"] is False
    assert compact_proposition["payload"]["semantic_subject"] is None
    assert compact_proposition["payload"][
        "semantic_identity_resolution"]["status"] == (
            "PENDING_CONTENT_BOUND_SCALAR_EQUIVALENCE_COMPONENT")
    rejects(
        lambda: F.semantic_subject_from_proposition(compact_proposition),
        "local validity minted a semantic F subject without equivalence")

    # Transport may remove a redundant strict-unit coordinate only after it
    # proves exact agreement with the registered reconstruction rule.
    redundant_unit = next(
        entry for entry in dense_document["entries"]
        if z2_parent["payload"]["unit_label"] in (
            entry["a"], entry["b"], entry["c"]))
    adapter_spec = {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "z2-adapter-control",
        "cat": "strict-unit-transport-control",
        "labels": list(z2_parent["payload"]["basis_labels"]),
        "unit": z2_parent["payload"]["unit_label"],
        "N": F._parent_sparse_rows(z2_parent["payload"]),
        "F": {
            _matrix_key(entry): copy.deepcopy(entry["value"])
            for entry in compact_document["entries"]
        },
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    adapter_spec["F"][_matrix_key(redundant_unit)] = copy.deepcopy(
        redundant_unit["value"])
    adapted_document = F.blob_document_from_spec_v3(
        adapter_spec, z2_parent)
    adapted = F.decode_f_blob(_raw(adapted_document))
    assert CI.compare_identity_for_write(
        adapted["logical_presentation"], compact["logical_presentation"])
    contradictory_unit_spec = copy.deepcopy(adapter_spec)
    contradictory_unit_spec["F"][_matrix_key(redundant_unit)] = _rat(0)
    rejects(
        lambda: F.blob_document_from_spec_v3(
            contradictory_unit_spec, z2_parent),
        "contradictory redundant strict-unit coordinate was discarded")

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert component_registry["scope_completion"] == (
        "n-and-f-local-validity-candidates-only-no-global-role-closed")
    assert {
        row["role"] for row in component_registry["supplemental_components"]
    } == {
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator",
    }
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="f_coordinates")
    primary_validator = COMPONENTS.resolve_component(
        "primary_artifact_validator", scope="f_coordinates")
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator", scope="fusion_category_local_validity")
    component_decoding = parser(compact_raw)
    primary_validator(compact_raw, component_decoding)
    proposition_validator(compact_proposition)
    role_scopes = (
        ("artifact_parser", "f_coordinates"),
        ("primary_artifact_validator", "f_coordinates"),
        ("proposition_validator", "fusion_category_local_validity"),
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
            "subject_and_parent_validator", scope="f_coordinates"),
        "unimplemented F semantic-subject component was resolved")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "artifact_parser", scope="r_coordinates"),
        "F-scoped component was resolved for R")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "candidate F component overlay was treated as released")

    # The independent primary-coordinate universe is empty for rank one.  The
    # complete interpreted logical function still records its reconstructed
    # strict-unit identity entry, so absence cannot be confused with missing
    # data.
    rank_one_parent, rank_one_parent_proposition = _pointed_n(1)
    rank_one_document = _compact_blob(rank_one_parent, [])
    rank_one = F.decode_f_blob(_raw(rank_one_document))
    rank_one_payload = rank_one["logical_presentation"]["payload"]
    assert rank_one_payload["independent_nonunit_coordinate_count"] == 0
    assert len(rank_one_payload["coordinates"]) == 1
    assert rank_one_payload["coordinates"][0]["value"] == _rat(1)
    assert F.build_validity_proposition(
        rank_one["logical_presentation"],
        rank_one_parent_proposition)["payload"]["outcome"] == "PROVED_VALID"

    # A non-rational exact root is selected solely by its irreducible
    # polynomial and exact root index.  This normalized Z3 cocycle is checked
    # by both exact implementations without a decimal selector.
    z3_parent, z3_parent_proposition = _pointed_n(3)
    z3_cocycle = _compact_blob(
        z3_parent,
        _pointed_entries(
            3,
            lambda a, b, c: _zeta3(a * ((b + c) // 3))))
    z3 = F.decode_f_blob(_raw(z3_cocycle))
    z3_proposition = F.build_validity_proposition(
        z3["logical_presentation"], z3_parent_proposition)
    assert z3_proposition["payload"]["outcome"] == "PROVED_VALID"

    # A nontrivial normalized vertex-basis change produces a distinct logical
    # presentation.  Both presentations remain locally valid; this slice
    # intentionally does not infer their shared semantic identity.
    z3_trivial = _compact_blob(
        z3_parent, _pointed_entries(3, lambda _a, _b, _c: _rat(1)))
    z3_gauged = _compact_blob(
        z3_parent,
        _pointed_entries(
            3, lambda a, b, c: _coboundary_value(3, a, b, c)))
    trivial_decoding = F.decode_f_blob(_raw(z3_trivial))
    gauged_decoding = F.decode_f_blob(_raw(z3_gauged))
    assert trivial_decoding["logical_presentation"]["id"] != (
        gauged_decoding["logical_presentation"]["id"])
    assert F.build_validity_proposition(
        trivial_decoding["logical_presentation"],
        z3_parent_proposition)["payload"]["outcome"] == "PROVED_VALID"
    assert F.build_validity_proposition(
        gauged_decoding["logical_presentation"],
        z3_parent_proposition)["payload"]["outcome"] == "PROVED_VALID"

    # Complete but inconsistent F data is a proved-invalid presentation, not
    # a missing artifact and never a semantic category subject.
    invalid_document = copy.deepcopy(z3_trivial)
    invalid_document["entries"][0]["value"] = _rat(2)
    invalid = F.decode_f_blob(_raw(invalid_document))
    invalid_proposition = F.build_validity_proposition(
        invalid["logical_presentation"], z3_parent_proposition)
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert invalid_proposition["payload"][
        "ordinary_and_independent_replay"]["ordinary"]["outcome"] == (
            "DISPROVED")
    assert invalid_proposition["payload"][
        "ordinary_and_independent_replay"]["independent"]["outcome"] == (
            "DISPROVED")
    assert invalid_proposition["payload"]["semantic_subject"] is None

    singular_document = copy.deepcopy(compact_document)
    singular_document["entries"][0]["value"] = _rat(0)
    singular = F.decode_f_blob(_raw(singular_document))
    singular_proposition = F.build_validity_proposition(
        singular["logical_presentation"], z2_parent_proposition)
    assert singular_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["ordinary"]["outcome"] == (
            "DISPROVED")
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["independent"]["outcome"] == (
            "DISPROVED")

    # The independently constructed Rep(A4) parent exercises a genuine
    # N^{3,3}_3=2 associator block and non-rational exact entries.  Lifting its
    # historical selector fixture to v3 is test-only; the resulting replay is
    # exact and carries no legacy decimal selector.
    a4_spec = _a4_exact_spec()
    assert a4_spec["indexing"] == "multiplicity@v2"
    assert any(row[3] == 2 for row in a4_spec["N"])
    assert all(
        "re" not in value and "im" not in value
        for value in a4_spec["F"].values())
    a4_parent, a4_parent_proposition = _n_from_spec(a4_spec)
    a4_document = F.blob_document_from_spec_v3(
        a4_spec, a4_parent)
    a4 = F.decode_f_blob(_raw(a4_document))
    assert a4["logical_presentation"]["payload"][
        "independent_nonunit_coordinate_count"] == 123
    a4_proposition = F.build_validity_proposition(
        a4["logical_presentation"], a4_parent_proposition)
    assert a4_proposition["payload"]["outcome"] == "PROVED_VALID"
    resolution = a4_proposition["payload"]["semantic_identity_resolution"]
    assert resolution["genuine_multiplicity"] is True
    assert resolution["computed"] is False
    assert resolution["status"] == (
        "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2")

    # The Rep(A4) block with a=1 and N^{3,3}_3=2 has an implicit 2x2
    # strict-unit identity.  Its beta=1, gamma=2 entry is therefore exactly
    # zero.  A contradictory explicit one must be rejected from the frozen
    # input by both F implementations, and the combined independent R path
    # must preserve that rejection instead of proving a projected table.
    bad_unit_a4 = copy.deepcopy(a4_spec)
    bad_unit_key = "1|3|3|3|3|3|1|1|2|1"
    a4_multiplicities = {
        tuple(row[:3]): row[3] for row in bad_unit_a4["N"]}
    assert bad_unit_a4["unit"] == "1"
    assert (
        a4_multiplicities[("1", "3", "3")],
        a4_multiplicities[("3", "3", "3")]) == (1, 2)
    assert bad_unit_key not in bad_unit_a4["F"]
    bad_unit_a4["F"][bad_unit_key] = _rat(1)
    f_bad_unit_replay = _dual_replay(F_REPLAY_DRIVER, bad_unit_a4)
    assert f_bad_unit_replay["ordinary"]["outcome"] == "INPUT_INVALID"
    assert f_bad_unit_replay["independent"]["outcome"] == "INPUT_INVALID"
    r_bad_unit_replay = _dual_replay(R_REPLAY_DRIVER, bad_unit_a4)
    assert r_bad_unit_replay["ordinary"]["outcome"] == "INPUT_INVALID"
    assert r_bad_unit_replay["independent"]["outcome"] == "INPUT_INVALID"

    incomplete = copy.deepcopy(compact_document)
    incomplete["entries"].pop()
    rejects(
        lambda: F.decode_f_blob(_raw(incomplete)),
        "nonunit coordinate was omitted")
    duplicate = copy.deepcopy(compact_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    rejects(
        lambda: F.decode_f_blob(_raw(duplicate)),
        "logical matrix coordinate was repeated")
    outside = copy.deepcopy(compact_document)
    outside["entries"][0]["alpha"] = 2
    rejects(
        lambda: F.decode_f_blob(_raw(outside)),
        "out-of-range multiplicity index was accepted")
    reducible_root = copy.deepcopy(compact_document)
    reducible_root["entries"][0]["value"] = {
        "coeffs": [-1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    rejects(
        lambda: F.decode_f_blob(_raw(reducible_root)),
        "reducible polynomial was accepted as an exact root identity")
    wrong_unit = copy.deepcopy(dense_document)
    unit_entry = next(
        entry for entry in wrong_unit["entries"]
        if "g0" in (entry["a"], entry["b"], entry["c"]) and
        entry["value"] == _rat(1))
    unit_entry["value"] = _rat(0)
    rejects(
        lambda: F.decode_f_blob(_raw(wrong_unit)),
        "explicit entry contradicted strict-unit reconstruction")
    hidden_semantics = copy.deepcopy(compact_document)
    hidden_semantics["omitted_coordinate_semantics"] = F.DENSE_OMISSION
    rejects(
        lambda: F.decode_f_blob(_raw(hidden_semantics)),
        "compact omission semantics were changed")
    rejects(
        lambda: F.decode_f_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: F.decode_f_blob(
            b'{"schema":"atlas-f-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-f-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    wrong_parent_proposition = F.build_validity_proposition
    rejects(
        lambda: wrong_parent_proposition(
            compact["logical_presentation"], z3_parent_proposition),
        "F validity used a different N proposition")
    tampered_logical = copy.deepcopy(compact["logical_presentation"])
    tampered_logical["payload"]["coordinates"][-1]["value"] = _rat(-1)
    rejects(
        lambda: F.validate_logical_presentation_identity(tampered_logical),
        "logical identity payload changed without remint")
    tampered_proposition_payload = copy.deepcopy(compact_proposition["payload"])
    tampered_proposition_payload["outcome"] = "PROVED_INVALID"
    reminted_tamper = CI.mint_identity(
        compact_proposition["domain"], compact_proposition["namespace"],
        tampered_proposition_payload)
    rejects(
        lambda: F.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed exact proposition replay")

    original_replay = F._run_replays
    try:
        F._run_replays = lambda _logical: {
            "schema": F.REPLAY_SCHEMA,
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
            lambda: F.build_validity_proposition(
                compact["logical_presentation"], z2_parent_proposition),
            "ordinary/independent F disagreement was ignored")
    finally:
        F._run_replays = original_replay

    print(
        "atlas_f_primary_artifact_test: dense/strict-unit physical "
        "separation, complete scalar and genuine-multiplicity logical "
        "universes, two exact validity replays, exact-root, gauge, "
        "rank-one, Rep(A4), and adversarial controls pass")


if __name__ == "__main__":
    main()
