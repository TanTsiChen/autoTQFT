"""Independent complete scalar C7 category-identity replay.

This candidate implementation reconstructs canonical N, the complete
canonical-label minimizer fibre, scalar F/R character matrices, saturated
support lattices, every monomial invariant, and the final SP2 envelope without
calling the primary C7 orbit implementation.  It consumes one already valid
complete logical presentation and does not rerun category algebra.
"""

from autotqft.identity import spine as SPINE
import hashlib
import itertools
import os
import subprocess
import sys
import tempfile
from time import perf_counter

from autotqft.evidence.matrix_artifact import F as F_ARTIFACT
from autotqft.backends.exact_algebraic import validate_literal
from autotqft.evidence.matrix_artifact import R as R_ARTIFACT
from autotqft.identity import lattice as GAUGE_LATTICE
from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as EXECUTION_RUNTIME


MATH_SCHEMA = "scientific-cr1-independent-c7-math@v1-candidate"
EVALUATOR_INPUT_SCHEMA = (
    "scientific-cr1-independent-c7-invariant-input@v1-candidate")
EVALUATOR_OUTPUT_SCHEMA = (
    "scientific-cr1-independent-c7-invariant-output@v1-candidate")
GAUGE_SIGNATURE_SCHEMA = "scalar-gauge-orbit-signature@v2"
LATTICE_CANONICALIZATION = "autotqft-saturated-row-hnf@v1"
F_EQUIVALENCE_RULESET = "equivalence@v1"
R_EQUIVALENCE_RULESET = "equivalence@v1-joint-fr-gauge@2"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "scientific_cr1_independent_c7_invariant_driver.jl")

# The fixed-support monomial classifier and complete based-ring relabeling
# sweep are the mathematical content replayed below.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1


class IndependentC7Rejected(ValueError):
    """The logical input or an exact independent reconstruction is invalid."""


class IndependentC7Unavailable(RuntimeError):
    """The isolated exact evaluator could not produce a result."""


class IndependentC7Disagreement(RuntimeError):
    """The complete independent SP2 envelope differs from primary C7."""


_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "


def _emit_progress(phase, state, *, unit_kind, unit_id,
                   unit_ordinal, unit_count, level, detail=""):
    """Expose exact replay stages without affecting the mathematical path."""
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "category_independent_c7",
            "context": "PYTHON_REPLAY",
            "phase": phase,
            "unit_kind": unit_kind,
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
            "state": state,
            "message": "level=%s; best-effort operational progress only" %
                level + detail,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _same_identity(left, right):
    try:
        return (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError):
        return False


def _n_data(n_logical_identity):
    payload = n_logical_identity["payload"]
    labels = payload["basis_labels"]
    unit = payload["unit_label"]
    rank = len(labels)
    coefficients = payload["coefficients"]
    if len(coefficients) != rank ** 3:
        raise IndependentC7Rejected(
            "logical N has the wrong complete tensor cardinality")
    tensor = {
        (labels[a], labels[b], labels[c]):
            coefficients[(a * rank + b) * rank + c]
        for a in range(rank) for b in range(rank) for c in range(rank)
    }
    if any(
            isinstance(value, bool) or not isinstance(value, int) or value < 0
            for value in tensor.values()):
        raise IndependentC7Rejected(
            "logical N contains a nonnegative-integer violation")
    return labels, unit, tensor


def _nv(tensor, a, b, c):
    return tensor.get((a, b, c), 0)


def _sparse_n(labels, tensor):
    return [
        [a, b, c, value]
        for a in labels for b in labels for c in labels
        if (value := _nv(tensor, a, b, c)) > 0
    ]


def _source_dual(labels, unit, tensor):
    dual = {}
    for a in labels:
        partners = [
            b for b in labels
            if _nv(tensor, a, b, unit) == 1
        ]
        if (
                len(partners) != 1 or
                any(_nv(tensor, a, b, unit) not in (0, 1)
                    for b in labels)):
            raise IndependentC7Rejected(
                "logical N does not define a simple dual involution")
        dual[a] = partners[0]
    if dual.get(unit) != unit or any(dual.get(dual[a]) != a for a in labels):
        raise IndependentC7Rejected(
            "logical N dual pairing is not an involution")
    return dual


