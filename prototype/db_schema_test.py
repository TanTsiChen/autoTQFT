"""Regression test for the Python<->Julia data contracts.

Checks external scalar spec@v1 inputs, exact-root spec@v3 and verdicts. Valid documents pass and every off-contract mutation
is REJECTED (never silently accepted) -- so a boundary corruption is a clean error, not a mis-read.
The producer-side Python validator and the exact Julia checker both enforce the contract; neither
may rely on the other to make an off-contract object safe.  Run: python3 db_schema_test.py
"""
import json
import copy
import itertools
import os
import random
import sys
from unittest.mock import patch

import jsonschema

from autotqft.evidence import category_contract as DBS


def _spec():
    return {"schema": "spec@v1", "ring": "FR_x", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["2", "2", "1", 1]], "F": {"1|1|1|1|1|1": {"rat": [-1, -1]}},
            "R": {"1|1|1": {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}},   # minpoly x^2+1, the root i
            "unrecognised": [], "multiplicity_free": True}


def _spec_v3_matrix():
    # a genuine multiplicity-2 channel: N(2,2,2) = 2; F/R entries address it with indices
    return {"schema": "spec@v3", "indexing": "multiplicity@v2", "ring": "FR_m", "cat": "cat_1", "labels": ["1", "2"], "unit": "1",
            "N": [["1", "1", "1", 1], ["1", "2", "2", 1], ["2", "1", "2", 1],
                  ["2", "2", "1", 1], ["2", "2", "2", 2]],
            "F": {"2|2|2|2|1|2|1|1|2|2": {"rat": [1, 2]}},
            "R": {"2|2|2|1|2": {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}},
            "unrecognised": [], "multiplicity_free": False}


def _spec_v3_scalar():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "FR_exact",
        "cat": "cat_1",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {
            "x|x|x|x|x|x": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        },
        "R": {"1|1|1": {"rat": [1, 2]}},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _verdicts():
    return {"schema": "verdicts@v1", "results": {
        "FR_x__cat_1.json": {
            "verdict": "MTC_pseudounitary",
            "detail": "rank=2; full unitarizability unresolved", "time": 0.5,
            "rank": 2,
            "twist_h": [0.0, 0.25],
            "twist_h_exact": ["0", "1/4"],
            "twist_h_by_label_exact": {"1": "0", "2": "1/4"},
            "gauss": [0.0, 1.0],
            "gauss_phase_exact": "1/4",
            "central_charge_mod_8_exact": "2",
            "pseudo_unitary": True, "unitarizability": "UNRESOLVED",
            "spherical_structure": "PROVED",
            "spherical_structure_origin": "canonical_from_pseudounitarity",
            "ribbon_structure": "PROVED",
            "ribbon_structure_origin": "canonical_spherical_structure_plus_braiding",
            "muger_center_kind": "trivial",
            "muger_center_simple_labels": ["1"],
            "global_dimension": "2", "fp_global_dimension": "2"},
        "FR_y__cat_1.json": {"verdict": "fusion", "detail": "no braiding data", "time": 0.1}}}


def _rejects(doc, validate, why):
    try:
        validate(doc)
    except jsonschema.ValidationError:
        return
    raise AssertionError("off-contract document was ACCEPTED: " + why)


def _schema_definition_reuse():
    """Reuse definition checking, not instance verdicts or semantic checks."""
    def outcome(validate, document):
        try:
            validate(document)
        except jsonschema.ValidationError as exc:
            return (type(exc), exc.message, list(exc.absolute_path),
                    list(exc.absolute_schema_path))
        return None

    documents = [None, {}, [], _spec(), _spec_v3_scalar(),
                 _spec_v3_matrix(), _verdicts()]
    DBS._schema_validator.cache_clear()
    for filename in (
            "spec.schema.json", "spec_v3.schema.json",
            "verdicts.schema.json", "fusion_category_realization.schema.json"):
        definition = DBS.schema(filename)
        expected = [outcome(lambda doc: jsonschema.validate(doc, definition), doc)
                    for doc in documents]
        validator = jsonschema.validators.validator_for(definition)
        with patch.object(validator, "check_schema", wraps=validator.check_schema) as checked:
            for _ in range(2):
                actual = [outcome(lambda doc: DBS._validate_schema(doc, filename), doc)
                          for doc in documents]
                assert actual == expected, filename
            assert checked.call_count == 1, filename

    changed = _spec_v3_scalar()
    DBS.validate_spec_v3(changed)
    changed["unit"] = "not-a-label"
    _rejects(changed, DBS.validate_spec_v3, "mutated input after schema reuse")
    print("db_schema_definition_reuse: all consumed schema drafts/errors preserved; inputs rechecked")


