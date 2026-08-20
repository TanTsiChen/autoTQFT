"""Per-member independent C6 qualification for causal A1 levels 1--4.

This adapter consumes the process-local primary qualification only to bind the
same four immutable N/F/R subjects and the corresponding primary receipts.  It
does not consume primary verdicts inside the mathematical kernel.  For each
member it independently rechecks the dense based ring, then a snapshotted
Julia implementation checks every F pentagon exactly once and checks the R
child only after that same member's independently proved F state.

The four levels remain four different mathematical subjects.  A single Julia
process merely amortizes runtime startup; it grants no shared-F, quotient,
equivalence, identity, admission, release, writer, product, or census claim.
"""

import hashlib

import atlas_n_based_ring_independent as N_REPLAY
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_causal_symmetry_a1_independent_c6_runner as RUNNER
import solver_verifier_causal_symmetry_a1_primary_qualification as PRIMARY
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-a1-independent-c6-result@v1-candidate"
MEMBER_SCHEMA = (
    "scientific-causal-a1-independent-c6-member@v1-candidate")
INPUT_SCHEMA = "scientific-causal-a1-independent-c6-input@v1-candidate"
F_TRANSPORT_SCHEMA = (
    "scientific-causal-a1-independent-c6-nf-transport@v1-candidate")
R_TRANSPORT_SCHEMA = (
    "scientific-causal-a1-independent-c6-nfr-transport@v1-candidate")

AUTHORITY = (
    "four_distinct_a1_member_independent_c6_local_validity_"
    "no_c7_no_identity_no_admission_no_release")
MEMBER_AUTHORITY = (
    "one_a1_member_independent_n_f_and_parent_dependent_r_local_validity_"
    "no_equivalence_no_category_authority")
INPUT_AUTHORITY = (
    "four_exact_primary_bound_a1_subjects_for_independent_c6_"
    "no_primary_verdict_consumed_by_math_kernel")

RESULT_PREFIX = "causal-a1-independent-c6-result-sha256-"
MEMBER_PREFIX = "causal-a1-independent-c6-member-sha256-"
INPUT_PREFIX = "causal-a1-independent-c6-input-sha256-"
F_TRANSPORT_PREFIX = "causal-a1-independent-c6-f-transport-sha256-"
R_TRANSPORT_PREFIX = "causal-a1-independent-c6-r-transport-sha256-"
N_REPLAY_PREFIX = "causal-a1-independent-c6-n-replay-sha256-"
KERNEL_INPUT_PREFIX = "causal-a1-independent-c6-kernel-input-sha256-"
KERNEL_RESULT_PREFIX = "causal-a1-independent-c6-kernel-result-sha256-"

RESULT_TAG = "autotqft-causal-a1-independent-c6-result@v1"
MEMBER_TAG = "autotqft-causal-a1-independent-c6-member@v1"
INPUT_TAG = "autotqft-causal-a1-independent-c6-input@v1"
_LEVELS = (1, 2, 3, 4)
_RANKS = (2, 3, 4, 5)

_DOMAIN_COUNT_FIELDS = {
    "rank",
    "n_dense_coordinates",
    "n_positive_rows",
    "f_nonunit_transport_coordinates",
    "f_required_nonunit_matrix_entries",
    "associator_invertibility_blocks",
    "associator_matrix_entries",
    "pentagon_equations",
    "pentagon_left_contraction_terms",
    "pentagon_right_contraction_terms",
    "r_nonunit_transport_coordinates",
    "r_required_nonunit_matrix_entries",
    "r_invertibility_blocks",
    "r_matrix_entries_including_strict_unit_closure",
    "braided_commutativity_coordinates",
    "hexagon_path_space_blocks",
    "hexagon_matrix_entries_per_orientation",
    "hexagon_equations_both_orientations",
    "hexagon_left_contraction_terms_both_orientations",
    "hexagon_right_contraction_terms_both_orientations",
}

_F_LOGICAL_SCHEMA = "atlas-f-logical-coordinate-presentation@v1"
_R_LOGICAL_SCHEMA = "atlas-r-logical-coordinate-presentation@v1"
_N_LOGICAL_SCHEMA = "atlas-n-logical-coordinate-presentation@v2"
_NF_SCHEMA = "complete-exact-nf-presentation@v1"
_NFR_SCHEMA = "complete-exact-nfr-presentation@v1"

_PROPOSITION_PROFILE = {
    "F": "fusion-category-validity@v1",
    "R": "braided-fusion-category-validity@v1",
}
_ROUTE_PROFILE = {
    "F": "symmetry-a1-independent-matrix-fusion@v1",
    "R": "symmetry-a1-independent-matrix-braided-after-proved-f@v1",
}

_METHOD_TRUE_FIELDS = (
    "source_primary_qualification_process_bound",
    "one_distinct_subject_per_level",
    "member_treated_as_its_own_based_ring_subject",
    "physical_and_logical_coordinates_exactly_cross_checked",
    "independent_dense_n_replay_used",
    "complete_matrix_f_coordinate_domain_replayed",
    "complete_matrix_r_coordinate_domain_replayed_after_same_member_f",
    "one_f_execution_per_n_admitted_member",
    "one_fresh_snapshotted_julia_batch_process_used",
    "primary_implementation_distinct_from_independent_implementation",
    "external_source_inputs_removed",
)

_AUTHORITY_FALSE_FIELDS = (
    "primary_verdict_consumed_by_math_kernel",
    "shared_fusion_family_context_assumed",
    "shared_based_ring_context_assumed",
    "cross_member_mathematical_state_reused",
    "shared_fusion_family_quotient_computed",
    "cross_member_equivalence_inferred",
    "cross_member_category_identity_inferred",
    "independent_c6_assurance_established",
    "two_path_c6_assurance_established",
    "independent_c7_assurance_established",
    "solution_family_exhaustion_recomputed",
    "global_quotient_recomputed",
    "solver_invoked",
    "heuristic_pruning_used",
    "equivalence_authority",
    "category_identity_authority",
    "construction_to_category_identity_membership_established",
    "admission_authority",
    "release_qualification_established",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "category_rank_census_authority",
    "unbounded_family_census_authority",
    "scientific_census_authority",
)


class CausalA1IndependentC6Rejected(ValueError):
    """The source binding, independent result, or evidence closure failed."""


class CausalA1IndependentC6Unavailable(RuntimeError):
    """The selected exact independent implementation could not run."""


_EXECUTION_FACTORY_TOKEN = object()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalA1IndependentC6Rejected(label + " changed profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " is not an exact artifact binding") from exc
    if expected != reference:
        raise CausalA1IndependentC6Rejected(
            label + " bytes differ from their reference")
    return raw


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "independent C6 evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "independent C6 artifact address has unequal bytes")
    store[reference["artifact_id"]] = raw


def _document_from_execution(execution, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = execution.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1IndependentC6Rejected(
            label + " is not canonical exact JSON")
    return document, raw


def _same_identity(left, right, label):
    try:
        same = left["id"] == right["id"] and CI.compare_identity_for_write(
            left, right)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(label + " is malformed") from exc
    if not same:
        raise CausalA1IndependentC6Rejected(label + " changed")


def _logical_identity(document, expected_schema, label):
    try:
        CI.validate_identity(document)
        if document["payload"].get("schema") != expected_schema:
            raise CausalA1IndependentC6Rejected(
                label + " has the wrong logical profile")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CausalA1IndependentC6Rejected):
            raise
        raise CausalA1IndependentC6Rejected(
            label + " is not a valid canonical identity") from exc
    return document


def _positive_n_rows(n_payload, token):
    labels = n_payload["basis_labels"]
    rank = len(labels)
    coefficients = n_payload["coefficients"]
    if len(coefficients) != rank ** 3:
        raise CausalA1IndependentC6Rejected(
            "logical N tensor has the wrong complete size")
    rows = []
    for a in range(rank):
        for b in range(rank):
            for c in range(rank):
                value = coefficients[(a * rank + b) * rank + c]
                if (
                        not isinstance(value, int) or
                        isinstance(value, bool) or value < 0):
                    raise CausalA1IndependentC6Rejected(
                        "logical N tensor has a nonnegative-integer defect")
                if value:
                    rows.append([
                        token[labels[a]], token[labels[b]], token[labels[c]],
                        value,
                    ])
    return rows


def _logical_f_transport(logical_f):
    _logical_identity(logical_f, _F_LOGICAL_SCHEMA, "logical F")
    payload = logical_f["payload"]
    logical_n = payload["n_logical_presentation"]
    _logical_identity(logical_n, _N_LOGICAL_SCHEMA, "logical N parent")
    n_payload = logical_n["payload"]
    labels = payload["basis_labels"]
    if (
            labels != n_payload["basis_labels"] or
            payload["unit_label"] != n_payload["unit_label"] or
            not labels or len(set(labels)) != len(labels)):
        raise CausalA1IndependentC6Rejected(
            "logical F and N label universes differ")
    tokens = ["o%d" % index for index in range(len(labels))]
    token = dict(zip(labels, tokens))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            # Check before projection; a content-addressed logical identity is
            # not by itself evidence that the strict-unit value is correct.
            expected = (
                int(
                    entry["e"] == entry["b"] and
                    entry["f"] == entry["d"] and
                    entry["beta"] == entry["gamma"])
                if entry["a"] == unit else
                int(
                    entry["e"] == entry["a"] and
                    entry["f"] == entry["c"] and
                    entry["beta"] == entry["delta"])
                if entry["b"] == unit else
                int(
                    entry["e"] == entry["d"] and
                    entry["f"] == entry["b"] and
                    entry["alpha"] == entry["delta"]))
            if entry["value"] != {"rat": [expected, 1]}:
                raise CausalA1IndependentC6Rejected(
                    "logical strict-unit F coordinate is contradictory")
            continue
        try:
            key = "|".join([
                token[entry[field]]
                for field in ("a", "b", "c", "d", "e", "f")
            ] + [
                str(entry[field])
                for field in ("alpha", "beta", "gamma", "delta")
            ])
        except (KeyError, TypeError) as exc:
            raise CausalA1IndependentC6Rejected(
                "logical F coordinate is malformed") from exc
        if key in table:
            raise CausalA1IndependentC6Rejected(
                "logical F transport repeats a coordinate")
        table[key] = _copy_exact(entry["value"])
    rows = _positive_n_rows(n_payload, token)
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "symmetry-a1-independent-c6-parent-bound-f",
        "cat": "candidate-independent-presentation",
        "labels": tokens,
        "unit": token[unit],
        "N": rows,
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in rows),
    }