def _target_dual_layout(rank, self_dual_count):
    expected = list(range(1, 2 + self_dual_count))
    first_pair = 2 + self_dual_count
    for left in range(first_pair, rank + 1, 2):
        if left + 1 > rank:
            raise IndependentC7Rejected(
                "canonical dual layout has an unmatched target")
        expected.extend([left + 1, left])
    if len(expected) != rank:
        raise IndependentC7Rejected(
            "canonical dual layout has the wrong rank")
    return expected


def _canonical_ring_and_minimizers(labels, unit, tensor):
    """Exhaust every canonical dual-layout label bijection.

    The primary C7 path chooses one pullback and acts by Aut(N).  This
    implementation instead evaluates the complete fibre of all
    source-to-canonical minimizers directly.
    """
    if not labels or len(set(labels)) != len(labels) or unit not in labels:
        raise IndependentC7Rejected("logical N label basis is invalid")
    for a in labels:
        for b in labels:
            if _nv(tensor, unit, a, b) != (1 if a == b else 0):
                raise IndependentC7Rejected("logical N left unit law changed")
            if _nv(tensor, a, unit, b) != (1 if a == b else 0):
                raise IndependentC7Rejected("logical N right unit law changed")

    dual = _source_dual(labels, unit, tensor)
    nonunit = [label for label in labels if label != unit]
    self_dual_count = sum(dual[label] == label for label in nonunit)
    if (len(nonunit) - self_dual_count) % 2:
        raise IndependentC7Rejected("logical N dual partition is incomplete")
    rank = len(labels)
    expected_dual = _target_dual_layout(rank, self_dual_count)
    best_vector = None
    minimizers = []

    # No cutoff or sampled permutation set is permitted here.  Direct
    # permutation enumeration is deliberately a different complete algorithm
    # from the primary dual-pair nested constructor.
    for tail in itertools.permutations(nonunit):
        canonical_to_source = (unit,) + tail
        source_to_target = {
            source: target
            for target, source in enumerate(canonical_to_source, start=1)
        }
        induced_dual = [
            source_to_target[dual[source]]
            for source in canonical_to_source
        ]
        if induced_dual != expected_dual:
            continue
        vector = tuple(
            _nv(
                tensor,
                canonical_to_source[a - 1],
                canonical_to_source[b - 1],
                canonical_to_source[c - 1])
            for a in range(2, rank + 1)
            for b in range(2, rank + 1)
            for c in range(2, rank + 1)
        )
        if best_vector is None or vector < best_vector:
            best_vector = vector
            minimizers = [canonical_to_source]
        elif vector == best_vector:
            minimizers.append(canonical_to_source)

    if best_vector is None or not minimizers:
        raise IndependentC7Rejected(
            "independent based-ring canonicalization found no minimizer")
    minimizers.sort()
    canonical_labels = [str(index) for index in range(1, rank + 1)]
    primary = minimizers[0]
    canonical_rows = [
        [str(a), str(b), str(c), value]
        for a in range(1, rank + 1)
        for b in range(1, rank + 1)
        for c in range(1, rank + 1)
        if (value := _nv(
            tensor, primary[a - 1], primary[b - 1], primary[c - 1])) > 0
    ]
    payload = {
        "schema": SPINE.BASED_RING_KEY_SCHEMA,
        "canonicalization": SPINE.BASED_RING_CANONICALIZATION,
        "rank": rank,
        "labels": canonical_labels,
        "unit": "1",
        "dual_pair_count": (len(nonunit) - self_dual_count) // 2,
        "dual": [str(target) for target in expected_dual],
        "canonical_cell_vector": list(best_vector),
        "automorphism_order": len(minimizers),
        "N": canonical_rows,
    }
    return payload, minimizers