def _complete_coordinate_controls():
    """Independent dense-key oracle; no ring/category law assumed by either arm."""
    rng = random.Random(29041)
    count = 0
    for rank in range(1, 5):
        labels = [str(i) for i in range(rank)]
        nonunit = labels[1:]
        for scalar in (True, False):
            for _ in range(6):
                n = {key: rng.randrange(2 if scalar else 3)
                     for key in itertools.product(labels, repeat=3) if rng.randrange(3) == 0}
                F, R = {}, {}
                for a, b, c in itertools.product(nonunit, repeat=3):
                    for d, e, f in itertools.product(labels, repeat=3):
                        bounds = [n.get(k, 0) for k in ((a, b, e), (e, c, d), (b, c, f), (a, f, d))]
                        for indices in itertools.product(*(range(1, size + 1) for size in bounds)):
                            key = "|".join((a, b, c, d, e, f) + (() if scalar else tuple(map(str, indices))))
                            F[key] = {"rat": [0, 1]}
                for a, b in itertools.product(nonunit, repeat=2):
                    for c in labels:
                        for alpha in range(1, n.get((a, b, c), 0) + 1):
                            for beta in range(1, (1 if scalar else n.get((b, a, c), 0)) + 1):
                                key = "|".join((a, b, c) + (() if scalar else (str(alpha), str(beta))))
                                R[key] = {"rat": [0, 1]}
                for braided in (False, True):
                    spec = dict(schema="spec@v3", indexing="scalar@v1" if scalar else "multiplicity@v2",
                                ring="structural-control", cat="no-coherence-claim", labels=labels, unit="0",
                                N=[[*key, value] for key, value in n.items()], F=F, R=R if braided else {},
                                unrecognised=[], multiplicity_free=scalar)
                    DBS.validate_complete_spec_v3(spec, braided=braided)
                    count += 1
                    for field in ("F", "R"):
                        if spec[field]:
                            keys = list(spec[field])
                            for absent in ({keys[0]}, {keys[-1]}, set(keys[::2])):
                                missing = dict(spec, **{field: {k: v for k, v in spec[field].items() if k not in absent}})
                                try:
                                    DBS.validate_complete_spec_v3(missing, braided=braided)
                                except DBS.IncompletePresentation as exc:
                                    diagnostic = exc.coordinate_diagnostics
                                    assert set(diagnostic) == {field}
                                    assert diagnostic[field]["missing_count"] == len(absent)
                                    examples = diagnostic[field]["missing_examples"]
                                    assert len(examples) == len(set(examples)) == min(8, len(absent))
                                    assert set(examples) <= absent
                                else:
                                    raise AssertionError("missing %s coordinates were accepted" % field)
                    unit_entry = dict(spec, F=dict(F))
                    key = "0|0|0|0|0|0" + ("" if scalar else "|1|1|1|1")
                    unit_entry["F"][key] = {"rat": [1, 1]}
                    if n.get(("0", "0", "0"), 0):
                        # The structural reader retains explicit unit values,
                        # even contradictions; exact verification decides them.
                        for value in (1, 0):
                            unit_entry["F"][key] = {"rat": [value, 1]}
                            original = copy.deepcopy(unit_entry)
                            assert DBS.validate_complete_spec_v3(unit_entry, braided=braided) == original
                            assert unit_entry == original
                    else:
                        _rejects(unit_entry, lambda doc: DBS.validate_complete_spec_v3(doc, braided=braided),
                                 "unit coordinate has no fusion support")
    # Completeness must count, not enumerate this impossible output. The
    # missing m^4 block is a structural nonresult, not nonexistence of a category.
    huge = dict(schema="spec@v3", indexing="multiplicity@v2", ring="count-only", cat="not-a-category",
                labels=["1", "x"], unit="1", N=[["x", "x", "x", 10 ** 8]],
                F={}, R={}, unrecognised=[], multiplicity_free=False)
    try:
        DBS.validate_complete_spec_v3(huge, braided=True)
    except DBS.IncompletePresentation as exc:
        assert "F 0/%d, R 0/%d" % (10 ** 32, 10 ** 16) in str(exc)
        assert exc.coordinate_diagnostics["F"]["missing_count"] == 10 ** 32
        assert exc.coordinate_diagnostics["R"]["missing_count"] == 10 ** 16
        assert exc.coordinate_diagnostics["F"]["missing_examples"] == [
            "x|x|x|x|x|x|1|1|1|%d" % i for i in range(1, 9)]
        assert exc.coordinate_diagnostics["R"]["missing_examples"] == [
            "x|x|x|1|%d" % i for i in range(1, 9)]
    else:
        raise AssertionError("an unmaterialized multiplicity block was accepted")
    print("complete_spec_v3: %d complete scalar/matrix NF/NFR coordinate oracles and missing/unit controls pass" % count)