def _logical_r_transport(logical_r, logical_f):
    _logical_identity(logical_r, _R_LOGICAL_SCHEMA, "logical R")
    payload = logical_r["payload"]
    _same_identity(
        payload["f_logical_presentation"], logical_f,
        "logical R-to-F parent")
    document = _logical_f_transport(logical_f)
    labels = payload["basis_labels"]
    f_payload = logical_f["payload"]
    if (
            labels != f_payload["basis_labels"] or
            payload["unit_label"] != f_payload["unit_label"]):
        raise CausalA1IndependentC6Rejected(
            "logical R and F label universes differ")
    token = dict(zip(labels, document["labels"]))
    unit = payload["unit_label"]
    table = {}
    for entry in payload["coordinates"]:
        if entry["a"] == unit or entry["b"] == unit:
            # Strict-unit R is the identity in the bound fusion-space bases.
            expected = int(
                entry["source_row"] == entry["target_column"])
            if entry["value"] != {"rat": [expected, 1]}:
                raise CausalA1IndependentC6Rejected(
                    "logical strict-unit R coordinate is contradictory")
            continue
        try:
            key = "|".join([
                token[entry["a"]], token[entry["b"]], token[entry["c"]],
                str(entry["source_row"]), str(entry["target_column"]),
            ])
        except (KeyError, TypeError) as exc:
            raise CausalA1IndependentC6Rejected(
                "logical R coordinate is malformed") from exc
        if key in table:
            raise CausalA1IndependentC6Rejected(
                "logical R transport repeats a coordinate")
        table[key] = _copy_exact(entry["value"])
    document["ring"] = "symmetry-a1-independent-c6-parent-bound-r"
    document["cat"] = "candidate-independent-braiding-presentation"
    document["R"] = table
    return document


def _physical_matrix_transport(spec, *, include_r):
    try:
        DBS.validate_spec_v3(spec)
    except Exception as exc:
        raise CausalA1IndependentC6Rejected(
            "physical C6 source is not exact spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise CausalA1IndependentC6Rejected(
            "symmetry A1 C6 requires complete scalar input")
    labels = list(spec["labels"])
    token = {label: "o%d" % index for index, label in enumerate(labels)}
    unit = spec["unit"]
    coefficients = {
        (a, b, c): value for a, b, c, value in spec["N"]}
    n_rows = []
    for a in labels:
        for b in labels:
            for c in labels:
                value = coefficients.get((a, b, c), 0)
                if value:
                    n_rows.append([token[a], token[b], token[c], value])
    f_table = {}
    for key in sorted(spec["F"]):
        parts = key.split("|")
        if len(parts) != 6 or any(part not in token for part in parts):
            raise CausalA1IndependentC6Rejected(
                "physical scalar F key is malformed")
        if unit in parts[:3]:
            # Match the logical-side closure check before dropping redundant
            # scalar unit entries from the kernel transport.
            a, b, c, d, e, f = parts
            expected = (
                int(e == b and f == d) if a == unit else
                int(e == a and f == c) if b == unit else
                int(e == d and f == b))
            if spec["F"][key] != {"rat": [expected, 1]}:
                raise CausalA1IndependentC6Rejected(
                    "physical strict-unit F coordinate is contradictory")
            continue
        matrix_key = "|".join(
            [token[part] for part in parts] + ["1", "1", "1", "1"])
        if matrix_key in f_table:
            raise CausalA1IndependentC6Rejected(
                "physical scalar F transport repeats a coordinate")
        f_table[matrix_key] = _copy_exact(spec["F"][key])
    r_table = {}
    if include_r:
        for key in sorted(spec["R"]):
            parts = key.split("|")
            if len(parts) != 3 or any(part not in token for part in parts):
                raise CausalA1IndependentC6Rejected(
                    "physical scalar R key is malformed")
            if unit in parts[:2]:
                # Scalar strict-unit R is exactly one.
                if spec["R"][key] != {"rat": [1, 1]}:
                    raise CausalA1IndependentC6Rejected(
                        "physical strict-unit R coordinate is contradictory")
                continue
            matrix_key = "|".join(
                [token[part] for part in parts] + ["1", "1"])
            if matrix_key in r_table:
                raise CausalA1IndependentC6Rejected(
                    "physical scalar R transport repeats a coordinate")
            r_table[matrix_key] = _copy_exact(spec["R"][key])
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": (
            "symmetry-a1-independent-c6-parent-bound-r" if include_r else
            "symmetry-a1-independent-c6-parent-bound-f"),
        "cat": (
            "candidate-independent-braiding-presentation" if include_r else
            "candidate-independent-presentation"),
        "labels": [token[label] for label in labels],
        "unit": token[unit],
        "N": n_rows,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _mathematical_domain_counts(f_transport, r_transport):
    """Count the exact finite matrix equation domain selected by the kernel.

    These are declared-domain counts derived independently from N.  They do
    not replace the snapshotted kernel result and carry no verdict by
    themselves; they make completeness and per-member work accounting
    inspectable without parsing human-readable detail strings.
    """
    labels = list(f_transport["labels"])
    if (
            not labels or labels != r_transport.get("labels") or
            f_transport.get("unit") != r_transport.get("unit")):
        raise CausalA1IndependentC6Rejected(
            "matrix-domain counting received different F/R label universes")
    n_table = {}
    for row in f_transport["N"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(label not in labels for label in row[:3]) or
                not isinstance(row[3], int) or isinstance(row[3], bool) or
                row[3] <= 0):
            raise CausalA1IndependentC6Rejected(
                "matrix-domain counting received a malformed positive N row")
        key = tuple(row[:3])
        if key in n_table:
            raise CausalA1IndependentC6Rejected(
                "matrix-domain counting received duplicate N coordinates")
        n_table[key] = row[3]

    def nv(a, b, c):
        return n_table.get((a, b, c), 0)

    unit = f_transport["unit"]
    nonunit = set(labels) - {unit}
    # Exact support indices.  All omitted N coordinates are mathematically
    # zero, so these joins enumerate the same finite sums as the dense loops
    # while never visiting a term whose product is already known to vanish.
    by_pair = {}
    by_first = {}
    by_second = {}
    for (a, b, c), value in n_table.items():
        by_pair.setdefault((a, b), []).append((c, value))
        by_first.setdefault(a, []).append((b, c, value))
        by_second.setdefault(b, []).append((a, c, value))
    for rows in (
            *by_pair.values(), *by_first.values(), *by_second.values()):
        rows.sort()

    f_required = 0
    for (a, b, e), n_ab_e in n_table.items():
        if a not in nonunit or b not in nonunit:
            continue
        for c, d, n_ec_d in by_first.get(e, ()):
            if c not in nonunit:
                continue
            for f, n_bc_f in by_pair.get((b, c), ()):
                f_required += (
                    n_ab_e * n_ec_d * n_bc_f * nv(a, f, d))

    associator_rows = {}
    associator_columns = {}
    for (a, b, e), n_ab_e in n_table.items():
        for c, d, n_ec_d in by_first.get(e, ()):
            key = (a, b, c, d)
            associator_rows[key] = (
                associator_rows.get(key, 0) + n_ab_e * n_ec_d)
    for (b, c, f), n_bc_f in n_table.items():
        for a, d, n_af_d in by_second.get(f, ()):
            key = (a, b, c, d)
            associator_columns[key] = (
                associator_columns.get(key, 0) + n_bc_f * n_af_d)
    associator_blocks = len(associator_rows)
    associator_entries = sum(
        rows * associator_columns.get(key, 0)
        for key, rows in associator_rows.items())

    pentagon_equations = 0
    pentagon_left_terms = 0
    pentagon_right_terms = 0
    pentagon_right_inner = {}
    for (a, b, f), n_ab_f in n_table.items():
        for c, g, n_fc_g in by_first.get(f, ()):
            for d, total, n_gd_total in by_first.get(g, ()):
                for l, n_cd_l in by_pair.get((c, d), ()):
                    for k, n_bl_k in by_pair.get((b, l), ()):
                        n_a_k_total = nv(a, k, total)
                        if not n_a_k_total:
                            continue
                        base = (
                            n_ab_f * n_fc_g * n_gd_total * n_cd_l *
                            n_bl_k * n_a_k_total)
                        pentagon_equations += base
                        pentagon_left_terms += base * nv(f, l, total)
                        inner_key = (a, b, c, d, g, k)
                        right_inner = pentagon_right_inner.get(inner_key)
                        if right_inner is None:
                            right_inner = sum(
                                n_bc_h * nv(a, h, g) * nv(h, d, k)
                                for h, n_bc_h in by_pair.get((b, c), ()))
                            pentagon_right_inner[inner_key] = right_inner
                        pentagon_right_terms += base * right_inner

    r_required = 0
    r_blocks = 0
    r_entries = 0
    for a in labels:
        for b in labels:
            for c in labels:
                n_ab_c = nv(a, b, c)
                if n_ab_c:
                    r_blocks += 1
                    r_entries += n_ab_c * n_ab_c
                    if a != unit and b != unit:
                        r_required += n_ab_c * nv(b, a, c)

    initial_paths = {}
    final_paths = {}
    for (c, a, e), n_ca_e in n_table.items():
        for b, d, n_eb_d in by_first.get(e, ()):
            initial_paths.setdefault((a, b, c, d), []).append(
                (e, n_ca_e * n_eb_d))
    for (b, c, g), n_bc_g in n_table.items():
        for a, d, n_ag_d in by_second.get(g, ()):
            final_paths.setdefault((a, b, c, d), []).append(
                (g, n_bc_g * n_ag_d))

    hexagon_blocks = len(initial_paths)
    hexagon_entries = 0
    hexagon_left_terms_one_orientation = 0
    hexagon_right_terms_one_orientation = 0
    for (a, b, c, d), initial_rows in initial_paths.items():
        final_rows = final_paths.get((a, b, c, d), ())
        initial = sum(value for _e, value in initial_rows)
        final = sum(value for _g, value in final_rows)
        hexagon_entries += initial * final
        right_inner = sum(
            n_ab_f * nv(c, f, d) * nv(f, c, d)
            for f, n_ab_f in by_pair.get((a, b), ()))
        hexagon_right_terms_one_orientation += (
            initial * final * right_inner)
        for e, initial_count in initial_rows:
            for g, final_count in final_rows:
                hexagon_left_terms_one_orientation += (
                    initial_count * final_count *
                    nv(a, c, e) * nv(c, b, g))

    counts = {
        "rank": len(labels),
        "n_dense_coordinates": len(labels) ** 3,
        "n_positive_rows": len(f_transport["N"]),
        "f_nonunit_transport_coordinates": len(f_transport["F"]),
        "f_required_nonunit_matrix_entries": f_required,
        "associator_invertibility_blocks": associator_blocks,
        "associator_matrix_entries": associator_entries,
        "pentagon_equations": pentagon_equations,
        "pentagon_left_contraction_terms": pentagon_left_terms,
        "pentagon_right_contraction_terms": pentagon_right_terms,
        "r_nonunit_transport_coordinates": len(r_transport["R"]),
        "r_required_nonunit_matrix_entries": r_required,
        "r_invertibility_blocks": r_blocks,
        "r_matrix_entries_including_strict_unit_closure": r_entries,
        "braided_commutativity_coordinates": len(labels) ** 3,
        "hexagon_path_space_blocks": hexagon_blocks,
        "hexagon_matrix_entries_per_orientation": hexagon_entries,
        "hexagon_equations_both_orientations": 2 * hexagon_entries,
        "hexagon_left_contraction_terms_both_orientations":
            2 * hexagon_left_terms_one_orientation,
        "hexagon_right_contraction_terms_both_orientations":
            2 * hexagon_right_terms_one_orientation,
    }
    if (
            counts["f_nonunit_transport_coordinates"] !=
                counts["f_required_nonunit_matrix_entries"] or
            counts["r_nonunit_transport_coordinates"] !=
                counts["r_required_nonunit_matrix_entries"]):
        raise CausalA1IndependentC6Rejected(
            "complete matrix transport differs from its N-derived domain")
    return counts