def _coordinate_data(labels, unit, tensor):
    nonunit = [label for label in labels if label != unit]
    fkeys = [
        (a, b, c, d, e, f)
        for a in nonunit for b in nonunit for c in nonunit
        for d in labels for e in labels for f in labels
        if _nv(tensor, a, b, e) > 0 and
        _nv(tensor, e, c, d) > 0 and
        _nv(tensor, b, c, f) > 0 and
        _nv(tensor, a, f, d) > 0
    ]
    rkeys = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if _nv(tensor, a, b, c) > 0
    ]
    vertices = [
        (a, b, c)
        for a in nonunit for b in nonunit for c in labels
        if _nv(tensor, a, b, c) > 0
    ]
    vertex_index = {
        vertex: index for index, vertex in enumerate(vertices)
    }
    gauge_dimension = max(len(vertices), 1)
    f_matrix = []
    for a, b, c, d, e, f in fkeys:
        row = [0] * gauge_dimension
        for vertex, sign in (
                ((a, b, e), 1), ((e, c, d), 1),
                ((b, c, f), -1), ((a, f, d), -1)):
            index = vertex_index.get(vertex)
            if vertex[0] != unit and vertex[1] != unit and index is not None:
                row[index] += sign
        f_matrix.append(row)
    r_matrix = []
    for a, b, c in rkeys:
        row = [0] * gauge_dimension
        direct = vertex_index.get((a, b, c))
        reverse = vertex_index.get((b, a, c))
        if direct is not None:
            row[direct] += 1
        if reverse is not None:
            row[reverse] -= 1
        r_matrix.append(row)
    return fkeys, rkeys, vertices, f_matrix, f_matrix + r_matrix


def _is_exact_zero(value):
    validate_literal(value)
    return value == {"rat": [0, 1]}


def _source_f_table(logical_f, labels, unit, tensor):
    payload = logical_f["payload"]
    table = {}
    for entry in payload["coordinates"]:
        if unit in (entry["a"], entry["b"], entry["c"]):
            continue
        if any(entry[field] != 1 for field in (
                "alpha", "beta", "gamma", "delta")):
            raise IndependentC7Rejected(
                "independent scalar F replay received a matrix coordinate")
        key = tuple(entry[field] for field in (
            "a", "b", "c", "d", "e", "f"))
        if key in table:
            raise IndependentC7Rejected(
                "independent scalar F replay received a duplicate coordinate")
        table[key] = _copy_exact(entry["value"])
    expected, _rkeys, _vertices, _fm, _jm = _coordinate_data(
        labels, unit, tensor)
    if len(table) != len(expected) or set(table) != set(expected):
        raise IndependentC7Rejected(
            "independent scalar F replay lacks its complete coordinate universe")
    return table


def _source_r_table(logical_r, labels, unit, tensor):
    payload = logical_r["payload"]
    table = {}
    for entry in payload["coordinates"]:
        if entry["a"] == unit or entry["b"] == unit:
            continue
        if entry["source_row"] != 1 or entry["target_column"] != 1:
            raise IndependentC7Rejected(
                "independent scalar R replay received a matrix coordinate")
        key = tuple(entry[field] for field in ("a", "b", "c"))
        if key in table:
            raise IndependentC7Rejected(
                "independent scalar R replay received a duplicate coordinate")
        table[key] = _copy_exact(entry["value"])
    _fkeys, expected, _vertices, _fm, _jm = _coordinate_data(
        labels, unit, tensor)
    if len(table) != len(expected) or set(table) != set(expected):
        raise IndependentC7Rejected(
            "independent scalar R replay lacks its complete coordinate universe")
    return table


def _pull_values(keys, table, canonical_to_source):
    pullback = {
        str(index): source
        for index, source in enumerate(canonical_to_source, start=1)
    }
    values = []
    for key in keys:
        source_key = tuple(pullback[label] for label in key)
        try:
            values.append(_copy_exact(table[source_key]))
        except KeyError as exc:
            raise IndependentC7Rejected(
                "canonical pullback requested an absent logical coordinate") from exc
    return values


