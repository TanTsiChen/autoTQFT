"""Freeze explicit realization-role inputs; category export uses public readers.

This is a local research-task snapshot, not a category or phase admission
format. The operator selects sources; the agent can only read their snapshots.
Independent-context check tasks bind a principle or model/source pair and do
not require category data or import another role's complete history.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

from autotqft.realization.category_input import export_category_input
from autotqft.evidence.finite_symmetry import read_retained_artifact
from autotqft.lattice.expressions import load


KINDS = {"category", "brief", "reference", "physical_interpretation",
         "blind_feedback", "numerical_evidence", "target_aware_analysis", "proposal_check", "predecessor",
         "construction_history", "construction_check", "research_policy", "check_subject"}
SYMBOLIC_KINDS = {"physical", "symbolic_spec", "symbolic_subject", "brief", "kernel", "tool_history", "reference", "target_context"}
_REPO = Path(__file__).resolve().parents[3]
REFERENCES = {
    "authoring.md": "docs/design/lattice-model-authoring-template.md",
    "model-contract.md": "docs/design/lattice-model-contract-draft.md",
    "model-schema.json": "harness/contracts/lattice-model.v2.schema.json",
}


def artifact_name(name, *, allow_pdf=False, allow_binary=False):
    """Accept a flat data-file name, never a path or executable file."""
    extensions = ["json", "md", "txt"] + (["pdf"] if allow_pdf else []) + (["bin"] if allow_binary else [])
    if (not isinstance(name, str) or
            not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*\.(" + "|".join(extensions) + ")", name)):
        raise ValueError("Use a flat " + ", ".join("." + ext for ext in extensions) + " artifact name.")
    return name


def json_text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2,
                      allow_nan=False) + "\n"


def binding(raw):
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def reference_name(resource, raw, *, prefix):
    """Preserve an original research payload as text, PDF or opaque binary.

    The caller retains the original resource name and byte binding in its
    index. This does not decode arrays, extract text or give data code authority.
    """
    suffix = Path(resource).suffix.lower()
    if suffix not in {".pdf", ".bin"}:
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            suffix = ".bin"
        else:
            suffix = suffix if suffix in {".json", ".md", ".txt"} else ".txt"
    return artifact_name(prefix + "-" + binding(raw)["sha256"] + suffix,
                         allow_pdf=True, allow_binary=True)


def text_resource_name(resource, raw, *, prefix, allow_pdf=False):
    """Name original text in the existing task namespace without converting it.

    The caller binds the original resource and bytes. HTML, TeX and other
    UTF-8 sources use a .txt carrier; no extraction, rendering or execution
    occurs. Explicitly enabled original PDF references retain their bytes;
    other binary sources still need a text extraction.
    """
    message = "Check requests need text materials; select a retained extraction for a binary source."
    suffix = Path(resource).suffix
    if suffix.lower() == ".pdf":
        if allow_pdf and raw.startswith(b"%PDF-"):
            return artifact_name(prefix + "-" + binding(raw)["sha256"] + ".pdf", allow_pdf=True)
        raise ValueError(message)
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(message) from exc
    suffix = suffix if suffix in {".json", ".md", ".txt"} else ".txt"
    return artifact_name(prefix + "-" + binding(raw)["sha256"] + suffix)


JSON_SELECTION = {"type": "array", "items": {"oneOf": [
    {"type": "string"}, {"type": "integer", "minimum": 0}]},
    "description": "Optional exact JSON object keys and array indices, e.g. [\"files\",0]. An empty path selects the root and reports its member keys or element count. Keep the same path when following next_offset. No search, evaluation or indirect resource access."}
JSON_SELECTIONS = {"type": "array", "items": JSON_SELECTION, "minItems": 1, "maxItems": 8,
    "description": "Read up to eight exact paths in this one JSON resource. Use instead of json_path. Returns ordered selections with individual text, binding and next_offset; characters and offset apply to each. Continue a selection with the ordinary json_path read. Any absent path refuses the whole request."}


def text_page(raw, params, *, default_characters, max_characters):
    """Page already authorized bytes or an exact JSON value, without following paths.

    Role owners choose the resource and page limits. Selection retains the whole
    resource binding and does not summarize or certify unselected evidence.
    """
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Binary resource; read its extracted text or use it as a diagnostic input.") from exc
    ref = binding(raw)
    offset = params.get("offset", 0)
    count = min(params.get("characters", default_characters), max_characters)

    def page(text, selection):
        if offset > len(text):
            raise ValueError("Offset exceeds resource length.")
        end = min(len(text), offset + count)
        return {**ref, **selection, "text": text[offset:end],
                "total_characters": len(text), "offset": offset,
                "next_offset": end if end < len(text) else None}

    multiple = "json_paths" in params
    if multiple and "json_path" in params:
        raise ValueError("Choose json_path or json_paths, not both.")
    if multiple and (not isinstance(params["json_paths"], list) or
                     not 1 <= len(params["json_paths"]) <= 8):
        raise ValueError("json_paths requires one to eight exact paths.")
    if "json_path" in params or multiple:
        def pairs(items):
            if len(items) != len(dict(items)):
                raise ValueError("Duplicate JSON keys make a selected value ambiguous.")
            return dict(items)

        def nonfinite(value):
            raise ValueError("Nonfinite JSON values cannot be selected.")

        root = json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)

        def selected(path):
            if not isinstance(path, list):
                raise ValueError("A JSON path must be a list of object keys or array indices.")
            value = root
            for step in path:
                if isinstance(value, dict) and isinstance(step, str) and step in value:
                    value = value[step]
                elif isinstance(value, list) and type(step) is int and 0 <= step < len(value):
                    value = value[step]
                else:
                    raise ValueError("The requested JSON key or array index is absent.")
            selection = {"json_path": list(path)}
            if isinstance(value, dict):
                selection["member_keys"] = list(value)
            elif isinstance(value, list):
                selection["element_count"] = len(value)
            return page(json_text(value), selection)

        if multiple:
            return {**ref, "selections": [selected(path) for path in params["json_paths"]]}
        return selected(params["json_path"])
    return page(text, {})


def read_proposal_check(raw, subject):
    """Read a source/model check; retain the existing physical proposal boundary."""
    return read_scoped_check(raw, {key: subject[key] for key in ("model_binding", "source_binding")})


def read_scoped_check(raw, expected, *, require_roles=False):
    """Check a supplied review's structure and exact subject, not its science.

    A trusted check producer must qualify its own implementation and scope.
    These fields neither discover a checker nor authorize supplied code.
    """
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("Duplicate proposal-check JSON key.")
            result[key] = value
        return result

    report = json.loads(raw, object_pairs_hook=pairs)
    json_text(report)  # Reject nonfinite values throughout the report.
    if (not isinstance(report, dict) or report.get("subject") != expected or
            report.get("phase_assessment") != "not_assessed"):
        label = "this model/source" if set(expected) == {"model_binding", "source_binding"} else "the exact subject"
        raise ValueError("Check must bind " + label + " and carry no phase assessment.")
    checker = report.get("checker")
    if (not isinstance(checker, dict) or not isinstance(checker.get("name"), str) or
            not checker["name"].strip() or not isinstance(checker.get("source_binding"), dict)):
        raise ValueError("A proposal check must identify its producer and source binding.")
    ref = checker["source_binding"]
    if (set(ref) != {"sha256", "byte_count"} or not isinstance(ref["sha256"], str) or
            not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]) or
            type(ref["byte_count"]) is not int or ref["byte_count"] < 1):
        raise ValueError("Invalid checker source binding.")
    checks = report.get("checks")
    if not isinstance(checks, list) or not checks:
        raise ValueError("A proposal check must preserve explicit scoped outcomes.")
    ids = set()
    for check in checks:
        if (not isinstance(check, dict) or any(not isinstance(check.get(k), str) or
                not check[k].strip() for k in ("id", "area", "status", "claim", "scope")) or
                check["id"] in ids or check["area"] not in {
                    "definition", "source_fidelity", "physical_constraint", "mechanism"} or
                check["status"] not in {"passed", "failed", "unsupported", "not_checked",
                                       "unresolved", "implementation_failure"} or
                "findings" not in check):
            raise ValueError("Malformed or unscoped proposal-check outcome.")
        ids.add(check["id"])
        role = check.get("role")
        if role is None and not require_roles:
            # Historical absence stays absent. Never infer a control from prose.
            continue
        if role == "subject_claim":
            if check.get("subject") != expected or "expected_status" in check:
                raise ValueError("A subject claim must bind this report's subject, without a control expectation.")
        elif role in {"control", "diagnostic"}:
            ref = check.get("subject")
            if (not isinstance(ref, dict) or set(ref) != {"resource", "sha256", "byte_count"}
                    or not isinstance(ref["resource"], str) or not ref["resource"].strip()
                    or not isinstance(ref["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"])
                    or type(ref["byte_count"]) is not int or ref["byte_count"] < 1):
                raise ValueError("A control or diagnostic must bind its explicit input or proposition resource.")
            if (role == "control" and check.get("expected_status") not in {"passed", "failed"}
                    or role == "diagnostic" and "expected_status" in check):
                raise ValueError("Only a control specifies expected_status, either passed or failed.")
        else:
            raise ValueError("Every new check row needs role subject_claim, control or diagnostic.")
    return report


def definition_or_source_defects(report):
    """Route failed subject claims conservatively; this does not qualify conformance.

    Unlabelled historical failures keep their prior routing. An explicit control
    or diagnostic is not a conclusion about the submitted model. Their failures
    remain available to qualification and research consumers.
    """
    return [row for row in report["checks"]
            if row.get("role") in {None, "subject_claim"}
            and row["area"] in {"definition", "source_fidelity"} and row["status"] == "failed"]


def research_policy(manifest, files):
    """Read the frozen proposer's retrieval permission, including historical defaults.

    This controls new literature access, not prior knowledge or supplied sources.
    Imported historical policies are references; only the destination task's
    explicitly typed policy controls its proposer.
    """
    names = [e["name"] for e in manifest["files"] if e["kind"] == "research_policy"]
    if not names:
        return {"literature_access": "enabled"}
    if len(names) != 1:
        raise ValueError("A task has at most one active research policy.")

    def pairs(items):
        if len(items) != len(dict(items)):
            raise ValueError("Duplicate research-policy JSON key.")
        return dict(items)

    policy = json.loads(files[names[0]], object_pairs_hook=pairs)
    if (not isinstance(policy, dict) or set(policy) != {"literature_access"} or
            not isinstance(policy["literature_access"], str) or
            policy["literature_access"] not in {"enabled", "disabled"}):
        raise ValueError("Research policy requires literature_access: enabled or disabled.")
    return policy


def read_task(root, *, role="lattice_proposer"):
    """Reopen every bound input; no symlinks, omitted bytes or extra readers."""
    root = Path(root).resolve(strict=True)
    manifest_path = root / "inputs.json"
    if manifest_path.is_symlink():
        raise ValueError("Task manifest must be a regular file.")
    raw_manifest = manifest_path.read_bytes()
    manifest = load(manifest_path)
    if (not isinstance(manifest, dict) or set(manifest) != {"role", "files"} or
            manifest["role"] != role or role not in {"lattice_proposer", "target_comparison", "proposal_check", "symbolic_research"} or
            not isinstance(manifest["files"], list)):
        raise ValueError("Expected inputs for the selected research role.")
    files = {}
    names = set()
    for entry in manifest["files"]:
        if (not isinstance(entry, dict) or set(entry) != {"name", "kind", "sha256", "byte_count"} or
                type(entry["byte_count"]) is not int or not isinstance(entry["kind"], str)):
            raise ValueError("Invalid input binding.")
        name = artifact_name(entry["name"], allow_pdf=entry["kind"] == "reference", allow_binary=entry["kind"] == "reference")
        folded = name.casefold()
        if (folded in names or entry["kind"] not in (SYMBOLIC_KINDS if role == "symbolic_research" else KINDS) or
                folded == "inputs.json"):
            raise ValueError("Invalid or duplicate task input.")
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Task inputs must be regular files.")
        raw = path.read_bytes()
        if binding(raw) != {k: entry[k] for k in ("sha256", "byte_count")}:
            raise ValueError("Task input bytes changed: " + name)
        if not name.endswith((".pdf", ".bin")):
            raw.decode("utf-8")
        files[name] = raw
        names.add(folded)
    kinds = {entry["name"]: entry["kind"] for entry in manifest["files"]}
    if role == "proposal_check":
        if (kinds.get("subject.json") != "check_subject" or kinds.get("brief.md") != "brief" or
                not set(kinds.values()) <= {"brief", "reference", "check_subject"}):
            raise ValueError("A check task contains an explicit subject, brief and selected references only.")
    elif role == "symbolic_research":
        required = {"model.json": "physical", "spec.json": "symbolic_spec", "subject.json": "symbolic_subject", "brief.md": "brief"}
        if any(kinds.get(name) != kind for name, kind in required.items()):
            raise ValueError("A symbolic task requires its physical model, specification, subject and brief.")
    elif kinds.get("category.json") != "category" or kinds.get("brief.md") != "brief":
        raise ValueError("A category input and research brief are required.")
    research_policy(manifest, files)
    return manifest, files, raw_manifest


def freeze_task(output, *, role, files):
    """Write typed text inputs and optional original binary references for one role."""
    if role not in {"lattice_proposer", "target_comparison", "proposal_check", "symbolic_research"}:
        raise ValueError("Unknown research role.")
    for name, (kind, raw) in files.items():
        artifact_name(name, allow_pdf=kind == "reference", allow_binary=kind == "reference")
        if kind not in (SYMBOLIC_KINDS if role == "symbolic_research" else KINDS) or name == "inputs.json":
            raise ValueError("Invalid task resource.")
        if not name.endswith((".pdf", ".bin")):
            raw.decode("utf-8")
    manifest = {"role": role, "files": [
        {"name": name, "kind": kind, **binding(raw)}
        for name, (kind, raw) in files.items()]}
    research_policy(manifest, {name: raw for name, (_, raw) in files.items()})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for name, (_, raw) in files.items():
        (output / name).write_bytes(raw)
    (output / "inputs.json").write_text(json_text(manifest), encoding="utf-8")
    read_task(output, role=role)
    return manifest


def prepare_lattice_task(output, *, category_root, brief, interpretation=None,
                         interpretation_profile=None, resources=(), literature_access=None,
                         allow_uninterpreted=False):
    """Freeze verified category data and selected research resources in a fresh root.

    Each resource is (flat name, kind, path or bytes); only PDF references may
    contain non-UTF-8 bytes. Feedback is supplied by its
    owning stage; snapshot integrity does not qualify that stage's science
    or assert that its original execution was target blind.
    """
    if interpretation is not None and interpretation_profile is not None:
        raise ValueError("Select a supplied interpretation or an implemented profile, not both.")
    category = export_category_input(category_root)
    files = {"category.json": ("category", json_text(category).encode("utf-8")),
             "brief.md": ("brief", Path(brief).read_bytes())}
    if not files["brief.md"][1].decode("utf-8").strip():
        raise ValueError("A nonempty research brief is required.")
    selected = [(name, "reference", _REPO / path) for name, path in REFERENCES.items()]
    context = category.get("construction_context")
    if context and context["recorded_construction"]["availability"] == "retained_v3":
        references = {**category["retained_result"]["body"]["artifacts"],
                      **context["recorded_construction"]["references"],
                      "result": category["retained_result_reference"]}
        readable = []
        for role, ref in references.items():
            name = "retained-" + role + ".json"
            selected.append((name, "reference", read_retained_artifact(category_root, ref)))
            readable.append({"role": role, "reference": ref, "resource": name})
        selected.append(("construction-context.json", "reference", json_text({
            "subject": context["subject"], "category_resource": "category.json",
            "resources": readable,
            "scope": "Original retained members listed here are readable task resources. Typed structures and their checks remain in category.json. Other nested references, including implementation provenance, are not advertised as readable; this index grants no scientific authority.",
        }).encode("utf-8")))
    if literature_access is not None:
        selected.append(("research-policy.json", "research_policy",
                         json_text({"literature_access": literature_access}).encode()))
    if interpretation_profile is not None:
        from autotqft.realization.tqft_interpretation import (
            InterpretationUnavailable, interpret_retained_category)
        interpreted = interpret_retained_category(category_root, profile=interpretation_profile)
        if interpreted["retained_result_reference"] != category["retained_result_reference"]:
            raise ValueError("The interpretation and category input must bind the same retained result.")
        if interpreted["status"] != "interpreted" and not allow_uninterpreted:
            raise InterpretationUnavailable(interpreted)
        selected.append(("interpretation.json", "physical_interpretation",
                         json_text(interpreted).encode("utf-8")))
    if interpretation is not None:
        from autotqft.realization.tqft_interpretation import check_supplied_interpretation
        interpretation = interpretation if isinstance(interpretation, bytes) else Path(interpretation).read_bytes()
        check_supplied_interpretation(interpretation, category)
        selected.append(("interpretation.json", "physical_interpretation", interpretation))
    selected.extend(resources)
    for name, kind, path in selected:
        artifact_name(name, allow_pdf=kind == "reference", allow_binary=kind == "reference")
        if (name.casefold() in {n.casefold() for n in files} or name.casefold() == "inputs.json" or
                kind not in KINDS - {"category", "brief"}):
            raise ValueError("Invalid or duplicate resource: " + name)
        raw = path if isinstance(path, bytes) else Path(path).read_bytes()
        files[name] = (kind, raw)
    output = Path(output).absolute()
    source = Path(category_root).resolve(strict=True)
    if output.resolve().is_relative_to(source):
        raise ValueError("Task output must be outside retained category evidence.")
    return freeze_task(output, role="lattice_proposer", files=files)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--category-root", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--interpretation")
    parser.add_argument("--interpretation-profile")
    parser.add_argument("--allow-uninterpreted", action="store_true", help="Keep an unsupported profile as explicit nonprediction data and allow construction research.")
    parser.add_argument("--literature-access", choices=("enabled", "disabled"))
    parser.add_argument("--output", required=True)
    for flag in ("reference", "blind-feedback", "target-aware-analysis"):
        parser.add_argument("--" + flag, action="append", default=[], metavar="NAME=FILE")
    args = parser.parse_args(argv)
    resources = []
    try:
        for key in ("reference", "blind_feedback", "target_aware_analysis"):
            for item in getattr(args, key):
                name, path = item.split("=", 1)
                resources.append((name, key, path))
        manifest = prepare_lattice_task(args.output, category_root=args.category_root,
                                       brief=args.brief, interpretation=args.interpretation,
                                       interpretation_profile=args.interpretation_profile,
                                       allow_uninterpreted=args.allow_uninterpreted,
                                       resources=resources, literature_access=args.literature_access)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json_text(manifest), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
