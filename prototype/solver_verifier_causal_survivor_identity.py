"""One-presentation scalar SP2 identity for an archive-qualified survivor.

This process-local candidate consumes exact positive F verifications and their
exact dependent R verifications.  The singleton route freshly reopens one
pair.  The batch route validates every ordered occurrence identifier, freshly
reopens every pair before execution, groups by the complete exact N identity,
and launches one Julia process while still evaluating every occurrence.  Both
routes share the same scalar orbit-identity kernel.  Pentagon and hexagon
predicates are not recomputed.

The resulting SP2 identity is a complete equivalence-class key within the
supported multiplicity-free scalar ruleset.  It is not a solution-family
quotient, catalogue comparison, novelty verdict, admission, release, or
product record.
"""

import hashlib
import os
import subprocess
import sys
import tempfile

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
from autotqft.identity import complete_scalar as SCALAR_IDENTITY
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT


RESULT_SCHEMA = "causal-survivor-scalar-identity@v1-candidate"
KERNEL_SCHEMA = "causal-survivor-scalar-identity-kernel@v1-candidate"
BATCH_REQUEST_SCHEMA = (
    "causal-survivor-scalar-identity-batch-request@v1-candidate")
BATCH_KERNEL_SCHEMA = (
    "causal-survivor-scalar-identity-batch-kernel@v1-candidate")
BATCH_RESULT_SCHEMA = (
    "causal-survivor-scalar-identity-batch@v1-candidate")
AUTHORITY = (
    "one_archive_qualified_scalar_braided_presentation_orbit_identity_"
    "no_family_quotient_no_novelty_no_admission_no_release_no_writer")