def _transport_reference(level, document):
    raw = CI.canonical_bytes(document)
    prefix = F_TRANSPORT_PREFIX if level == "F" else R_TRANSPORT_PREFIX
    schema = F_TRANSPORT_SCHEMA if level == "F" else R_TRANSPORT_SCHEMA
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), schema, raw), raw


def _n_replay_reference(level, document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        N_REPLAY_PREFIX + _sha256([
            "autotqft-causal-a1-independent-n-replay@v1", level, document]),
        N_REPLAY.SCHEMA, raw), raw


def _primary_receipt(execution, reference, subject, profile, label):
    receipt, raw = _document_from_execution(
        execution, reference, CONTRACT.RECEIPT_SCHEMA, label)
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " is not a valid verification receipt") from exc
    body = receipt["body"]
    if (
            body["subject"] != subject or
            body["proposition_profile"] != profile or
            body["outcome"] != "PROVED"):
        raise CausalA1IndependentC6Rejected(
            label + " does not prove the exact source subject")
    implementation = body["implementation"]
    try:
        implementation_raw = execution.artifact_bytes(
            implementation["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " implementation bytes are absent") from exc
    _reference_matches_raw(
        implementation, implementation_raw, label + " implementation")
    return receipt, raw, implementation_raw


def _source_members(primary_execution):
    if not isinstance(
            primary_execution, PRIMARY.CausalA1PrimaryQualificationExecution):
        raise CausalA1IndependentC6Rejected(
            "independent C6 requires a fresh primary qualification execution")
    source_result = primary_execution.result
    body = source_result["body"]
    if (
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            body["member_count"] != 4 or
            body["source_lane"] != "symmetry_coordinates" or
            body["independent_c6_assurance_established"] is not False):
        raise CausalA1IndependentC6Rejected(
            "source primary qualification changed its A1 C6 boundary")

    selected_artifacts = {}
    source_reference = PRIMARY.result_reference(source_result)
    source_raw = primary_execution.artifact_bytes(
        source_reference["artifact_id"])
    _put_artifact(selected_artifacts, source_reference, source_raw)
    members = []
    seen = set()
    for expected_level, row in zip(_LEVELS, body["members"]):
        if (
                row["level"] != expected_level or
                row["rank"] != expected_level + 1):
            raise CausalA1IndependentC6Rejected(
                "source primary member order, level, or rank changed")
        qualification, qualification_raw = _document_from_execution(
            primary_execution, row["qualification"],
            PRIMARY.QUALIFICATION_SCHEMA,
            "primary member qualification")
        try:
            PRIMARY.validate_qualification(qualification)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalA1IndependentC6Rejected(
                "source primary member qualification is invalid") from exc
        _put_artifact(
            selected_artifacts, row["qualification"], qualification_raw)
        qbody = qualification["body"]
        stable = (
            "level", "rank", "based_ring_identity",
            "physical_presentation", "logical_transport",
            "primary_fusion_validity_receipt",
            "primary_braided_validity_receipt")
        if any(qbody[field] != row[field] for field in stable):
            raise CausalA1IndependentC6Rejected(
                "primary result row differs from its member qualification")

        transport, transport_raw = _document_from_execution(
            primary_execution, row["logical_transport"],
            PRIMARY.TRANSPORT_SCHEMA, "primary logical transport")
        try:
            PRIMARY.validate_transport(transport)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalA1IndependentC6Rejected(
                "primary logical transport is invalid") from exc
        _put_artifact(
            selected_artifacts, row["logical_transport"], transport_raw)
        tbody = transport["body"]
        if any(qbody[field] != tbody[field] for field in (
                "level", "rank", "based_ring_identity",
                "physical_presentation", "fusion_projection",
                "logical_n", "logical_f", "logical_r",
                "coordinate_counts")):
            raise CausalA1IndependentC6Rejected(
                "primary qualification changed its logical transport")

        based_ring, based_ring_raw = _document_from_execution(
            primary_execution, qbody["based_ring_identity"],
            "canonical-identity@v1", "primary based-ring identity")
        try:
            CI.validate_identity(based_ring)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalA1IndependentC6Rejected(
                "primary based-ring identity is invalid") from exc
        _put_artifact(
            selected_artifacts, qbody["based_ring_identity"],
            based_ring_raw)

        full_spec, full_raw = _document_from_execution(
            primary_execution, qbody["physical_presentation"],
            _NFR_SCHEMA, "primary physical NFR presentation")
        fusion_spec, fusion_raw = _document_from_execution(
            primary_execution, qbody["fusion_projection"],
            _NF_SCHEMA, "primary physical NF presentation")
        try:
            DBS.validate_spec_v3(full_spec)
            DBS.validate_spec_v3(fusion_spec)
        except Exception as exc:
            raise CausalA1IndependentC6Rejected(
                "primary physical presentation is not exact spec@v3") from exc
        projection = _copy_exact(full_spec)
        projection["R"] = {}
        if projection != fusion_spec:
            raise CausalA1IndependentC6Rejected(
                "physical R child changed its exact NF parent")
        _put_artifact(
            selected_artifacts, qbody["physical_presentation"], full_raw)
        _put_artifact(
            selected_artifacts, qbody["fusion_projection"], fusion_raw)

        logical = {}
        for name, schema in (
                ("N", _N_LOGICAL_SCHEMA),
                ("F", _F_LOGICAL_SCHEMA),
                ("R", _R_LOGICAL_SCHEMA)):
            reference = qbody["logical_" + name.lower()]
            document, raw = _document_from_execution(
                primary_execution, reference, schema,
                "primary logical " + name)
            _logical_identity(document, schema, "primary logical " + name)
            logical[name] = document
            _put_artifact(selected_artifacts, reference, raw)
        _same_identity(
            logical["F"]["payload"]["n_logical_presentation"],
            logical["N"], "logical F-to-N parent")
        _same_identity(
            logical["R"]["payload"]["f_logical_presentation"],
            logical["F"], "logical R-to-F parent")

        f_transport = _logical_f_transport(logical["F"])
        r_transport = _logical_r_transport(logical["R"], logical["F"])
        if f_transport != _physical_matrix_transport(
                fusion_spec, include_r=False):
            raise CausalA1IndependentC6Rejected(
                "physical and logical F transports differ")
        if r_transport != _physical_matrix_transport(
                full_spec, include_r=True):
            raise CausalA1IndependentC6Rejected(
                "physical and logical R transports differ")
        r_projection = _copy_exact(r_transport)
        r_projection["ring"] = f_transport["ring"]
        r_projection["cat"] = f_transport["cat"]
        r_projection["R"] = {}
        if r_projection != f_transport:
            raise CausalA1IndependentC6Rejected(
                "independent R transport changed its exact F parent")
        f_transport_ref, f_transport_raw = _transport_reference(
            "F", f_transport)
        r_transport_ref, r_transport_raw = _transport_reference(
            "R", r_transport)
        _put_artifact(
            selected_artifacts, f_transport_ref, f_transport_raw)
        _put_artifact(
            selected_artifacts, r_transport_ref, r_transport_raw)

        try:
            n_replay = N_REPLAY.replay(logical["N"]["payload"])
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalA1IndependentC6Rejected(
                "independent dense N replay rejected a primary-bound input") \
                from exc
        if (
                not isinstance(n_replay, dict) or
                set(n_replay) != {
                    "schema", "checker", "outcome", "predicate", "witness"} or
                n_replay["schema"] != N_REPLAY.SCHEMA or
                n_replay["checker"] != N_REPLAY.CHECKER or
                n_replay["outcome"] not in {"PROVED", "DISPROVED"}):
            raise CausalA1IndependentC6Rejected(
                "independent dense N replay emitted a malformed result")
        n_replay_ref, n_replay_raw = _n_replay_reference(
            expected_level, n_replay)
        _put_artifact(selected_artifacts, n_replay_ref, n_replay_raw)

        f_receipt, f_receipt_raw, f_implementation_raw = _primary_receipt(
            primary_execution, qbody["primary_fusion_validity_receipt"],
            qbody["fusion_projection"], _PROPOSITION_PROFILE["F"],
            "primary F receipt")
        r_receipt, r_receipt_raw, r_implementation_raw = _primary_receipt(
            primary_execution, qbody["primary_braided_validity_receipt"],
            qbody["physical_presentation"], _PROPOSITION_PROFILE["R"],
            "primary R receipt")
        try:
            PRIMARY._validate_positive_receipt(
                f_receipt, qbody["fusion_projection"], braided=False)
            PRIMARY._validate_positive_receipt(
                r_receipt, qbody["physical_presentation"], braided=True,
                parent_id=f_receipt["receipt_id"])
        except Exception as exc:
            raise CausalA1IndependentC6Rejected(
                "primary receipts changed their exact positive F/R scope") \
                from exc
        for reference, raw in (
                (qbody["primary_fusion_validity_receipt"], f_receipt_raw),
                (qbody["primary_braided_validity_receipt"], r_receipt_raw),
                (f_receipt["body"]["implementation"], f_implementation_raw),
                (r_receipt["body"]["implementation"], r_implementation_raw)):
            _put_artifact(selected_artifacts, reference, raw)

        subject_ids = (
            qbody["fusion_projection"]["artifact_id"],
            qbody["physical_presentation"]["artifact_id"],
            qbody["based_ring_identity"]["artifact_id"])
        if any(subject_id in seen for subject_id in subject_ids):
            raise CausalA1IndependentC6Rejected(
                "A1 independent C6 repeated a mathematical subject")
        seen.update(subject_ids)
        members.append({
            "level": expected_level,
            "rank": expected_level + 1,
            "source_qualification": row["qualification"],
            "based_ring_identity": qbody["based_ring_identity"],
            "physical_presentation": qbody["physical_presentation"],
            "fusion_projection": qbody["fusion_projection"],
            "logical_n": qbody["logical_n"],
            "logical_f": qbody["logical_f"],
            "logical_r": qbody["logical_r"],
            "primary_f_receipt_reference":
                qbody["primary_fusion_validity_receipt"],
            "primary_r_receipt_reference":
                qbody["primary_braided_validity_receipt"],
            "primary_f_receipt": f_receipt,
            "primary_r_receipt": r_receipt,
            "n_replay": n_replay,
            "n_replay_reference": n_replay_ref,
            "f_transport": f_transport,
            "f_transport_reference": f_transport_ref,
            "r_transport": r_transport,
            "r_transport_reference": r_transport_ref,
            "coordinate_counts": _copy_exact(qbody["coordinate_counts"]),
        })
    return source_result, source_reference, members, selected_artifacts


def _kernel_input(members, batch_id):
    admitted = [
        member for member in members
        if member["n_replay"]["outcome"] == "PROVED"]
    if not admitted:
        return None
    fusion = [{
        "presentation_id": member["fusion_projection"]["artifact_id"],
        "transport": _copy_exact(member["f_transport"]),
    } for member in admitted]
    braided = [{
        "presentation_id": member["physical_presentation"]["artifact_id"],
        "parent_fusion_presentation_id":
            member["fusion_projection"]["artifact_id"],
        "transport": _copy_exact(member["r_transport"]),
    } for member in admitted]
    fusion.sort(key=lambda row: row["presentation_id"])
    braided.sort(key=lambda row: row["presentation_id"])
    document = {
        "schema": RUNNER.KERNEL_INPUT_SCHEMA,
        "package_id": batch_id,
        "fusion_presentations": fusion,
        "braided_presentations": braided,
    }
    RUNNER.validate_kernel_input(document)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        KERNEL_INPUT_PREFIX + _sha256(raw),
        RUNNER.KERNEL_INPUT_SCHEMA, raw)
    return {"document": document, "raw": raw, "reference": reference}


def _input_manifest(source_reference, members, kernel_input_reference):
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": INPUT_AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "source_primary_qualification": _copy_exact(source_reference),
        "levels": list(_LEVELS),
        "ranks": list(_RANKS),
        "member_count": 4,
        "members": [{
            "level": member["level"],
            "rank": member["rank"],
            "source_qualification": member["source_qualification"],
            "based_ring_identity": member["based_ring_identity"],
            "physical_presentation": member["physical_presentation"],
            "fusion_projection": member["fusion_projection"],
            "logical_n": member["logical_n"],
            "logical_f": member["logical_f"],
            "logical_r": member["logical_r"],
            "primary_fusion_validity_receipt":
                member["primary_f_receipt_reference"],
            "primary_braided_validity_receipt":
                member["primary_r_receipt_reference"],
            "independent_n_replay": member["n_replay_reference"],
            "fusion_transport": member["f_transport_reference"],
            "braided_transport": member["r_transport_reference"],
            "coordinate_counts": member["coordinate_counts"],
        } for member in members],
        "kernel_input": _copy_exact(kernel_input_reference),
        "primary_verdict_consumed_by_math_kernel": False,
        "old_release_evidence_consumed": False,
        "shared_fusion_context_assumed": False,
        "cross_member_quotient_or_equivalence_consumed": False,
    }
    document = {
        "schema": INPUT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "input_id": _content_id(INPUT_PREFIX, INPUT_TAG, body),
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        document["input_id"], INPUT_SCHEMA, raw)
    return document, raw, reference


