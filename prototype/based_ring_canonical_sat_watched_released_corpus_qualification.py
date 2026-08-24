#!/usr/bin/env python3
"""Claim-scoped released-corpus qualification for watched DRUP replay.

The explicit full path consumes every ring in the released multiplicity-free
rank-one-through-seven L0 window.  For each of the 115 source-ordered rings it
constructs one existing proposal certificate and its four physical blobs,
then sends those exact bytes through the compatibility four-check validator
and the unactivated watched-only two-check validator.  Both outputs must equal
the released canonical payload exactly.

This is a non-default development qualification harness.  It does not switch
the Kac production route, invoke Julia, read a knowledge base or external
database, or persist an independently replayable result.  Its resource data
and compact stdout digest are observations only.  The explicit
``--run-full-released-corpus-qualification`` flag and a clean exact committed
checkout are required.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
from typing import Any, Mapping

import based_ring_canonical_sat as SAT
import based_ring_canonical_sat_watched_qualification_test as FAST
import canonical_identity as CI


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
RINGS_ROOT = REPO / "rings"
_FROZEN_REPO = REPO
_FROZEN_RINGS_ROOT = RINGS_ROOT
CANON_MANIFEST_PATH = RINGS_ROOT / "category_l0_canon_v1.json"
RELEASE_PATH = RINGS_ROOT / (
    "category_l0_multfree_ranks_1_7_release_v1.json")
_FROZEN_CANON_MANIFEST_PATH = CANON_MANIFEST_PATH.resolve()
_FROZEN_RELEASE_PATH = RELEASE_PATH.resolve()
_FROZEN_RELEASE_PATHS = tuple(
    (_FROZEN_RINGS_ROOT / ("rings_rank%d.json" % rank)).resolve()
    for rank in range(1, 8))

RESULT_SCHEMA = (
    "based-ring-watched-released-corpus-qualification-observation@v1")
PROJECTION_SCHEMA = (
    "based-ring-watched-released-corpus-qualification-projection@v1")
OBSERVATION_AUTHORITY = (
    "claim_scoped_development_observation_only_no_durable_replay_"
    "production_switch_category_identity_equivalence_reproduction_"
    "admission_release_writer_product_or_scientific_authority")

EXPECTED_RANK_COUNTS = (1, 2, 4, 10, 16, 39, 43)
EXPECTED_RECORD_COUNT = 115
EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT = 375
EXPECTED_COMPATIBILITY_PROOF_CHECK_COUNT = 460
EXPECTED_WATCHED_PROOF_CHECK_COUNT = 230
EXPECTED_RELEASE_SHA256 = (
    "daf01d52c3caf7fc4ec7b044f334760c19ef019570285ea6da5a2acf35affa38")
EXPECTED_RELEASE_MANIFEST_SHA256 = (
    "2a4917356a19d90ff00b7d0dc98777ef99fbf052facebd163fedd20d6b7e1d2b")
EXPECTED_CANON_MANIFEST_SHA256 = (
    "045e3d1b1721425fabea3dfbd2d5895bd3e394bb85c52f49e6fbfe21580f70b4")
EXPECTED_RANK_FILE_SHA256 = (
    "6df92c6a8052779d68e3f4026d2c8d5aa2060a81bc179affb9954c2c7bcebf3e",
    "c8d96f771990f47a93dee9233075f9104da4c2cbf19740588608d518fd31c96e",
    "1007b42f72a71f4a61b2e179c8f04d65af6983a0b15a506f6d25353e4ea07f14",
    "ededebea794358f360aa9498e17f67c4cfd45a2801db5a906508d7fe48cfde51",
    "e63e9bc28eac90c58cbfb66b6bc16a97876845d7c38db6c0ad8ccf2b13109af7",
    "82fc3850a1a6f57644f7a0147e5a0b810cf819c54cc346257090ebaa9f32cd51",
    "be29f5090dea5e5b29a58690c3566f43ab6ac890b3bca53aa9e351868d8a99e6",
)
EXPECTED_BLOB_NAMES = (
    "lex-minimality.cnf",
    "lex-minimality.drup",
    "minimizer-completeness.cnf",
    "minimizer-completeness.drup",
)
AUTHORITY_FIELDS = (
    "durable_replay_authority",
    "execution_provenance_authority",
    "production_switch_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "external_database_reproduction_authority",
    "full_benchmark_completion_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "scientific_milestone_authority",
)
RUNTIME_ENVIRONMENT_KEY = "AUTOTQFT_PYTHON"
_FROZEN_BASED_RING_KEY_SCHEMA = SAT.BASED_RING_KEY_SCHEMA
_FROZEN_RULESET = SAT.RULESET
_FROZEN_EXPECTED_RANK_COUNTS = EXPECTED_RANK_COUNTS
_FROZEN_EXPECTED_RECORD_COUNT = EXPECTED_RECORD_COUNT
_FROZEN_EXPECTED_PRIMARY_CHOICES = EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT
_FROZEN_EXPECTED_COMPATIBILITY_CHECKS = (
    EXPECTED_COMPATIBILITY_PROOF_CHECK_COUNT)
_FROZEN_EXPECTED_WATCHED_CHECKS = EXPECTED_WATCHED_PROOF_CHECK_COUNT
_FROZEN_AUTHORITY_FIELDS = AUTHORITY_FIELDS
_FROZEN_EXPECTED_CANON_MANIFEST_SHA256 = EXPECTED_CANON_MANIFEST_SHA256
_FROZEN_EXPECTED_RANK_FILE_SHA256 = EXPECTED_RANK_FILE_SHA256


class WatchedReleasedCorpusQualificationRejected(RuntimeError):
    """The qualification crossed its frozen scientific or run boundary."""


def _reject(message: str) -> None:
    raise WatchedReleasedCorpusQualificationRejected(message)


def _sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _sha256_document(document: Any) -> str:
    return _sha256_bytes(_PRODUCTION_CANONICAL_BYTES(document))


def _git(arguments: list[str], repo: str) -> str:
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        check=False)
    if completed.returncode:
        _reject("released-corpus qualification could not inspect Git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo: str) -> tuple[str, str]:
    if type(repo) is not str or not repo:
        _reject("released-corpus qualification repository is absent")
    requested = os.path.realpath(repo)
    imported = os.path.realpath(_FROZEN_REPO)
    if (
            requested != imported or
            os.path.realpath(os.getcwd()) != imported or
            os.path.realpath(_PRODUCTION_GIT(
                ["rev-parse", "--show-toplevel"], imported))
                != imported):
        _reject("requested, imported, and working repository roots disagree")
    commit = _PRODUCTION_GIT(["rev-parse", "HEAD"], imported)
    if (
            len(commit) != 40 or
            any(character not in "0123456789abcdef" for character in commit) or
            _PRODUCTION_GIT(
                ["status", "--porcelain=v1", "--untracked-files=all"],
                imported)):
        _reject("qualification requires a clean exact committed checkout")
    return imported, commit


def _require_same_clean_commit(repo: str, commit: str) -> None:
    observed_repo, observed_commit = _require_clean_exact_commit(repo)
    if observed_repo != repo or observed_commit != commit:
        _reject("qualification checkout changed during execution")


def _runtime_fingerprint(executable: str) -> str:
    try:
        executable_raw = Path(executable).read_bytes()
    except OSError as exc:
        raise WatchedReleasedCorpusQualificationRejected(
            "configured Python runtime bytes are unavailable") from exc
    body = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": _PRODUCTION_SHA256_BYTES(executable_raw),
    }
    return _PRODUCTION_SHA256_DOCUMENT(body)


def _module_file_bindings(repo: str) -> list[dict[str, Any]]:
    paths = (
        Path(__file__).resolve(),
        Path(SAT.__file__).resolve(),
        Path(FAST.__file__).resolve(),
        Path(CI.__file__).resolve(),
    )
    expected = (
        "prototype/" + Path(__file__).name,
        "prototype/based_ring_canonical_sat.py",
        "prototype/based_ring_canonical_sat_watched_qualification_test.py",
        "prototype/canonical_identity.py",
    )
    rows = []
    for path, relative in zip(paths, expected):
        expected_path = Path(repo, relative).resolve()
        if path != expected_path or not path.is_file():
            _reject("qualification imported code outside the exact repository")
        raw = path.read_bytes()
        rows.append({
            "path": relative,
            "sha256": _PRODUCTION_SHA256_BYTES(raw),
            "byte_count": len(raw),
        })
    return rows


def _require_execution_binding(
        repo: str, environment: Mapping[str, str]) -> dict[str, Any]:
    bound_repo, commit = _PRODUCTION_REQUIRE_CLEAN_COMMIT(repo)
    configured = environment.get(RUNTIME_ENVIRONMENT_KEY, "")
    try:
        same_runtime = os.path.samefile(configured, sys.executable)
    except (OSError, TypeError, ValueError):
        same_runtime = False
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:2] != (3, 12) or
            sys.flags.optimize != 0 or
            type(configured) is not str or not configured or
            not same_runtime):
        _reject("qualification requires the configured exact CPython 3.12")
    module_files = _PRODUCTION_MODULE_FILE_BINDINGS(bound_repo)
    return {
        "repository_root": bound_repo,
        "commit": commit,
        "runtime_fingerprint_sha256":
            _PRODUCTION_RUNTIME_FINGERPRINT(sys.executable),
        "module_files": module_files,
        "module_files_sha256": _PRODUCTION_SHA256_DOCUMENT(module_files),
    }


def _released_payload(rank: int, ring: Mapping[str, Any]) -> dict[str, Any]:
    labels = [str(index) for index in range(1, rank + 1)]
    return {
        "schema": _FROZEN_BASED_RING_KEY_SCHEMA,
        "canonicalization": _FROZEN_RULESET,
        "rank": rank,
        "labels": labels,
        "unit": "1",
        "dual_pair_count": ring["pair_count"],
        "dual": [str(index) for index in ring["dual"]],
        "canonical_cell_vector": ring["canonical_cellvec"],
        "automorphism_order": ring["aut_order"],
        "N": ring["N"],
    }


def _load_exact_document(path: Path, label: str) -> tuple[Any, bytes]:
    try:
        direct = Path(path)
        resolved = direct.resolve(strict=True)
        if direct.is_symlink() or not direct.is_file() or resolved != direct:
            _reject(label + " is not a direct regular file")
        raw = direct.read_bytes()
        document = _PRODUCTION_LOADS_EXACT_JSON(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise WatchedReleasedCorpusQualificationRejected(
            label + " is unavailable or non-exact") from exc
    if raw != _PRODUCTION_CANONICAL_BYTES(document):
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _load_canon_index() -> dict[str, Any]:
    """Load exact fixed corpus metadata without replaying G1 mathematics."""
    manifest, manifest_raw = _PRODUCTION_LOAD_EXACT_DOCUMENT(
        _FROZEN_CANON_MANIFEST_PATH, "category L0 canon manifest")
    release, release_raw = _PRODUCTION_LOAD_EXACT_DOCUMENT(
        _FROZEN_RELEASE_PATH, "category L0 released window")
    expected_files = [
        "rings/rings_rank%d.json" % rank for rank in range(1, 8)]
    expected_counts = list(EXPECTED_RANK_COUNTS)
    manifest_rows = manifest.get("rank_files") \
        if isinstance(manifest, dict) else None
    members = release.get("members") if isinstance(release, dict) else None
    release_manifest = release.get("manifest") \
        if isinstance(release, dict) else None
    coordinate_system = (
        release_manifest.get("coordinate_system", {})
        if isinstance(release_manifest, dict) else {})
    if (
            not isinstance(manifest_rows, list) or len(manifest_rows) != 7 or
            any(not isinstance(row, dict) for row in manifest_rows)):
        _reject("category L0 canon rank-file index changed shape")
    if (
            _PRODUCTION_SHA256_BYTES(manifest_raw) !=
                EXPECTED_CANON_MANIFEST_SHA256 or
            not isinstance(manifest, dict) or
            set(manifest) != {
                "checks", "code_snapshot", "rank_files", "release_file",
                "release_manifest_sha256", "release_sha256", "schema",
                "total_accepted_based_ring_count", "window_ring_set_sha256"} or
            manifest["schema"] != "category-l0-canon@v1" or
            manifest["release_file"] !=
                "rings/category_l0_multfree_ranks_1_7_release_v1.json" or
            manifest["release_sha256"] != EXPECTED_RELEASE_SHA256 or
            manifest["release_manifest_sha256"] !=
                EXPECTED_RELEASE_MANIFEST_SHA256 or
            manifest["total_accepted_based_ring_count"] !=
                EXPECTED_RECORD_COUNT or
            not isinstance(manifest.get("checks"), dict) or
            not manifest["checks"] or
            any(value is not True for value in manifest["checks"].values()) or
            [row.get("categorical_rank") for row in manifest_rows] !=
                list(range(1, 8)) or
            [row.get("file") for row in manifest_rows] != expected_files or
            [row.get("count") for row in manifest_rows] != expected_counts or
            [row.get("sha256") for row in manifest_rows] !=
                list(EXPECTED_RANK_FILE_SHA256)):
        _reject("category L0 canon manifest changed")
    if any(
            set(row) != {
                "accepted_ring_list_sha256",
                "based_ring_identity_list_sha256", "categorical_rank",
                "count", "file", "sha256"}
            for row in manifest_rows):
        _reject("category L0 canon rank-file index changed shape")
    if (
            not isinstance(members, list) or len(members) != 7 or
            any(not isinstance(member, dict) for member in members)):
        _reject("category L0 released member index changed shape")
    if (
            _PRODUCTION_SHA256_BYTES(release_raw) != EXPECTED_RELEASE_SHA256 or
            not isinstance(release, dict) or
            release.get("schema") != "category-coordinate-window-release@v1" or
            release.get("claim_grade") !=
                "REPLAYED_FINITE_WINDOW_EXHAUSTION" or
            release.get("scientific_exhaustion_claim") is not True or
            release.get("manifest_sha256") !=
                EXPECTED_RELEASE_MANIFEST_SHA256 or
            release.get("total_accepted_based_ring_count") !=
                EXPECTED_RECORD_COUNT or
            release.get("code_snapshot") != manifest["code_snapshot"] or
            release.get("window_ring_set_sha256") !=
                manifest["window_ring_set_sha256"] or
            not isinstance(release.get("checks"), dict) or
            not release["checks"] or
            any(value is not True for value in release["checks"].values()) or
            coordinate_system.get("categorical_rank_points") !=
                list(range(1, 8)) or
            coordinate_system.get("fusion_multiplicity_window_max") != 1 or
            [member.get("categorical_rank") for member in members] !=
                list(range(1, 8)) or
            [member.get("accepted_ring_count") for member in members] !=
                expected_counts):
        _reject("category L0 released window binding changed")
    for row, member in zip(manifest_rows, members):
        if (
                row["accepted_ring_list_sha256"] !=
                    member.get("accepted_ring_list_sha256") or
                row["based_ring_identity_list_sha256"] !=
                    member.get("based_ring_identity_list_sha256") or
                not isinstance(member.get("replay"), dict) or
                set(member["replay"]) != {"file", "sha256"}):
            _reject("category L0 canon member/replay index changed")
    return {
        "manifest": manifest,
        "release": release,
        "manifest_file": {
            "path": "rings/category_l0_canon_v1.json",
            "sha256": _PRODUCTION_SHA256_BYTES(manifest_raw),
            "byte_count": len(manifest_raw),
        },
        "release_file": {
            "path": manifest["release_file"],
            "sha256": _PRODUCTION_SHA256_BYTES(release_raw),
            "byte_count": len(release_raw),
        },
    }


def _load_release_document(rank: int) -> tuple[dict[str, Any], bytes, Path]:
    if type(rank) is not int or rank < 1 or rank > 7:
        _reject("released corpus rank is outside the fixed 1--7 denominator")
    path = _FROZEN_RELEASE_PATHS[rank - 1]
    document, raw = _PRODUCTION_LOAD_EXACT_DOCUMENT(
        path, "released rank-%d source" % rank)
    return document, raw, path


def _validate_release_document(
        document: Any, raw: bytes, rank: int, path: Path,
        index: Mapping[str, Any]) -> dict[str, Any]:
    if type(rank) is not int or rank < 1 or rank > 7:
        _reject("released corpus rank is outside the fixed 1--7 denominator")
    expected_count = EXPECTED_RANK_COUNTS[rank - 1]
    manifest = index.get("manifest") if isinstance(index, dict) else None
    release = index.get("release") if isinstance(index, dict) else None
    if (
            not isinstance(manifest, dict) or
            not isinstance(release, dict) or
            not isinstance(manifest.get("rank_files"), list) or
            not isinstance(release.get("members"), list)):
        _reject("released corpus index is absent")
    manifest_row = manifest["rank_files"][rank - 1]
    member = release["members"][rank - 1]
    expected_path = _FROZEN_RELEASE_PATHS[rank - 1]
    expected_release_binding = {
        "file": manifest["release_file"],
        "sha256": manifest["release_sha256"],
        "schema": release["schema"],
        "claim_grade": release["claim_grade"],
        "manifest_sha256": release["manifest_sha256"],
        "code_snapshot": release["code_snapshot"],
        "window_ring_set_sha256": release["window_ring_set_sha256"],
        "member_sha256": _PRODUCTION_SHA256_DOCUMENT(member),
        "plan_id": member["plan_id"],
        "plan_sha256": member["plan_sha256"],
        "replay_sha256": member["replay"]["sha256"],
        "accepted_ring_list_sha256":
            member["accepted_ring_list_sha256"],
        "based_ring_identity_list_sha256":
            member["based_ring_identity_list_sha256"],
    }
    if (
            not isinstance(document, dict) or
            raw != _PRODUCTION_CANONICAL_BYTES(document) or
            path != expected_path or
            _PRODUCTION_SHA256_BYTES(raw) !=
                EXPECTED_RANK_FILE_SHA256[rank - 1] or
            _PRODUCTION_SHA256_BYTES(raw) != manifest_row["sha256"] or
            set(document) != {
                "checks", "count", "fusion_multiplicity_window_max",
                "rank", "release_binding", "replay", "schema"} or
            document.get("schema") != "rings@v2" or
            document.get("rank") != rank or
            document.get("count") != expected_count or
            document.get("fusion_multiplicity_window_max") != 1 or
            document.get("release_binding") != expected_release_binding or
            not isinstance(document.get("checks"), dict) or
            not document["checks"] or
            any(value is not True for value in document["checks"].values()) or
            not isinstance(document.get("release_binding"), dict) or
            document["release_binding"].get("sha256") !=
                EXPECTED_RELEASE_SHA256 or
            document["release_binding"].get("manifest_sha256") !=
                EXPECTED_RELEASE_MANIFEST_SHA256 or
            not isinstance(document.get("replay"), dict) or
            document["replay"].get("schema") !=
                "l0-exhaustion-replay@v1" or
            document["replay"].get("rank") != rank or
            document["replay"].get("accepted_ring_count") != expected_count or
            document["replay"].get("accepted_ring_encoding") !=
                "canonical-exact-json-lines@v1" or
            document["replay"].get("accepted_ring_list_sha256") !=
                member["accepted_ring_list_sha256"] or
            document["replay"].get("plan_id") != member["plan_id"] or
            document["replay"].get("plan_sha256") != member["plan_sha256"] or
            document["replay"].get("replayed_subtrees") !=
                member["replayed_subtrees"] or
            document["replay"].get("code_snapshot") !=
                release["code_snapshot"] or
            document["replay"].get("claim_grade") != "REPLAYED_EXHAUSTION" or
            document["replay"].get("scientific_exhaustion_claim") is not True or
            document["replay"].get("fusion_multiplicity_window_max") != 1 or
            not isinstance(document["replay"].get("checks"), dict) or
            not document["replay"]["checks"] or
            any(value is not True
                for value in document["replay"]["checks"].values()) or
            not isinstance(document["replay"].get("rings"), list) or
            len(document["replay"]["rings"]) != expected_count or
            _PRODUCTION_SHA256_DOCUMENT(document["replay"]) !=
                member["replay"]["sha256"] or
            _PRODUCTION_SHA256_BYTES(b"\n".join(
                _PRODUCTION_CANONICAL_BYTES(ring)
                for ring in document["replay"]["rings"])) !=
                member["accepted_ring_list_sha256"]):
        _reject("released rank-%d denominator binding changed" % rank)
    rings = document["replay"]["rings"]
    for ring in rings:
        if (
                not isinstance(ring, dict) or
                set(ring) != {
                    "N", "aut_order", "canonical_cellvec", "dual",
                    "pair_count", "rank", "schema"} or
                ring["schema"] != "l0-accepted-ring@v1" or
                ring["rank"] != rank or
                type(ring["aut_order"]) is not int or
                ring["aut_order"] < 1 or
                not isinstance(ring["N"], list)):
            _reject("released rank-%d ring row changed shape" % rank)
    return {
        "rank": rank,
        "relative_path": str(path.relative_to(_FROZEN_REPO)),
        "file_sha256": _PRODUCTION_SHA256_BYTES(raw),
        "file_byte_count": len(raw),
        "rings": rings,
    }


def _validate_corpus(corpus: Any) -> dict[str, Any]:
    if (
            not isinstance(corpus, dict) or
            set(corpus) != {"canon_manifest", "release_file", "rank_files"} or
            not isinstance(corpus.get("canon_manifest"), dict) or
            not isinstance(corpus.get("release_file"), dict) or
            not isinstance(corpus.get("rank_files"), tuple)):
        _reject("released corpus does not contain all seven ranked members")
    canon_manifest_binding = corpus["canon_manifest"]
    release_file_binding = corpus["release_file"]
    if (
            canon_manifest_binding != {
                "path": "rings/category_l0_canon_v1.json",
                "sha256": EXPECTED_CANON_MANIFEST_SHA256,
                "byte_count": canon_manifest_binding.get("byte_count")} or
            type(canon_manifest_binding.get("byte_count")) is not int or
            canon_manifest_binding["byte_count"] < 1 or
            release_file_binding != {
                "path":
                    "rings/category_l0_multfree_ranks_1_7_release_v1.json",
                "sha256": EXPECTED_RELEASE_SHA256,
                "byte_count": release_file_binding.get("byte_count")} or
            type(release_file_binding.get("byte_count")) is not int or
            release_file_binding["byte_count"] < 1 or
            len(corpus["rank_files"]) != 7 or
            any(not isinstance(row, dict) for row in corpus["rank_files"])):
        _reject("released corpus does not contain all seven ranked members")
    rank_files = corpus["rank_files"]
    expected_paths = ["rings/rings_rank%d.json" % rank for rank in range(1, 8)]
    if (
            [row.get("rank") for row in rank_files] != list(range(1, 8)) or
            [row.get("relative_path") for row in rank_files] != expected_paths or
            [row.get("file_sha256") for row in rank_files] !=
                list(EXPECTED_RANK_FILE_SHA256) or
            [len(row.get("rings", ())) for row in rank_files] !=
                list(EXPECTED_RANK_COUNTS)):
        _reject("released corpus rank order or denominator changed")
    count = sum(len(row["rings"]) for row in rank_files)
    primary_choices = sum(
        ring["aut_order"] for row in rank_files for ring in row["rings"])
    if (
            count != EXPECTED_RECORD_COUNT or
            primary_choices != EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT):
        _reject("released corpus 115/375 denominator changed")
    return corpus


def _load_released_corpus() -> dict[str, Any]:
    index = _PRODUCTION_LOAD_CANON_INDEX()
    rank_files = []
    for rank in range(1, 8):
        document, raw, path = _PRODUCTION_LOAD_RELEASE_DOCUMENT(rank)
        rank_files.append(_PRODUCTION_VALIDATE_RELEASE_DOCUMENT(
            document, raw, rank, path, index))
    return _PRODUCTION_VALIDATE_CORPUS({
        "canon_manifest": index["manifest_file"],
        "release_file": index["release_file"],
        "rank_files": tuple(rank_files),
    })


def _blob_bindings(blobs: Mapping[str, bytes]) -> list[dict[str, Any]]:
    if (
            not isinstance(blobs, dict) or
            tuple(sorted(blobs)) != tuple(sorted(EXPECTED_BLOB_NAMES)) or
            any(not isinstance(raw, bytes) for raw in blobs.values())):
        _reject("proposal did not return the exact four physical blobs")
    return [
        {
            "name": name,
            "sha256": _PRODUCTION_SHA256_BYTES(blobs[name]),
            "byte_count": len(blobs[name]),
        }
        for name in EXPECTED_BLOB_NAMES
    ]


def _qualify_ring(
        rank: int, ordinal: int, ring: Mapping[str, Any]) -> dict[str, Any]:
    expected_payload = _PRODUCTION_RELEASED_PAYLOAD(rank, ring)
    labels = expected_payload["labels"]
    certificate, blobs = _PRODUCTION_PROPOSE(
        labels, expected_payload["unit"], ring["N"])
    certificate_raw = _PRODUCTION_CANONICAL_BYTES(certificate)
    blob_snapshot = dict(blobs)
    blob_rows = _PRODUCTION_BLOB_BINDINGS(blobs)
    compatibility = _PRODUCTION_COMPATIBILITY_VALIDATE(certificate, blobs)
    if (
            _PRODUCTION_CANONICAL_BYTES(certificate) != certificate_raw or
            blobs != blob_snapshot):
        _reject("compatibility validator mutated the shared proposal bytes")
    watched = _PRODUCTION_WATCHED_VALIDATE(certificate, blobs)
    if (
            _PRODUCTION_CANONICAL_BYTES(certificate) != certificate_raw or
            blobs != blob_snapshot or
            _PRODUCTION_CANONICAL_BYTES(compatibility) != certificate_raw or
            _PRODUCTION_CANONICAL_BYTES(watched) != certificate_raw or
            _PRODUCTION_CANONICAL_BYTES(certificate.get(
                "canonical_payload")) !=
                _PRODUCTION_CANONICAL_BYTES(expected_payload) or
            certificate["canonical_payload"].get("automorphism_order") !=
                ring["aut_order"]):
        _reject("compatibility, watched, and released payloads disagree")
    return {
        "record_locator": "R%d_%03d" % (rank, ordinal),
        "rank": rank,
        "released_ordinal": ordinal,
        "released_ring_sha256": _PRODUCTION_SHA256_DOCUMENT(ring),
        "certificate_sha256": _PRODUCTION_SHA256_BYTES(certificate_raw),
        "canonical_payload_sha256":
            _PRODUCTION_SHA256_DOCUMENT(expected_payload),
        "canonical_automorphism_order": ring["aut_order"],
        "blob_bindings": blob_rows,
        "compatibility_certificate_exact": True,
        "watched_certificate_exact": True,
        "released_payload_exact": True,
    }


def _run_fast_malformed_controls() -> str:
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        result = _PRODUCTION_FAST_CONTROLS()
    text = output.getvalue()
    if (
            result is not None or
            "watched-only canonical DRUP qualification increment: PASS" not in
                text):
        _reject("existing fast/malformed qualification controls did not pass")
    return _PRODUCTION_SHA256_BYTES(text.encode("utf-8"))


def _counter_document() -> dict[str, Any]:
    return {
        "released_record_count": EXPECTED_RECORD_COUNT,
        "certificate_proposal_count": EXPECTED_RECORD_COUNT,
        "four_blob_bundle_count": EXPECTED_RECORD_COUNT,
        "physical_blob_count": EXPECTED_RECORD_COUNT * 4,
        "compatibility_validator_invocation_count": EXPECTED_RECORD_COUNT,
        "compatibility_proof_check_count":
            EXPECTED_COMPATIBILITY_PROOF_CHECK_COUNT,
        "watched_validator_invocation_count": EXPECTED_RECORD_COUNT,
        "watched_proof_check_count": EXPECTED_WATCHED_PROOF_CHECK_COUNT,
        "fast_malformed_control_suite_execution_count": 1,
        "julia_process_count": 0,
        "external_database_read_count": 0,
        "knowledge_base_read_count": 0,
    }


def _execution_scope_document() -> dict[str, Any]:
    return {
        "complete_released_rank_one_through_seven_denominator": True,
        "source_order_preserved": True,
        "subset_parameter_present": False,
        "timeout_or_resource_verdict_cap_present": False,
        "same_certificate_and_four_blobs_sent_to_both_validators": True,
        "compatibility_and_watched_are_one_shared_exact_kernel": True,
        "new_mathematical_route_introduced": False,
    }


def _validate_execution_result(result: Any) -> dict[str, Any]:
    """Check the just-built process-local observation, never persisted input."""
    if (
            not isinstance(result, dict) or
            set(result) != {"schema", "observation_sha256", "body"} or
            result["schema"] != RESULT_SCHEMA or
            result["observation_sha256"] !=
                _PRODUCTION_SHA256_DOCUMENT(result["body"])):
        _reject("qualification observation envelope changed")
    body = result["body"]
    projection = body.get("released_corpus_projection")
    binding = body.get("execution_binding")
    telemetry = body.get("telemetry")
    if (
            set(body) != {
                "authority", "execution_binding",
                "fast_malformed_controls_stdout_sha256",
                "released_corpus_projection",
                "released_corpus_aggregate_sha256", "telemetry",
                "verdict_inert_telemetry", "result_persisted",
                "authority_boundaries"} or
            body.get("authority") != OBSERVATION_AUTHORITY or
            body.get("result_persisted") is not False or
            body.get("verdict_inert_telemetry") is not True or
            body.get("authority_boundaries") != {
                field: False for field in AUTHORITY_FIELDS} or
            not isinstance(projection, dict) or
            set(projection) != {
                "schema", "released_set_binding", "record_results",
                "counters", "execution_scope"} or
            projection.get("schema") != PROJECTION_SCHEMA or
            body.get("released_corpus_aggregate_sha256") !=
                _PRODUCTION_SHA256_DOCUMENT(projection) or
            len(projection.get("record_results", ())) !=
                EXPECTED_RECORD_COUNT or
            projection.get("counters") != _PRODUCTION_COUNTER_DOCUMENT() or
            projection.get("execution_scope") !=
                _PRODUCTION_EXECUTION_SCOPE_DOCUMENT()):
        _reject("qualification observation crossed its authority or scope")
    if (
            not isinstance(binding, dict) or
            set(binding) != {
                "repository_root", "commit",
                "runtime_fingerprint_sha256", "module_files",
                "module_files_sha256"} or
            type(binding["repository_root"]) is not str or
            len(binding["commit"]) != 40 or
            any(character not in "0123456789abcdef"
                for character in binding["commit"]) or
            len(binding["runtime_fingerprint_sha256"]) != 64 or
            not isinstance(binding["module_files"], list) or
            len(binding["module_files"]) != 4 or
            binding["module_files_sha256"] !=
                _PRODUCTION_SHA256_DOCUMENT(binding["module_files"]) or
            any(
                not isinstance(row, dict) or
                set(row) != {"path", "sha256", "byte_count"} or
                type(row["path"]) is not str or not row["path"] or
                type(row["sha256"]) is not str or
                len(row["sha256"]) != 64 or
                type(row["byte_count"]) is not int or
                row["byte_count"] < 1
                for row in binding["module_files"]) or
            type(body["fast_malformed_controls_stdout_sha256"]) is not str or
            len(body["fast_malformed_controls_stdout_sha256"]) != 64):
        _reject("qualification execution binding is incomplete")
    if (
            not isinstance(telemetry, dict) or
            set(telemetry) != {
                "wall_nanoseconds_observed", "cpu_nanoseconds_observed",
                "process_peak_rss_native_units_before",
                "process_peak_rss_native_units_after", "rss_native_unit"} or
            any(
                type(telemetry[field]) is not int or telemetry[field] < 0
                for field in (
                    "wall_nanoseconds_observed", "cpu_nanoseconds_observed",
                    "process_peak_rss_native_units_before",
                    "process_peak_rss_native_units_after")) or
            type(telemetry["rss_native_unit"]) is not str or
            not telemetry["rss_native_unit"]):
        _reject("qualification telemetry changed shape")
    release_binding = projection["released_set_binding"]
    if (
            not isinstance(release_binding, dict) or
            set(release_binding) != {
                "release_sha256", "release_manifest_sha256", "rank_counts",
                "canon_manifest", "release_file", "source_files"} or
            not isinstance(release_binding.get("canon_manifest"), dict) or
            not isinstance(release_binding.get("release_file"), dict)):
        _reject("qualification released-set binding changed")
    canon_manifest_binding = release_binding["canon_manifest"]
    release_file_binding = release_binding["release_file"]
    if (
            release_binding["release_sha256"] != EXPECTED_RELEASE_SHA256 or
            release_binding["release_manifest_sha256"] !=
                EXPECTED_RELEASE_MANIFEST_SHA256 or
            release_binding["rank_counts"] != list(EXPECTED_RANK_COUNTS) or
            canon_manifest_binding != {
                "path": "rings/category_l0_canon_v1.json",
                "sha256": EXPECTED_CANON_MANIFEST_SHA256,
                "byte_count": canon_manifest_binding.get("byte_count")} or
            type(canon_manifest_binding.get("byte_count")) is not int or
            canon_manifest_binding["byte_count"] < 1 or
            release_file_binding != {
                "path":
                    "rings/category_l0_multfree_ranks_1_7_release_v1.json",
                "sha256": EXPECTED_RELEASE_SHA256,
                "byte_count": release_file_binding.get("byte_count")} or
            type(release_file_binding.get("byte_count")) is not int or
            release_file_binding["byte_count"] < 1 or
            not isinstance(release_binding["source_files"], list) or
            any(
                not isinstance(row, dict) or
                set(row) != {"rank", "path", "sha256", "byte_count"} or
                type(row["sha256"]) is not str or
                len(row["sha256"]) != 64 or
                type(row["byte_count"]) is not int or
                row["byte_count"] < 1
                for row in release_binding["source_files"]) or
            [row.get("rank") for row in release_binding["source_files"]] !=
                list(range(1, 8)) or
            [row.get("path") for row in release_binding["source_files"]] != [
                "rings/rings_rank%d.json" % rank for rank in range(1, 8)] or
            [row.get("sha256")
                for row in release_binding["source_files"]] !=
                list(EXPECTED_RANK_FILE_SHA256)):
        _reject("qualification released-set binding changed")
    locators = [
        "R%d_%03d" % (rank, ordinal)
        for rank, count in enumerate(EXPECTED_RANK_COUNTS, start=1)
        for ordinal in range(1, count + 1)
    ]
    rows = projection["record_results"]
    if (
            [row.get("record_locator") for row in rows] != locators or
            sum(row.get("canonical_automorphism_order", 0) for row in rows) !=
                EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT or
            any(
                row.get(field) is not True
                for row in rows
                for field in (
                    "compatibility_certificate_exact",
                    "watched_certificate_exact",
                    "released_payload_exact"))):
        _reject("qualification observation omitted or reordered evidence")
    for row in rows:
        if (
                set(row) != {
                    "record_locator", "rank", "released_ordinal",
                    "released_ring_sha256", "certificate_sha256",
                    "canonical_payload_sha256",
                    "canonical_automorphism_order", "blob_bindings",
                    "compatibility_certificate_exact",
                    "watched_certificate_exact", "released_payload_exact"} or
                any(
                    type(row[field]) is not str or len(row[field]) != 64
                    for field in (
                        "released_ring_sha256", "certificate_sha256",
                        "canonical_payload_sha256")) or
                not isinstance(row["blob_bindings"], list) or
                [blob.get("name") for blob in row["blob_bindings"]] !=
                    list(EXPECTED_BLOB_NAMES) or
                any(
                    not isinstance(blob, dict) or
                    set(blob) != {"name", "sha256", "byte_count"} or
                    type(blob["sha256"]) is not str or
                    len(blob["sha256"]) != 64 or
                    type(blob["byte_count"]) is not int or
                    blob["byte_count"] < 1
                    for blob in row["blob_bindings"])):
            _reject("qualification record evidence changed shape")
    return result


def _execute_full(binding: Mapping[str, Any]) -> dict[str, Any]:
    _PRODUCTION_REQUIRE_CALLPOINTS()
    corpus = _PRODUCTION_LOAD_CORPUS()
    fast_controls_sha256 = _PRODUCTION_FAST_MALFORMED_CONTROLS()
    usage_before = resource.getrusage(resource.RUSAGE_SELF)
    wall_started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    rows = []
    for member in corpus["rank_files"]:
        rank = member["rank"]
        for ordinal, ring in enumerate(member["rings"], start=1):
            rows.append(_PRODUCTION_QUALIFY_RING(rank, ordinal, ring))
    wall_nanoseconds = time.perf_counter_ns() - wall_started
    cpu_nanoseconds = time.process_time_ns() - cpu_started
    usage_after = resource.getrusage(resource.RUSAGE_SELF)

    reopened = _PRODUCTION_LOAD_CORPUS()
    if ([
            (row["file_sha256"], row["file_byte_count"])
            for row in reopened["rank_files"]
            ] != [
                (row["file_sha256"], row["file_byte_count"])
                for row in corpus["rank_files"]
            ] or reopened["canon_manifest"] != corpus["canon_manifest"] or
            reopened["release_file"] != corpus["release_file"]):
        _reject("released corpus source bytes changed during qualification")
    projection = {
        "schema": PROJECTION_SCHEMA,
        "released_set_binding": {
            "release_sha256": EXPECTED_RELEASE_SHA256,
            "release_manifest_sha256": EXPECTED_RELEASE_MANIFEST_SHA256,
            "rank_counts": list(EXPECTED_RANK_COUNTS),
            "canon_manifest": corpus["canon_manifest"],
            "release_file": corpus["release_file"],
            "source_files": [
                {
                    "rank": row["rank"],
                    "path": row["relative_path"],
                    "sha256": row["file_sha256"],
                    "byte_count": row["file_byte_count"],
                }
                for row in corpus["rank_files"]
            ],
        },
        "record_results": rows,
        "counters": _PRODUCTION_COUNTER_DOCUMENT(),
        "execution_scope": _PRODUCTION_EXECUTION_SCOPE_DOCUMENT(),
    }
    body = {
        "authority": OBSERVATION_AUTHORITY,
        "execution_binding": dict(binding),
        "fast_malformed_controls_stdout_sha256": fast_controls_sha256,
        "released_corpus_projection": projection,
        "released_corpus_aggregate_sha256":
            _PRODUCTION_SHA256_DOCUMENT(projection),
        "telemetry": {
            "wall_nanoseconds_observed": wall_nanoseconds,
            "cpu_nanoseconds_observed": cpu_nanoseconds,
            "process_peak_rss_native_units_before":
                int(usage_before.ru_maxrss),
            "process_peak_rss_native_units_after":
                int(usage_after.ru_maxrss),
            "rss_native_unit": (
                "bytes_on_darwin_kibibytes_on_linux_platform_defined_elsewhere"),
        },
        "verdict_inert_telemetry": True,
        "result_persisted": False,
        "authority_boundaries": {
            field: False for field in AUTHORITY_FIELDS},
    }
    return _PRODUCTION_VALIDATE_EXECUTION_RESULT({
        "schema": RESULT_SCHEMA,
        "observation_sha256": _PRODUCTION_SHA256_DOCUMENT(body),
        "body": body,
    })


# Freeze every scientific and orchestration callpoint used by the public run.
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_SHA256_BYTES = _sha256_bytes
_PRODUCTION_SHA256_DOCUMENT = _sha256_document
_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN_COMMIT = _require_clean_exact_commit
_PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT = _require_same_clean_commit
_PRODUCTION_RUNTIME_FINGERPRINT = _runtime_fingerprint
_PRODUCTION_MODULE_FILE_BINDINGS = _module_file_bindings
_PRODUCTION_REQUIRE_EXECUTION_BINDING = _require_execution_binding
_PRODUCTION_RELEASED_PAYLOAD = _released_payload
_PRODUCTION_LOAD_EXACT_DOCUMENT = _load_exact_document
_PRODUCTION_LOAD_CANON_INDEX = _load_canon_index
_PRODUCTION_LOAD_RELEASE_DOCUMENT = _load_release_document
_PRODUCTION_VALIDATE_RELEASE_DOCUMENT = _validate_release_document
_PRODUCTION_VALIDATE_CORPUS = _validate_corpus
_PRODUCTION_BLOB_BINDINGS = _blob_bindings
_PRODUCTION_FAST_MALFORMED_CONTROLS = _run_fast_malformed_controls
_PRODUCTION_COUNTER_DOCUMENT = _counter_document
_PRODUCTION_EXECUTION_SCOPE_DOCUMENT = _execution_scope_document
_PRODUCTION_VALIDATE_EXECUTION_RESULT = _validate_execution_result
_PRODUCTION_PROPOSE = SAT.propose_certificate_bundle_untrusted
_PRODUCTION_COMPATIBILITY_VALIDATE = (
    SAT.validate_certificate_bundle_compatibility)
_PRODUCTION_WATCHED_VALIDATE = (
    SAT.validate_certificate_bundle_watched_only_candidate)
_PRODUCTION_COMPATIBILITY_PLAN = SAT._COMPATIBILITY_PROOF_CHECKER_PLAN
_PRODUCTION_WATCHED_PLAN = SAT._WATCHED_ONLY_PROOF_CHECKER_PLAN
_PRODUCTION_FAST_CONTROLS = FAST.main
_PRODUCTION_LOAD_CORPUS = _load_released_corpus
_PRODUCTION_QUALIFY_RING = _qualify_ring
_PRODUCTION_EXECUTE_FULL = _execute_full
_FROZEN_CALLPOINTS = (
    CI.canonical_bytes,
    CI.loads_exact_json,
    _sha256_bytes,
    _sha256_document,
    _git,
    _require_clean_exact_commit,
    _require_same_clean_commit,
    _runtime_fingerprint,
    _module_file_bindings,
    _require_execution_binding,
    _released_payload,
    _load_exact_document,
    _load_canon_index,
    _load_release_document,
    _validate_release_document,
    _validate_corpus,
    _blob_bindings,
    _run_fast_malformed_controls,
    _counter_document,
    _execution_scope_document,
    _validate_execution_result,
    SAT.propose_certificate_bundle_untrusted,
    SAT.validate_certificate_bundle_compatibility,
    SAT.validate_certificate_bundle_watched_only_candidate,
    SAT._COMPATIBILITY_PROOF_CHECKER_PLAN,
    SAT._WATCHED_ONLY_PROOF_CHECKER_PLAN,
    FAST.main,
    _load_released_corpus,
    _qualify_ring,
    _execute_full,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS) -> None:
    definitions = (
        CI.canonical_bytes,
        CI.loads_exact_json,
        _sha256_bytes,
        _sha256_document,
        _git,
        _require_clean_exact_commit,
        _require_same_clean_commit,
        _runtime_fingerprint,
        _module_file_bindings,
        _require_execution_binding,
        _released_payload,
        _load_exact_document,
        _load_canon_index,
        _load_release_document,
        _validate_release_document,
        _validate_corpus,
        _blob_bindings,
        _run_fast_malformed_controls,
        _counter_document,
        _execution_scope_document,
        _validate_execution_result,
        SAT.propose_certificate_bundle_untrusted,
        SAT.validate_certificate_bundle_compatibility,
        SAT.validate_certificate_bundle_watched_only_candidate,
        SAT._COMPATIBILITY_PROOF_CHECKER_PLAN,
        SAT._WATCHED_ONLY_PROOF_CHECKER_PLAN,
        FAST.main,
        _load_released_corpus,
        _qualify_ring,
        _execute_full,
    )
    aliases = (
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_LOADS_EXACT_JSON,
        _PRODUCTION_SHA256_BYTES,
        _PRODUCTION_SHA256_DOCUMENT,
        _PRODUCTION_GIT,
        _PRODUCTION_REQUIRE_CLEAN_COMMIT,
        _PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT,
        _PRODUCTION_RUNTIME_FINGERPRINT,
        _PRODUCTION_MODULE_FILE_BINDINGS,
        _PRODUCTION_REQUIRE_EXECUTION_BINDING,
        _PRODUCTION_RELEASED_PAYLOAD,
        _PRODUCTION_LOAD_EXACT_DOCUMENT,
        _PRODUCTION_LOAD_CANON_INDEX,
        _PRODUCTION_LOAD_RELEASE_DOCUMENT,
        _PRODUCTION_VALIDATE_RELEASE_DOCUMENT,
        _PRODUCTION_VALIDATE_CORPUS,
        _PRODUCTION_BLOB_BINDINGS,
        _PRODUCTION_FAST_MALFORMED_CONTROLS,
        _PRODUCTION_COUNTER_DOCUMENT,
        _PRODUCTION_EXECUTION_SCOPE_DOCUMENT,
        _PRODUCTION_VALIDATE_EXECUTION_RESULT,
        _PRODUCTION_PROPOSE,
        _PRODUCTION_COMPATIBILITY_VALIDATE,
        _PRODUCTION_WATCHED_VALIDATE,
        _PRODUCTION_COMPATIBILITY_PLAN,
        _PRODUCTION_WATCHED_PLAN,
        _PRODUCTION_FAST_CONTROLS,
        _PRODUCTION_LOAD_CORPUS,
        _PRODUCTION_QUALIFY_RING,
        _PRODUCTION_EXECUTE_FULL,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(current is not expected for current, expected in zip(
                definitions, _expected)) or
            any(current is not expected for current, expected in zip(
                aliases, _expected)) or
            REPO != _FROZEN_REPO or
            RINGS_ROOT != _FROZEN_RINGS_ROOT or
            CANON_MANIFEST_PATH.resolve() != _FROZEN_CANON_MANIFEST_PATH or
            RELEASE_PATH.resolve() != _FROZEN_RELEASE_PATH or
            tuple(
                (RINGS_ROOT / ("rings_rank%d.json" % rank)).resolve()
                for rank in range(1, 8)) != _FROZEN_RELEASE_PATHS or
            SAT.BASED_RING_KEY_SCHEMA != _FROZEN_BASED_RING_KEY_SCHEMA or
            SAT.RULESET != _FROZEN_RULESET or
            EXPECTED_RANK_COUNTS != _FROZEN_EXPECTED_RANK_COUNTS or
            EXPECTED_RECORD_COUNT != _FROZEN_EXPECTED_RECORD_COUNT or
            EXPECTED_CANONICAL_PRIMARY_CHOICE_COUNT !=
                _FROZEN_EXPECTED_PRIMARY_CHOICES or
            EXPECTED_COMPATIBILITY_PROOF_CHECK_COUNT !=
                _FROZEN_EXPECTED_COMPATIBILITY_CHECKS or
            EXPECTED_WATCHED_PROOF_CHECK_COUNT !=
                _FROZEN_EXPECTED_WATCHED_CHECKS or
            EXPECTED_CANON_MANIFEST_SHA256 !=
                _FROZEN_EXPECTED_CANON_MANIFEST_SHA256 or
            EXPECTED_RANK_FILE_SHA256 !=
                _FROZEN_EXPECTED_RANK_FILE_SHA256 or
            AUTHORITY_FIELDS != _FROZEN_AUTHORITY_FIELDS or
            _PRODUCTION_COMPATIBILITY_PLAN != (
                ("naive", SAT.check_drup_naive),
                ("watched", SAT.check_drup)) or
            _PRODUCTION_WATCHED_PLAN != (("watched", SAT.check_drup),)):
        _reject("released-corpus qualification callpoint binding changed")


def _seal_callpoint_guard(core):
    def guard() -> None:
        if (
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard or
                _require_callpoints_core is not core):
            _reject("released-corpus qualification guard binding changed")
        core()
    return guard


_require_callpoints = _seal_callpoint_guard(_require_callpoints_core)
_require_callpoints.__name__ = "_require_callpoints"
_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _run_full_qualification_core(
        *, repo: str, environment: Mapping[str, str], guard) -> dict[str, Any]:
    binding = _PRODUCTION_REQUIRE_EXECUTION_BINDING(repo, environment)
    result = _PRODUCTION_EXECUTE_FULL(binding)
    _PRODUCTION_REQUIRE_SAME_CLEAN_COMMIT(
        binding["repository_root"], binding["commit"])
    if _PRODUCTION_MODULE_FILE_BINDINGS(binding["repository_root"]) != \
            binding["module_files"]:
        _reject("qualification implementation bytes changed during execution")
    guard()
    return result


def _seal_public_run(core, guard):
    def public_run(
            *, repo: str,
            environment: Mapping[str, str]) -> dict[str, Any]:
        """Run the one fixed 115-ring claim-scoped observation."""
        if (
                run_full_qualification is not public_run or
                _PRODUCTION_RUN_FULL_QUALIFICATION is not public_run or
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard or
                _run_full_qualification_core is not core):
            _reject("released-corpus public run binding changed")
        guard()
        return core(repo=repo, environment=environment, guard=guard)
    return public_run


run_full_qualification = _seal_public_run(
    _run_full_qualification_core, _require_callpoints)
run_full_qualification.__name__ = "run_full_qualification"
_PRODUCTION_RUN_FULL_QUALIFICATION = run_full_qualification


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "run the explicit complete released rank-1--7 compatibility-vs-"
            "watched canonical-certificate qualification"))
    parser.add_argument("--repo", default=str(_FROZEN_REPO))
    parser.add_argument(
        "--run-full-released-corpus-qualification", action="store_true",
        help="explicitly authorize the non-default complete 115-ring run")
    return parser


def _main_core(argv, run, parser_factory) -> None:
    parser = parser_factory()
    arguments = parser.parse_args(argv)
    if not arguments.run_full_released_corpus_qualification:
        parser.error(
            "--run-full-released-corpus-qualification is required; "
            "default is no run")
    result = run(
        repo=arguments.repo, environment=os.environ)
    body = result["body"]
    counters = body["released_corpus_projection"]["counters"]
    telemetry = body["telemetry"]
    binding = body["execution_binding"]
    print(
        "based_ring_canonical_sat_watched_released_corpus_qualification="
        "PASS commit=%s records=%d "
        "released_corpus_compatibility_proof_checks=%d "
        "released_corpus_watched_proof_checks=%d four_blob_bundles=%d "
        "released_corpus_aggregate_sha256=%s observation_sha256=%s "
        "module_files_sha256=%s runtime_fingerprint_sha256=%s "
        "wall_nanoseconds_observed=%d cpu_nanoseconds_observed=%d "
        "process_peak_rss_native_units_before=%d "
        "process_peak_rss_native_units_after=%d "
        "verdict_inert_telemetry=true result_persisted=false "
        "all_authorities=false authority=%s" % (
            binding["commit"], counters["released_record_count"],
            counters["compatibility_proof_check_count"],
            counters["watched_proof_check_count"],
            counters["four_blob_bundle_count"],
            body["released_corpus_aggregate_sha256"],
            result["observation_sha256"],
            binding["module_files_sha256"],
            binding["runtime_fingerprint_sha256"],
            telemetry["wall_nanoseconds_observed"],
            telemetry["cpu_nanoseconds_observed"],
            telemetry["process_peak_rss_native_units_before"],
            telemetry["process_peak_rss_native_units_after"],
            OBSERVATION_AUTHORITY))


def _seal_public_main(core, guard, run, parser_factory):
    def public_main(argv=None) -> None:
        if (
                main is not public_main or
                _PRODUCTION_MAIN is not public_main or
                run_full_qualification is not run or
                _PRODUCTION_RUN_FULL_QUALIFICATION is not run or
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard or
                _main_core is not core or
                _argument_parser is not parser_factory):
            _reject("released-corpus public main binding changed")
        guard()
        return core(argv, run, parser_factory)
    return public_main


main = _seal_public_main(
    _main_core, _require_callpoints, run_full_qualification,
    _argument_parser)
main.__name__ = "main"
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    _PRODUCTION_MAIN()
