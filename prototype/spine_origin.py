"""Proposal-only typed origin validation for collision-safe product spines.

This module implements the origin seam described by proposed ADR 0023.  It
does not release a product rule and it never writes ``kb/``.

Category-coordinate origin is accepted only when a canonical L0 replay
artifact contains the exact based ring, reproduces all release-grade
exhaustion fields, and is authorized by the released replay validator.
Symmetry-coordinate origin is accepted only through an explicit validator
for a released construction ruleset.  The product writer also supplies the
single frozen category-coordinate window; an origin cannot choose a smaller
window to evade an L0 cross-check.  Validator defaults are empty and therefore
fail-closed.
"""

import functools
import hashlib
import json
import os
import re
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import based_ring as VBR


SCHEMA = "spine-origin@v1"
CATEGORY_LANE = "category_coordinate_l0"
SYMMETRY_LANE = "symmetry_coordinate_construction"
CATEGORY_EVIDENCE_SCHEMA = "category-coordinate-l0-origin@v1"
SYMMETRY_EVIDENCE_SCHEMA = "symmetry-coordinate-construction-origin@v1"
FULL_CATEGORY_GRADE = "FULL_CATEGORY_REPLAYED"

L0_REPLAY_SCHEMA = "l0-exhaustion-replay@v1"
L0_ENUMERATOR_RULESET = (
    "enum-multfree@v1-duality-frobenius-associativity-stabilizer")
L0_LEAF_ENCODING = "canonical-exact-json-lines@v1"

FAMILY_MANIFEST_DOMAIN = "autotqft.symmetry.family-manifest@v1"
FAMILY_MEMBER_DOMAIN = "autotqft.symmetry.family-member@v1"
CONSTRUCTION_REPLAY_DOMAIN = (
    "autotqft.symmetry.construction-replay@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_ORIGIN_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "spine_origin_v1_proposal.schema.json")
_L0_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "l0_exhaustion_v1.schema.json")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_SAFE_PATH = re.compile(
    r"^(?!/)(?!.*//)(?!.*(?:^|/)\.{1,2}(?:/|$))"
    r"(?!.*\\)(?!.*\/$)[^\x00]+$")


@functools.lru_cache(maxsize=1)
def _origin_validator():
    return jsonschema.Draft202012Validator(
        json.load(open(_ORIGIN_SCHEMA_PATH, encoding="utf-8")))


@functools.lru_cache(maxsize=1)
def _l0_validator():
    return jsonschema.Draft202012Validator(
        json.load(open(_L0_SCHEMA_PATH, encoding="utf-8")))


def artifact_loader_from_root(root):
    """Return a traversal-safe byte loader relative to one evidence root."""
    root = os.path.realpath(os.path.abspath(root))

    def load(relative):
        if (
                not isinstance(relative, str) or
                not _SAFE_PATH.fullmatch(relative)):
            raise ValueError("origin artifact path is not portable")
        path = os.path.realpath(
            os.path.join(root, *relative.split("/")))
        if os.path.commonpath([root, path]) != root:
            raise ValueError("origin artifact escapes its evidence root")
        if not os.path.isfile(path):
            raise ValueError("origin artifact is absent")
        with open(path, "rb") as handle:
            return handle.read()

    return load


def _artifact_path_under_root(root, relative):
    if (
            not isinstance(relative, str) or
            not _SAFE_PATH.fullmatch(relative)):
        raise ValueError("origin artifact path is not portable")
    root = os.path.realpath(os.path.abspath(root))
    path = os.path.realpath(
        os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, path]) != root:
        raise ValueError("origin artifact escapes its evidence root")
    return path


def _default_command_runner(command):
    return subprocess.run(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False)