def _predicate_plan(level):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-primary-bound-a1-subject-and-transport@v1",
    }, {
        "predicate_id": "independent_based_ring",
        "cost_class": "C1_based_ring",
        "depends_on": ["contract"],
        "proposition": "independent-dense-based-ring-validity@v1",
    }, {
        "predicate_id": "independent_fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["independent_based_ring"],
        "proposition": "independent-complete-matrix-fusion-validity@v1",
    }]
    if level == "R":
        plan.append({
            "predicate_id": "independent_braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["independent_fusion_coherence"],
            "proposition": (
                "independent-complete-matrix-braided-child-validity@v1"),
        })
    return plan


def _trace(level, member, f_stage, r_stage, input_reference,
           kernel_reference, f_receipt_reference=None):
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [input_reference],
    }, {
        "predicate_id": "independent_based_ring",
        "outcome": member["n_replay"]["outcome"],
        "evidence_artifacts": [member["n_replay_reference"]],
    }]
    if member["n_replay"]["outcome"] != "PROVED":
        return trace
    f_evidence = [kernel_reference]
    if level == "R":
        f_evidence.append(f_receipt_reference)
        f_evidence.sort(key=lambda reference: reference["artifact_id"])
    trace.append({
        "predicate_id": "independent_fusion_coherence",
        "outcome": f_stage["outcome"],
        "evidence_artifacts": f_evidence,
    })
    if level == "R" and f_stage["outcome"] == "PROVED":
        trace.append({
            "predicate_id": "independent_braided_coherence",
            "outcome": r_stage["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    return trace


def _terminal_outcome(member, f_stage, r_stage=None):
    if member["n_replay"]["outcome"] != "PROVED":
        return member["n_replay"]["outcome"]
    if f_stage["outcome"] != "PROVED" or r_stage is None:
        return f_stage["outcome"]
    return r_stage["outcome"]


def _execution_counts(member, f_stage, r_row):
    n_admitted = member["n_replay"]["outcome"] == "PROVED"
    f_executed = 1 if n_admitted and f_stage is not None else 0
    r_presented = 1 if n_admitted and r_row is not None else 0
    r_attempted = 1 if (
        r_row is not None and r_row["fusion_parent"]["outcome"] == "PROVED") \
        else 0
    r_executed = 1 if (
        r_row is not None and r_row["braided_kernel_executed"] is True) \
        else 0
    return {
        "independent_n_replay_execution_count": 1,
        "fusion_kernel_execution_count": f_executed,
        "braided_presentation_count": r_presented,
        "braided_attempt_count": r_attempted,
        "braided_kernel_execution_count": r_executed,
    }


def _member_document(body):
    document = {
        "schema": MEMBER_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "qualification_id": _content_id(
            MEMBER_PREFIX, MEMBER_TAG, body),
        "body": body,
    }
    return validate_member(document)


def validate_member(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            "independent C6 member is not exact JSON") from exc
    required = {
        "activation", "authority", "source_lane", "level", "rank",
        "source_qualification", "based_ring_identity",
        "physical_presentation", "fusion_projection",
        "logical_n", "logical_f", "logical_r",
        "primary_fusion_validity_receipt",
        "primary_braided_validity_receipt",
        "independent_n_replay", "fusion_transport", "braided_transport",
        "independent_fusion_validity_receipt",
        "independent_braided_validity_receipt",
        "independent_implementation", "independent_runtime",
        "kernel_input", "kernel_result", "coordinate_counts",
        "matrix_transport_counts", "execution_counts",
        "n_based_ring_proved", "fusion_validity_proved",
        "braided_validity_proved",
        "member_independent_local_validity_established",
        *_METHOD_TRUE_FIELDS, *_AUTHORITY_FALSE_FIELDS,
    }
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "qualification_id", "body"} or
            exact["schema"] != MEMBER_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != required):
        raise CausalA1IndependentC6Rejected(
            "independent C6 member envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != MEMBER_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["level"] not in _LEVELS or
            body["rank"] != body["level"] + 1 or
            any(body[field] is not True for field in _METHOD_TRUE_FIELDS) or
            any(body[field] is not False
                for field in _AUTHORITY_FALSE_FIELDS)):
        raise CausalA1IndependentC6Rejected(
            "independent C6 member crossed its authority boundary")
    for field, schema in (
            ("source_qualification", PRIMARY.QUALIFICATION_SCHEMA),
            ("physical_presentation", _NFR_SCHEMA),
            ("fusion_projection", _NF_SCHEMA),
            ("logical_n", _N_LOGICAL_SCHEMA),
            ("logical_f", _F_LOGICAL_SCHEMA),
            ("logical_r", _R_LOGICAL_SCHEMA),
            ("primary_fusion_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("primary_braided_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_n_replay", N_REPLAY.SCHEMA),
            ("fusion_transport", F_TRANSPORT_SCHEMA),
            ("braided_transport", R_TRANSPORT_SCHEMA),
            ("independent_fusion_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_braided_validity_receipt", CONTRACT.RECEIPT_SCHEMA),
            ("independent_implementation", RUNNER.IMPLEMENTATION_SCHEMA),
            ("independent_runtime", RUNNER.RUNTIME.SCHEMA),
            ("kernel_input", RUNNER.KERNEL_INPUT_SCHEMA),
            ("kernel_result", RUNNER.KERNEL_OUTPUT_SCHEMA)):
        _validate_reference(body[field], schema, "member " + field)
    domain_counts = body["matrix_transport_counts"]
    if (
            not isinstance(domain_counts, dict) or
            set(domain_counts) != _DOMAIN_COUNT_FIELDS or
            any(not isinstance(value, int) or isinstance(value, bool) or
                value < 0 for value in domain_counts.values()) or
            domain_counts["rank"] != body["rank"] or
            domain_counts["n_dense_coordinates"] != body["rank"] ** 3 or
            domain_counts["f_nonunit_transport_coordinates"] !=
                domain_counts["f_required_nonunit_matrix_entries"] or
            domain_counts["r_nonunit_transport_coordinates"] !=
                domain_counts["r_required_nonunit_matrix_entries"]):
        raise CausalA1IndependentC6Rejected(
            "independent C6 member mathematical-domain counts changed")
    counts = body["execution_counts"]
    if (
            not isinstance(counts, dict) or set(counts) != {
                "independent_n_replay_execution_count",
                "fusion_kernel_execution_count", "braided_presentation_count",
                "braided_attempt_count", "braided_kernel_execution_count"} or
            any(not isinstance(value, int) or isinstance(value, bool) or
                value not in {0, 1} for value in counts.values()) or
            counts["independent_n_replay_execution_count"] != 1):
        raise CausalA1IndependentC6Rejected(
            "independent C6 member execution counts changed")
    established = (
        body["n_based_ring_proved"] is True and
        body["fusion_validity_proved"] is True and
        body["braided_validity_proved"] is True)
    if body["member_independent_local_validity_established"] is not established:
        raise CausalA1IndependentC6Rejected(
            "independent C6 member local-validity accounting changed")
    if exact["qualification_id"] != _content_id(
            MEMBER_PREFIX, MEMBER_TAG, body):
        raise CausalA1IndependentC6Rejected(
            "independent C6 member address changed")
    return exact


def validate_result(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            "independent C6 result is not exact JSON") from exc
    required = {
        "activation", "authority", "source_lane",
        "source_primary_qualification", "input_manifest",
        "implementation", "runtime_contract", "kernel_input",
        "kernel_result", "levels", "ranks", "member_count", "members",
        "independent_n_replay_execution_count", "fusion_execution_count",
        "braided_presentation_count", "braided_attempt_count",
        "braided_kernel_execution_count",
        "all_independent_local_validity_replays_proved",
        *_METHOD_TRUE_FIELDS, *_AUTHORITY_FALSE_FIELDS,
    }
    if (
            not isinstance(exact, dict) or set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "result_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict) or
            set(exact["body"]) != required):
        raise CausalA1IndependentC6Rejected(
            "independent C6 result envelope changed")
    body = exact["body"]
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            body["member_count"] != 4 or
            any(body[field] is not True for field in _METHOD_TRUE_FIELDS) or
            any(body[field] is not False
                for field in _AUTHORITY_FALSE_FIELDS)):
        raise CausalA1IndependentC6Rejected(
            "independent C6 result crossed its authority boundary")
    for field, schema in (
            ("source_primary_qualification", PRIMARY.SCHEMA),
            ("input_manifest", INPUT_SCHEMA),
            ("implementation", RUNNER.IMPLEMENTATION_SCHEMA),
            ("runtime_contract", RUNNER.RUNTIME.SCHEMA),
            ("kernel_input", RUNNER.KERNEL_INPUT_SCHEMA),
            ("kernel_result", RUNNER.KERNEL_OUTPUT_SCHEMA)):
        _validate_reference(body[field], schema, "result " + field)
    rows = body["members"]
    if (
            not isinstance(rows, list) or len(rows) != 4 or
            [row.get("level") for row in rows] != list(_LEVELS) or
            [row.get("rank") for row in rows] != list(_RANKS) or
            any(not isinstance(row, dict) or set(row) != {
                "level", "rank", "based_ring_identity",
                "physical_presentation", "fusion_projection",
                "independent_fusion_validity_receipt",
                "independent_braided_validity_receipt", "qualification",
                "n_outcome", "fusion_outcome", "braided_outcome",
                "execution_counts"} for row in rows)):
        raise CausalA1IndependentC6Rejected(
            "independent C6 result member domain changed")
    for row in rows:
        _validate_reference(
            row["independent_fusion_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "result independent F receipt")
        _validate_reference(
            row["independent_braided_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "result independent R receipt")
        _validate_reference(
            row["qualification"], MEMBER_SCHEMA,
            "result member qualification")
        if any(row[field] not in CONTRACT.RECEIPT_OUTCOMES for field in (
                "n_outcome", "fusion_outcome", "braided_outcome")):
            raise CausalA1IndependentC6Rejected(
                "independent C6 result has an unknown member outcome")
    all_proved = all(
        row["n_outcome"] == "PROVED" and
        row["fusion_outcome"] == "PROVED" and
        row["braided_outcome"] == "PROVED"
        for row in rows)
    totals = {
        key: sum(row["execution_counts"][key] for row in rows)
        for key in (
            "independent_n_replay_execution_count",
            "fusion_kernel_execution_count", "braided_presentation_count",
            "braided_attempt_count", "braided_kernel_execution_count")
    }
    if (
            body["independent_n_replay_execution_count"] != totals[
                "independent_n_replay_execution_count"] or
            body["fusion_execution_count"] != totals[
                "fusion_kernel_execution_count"] or
            body["braided_presentation_count"] != totals[
                "braided_presentation_count"] or
            body["braided_attempt_count"] != totals[
                "braided_attempt_count"] or
            body["braided_kernel_execution_count"] != totals[
                "braided_kernel_execution_count"] or
            body["all_independent_local_validity_replays_proved"] is not
                all_proved):
        raise CausalA1IndependentC6Rejected(
            "independent C6 local-validity or execution accounting changed")
    if exact["result_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalA1IndependentC6Rejected(
            "independent C6 result address changed")
    return exact


def result_reference(document):
    exact = validate_result(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact["result_id"], SCHEMA, raw)


def _document_from_store(artifacts, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise CausalA1IndependentC6Rejected(label + " is absent") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            label + " is not canonical exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalA1IndependentC6Rejected(
            label + " is not canonical exact JSON")
    return document


def _validate_input_manifest(document, result_body):
    required_body = {
        "activation", "authority", "source_lane",
        "source_primary_qualification", "levels", "ranks", "member_count",
        "members", "kernel_input",
        "primary_verdict_consumed_by_math_kernel",
        "old_release_evidence_consumed", "shared_fusion_context_assumed",
        "cross_member_quotient_or_equivalence_consumed",
    }
    if (
            not isinstance(document, dict) or set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "input_id",
                "body"} or
            document.get("schema") != INPUT_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CausalA1IndependentC6Rejected(
            "independent C6 input manifest envelope changed")
    body = document["body"]
    member_fields = {
        "level", "rank", "source_qualification", "based_ring_identity",
        "physical_presentation", "fusion_projection", "logical_n",
        "logical_f", "logical_r", "primary_fusion_validity_receipt",
        "primary_braided_validity_receipt", "independent_n_replay",
        "fusion_transport", "braided_transport", "coordinate_counts",
    }
    if (
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != INPUT_AUTHORITY or
            body["source_lane"] != "symmetry_coordinates" or
            body["source_primary_qualification"] != result_body[
                "source_primary_qualification"] or
            body["levels"] != list(_LEVELS) or
            body["ranks"] != list(_RANKS) or
            body["member_count"] != 4 or
            body["kernel_input"] != result_body["kernel_input"] or
            body["primary_verdict_consumed_by_math_kernel"] is not False or
            body["old_release_evidence_consumed"] is not False or
            body["shared_fusion_context_assumed"] is not False or
            body["cross_member_quotient_or_equivalence_consumed"] is not
                False or
            not isinstance(body["members"], list) or
            [row.get("level") for row in body["members"]] != list(_LEVELS) or
            [row.get("rank") for row in body["members"]] != list(_RANKS) or
            any(not isinstance(row, dict) or set(row) != member_fields
                for row in body["members"])):
        raise CausalA1IndependentC6Rejected(
            "independent C6 input manifest changed its scientific domain")
    if document["input_id"] != _content_id(INPUT_PREFIX, INPUT_TAG, body):
        raise CausalA1IndependentC6Rejected(
            "independent C6 input manifest address changed")
    return document


def _validate_independent_implementation(document, artifacts):
    """Validate the selected independent implementation, not only its files."""
    fixed = {
        "authority": RUNNER.IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "symmetry-a1-four-distinct-subject-independent-c6@v1"),
        "independent_math_kernel_components": sorted(
            RUNNER._INDEPENDENT_MATH_KERNEL_FILES),
        "subject_binding_contract_components": sorted(
            RUNNER._SUBJECT_BINDING_CONTRACT_FILES),
        "runtime_contract_components": sorted(
            RUNNER._RUNTIME_CONTRACT_FILES),
        "independent_math_claim_limited_to_named_components": True,
        "julia_matrix_kernel_executed_from_bound_snapshot": True,
        "python_n_replay_source_bound_but_process_imported": True,
        "subject_binding_transitive_python_closure_claimed": False,
        "subject_binding_fresh_python_snapshot_executed": False,
        "independent_dense_n_replay": True,
        "complete_matrix_f_replay": True,
        "complete_matrix_r_replay_after_same_member_proved_f": True,
        "one_fresh_julia_batch_process": True,
        "one_f_execution_per_admitted_member": True,
        "shared_based_ring_context": False,
        "shared_fusion_context": False,
        "cross_member_state_reuse": False,
        "primary_verify_jl_imported_by_math_kernel": False,
        "a1_construction_formula_imported_by_math_kernel": False,
        "shared_exact_number_substrate_only": True,
        "independent_cas_assurance": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "current_view_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            document.get("schema") != RUNNER.IMPLEMENTATION_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") !=
                CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict)):
        raise CausalA1IndependentC6Rejected(
            "independent C6 implementation envelope changed")
    body = document["body"]
    rows = body.get("components")
    if (
            set(body) != {"components", *fixed} or
            any(body[field] != value for field, value in fixed.items()) or
            not isinstance(rows, list) or
            [row.get("logical_name") for row in rows
             if isinstance(row, dict)] != sorted(RUNNER._COMPONENT_FILES) or
            any(not isinstance(row, dict) or set(row) != {
                "logical_name", "artifact"} for row in rows) or
            document["implementation_id"] != _content_id(
                RUNNER.IMPLEMENTATION_PREFIX,
                RUNNER.IMPLEMENTATION_TAG, body)):
        raise CausalA1IndependentC6Rejected(
            "independent C6 implementation changed its selected scope")
    closure = []
    for row in rows:
        reference = row["artifact"]
        try:
            raw = artifacts[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise CausalA1IndependentC6Rejected(
                "independent C6 component closure is incomplete") from exc
        _reference_matches_raw(reference, raw, "implementation component")
        if reference != RUNNER._component_reference(
                row["logical_name"], raw):
            raise CausalA1IndependentC6Rejected(
                "independent C6 component identity or profile changed")
        closure.append(reference)
    return sorted(closure, key=lambda reference: reference["artifact_id"])


def _validate_independent_receipt_binding(
        receipt, *, level, qualification_body, primary_receipt,
        expected_outcome, expected_trace, implementation_reference,
        runtime_reference, component_closure):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            "independent %s receipt is invalid" % level) from exc
    body = receipt["body"]
    subject = (
        qualification_body["fusion_projection"] if level == "F" else
        qualification_body["physical_presentation"])
    if (
            body["verifier_role"] != "independent_exact_replay" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"] != subject or
            body["proposition_profile"] != _PROPOSITION_PROFILE[level] or
            body["verification_route_profile"] != _ROUTE_PROFILE[level] or
            body["runtime_contract"] != runtime_reference or
            body["implementation"] != implementation_reference or
            body["component_closure"] != component_closure or
            body["parent_receipt_ids"] != [primary_receipt["receipt_id"]] or
            body["parent_implementation_ids"] != [
                primary_receipt["body"]["implementation"]["artifact_id"]] or
            body["predicate_plan"] != _predicate_plan(level) or
            body["execution_trace"] != expected_trace or
            body["outcome"] != expected_outcome or
            body["fresh_process"] is not True or
            body["independent_from_parent"] is not True):
        raise CausalA1IndependentC6Rejected(
            "independent %s receipt changed its typed subject/kernel binding" %
            level)
    return receipt


def _validate_execution_closure(result, artifacts):
    exact = validate_result(result)
    body = exact["body"]
    source = _document_from_store(
        artifacts, body["source_primary_qualification"], PRIMARY.SCHEMA,
        "source primary qualification")
    try:
        PRIMARY.validate_result(source)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalA1IndependentC6Rejected(
            "source primary qualification is invalid") from exc
    if source["body"]["levels"] != list(_LEVELS):
        raise CausalA1IndependentC6Rejected(
            "source primary qualification changed levels")
    source_by_level = {
        row["level"]: row for row in source["body"]["members"]}

    input_manifest = _validate_input_manifest(_document_from_store(
        artifacts, body["input_manifest"], INPUT_SCHEMA,
        "independent C6 input manifest"), body)
    input_by_level = {
        row["level"]: row for row in input_manifest["body"]["members"]}
    kernel_input = _document_from_store(
        artifacts, body["kernel_input"], RUNNER.KERNEL_INPUT_SCHEMA,
        "independent C6 kernel input")
    kernel = _document_from_store(
        artifacts, body["kernel_result"], RUNNER.KERNEL_OUTPUT_SCHEMA,
        "independent C6 kernel result")
    RUNNER.validate_kernel_output(kernel, kernel_input)
    f_input = {
        row["presentation_id"]: row
        for row in kernel_input["fusion_presentations"]}
    r_input = {
        row["presentation_id"]: row
        for row in kernel_input["braided_presentations"]}
    f_kernel = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_kernel = {
        row["presentation_id"]: row
        for row in kernel["braided_results"]}

    implementation = _document_from_store(
        artifacts, body["implementation"], RUNNER.IMPLEMENTATION_SCHEMA,
        "independent C6 implementation")
    if implementation["implementation_id"] != exact["body"][
            "implementation"]["artifact_id"]:
        raise CausalA1IndependentC6Rejected(
            "independent C6 implementation address changed")
    component_closure = _validate_independent_implementation(
        implementation, artifacts)

    runtime = _document_from_store(
        artifacts, body["runtime_contract"], RUNNER.RUNTIME.SCHEMA,
        "independent C6 runtime")
    try:
        RUNNER.RUNTIME.validate_recorded(runtime, repo=RUNNER._REPO)
    except Exception as exc:
        raise CausalA1IndependentC6Rejected(
            "independent C6 recorded runtime is invalid") from exc
    expected_f_ids = set()
    expected_r_ids = set()
    for row in body["members"]:
        level = row["level"]
        qualification_ref = row["qualification"]
        qualification = validate_member(_document_from_store(
            artifacts, qualification_ref, MEMBER_SCHEMA,
            "independent C6 member qualification"))
        qbody = qualification["body"]
        source_row = source_by_level.get(level)
        input_row = input_by_level.get(level)
        if source_row is None or input_row is None:
            raise CausalA1IndependentC6Rejected(
                "independent C6 member is absent from its exact source/input")
        source_qualification = _document_from_store(
            artifacts, qbody["source_qualification"],
            PRIMARY.QUALIFICATION_SCHEMA, "source member qualification")
        PRIMARY.validate_qualification(source_qualification)
        source_body = source_qualification["body"]
        if (
                qbody["level"] != level or
                qbody["rank"] != row["rank"] or
                source_body["level"] != level or
                source_body["rank"] != row["rank"] or
                input_row["level"] != level or
                input_row["rank"] != row["rank"] or
                source_row["qualification"] != qbody[
                    "source_qualification"] or
                any(source_row[field] != source_body[field] for field in (
                    "level", "rank", "based_ring_identity",
                    "physical_presentation", "logical_transport",
                    "primary_fusion_validity_receipt",
                    "primary_braided_validity_receipt")) or
                row["based_ring_identity"] != qbody[
                    "based_ring_identity"] or
                row["physical_presentation"] != qbody[
                    "physical_presentation"] or
                row["fusion_projection"] != qbody["fusion_projection"] or
                row["independent_fusion_validity_receipt"] != qbody[
                    "independent_fusion_validity_receipt"] or
                row["independent_braided_validity_receipt"] != qbody[
                    "independent_braided_validity_receipt"] or
                row["execution_counts"] != qbody["execution_counts"] or
                qbody["kernel_input"] != body["kernel_input"] or
                qbody["kernel_result"] != body["kernel_result"] or
                qbody["independent_implementation"] != body[
                    "implementation"] or
                qbody["independent_runtime"] != body["runtime_contract"]):
            raise CausalA1IndependentC6Rejected(
                "independent C6 member changed an outer exact binding")
        for field in (
                "based_ring_identity", "physical_presentation",
                "fusion_projection", "logical_n", "logical_f", "logical_r",
                "primary_fusion_validity_receipt",
                "primary_braided_validity_receipt", "coordinate_counts"):
            if input_row[field] != qbody[field]:
                raise CausalA1IndependentC6Rejected(
                    "independent C6 member differs from its input manifest")
        if any(source_body[field] != qbody[field] for field in (
                "based_ring_identity", "physical_presentation",
                "fusion_projection", "logical_n", "logical_f", "logical_r",
                "primary_fusion_validity_receipt",
                "primary_braided_validity_receipt", "coordinate_counts")):
            raise CausalA1IndependentC6Rejected(
                "independent C6 member differs from primary qualification")

        source_transport = PRIMARY.validate_transport(_document_from_store(
            artifacts, source_body["logical_transport"],
            PRIMARY.TRANSPORT_SCHEMA, "source primary logical transport"))
        source_transport_body = source_transport["body"]
        if any(source_transport_body[field] != qbody[field] for field in (
                "level", "rank", "based_ring_identity",
                "physical_presentation", "fusion_projection", "logical_n",
                "logical_f", "logical_r", "coordinate_counts")):
            raise CausalA1IndependentC6Rejected(
                "source primary transport differs from the C6 subject")

        # Reconstruct the complete cheap transport chain from the exact
        # primary subject.  Artifact-reference equality alone is not enough:
        # a coordinated remint must not be able to attach a valid independent
        # kernel input to a different physical/logical primary presentation.
        physical = _document_from_store(
            artifacts, qbody["physical_presentation"], _NFR_SCHEMA,
            "independent C6 physical presentation")
        based_ring = _document_from_store(
            artifacts, qbody["based_ring_identity"],
            "canonical-identity@v1", "independent C6 based ring")
        fusion_projection = _document_from_store(
            artifacts, qbody["fusion_projection"], _NF_SCHEMA,
            "independent C6 fusion projection")
        try:
            K2.validate_based_ring_identity(based_ring)
            expected_based_ring = K2.mint_based_ring_identity(
                physical["labels"], physical["unit"], physical["N"])
            expected_projection = PRIMARY._exact_nf_projection(physical)
            expected_logical = PRIMARY._logical_coordinates(physical)
            expected_coordinate_counts = PRIMARY._coordinate_counts(
                physical, expected_logical)
        except Exception as exc:
            raise CausalA1IndependentC6Rejected(
                "independent C6 source presentation cannot be transported") \
                from exc
        _same_identity(
            based_ring, expected_based_ring,
            "independent C6 physical-to-based-ring identity")
        if CI.canonical_bytes(fusion_projection) != CI.canonical_bytes(
                expected_projection):
            raise CausalA1IndependentC6Rejected(
                "independent C6 F subject is not the physical N/F projection")
        logical_documents = {}
        for field, schema in (
                ("logical_n", _N_LOGICAL_SCHEMA),
                ("logical_f", _F_LOGICAL_SCHEMA),
                ("logical_r", _R_LOGICAL_SCHEMA)):
            actual = _document_from_store(
                artifacts, qbody[field], schema,
                "independent C6 " + field)
            _same_identity(
                actual, expected_logical[field],
                "independent C6 physical-to-" + field)
            logical_documents[field] = actual
        if qbody["coordinate_counts"] != expected_coordinate_counts:
            raise CausalA1IndependentC6Rejected(
                "independent C6 coordinate counts differ from the subject")

        n_replay = _document_from_store(
            artifacts, qbody["independent_n_replay"], N_REPLAY.SCHEMA,
            "independent N replay")
        expected_n_replay = N_REPLAY.replay(
            logical_documents["logical_n"]["payload"])
        expected_n_replay_reference, _ = _n_replay_reference(
            level, expected_n_replay)
        if (
                input_row["independent_n_replay"] != qbody[
                    "independent_n_replay"] or
                qbody["independent_n_replay"] !=
                    expected_n_replay_reference or
                n_replay.get("checker") != N_REPLAY.CHECKER or
                n_replay.get("outcome") != row["n_outcome"] or
                n_replay != expected_n_replay):
            raise CausalA1IndependentC6Rejected(
                "independent N replay changed its member binding")
        f_transport = _document_from_store(
            artifacts, qbody["fusion_transport"], F_TRANSPORT_SCHEMA,
            "independent F transport")
        r_transport = _document_from_store(
            artifacts, qbody["braided_transport"], R_TRANSPORT_SCHEMA,
            "independent R transport")
        expected_f_transport = _logical_f_transport(
            logical_documents["logical_f"])
        expected_r_transport = _logical_r_transport(
            logical_documents["logical_r"],
            logical_documents["logical_f"])
        physical_f_transport = _physical_matrix_transport(
            expected_projection, include_r=False)
        physical_r_transport = _physical_matrix_transport(
            physical, include_r=True)
        if (
                input_row["fusion_transport"] != qbody["fusion_transport"] or
                input_row["braided_transport"] !=
                    qbody["braided_transport"] or
                f_transport != expected_f_transport or
                r_transport != expected_r_transport or
                f_transport != physical_f_transport or
                r_transport != physical_r_transport or
                _mathematical_domain_counts(f_transport, r_transport) !=
                    qbody["matrix_transport_counts"]):
            raise CausalA1IndependentC6Rejected(
                "independent C6 transport/domain accounting changed")

        f_id = qbody["fusion_projection"]["artifact_id"]
        r_id = qbody["physical_presentation"]["artifact_id"]
        admitted = n_replay["outcome"] == "PROVED"
        if admitted:
            expected_f_ids.add(f_id)
            expected_r_ids.add(r_id)
            if (
                    f_id not in f_input or r_id not in r_input or
                    f_input[f_id]["transport"] != f_transport or
                    r_input[r_id]["transport"] != r_transport or
                    r_input[r_id]["parent_fusion_presentation_id"] != f_id):
                raise CausalA1IndependentC6Rejected(
                    "N-admitted member changed its typed kernel input")
            f_stage = f_kernel[f_id]
            r_kernel_row = r_kernel[r_id]
            r_stage = r_kernel_row["braided"]
        else:
            if f_id in f_input or r_id in r_input:
                raise CausalA1IndependentC6Rejected(
                    "N-disproved member entered the expensive Julia kernel")
            f_stage = None
            r_kernel_row = None
            r_stage = None
        expected_counts = _execution_counts(
            {"n_replay": n_replay}, f_stage, r_kernel_row)
        expected_proved = {
            "n_based_ring_proved": n_replay["outcome"] == "PROVED",
            "fusion_validity_proved": (
                f_stage is not None and f_stage["outcome"] == "PROVED"),
            "braided_validity_proved": (
                r_stage is not None and r_stage["outcome"] == "PROVED"),
        }
        if (
                expected_counts != row["execution_counts"] or
                any(qbody[field] is not value
                    for field, value in expected_proved.items()) or
                qbody["member_independent_local_validity_established"] is
                    not all(expected_proved.values())):
            raise CausalA1IndependentC6Rejected(
                "independent C6 per-member outcomes or execution counts changed")

        primary_f = _document_from_store(
            artifacts, qbody["primary_fusion_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "primary F receipt")
        primary_r = _document_from_store(
            artifacts, qbody["primary_braided_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "primary R receipt")
        CONTRACT.validate_verification_receipt(primary_f)
        CONTRACT.validate_verification_receipt(primary_r)
        try:
            PRIMARY._validate_positive_receipt(
                primary_f, qbody["fusion_projection"], braided=False)
            PRIMARY._validate_positive_receipt(
                primary_r, qbody["physical_presentation"], braided=True,
                parent_id=primary_f["receipt_id"])
        except Exception as exc:
            raise CausalA1IndependentC6Rejected(
                "primary receipt metadata changed the exact positive F/R scope") \
                from exc

        f_receipt = _document_from_store(
            artifacts, qbody["independent_fusion_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "independent F receipt")
        r_receipt = _document_from_store(
            artifacts, qbody["independent_braided_validity_receipt"],
            CONTRACT.RECEIPT_SCHEMA, "independent R receipt")
        member_stub = {
            "n_replay": n_replay,
            "n_replay_reference": qbody["independent_n_replay"],
        }
        f_outcome = _terminal_outcome(member_stub, f_stage)
        r_outcome = _terminal_outcome(member_stub, f_stage, r_stage)
        f_trace = _trace(
            "F", member_stub, f_stage, None, body["input_manifest"],
            body["kernel_result"])
        r_trace = _trace(
            "R", member_stub, f_stage, r_stage, body["input_manifest"],
            body["kernel_result"],
            qbody["independent_fusion_validity_receipt"])
        _validate_independent_receipt_binding(
            f_receipt, level="F", qualification_body=qbody,
            primary_receipt=primary_f, expected_outcome=f_outcome,
            expected_trace=f_trace,
            implementation_reference=body["implementation"],
            runtime_reference=body["runtime_contract"],
            component_closure=component_closure)
        _validate_independent_receipt_binding(
            r_receipt, level="R", qualification_body=qbody,
            primary_receipt=primary_r, expected_outcome=r_outcome,
            expected_trace=r_trace,
            implementation_reference=body["implementation"],
            runtime_reference=body["runtime_contract"],
            component_closure=component_closure)
        if (
                row["fusion_outcome"] != f_outcome or
                row["braided_outcome"] != r_outcome):
            raise CausalA1IndependentC6Rejected(
                "independent C6 result changed a typed kernel outcome")

    if (
            set(f_input) != expected_f_ids or
            set(f_kernel) != expected_f_ids or
            set(r_input) != expected_r_ids or
            set(r_kernel) != expected_r_ids or
            kernel["fusion_execution_count"] !=
                body["fusion_execution_count"] or
            kernel["braided_presentation_count"] !=
                body["braided_presentation_count"] or
            kernel["braided_attempt_count"] !=
                body["braided_attempt_count"] or
            kernel["braided_kernel_execution_count"] !=
                body["braided_kernel_execution_count"]):
        raise CausalA1IndependentC6Rejected(
            "independent C6 kernel batch differs from its exact member domain")

    result_ref = result_reference(exact)
    _document_from_store(
        artifacts, result_ref, SCHEMA, "independent C6 result")
    return exact


class CausalA1IndependentC6Execution:
    """Immutable process-local independent C6 result and exact closure."""

    __slots__ = ("_result_raw", "_artifact_bytes", "_sealed")

    def __init__(self, result, artifacts, *, _factory_token=None):
        if _factory_token is not _EXECUTION_FACTORY_TOKEN:
            raise CausalA1IndependentC6Rejected(
                "independent C6 execution lacks its exact factory")
        exact = _validate_execution_closure(result, artifacts)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_artifact_bytes", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("independent C6 executions are immutable")

    def __reduce__(self):
        raise TypeError("independent C6 executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("independent C6 executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CausalA1IndependentC6Rejected(
                "artifact is outside this independent C6 execution") from exc


def execute_independent_c6(primary_execution, *, environment=None):
    """Run independent per-member C6 for exact A1 levels 1--4."""
    (source_result, source_reference, members,
     artifacts) = _source_members(primary_execution)
    del source_result
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = RUNNER.implementation_snapshot()
    for member in members:
        for primary_receipt in (
                member["primary_f_receipt"], member["primary_r_receipt"]):
            if primary_receipt["body"]["implementation"]["artifact_id"] == (
                    implementation_reference["artifact_id"]):
                raise CausalA1IndependentC6Rejected(
                    "primary implementation was presented as independent C6")

    clean = RUNNER.scrubbed_environment(environment)
    runtime = RUNNER.observe_runtime(clean)
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNNER.RUNTIME.SCHEMA, runtime_raw)

    batch_seed = [{
        "level": member["level"],
        "based_ring_id": member["based_ring_identity"]["artifact_id"],
        "fusion_presentation_id":
            member["fusion_projection"]["artifact_id"],
        "braided_presentation_id":
            member["physical_presentation"]["artifact_id"],
        "n_replay_id": member["n_replay_reference"]["artifact_id"],
        "f_transport_id": member["f_transport_reference"]["artifact_id"],
        "r_transport_id": member["r_transport_reference"]["artifact_id"],
    } for member in members]
    batch_id = "causal-a1-independent-c6-distinct-subject-batch-sha256-" + (
        _sha256([
            "autotqft-causal-a1-independent-c6-distinct-subject-batch@v1",
            batch_seed,
        ]))
    kernel_input = _kernel_input(members, batch_id)
    if kernel_input is None:
        raise CausalA1IndependentC6Rejected(
            "all four primary-bound N subjects failed independent replay")
    kernel, kernel_raw = RUNNER.run_kernel(
        kernel_input["document"], runtime, clean, sources)
    kernel_reference = CONTRACT.artifact_reference(
        KERNEL_RESULT_PREFIX + _sha256(kernel_raw),
        RUNNER.KERNEL_OUTPUT_SCHEMA, kernel_raw)
    input_manifest, input_raw, input_reference = _input_manifest(
        source_reference, members, kernel_input["reference"])
    del input_manifest

    f_kernel = {
        row["presentation_id"]: row["fusion"]
        for row in kernel["fusion_results"]}
    r_kernel = {
        row["presentation_id"]: row
        for row in kernel["braided_results"]}
    f_receipts = {}
    f_references = {}
    f_raws = {}
    for member in members:
        f_id = member["fusion_projection"]["artifact_id"]
        f_stage = f_kernel.get(f_id)
        if member["n_replay"]["outcome"] == "PROVED" and f_stage is None:
            raise CausalA1IndependentC6Rejected(
                "independent C6 kernel omitted an N-admitted F subject")
        outcome = _terminal_outcome(member, f_stage)
        trace = _trace(
            "F", member, f_stage, None, input_reference, kernel_reference)
        primary = member["primary_f_receipt"]
        receipt = CONTRACT.build_independent_object_receipt(
            subject=member["fusion_projection"],
            proposition_profile=_PROPOSITION_PROFILE["F"],
            verification_route_profile=_ROUTE_PROFILE["F"],
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary["body"]["implementation"][
                "artifact_id"],
            predicate_plan=_predicate_plan("F"),
            execution_trace=trace,
            outcome=outcome)
        raw = CI.canonical_bytes(receipt)
        reference = CONTRACT.document_reference(receipt)
        f_receipts[f_id] = receipt
        f_references[f_id] = reference
        f_raws[f_id] = raw

    r_receipts = {}
    r_references = {}
    r_raws = {}
    qualification_rows = []
    for member in members:
        f_id = member["fusion_projection"]["artifact_id"]
        r_id = member["physical_presentation"]["artifact_id"]
        f_stage = f_kernel.get(f_id)
        r_row = r_kernel.get(r_id)
        if member["n_replay"]["outcome"] == "PROVED" and r_row is None:
            raise CausalA1IndependentC6Rejected(
                "independent C6 kernel omitted an N-admitted R subject")
        r_stage = None if r_row is None else r_row["braided"]
        outcome = _terminal_outcome(member, f_stage, r_stage)
        trace = _trace(
            "R", member, f_stage, r_stage, input_reference,
            kernel_reference, f_references[f_id])
        primary = member["primary_r_receipt"]
        receipt = CONTRACT.build_independent_object_receipt(
            subject=member["physical_presentation"],
            proposition_profile=_PROPOSITION_PROFILE["R"],
            verification_route_profile=_ROUTE_PROFILE["R"],
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            primary_receipt_id=primary["receipt_id"],
            primary_implementation_id=primary["body"]["implementation"][
                "artifact_id"],
            predicate_plan=_predicate_plan("R"),
            execution_trace=trace,
            outcome=outcome)
        raw = CI.canonical_bytes(receipt)
        reference = CONTRACT.document_reference(receipt)
        r_receipts[r_id] = receipt
        r_references[r_id] = reference
        r_raws[r_id] = raw

        counts = _execution_counts(member, f_stage, r_row)
        f_outcome = f_receipts[f_id]["body"]["outcome"]
        r_outcome = receipt["body"]["outcome"]
        assured = (
            member["n_replay"]["outcome"] == "PROVED" and
            f_outcome == "PROVED" and r_outcome == "PROVED")
        matrix_counts = _mathematical_domain_counts(
            member["f_transport"], member["r_transport"])
        member_body = {
            "activation": "scientific-milestone-candidate",
            "authority": MEMBER_AUTHORITY,
            "source_lane": "symmetry_coordinates",
            "level": member["level"],
            "rank": member["rank"],
            "source_qualification": member["source_qualification"],
            "based_ring_identity": member["based_ring_identity"],
            "physical_presentation": member["physical_presentation"],
            "fusion_projection": member["fusion_projection"],
            "logical_n": member["logical_n"],
            "logical_f": member["logical_f"],
            "logical_r": member["logical_r"],
            "primary_fusion_validity_receipt":
                member["primary_f_receipt_reference"],
            "primary_braided_validity_receipt":
                member["primary_r_receipt_reference"],
            "independent_n_replay": member["n_replay_reference"],
            "fusion_transport": member["f_transport_reference"],
            "braided_transport": member["r_transport_reference"],
            "independent_fusion_validity_receipt": f_references[f_id],
            "independent_braided_validity_receipt": r_references[r_id],
            "independent_implementation": implementation_reference,
            "independent_runtime": runtime_reference,
            "kernel_input": kernel_input["reference"],
            "kernel_result": kernel_reference,
            "coordinate_counts": member["coordinate_counts"],
            "matrix_transport_counts": matrix_counts,
            "execution_counts": counts,
            "n_based_ring_proved":
                member["n_replay"]["outcome"] == "PROVED",
            "fusion_validity_proved": f_outcome == "PROVED",
            "braided_validity_proved": r_outcome == "PROVED",
            "member_independent_local_validity_established": assured,
            **{field: True for field in _METHOD_TRUE_FIELDS},
            **{field: False for field in _AUTHORITY_FALSE_FIELDS},
        }
        qualification = _member_document(member_body)
        qualification_raw = CI.canonical_bytes(qualification)
        qualification_reference = CONTRACT.artifact_reference(
            qualification["qualification_id"], MEMBER_SCHEMA,
            qualification_raw)
        qualification_rows.append({
            "level": member["level"],
            "rank": member["rank"],
            "based_ring_identity": member["based_ring_identity"],
            "physical_presentation": member["physical_presentation"],
            "fusion_projection": member["fusion_projection"],
            "independent_fusion_validity_receipt": f_references[f_id],
            "independent_braided_validity_receipt": r_references[r_id],
            "qualification": qualification_reference,
            "n_outcome": member["n_replay"]["outcome"],
            "fusion_outcome": f_outcome,
            "braided_outcome": r_outcome,
            "execution_counts": counts,
            "_qualification": qualification,
            "_qualification_raw": qualification_raw,
        })

    all_proved = all(
        row["n_outcome"] == "PROVED" and
        row["fusion_outcome"] == "PROVED" and
        row["braided_outcome"] == "PROVED"
        for row in qualification_rows)
    public_rows = [{
        key: value for key, value in row.items() if not key.startswith("_")}
        for row in qualification_rows]
    totals = {
        key: sum(row["execution_counts"][key] for row in public_rows)
        for key in (
            "independent_n_replay_execution_count",
            "fusion_kernel_execution_count", "braided_presentation_count",
            "braided_attempt_count", "braided_kernel_execution_count")
    }
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": "symmetry_coordinates",
        "source_primary_qualification": source_reference,
        "input_manifest": input_reference,
        "implementation": implementation_reference,
        "runtime_contract": runtime_reference,
        "kernel_input": kernel_input["reference"],
        "kernel_result": kernel_reference,
        "levels": list(_LEVELS),
        "ranks": list(_RANKS),
        "member_count": 4,
        "members": public_rows,
        "independent_n_replay_execution_count": totals[
            "independent_n_replay_execution_count"],
        "fusion_execution_count": totals["fusion_kernel_execution_count"],
        "braided_presentation_count": totals["braided_presentation_count"],
        "braided_attempt_count": totals["braided_attempt_count"],
        "braided_kernel_execution_count": totals[
            "braided_kernel_execution_count"],
        "all_independent_local_validity_replays_proved": all_proved,
        **{field: True for field in _METHOD_TRUE_FIELDS},
        **{field: False for field in _AUTHORITY_FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    validate_result(result)

    _put_artifact(artifacts, implementation_reference, implementation_raw)
    for component in implementation["body"]["components"]:
        _put_artifact(
            artifacts, component["artifact"],
            sources[component["logical_name"]])
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    _put_artifact(
        artifacts, kernel_input["reference"], kernel_input["raw"])
    _put_artifact(artifacts, kernel_reference, kernel_raw)
    _put_artifact(artifacts, input_reference, input_raw)
    for member in members:
        f_id = member["fusion_projection"]["artifact_id"]
        r_id = member["physical_presentation"]["artifact_id"]
        _put_artifact(artifacts, f_references[f_id], f_raws[f_id])
        _put_artifact(artifacts, r_references[r_id], r_raws[r_id])
    for row in qualification_rows:
        _put_artifact(
            artifacts, row["qualification"], row["_qualification_raw"])
    result_raw = CI.canonical_bytes(result)
    result_ref = result_reference(result)
    _put_artifact(artifacts, result_ref, result_raw)
    return CausalA1IndependentC6Execution(
        result, artifacts, _factory_token=_EXECUTION_FACTORY_TOKEN)
