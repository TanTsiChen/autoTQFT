"""Independent-context check production; every generated check remains untrusted.

This role receives explicitly selected subjects, uses the existing confined
calculation backend, and produces the existing scoped report. It cannot propose
models, read another role, launch a numerical study, or qualify its own checker.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import jsonschema

from autotqft.backends import confined
from autotqft.realization import lattice_research
from autotqft.realization.lattice_task import (
    JSON_SELECTION, JSON_SELECTIONS, artifact_name, binding, freeze_task, json_text,
    read_scoped_check, read_task, text_page)
from autotqft.search.programs import AUTHORITY
from autotqft.realization.resource_read import FileBytes, write_file

TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
SUBJECTS = ({"principle_binding"}, {"model_binding", "source_binding"})


def json_data(raw):
    def pairs(items):
        if len(items) != len(dict(items)):
            raise ValueError("Duplicate check JSON key.")
        return dict(items)
    value = json.loads(raw, object_pairs_hook=pairs)
    json_text(value)
    return value


def subject_bindings(files):
    """Bind the exact supplied claim/model; this authenticates no scientific origin."""
    index = json_data(files["subject.json"])
    if not isinstance(index, dict) or set(index) not in SUBJECTS:
        raise ValueError("Select one principle or one model/source pair.")
    result = {}
    for key, ref in index.items():
        if not isinstance(ref, dict) or set(ref) != {"name", "sha256", "byte_count"}:
            raise ValueError("A check subject needs a bound input file.")
        name = artifact_name(ref["name"])
        if type(ref["byte_count"]) is not int or not isinstance(ref["sha256"], str):
            raise ValueError("Invalid check subject binding types.")
        expected = {k: ref[k] for k in ("sha256", "byte_count")}
        if name in {"subject.json", "brief.md"} or name not in files or binding(files[name]) != expected:
            raise ValueError("Missing or changed check subject.")
        result[key] = expected
    return result


def prepare_check_task(output, *, brief, subjects, references=()):
    """Freeze an explicit check request without importing a proposer's whole history.