BATCH_AUTHORITY = (
    "ordered_archive_qualified_scalar_braided_occurrence_identity_batch_"
    "no_family_quotient_no_novelty_no_admission_no_release_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
JULIA_DRIVER = os.path.join(
    _HERE, "jl", "scalar_identity_driver.jl")
_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/autotqft/identity/complete_scalar.py",
    "prototype/autotqft/identity/lattice.py",
    "prototype/autotqft/identity/spine.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/kb_identity_v2.py",
    "prototype/jl/scalar_identity_driver.jl",
    "prototype/jl/src/ScalarIdentity.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CanonicalGaugeLattice.jl",
)
_FUSION_ROUTES = {
    "scalar-pentagon-normal-return-batch@v1",
    "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
}
_BRAIDING_ROUTES = {
    "scalar-hexagon-normal-return-batch@v1",
    "scalar-hexagon-enumeration-normal-return-batch@v1",
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "

# The scalar orbit classifier and simultaneous F/R gauge action are the
# theorem inputs for the SP2 key below.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1


class CausalSurvivorIdentityRejected(ValueError):
    """The archive, receipt, presentation, or result binding is malformed."""


class CausalSurvivorIdentityUnavailable(RuntimeError):
    """The configured exact identity kernel could not be started."""


class CausalSurvivorIdentityDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _canonical_bytes(value):
    return CI.canonical_bytes(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _emit_kernel_validation_progress(
        occurrence_id, ordinal, total, state):
    """Best-effort visibility for the post-Julia exact Python revalidation."""
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "sp2_identity_batch",
            "context": "PYTHON_KERNEL_REVALIDATION",
            "phase": "KERNEL_REVALIDATION",
            "unit_kind": "SP2_OCCURRENCE",
            "unit_id": occurrence_id,
            "unit_ordinal": ordinal,
            "unit_count": total,
            "state": state,
            "message": "best-effort operational progress only",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


_KERNEL_VALIDATION_PHASES = (
    "BASED_RING_IDENTITY",
    "CHARACTER_MATRICES",
    "F_CHARACTER_LATTICE",
    "JOINT_CHARACTER_LATTICE",
    "BRAIDED_SPINE_IDENTITY",
)


def _emit_kernel_validation_phase(
        occurrence_id, occurrence_ordinal, occurrence_count, phase, state):
    """Expose which exact Python post-Julia subproof currently owns the CPU."""
    try:
        phase_ordinal = _KERNEL_VALIDATION_PHASES.index(phase) + 1
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "sp2_identity_batch",
            "context": "PYTHON_KERNEL_REVALIDATION",
            "phase": phase,
            "unit_kind": "SP2_KERNEL_VALIDATION_PHASE",
            "unit_id": occurrence_id + "|" + phase,
            "unit_ordinal": phase_ordinal,
            "unit_count": len(_KERNEL_VALIDATION_PHASES),
            "state": state,
            "message": (
                "occurrence=%d/%d; best-effort operational progress only" %
                (occurrence_ordinal, occurrence_count)),
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _observe_kernel_phase(progress, phase, state):
    if progress is None:
        return
    try:
        progress(phase, state)
    except Exception:
        return


def _same_identity(
        left, right, label, *, error_type=CausalSurvivorIdentityRejected):
    try:
        equal = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise error_type(
            label + " is not a complete exact identity") from exc
    if not equal:
        raise error_type(label + " changed")


def _implementation_binding():
    files = []
    for relative in _IMPLEMENTATION_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise CausalSurvivorIdentityUnavailable(
                "the survivor identity implementation is unavailable") \
                from exc
        files.append({
            "file": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    return {
        "profile": "causal-survivor-scalar-orbit-identity@candidate-v1",
        "files": files,
        "complete_transitive_component_closure_claimed": False,
    }


def _validate_recorded_implementation(binding):
    """Recorded provenance is not a requirement to retain today's source."""
    if (type(binding) is not dict or set(binding) != {
            "profile", "files", "complete_transitive_component_closure_claimed"} or
            binding["profile"] != "causal-survivor-scalar-orbit-identity@candidate-v1" or
            binding["complete_transitive_component_closure_claimed"] is not False or
            type(binding["files"]) is not list or not binding["files"]):
        raise CausalSurvivorIdentityRejected("recorded identity implementation changed")
    seen = set()
    for row in binding["files"]:
        if (type(row) is not dict or set(row) != {"file", "byte_length", "sha256"} or
                type(row["file"]) is not str or row["file"] in seen or
                "\\" in row["file"] or
                any(part in ("", ".", "..") for part in row["file"].split("/")) or
                type(row["byte_length"]) is not int or row["byte_length"] < 0 or
                type(row["sha256"]) is not str or len(row["sha256"]) != 64 or
                any(char not in "0123456789abcdef" for char in row["sha256"])):
            raise CausalSurvivorIdentityRejected("recorded identity component is malformed")
        seen.add(row["file"])


def _artifact_binding(reopened):
    state = reopened["state"]
    qualification = reopened["qualification"]
    qualification_raw = _canonical_bytes(qualification)
    return {
        "attempt_id": state["attempt_id"],
        "terminal": _copy_exact(ATTEMPT.terminal_reference(state["terminal"])),
        "selection_qualification": CONTRACT.artifact_reference(
            qualification["qualification_id"],
            ATTEMPT.BATCH_ARCHIVE.SELECTION_SCHEMA,
            qualification_raw),
        "presentation": _copy_exact(reopened["proposal_reference"]),
        "receipt": _copy_exact(reopened["receipt_reference"]),
    }


def _load_spec(raw, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if _canonical_bytes(document) != raw:
            raise ValueError("not canonical")
        DBS.validate_spec_v3(document)
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            label + " is not canonical exact spec@v3") from exc
    if (
            document["indexing"] != "scalar@v1" or
            document["multiplicity_free"] is not True or
            document["unrecognised"] != []):
        raise CausalSurvivorIdentityRejected(
            label + " is outside scalar multiplicity-free identity@v1")
    return document


def _dual_labels(spec):
    coefficients = {}
    for row in spec["N"]:
        key = tuple(row[:3])
        if key in coefficients:
            raise CausalSurvivorIdentityRejected(
                "survivor fusion tensor repeats one coordinate")
        coefficients[key] = row[3]
    duals = []
    for left in spec["labels"]:
        candidates = [
            right for right in spec["labels"]
            if coefficients.get((left, right, spec["unit"]), 0) == 1]
        if len(candidates) != 1:
            raise CausalSurvivorIdentityRejected(
                "survivor fusion tensor lacks a unique exact unit pairing")
        duals.append(candidates[0])
    return duals


def _logical_coordinates(spec, *, include_r):
    """Losslessly transport one complete scalar spec to logical N/F/R."""
    try:
        DBS.validate_spec_v3(spec)
        if (
                spec["indexing"] != "scalar@v1" or
                spec["multiplicity_free"] is not True or
                spec["unrecognised"] != []):
            raise ValueError("unsupported or incomplete scalar subject")
        positions = {
            label: index for index, label in enumerate(spec["labels"])}
        rows = [
            {"a": a, "b": b, "c": c, "n": value}
            for a, b, c, value in spec["N"] if value > 0]
        rows.sort(key=lambda row: (
            positions[row["a"]], positions[row["b"]],
            positions[row["c"]]))
        n_blob = {
            "schema": N_ARTIFACT.BLOB_SCHEMA,
            "encoding_profile": N_ARTIFACT.SPARSE_ENCODING,
            "basis_labels": list(spec["labels"]),
            "unit_label": spec["unit"],
            "dual_labels": _dual_labels(spec),
            "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
            "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
            "value_language": N_ARTIFACT.VALUE_LANGUAGE,
            "omitted_coordinate_semantics": (
                N_ARTIFACT.SPARSE_OMISSION_SEMANTICS),
            "fusion_coefficients": rows,
        }
        logical_n = N_ARTIFACT.decode_n_blob(
            CI.canonical_bytes(n_blob))["logical_presentation"]
        f_blob = F_ARTIFACT.blob_document_from_spec_v3(spec, logical_n)
        logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(f_blob))["logical_presentation"]
        logical_r = None
        if include_r:
            r_blob = R_ARTIFACT.blob_document_from_spec_v3(spec, logical_f)
            logical_r = R_ARTIFACT.decode_r_blob(
                CI.canonical_bytes(r_blob))["logical_presentation"]
    except CausalSurvivorIdentityRejected:
        raise
    except Exception as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor spec does not transport to complete logical N/F/R") \
            from exc
    return {"N": logical_n, "F": logical_f, "R": logical_r}


def _validate_receipt(receipt, level):
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity received an invalid verifier receipt") from exc
    body = receipt["body"]
    expected = {
        "F": {
            "role": "primary_exact",
            "proposition": "fusion-category-validity@v1",
            "route": (
                "shared-process-local-batch-exact-scalar-closed-object@v1"),
            "subject_schema": "complete-exact-nf-presentation@v1",
            "parents": 0,
            "plan": [
                ("contract", "C0_contract_bytes"),
                ("fusion_coherence", "C4_global_coherence"),
            ],
        },
        "R": {
            "role": "dependent_exact",
            "proposition": "braided-fusion-category-validity@v1",
            "route": (
                "shared-process-local-batch-parent-dependent-scalar-or-"
                "matrix-hexagon@v1"),
            "subject_schema": "complete-exact-nfr-presentation@v1",
            "parents": 1,
            "plan": [
                ("parent_receipt_contract", "C0_contract_bytes"),
                ("parent_nf_binding", "C0_contract_bytes"),
                ("braided_coherence", "C5_child_profile"),
            ],
        },
    }[level]
    actual_plan = [
        (row["predicate_id"], row["cost_class"])
        for row in body["predicate_plan"]]
    if (
            body["outcome"] != "PROVED" or
            body["verification_scope"] != "one_closed_presentation" or
            body["verifier_role"] != expected["role"] or
            body["proposition_profile"] != expected["proposition"] or
            body["verification_route_profile"] != expected["route"] or
            body["subject"]["artifact_schema"] != expected["subject_schema"] or
            len(body["parent_receipt_ids"]) != expected["parents"] or
            actual_plan != expected["plan"] or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["heuristic_pruning_used"] is not False or
            any(body[field] is not False for field in (
                "search_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CausalSurvivorIdentityRejected(
            "survivor identity receipt crossed its proved local-validity scope")
    return receipt


def _reopen_pair(fusion_verification, braided_verification):
    try:
        fusion = ATTEMPT._reopen_archive_qualified_verification(
            fusion_verification)
        braided = ATTEMPT._reopen_archive_qualified_verification(
            braided_verification)
    except OSError as exc:
        raise CausalSurvivorIdentityUnavailable(
            "the archive-qualified survivor bytes are unavailable") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity requires two fresh archive-qualified results") \
            from exc
    if (
            fusion_verification._route not in _FUSION_ROUTES or
            braided_verification._route not in _BRAIDING_ROUTES):
        raise CausalSurvivorIdentityRejected(
            "survivor identity received an unsupported attempt route")
    try:
        _validate_receipt(fusion["receipt"], "F")
        _validate_receipt(braided["receipt"], "R")
        ATTEMPT._validate_parent_matches_request(
            fusion["execution"], braided["state"]["request"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor identity lost its exact F-to-R receipt parent") from exc
    if braided["receipt"]["body"]["parent_receipt_ids"] != [
            fusion["receipt"]["receipt_id"]]:
        raise CausalSurvivorIdentityRejected(
            "braided survivor names a different positive F receipt")

    fusion_spec = _load_spec(fusion["proposal_raw"], "fusion survivor")
    braided_spec = _load_spec(braided["proposal_raw"], "braided survivor")
    if fusion_spec["R"]:
        raise CausalSurvivorIdentityRejected(
            "fusion survivor unexpectedly contains R coordinates")
    try:
        fusion_coordinates = _logical_coordinates(
            fusion_spec, include_r=False)
        braided_coordinates = _logical_coordinates(
            braided_spec, include_r=True)
    except (TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityRejected(
            "survivor specs do not transport to complete logical N/F/R") \
            from exc
    _same_identity(
        fusion_coordinates["N"], braided_coordinates["N"],
        "survivor N parent")
    _same_identity(
        fusion_coordinates["F"], braided_coordinates["F"],
        "survivor F parent")
    return fusion, braided, fusion_coordinates, braided_coordinates


def _validate_batch_occurrences(occurrences):
    if type(occurrences) is not list:
        raise CausalSurvivorIdentityRejected(
            "survivor identity batch requires an ordered occurrence list")
    normalized = []
    seen = set()
    for occurrence in occurrences:
        if (
                type(occurrence) is not dict or
                set(occurrence) != {
                    "occurrence_id", "fusion_verification",
                    "braided_verification"}):
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence fields changed")
        occurrence_id = occurrence["occurrence_id"]
        if (
                type(occurrence_id) is not str or not occurrence_id or
                occurrence_id in seen):
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence identity is absent or "
                "repeated")
        seen.add(occurrence_id)
        normalized.append({
            "occurrence_id": occurrence_id,
            "fusion_verification": occurrence["fusion_verification"],
            "braided_verification": occurrence["braided_verification"],
        })
    return normalized


def _reopen_batch_occurrences(occurrences):
    normalized = _validate_batch_occurrences(occurrences)
    reopened = []
    for occurrence in normalized:
        fusion, braided, _fusion_coordinates, coordinates = _reopen_pair(
            occurrence["fusion_verification"],
            occurrence["braided_verification"])
        reopened.append({
            "occurrence_id": occurrence["occurrence_id"],
            "fusion": fusion,
            "braided": braided,
            "braided_raw": braided["proposal_raw"],
            "coordinates": coordinates,
        })
    return reopened


def _batch_n_groups(prepared):
    groups = []
    by_exact_n = {}
    exact_n_by_identity_id = {}
    for occurrence in prepared:
        try:
            logical_n = occurrence["coordinates"]["N"]
            exact_key = _canonical_bytes(logical_n)
            n_identity_id = logical_n["id"]
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence lacks complete exact N") \
                from exc
        if (
                n_identity_id in exact_n_by_identity_id and
                exact_n_by_identity_id[n_identity_id] != exact_key):
            raise CI.IdentityCollisionError(
                "one survivor batch N identity names unequal canonical "
                "envelopes")
        exact_n_by_identity_id[n_identity_id] = exact_key
        group = by_exact_n.get(exact_key)
        if group is None:
            group = {
                "n_identity_id": n_identity_id,
                "exact_n_bytes": exact_key,
                "items": [],
            }
            by_exact_n[exact_key] = group
            groups.append(group)
        group["items"].append(occurrence)
    return groups


def _write_batch_request(prepared, groups, root):
    request_groups = []
    file_ordinal = 0
    for group in groups:
        items = []
        for occurrence in group["items"]:
            path = os.path.join(
                root, "occurrence-%06d.spec.json" % file_ordinal)
            file_ordinal += 1
            try:
                with open(path, "xb") as handle:
                    handle.write(occurrence["braided_raw"])
            except OSError as exc:
                raise CausalSurvivorIdentityUnavailable(
                    "survivor identity batch input could not be frozen") \
                    from exc
            items.append({
                "occurrence_id": occurrence["occurrence_id"],
                "spec_path": path,
            })
        request_groups.append({
            "n_identity_id": group["n_identity_id"],
            "items": items,
        })
    request = {
        "schema": BATCH_REQUEST_SCHEMA,
        "occurrence_ids": [
            occurrence["occurrence_id"] for occurrence in prepared],
        "n_groups": request_groups,
    }
    request_path = os.path.join(root, "survivor-identity-batch.json")
    try:
        with open(request_path, "xb") as handle:
            handle.write(_canonical_bytes(request))
    except OSError as exc:
        raise CausalSurvivorIdentityUnavailable(
            "survivor identity batch request could not be frozen") from exc
    return request_path, request


def _expected_batch_diagnostics(occurrence_count, n_domain_count):
    return {
        "n_domain_count": n_domain_count,
        "orbit_context_construction_count": n_domain_count,
        "braided_identity_evaluation_count": occurrence_count,
        "one_process_for_complete_batch": occurrence_count > 0,
        "n_context_reused_within_group": True,
        "local_category_algebra_recomputed": False,
        "pairwise_comparison_computed": False,
        "catalogue_loaded": False,
    }


def _validate_kernel_batch_envelope(
        document, occurrence_ids, n_domain_count):
    diagnostics = _expected_batch_diagnostics(
        len(occurrence_ids), n_domain_count)
    integer_diagnostics = (
        "n_domain_count", "orbit_context_construction_count",
        "braided_identity_evaluation_count")
    boolean_diagnostics = (
        "one_process_for_complete_batch", "n_context_reused_within_group",
        "local_category_algebra_recomputed",
        "pairwise_comparison_computed", "catalogue_loaded")
    if (
            type(document) is not dict or set(document) != {
                "schema", "occurrence_ids", "occurrence_count",
                "result_count", "results", "diagnostics"} or
            document.get("schema") != BATCH_KERNEL_SCHEMA or
            document.get("occurrence_ids") != occurrence_ids or
            type(document.get("occurrence_count")) is not int or
            document["occurrence_count"] != len(occurrence_ids) or
            type(document.get("result_count")) is not int or
            document["result_count"] != len(occurrence_ids) or
            type(document.get("results")) is not list or
            len(document["results"]) != len(occurrence_ids) or
            type(document.get("diagnostics")) is not dict or
            set(document["diagnostics"]) != set(diagnostics) or
            any(type(document["diagnostics"][field]) is not int
                for field in integer_diagnostics) or
            any(document["diagnostics"][field] is not diagnostics[field]
                for field in boolean_diagnostics) or
            document["diagnostics"] != diagnostics):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity batch lost order, multiplicity, or topology")
    for occurrence_id, result in zip(
            occurrence_ids, document["results"]):
        if (
                type(result) is not dict or
                set(result) != {"occurrence_id", "kernel"} or
                result["occurrence_id"] != occurrence_id):
            raise CausalSurvivorIdentityDisagreement(
                "survivor identity batch result binding changed")
    return document


def _run_kernel_batch(prepared, environment):
    """Transport untrusted kernels; final result validation owns the proof."""
    if not prepared:
        raise CausalSurvivorIdentityRejected(
            "the Julia survivor identity batch cannot be empty")
    occurrence_ids = [row["occurrence_id"] for row in prepared]
    if (
            any(type(value) is not str or not value
                for value in occurrence_ids) or
            len(set(occurrence_ids)) != len(occurrence_ids)):
        raise CausalSurvivorIdentityRejected(
            "the Julia survivor identity batch occurrence identity changed")
    groups = _batch_n_groups(prepared)
    clean = dict(os.environ if environment is None else environment)
    julia = clean.get("JULIA_BIN", "").strip()
    project = clean.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise CausalSurvivorIdentityUnavailable(
            "the pinned Julia identity runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-survivor-identity-batch-") as temporary:
        root = os.path.realpath(temporary)
        request_path, _request = _write_batch_request(
            prepared, groups, root)
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    JULIA_DRIVER,
                    "--batch",
                    request_path,
                    root,
                ],
                cwd=_REPO,
                env=clean,
                text=True,
                stdout=subprocess.PIPE,
                stderr=None,
                check=False)
        except OSError as exc:
            raise CausalSurvivorIdentityUnavailable(
                "the exact survivor identity batch process could not start") \
                from exc
    if completed.returncode != 0:
        detail = (
            completed.stderr.strip().splitlines()
            if isinstance(completed.stderr, str) else [])
        suffix = ": " + detail[-1] if detail else ""
        raise CausalSurvivorIdentityUnavailable(
            "the exact survivor identity batch process did not close; no "
            "identity follows" + suffix)
    try:
        document = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityDisagreement(
            "the exact survivor identity batch emitted invalid JSON") from exc
    _validate_kernel_batch_envelope(
        document, occurrence_ids, len(groups))
    return [result["kernel"] for result in document["results"]], document["diagnostics"]


_KERNEL_FIELDS = {
    "schema", "profile_outcome", "equivalence_ruleset",
    "fusion_parent_equivalence_ruleset", "canonicalization",
    "gauge_signature_schema", "complete_f_coordinate_universe",
    "complete_r_coordinate_universe", "complete_joint_coordinate_universe",
    "scalar_f_coordinate_count", "scalar_r_coordinate_count",
    "joint_coordinate_count", "scalar_gauge_vertex_count",
    "f_character_lattice_rank", "joint_character_lattice_rank",
    "based_ring_automorphism_order", "fusion_semantic_parent",
    "semantic_subject", "semantic_orbit_identity_computed",
    "solution_family_exhaustion_computed",
    "solution_set_orbit_partition_computed",
    "global_braiding_enumeration_computed",
    "upstream_validity_receipts_consumed_by_python",
    "local_category_algebra_recomputed", "unknown_coordinates_selected",
    "solver_invoked", "reference_catalogue_loaded",
    "pairwise_reference_comparison_computed", "admission_authority",
    "released_authority", "writer_authority", "product_authority",
}


def _sparse_n(n_payload):
    labels = n_payload["basis_labels"]
    rank = len(labels)
    return [
        [labels[a], labels[b], labels[c], value]
        for a in range(rank) for b in range(rank) for c in range(rank)
        if (value := n_payload["coefficients"][
            (a * rank + b) * rank + c]) > 0
    ]


def _validate_kernel(kernel, logical_r, *, progress=None):
    if (
            not isinstance(kernel, dict) or set(kernel) != _KERNEL_FIELDS or
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["profile_outcome"] != "PROVED" or
            kernel["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            kernel["fusion_parent_equivalence_ruleset"] != "equivalence@v1" or
            kernel["canonicalization"] !=
                "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1" or
            kernel["gauge_signature_schema"] !=
                "scalar-gauge-orbit-signature@v2" or
            any(kernel[field] is not True for field in (
                "complete_f_coordinate_universe",
                "complete_r_coordinate_universe",
                "complete_joint_coordinate_universe",
                "semantic_orbit_identity_computed",
                "upstream_validity_receipts_consumed_by_python")) or
            any(kernel[field] is not False for field in (
                "solution_family_exhaustion_computed",
                "solution_set_orbit_partition_computed",
                "global_braiding_enumeration_computed",
                "local_category_algebra_recomputed",
                "unknown_coordinates_selected", "solver_invoked",
                "reference_catalogue_loaded",
                "pairwise_reference_comparison_computed",
                "admission_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel crossed its exact scope")
    for field, minimum in (
            ("scalar_f_coordinate_count", 0),
            ("scalar_r_coordinate_count", 0),
            ("joint_coordinate_count", 0),
            ("scalar_gauge_vertex_count", 0),
            ("f_character_lattice_rank", 0),
            ("joint_character_lattice_rank", 0),
            ("based_ring_automorphism_order", 1)):
        value = kernel[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
            raise CausalSurvivorIdentityDisagreement(
                "survivor identity kernel emitted an invalid exact count")

    payload = logical_r["payload"]
    logical_f = payload["f_logical_presentation"]
    f_payload = logical_f["payload"]
    n_payload = f_payload["n_logical_presentation"]["payload"]
    expected_f_count = f_payload["independent_nonunit_coordinate_count"]
    expected_r_count = payload["independent_nonunit_coordinate_count"]
    if (
            kernel["scalar_f_coordinate_count"] != expected_f_count or
            kernel["scalar_r_coordinate_count"] != expected_r_count or
            kernel["joint_coordinate_count"] !=
                expected_f_count + expected_r_count):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel changed its coordinate universe")

    fusion_parent = kernel["fusion_semantic_parent"]
    subject = kernel["semantic_subject"]
    _observe_kernel_phase(progress, "BASED_RING_IDENTITY", "STARTED")
    try:
        K2.validate_spine_identity(fusion_parent, expected_level="F")
        K2.validate_spine_identity(subject, expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel emitted an invalid SP2 envelope") from exc
    _same_identity(
        K2.expected_f_parent_identity(subject), fusion_parent,
        "survivor SP2 fusion parent",
        error_type=CausalSurvivorIdentityDisagreement)
    based_ring = fusion_parent["payload"]["based_ring_identity"]
    expected_based_ring = K2.mint_based_ring_identity(
        n_payload["basis_labels"], n_payload["unit_label"],
        _sparse_n(n_payload))
    _same_identity(
        based_ring, expected_based_ring, "survivor based ring",
        error_type=CausalSurvivorIdentityDisagreement)
    if kernel["based_ring_automorphism_order"] != based_ring[
            "payload"]["automorphism_order"]:
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity changed the based-ring automorphism census")
    _observe_kernel_phase(progress, "BASED_RING_IDENTITY", "RETURNED")

    _observe_kernel_phase(progress, "CHARACTER_MATRICES", "STARTED")
    fkeys, rkeys, vertices, f_matrix, joint_matrix = (
        SCALAR_IDENTITY.canonical_ring_character_matrices(based_ring))
    if (
            len(fkeys) != expected_f_count or
            len(rkeys) != expected_r_count or
            len(vertices) != kernel["scalar_gauge_vertex_count"]):
        raise CausalSurvivorIdentityDisagreement(
            "Python and Julia survivor coordinate universes disagree")
    _observe_kernel_phase(progress, "CHARACTER_MATRICES", "RETURNED")
    f_signature = fusion_parent["payload"]["canonical_f_orbit_signature"]
    joint_signature = subject["payload"][
        "canonical_joint_fr_orbit_signature"]
    if subject["payload"]["canonical_f_orbit_signature"] != f_signature:
        raise CausalSurvivorIdentityDisagreement(
            "survivor R identity changed its fusion-parent signature")
    _observe_kernel_phase(progress, "F_CHARACTER_LATTICE", "STARTED")
    try:
        f_document = SCALAR_IDENTITY.validate_lattice_signature(
            f_signature, expected_f_count, f_matrix)
    except SCALAR_IDENTITY.CompleteScalarIdentityDisagreement as exc:
        raise CausalSurvivorIdentityDisagreement(str(exc)) from exc
    _observe_kernel_phase(progress, "F_CHARACTER_LATTICE", "RETURNED")
    _observe_kernel_phase(progress, "JOINT_CHARACTER_LATTICE", "STARTED")
    try:
        joint_document = SCALAR_IDENTITY.validate_lattice_signature(
            joint_signature, expected_f_count + expected_r_count, joint_matrix)
    except SCALAR_IDENTITY.CompleteScalarIdentityDisagreement as exc:
        raise CausalSurvivorIdentityDisagreement(str(exc)) from exc
    _observe_kernel_phase(progress, "JOINT_CHARACTER_LATTICE", "RETURNED")
    if (
            len(f_document["saturated_kernel_basis"]) !=
                kernel["f_character_lattice_rank"] or
            len(joint_document["saturated_kernel_basis"]) !=
                kernel["joint_character_lattice_rank"]):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity changed its character-lattice rank")
    _observe_kernel_phase(progress, "BRAIDED_SPINE_IDENTITY", "STARTED")
    expected_subject = K2.mint_spine_identity(
        "R", n_payload["basis_labels"], n_payload["unit_label"],
        _sparse_n(n_payload),
        canonical_f_orbit_signature=f_signature,
        canonical_joint_fr_orbit_signature=joint_signature)
    _same_identity(
        subject, expected_subject, "survivor braided SP2",
        error_type=CausalSurvivorIdentityDisagreement)
    _observe_kernel_phase(progress, "BRAIDED_SPINE_IDENTITY", "RETURNED")
    return kernel


def _result_id(body):
    return "causal-survivor-identity-sha256:" + _sha256(
        b"autoTQFT\0causal-survivor-scalar-identity@v1\0" +
        _canonical_bytes(body))


_FALSE_FIELDS = (
    "independent_identity_replay_consumed",
    "solution_family_exhaustion_authority",
    "global_equivalence_quotient_authority",
    "reference_catalogue_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority",
)
_BATCH_FALSE_FIELDS = (
    *_FALSE_FIELDS,
    "durable_replay_authority", "execution_provenance_authority",
)


def _build_document(fusion, braided, coordinates, kernel):
    if not isinstance(kernel, dict) or set(kernel) != _KERNEL_FIELDS:
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity kernel fields changed")
    body = {
        "authority": AUTHORITY,
        "scope": (
            "one_archive_qualified_complete_multiplicity_free_scalar_"
            "braided_presentation"),
        "fusion_archive_binding": _artifact_binding(fusion),
        "braided_archive_binding": _artifact_binding(braided),
        "logical_n": _copy_exact(coordinates["N"]),
        "logical_f": _copy_exact(coordinates["F"]),
        "logical_r": _copy_exact(coordinates["R"]),
        "implementation": _implementation_binding(),
        "kernel": _copy_exact(kernel),
        "fusion_semantic_parent": _copy_exact(
            kernel["fusion_semantic_parent"]),
        "semantic_subject": _copy_exact(kernel["semantic_subject"]),
        "one_presentation_orbit_identity_established": True,
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "persistent_artifact_emitted": False,
        **{field: False for field in _FALSE_FIELDS},
    }
    return {
        "schema": RESULT_SCHEMA,
        "result_id": _result_id(body),
        "body": body,
    }


def _validate_document(document, *, progress=None):
    if (
            not isinstance(document, dict) or
            set(document) != {"schema", "result_id", "body"} or
            document.get("schema") != RESULT_SCHEMA or
            document["result_id"] != _result_id(document["body"])):
        raise CausalSurvivorIdentityRejected(
            "survivor identity result envelope changed")
    body = document["body"]
    expected_fields = {
        "authority", "scope", "fusion_archive_binding",
        "braided_archive_binding", "logical_n", "logical_f", "logical_r",
        "implementation", "kernel", "fusion_semantic_parent",
        "semantic_subject", "one_presentation_orbit_identity_established",
        "equivalence_ruleset", "persistent_artifact_emitted",
        *_FALSE_FIELDS,
    }
    if (
            not isinstance(body, dict) or set(body) != expected_fields or
            body["authority"] != AUTHORITY or
            body["scope"] !=
                "one_archive_qualified_complete_multiplicity_free_scalar_"
                "braided_presentation" or
            body["one_presentation_orbit_identity_established"] is not True or
            body["equivalence_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            body["persistent_artifact_emitted"] is not False or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalSurvivorIdentityRejected(
            "survivor identity result crossed its authority boundary")
    _validate_recorded_implementation(body["implementation"])
    _validate_kernel(body["kernel"], body["logical_r"], progress=progress)
    try:
        _same_identity(
            body["logical_f"]["payload"]["n_logical_presentation"],
            body["logical_n"], "stored survivor N parent")
        _same_identity(
            body["logical_r"]["payload"]["f_logical_presentation"],
            body["logical_f"], "stored survivor F parent")
    except (KeyError, TypeError) as exc:
        raise CausalSurvivorIdentityRejected(
            "stored survivor logical lineage is incomplete") from exc
    _same_identity(
        body["kernel"]["fusion_semantic_parent"],
        body["fusion_semantic_parent"], "stored fusion SP2")
    _same_identity(
        body["kernel"]["semantic_subject"],
        body["semantic_subject"], "stored braided SP2")
    return document


def _batch_result_id(body):
    return "causal-survivor-identity-batch-sha256:" + _sha256(
        b"autoTQFT\0causal-survivor-scalar-identity-batch@v1\0" +
        _canonical_bytes(body))


def _build_batch_document(occurrence_results, diagnostics):
    occurrence_ids = [
        row["occurrence_id"] for row in occurrence_results]
    occurrence_count = len(occurrence_results)
    body = {
        "authority": BATCH_AUTHORITY,
        "implementation": _implementation_binding(),
        "occurrence_ids": occurrence_ids,
        "occurrence_results": [
            {
                "occurrence_id": row["occurrence_id"],
                "result": _copy_exact(row["result"]),
            }
            for row in occurrence_results],
        "occurrence_count": occurrence_count,
        "exact_n_domain_count": diagnostics["n_domain_count"],
        "kernel_process_launch_count": 1 if occurrence_count else 0,
        "braided_identity_evaluation_count": diagnostics[
            "braided_identity_evaluation_count"],
        "c4_execution_count": 0,
        "c5_execution_count": 0,
        "all_occurrences_reopened_before_kernel_launch": True,
        "all_occurrences_evaluated": True,
        "occurrence_order_preserved": True,
        "mathematical_identity_deduplication_used": False,
        "atomic_full_batch_result": True,
        "diagnostics": _copy_exact(diagnostics),
        "diagnostics_verdict_inert": True,
        "persistent_artifact_emitted": False,
        **{field: False for field in _BATCH_FALSE_FIELDS},
    }
    return {
        "schema": BATCH_RESULT_SCHEMA,
        "batch_id": _batch_result_id(body),
        "body": body,
    }


def _validate_batch_document(document):
    if (
            type(document) is not dict or
            set(document) != {"schema", "batch_id", "body"} or
            document.get("schema") != BATCH_RESULT_SCHEMA or
            document.get("batch_id") != _batch_result_id(
                document.get("body"))):
        raise CausalSurvivorIdentityRejected(
            "survivor identity batch envelope changed")
    body = document["body"]
    expected_fields = {
        "authority", "implementation", "occurrence_ids",
        "occurrence_results", "occurrence_count", "exact_n_domain_count",
        "kernel_process_launch_count",
        "braided_identity_evaluation_count", "c4_execution_count",
        "c5_execution_count",
        "all_occurrences_reopened_before_kernel_launch",
        "all_occurrences_evaluated", "occurrence_order_preserved",
        "mathematical_identity_deduplication_used",
        "atomic_full_batch_result", "diagnostics",
        "diagnostics_verdict_inert", "persistent_artifact_emitted",
        *_BATCH_FALSE_FIELDS,
    }
    if (
            type(body) is not dict or set(body) != expected_fields or
            body["authority"] != BATCH_AUTHORITY or
            type(body["occurrence_ids"]) is not list or
            any(type(value) is not str or not value
                for value in body["occurrence_ids"]) or
            len(set(body["occurrence_ids"])) !=
                len(body["occurrence_ids"]) or
            type(body["occurrence_results"]) is not list or
            type(body["occurrence_count"]) is not int or
            body["occurrence_count"] != len(body["occurrence_ids"]) or
            len(body["occurrence_results"]) != body["occurrence_count"] or
            type(body["exact_n_domain_count"]) is not int or
            body["exact_n_domain_count"] < 0 or
            body["exact_n_domain_count"] > body["occurrence_count"] or
            (body["occurrence_count"] > 0) !=
                (body["exact_n_domain_count"] > 0) or
            type(body["kernel_process_launch_count"]) is not int or
            body["kernel_process_launch_count"] !=
                (1 if body["occurrence_count"] else 0) or
            type(body["braided_identity_evaluation_count"]) is not int or
            body["braided_identity_evaluation_count"] !=
                body["occurrence_count"] or
            type(body["c4_execution_count"]) is not int or
            body["c4_execution_count"] != 0 or
            type(body["c5_execution_count"]) is not int or
            body["c5_execution_count"] != 0 or
            any(body[field] is not True for field in (
                "all_occurrences_reopened_before_kernel_launch",
                "all_occurrences_evaluated", "occurrence_order_preserved",
                "atomic_full_batch_result", "diagnostics_verdict_inert")) or
            body["mathematical_identity_deduplication_used"] is not False or
            body["persistent_artifact_emitted"] is not False or
            any(body[field] is not False for field in _BATCH_FALSE_FIELDS)):
        raise CausalSurvivorIdentityRejected(
            "survivor identity batch crossed its exact scope")
    _validate_recorded_implementation(body["implementation"])
    expected_diagnostics = _expected_batch_diagnostics(
        body["occurrence_count"], body["exact_n_domain_count"])
    if (
            type(body["diagnostics"]) is not dict or
            set(body["diagnostics"]) != set(expected_diagnostics) or
            any(type(body["diagnostics"][field]) is not int for field in (
                "n_domain_count", "orbit_context_construction_count",
                "braided_identity_evaluation_count")) or
            any(body["diagnostics"][field] is not
                expected_diagnostics[field] for field in (
                    "one_process_for_complete_batch",
                    "n_context_reused_within_group",
                    "local_category_algebra_recomputed",
                    "pairwise_comparison_computed", "catalogue_loaded")) or
            body["diagnostics"] != expected_diagnostics):
        raise CausalSurvivorIdentityRejected(
            "survivor identity batch diagnostics changed its topology")
    total = body["occurrence_count"]
    for ordinal, (occurrence_id, row) in enumerate(zip(
            body["occurrence_ids"], body["occurrence_results"]), 1):
        if (
                type(row) is not dict or
                set(row) != {"occurrence_id", "result"} or
                row["occurrence_id"] != occurrence_id):
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch occurrence order changed")
        _emit_kernel_validation_progress(occurrence_id, ordinal, total, "STARTED")
        try:
            _validate_document(
                row["result"],
                progress=lambda phase, state: _emit_kernel_validation_phase(
                    occurrence_id, ordinal, total, phase, state))
            if row["result"]["body"]["implementation"] != body["implementation"]:
                raise CausalSurvivorIdentityRejected("batch occurrence implementation differs")
        except Exception:
            _emit_kernel_validation_progress(occurrence_id, ordinal, total, "FAILED")
            raise
        _emit_kernel_validation_progress(occurrence_id, ordinal, total, "RETURNED")
    return document


class CausalSurvivorIdentityResult:
    """Non-persistable handle to one exact survivor identity computation."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise CausalSurvivorIdentityRejected(
                "survivor identity result lacks its exact factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("survivor identity results are immutable")

    def __reduce__(self):
        raise TypeError("survivor identity results are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("survivor identity results are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def semantic_subject(self):
        return self.document["body"]["semantic_subject"]

    @property
    def one_presentation_orbit_identity_established(self):
        return True

    @property
    def novelty_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def product_authority(self):
        return False


_FACTORY_TOKEN = object()
_BATCH_FACTORY_TOKEN = object()


class CausalSurvivorIdentityBatchResult:
    """Non-persistable ordered handle to one atomic identity batch."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _BATCH_FACTORY_TOKEN:
            raise CausalSurvivorIdentityRejected(
                "survivor identity batch lacks its exact factory")
        object.__setattr__(self, "_raw", _canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("survivor identity batches are immutable")

    def __reduce__(self):
        raise TypeError("survivor identity batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("survivor identity batches are process-local")

    @property
    def document(self):
        return CI.loads_exact_json(self._raw.decode("utf-8"))

    @property
    def occurrence_ids(self):
        return tuple(self.document["body"]["occurrence_ids"])

    @property
    def results(self):
        return tuple(
            CausalSurvivorIdentityResult(
                row["result"], _factory_token=_FACTORY_TOKEN)
            for row in self.document["body"]["occurrence_results"])

    @property
    def diagnostics(self):
        return self.document["body"]["diagnostics"]

    @property
    def novelty_authority(self):
        return False

    @property
    def admission_authority(self):
        return False

    @property
    def product_authority(self):
        return False


def resolve_braided_survivor_identity(
        fusion_verification, braided_verification, *, environment=None):
    """Compute one SP2 identity without rerunning local category algebra."""
    fusion, braided, _fusion_coordinates, coordinates = _reopen_pair(
        fusion_verification, braided_verification)
    kernels, _diagnostics = _run_kernel_batch([{
        "occurrence_id": "survivor",
        "braided_raw": braided["proposal_raw"],
        "coordinates": coordinates,
    }], environment)
    if type(kernels) is not list or len(kernels) != 1:
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity lost its evaluated occurrence")
    document = _build_document(fusion, braided, coordinates, kernels[0])
    _validate_document(document)
    return CausalSurvivorIdentityResult(
        document, _factory_token=_FACTORY_TOKEN)


def resolve_braided_survivor_identity_batch(
        occurrences, *, environment=None):
    """Compute every ordered R-SP2 occurrence in at most one Julia process."""
    prepared = _reopen_batch_occurrences(occurrences)
    if prepared:
        kernels, diagnostics = _run_kernel_batch(prepared, environment)
    else:
        kernels = []
        diagnostics = _expected_batch_diagnostics(0, 0)
    if type(kernels) is not list or len(kernels) != len(prepared):
        raise CausalSurvivorIdentityDisagreement(
            "survivor identity batch lost an evaluated occurrence")
    occurrence_results = []
    for occurrence, kernel in zip(prepared, kernels):
        document = _build_document(
            occurrence["fusion"], occurrence["braided"],
            occurrence["coordinates"], kernel)
        occurrence_results.append({
            "occurrence_id": occurrence["occurrence_id"],
            "result": document,
        })
    document = _build_batch_document(occurrence_results, diagnostics)
    _validate_batch_document(document)
    return CausalSurvivorIdentityBatchResult(
        document, _factory_token=_BATCH_FACTORY_TOKEN)


def validate_immediate_result(result):
    """Validate one live result without a second identity-kernel execution."""
    if type(result) is not CausalSurvivorIdentityResult:
        raise CausalSurvivorIdentityRejected(
            "immediate survivor identity validation requires its live handle")
    document = result.document
    if document["body"]["implementation"] != _implementation_binding():
        raise CausalSurvivorIdentityRejected("fresh identity implementation changed")
    return _validate_document(document)


def validate_immediate_batch_result(result):
    """Validate one live atomic batch without a second Julia execution."""
    if type(result) is not CausalSurvivorIdentityBatchResult:
        raise CausalSurvivorIdentityRejected(
            "immediate survivor identity batch validation requires its live "
            "handle")
    document = result.document
    if document["body"]["implementation"] != _implementation_binding():
        raise CausalSurvivorIdentityRejected("fresh identity batch implementation changed")
    return _validate_batch_document(document)
