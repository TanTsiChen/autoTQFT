"""Untrusted post-archive proposers for exact scalar quotient partitions.

These helpers consume already resolved, positive C8 capabilities and run only
the exact Gauge/Aut(N) classifiers.  They do not verify the proposed
partition.  Candidate bytes are durably published and freshly reloaded before
the separate fusion or joint-F/R quotient executor receives them.
"""

import functools
import os
import subprocess
import tempfile

import canonical_identity as CI
from autotqft.backends import julia_process as BACKEND
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT
import solver_verifier_solution_domain as DOMAIN


_HERE = os.path.dirname(os.path.abspath(__file__))
_F_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_fusion_quotient_candidate_driver.jl")
_R_DRIVER = os.path.join(
    _HERE, "jl", "scientific_scalar_braiding_quotient_candidate_driver.jl")
_FACTORY_TOKEN = object()

_OUTPUT_FIELDS = {
    "schema", "authority", "execution_outcome", "quotient_claim",
    "scientific_verdict", "exact_equivalence_authority",
    "global_quotient_authority", "category_identity_authority",
    "writer_authority", "product_authority",
}
_OUTPUT_PROFILES = {
    "fusion": (
        "scientific-scalar-fusion-quotient-proposal-output@v1-candidate",
        "untrusted_exact_partition_proposal_no_verdict_no_identity_no_writer"),
    "braiding": (
        "scientific-scalar-braiding-quotient-proposal-output@v1-candidate",
        "untrusted_exact_joint_partition_proposal_no_verdict_no_identity_no_writer"),
}