def main():
    _complete_coordinate_controls()
    assert DBS.CURRENT_BRAIDED_TERMINAL_VERDICTS == frozenset({
        "MTC_pseudounitary", "degenerate_braided_nonunitary",
        "nondegenerate_braided_nonunitary", "premodular",
        "symmetric", "symmetric_nonunitary",
    })
    _schema_definition_reuse()
    DBS.validate_spec(_spec())                                     # positive
    counterexample = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_013_toric_counterexample.json")
    exact_positive = DBS.validate_spec(json.load(open(counterexample)))
    assert exact_positive["ring"] == "R6_013"
    assert len(exact_positive["F"]) == 501
    constructive_path = os.path.join(
        os.path.dirname(__file__), "fixtures", "fusion_category",
        "r6_015_ds3_subcategory.json")
    constructive = DBS.validate_fusion_realization(
        json.load(open(constructive_path)))
    assert constructive["ring"] == "R6_015"
    assert len(constructive["N"]) == 56
    DBS.validate_verdicts(_verdicts())
    legacy_verdicts = _verdicts()
    legacy = legacy_verdicts["results"]["FR_x__cat_1.json"]
    legacy["verdict"] = "UMTC"
    legacy.pop("pseudo_unitary")
    legacy.pop("unitarizability")
    for field in ("spherical_structure", "spherical_structure_origin",
                  "ribbon_structure", "ribbon_structure_origin",
                  "muger_center_kind", "muger_center_simple_labels",
                  "global_dimension", "fp_global_dimension"):
        legacy.pop(field)
    # Historical UMTC is readable for migration, but carries no current
    # full-unitarizability certificate.
    DBS.validate_verdicts(legacy_verdicts)
    nonpseudo_verdicts = _verdicts()
    nonpseudo = nonpseudo_verdicts["results"]["FR_x__cat_1.json"]
    nonpseudo.update({
        "verdict": "nondegenerate_braided_nonunitary",
        "detail": "braided with trivial center; no ribbon witness",
        "pseudo_unitary": False,
        "unitarizability": "DISPROVED_BY_NON_PSEUDOUNITARITY",
        "spherical_structure": "NOT_SUPPLIED",
        "spherical_structure_origin": "none",
        "ribbon_structure": "NOT_SUPPLIED",
        "ribbon_structure_origin": "none",
        "muger_center_kind": "trivial",
        "muger_center_simple_labels": ["1"],
        "global_dimension": "1", "fp_global_dimension": "2",
    })
    for field in ("twist_h", "twist_h_exact", "twist_h_by_label_exact",
                  "gauss", "gauss_phase_exact",
                  "central_charge_mod_8_exact"):
        nonpseudo.pop(field)
    DBS.validate_verdicts(nonpseudo_verdicts)
    nonpseudo_with_twist = json.loads(json.dumps(nonpseudo_verdicts))
    nonpseudo_with_twist["results"]["FR_x__cat_1.json"]["twist_h"] = [0.0, 0.5]
    _rejects(nonpseudo_with_twist, DBS.validate_verdicts,
             "non-pseudo-unitary bare N/F/R row carries derived twist data")
    nonpseudo_no_center = json.loads(json.dumps(nonpseudo_verdicts))
    nonpseudo_no_center["results"]["FR_x__cat_1.json"].pop("muger_center_kind")
    _rejects(nonpseudo_no_center, DBS.validate_verdicts,
             "non-pseudo-unitary braided tag lacks structured center evidence")
    spec_negatives = [
        (lambda d: d.pop("F"), "spec missing F"),
        (lambda d: d.__setitem__("schema", "spec@v2"), "spec wrong version"),
        (lambda d: d.__setitem__("N", [["1", "1", "1"]]), "N row is a 3-tuple not [a,b,c,mult]"),
        (lambda d: d.__setitem__("multiplicity_free", "yes"), "multiplicity_free not a bool"),
        (lambda d: d.__setitem__("labels", []), "labels empty"),
        (lambda d: d.__setitem__("labels", ["1", "1"]), "duplicate basis labels"),
        (lambda d: d.__setitem__("labels", ["1", "bad|label"]), "label contains key delimiter"),
        (lambda d: d["N"].append(["1", "1", "1", 2]), "duplicate N key is not aggregated"),
        (lambda d: d["N"].append(["1", "9", "1", 1]), "N key uses an unknown label"),
        (lambda d: d["N"].append(["1", "2", "2", -1]), "negative fusion coefficient"),
        (lambda d: d["N"].append(["1", "2", "2", 2]),
         "multiplicity_free=true with a multiplicity-two channel"),
        (lambda d: d["F"].__setitem__("1|1", {"rat": [1, 1]}), "malformed F key"),
        (lambda d: d["F"].__setitem__("1|1|1|1|1|9", {"rat": [1, 1]}),
         "F key uses an unknown label"),
        (lambda d: d["F"].__setitem__("1|1|1|1|1|1", {"rat": [1, 0]}),
         "zero rational denominator"),
        (lambda d: d["R"].__setitem__(
            "1|1|1", {"coeffs": [1, 0], "re": 0.0, "im": 1.0}),
         "zero polynomial leading coefficient"),
        (lambda d: d["R"].__setitem__(
            "1|1|1", {"coeffs": [1, 0, 1], "re": float("nan"), "im": 1.0}),
         "non-finite root selector"),
        (lambda d: d["F"].__setitem__("k", {"rat": [1]}), "rat not a [p,q] pair"),
        (lambda d: d["F"].__setitem__("k", {"coeffs": [1, 2], "re": 0.0}), "algnum coeffs form missing im"),
        (lambda d: d.__setitem__("extra", 1), "unknown top-level field (v1 is frozen)"),
    ]
    for mut, why in spec_negatives:
        s = _spec(); mut(s); _rejects(s, DBS.validate_spec, why)

    # R rows are source-basis indices and columns are target-basis indices.
    # This asymmetric shape control is not a based ring; it exists only to
    # make the cross-field schema convention observable before the based-ring
    # gate rejects the scientific proposal.
    oriented_r = _spec_v3_matrix()
    next(row for row in oriented_r["N"]
         if row[:3] == ["2", "1", "2"])[3] = 2
    oriented_r["R"]["1|2|2|1|2"] = {"rat": [1, 1]}
    DBS.validate_spec_v3(oriented_r)
    bad_oriented_r = json.loads(json.dumps(oriented_r))
    bad_oriented_r["R"]["1|2|2|2|1"] = {"rat": [1, 1]}
    _rejects(
        bad_oriented_r, DBS.validate_spec_v3,
        "R source-row index is incorrectly bounded by the target space")

    matrix_negatives = [
        (lambda d: d.__setitem__("schema", "spec@v2"), "retired matrix envelope"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2", {"rat": [1, 2]}),
         "scalar-shaped 6-part F key in a matrix doc"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|1|1|3|2", {"rat": [1, 2]}),
         "gamma index 3 exceeds N(2,2,2)=2"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|0|1|2|2", {"rat": [1, 2]}),
         "multiplicity index 0 (indices are 1-based)"),
        (lambda d: d["F"].__setitem__("2|2|2|2|1|2|01|1|2|2", {"rat": [1, 2]}),
         "non-canonical index spelling cannot alias a logical matrix entry"),
        (lambda d: d["F"].__setitem__("2|2|9|2|1|2|1|1|2|2", {"rat": [1, 2]}),
         "unknown label in an F key"),
        (lambda d: d["R"].__setitem__("2|2|2|1|x", {"rat": [1, 2]}),
         "non-integer multiplicity index"),
        (lambda d: d["R"].__setitem__("2|2|1|1|2", {"rat": [1, 2]}),
         "R beta index 2 exceeds N(2,2,1)=1"),
    ]
    for mut, why in matrix_negatives:
        s = _spec_v3_matrix(); mut(s); _rejects(s, DBS.validate_spec_document, why)

    DBS.validate_spec_v3(_spec_v3_scalar())
    DBS.validate_spec_v3(_spec_v3_matrix())
    DBS.validate_spec_document(_spec())
    DBS.validate_spec_document(_spec_v3_matrix())
    DBS.validate_spec_document(_spec_v3_scalar())
    DBS.validate_scalar_spec(_spec())
    DBS.validate_scalar_spec(_spec_v3_scalar())
    _rejects(
        _spec_v3_matrix(), DBS.validate_scalar_spec,
        "matrix-indexed v3 is admitted to the scalar checker")
    _rejects(
        {"schema": "spec@v99"}, DBS.validate_spec_document,
        "unknown specification version is admitted")
    duplicate_spec_documents = [
        (
            '{"schema":"spec@v3","schema":"spec@v3"}',
            "top-level duplicate spec member is silently collapsed"),
        (
            '{"schema":"spec@v3","indexing":"scalar@v1",'
            '"ring":"x","cat":"","labels":["1"],"unit":"1",'
            '"N":[["1","1","1",1]],'
            '"F":{"1|1|1|1|1|1":{"rat":[1,1],"rat":[1,1]}},'
            '"R":{},"unrecognised":[],"multiplicity_free":true}',
            "nested duplicate exact-value member is silently collapsed"),
    ]
    for raw, why in duplicate_spec_documents:
        try:
            DBS.loads_spec_document(raw)
        except jsonschema.ValidationError:
            pass
        else:
            raise AssertionError(why)
    spec_v3_scalar_negatives = [
        (lambda d: d.__setitem__("schema", "spec@v1"),
         "v3 exact-root document is mislabeled as a legacy contract"),
        (lambda d: d["F"].__setitem__(
            "x|x|x|x|x|x",
            {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}),
         "v3 accepts a finite-decimal root selector"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_order", "library_iteration_order"),
         "v3 root order is not the exact public order"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_index", 3),
         "v3 root index exceeds the polynomial degree"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "root_index", 2.0),
         "v3 root index is a floating value despite its integral value"),
        (lambda d: d["N"][0].__setitem__(3, 1.0),
         "v3 fusion multiplicity is floating rather than exact integer data"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [2, 0, 2]),
         "v3 indexed polynomial is not primitive"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [-1, 0, -1]),
         "v3 indexed polynomial has negative leading coefficient"),
        (lambda d: d["F"]["x|x|x|x|x|x"].__setitem__(
            "coeffs", [-1, 0, 1]),
         "v3 indexed polynomial is reducible"),
        (lambda d: d["R"].__setitem__("1|1|1", {"rat": [2, 4]}),
         "v3 rational is not reduced"),
        (lambda d: d["R"].__setitem__("1|1|1", {"rat": [-1, -2]}),
         "v3 rational denominator is not positive"),
        (lambda d: d.__setitem__("indexing", "multiplicity@v2"),
         "v3 indexing declaration disagrees with scalar keys"),
        (lambda d: d["N"].append(["x", "x", "x", 2]),
         "v3 scalar indexing carries multiplicity greater than one"),
    ]
    for mut, why in spec_v3_scalar_negatives:
        s = _spec_v3_scalar()
        mut(s)
        _rejects(s, DBS.validate_spec_v3, why)
    matrix_bad = _spec_v3_matrix()
    matrix_bad["F"]["2|2|2|2|1|2|1|1|3|2"] = {"rat": [1, 2]}
    _rejects(
        matrix_bad, DBS.validate_spec_v3,
        "v3 multiplicity index exceeds its fusion coefficient")

    # Both indexing branches must check every supplied F and R value, even
    # though common object shape and branch-specific coordinates are separate.
    invalid_values = (
        None, True, 1, "1", [], {}, {"rat": [1]}, {"rat": [1, 0]},
        {"rat": [True, 1]}, {"rat": [1.0, 1]}, {"rat": [2, 4]},
        {"rat": [1, 1], "extra": 0},
        {"coeffs": [1, 0, 1], "re": 0.0, "im": 1.0},
        {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1",
         "root_index": 3},
    )
    for make_spec in (_spec_v3_scalar, _spec_v3_matrix):
        for table in ("F", "R"):
            for value in invalid_values:
                document = make_spec()
                document[table][next(iter(document[table]))] = value
                _rejects(document, DBS.validate_spec_v3,
                         "invalid exact value accepted by " + table)

    verdict_negatives = [
        (lambda d: d.__setitem__("schema", "verdicts@v2"), "verdicts wrong version"),
        (lambda d: d.pop("results"), "verdicts missing results"),
        (lambda d: d["results"]["FR_x__cat_1.json"].pop("verdict"), "record missing verdict"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("twist_h", "0.0,0.25"),
         "twist_h a scraped string not an array"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("gauss", [0.7]), "gauss not a [re,im] pair"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("pseudo_unitary", False),
         "pseudo-unitary MTC tag contradicts its explicit predicate"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "unitarizability", "DISPROVED_BY_NON_PSEUDOUNITARITY"),
         "pseudo-unitary MTC carries a non-pseudo-unitarity obstruction"),
        (lambda d: d["results"]["FR_x__cat_1.json"].pop("gauss_phase_exact"),
         "pseudo-unitary MTC omits exact Gauss-phase data"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "twist_h_exact", ["0", "2/8"]),
         "exact twist uses non-canonical rational syntax"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "twist_h_exact", ["1/4", "0"]),
         "exact twist fingerprint is not sorted"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "central_charge_mod_8_exact", "3"),
         "exact central charge disagrees with the Gauss phase"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "muger_center_kind", "nontrivial"),
         "pseudo-unitary MTC claims a nontrivial center"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "ribbon_structure", "NOT_SUPPLIED"),
         "pseudo-unitary MTC lacks ribbon structure"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__(
            "muger_center_simple_labels", ["1", "1"]),
         "Muger-center list contains duplicates"),
        (lambda d: d["results"]["FR_x__cat_1.json"].__setitem__("time", float("nan")),
         "verdict runtime is non-finite"),
    ]
    for mut, why in verdict_negatives:
        v = _verdicts(); mut(v); _rejects(v, DBS.validate_verdicts, why)

    n = (len(spec_negatives) + len(matrix_negatives) + 1 +
         len(duplicate_spec_documents) +
         len(spec_v3_scalar_negatives) + 1 + 4 * len(invalid_values) +
         len(verdict_negatives))
    print("db_schema_test: all contract assertions pass "
          "(external scalar v1 and exact-root v3 positives valid, "
          "%d off-contract rejected)" % n)


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit("usage: db_schema_test.py")
    main()