def _l0_replay_validator_from_julia(
        *, evidence_root, julia_executable, julia_project,
        campaign_script, command_runner):
    root = os.path.realpath(os.path.abspath(evidence_root))
    julia = os.path.realpath(os.path.abspath(julia_executable))
    project = os.path.realpath(os.path.abspath(julia_project))
    script = os.path.realpath(os.path.abspath(campaign_script))
    if (
            not os.path.isdir(root) or
            not os.path.isfile(julia) or
            not os.path.isdir(project) or
            not os.path.isfile(script)):
        raise ValueError(
            "released L0 replay runtime is unavailable")
    if not callable(command_runner):
        raise ValueError("released L0 command runner is invalid")

    def validate(*, replay_binding, replay_bytes, replay):
        relative = replay_binding["artifact"]
        if os.path.basename(relative) != "replay.json":
            raise ValueError(
                "authorized L0 replay must use campaign-root replay.json")
        persisted = _artifact_path_under_root(root, relative)
        if not os.path.isfile(persisted):
            raise ValueError(
                "released L0 replay runtime sees different persisted bytes")
        with open(persisted, "rb") as handle:
            persisted_bytes = handle.read()
        if persisted_bytes != replay_bytes:
            raise ValueError(
                "released L0 replay runtime sees different persisted bytes")
        campaign_root = os.path.dirname(persisted)
        if not os.path.isfile(os.path.join(campaign_root, "plan.json")):
            raise ValueError(
                "released L0 replay campaign lacks plan.json")
        with tempfile.TemporaryDirectory(
                prefix="autotqft-l0-replay-") as temporary:
            output = os.path.join(temporary, "replay.json")
            command = [
                julia,
                "--project=" + project,
                script,
                "replay",
                campaign_root,
                output,
            ]
            completed = command_runner(command)
            if (
                    not hasattr(completed, "returncode") or
                    completed.returncode != 0):
                raise ValueError(
                    "released L0 fresh reexecution failed")
            if not os.path.isfile(output):
                raise ValueError(
                    "released L0 fresh reexecution changed replay bytes")
            with open(output, "rb") as handle:
                reproduced = handle.read()
            if reproduced != replay_bytes:
                raise ValueError(
                    "released L0 fresh reexecution changed replay bytes")
        return {
            "claim_grade": "REPLAYED_EXHAUSTION",
            "replay_sha256":
                hashlib.sha256(replay_bytes).hexdigest(),
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
        }

    return validate


def released_l0_replay_validator_from_julia(
        *, evidence_root, julia_executable, julia_project,
        campaign_script):
    """Build the fixed fresh-reexecution validator for category origins.

    Runtime paths are machine-local inputs, never persisted in an origin.  The
    committed Julia campaign command validates the clean code snapshot,
    rebuilds the deterministic plan, reruns every subtree, and writes a fresh
    canonical replay into a temporary location.  Authority is granted only
    when those bytes equal the origin-bound replay exactly.
    """
    return _l0_replay_validator_from_julia(
        evidence_root=evidence_root,
        julia_executable=julia_executable,
        julia_project=julia_project,
        campaign_script=campaign_script,
        command_runner=_default_command_runner)


def _artifact_bytes(binding, artifact_loader):
    if artifact_loader is None:
        raise ValueError(
            "typed spine origin requires an artifact loader")
    if (
            not isinstance(binding, dict) or
            not {"artifact", "sha256"} <= set(binding) or
            not isinstance(binding["artifact"], str) or
            not _SAFE_PATH.fullmatch(binding["artifact"]) or
            not isinstance(binding["sha256"], str) or
            not _SHA256.fullmatch(binding["sha256"])):
        raise ValueError("origin artifact binding is invalid")
    raw = artifact_loader(binding["artifact"])
    if not isinstance(raw, bytes):
        raise ValueError("origin artifact loader must return bytes")
    if hashlib.sha256(raw).hexdigest() != binding["sha256"]:
        raise ValueError("origin artifact digest mismatch")
    return raw


def _canonical_document(binding, artifact_loader):
    raw = _artifact_bytes(binding, artifact_loader)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("origin artifact is not UTF-8") from exc
    document = CI.loads_exact_json(text)
    if CI.canonical_bytes(document) != raw:
        raise ValueError("origin artifact bytes are not canonical exact JSON")
    return document, raw