class PostArchiveQuotientCandidateRejected(ValueError):
    """The frozen family, proposer return, or archive linkage is invalid."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise PostArchiveQuotientCandidateRejected(
            label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            label + " reference is invalid") from exc
    if reference != expected:
        raise PostArchiveQuotientCandidateRejected(
            label + " bytes differ from their exact reference")


def _run(kind, arguments, environment):
    scientific_environment = ADAPTER._scrubbed_environment(environment)
    driver = _F_DRIVER if kind == "fusion" else _R_DRIVER
    with tempfile.TemporaryDirectory(
            prefix="autotqft-postarchive-quotient-proposer-") as temporary:
        output_path = os.path.join(temporary, "output.json")
        try:
            completed = subprocess.run(
                BACKEND.configured_julia_command(
                    scientific_environment, driver, *arguments, output_path,
                    repo=ADAPTER._REPO),
                cwd=ADAPTER._REPO, env=scientific_environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=(
                    None if scientific_environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1" else
                    subprocess.DEVNULL),
                check=False)
        except (
                BACKEND.ExactBackendProcessConfigurationError,
                OSError) as exc:
            raise PostArchiveQuotientCandidateRejected(
                "quotient proposer process could not start") from exc
        if completed.returncode != 0 or not os.path.isfile(output_path):
            raise PostArchiveQuotientCandidateRejected(
                "quotient proposer process did not emit one closed result")
        with open(output_path, "rb") as handle:
            raw = handle.read()
    try:
        output = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            "quotient proposer output is not exact JSON") from exc
    schema, authority = _OUTPUT_PROFILES[kind]
    if (
            not isinstance(output, dict) or set(output) != _OUTPUT_FIELDS or
            output["schema"] != schema or output["authority"] != authority or
            output["execution_outcome"] != "COMPLETED" or
            output["quotient_claim"] is None or
            output["scientific_verdict"] != "NONE" or
            any(output[field] is not False for field in (
                "exact_equivalence_authority", "global_quotient_authority",
                "category_identity_authority", "writer_authority",
                "product_authority"))):
        raise PostArchiveQuotientCandidateRejected(
            "quotient proposer did not return an authority-free exact partition")
    return output["quotient_claim"]


def propose_scalar_fusion_quotient_candidate(
        resolved_input, coverage_execution, *, environment=None):
    """Propose, but do not prove, the quotient of one frozen covered F family."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainFamilyInput):
        raise PostArchiveQuotientCandidateRejected(
            "fusion quotient proposer requires a resolved domain input")
    # This validates the exact positive C8 parent and all receipt evidence
    # before any proposer process is launched.
    F_QUOTIENT._validate_coverage_dependency(
        resolved_input, coverage_execution)
    input_body = resolved_input.document["body"]
    request = CONTRACT.loads_exact_document(resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"]))
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise PostArchiveQuotientCandidateRejected(
            "fusion quotient was not predeclared by the enumeration request")
    coverage = F_QUOTIENT.COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
        resolved_input.artifact_bytes(
            input_body["coverage_certificate_candidate"]["artifact_id"]))
    rows = coverage["body"]["proposal_bindings"]
    domain_reference = request["body"]["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(domain_reference["artifact_id"])
    with tempfile.TemporaryDirectory(
            prefix="autotqft-fusion-quotient-family-") as temporary:
        domain_path = os.path.join(temporary, "domain.json")
        proposal_root = os.path.join(temporary, "proposals")
        os.makedirs(proposal_root)
        with open(domain_path, "xb") as handle:
            handle.write(domain_raw)
        for index, row in enumerate(rows, 1):
            reference = row["proposal_artifact"]
            raw = resolved_input.artifact_bytes(reference["artifact_id"])
            _artifact_bytes_match(reference, raw, "frozen F proposal")
            with open(os.path.join(
                    proposal_root, "proposal-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        claim = _run(
            "fusion", [domain_path, proposal_root, str(len(rows))],
            environment)
    try:
        return F_QUOTIENT.build_scalar_fusion_quotient_candidate(
            resolved_input, coverage_execution, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            "fusion quotient proposal did not satisfy its exact contract") from exc


def propose_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, *, environment=None):
    """Propose, but do not prove, the joint quotient of all covered F/R pairs."""
    if not isinstance(
            resolved_braided_family, FAMILY.ResolvedFrozenParentFamily):
        raise PostArchiveQuotientCandidateRejected(
            "joint quotient proposer requires a resolved braided family")
    portable, pairs, resolved_groups = R_QUOTIENT._validated_groups(
        coverage_groups)
    del portable
    if set(resolved_braided_family.member_ids) != {
            row["proposal_artifact"]["artifact_id"] for row in pairs}:
        raise PostArchiveQuotientCandidateRejected(
            "joint quotient family differs from the covered F/R pair union")
    for resolved_input, _execution in resolved_groups:
        input_body = resolved_input.document["body"]
        request = CONTRACT.loads_exact_document(resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"]))
        if request["body"]["equivalence_profile"] != (
                R_QUOTIENT.EQUIVALENCE_PROFILE):
            raise PostArchiveQuotientCandidateRejected(
                "joint quotient was not predeclared by one R-family request")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braiding-quotient-family-") as temporary:
        pair_root = os.path.join(temporary, "pairs")
        os.makedirs(pair_root)
        for index, row in enumerate(pairs, 1):
            resolved_input, _execution = resolved_groups[
                row["group_index"] - 1]
            reference = row["proposal_artifact"]
            raw = resolved_input.artifact_bytes(reference["artifact_id"])
            _artifact_bytes_match(reference, raw, "frozen F/R pair")
            with open(os.path.join(
                    pair_root, "pair-%06d.json" % index), "xb") as handle:
                handle.write(raw)
        claim = _run("braiding", [pair_root, str(len(pairs))], environment)
    try:
        return R_QUOTIENT.build_scalar_braiding_quotient_candidate(
            resolved_braided_family, coverage_groups, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            "joint quotient proposal did not satisfy its exact contract") from exc


def _profile(schema, loader, identity):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity,
        dependency_extraction_profile=(
            "external-capability-dependencies-rebound-by-quotient-executor@v1"),
        dependency_rules=(),
        validator=loader,
        dependency_extractor=lambda _document: ())


@functools.lru_cache(maxsize=2)
def _registry(kind):
    if kind == "fusion":
        profile = _profile(
            F_QUOTIENT.CANDIDATE_SCHEMA,
            F_QUOTIENT.loads_exact_scalar_fusion_quotient_candidate,
            "fusion-quotient-candidate-content-address@candidate-v1")
    elif kind == "braiding":
        profile = _profile(
            R_QUOTIENT.CANDIDATE_SCHEMA,
            R_QUOTIENT.loads_exact_scalar_braiding_quotient_candidate,
            "braiding-quotient-candidate-content-address@candidate-v1")
    else:
        raise PostArchiveQuotientCandidateRejected(
            "unknown quotient candidate kind")
    return CLOSURE.compile_candidate_profile_registry((profile,))


def _candidate_parts(candidate):
    schema = candidate.get("schema") if isinstance(candidate, dict) else None
    if schema == F_QUOTIENT.CANDIDATE_SCHEMA:
        return (
            "fusion", F_QUOTIENT.candidate_reference(candidate),
            F_QUOTIENT.loads_exact_scalar_fusion_quotient_candidate)
    if schema == R_QUOTIENT.CANDIDATE_SCHEMA:
        return (
            "braiding", R_QUOTIENT.candidate_reference(candidate),
            R_QUOTIENT.loads_exact_scalar_braiding_quotient_candidate)
    raise PostArchiveQuotientCandidateRejected(
        "unsupported quotient candidate profile")


def _load_candidate(session, directory, manifest_id, kind, loader):
    try:
        loaded = session.load(directory, manifest_id)
        if len(loaded.root_ids) != 1:
            raise PostArchiveQuotientCandidateRejected(
                "quotient candidate archive has multiple roots")
        raw = loaded.artifact_bytes(loaded.root_ids[0])
        document = loader(raw)
    except PostArchiveQuotientCandidateRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            "quotient candidate archive could not be freshly reopened") from exc
    expected_kind, reference, _loader = _candidate_parts(document)
    if expected_kind != kind or reference["artifact_id"] != loaded.root_ids[0]:
        raise PostArchiveQuotientCandidateRejected(
            "quotient candidate archive root changed identity")
    return document