def _signature_candidate(
        candidate_id, values, exponent_matrix, kernel_cache,
        *, kernel_observer=None):
    support_pattern = [0 if _is_exact_zero(value) else 1 for value in values]
    support = tuple(
        index for index, present in enumerate(support_pattern) if present)
    try:
        basis = kernel_cache[support]
    except KeyError:
        support_matrix = [exponent_matrix[index] for index in support]
        basis = GAUGE_LATTICE.integer_left_kernel_candidate(
            support_matrix, observer=kernel_observer)
        # This remains the independent consumer's certificate boundary.
        # A forged finite-index sublattice from the producer must be rejected.
        start = perf_counter()
        columns = len(support_matrix[0]) if support_matrix else 0
        if kernel_observer is not None:
            kernel_observer("COMPLETE_KERNEL_VALIDATION", "STARTED",
                            rows=len(support_matrix), columns=columns)
        try:
            GAUGE_LATTICE.validate_canonical_saturated_left_kernel(
                support_matrix, basis)
        except Exception:
            if kernel_observer is not None:
                kernel_observer("COMPLETE_KERNEL_VALIDATION", "FAILED",
                                rows=len(support_matrix), columns=columns,
                                elapsed_seconds=perf_counter() - start)
            raise
        if kernel_observer is not None:
            kernel_observer("COMPLETE_KERNEL_VALIDATION", "RETURNED",
                            rows=len(support_matrix), columns=columns,
                            elapsed_seconds=perf_counter() - start)
        kernel_cache[support] = basis
    support_values = [values[index] for index in support]
    descriptor = {
        "candidate_id": candidate_id,
        "support_values": support_values,
        "saturated_kernel_basis": _copy_exact(basis),
    }
    metadata = {
        "candidate_id": candidate_id,
        "support_pattern": support_pattern,
        "saturated_kernel_basis": _copy_exact(basis),
    }
    return descriptor, metadata


def _run_evaluator(document, *, julia_bin=None, julia_project=None):
    raw = CI.canonical_bytes(document)
    julia = os.environ.get("JULIA_BIN", "") if julia_bin is None else julia_bin
    project = (
        os.environ.get("JULIA_VERIFY_PROJECT", "")
        if julia_project is None else julia_project)
    julia = julia.strip() if isinstance(julia, str) else ""
    project = project.strip() if isinstance(project, str) else ""
    if not julia or not project:
        raise IndependentC7Unavailable(
            "independent C7 exact evaluator runtime is unavailable")
    environment = dict(os.environ)
    environment["JULIA_BIN"] = julia
    environment["JULIA_VERIFY_PROJECT"] = project
    try:
        runtime_attestation = EXECUTION_RUNTIME.observe(
            environment, operational_timeout_seconds=None, repo=_REPO,
            observation_context=EXECUTION_RUNTIME.INDEPENDENT_C7_CONTEXT)
    except (OSError, TypeError, ValueError) as exc:
        raise IndependentC7Unavailable(
            "independent C7 exact runtime attestation failed") from exc
    try:
        with tempfile.TemporaryDirectory() as temporary:
            path = os.path.join(temporary, "independent-c7-input.json")
            with open(path, "xb") as handle:
                handle.write(raw)
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    JULIA_DRIVER,
                    path,
                ],
                cwd=_REPO,
                env=environment,
                text=True,
                stdout=subprocess.PIPE,
                stderr=None,
                check=False)
    except OSError as exc:
        raise IndependentC7Unavailable(
            "independent C7 exact evaluator could not start") from exc
    if completed.returncode != 0:
        raise IndependentC7Unavailable(
            "independent C7 exact evaluator did not complete")
    try:
        output = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise IndependentC7Disagreement(
            "independent C7 evaluator emitted non-exact JSON") from exc
    required = {
        "schema", "input_sha256", "candidate_count", "results",
        "exact_algebraic_arithmetic",
        "primary_c7_orbit_implementation_imported",
        "category_identity_minted", "category_verdict_issued",
        "released_authority", "product_authority",
    }
    if (
            not isinstance(output, dict) or set(output) != required or
            output["schema"] != EVALUATOR_OUTPUT_SCHEMA or
            output["input_sha256"] != _sha256(raw) or
            output["candidate_count"] != len(document["candidates"]) or
            output["exact_algebraic_arithmetic"] is not True or
            any(output[field] is not False for field in (
                "primary_c7_orbit_implementation_imported",
                "category_identity_minted", "category_verdict_issued",
                "released_authority", "product_authority"))):
        raise IndependentC7Disagreement(
            "independent C7 evaluator crossed its exact boundary")
    expected_ids = [row["candidate_id"] for row in document["candidates"]]
    results = output["results"]
    if (
            not isinstance(results, list) or len(results) != len(expected_ids) or
            [row.get("candidate_id") for row in results] != expected_ids or
            any(not isinstance(row, dict) or
                set(row) != {"candidate_id", "invariant_vector"}
                for row in results)):
        raise IndependentC7Disagreement(
            "independent C7 evaluator changed its candidate universe")
    return output, runtime_attestation