def _leaf_list_digest(leaves):
    return hashlib.sha256(b"\n".join(
        CI.canonical_bytes(leaf) for leaf in leaves)).hexdigest()


def _leaf_sort_key(leaf):
    return (
        leaf["pair_count"],
        tuple(leaf["canonical_cellvec"]),
    )


def based_ring_spec_from_l0_leaf(leaf):
    """Decode one persisted L0 leaf into the shared based-ring spec.

    L0 uses one-based integer dual labels and compact positive ``N`` rows.
    Downstream obstruction, identity, and category routes consume the common
    ``BasedRingPresentationSpec@v1`` form.  Keep that conversion here so a
    candidate lane cannot silently acquire a second convention bridge.
    """
    if not isinstance(leaf, dict) or set(leaf) != {
            "schema", "rank", "dual", "aut_order", "pair_count",
            "canonical_cellvec", "N"}:
        raise ValueError("L0 accepted ring has an invalid field set")
    rank = leaf["rank"]
    if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
        raise ValueError("L0 accepted ring has an invalid rank")
    labels = [str(index) for index in range(1, rank + 1)]
    dual_values = leaf["dual"]
    canonical_cell_vector = leaf["canonical_cellvec"]
    fusion_rows = leaf["N"]
    if (
            leaf["schema"] != "l0-accepted-ring@v1" or
            not isinstance(dual_values, list) or
            len(dual_values) != rank or
            any(
                isinstance(value, bool) or not isinstance(value, int) or
                value < 1 or value > rank
                for value in dual_values) or
            not isinstance(canonical_cell_vector, list) or
            len(canonical_cell_vector) != (rank - 1) ** 3 or
            any(
                isinstance(value, bool) or not isinstance(value, int) or
                value not in (0, 1)
                for value in canonical_cell_vector) or
            not isinstance(fusion_rows, list) or
            any(
                not isinstance(row, list) or len(row) != 4 or
                any(label not in labels for label in row[:3]) or
                isinstance(row[3], bool) or row[3] != 1
                for row in fusion_rows) or
            isinstance(leaf["aut_order"], bool) or
            not isinstance(leaf["aut_order"], int) or
            leaf["aut_order"] < 1 or
            isinstance(leaf["pair_count"], bool) or
            not isinstance(leaf["pair_count"], int) or
            leaf["pair_count"] < 0):
        raise ValueError("L0 accepted ring has inconsistent rank metadata")
    dual = {
        label: str(dual_values[index])
        for index, label in enumerate(labels)
    }
    spec = {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version":
            "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "1",
        "dual": dual,
        "fusion_coefficients": [
            {"a": row[0], "b": row[1], "c": row[2], "n": row[3]}
            for row in fusion_rows
        ],
    }
    verdict = VBR.check(spec)
    if verdict["outcome"] != VBR.PROVED:
        raise ValueError(
            "L0 accepted ring fails independent exact based-ring replay")
    return spec


def _leaf_based_ring_identity(
        leaf, mint_based_ring_identity, validate_based_ring_identity):
    spec = based_ring_spec_from_l0_leaf(leaf)
    rank = leaf["rank"]
    labels = spec["basis_labels"]
    identity = mint_based_ring_identity(labels, "1", leaf["N"])
    validate_based_ring_identity(identity)
    payload = identity["payload"]
    if (
            payload["rank"] != rank or
            payload["dual_pair_count"] != leaf["pair_count"] or
            payload["canonical_cell_vector"] !=
                leaf["canonical_cellvec"] or
            payload["automorphism_order"] != leaf["aut_order"] or
            payload["N"] != leaf["N"]):
        raise ValueError(
            "L0 leaf and canonical based-ring identity disagree")
    return identity


