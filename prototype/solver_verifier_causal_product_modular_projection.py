"""Package-bound source-blind exact modular product projection candidate.

The public entry accepts one freshly loaded causal-family release package and
one exact level-R assurance from that package.  It reruns a Julia/Nemo primary
projection and a separately implemented Python/SymPy replay over the bound
product ``spec@v3`` bytes.  External databases are validation answer keys and
are neither imported nor consulted here.
"""

# scientific-ref: EGNO_modular_S_twist_projective_data@tensor_categories_2015_sections_8_13_8_17
# scientific-ref: ENO_pseudo_unitary_canonical_pivotal@arxiv_math_0203060v11

import hashlib
import functools
import json
import os
import subprocess
import sys
import tempfile
from typing import Any

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import solver_verifier_causal_family_release_package as PACKAGE
import solver_verifier_causal_family_release_qualification as QUALIFICATION
import solver_verifier_causal_product_modular_projection_independent as \
    INDEPENDENT
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-causal-product-modular-projection@v1-candidate"
AUTHORITY = (
    "source_blind_exact_product_projection_candidate_"
    "no_admission_no_release_no_writer_no_external_authority")
RESULT_PREFIX = "causal-product-modular-projection-sha256-"
RESULT_TAG = "autotqft-causal-product-modular-projection@v1"
PRIMARY_KERNEL_PREFIX = "causal-product-modular-primary-sha256-"
INDEPENDENT_KERNEL_PREFIX = "causal-product-modular-independent-sha256-"
COMPONENT_SCHEMA = "causal-product-modular-component-source@v1-candidate"
KERNEL_SCHEMA = INDEPENDENT.SCHEMA
STATUS_SCHEMA = (
    "scientific-causal-product-modular-projection-status@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_JULIA_PROJECT = os.path.join(_HERE, "jl")
_JULIA_DRIVER = os.path.join(
    _JULIA_PROJECT, "causal_product_modular_projection_primary.jl")
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_causal_product_modular_projection_v1_candidate.schema.json")

_TRUE_FIELDS = (
    "fresh_release_package_loaded",
    "level_r_assurance_selected",
    "fusion_parent_assurance_bound",
    "exact_production_spec_bound",
    "primary_julia_projection_replayed",
    "independent_python_projection_replayed",
    "primary_independent_exact_projection_equal",
    "external_source_inputs_excluded",
)

_FALSE_FIELDS = (
    "complete_transitive_component_closure_established",
    "complete_runtime_closure_established",
    "durable_replay_authority",
    "source_correctness_authority",
    "source_semantics_authority",
    "external_mapping_authority",
    "external_error_authority",
    "record_disposition_authority",
    "category_admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
    "novelty_authority",
    "scientific_census_authority",
)


class CausalProductModularProjectionRejected(ValueError):
    """The package, assurance, or exact projection contract is malformed."""


class CausalProductModularProjectionInapplicable(Exception):
    """The valid category is outside the pseudo-unitary modular profile."""


class CausalProductModularProjectionOperationalUnavailable(RuntimeError):
    """A required exact runtime or backend is unavailable."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise CausalProductModularProjectionRejected(
            "product projection document is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, tag: str, body: Any) -> str:
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _reference_matches_raw(reference: dict[str, Any], raw: bytes,
                           label: str) -> None:
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductModularProjectionRejected(
            label + " is not an exact artifact reference") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalProductModularProjectionRejected(
            label + " differs from its exact bytes")


def _document_reference(
        artifact_id: str, schema: str, document: dict[str, Any]) -> dict:
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _component_reference(path: str) -> tuple[dict, bytes]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise CausalProductModularProjectionOperationalUnavailable(
            "product projection component source is unavailable") from exc
    relative = os.path.relpath(path, _REPO).replace(os.sep, "/")
    if relative.startswith("../") or relative.startswith("/"):
        raise CausalProductModularProjectionRejected(
            "product projection component escaped the repository")
    reference = CONTRACT.artifact_reference(
        "causal-product-modular-component-sha256-" + _sha256(raw),
        COMPONENT_SCHEMA, raw, media_type="text/plain")
    return reference, raw


def _component_inventory() -> tuple[list[dict], dict[str, bytes]]:
    paths = (
        __file__,
        _JULIA_DRIVER,
        os.path.join(_JULIA_PROJECT, "src", "Verify.jl"),
        os.path.join(_JULIA_PROJECT, "src", "Exact.jl"),
        INDEPENDENT.__file__,
        os.path.join(_HERE, "solver_verifier_product_exact_algebraic.py"),
        os.path.join(_HERE, "numberfield.py"),
        DBS.__file__,
        os.path.join(_JULIA_PROJECT, "Project.toml"),
        os.path.join(_JULIA_PROJECT, "Manifest.toml"),
        _SCHEMA_PATH,
    )
    references = []
    artifacts = {}
    for path in paths:
        reference, raw = _component_reference(os.path.realpath(path))
        artifact_id = reference["artifact_id"]
        prior = artifacts.get(artifact_id)
        if prior is not None and prior != raw:
            raise CI.IdentityCollisionError(
                "product projection component address collision")
        artifacts[artifact_id] = raw
        references.append(reference)
    references.sort(key=lambda row: row["artifact_id"])
    if len({row["artifact_id"] for row in references}) != len(references):
        # Equal-byte components may share one content ID.  Store one exact
        # occurrence in the component inventory instead of pretending that
        # path identity is scientific identity.
        references = [
            next(row for row in references if row["artifact_id"] == artifact_id)
            for artifact_id in sorted(artifacts)]
    return references, artifacts


@functools.lru_cache(maxsize=1)
def _load_schema() -> dict:
    try:
        with open(_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = json.load(handle)
        jsonschema.Draft202012Validator.check_schema(schema)
        return schema
    except (OSError, ValueError, jsonschema.SchemaError) as exc:
        raise CausalProductModularProjectionOperationalUnavailable(
            "product projection schema is unavailable or invalid") from exc


def _clean_julia_environment(environment: dict[str, str]) -> dict[str, str]:
    clean = {}
    for key in (
            "PATH", "LANG", "LC_ALL", "JULIA_DEPOT_PATH",
            "JULIA_LOAD_PATH", "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        value = environment.get(key)
        if isinstance(value, str) and value:
            clean[key] = value
    # HOME is operationally required by some Julia installations but is never
    # serialized into the projection or passed to any external-source loader.
    home = environment.get("HOME")
    if isinstance(home, str) and home:
        clean["HOME"] = home
    return clean


def _runtime_paths(environment: dict[str, str]) -> tuple[str, str]:
    julia = str(environment.get("JULIA_BIN", "")).strip()
    project = str(environment.get("JULIA_VERIFY_PROJECT", "")).strip()
    if not julia or not project:
        raise CausalProductModularProjectionOperationalUnavailable(
            "product projection requires configured Julia and project")
    if not os.path.isfile(julia) or not os.path.isdir(project):
        raise CausalProductModularProjectionOperationalUnavailable(
            "configured product projection runtime is unavailable")
    if os.path.realpath(project) != os.path.realpath(_JULIA_PROJECT):
        raise CausalProductModularProjectionRejected(
            "product projection Julia project differs from repository bytes")
    return julia, project


def _run_primary(spec_raw: bytes, environment: dict[str, str]) -> dict:
    julia, project = _runtime_paths(environment)
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-product-modular-projection-") as temporary:
            spec_path = os.path.join(temporary, "subject.spec.json")
            with open(spec_path, "wb") as handle:
                handle.write(spec_raw)
            completed = subprocess.run(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, _JULIA_DRIVER, spec_path,
                ],
                cwd=_REPO,
                env=_clean_julia_environment(environment),
                check=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=False)
    except OSError as exc:
        raise CausalProductModularProjectionOperationalUnavailable(
            "Julia product projection could not start") from exc
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise CausalProductModularProjectionOperationalUnavailable(
            "Julia product projection did not complete: " + detail[:1000])
    try:
        document = CI.loads_exact_json(completed.stdout.decode("utf-8"))
        if isinstance(document, dict) and document.get("schema") == STATUS_SCHEMA:
            _validate_primary_status(document)
            if document["outcome"] == "INAPPLICABLE":
                raise CausalProductModularProjectionInapplicable(
                    document["detail"] + ": " + document["classification"])
            raise CausalProductModularProjectionRejected(
                document["detail"] + ": " + document["classification"])
        return INDEPENDENT.validate_kernel(document)
    except (UnicodeDecodeError, ValueError,
            INDEPENDENT.IndependentProductModularProjectionRejected) as exc:
        raise CausalProductModularProjectionRejected(
            "Julia product projection returned an invalid kernel") from exc


def _validate_primary_status(document: dict[str, Any]) -> None:
    expected = {
        "schema", "outcome", "detail", "classification",
        "source_input_used", "external_mapping_used",
        "source_correctness_authority", "external_error_authority",
        "record_disposition_authority", "category_admission_authority",
        "release_authority", "writer_authority", "product_authority",
        "external_union_authority",
    }
    if (
            set(document) != expected or document["schema"] != STATUS_SCHEMA or
            document["outcome"] not in {
                "INAPPLICABLE", "REJECTED_LOWER_REPLAY"} or
            not isinstance(document["detail"], str) or
            not document["detail"] or
            not isinstance(document["classification"], str) or
            not document["classification"] or
            any(document[field] is not False for field in expected if
                field.endswith("_authority") or field.endswith("_used"))):
        raise CausalProductModularProjectionRejected(
            "Julia product projection status crossed its claim boundary")


def _package_context(
        resolved_package: PACKAGE.ResolvedCausalFamilyReleasePackage,
        assurance_id: str) -> dict[str, Any]:
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalFamilyReleasePackage):
        raise CausalProductModularProjectionRejected(
            "product projection requires a freshly loaded release package")
    package = resolved_package.document
    qualification = resolved_package.qualification
    if not isinstance(assurance_id, str) or not assurance_id:
        raise CausalProductModularProjectionRejected(
            "product projection assurance ID is invalid")
    matches = [
        assurance for assurance in qualification["body"]["assurances"]
        if assurance["assurance_id"] == assurance_id]
    if len(matches) != 1:
        raise CausalProductModularProjectionRejected(
            "product projection assurance is absent or repeated")
    assurance = QUALIFICATION.validate_assurance(matches[0])
    body = assurance["body"]
    if body["category_level"] != "R":
        raise CausalProductModularProjectionInapplicable(
            "modular projection requires a level-R category assurance")
    parent_ref = body["fusion_parent_assurance"]
    if parent_ref is None:
        raise CausalProductModularProjectionRejected(
            "level-R assurance omitted its exact F parent")
    parent_matches = [
        row for row in qualification["body"]["assurances"]
        if row["assurance_id"] == parent_ref["artifact_id"]]
    if len(parent_matches) != 1 or parent_matches[0]["body"][
            "category_level"] != "F":
        raise CausalProductModularProjectionRejected(
            "level-R assurance names an absent F parent")

    package_raw = CI.canonical_bytes(package)
    qualification_raw = CI.canonical_bytes(qualification)
    assurance_raw = CI.canonical_bytes(assurance)
    package_ref = _document_reference(
        package["package_id"], PACKAGE.SCHEMA, package)
    qualification_ref = QUALIFICATION.result_reference(qualification)
    assurance_ref = QUALIFICATION._assurance_reference(assurance)
    for reference, raw, label in (
            (package_ref, package_raw, "release package"),
            (qualification_ref, qualification_raw, "qualification"),
            (assurance_ref, assurance_raw, "selected assurance")):
        _reference_matches_raw(reference, raw, label)
    if (
            package["body"]["qualification_result"] != qualification_ref or
            body["source_package"] != package["body"]["source_package"]):
        raise CausalProductModularProjectionRejected(
            "selected assurance differs from its package roots")

    spec_ref = body["production_spec_v3"]
    try:
        spec_raw = resolved_package.artifact_bytes(spec_ref["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductModularProjectionRejected(
            "selected production spec is absent from the release package") \
            from exc
    _reference_matches_raw(spec_ref, spec_raw, "selected production spec")
    try:
        spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
        DBS.validate_spec_v3(spec)
    except (UnicodeDecodeError, ValueError, jsonschema.ValidationError) as exc:
        raise CausalProductModularProjectionRejected(
            "selected production spec is not exact canonical spec@v3") from exc
    if CI.canonical_bytes(spec) != spec_raw:
        raise CausalProductModularProjectionRejected(
            "selected production spec bytes are not canonical")
    if spec["indexing"] != "scalar@v1" or spec["multiplicity_free"] is not True:
        raise CausalProductModularProjectionInapplicable(
            "product projection currently applies to scalar R assurances")
    if not spec["R"] and len(spec["labels"]) > 1:
        raise CausalProductModularProjectionInapplicable(
            "selected assurance contains no nontrivial braiding data")
    return {
        "package": package,
        "package_raw": package_raw,
        "package_ref": package_ref,
        "qualification": qualification,
        "qualification_raw": qualification_raw,
        "qualification_ref": qualification_ref,
        "assurance": assurance,
        "assurance_raw": assurance_raw,
        "assurance_ref": assurance_ref,
        "parent_ref": parent_ref,
        "spec": spec,
        "spec_raw": spec_raw,
        "spec_ref": spec_ref,
    }


def eligible_r_assurance_ids(resolved_package) -> tuple[str, ...]:
    if not isinstance(
            resolved_package, PACKAGE.ResolvedCausalFamilyReleasePackage):
        raise CausalProductModularProjectionRejected(
            "assurance enumeration requires a loaded release package")
    qualification = resolved_package.qualification
    result = tuple(
        row["assurance_id"] for row in qualification["body"]["assurances"]
        if row["body"]["category_level"] == "R")
    if result != tuple(sorted(result)):
        # Qualification ordering is by presentation reference, not assurance
        # ID.  Return a deterministic set projection without changing the
        # package's scientific occurrence order.
        result = tuple(sorted(result))
    if len(result) != len(set(result)):
        raise CausalProductModularProjectionRejected(
            "loaded qualification repeats a level-R assurance")
    return result


def _require_equal_projections(primary, independent) -> tuple[dict, bytes]:
    try:
        primary = INDEPENDENT.validate_kernel(primary)
        independent = INDEPENDENT.validate_kernel(independent)
    except INDEPENDENT.IndependentProductModularProjectionRejected as exc:
        raise CausalProductModularProjectionRejected(
            "one product projection kernel is invalid") from exc
    primary_raw = CI.canonical_bytes(primary)
    independent_raw = CI.canonical_bytes(independent)
    if primary_raw != independent_raw:
        raise CausalProductModularProjectionRejected(
            "primary and independent exact modular projections disagree")
    return primary, primary_raw


def validate_result(document: dict[str, Any]) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        jsonschema.validate(exact, _load_schema())
    except jsonschema.ValidationError as exc:
        raise CausalProductModularProjectionRejected(
            "product projection violates its exact schema") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {
                "schema", "canonicalizer", "digest_algorithm",
                "projection_id", "body"} or
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(exact["body"], dict)):
        raise CausalProductModularProjectionRejected(
            "product projection envelope changed")
    body = exact["body"]
    expected = {
        "activation", "authority", "release_package",
        "qualification_result", "selected_assurance",
        "fusion_parent_assurance", "production_spec_v3",
        "mathematical_category_identity", "membership_claim",
        "primary_projection", "independent_projection",
        "component_inventory", "component_count",
        *_TRUE_FIELDS, *_FALSE_FIELDS,
    }
    if (
            set(body) != expected or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise CausalProductModularProjectionRejected(
            "product projection crossed its claim boundary")
    for reference, schema, label in (
            (body["release_package"], PACKAGE.SCHEMA, "release package"),
            (body["qualification_result"], QUALIFICATION.SCHEMA,
             "qualification result"),
            (body["selected_assurance"], QUALIFICATION.ASSURANCE_SCHEMA,
             "selected assurance"),
            (body["fusion_parent_assurance"],
             QUALIFICATION.ASSURANCE_SCHEMA, "F parent assurance"),
            (body["production_spec_v3"], DBS.SPEC_V3,
             "production spec"),
            (body["primary_projection"], KERNEL_SCHEMA,
             "primary projection"),
            (body["independent_projection"], KERNEL_SCHEMA,
             "independent projection")):
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalProductModularProjectionRejected(
                label + " reference is invalid") from exc
        if reference["artifact_schema"] != schema:
            raise CausalProductModularProjectionRejected(
                label + " changed artifact profile")
    if body["primary_projection"]["sha256"] != body[
            "independent_projection"]["sha256"]:
        raise CausalProductModularProjectionRejected(
            "primary and independent projection bytes differ")
    try:
        RELEASE.validate_mathematical_identity(
            body["mathematical_category_identity"], expected_level="R")
        RELEASE.validate_membership(body["membership_claim"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductModularProjectionRejected(
            "product projection category identity or membership is invalid") \
            from exc
    membership = body["membership_claim"]["canonical_identity"]["payload"]
    if (
            membership["category_level"] != "R" or
            not RELEASE.CI.compare_identity_for_write(
                membership["mathematical_category_identity"],
                body["mathematical_category_identity"])):
        raise CausalProductModularProjectionRejected(
            "product projection membership changed category identity")
    inventory = body["component_inventory"]
    if (
            not isinstance(inventory, list) or not inventory or
            inventory != sorted(inventory, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in inventory}) != len(inventory) or
            body["component_count"] != len(inventory)):
        raise CausalProductModularProjectionRejected(
            "product projection component inventory changed")
    for reference in inventory:
        try:
            CONTRACT._validate_artifact_reference(reference)
        except (KeyError, TypeError, ValueError) as exc:
            raise CausalProductModularProjectionRejected(
                "product projection component reference is invalid") from exc
        if reference["artifact_schema"] != COMPONENT_SCHEMA:
            raise CausalProductModularProjectionRejected(
                "product projection component profile changed")
    if exact["projection_id"] != _content_id(
            RESULT_PREFIX, RESULT_TAG, body):
        raise CausalProductModularProjectionRejected(
            "product projection address changed")
    return exact


class CausalProductModularProjectionExecution:
    """Immutable process-local projection and exact direct artifacts."""

    __slots__ = ("_result_raw", "_artifacts", "_sealed")

    def __init__(self, result, artifacts, *, _factory=False):
        if _factory is not _EXECUTION_FACTORY:
            raise CausalProductModularProjectionRejected(
                "product projection execution lacks its exact factory")
        validated = validate_result(result)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(validated))
        object.__setattr__(self, "_artifacts", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("product projection execution is immutable")

    def __reduce__(self):
        raise TypeError("product projection execution is process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifacts[artifact_id]
        except KeyError as exc:
            raise CausalProductModularProjectionRejected(
                "artifact is outside the product projection") from exc


_EXECUTION_FACTORY = object()


def execute_projection(
        resolved_package, assurance_id: str, *, environment=None):
    """Build one exact source-blind product projection through two engines."""
    context = _package_context(resolved_package, assurance_id)
    scientific_environment = dict(os.environ if environment is None else environment)
    primary = _run_primary(context["spec_raw"], scientific_environment)
    try:
        independent = INDEPENDENT.project(context["spec"])
    except INDEPENDENT.IndependentProductModularProjectionInapplicable as exc:
        raise CausalProductModularProjectionInapplicable(str(exc)) from exc
    except INDEPENDENT.IndependentProductModularProjectionOperationalUnavailable \
            as exc:
        raise CausalProductModularProjectionOperationalUnavailable(
            str(exc)) from exc
    except INDEPENDENT.IndependentProductModularProjectionRejected as exc:
        raise CausalProductModularProjectionRejected(str(exc)) from exc
    primary, primary_raw = _require_equal_projections(primary, independent)
    independent_raw = primary_raw

    primary_ref = CONTRACT.artifact_reference(
        PRIMARY_KERNEL_PREFIX + _sha256(primary_raw), KERNEL_SCHEMA,
        primary_raw)
    independent_ref = CONTRACT.artifact_reference(
        INDEPENDENT_KERNEL_PREFIX + _sha256(independent_raw), KERNEL_SCHEMA,
        independent_raw)
    components, component_artifacts = _component_inventory()
    assurance_body = context["assurance"]["body"]
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "release_package": context["package_ref"],
        "qualification_result": context["qualification_ref"],
        "selected_assurance": context["assurance_ref"],
        "fusion_parent_assurance": context["parent_ref"],
        "production_spec_v3": context["spec_ref"],
        "mathematical_category_identity": _copy_exact(
            assurance_body["mathematical_category_identity"]),
        "membership_claim": _copy_exact(assurance_body["membership_claim"]),
        "primary_projection": primary_ref,
        "independent_projection": independent_ref,
        "component_inventory": components,
        "component_count": len(components),
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    result = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "projection_id": _content_id(RESULT_PREFIX, RESULT_TAG, body),
        "body": body,
    }
    validate_result(result)
    artifacts = dict(component_artifacts)
    for reference, raw in (
            (context["package_ref"], context["package_raw"]),
            (context["qualification_ref"], context["qualification_raw"]),
            (context["assurance_ref"], context["assurance_raw"]),
            (context["spec_ref"], context["spec_raw"]),
            (primary_ref, primary_raw),
            (independent_ref, independent_raw)):
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise CI.IdentityCollisionError(
                "product projection artifact address collision")
        artifacts[reference["artifact_id"]] = raw
    result_raw = CI.canonical_bytes(result)
    result_ref = CONTRACT.artifact_reference(
        result["projection_id"], SCHEMA, result_raw)
    artifacts[result_ref["artifact_id"]] = result_raw
    return CausalProductModularProjectionExecution(
        result, artifacts, _factory=_EXECUTION_FACTORY)