def _complete_signatures(metadata, evaluator_output):
    by_id = {row["candidate_id"]: row for row in metadata}
    rows = []
    for result in evaluator_output["results"]:
        candidate_id = result["candidate_id"]
        row = by_id.get(candidate_id)
        if row is None:
            raise IndependentC7Disagreement(
                "independent C7 evaluator returned an unknown candidate")
        invariants = result["invariant_vector"]
        if len(invariants) != len(row["saturated_kernel_basis"]):
            raise IndependentC7Disagreement(
                "independent C7 evaluator changed the invariant dimension")
        for value in invariants:
            validate_literal(value)
        signature_document = {
            "schema": GAUGE_SIGNATURE_SCHEMA,
            "lattice_canonicalization": LATTICE_CANONICALIZATION,
            "support_pattern": row["support_pattern"],
            "saturated_kernel_basis": row["saturated_kernel_basis"],
            "invariant_vector": invariants,
        }
        signature = CI.canonical_json(signature_document)
        rows.append({
            "candidate_id": candidate_id,
            "signature": signature,
        })
    rows.sort(key=lambda row: row["candidate_id"])
    return rows, min(row["signature"] for row in rows)


def replay_category_identity(
        logical_identity, expected_subject, *, level,
        julia_bin=None, julia_project=None):
    """Freshly reconstruct and compare the complete scalar F or R SP2."""
    def observe(phase, state, *, unit_kind="REPLAY_PHASE", unit_id=None,
                unit_ordinal=1, unit_count=1, detail=""):
        try:
            _emit_progress(
                phase, state, unit_kind=unit_kind,
                unit_id=unit_id or level + "|" + phase,
                unit_ordinal=unit_ordinal, unit_count=unit_count,
                level=level, detail=detail)
        except Exception:
            return

    if level not in {"F", "R"}:
        raise IndependentC7Rejected("independent C7 level must be F or R")
    if level == "F":
        F_ARTIFACT.validate_logical_presentation_identity(logical_identity)
        logical_f = logical_identity
        logical_r = None
        n_logical = logical_f["payload"]["n_logical_presentation"]
    else:
        R_ARTIFACT.validate_logical_presentation_identity(logical_identity)
        logical_r = logical_identity
        logical_f = logical_r["payload"]["f_logical_presentation"]
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        n_logical = logical_f["payload"]["n_logical_presentation"]
    try:
        SPINE.validate_spine_identity(expected_subject, expected_level=level)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7Rejected(
            "primary C7 subject is not a complete expected SP2") from exc

    labels, unit, tensor = _n_data(n_logical)
    if any(value > 1 for value in tensor.values()):
        raise IndependentC7Rejected(
            "genuine multiplicity requires unresolved equivalence@v2")
    observe("CANONICAL_MINIMIZER_ATLAS", "STARTED")
    canonical_payload, minimizers = _canonical_ring_and_minimizers(
        labels, unit, tensor)
    observe("CANONICAL_MINIMIZER_ATLAS", "RETURNED")
    primary_based_ring = expected_subject["payload"]["based_ring_identity"]
    SPINE.validate_based_ring_identity(primary_based_ring)
    if canonical_payload != primary_based_ring["payload"]:
        raise IndependentC7Disagreement(
            "independent C7 canonical N differs from primary SP2")
    if len(minimizers) != canonical_payload["automorphism_order"]:
        raise IndependentC7Disagreement(
            "independent C7 minimizer fibre has the wrong Aut(N) order")

    canonical_labels = canonical_payload["labels"]
    canonical_unit = canonical_payload["unit"]
    canonical_tensor = {
        (row[0], row[1], row[2]): row[3]
        for row in canonical_payload["N"]
    }
    observe("COORDINATE_UNIVERSE", "STARTED")
    fkeys, rkeys, vertices, f_matrix, joint_matrix = _coordinate_data(
        canonical_labels, canonical_unit, canonical_tensor)
    observe("COORDINATE_UNIVERSE", "RETURNED")
    observe("SOURCE_PRESENTATION", "STARTED")
    source_f = _source_f_table(logical_f, labels, unit, tensor)
    source_r = (
        None if logical_r is None else
        _source_r_table(logical_r, labels, unit, tensor))
    observe("SOURCE_PRESENTATION", "RETURNED")

    evaluator_candidates = []
    signature_metadata = []
    f_cache = {}
    joint_cache = {}
    candidate_total = len(minimizers) * (1 if level == "F" else 2)
    progress_ordinal = 0

    def kernel_observer(candidate_id):
        def report(phase, state, *, rows, columns, elapsed_seconds=None):
            mapped = {
                "UNIT_PIVOT_KERNEL": "GAUGE_KERNEL_UNIT_ELIMINATION",
                "GRAPH_LATTICE_HNF": "GAUGE_KERNEL_GRAPH_HNF",
                "KERNEL_EXTRACTION": "GAUGE_KERNEL_EXTRACTION",
                "COMPLETE_KERNEL_VALIDATION": "GAUGE_KERNEL_VALIDATION",
            }.get(phase)
            if mapped is not None:
                detail = "; rows=%d; columns=%d" % (rows, columns)
                if elapsed_seconds is not None:
                    detail += "; elapsed_seconds=%.6f" % elapsed_seconds
                observe(
                    mapped, state,
                    unit_kind="GAUGE_KERNEL_PHASE",
                    unit_id=candidate_id + "|" + mapped,
                    unit_ordinal=1,
                    unit_count=1, detail=detail)
        return report

    for index, minimizer in enumerate(minimizers):
        f_values = _pull_values(fkeys, source_f, minimizer)
        candidate_id = "F-%08d" % index
        progress_ordinal += 1
        observe(
            "SIGNATURE_CANDIDATE", "STARTED",
            unit_kind="SIGNATURE_CANDIDATE", unit_id=candidate_id,
            unit_ordinal=progress_ordinal, unit_count=candidate_total)
        descriptor, metadata = _signature_candidate(
            candidate_id, f_values, f_matrix, f_cache,
            kernel_observer=kernel_observer(candidate_id))
        evaluator_candidates.append(descriptor)
        signature_metadata.append(metadata)
        observe(
            "SIGNATURE_CANDIDATE", "RETURNED",
            unit_kind="SIGNATURE_CANDIDATE", unit_id=candidate_id,
            unit_ordinal=progress_ordinal, unit_count=candidate_total)
        if source_r is not None:
            r_values = _pull_values(rkeys, source_r, minimizer)
            candidate_id = "R-%08d" % index
            progress_ordinal += 1
            observe(
                "SIGNATURE_CANDIDATE", "STARTED",
                unit_kind="SIGNATURE_CANDIDATE", unit_id=candidate_id,
                unit_ordinal=progress_ordinal, unit_count=candidate_total)
            descriptor, metadata = _signature_candidate(
                candidate_id, f_values + r_values,
                joint_matrix, joint_cache,
                kernel_observer=kernel_observer(candidate_id))
            evaluator_candidates.append(descriptor)
            signature_metadata.append(metadata)
            observe(
                "SIGNATURE_CANDIDATE", "RETURNED",
                unit_kind="SIGNATURE_CANDIDATE", unit_id=candidate_id,
                unit_ordinal=progress_ordinal, unit_count=candidate_total)
    evaluator_candidates.sort(key=lambda row: row["candidate_id"])
    signature_metadata.sort(key=lambda row: row["candidate_id"])
    evaluator_input = {
        "schema": EVALUATOR_INPUT_SCHEMA,
        "candidates": evaluator_candidates,
    }
    observe("INVARIANT_EVALUATOR", "STARTED")
    evaluator_output, runtime_attestation = _run_evaluator(
        evaluator_input, julia_bin=julia_bin, julia_project=julia_project)
    observe("INVARIANT_EVALUATOR", "RETURNED")
    observe("SIGNATURE_RECONSTRUCTION", "STARTED")
    signature_rows, _unused_minimum = _complete_signatures(
        signature_metadata, evaluator_output)
    f_rows = [row for row in signature_rows if row["candidate_id"].startswith("F-")]
    r_rows = [row for row in signature_rows if row["candidate_id"].startswith("R-")]
    if len(f_rows) != len(minimizers) or (
            level == "R" and len(r_rows) != len(minimizers)):
        raise IndependentC7Disagreement(
            "independent C7 signature sweep is incomplete")
    f_signature = min(row["signature"] for row in f_rows)
    joint_signature = (
        None if level == "F" else
        min(row["signature"] for row in r_rows))
    observe("SIGNATURE_RECONSTRUCTION", "RETURNED")

    observe("SP2_RECONSTRUCTION", "STARTED")
    sparse_n = _sparse_n(labels, tensor)
    fusion_subject = SPINE.mint_spine_identity(
        "F", labels, unit, sparse_n,
        canonical_f_orbit_signature=f_signature)
    if level == "F":
        independent_subject = fusion_subject
    else:
        independent_subject = SPINE.mint_spine_identity(
            "R", labels, unit, sparse_n,
            canonical_f_orbit_signature=f_signature,
            canonical_joint_fr_orbit_signature=joint_signature)
        expected_f_parent = SPINE.expected_f_parent_identity(expected_subject)
        if not _same_identity(fusion_subject, expected_f_parent):
            raise IndependentC7Disagreement(
                "independent joint C7 reconstructed a different F parent")
    if not _same_identity(independent_subject, expected_subject):
        raise IndependentC7Disagreement(
            "independent C7 complete SP2 envelope disagrees with primary C7")
    observe("SP2_RECONSTRUCTION", "RETURNED")

    body = {
        "level": level,
        "scope": (
            "one-complete-multiplicity-free-presentation-full-sp2-replay"),
        "algorithm": (
            "complete-canonical-label-minimizer-fibre-plus-sympy-"
            "saturated-lattice-plus-isolated-exact-monomials@v1"),
        "equivalence_ruleset": (
            F_EQUIVALENCE_RULESET if level == "F" else
            R_EQUIVALENCE_RULESET),
        "logical_presentation": _copy_exact(logical_identity),
        "primary_semantic_subject": _copy_exact(expected_subject),
        "independent_semantic_subject": _copy_exact(independent_subject),
        "independent_fusion_parent": _copy_exact(fusion_subject),
        "canonical_based_ring_payload": _copy_exact(canonical_payload),
        "canonical_to_source_minimizers": [list(row) for row in minimizers],
        "complete_minimizer_fibre": True,
        "based_ring_automorphism_order": len(minimizers),
        "scalar_f_coordinate_count": len(fkeys),
        "scalar_r_coordinate_count": len(rkeys) if level == "R" else 0,
        "scalar_gauge_vertex_count": len(vertices),
        "f_character_matrix_sha256": _sha256(f_matrix),
        "joint_character_matrix_sha256": (
            _sha256(joint_matrix) if level == "R" else None),
        "invariant_evaluation_input": evaluator_input,
        "invariant_evaluation_output": evaluator_output,
        "exact_runtime_attestation": runtime_attestation,
        "all_f_signature_candidates": f_rows,
        "all_joint_fr_signature_candidates": r_rows,
        "canonical_f_orbit_signature": f_signature,
        "canonical_joint_fr_orbit_signature": joint_signature,
        "complete_sp2_envelope_agreement": True,
        "category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_computed": False,
        "solution_set_orbit_partition_computed": False,
        "global_braiding_enumeration_computed": False,
        "c8_computed": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": MATH_SCHEMA,
        "body": body,
    }


def validate_replay(
        document, logical_identity, expected_subject, *, level,
        julia_bin=None, julia_project=None):
    try:
        recorded_runtime = document["body"]["exact_runtime_attestation"]
        EXECUTION_RUNTIME.validate_recorded(recorded_runtime, repo=_REPO,
            expected_context=EXECUTION_RUNTIME.INDEPENDENT_C7_CONTEXT)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7Disagreement(
            "independent C7 replay lacks a valid recorded runtime") from exc
    expected = replay_category_identity(
        logical_identity, expected_subject, level=level,
        julia_bin=julia_bin, julia_project=julia_project)
    expected["body"]["exact_runtime_attestation"] = _copy_exact(
        recorded_runtime)
    if document != expected:
        raise IndependentC7Disagreement(
            "independent C7 replay document does not freshly reproduce")
    return document