def validate_l0_replay(
        document, mint_based_ring_identity, validate_based_ring_identity):
    """Validate the complete persisted replay and return leaf identities."""
    _l0_validator().validate(document)
    if document["schema"] != L0_REPLAY_SCHEMA:
        raise ValueError("origin does not reference an L0 replay")
    rings = document["rings"]
    if (
            document["accepted_ring_count"] != len(rings) or
            document["accepted_ring_encoding"] != L0_LEAF_ENCODING or
            document["accepted_ring_list_sha256"] !=
                _leaf_list_digest(rings) or
            rings != sorted(rings, key=_leaf_sort_key) or
            any(
                leaf["rank"] != document["rank"]
                for leaf in rings)):
        raise ValueError("L0 replay accepted-ring union is inconsistent")
    identities = [
        _leaf_based_ring_identity(
            leaf,
            mint_based_ring_identity,
            validate_based_ring_identity)
        for leaf in rings
    ]
    if len({identity["id"] for identity in identities}) != len(identities):
        raise ValueError("L0 replay repeats one based-ring identity")
    return identities


def category_origin_for_replay(
        replay_artifact, replay_bytes, replay, accepted_ring_index,
        mint_based_ring_identity, validate_based_ring_identity):
    """Build a category-coordinate origin after validating its exact replay."""
    if (
            not isinstance(replay_bytes, bytes) or
            CI.canonical_bytes(replay) != replay_bytes):
        raise ValueError("L0 replay input is not canonical exact JSON bytes")
    identities = validate_l0_replay(
        replay, mint_based_ring_identity, validate_based_ring_identity)
    if (
            not isinstance(accepted_ring_index, int) or
            isinstance(accepted_ring_index, bool) or
            not 1 <= accepted_ring_index <= len(identities)):
        raise ValueError("L0 accepted-ring index is out of range")
    leaf = replay["rings"][accepted_ring_index - 1]
    identity = identities[accepted_ring_index - 1]
    origin = {
        "schema": SCHEMA,
        "lane": CATEGORY_LANE,
        "based_ring_identity_id": identity["id"],
        "evidence": {
            "schema": CATEGORY_EVIDENCE_SCHEMA,
            "replay": {
                "artifact": replay_artifact,
                "sha256": hashlib.sha256(replay_bytes).hexdigest(),
            },
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "code_snapshot": replay["code_snapshot"],
            "enumerator_ruleset": replay["enumerator_ruleset"],
            "categorical_rank": replay["rank"],
            "fusion_multiplicity_window_max":
                replay["fusion_multiplicity_window_max"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
            "accepted_ring_index": accepted_ring_index,
            "accepted_ring_sha256":
                hashlib.sha256(CI.canonical_bytes(leaf)).hexdigest(),
        },
    }
    _origin_validator().validate(origin)
    return origin


def _validate_category_origin(
        origin, expected_based_ring_identity, artifact_loader,
        l0_replay_validator, released_l0_window,
        mint_based_ring_identity, validate_based_ring_identity):
    evidence = origin["evidence"]
    if os.path.basename(
            evidence["replay"]["artifact"]) != "replay.json":
        raise ValueError(
            "category origin must bind campaign-root replay.json")
    replay, raw = _canonical_document(
        evidence["replay"], artifact_loader)
    identities = validate_l0_replay(
        replay, mint_based_ring_identity, validate_based_ring_identity)
    comparisons = {
        "plan_id": replay["plan_id"],
        "plan_sha256": replay["plan_sha256"],
        "code_snapshot": replay["code_snapshot"],
        "enumerator_ruleset": replay["enumerator_ruleset"],
        "categorical_rank": replay["rank"],
        "fusion_multiplicity_window_max":
            replay["fusion_multiplicity_window_max"],
        "accepted_ring_list_sha256":
            replay["accepted_ring_list_sha256"],
    }
    if any(evidence[field] != value for field, value in comparisons.items()):
        raise ValueError("category origin does not bind its L0 replay")
    if (
            replay["rank"] >
                released_l0_window["categorical_rank_window_max"] or
            replay["fusion_multiplicity_window_max"] !=
                released_l0_window["fusion_multiplicity_window_max"]):
        raise ValueError(
            "category origin is outside the released L0 window")
    if l0_replay_validator is None:
        raise ValueError(
            "category origin has no released L0 replay validator")
    attestation = l0_replay_validator(
        replay_binding=evidence["replay"],
        replay_bytes=raw,
        replay=replay)
    expected_attestation = {
        "claim_grade": "REPLAYED_EXHAUSTION",
        "replay_sha256": hashlib.sha256(raw).hexdigest(),
        "plan_id": replay["plan_id"],
        "plan_sha256": replay["plan_sha256"],
        "accepted_ring_list_sha256":
            replay["accepted_ring_list_sha256"],
    }
    if attestation != expected_attestation:
        raise ValueError(
            "released L0 replay validator did not authorize exact evidence")
    index = evidence["accepted_ring_index"]
    if not 1 <= index <= len(identities):
        raise ValueError("category origin L0 leaf index is out of range")
    leaf = replay["rings"][index - 1]
    if evidence["accepted_ring_sha256"] != hashlib.sha256(
            CI.canonical_bytes(leaf)).hexdigest():
        raise ValueError("category origin L0 leaf digest mismatch")
    actual = identities[index - 1]
    if not CI.compare_identity_for_write(
            expected_based_ring_identity, actual):
        raise ValueError(
            "category origin resolves to a different based ring")
    if origin["based_ring_identity_id"] != actual["id"]:
        raise ValueError("category origin based-ring address mismatch")
    return origin


def _validate_identity_artifact(
        binding, artifact_loader, expected_namespace, expected_domain):
    if not isinstance(binding, dict) or set(binding) != {
            "artifact", "sha256", "canonical_identity"}:
        raise ValueError("symmetry origin identity artifact is malformed")
    document, raw = _canonical_document(binding, artifact_loader)
    identity = binding["canonical_identity"]
    CI.validate_identity(
        identity,
        expected_namespace=expected_namespace,
        expected_domain=expected_domain)
    if document != identity or raw != CI.canonical_bytes(identity):
        raise ValueError(
            "symmetry origin artifact does not equal its canonical identity")
    return identity


def _based_ring_observed_coordinates(identity):
    payload = identity["payload"]
    return (
        payload["rank"],
        max(row[3] for row in payload["N"]),
    )


def _validate_released_window(window):
    if (
            not isinstance(window, dict) or
            set(window) != {
                "categorical_rank_window_max",
                "fusion_multiplicity_window_max",
            } or
            not isinstance(
                window["categorical_rank_window_max"], int) or
            isinstance(
                window["categorical_rank_window_max"], bool) or
            window["categorical_rank_window_max"] < 1 or
            not isinstance(
                window["fusion_multiplicity_window_max"], int) or
            isinstance(
                window["fusion_multiplicity_window_max"], bool) or
            window["fusion_multiplicity_window_max"] < 1):
        raise ValueError(
            "released category-coordinate window is invalid")
    return window


def _validate_l0_crosscheck(
        crosscheck, expected_based_ring_identity, artifact_loader,
        l0_replay_validator, released_l0_window, symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity):
    window = crosscheck["declared_window"]
    if window != released_l0_window:
        raise ValueError(
            "symmetry origin does not use the released L0 window")
    rank, multiplicity = _based_ring_observed_coordinates(
        expected_based_ring_identity)
    outside = []
    if rank > window["categorical_rank_window_max"]:
        outside.append("categorical_rank")
    if multiplicity > window["fusion_multiplicity_window_max"]:
        outside.append("fusion_multiplicity")
    if crosscheck["state"] == "OUTSIDE_DECLARED_L0_WINDOW":
        if (
                not outside or
                crosscheck["observed_categorical_rank"] != rank or
                crosscheck["observed_fusion_multiplicity_max"] !=
                    multiplicity or
                crosscheck["outside_coordinates"] != outside):
            raise ValueError(
                "symmetry origin falsely claims to be outside the L0 window")
        return
    if crosscheck["state"] != "MATCHED_REPLAYED_L0" or outside:
        raise ValueError(
            "in-window symmetry origin lacks its required L0 match")
    category_origin = crosscheck["category_origin"]
    _validate_origin(
        category_origin,
        expected_based_ring_identity,
        artifact_loader,
        l0_replay_validator,
        released_l0_window,
        symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity)
    if (
            category_origin["evidence"][
                "fusion_multiplicity_window_max"] !=
            window["fusion_multiplicity_window_max"]):
        raise ValueError(
            "symmetry origin L0 match uses a different multiplicity window")


def _validate_symmetry_origin(
        origin, expected_based_ring_identity, artifact_loader,
        l0_replay_validator, released_l0_window, symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity):
    evidence = origin["evidence"]
    ruleset = evidence["construction_ruleset"]
    validator = (symmetry_validators or {}).get(ruleset)
    if validator is None:
        raise ValueError(
            "symmetry construction ruleset has no released validator")
    artifacts = {
        "family_manifest": _validate_identity_artifact(
            evidence["family_manifest"],
            artifact_loader,
            "FM",
            FAMILY_MANIFEST_DOMAIN),
        "family_member": _validate_identity_artifact(
            evidence["family_member"],
            artifact_loader,
            "FPM",
            FAMILY_MEMBER_DOMAIN),
        "construction_replay": _validate_identity_artifact(
            evidence["construction_replay"],
            artifact_loader,
            "CR",
            CONSTRUCTION_REPLAY_DOMAIN),
    }
    result = validator(
        evidence=evidence,
        artifacts=artifacts,
        expected_based_ring_identity=expected_based_ring_identity)
    if (
            not isinstance(result, dict) or
            set(result) != {"admission_grade", "based_ring_identity"} or
            result["admission_grade"] != FULL_CATEGORY_GRADE):
        raise ValueError(
            "symmetry construction validator returned invalid authority")
    validate_based_ring_identity(result["based_ring_identity"])
    if not CI.compare_identity_for_write(
            expected_based_ring_identity,
            result["based_ring_identity"]):
        raise ValueError(
            "symmetry construction resolves to a different based ring")
    if origin["based_ring_identity_id"] != expected_based_ring_identity["id"]:
        raise ValueError("symmetry origin based-ring address mismatch")
    _validate_l0_crosscheck(
        evidence["l0_crosscheck"],
        expected_based_ring_identity,
        artifact_loader,
        l0_replay_validator,
        released_l0_window,
        symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity)
    return origin


def _validate_origin(
        origin, expected_based_ring_identity, artifact_loader,
        l0_replay_validator, released_l0_window, symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity):
    _origin_validator().validate(origin)
    validate_based_ring_identity(expected_based_ring_identity)
    if (
            origin["based_ring_identity_id"] !=
            expected_based_ring_identity["id"]):
        raise ValueError("spine origin addresses a different based ring")
    lane = origin["lane"]
    if lane == CATEGORY_LANE:
        return _validate_category_origin(
            origin,
            expected_based_ring_identity,
            artifact_loader,
            l0_replay_validator,
            released_l0_window,
            mint_based_ring_identity,
            validate_based_ring_identity)
    if lane == SYMMETRY_LANE:
        return _validate_symmetry_origin(
            origin,
            expected_based_ring_identity,
            artifact_loader,
            l0_replay_validator,
            released_l0_window,
            symmetry_validators,
            mint_based_ring_identity,
            validate_based_ring_identity)
    raise ValueError("unsupported typed spine origin lane")


def validate_spine_origin(
        origin, expected_based_ring_identity, *,
        artifact_loader, l0_replay_validator, released_l0_window,
        symmetry_validators,
        mint_based_ring_identity, validate_based_ring_identity):
    """Validate one typed origin against the spine's exact based-ring ID."""
    released_l0_window = _validate_released_window(
        released_l0_window)
    result = _validate_origin(
        origin,
        expected_based_ring_identity,
        artifact_loader,
        l0_replay_validator,
        released_l0_window,
        symmetry_validators,
        mint_based_ring_identity,
        validate_based_ring_identity)
    CI.canonical_bytes(result)
    return result
