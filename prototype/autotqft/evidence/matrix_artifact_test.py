"""Complete N/F/R artifact controls; ordinary and independent math stay distinct."""

import copy
from fractions import Fraction
import hashlib
import itertools
import json
import os
import subprocess
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

import jsonschema

from autotqft.evidence.matrix_artifact import N, F, R
import atlas_n_based_ring_independent as N_INDEPENDENT
from autotqft.evidence import exact_json as CI
import db_schema as DBS


HERE = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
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


def _dense_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 1],
    }


def _sparse_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.SPARSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": N.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": [
            {"a": "1", "b": "1", "c": "1", "n": 1},
            {"a": "1", "b": "x", "c": "x", "n": 1},
            {"a": "x", "b": "1", "c": "x", "n": 1},
            {"a": "x", "b": "x", "c": "1", "n": 1},
            {"a": "x", "b": "x", "c": "x", "n": 1},
        ],
    }


def _relabelled_fibonacci():
    document = _sparse_fibonacci()
    document["basis_labels"] = ["x", "1"]
    document["dual_labels"] = ["x", "1"]
    document["fusion_coefficients"] = list(reversed(
        document["fusion_coefficients"]))
    return document


def _dense_s3_group_ring():
    # Exact regular based ring of the nonabelian group S3.  Composition is
    # written p after q, using image tuples on {0,1,2}.
    permutations = (
        (0, 1, 2), (0, 2, 1), (1, 0, 2),
        (1, 2, 0), (2, 0, 1), (2, 1, 0),
    )

    def multiply(p, q):
        return tuple(p[q[index]] for index in range(3))

    def inverse(p):
        return tuple(p.index(index) for index in range(3))

    positions = {permutation: index for index, permutation in enumerate(
        permutations)}
    labels = ["g%d" % index for index in range(len(permutations))]
    coefficients = []
    for a in permutations:
        for b in permutations:
            product = multiply(a, b)
            coefficients.extend(
                1 if c == product else 0 for c in permutations)
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": labels[positions[(0, 1, 2)]],
        "dual_labels": [
            labels[positions[inverse(permutation)]]
            for permutation in permutations],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }


def assert_decoding_boundary(owner, raw, decoding):
    """Shared N/F/R controls: exact types and the whole logical envelope."""
    rejects(lambda: owner.validate_logical_presentation_identity(decoding["physical_blob"]),
            "physical blob substituted for logical coordinates")
    rejects(lambda: owner.validate_blob_identity(decoding["logical_presentation"]),
            "logical coordinates substituted for physical blob")
    for field in ("profile_validity_established", "semantic_subject_minted",
                  "released_authority", "product_authority"):
        for value in (0, 0.0, True):
            changed = copy.deepcopy(decoding)
            changed[field] = value
            rejects(lambda: owner.validate_decoding(raw, changed), field)
    identity = decoding["logical_presentation"]
    payload = identity["payload"]
    for field in payload:
        changed = copy.deepcopy(payload)
        del changed[field]
        reminted = CI.mint_identity(identity["domain"], identity["namespace"], changed)
        rejects(lambda: owner.validate_logical_presentation_identity(reminted), field)
    if "coordinates" in payload:
        changes = [copy.deepcopy(payload) for _ in range(4)]
        changes[0]["coordinates"][0]["undeclared"] = 1
        changes[1]["fusion_space_bases"][0]["dimension"] = True
        changes[2]["independent_nonunit_coordinate_count"] = True
        changes[3]["coordinates"].reverse()
        for changed in changes:
            reminted = CI.mint_identity(identity["domain"], identity["namespace"], changed)
            rejects(lambda: owner.validate_logical_presentation_identity(reminted),
                    "complete ordered matrix-coordinate contract")