class FreshArchivedQuotientCandidate:
    """Zero-authority handle that reloads one exact proposal root."""

    __slots__ = ("_session", "_directory", "_manifest_id", "_kind", "_loader")

    def __init__(
            self, session, directory, manifest_id, kind, loader, *,
            _factory_token=None):
        if _factory_token is not _FACTORY_TOKEN:
            raise PostArchiveQuotientCandidateRejected(
                "quotient candidate archive handle lacks its factory")
        object.__setattr__(self, "_session", session)
        object.__setattr__(self, "_directory", os.path.abspath(directory))
        object.__setattr__(self, "_manifest_id", manifest_id)
        object.__setattr__(self, "_kind", kind)
        object.__setattr__(self, "_loader", loader)

    def __setattr__(self, _name, _value):
        raise AttributeError("quotient candidate archive handles are immutable")

    def __reduce__(self):
        raise TypeError("quotient candidate archive handles are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("quotient candidate archive handles are process-local")

    @property
    def scientific_authority(self):
        return False

    @property
    def equivalence_authority(self):
        return False

    def resolve(self):
        return _load_candidate(
            self._session, self._directory, self._manifest_id,
            self._kind, self._loader)


def archive_quotient_candidate(candidate, directory):
    """Persist candidate bytes before verifier replay; grant no authority."""
    try:
        kind, reference, loader = _candidate_parts(candidate)
        raw = CI.canonical_bytes(candidate)
        registry = _registry(kind)
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [reference], [(reference, raw)], registry)
        session = ARCHIVE.open_archive_session(registry)
        result = session.archive(resolved, directory)
        if result["root_publication"] != "PUBLISHED":
            raise PostArchiveQuotientCandidateRejected(
                "quotient candidate root was not published")
        _load_candidate(
            session, directory, result["manifest_id"], kind, loader)
    except PostArchiveQuotientCandidateRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise PostArchiveQuotientCandidateRejected(
            "quotient candidate could not be durably published") from exc
    return FreshArchivedQuotientCandidate(
        session, directory, result["manifest_id"], kind, loader,
        _factory_token=_FACTORY_TOKEN)