subjects maps the existing subject-binding keys to (flat name, bytes) pairs.
References are selected (flat name, bytes) pairs, never recursively followed.
The caller owns scientific selection and exposure; a filename is not a firewall.
"""
    if set(subjects) not in SUBJECTS or not brief.strip():
        raise ValueError("A nonempty brief and an explicit check subject are required.")
    files = {"brief.md": ("brief", brief.encode("utf-8"))}
    index = {}
    for key, (name, raw) in subjects.items():
        artifact_name(name)
        if name.casefold() in {n.casefold() for n in files} | {"subject.json", "inputs.json"}:
            raise ValueError("Duplicate or reserved check input name.")
        files[name] = ("check_subject", raw)
        index[key] = {"name": name, **binding(raw)}
    files["subject.json"] = ("check_subject", json_text(index).encode())
    for name, raw in references:
        artifact_name(name, allow_pdf=True, allow_binary=True)
        if name.casefold() in {n.casefold() for n in files} | {"inputs.json"}:
            raise ValueError("Duplicate or reserved check reference name.")
        files[name] = ("reference", raw)
    subject_bindings({name: raw for name, (_, raw) in files.items()})
    return freeze_task(output, role="proposal_check", files=files)


def reopen_check_run(run, task):
    """Reopen the requested check and all its calculation/evidence bytes.

    A completed report remains unqualified. This reader checks correspondence
    and retention; it does not certify the generated checker or its conclusions.
    """
    from autotqft.realization.study_handoff import read_file

    root = Path(run) / "checks"
    expected = read_task(task, role="proposal_check")
    actual = read_task(root / "inputs", role="proposal_check")
    if actual != expected:
        raise ValueError("The check run did not consume its prepared inputs.")
    worker = json_data(read_file(run, "worker/ledger.json"))
    ledger = worker["proposal_check"]
    if ledger["input_binding"] != binding(actual[2]):
        raise ValueError("The check ledger changed its input binding.")
    ref = ledger["report"]
    if not ref or ref["resource"] != "report.json":
        raise ValueError("The check run has no frozen report.")
    raw = read_file(root, ref["resource"], ref)
    report = read_scoped_check(raw, subject_bindings(actual[1]))
    if report.get("qualification") != "required_separately":
        raise ValueError("Generated checks cannot qualify themselves.")
    resources = {"inputs/" + name: {"resource": "inputs/" + name, **binding(raw)}
                 for name, raw in actual[1].items()}
    resources[ref["resource"]] = ref
    evidence = report["evidence"]
    for item in evidence:
        read_file(root, item["resource"], item, check_only=True)
        resources[item["resource"]] = item
    for row in report["checks"]:
        if row.get("role") in {"control", "diagnostic"} and row["subject"] not in evidence:
            raise ValueError("A check row's explicit subject is missing from its retained evidence.")
    if not any({k: item[k] for k in ("sha256", "byte_count")} == report["checker"]["source_binding"]
               for item in evidence):
        raise ValueError("The report omitted its bound checker source.")
    for ordinal, item in enumerate(ledger["calculations"], 1):
        prefix = "calculations/%04d/" % ordinal
        if item["resource"] != prefix + "record.json":
            raise ValueError("Changed check-calculation order.")
        record = json_data(read_file(root, item["resource"], item))
        resources[item["resource"]] = item
        for material in record["files"]:
            if not material["resource"].startswith(prefix):
                raise ValueError("A check calculation cites another calculation's files.")
            read_file(root, material["resource"], material, check_only=True)
            resources[material["resource"]] = material
    directory = root / "calculations"
    if directory.exists() and {p.name for p in directory.iterdir()} != {
            "%04d" % i for i in range(1, len(ledger["calculations"]) + 1)}:
        raise ValueError("A check calculation is missing from the recorded history.")
    return {"report": report, "binding": binding(raw), "calculations": ledger["calculations"],
            "resources": list(resources.values()),
            "request_errors": [{k: e.get(k) for k in ("method", "class", "reason")} for e in worker["errors"]],
            "input_binding": binding(actual[2]), "authority": "retention_only; qualification_required_separately"}


def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {},
                  "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import WorkerRefused
            error = next(jsonschema.Draft202012Validator(schema).iter_errors(params), None)
            if error is not None:
                raise WorkerRefused("invalid_request", error.message[:300])
            try:
                return {"authority": AUTHORITY, **function(params, worker.check_session)}
            except (ValueError, KeyError) as exc:
                raise WorkerRefused("invalid_request", str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", type(exc).__name__) from exc
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


class Session:
    def __init__(self, run_root, task_root):
        if not run_root or not task_root:
            raise ValueError("A fresh check session and prepared inputs are required.")
        manifest, files, raw_manifest = read_task(task_root, role="proposal_check")
        self.subject = subject_bindings(files)
        self.root = Path(run_root) / "checks"
        self.root.mkdir(exist_ok=False)
        self.resources, self.drafts = {}, {}
        self.ledger = {"input_binding": binding(raw_manifest), "calculations": [], "report": None}
        for name, raw in {**files, "inputs.json": raw_manifest}.items():
            self.store("inputs/" + name, raw)

    def store(self, key, raw):
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        if any(p.is_symlink() for p in (self.root, path.parent, path)):
            raise ValueError("Check artifacts must be private regular files.")
        self.resources[key] = write_file(path, raw)
        return {"resource": key, **binding(raw)}

    def material(self, key):
        if key.startswith("drafts/"):
            return self.drafts[artifact_name(key[7:])]
        if key not in self.resources:
            raise ValueError("Unknown resource; read the catalogue.")
        return self.resources[key]

    def mutable(self):
        if self.ledger["report"] is not None:
            raise ValueError("This check report is already frozen; prepare a fresh task for further work.")

    def record_calculation(self, result, files):
        """Retain either generated diagnostics or public-interpreter actions."""
        self.mutable()
        prefix = "calculations/%04d/" % (len(self.ledger["calculations"]) + 1)
        record = {**result, "files": [self.store(prefix + name, raw) for name, raw in files.items()],
                  "scientific_authority": "unqualified_check_calculation"}
        ref = self.store(prefix + "record.json", json_text(record).encode())
        self.ledger["calculations"].append(ref)
        return {**ref, **record}


@verb({"offset": {"type": "integer", "minimum": 0},
       "count": {"type": "integer", "minimum": 1, "maximum": 50}})
def describe(params, session):
    """Page the fixed check inputs and retained calculations; no other role is readable."""
    rows = list(session.resources.items())
    start = params.get("offset", 0)
    if start > len(rows):
        raise ValueError("Offset exceeds resource count.")
    end = min(len(rows), start + params.get("count", 25))
    return {"role": "proposal_check", "subject": session.subject,
            "resources": [{"resource": k, **binding(v)} for k, v in rows[start:end]],
            "total_resources": len(rows), "next_offset": end if end < len(rows) else None,
            "drafts": sorted(session.drafts), "report": session.ledger["report"],
            "report_rows": "Each row needs role=subject_claim for a conclusion about the supplied subject, or role=control/diagnostic with subject_resource naming explicit bytes. A control also needs expected_status=passed/failed. Status is the observed outcome of that row's claim; an expected failed control is not a failed candidate. The host binds the selected subject and retains it as evidence. Historical unlabelled rows remain unlabelled.",
            "execution": confined.execution_capability(),
            "physical_action": "action evaluates complete H|ket> for self-selected product states using the existing interpreter. Compare with an independently derived source action; shared interpreter use is not algorithmic independence.",
            "limits": "Unqualified check production; no model proposal, numerical study, code adoption or scientific admission."}


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": {"type": "integer", "minimum": 1, "maximum": 16000},
       "json_path": JSON_SELECTION, "json_paths": JSON_SELECTIONS,
       **lattice_research.PDF_VIEW_PARAMETERS}, ("resource",))
def read(params, session):
    """Read bound text/JSON, or render a supplied original PDF using pdf_page and optional dpi.

    The original binding and unselected bytes remain available. Navigation is
    not evidence of unexamined fields or an independent scientific assessment.
    """
    raw = session.material(params["resource"])
    if params["resource"].endswith(".pdf"):
        return {"resource": params["resource"], **lattice_research.pdf_page(raw, params)}
    if "pdf_page" in params or "dpi" in params:
        raise ValueError("PDF viewing options require an original PDF resource.")
    return {"resource": params["resource"],
            **text_page(raw, params, default_characters=12000, max_characters=16000)}


@verb({"name": TEXT, "text": {"type": "string"}}, ("name", "text"))
def write(params, session):
    """Write a private draft; Python programs use .txt and run only through calculate."""
    session.mutable()
    name = artifact_name(params["name"])
    if any(n.casefold() == name.casefold() and n != name for n in session.drafts):
        raise ValueError("Case-aliased draft name.")
    raw = params["text"].encode("utf-8")
    session.drafts[name] = raw
    return {"resource": "drafts/" + name, **binding(raw)}


@verb({"code": {**TEXT, "description": "Python draft name, drafts/NAME or an exact immutable resource ID. Retained code can run with new copied inputs in the same confinement; reuse is not independent qualification."}, "inputs": {"type": "array", "maxItems": 16, "items": {
    "type": "object", "properties": {"name": TEXT, "resource": TEXT},
    "required": ["name", "resource"], "additionalProperties": False},
    "description": "Copy original registered bytes under flat .json/.md/.txt/.pdf/.bin filenames in the calculation working directory. Names do not convert or validate their contents."},
    "outputs": {"type": "array", "maxItems": 8, "uniqueItems": True, "items": TEXT},
    "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}, ("code",))
def calculate(params, session):
    """Execute draft or retained Python with explicit copied inputs; retain outputs, failures and costs."""
    session.mutable()
    key = params["code"]
    code = session.material("drafts/" + key if key in session.drafts else key)
    inputs, refs = {}, []
    for item in params.get("inputs", []):
        name = artifact_name(item["name"], allow_pdf=True, allow_binary=True)
        if name.casefold() in {n.casefold() for n in inputs}:
            raise ValueError("Case-aliased or duplicate calculation input.")
        raw = session.material(item["resource"])
        inputs[name] = raw
        refs.append({**item, **binding(raw)})
    outputs = [artifact_name(name) for name in params.get("outputs", [])]
    result, files = confined.isolated_python(code, inputs, outputs, seconds=params.get("seconds", 30))
    return session.record_calculation({**result, "code_binding": binding(code), "input_bindings": refs}, files)


@verb(lattice_research.PHYSICAL_ACTION_PARAMETERS, ("model", "states"))
def action(params, session):
    """Evaluate complete exact H|ket> on your selected states with the public interpreter.

    Read output-action.json for ordered factors and every destination, including
    transitions outside the selected inputs. Use this implementation side of
    a conformance check alongside an independently derived source action.
    Sharing the interpreter with the lattice proposer is not an independent
    algorithm or source proof. No basis enumeration, eigensolve or phase verdict.
    """
    session.mutable()
    key = params["model"]
    raw = session.material("drafts/" + key if key in session.drafts else key)
    states = params["states"]
    if isinstance(states, str):
        states = session.material("drafts/" + states if states in session.drafts else states)
    result, files = lattice_research.physical_action(raw, states, seconds=params.get("seconds", 30))
    if isinstance(params["states"], str):
        result["states_resource"] = params["states"]
    return session.record_calculation({**result, "operation": "model_action", "model_resource": key}, files)


@verb({"report": {**TEXT, "description": "JSON draft name or the drafts/NAME resource returned by write."},
       "checker": TEXT, "evidence": {"type": "array", "minItems": 1,
       "uniqueItems": True, "items": TEXT}}, ("report", "checker", "evidence"))
def report(params, session):
    """Freeze an existing scoped-check report with exact subject, code and evidence bindings.