def check_n():
    dense_raw = _raw(_dense_fibonacci())
    sparse_raw = _raw(_sparse_fibonacci())
    dense = N.decode_blob(dense_raw)
    sparse = N.decode_blob(sparse_raw)
    N.validate_decoding(dense_raw, dense)
    N.validate_decoding(sparse_raw, sparse)
    assert_decoding_boundary(N, dense_raw, dense)
    assert dense["physical_blob"]["id"] != sparse["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        dense["logical_presentation"], sparse["logical_presentation"])
    assert dense["profile_validity_established"] is False
    assert dense["semantic_subject_minted"] is False
    assert dense["released_authority"] is False
    assert dense["product_authority"] is False

    reordered_sparse = _sparse_fibonacci()
    reordered_sparse["fusion_coefficients"].reverse()
    reordered = N.decode_blob(_raw(reordered_sparse))
    assert reordered["physical_blob"]["id"] != sparse["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], sparse["logical_presentation"])

    dense_proposition = N.build_validity_proposition(
        dense["logical_presentation"])
    sparse_proposition = N.build_validity_proposition(
        sparse["logical_presentation"])
    N.validate_validity_proposition(dense_proposition)
    assert CI.compare_identity_for_write(
        dense_proposition, sparse_proposition)
    assert dense_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert dense_proposition["payload"]["ordinary_replay"]["outcome"] == (
        "PROVED")
    assert dense_proposition["payload"]["independent_replay"]["outcome"] == (
        "PROVED")
    subject = N.semantic_subject_from_proposition(dense_proposition)

    parser = N.decode_blob
    primary_validator = N.validate_decoding
    proposition_validator = N.validate_validity_proposition
    subject_validator = N.semantic_subject_from_proposition
    component_decoding = parser(dense_raw)
    primary_validator(dense_raw, component_decoding)
    proposition_validator(dense_proposition)
    assert CI.compare_identity_for_write(
        subject_validator(dense_proposition), subject)
    relabelled = N.decode_blob(_raw(_relabelled_fibonacci()))
    assert relabelled["logical_presentation"]["id"] != (
        dense["logical_presentation"]["id"])
    relabelled_proposition = N.build_validity_proposition(
        relabelled["logical_presentation"])
    relabelled_subject = N.semantic_subject_from_proposition(
        relabelled_proposition)
    assert CI.compare_identity_for_write(subject, relabelled_subject)

    # Complete but inconsistent data is a proved-invalid presentation, not an
    # input error and never a semantic based-ring subject.
    wrong_dual = _dense_fibonacci()
    wrong_dual["dual_labels"] = ["x", "1"]
    wrong_decoding = N.decode_blob(_raw(wrong_dual))
    wrong_proposition = N.build_validity_proposition(
        wrong_decoding["logical_presentation"])
    assert wrong_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert wrong_proposition["payload"]["semantic_subject"] is None
    assert wrong_proposition["payload"]["ordinary_replay"]["outcome"] == (
        "DISPROVED")
    assert wrong_proposition["payload"]["independent_replay"]["outcome"] == (
        "DISPROVED")
    rejects(
        lambda: N.semantic_subject_from_proposition(wrong_proposition),
        "invalid presentation minted a semantic based-ring subject")

    # Arbitrary-size nonnegative integers are admitted by the coordinate
    # language.  The rank-two family x^2 = 1 + m x is a valid based ring for
    # every nonnegative integer m, so a huge m is preserved and proved rather
    # than being clipped by a historical enumeration window.
    large = _dense_fibonacci()
    large["coefficients"][-1] = 2 ** 100
    large_decoding = N.decode_blob(_raw(large))
    assert large_decoding["logical_presentation"]["payload"][
        "coefficients"][-1] == 2 ** 100
    large_proposition = N.build_validity_proposition(
        large_decoding["logical_presentation"])
    assert large_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert N.semantic_subject_from_proposition(large_proposition) is not None

    # A based ring is not assumed commutative.  Both exact paths accept the
    # nonabelian S3 group ring and mint its semantic subject only afterwards.
    noncommutative = N.decode_blob(_raw(_dense_s3_group_ring()))
    noncommutative_proposition = N.build_validity_proposition(
        noncommutative["logical_presentation"])
    assert noncommutative_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert N.semantic_subject_from_proposition(
        noncommutative_proposition) is not None

    # Exhaust the small rank-two differential fixture domain.  This is test
    # coverage only, not a scientific coefficient window or runtime route.
    rank_two_base = dense["logical_presentation"]["payload"]
    for coefficients in itertools.product(range(3), repeat=8):
        rank_two_payload = copy.deepcopy(rank_two_base)
        rank_two_payload["coefficients"] = list(coefficients)
        ordinary_valid = N._ordinary_replay(rank_two_payload)["outcome"] == (
            "PROVED")
        independent_valid = N_INDEPENDENT.replay(rank_two_payload)[
            "outcome"] == "PROVED"
        assert ordinary_valid == independent_valid

    rank_one = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["unit|label"],
        "unit_label": "unit|label",
        "dual_labels": ["unit|label"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1],
    }
    rank_one_decoding = N.decode_blob(_raw(rank_one))
    assert N.build_validity_proposition(
        rank_one_decoding["logical_presentation"])["payload"]["outcome"] == (
            "PROVED_VALID")

    incomplete = _dense_fibonacci()
    incomplete["coefficients"].pop()
    rejects(
        lambda: N.decode_blob(_raw(incomplete)),
        "dense tensor omitted one coordinate")
    boolean_value = _dense_fibonacci()
    boolean_value["coefficients"][0] = True
    rejects(
        lambda: N.decode_blob(_raw(boolean_value)),
        "Boolean was accepted as an integer coefficient")
    duplicate = _sparse_fibonacci()
    duplicate["fusion_coefficients"].append(copy.deepcopy(
        duplicate["fusion_coefficients"][0]))
    rejects(
        lambda: N.decode_blob(_raw(duplicate)),
        "sparse encoding repeated one coordinate")
    outside = _sparse_fibonacci()
    outside["fusion_coefficients"][0]["a"] = "outside"
    rejects(
        lambda: N.decode_blob(_raw(outside)),
        "sparse encoding used an out-of-domain label")
    zero_sparse = _sparse_fibonacci()
    zero_sparse["fusion_coefficients"][0]["n"] = 0
    rejects(
        lambda: N.decode_blob(_raw(zero_sparse)),
        "sparse encoding stored a nonpositive row")
    hidden_sparse_semantics = _sparse_fibonacci()
    del hidden_sparse_semantics["omitted_coordinate_semantics"]
    rejects(
        lambda: N.decode_blob(_raw(hidden_sparse_semantics)),
        "sparse omission-to-zero semantics were implicit")
    rejects(
        lambda: N.decode_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: N.decode_blob(
            b'{"schema":"atlas-n-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-n-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    tampered_logical = copy.deepcopy(dense["logical_presentation"])
    tampered_logical["payload"]["coefficients"][-1] = 7
    rejects(
        lambda: N.validate_logical_presentation_identity(tampered_logical),
        "logical identity payload changed without remint")
    tampered_proposition_payload = copy.deepcopy(dense_proposition["payload"])
    tampered_proposition_payload["outcome"] = "PROVED_INVALID"
    reminted_tamper = CI.mint_identity(
        dense_proposition["domain"], dense_proposition["namespace"],
        tampered_proposition_payload)
    rejects(
        lambda: N.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed proposition replay")
    original_replay = N_INDEPENDENT.replay
    try:
        N_INDEPENDENT.replay = lambda payload: {
            "schema": N_INDEPENDENT.SCHEMA,
            "checker": N_INDEPENDENT.CHECKER,
            "outcome": "DISPROVED",
            "predicate": "mutation_control",
            "witness": {},
        }
        rejects(
            lambda: N.build_validity_proposition(
                dense["logical_presentation"]),
            "ordinary/independent replay disagreement was ignored")
    finally:
        N_INDEPENDENT.replay = original_replay

    print(
        "matrix_artifact N controls: blob/presentation separation, "
        "complete dense/sparse decoding, two exact validity replays, "
        "post-validity subject minting, noncommutative and exhaustive "
        "rank-two differential controls, and adversarial controls pass")



def _matrix_key(entry):
    return "|".join(
        [entry[field] for field in ("a", "b", "c", "d", "e", "f")] +
        [str(entry[field]) for field in (
            "alpha", "beta", "gamma", "delta")])


def _pointed_n(order, *, source_order=None, names=None):
    source_order = list(range(order)) if source_order is None else source_order
    names = {value: "g%d" % value for value in range(order)} if names is None else names
    labels = [names[value] for value in source_order]
    coefficients = []
    for a in source_order:
        for b in source_order:
            coefficients.extend(
                1 if c == (a + b) % order else 0
                for c in source_order)
    document = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": names[0],
        "dual_labels": [names[(-value) % order] for value in source_order],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }
    decoding = N.decode_blob(_raw(document))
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


def _pointed_entries(order, value, *, names=None):
    labels = ["g%d" % item for item in range(order)] if names is None else names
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
    logical = F.decode_blob(_raw(compact))["logical_presentation"]["payload"]
    dense = copy.deepcopy(compact)
    dense["encoding_profile"] = F.DENSE_ENCODING
    dense["omitted_coordinate_semantics"] = F.DENSE_OMISSION
    dense["entries"] = logical["coordinates"]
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


def _dual_replay(driver, spec, *, check_progress=False):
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
        replay = json.loads(completed.stdout)
        if check_progress:
            name = "F" if driver == F_REPLAY_DRIVER else "R"
            expected = {
                "F": "dbe342d9fcc26302dfe54b81aacd9d64db5959c51720130720401da30956639e",
                "R": "aa5e5c5ff18a4c381d28102e955b946a7c202079abd42f4f03d612db226aa085",
            }
            assert hashlib.sha256(completed.stdout.encode()).hexdigest() == expected[name]
            assert replay["ordinary"]["outcome"] == replay["independent"]["outcome"] == "PROVED"
            prefix = "AUTOTQFT_PROGRESS "
            assert prefix not in completed.stdout
            events = [CI.loads_exact_json(line[len(prefix):]) for line in completed.stderr.splitlines()
                      if line.startswith(prefix)]
            assert {row["context"] for row in events} == {
                "ATLAS_%s_PRIMARY_%s_REPLAY" % (name, role) for role in ("ORDINARY", "INDEPENDENT")}
            assert {row["unit_id"] for row in events} == {
                "%s-%s-replay" % (role, name.lower()) for role in ("ordinary", "independent")}
            grouped = {}
            for row in events:
                assert row["schema"] == "scientific-operational-progress-event@v1-candidate"
                assert row["lane"] == "atlas_%s_primary_dual_replay" % name.lower()
                assert row["unit_kind"] == ("EXACT_VALUE" if row["phase"] ==
                    "EXACT_SPEC_VALUE_RECONSTRUCTION" else "EQUATION_PREDICATE")
                assert type(row["elapsed_nanoseconds"]) is int and row["elapsed_nanoseconds"] >= 0
                assert all(row[field] is False for field in (
                    "scientific_authority", "execution_authority", "resume_authority", "standalone_authority"))
                grouped.setdefault((row["context"], row["phase"]), []).append(row)
            assert grouped
            for rows in grouped.values():
                assert rows[0]["state"] == "STARTED" and rows[-1]["state"] == "RETURNED"
                assert rows[-1]["unit_ordinal"] == rows[-1]["unit_count"]
        return replay


def check_replay_progress():
    """The owning F/R tests cover transport plus complete native progress/output."""
    native = all(os.environ.get(key, "").strip() for key in ("JULIA_BIN", "JULIA_VERIFY_PROJECT"))
    for name, module in (("F", F), ("R", R)):
        document = dict(schema="spec@v3", indexing="multiplicity@v2",
            ring="atlas-primary-progress-z2", cat="atlas-primary-progress-z2",
            labels=["0", "1"], unit="0",
            N=[[str(a), str(b), str((a+b) % 2), 1] for a in range(2) for b in range(2)],
            F={"1|1|1|1|0|0|1|1|1|1": {"rat": [1, 1]}},
            R={"1|1|0|1|1": {"rat": [1, 1]}} if name == "R" else {},
            unrecognised=[], multiplicity_free=True)
        receipt = {"schema": module.REPLAY_SCHEMA, "semantic_equivalence_computed": False,
                   "released_authority": False, "product_authority": False}
        receipt.update({role: {"checker": role + "@focused-fake", "outcome": "PROVED",
                              "detail": "focused fake " + role + " result"}
                        for role in ("ordinary", "independent")})

        def fake_run(argv, **kwargs):
            with open(argv[-1], "rb") as handle:
                assert handle.read() == CI.canonical_bytes(document)
            assert argv[-2] == module.JULIA_DRIVER
            assert kwargs["stdout"] is subprocess.PIPE and kwargs["stderr"] is None
            assert kwargs["text"] is True and kwargs["check"] is False
            assert "capture_output" not in kwargs
            return SimpleNamespace(returncode=0, stdout=CI.canonical_bytes(receipt).decode(), stderr=None)

        with patch.dict(os.environ, {"JULIA_BIN": "/focused/fake/julia",
                                     "JULIA_VERIFY_PROJECT": "/focused/fake/project"}), \
                patch.object(module, "_transport_spec", return_value=document), \
                patch.object(subprocess, "run", side_effect=fake_run) as run:
            assert module._run_replays(object()) == receipt and run.call_count == 1
            run.side_effect = None
            run.return_value = SimpleNamespace(returncode=7, stdout="", stderr=None)
            try:
                module._run_replays(object())
            except RuntimeError as failure:
                assert str(failure).endswith("return code 7")
            else:
                raise AssertionError("nonzero Atlas replay process was accepted")
        if native:
            _dual_replay(module.JULIA_DRIVER, document, check_progress=True)
    print("matrix artifact progress: transport controls PASS; native", "PASS" if native else "UNRUN")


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
    decoding = N.decode_blob(_raw(document))
    proposition = N.build_validity_proposition(
        decoding["logical_presentation"])
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return decoding["logical_presentation"], proposition


def _scalar_spec(logical):
    """Transport a complete F test fixture; this is not a runtime adapter."""
    F.validate_logical_presentation_identity(logical)
    payload = logical["payload"]
    parent = payload["n_logical_presentation"]["payload"]
    assert all(value <= 1 for value in parent["coefficients"])
    labels, unit = payload["basis_labels"], payload["unit_label"]
    tokens = {label: "o%d" % index for index, label in enumerate(labels)}
    rank = len(labels)
    rows = [
        [tokens[a], tokens[b], tokens[c], value]
        for (a, b, c), value in zip(
            ((a, b, c) for a in labels for b in labels for c in labels),
            parent["coefficients"])
        if value > 0]
    assert len(parent["coefficients"]) == rank ** 3
    table = {}
    for entry in payload["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            continue
        assert all(entry[field] == 1 for field in ("alpha", "beta", "gamma", "delta"))
        key = "|".join(tokens[entry[field]] for field in ("a", "b", "c", "d", "e", "f"))
        assert key not in table
        table[key] = copy.deepcopy(entry["value"])
    assert len(table) == payload["independent_nonunit_coordinate_count"]
    return DBS.validate_spec_v3({
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "parent-bound-scalar-f-artifact",
        "cat": "proved-valid-candidate-presentation",
        "labels": list(tokens.values()), "unit": tokens[unit],
        "N": rows, "F": table, "R": {},
        "unrecognised": [], "multiplicity_free": True})


def _matrix_logical_presentation():
    with open(os.path.join(HERE, "fixtures", "a4_neargroup_classification_certificate.json"),
              encoding="utf-8") as handle:
        spec = json.load(handle)["classes"][0]["representative_spec"]
    parent, _proposition = _n_from_spec(spec)
    document = F.blob_document_from_spec_v3(spec, parent)
    return F.decode_blob(CI.canonical_bytes(document))["logical_presentation"]


def assert_coordinate_universe():
    # All binary rank-two tensors, including nonassociative/noncommutative
    # ones, plus genuine multiplicity. Parsing is not a based-ring verdict.
    labels = ["z", "a"]  # Deliberately not lexical label order.
    triples = list(itertools.product(labels, repeat=3))
    for coefficients in itertools.chain(itertools.product((0, 1), repeat=8),
                                         [(1, 2, 0, 1, 3, 0, 2, 1)]):
        tensor = dict(zip(triples, coefficients))
        dense = []
        for a, b, c, d in itertools.product(labels, repeat=4):
            rows = [(e, i, j) for e in labels
                    for i in range(1, tensor[a,b,e] + 1)
                    for j in range(1, tensor[e,c,d] + 1)]
            columns = [(f, k, l) for f in labels
                       for k in range(1, tensor[b,c,f] + 1)
                       for l in range(1, tensor[a,f,d] + 1)]
            dense.extend((a,b,c,d,e,i,j,f,k,l)
                         for e,i,j in rows for f,k,l in columns)
        assert F._coordinate_universe(({"basis_labels": labels}, tensor)) == dense


def check_f():
    assert_coordinate_universe()
    z2_parent, z2_parent_proposition = _pointed_n(2)
    compact_document = _compact_blob(
        z2_parent, _pointed_entries(2, lambda _a, _b, _c: _rat(1)))
    dense_document = _dense_blob(compact_document)
    compact_raw = _raw(compact_document)
    dense_raw = _raw(dense_document)
    compact = F.decode_blob(compact_raw)
    dense = F.decode_blob(dense_raw)
    F.validate_decoding(compact_raw, compact)
    F.validate_decoding(dense_raw, dense)
    assert_decoding_boundary(F, compact_raw, compact)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    assert compact["profile_validity_established"] is False
    assert compact["semantic_subject_minted"] is False
    assert compact["released_authority"] is False
    assert compact["product_authority"] is False

    reordered_document = copy.deepcopy(dense_document)
    reordered_document["entries"].reverse()
    reordered = F.decode_blob(_raw(reordered_document))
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
    adapted = F.decode_blob(_raw(adapted_document))
    assert CI.compare_identity_for_write(
        adapted["logical_presentation"], compact["logical_presentation"])
    contradictory_unit_spec = copy.deepcopy(adapter_spec)
    contradictory_unit_spec["F"][_matrix_key(redundant_unit)] = _rat(0)
    rejects(
        lambda: F.blob_document_from_spec_v3(
            contradictory_unit_spec, z2_parent),
        "contradictory redundant strict-unit coordinate was discarded")

    # The independent primary-coordinate universe is empty for rank one.  The
    # complete interpreted logical function still records its reconstructed
    # strict-unit identity entry, so absence cannot be confused with missing
    # data.
    rank_one_parent, rank_one_parent_proposition = _pointed_n(1)
    rank_one_document = _compact_blob(rank_one_parent, [])
    rank_one = F.decode_blob(_raw(rank_one_document))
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
    z3 = F.decode_blob(_raw(z3_cocycle))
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
    trivial_decoding = F.decode_blob(_raw(z3_trivial))
    gauged_decoding = F.decode_blob(_raw(z3_gauged))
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
    invalid = F.decode_blob(_raw(invalid_document))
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
    singular = F.decode_blob(_raw(singular_document))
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
    a4 = F.decode_blob(_raw(a4_document))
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
        lambda: F.decode_blob(_raw(incomplete)),
        "nonunit coordinate was omitted")
    duplicate = copy.deepcopy(compact_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    rejects(
        lambda: F.decode_blob(_raw(duplicate)),
        "logical matrix coordinate was repeated")
    outside = copy.deepcopy(compact_document)
    outside["entries"][0]["alpha"] = 2
    rejects(
        lambda: F.decode_blob(_raw(outside)),
        "out-of-range multiplicity index was accepted")
    reducible_root = copy.deepcopy(compact_document)
    reducible_root["entries"][0]["value"] = {
        "coeffs": [-1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    rejects(
        lambda: F.decode_blob(_raw(reducible_root)),
        "reducible polynomial was accepted as an exact root identity")
    wrong_unit = copy.deepcopy(dense_document)
    unit_entry = next(
        entry for entry in wrong_unit["entries"]
        if "g0" in (entry["a"], entry["b"], entry["c"]) and
        entry["value"] == _rat(1))
    unit_entry["value"] = _rat(0)
    rejects(
        lambda: F.decode_blob(_raw(wrong_unit)),
        "explicit entry contradicted strict-unit reconstruction")
    hidden_semantics = copy.deepcopy(compact_document)
    hidden_semantics["omitted_coordinate_semantics"] = F.DENSE_OMISSION
    rejects(
        lambda: F.decode_blob(_raw(hidden_semantics)),
        "compact omission semantics were changed")
    rejects(
        lambda: F.decode_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: F.decode_blob(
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
        "matrix_artifact_test F: dense/strict-unit physical "
        "separation, complete scalar and genuine-multiplicity logical "
        "universes, two exact validity replays, exact-root, gauge, "
        "rank-one, Rep(A4), and adversarial controls pass")


A4_GAUGE_DRIVER = os.path.join(
    HERE, "jl", "atlas_r_gauged_fixture_v3_driver.jl")

def _r_rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError("invalid R artifact behavior accepted: " + label)

def _r_rat(value):
    value = Fraction(value)
    return {"rat": [value.numerator, value.denominator]}

def _r_compact_blob(parent, entries):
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

def _r_dense_blob(compact):
    logical = R.decode_blob(_raw(compact))["logical_presentation"]["payload"]
    dense = copy.deepcopy(compact)
    dense["encoding_profile"] = R.DENSE_ENCODING
    dense["omitted_coordinate_semantics"] = R.DENSE_OMISSION
    dense["entries"] = logical["coordinates"]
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
    n_parent, n_proposition = _pointed_n(order)
    document = _compact_blob(
        n_parent, _pointed_entries(order, f_value))
    decoding = F.decode_blob(_raw(document))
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

def check_r():
    # The semion supplies a non-rational exact R root.  Dense and strict-unit
    # encodings are physically distinct but decode to the same complete
    # logical function and therefore the same local proposition.
    semion_f, semion_f_proposition = _pointed_f(
        2, lambda _a, _b, _c: _r_rat(-1))
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    compact_document = _r_compact_blob(
        semion_f,
        _pointed_r_entries(2, lambda _a, _b: positive_i))
    dense_document = _r_dense_blob(compact_document)
    compact_raw = _raw(compact_document)
    dense_raw = _raw(dense_document)
    compact = R.decode_blob(compact_raw)
    dense = R.decode_blob(dense_raw)
    R.validate_decoding(compact_raw, compact)
    R.validate_decoding(dense_raw, dense)
    assert_decoding_boundary(R, compact_raw, compact)
    assert compact["physical_blob"]["id"] != dense["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        compact["logical_presentation"], dense["logical_presentation"])
    assert compact["profile_validity_established"] is False
    assert compact["semantic_subject_minted"] is False
    assert compact["released_authority"] is False
    assert compact["product_authority"] is False

    reordered_document = copy.deepcopy(dense_document)
    reordered_document["entries"].reverse()
    reordered = R.decode_blob(_raw(reordered_document))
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
    _r_rejects(
        lambda: R.semantic_subject_from_proposition(semion_proposition),
        "local validity minted a braided semantic subject without equivalence")

    # Rank one has no independent nonunit R coordinate, but its complete
    # logical function contains the reconstructed unit identity coordinate.
    rank_one_f, rank_one_f_proposition = _pointed_f(
        1, lambda _a, _b, _c: _r_rat(1))
    rank_one = R.decode_blob(_raw(_r_compact_blob(rank_one_f, [])))
    rank_one_payload = rank_one["logical_presentation"]["payload"]
    assert rank_one_payload["independent_nonunit_coordinate_count"] == 0
    assert len(rank_one_payload["coordinates"]) == 1
    assert rank_one_payload["coordinates"][0]["value"] == _r_rat(1)
    assert R.build_validity_proposition(
        rank_one["logical_presentation"],
        rank_one_f_proposition)["payload"]["outcome"] == "PROVED_VALID"

    # Complete singular and invertible-but-hexagon-inconsistent tables are
    # mathematical counterexamples, not missing inputs or operational errors.
    singular_document = _r_compact_blob(
        semion_f, _pointed_r_entries(2, lambda _a, _b: _r_rat(0)))
    singular = R.decode_blob(_raw(singular_document))
    singular_proposition = R.build_validity_proposition(
        singular["logical_presentation"], semion_f_proposition)
    assert singular_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["ordinary"]["outcome"] == (
            "DISPROVED")
    assert singular_proposition["payload"][
        "ordinary_and_independent_replay"]["independent"]["outcome"] == (
            "DISPROVED")

    wrong_hexagon_document = _r_compact_blob(
        semion_f, _pointed_r_entries(2, lambda _a, _b: _r_rat(2)))
    wrong_hexagon = R.decode_blob(_raw(wrong_hexagon_document))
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
        return _r_rat(
            cochain(a, b) * cochain((a + b) % 3, c) /
            (cochain(b, c) * cochain(a, (b + c) % 3)))

    def gauged_r(a, b):
        return _r_rat(cochain(a, b) / cochain(b, a))

    z3_source_f, z3_source_f_proposition = _pointed_f(
        3, lambda _a, _b, _c: _r_rat(1))
    z3_gauged_f, z3_gauged_f_proposition = _pointed_f(3, gauged_f)
    z3_source = R.decode_blob(_raw(_r_compact_blob(
        z3_source_f,
        _pointed_r_entries(3, lambda _a, _b: _r_rat(1)))))
    z3_gauged = R.decode_blob(_raw(_r_compact_blob(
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
    s3_n = N.decode_blob(_raw(_dense_s3_group_ring()))
    s3_n_proposition = N.build_validity_proposition(
        s3_n["logical_presentation"])
    assert s3_n_proposition["payload"]["outcome"] == "PROVED_VALID"
    s3_f_universe = F._coordinate_universe(F._parent_data(s3_n["logical_presentation"]))
    s3_unit = s3_n["logical_presentation"]["payload"]["unit_label"]
    s3_f_document = _compact_blob(
        s3_n["logical_presentation"], [
            F._entry_from_key(key, _r_rat(1))
            for key in s3_f_universe
            if s3_unit not in key[:3]
        ])
    s3_f = F.decode_blob(_raw(s3_f_document))
    s3_f_proposition = F.build_validity_proposition(
        s3_f["logical_presentation"], s3_n_proposition)
    assert s3_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    s3_r_universe = R._coordinate_universe(R._parent_data(s3_f["logical_presentation"]))
    s3_r_document = _r_compact_blob(
        s3_f["logical_presentation"], [
            R._entry_from_key(key, _r_rat(1))
            for key in s3_r_universe
            if key[0] != s3_unit and key[1] != s3_unit
        ])
    s3_r = R.decode_blob(_raw(s3_r_document))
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
    a4_parent, a4_parent_proposition = _n_from_spec(a4_spec)
    a4_f_document = F.blob_document_from_spec_v3(a4_spec, a4_parent)
    a4_f = F.decode_blob(_raw(a4_f_document))
    a4_f_proposition = F.build_validity_proposition(
        a4_f["logical_presentation"], a4_parent_proposition)
    assert a4_f_proposition["payload"]["outcome"] == "PROVED_VALID"
    a4_r_document = R.blob_document_from_spec_v3(
        a4_spec, a4_f["logical_presentation"])
    a4_r = R.decode_blob(_raw(a4_r_document))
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
    _r_rejects(
        lambda: R.decode_blob(_raw(incomplete)),
        "nonunit R coordinate was omitted")
    duplicate = copy.deepcopy(compact_document)
    duplicate["entries"].append(copy.deepcopy(duplicate["entries"][0]))
    _r_rejects(
        lambda: R.decode_blob(_raw(duplicate)),
        "logical R matrix coordinate was repeated")
    outside = copy.deepcopy(compact_document)
    outside["entries"][0]["source_row"] = 2
    _r_rejects(
        lambda: R.decode_blob(_raw(outside)),
        "out-of-range R multiplicity index was accepted")
    wrong_unit = copy.deepcopy(dense_document)
    unit_entry = next(
        entry for entry in wrong_unit["entries"]
        if "g0" in (entry["a"], entry["b"]))
    unit_entry["value"] = _r_rat(0)
    _r_rejects(
        lambda: R.decode_blob(_raw(wrong_unit)),
        "explicit R entry contradicted strict-unit reconstruction")
    hidden_semantics = copy.deepcopy(compact_document)
    hidden_semantics["omitted_coordinate_semantics"] = R.DENSE_OMISSION
    _r_rejects(
        lambda: R.decode_blob(_raw(hidden_semantics)),
        "compact R omission semantics were changed")
    _r_rejects(
        lambda: R.decode_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    _r_rejects(
        lambda: R.decode_blob(
            b'{"schema":"atlas-r-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-r-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    # The transport adapter must reproduce the exact F parent rather than
    # accepting an R table next to a merely label-compatible associator.
    mismatched_spec = copy.deepcopy(a4_spec)
    first_f_key = next(iter(mismatched_spec["F"]))
    mismatched_spec["F"][first_f_key] = _r_rat(0)
    _r_rejects(
        lambda: R.blob_document_from_spec_v3(
            mismatched_spec, a4_f["logical_presentation"]),
        "R transport accepted a different exact F parent")

    _r_rejects(
        lambda: R.build_validity_proposition(
            compact["logical_presentation"], z3_source_f_proposition),
        "R validity used a different F proposition")
    tampered_logical = copy.deepcopy(compact["logical_presentation"])
    tampered_logical["payload"]["coordinates"][-1]["value"] = _r_rat(-1)
    _r_rejects(
        lambda: R.validate_logical_presentation_identity(tampered_logical),
        "R logical identity payload changed without remint")
    tampered_proposition_payload = copy.deepcopy(semion_proposition["payload"])
    tampered_proposition_payload["outcome"] = "PROVED_INVALID"
    reminted_tamper = CI.mint_identity(
        semion_proposition["domain"], semion_proposition["namespace"],
        tampered_proposition_payload)
    _r_rejects(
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
        _r_rejects(
            lambda: R.build_validity_proposition(
                compact["logical_presentation"], semion_f_proposition),
            "ordinary/independent R disagreement was ignored")
    finally:
        R._run_replays = original_replay

    print(
        "matrix_artifact_test R: dense/strict-unit physical "
        "separation, complete scalar and genuine-multiplicity logical "
        "universes, two exact local-braiding replays, exact-root, relative "
        "gauge, rank-one, noncommutative Vec(S3), non-diagonal Rep(A4), and "
        "adversarial controls pass")


def main():
    check_replay_progress()
    check_n()
    check_f()
    check_r()


if __name__ == "__main__":
    main()