The report draft contains checks and phase_assessment=not_assessed. The host
binds its subject and checker source; structure and retention do not qualify
the mathematics, completeness or independence of a generated checker.
Every row declares role=subject_claim, control or diagnostic. A subject_claim
concerns the supplied subject. Controls/diagnostics name subject_resource with
their explicit input/proposition bytes; controls also declare expected_status
(passed or failed). The host adds exact bindings and retains those resources.
"""
    session.mutable()
    raw = session.drafts[artifact_name(params["report"].removeprefix("drafts/"))]
    document = json_data(raw)
    if not isinstance(document, dict) or set(document) != {"checks", "phase_assessment"}:
        raise ValueError("Report drafts contain checks and phase_assessment only.")
    checker = session.material(params["checker"])
    document.update(subject=session.subject,
                    checker={"name": "proposal-check", "source_binding": binding(checker)})
    subject_resources = []
    for row in document["checks"]:
        if not isinstance(row, dict) or "subject" in row:
            raise ValueError("The host binds each declared check subject.")
        if row.get("role") == "subject_claim":
            if "subject_resource" in row:
                raise ValueError("A subject claim uses the supplied report subject.")
            row["subject"] = session.subject
        elif row.get("role") in {"control", "diagnostic"}:
            key = row.pop("subject_resource", None)
            if not isinstance(key, str):
                raise ValueError("A control or diagnostic needs subject_resource.")
            data = session.material(key)
            subject_resources.append(key)
            row["subject"] = {"resource": "materials/" + key[7:] if key.startswith("drafts/") else key, **binding(data)}
    read_scoped_check(json_text(document).encode(), session.subject, require_roles=True)
    refs = []
    pending = {}
    for key in dict.fromkeys([params["checker"], *params["evidence"], *subject_resources]):
        data = session.material(key)
        if key.startswith("drafts/"):
            key = "materials/" + artifact_name(key[7:])
            if key in session.resources and session.resources[key] != data:
                raise ValueError("Conflicting frozen report material.")
            pending[key] = data
        refs.append({"resource": key, **binding(data)})
    document.update(evidence=refs, qualification="required_separately")
    encoded = json_text(document).encode()
    read_scoped_check(encoded, session.subject, require_roles=True)
    for key, data in pending.items():
        if key not in session.resources:
            session.store(key, data)
    ref = session.store("report.json", encoded)
    session.ledger["report"] = ref
    return {**ref, "report": document}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--principle")
    parser.add_argument("--model")
    parser.add_argument("--source")
    parser.add_argument("--reference", action="append", default=[], metavar="NAME=FILE")
    args = parser.parse_args(argv)
    subjects = {}
    for field, filename in (("principle", args.principle), ("model", args.model), ("source", args.source)):
        if filename:
            subjects[field + "_binding"] = (field + (".md" if field == "source" else ".json"), FileBytes(Path(filename).read_bytes(), filename))
    refs = []
    for entry in args.reference:
        name, filename = entry.split("=", 1)
        refs.append((name, FileBytes(Path(filename).read_bytes(), filename)))
    prepare_check_task(args.output, brief=Path(args.brief).read_text(), subjects=subjects, references=refs)


if __name__ == "__main__":
    main()
