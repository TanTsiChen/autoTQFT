"""Independent-context check production; every generated check remains untrusted.

This role receives explicitly selected subjects, uses the existing confined
calculation backend, and produces the existing scoped report. It cannot propose
models, read another role, launch a numerical study, or qualify its own checker.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path

import jsonschema

from autotqft.backends import confined
from autotqft.lattice import materials
from autotqft.lattice.checks import read_check, subject_bindings
from autotqft.realization import lattice_research
from autotqft.realization.lattice_task import (
    JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, artifact_name, binding, freeze_task, json_text,
    read_scoped_check, read_task, text_page, reference_name)
from autotqft.search.programs import AUTHORITY

TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}


def json_data(raw):
    def pairs(items):
        if len(items) != len(dict(items)):
            raise ValueError("Duplicate check JSON key.")
        return dict(items)
    value = json.loads(raw, object_pairs_hook=pairs)
    json_text(value)
    return value


def prepare_check_task(output, *, brief, subjects, references=()):
    """Freeze an explicit check request without importing a proposer's whole history.

subjects maps explicit subject names to (flat name, bytes) pairs. Names are
labels chosen by the caller, not a registry of allowed construction types.
References are selected (flat name, bytes) pairs, never recursively followed.
The caller owns scientific selection and exposure; a filename is not a firewall.
"""
    if not subjects or not brief.strip():
        raise ValueError("A nonempty brief and an explicit check subject are required.")
    files = {"brief.md": ("brief", brief.encode("utf-8"))}
    index = {}
    for key, (name, raw) in subjects.items():
        artifact_name(name, allow_pdf=True, allow_binary=True)
        if name in files and files[name][1] == raw and name != 'brief.md':
            index[key] = {"name": name, **binding(raw)}
            continue
        if name.casefold() in {n.casefold() for n in files} | {"subject.json", "inputs.json"}:
            raise ValueError("Duplicate or reserved check input name.")
        files[name] = ("reference" if name.endswith(('.pdf', '.bin')) else "check_subject", raw)
        index[key] = {"name": name, **binding(raw)}
    files["subject.json"] = ("check_subject", json_text(index).encode())
    for name, raw in references:
        artifact_name(name, allow_pdf=True, allow_binary=True)
        if name.casefold() in {n.casefold() for n in files} | {"inputs.json"}:
            raise ValueError("Duplicate or reserved check reference name.")
        files[name] = ("reference", raw)
    subject_bindings({name: materials.data(raw) for name, (_, raw) in files.items()})
    return freeze_task(output, role="proposal_check", files=files)


def reopen_check_run(run, task):
    """Reopen the requested check and all its calculation/evidence bytes.

    A completed report remains unqualified. This reader checks correspondence
    and retention; it does not certify the generated checker or its conclusions.
    """
    from autotqft.lattice.materials import read as read_file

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
    product = read_check(raw, subject=subject_bindings(actual[1]),
                         read=lambda item: read_file(root, item['resource'], item))
    report = product['report']
    resources = {'inputs/' + name: {'resource': 'inputs/' + name, **binding(data)}
                 for name, data in actual[1].items()}
    resources.update({item['resource']: item for item in product['resources']})
    resources[ref['resource']] = ref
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


def read_check_product(root, task, *, report):
    """Receive a selected check, independently of its invocation/recovery files.

    The caller supplies the original committed report reference, including on
    first receipt. Operational history remains with the producing invocation;
    it is not a dependency of this product.
    """
    from autotqft.lattice.materials import read as read_file

    if not report or report.get('resource') != 'report.json':
        raise ValueError('The original committed report reference is required.')
    _, inputs, _ = read_task(task, role="proposal_check")
    original = materials.select(root, "report.json", report)
    raw = original.raw
    result = read_check(raw, subject=subject_bindings(inputs),
                        read=lambda ref: read_file(original.path.parent, ref["resource"], ref))
    if result["report"].get("request") != {name: binding(data) for name, data in inputs.items()}:
        raise ValueError("The check report did not bind its selected request.")
    result["resources"].append({"resource": "report.json", **binding(raw)})
    return result


def check_checkpoint(run, inputs, raw_manifest):
    """Recover committed operations, not partial writes or an invented report."""
    run = Path(run)
    raw = materials.read(run, 'worker/ledger.json')
    worker = json_data(raw)
    manifest = run / 'autotqft-dsh-run.json'
    if manifest.is_file() and json_data(manifest.read_bytes())['body']['session'].get(
            'worker_ledger_sha256') != binding(raw)['sha256']:
        raise ValueError('The check checkpoint differs from its retained invocation.')
    ledger = worker['proposal_check']
    if worker['program'] != 'proposal-check' or ledger['input_binding'] != binding(raw_manifest):
        raise ValueError('Check continuation must preserve its original role and task.')
    if 'resources' not in ledger or 'drafts' not in ledger:
        raise ValueError('This checkpoint lacks recoverable check resources and drafts; '
                         'select its retained materials for a fresh inquiry.')
    original = read_task(run / 'checks/inputs', role='proposal_check')
    if original[2] != raw_manifest:
        raise ValueError('The original check task differs from its checkpoint.')
    resources, refs = materials.Files(), {}
    for ref in ledger['resources']:
        key = ref['resource']
        if key in refs or key.startswith('inputs/'):
            raise ValueError('Invalid check recovery catalogue.')
        resources.add(key, materials.select(run / 'checks', key, ref))
        refs[key] = ref
    committed = set()
    for i, ref in enumerate(ledger['calculations'], 1):
        prefix = 'calculations/%04d/' % i
        if ref['resource'] != prefix + 'record.json' or refs.get(ref['resource']) != ref:
            raise ValueError('Changed check-calculation commitment.')
        record = json_data(resources[ref['resource']])
        committed.add(ref['resource'])
        for item in record['files']:
            if not item['resource'].startswith(prefix) or refs.get(item['resource']) != item:
                raise ValueError('Changed check-calculation material.')
            committed.add(item['resource'])
    for name, text in ledger['drafts'].items():
        artifact_name(name)
        if not isinstance(text, str):
            raise ValueError('A retained check draft must be text.')
    report = ledger['report']
    if report is not None:
        if report['resource'] != 'report.json' or refs.get('report.json') != report:
            raise ValueError('Changed check-report commitment.')
        input_resources = {**inputs, 'inputs.json': raw_manifest}
        def read(ref):
            if ref['resource'].startswith('inputs/'):
                return input_resources[ref['resource'][7:]]
            return resources[ref['resource']]
        checked = read_check(resources['report.json'], subject=subject_bindings(inputs), read=read)
        if checked['report']['request'] != {name: binding(data) for name, data in inputs.items()}:
            raise ValueError('The check report changed its original task.')
        committed.update(ref['resource'] for ref in checked['resources']
                         if not ref['resource'].startswith('inputs/'))
        committed.add('report.json')
    if committed != set(refs):
        raise ValueError('The check catalogue differs from its committed operations.')
    return worker, resources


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
            except BaseException as exc:
                worker.check_session.discard_unregistered_resources()
                if isinstance(exc, (ValueError, KeyError)):
                    raise WorkerRefused("invalid_request", str(exc)) from exc
                if isinstance(exc, OSError):
                    raise WorkerRefused("implementation_failure", type(exc).__name__) from exc
                raise
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


class Session:
    def __init__(self, run_root, task_root, *, context=None, products=None):
        if not run_root or not task_root:
            raise ValueError("A fresh check session and prepared inputs are required.")
        manifest, files, raw_manifest = read_task(task_root, role="proposal_check")
        restored = None
        if context is not None:
            from autotqft.realization.research_invocation import check_invocation_root
            check_invocation_root(run_root, context=context)
            restored = check_checkpoint(context, files, raw_manifest)
        self.subject = subject_bindings(files)
        self.root = Path(run_root) / "checks"
        self.root.mkdir(parents=True, exist_ok=False)
        self.products = materials.product_root(run_root, "checks", products)
        self.resources = materials.Files()
        self.ledger = {"input_binding": binding(raw_manifest), "calculations": [], "report": None,
                       "resources": [], "drafts": {}}
        self.previous_errors = []
        for name in files:
            self.store("inputs/" + name, files.selected(name))
        self.store("inputs/inputs.json", raw_manifest)
        if restored is not None:
            worker, resources = restored
            self.ledger = deepcopy(worker['proposal_check'])
            self.previous_errors = deepcopy(worker['errors'])
            for key in resources:
                self.store(key, resources.selected(key))

    def store(self, key, raw):
        original = materials.retain(self.products, key, raw)
        materials.retain(self.root, key, original)
        self.resources.add(key, original)
        return {"resource": key, **binding(original.raw)}

    def material(self, key):
        if key.startswith("drafts/"):
            return self.ledger['drafts'][artifact_name(key[7:])].encode('utf-8')
        if key not in self.resources:
            raise ValueError("Unknown resource; read the catalogue.")
        return self.resources[key]

    def mutable(self):
        if self.ledger["report"] is not None:
            raise ValueError("This check report is already frozen; prepare a fresh task for further work.")

    def discard_unregistered_resources(self):
        registered = {ref['resource'] for ref in self.ledger['resources']}
        for key in list(self.resources):
            if not key.startswith('inputs/') and key not in registered:
                del self.resources[key]
                self.resources.originals.pop(key, None)

    def commit_output(self, references, **completed):
        """Publish one complete operation into the existing checkpoint object.

        Prepare both catalogue and semantic state before the single update.
        Worker holds this same dictionary; replacing it would detach its ledger.
        Payload writes precede commitment and remain diagnostic if interrupted.
        """
        completed['resources'] = [*self.ledger['resources'], *references]
        self.ledger.update(completed)

    def record_calculation(self, result, files):
        """Retain either generated diagnostics or public-interpreter actions."""
        self.mutable()
        prefix = "calculations/%04d/" % (len(self.ledger["calculations"]) + 1)
        record = {**result, "files": [self.store(prefix + name, raw) for name, raw in files.items()],
                  "scientific_authority": "unqualified_check_calculation"}
        ref = self.store(prefix + "record.json", json_text(record).encode())
        self.commit_output([*record['files'], ref],
                           calculations=[*self.ledger['calculations'], ref])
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
            "drafts": sorted(session.ledger['drafts']), "report": session.ledger["report"],
            "report_rows": "Each row needs role=subject_claim for a conclusion about the supplied subject, or role=control/diagnostic with subject_resource naming explicit bytes. A control also needs expected_status=passed/failed. Status is the observed outcome of that row's claim; an expected failed control is not a failed candidate. The host binds the selected subject and retains it as evidence. Historical unlabelled rows remain unlabelled.",
            "execution": confined.execution_capability(),
            "pdf_dependencies": lattice_research.pdf_dependencies(),
            "physical_action": "action evaluates complete H|ket> for self-selected product states using the existing interpreter. Compare with an independently derived source action; shared interpreter use is not algorithmic independence.",
            "limits": "Unqualified check production; no model proposal, numerical study, code adoption or scientific admission."}


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": {"type": "integer", "minimum": 1, "maximum": 16000},
       "keys_only": JSON_KEYS, "json_path": JSON_SELECTION, "json_paths": JSON_SELECTIONS,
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
    if any(n.casefold() == name.casefold() and n != name for n in session.ledger['drafts']):
        raise ValueError("Case-aliased draft name.")
    raw = params["text"].encode("utf-8")
    session.ledger['drafts'][name] = params['text']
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
    code = session.material("drafts/" + key if key in session.ledger['drafts'] else key)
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
    if key in session.resources:
        files['code.txt'] = session.resources.selected(key)
    for item in params.get('inputs', []):
        if item['resource'] in session.resources:
            files['input-' + item['name']] = session.resources.selected(item['resource'])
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
    raw = session.material("drafts/" + key if key in session.ledger['drafts'] else key)
    states = params["states"]
    if isinstance(states, str):
        states = session.material("drafts/" + states if states in session.ledger['drafts'] else states)
    result, files = lattice_research.physical_action(raw, states, seconds=params.get("seconds", 30))
    if key in session.resources:
        files['input-model.json'] = session.resources.selected(key)
    if isinstance(params["states"], str):
        result["states_resource"] = params["states"]
        if params['states'] in session.resources:
            files['input-states.json'] = session.resources.selected(params['states'])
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
    raw = session.material('drafts/' + artifact_name(params["report"].removeprefix("drafts/")))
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
    selected = dict.fromkeys([params["checker"], *params["evidence"], *subject_resources])
    # A cited calculation output keeps its original code, inputs and outcome.
    # Unrelated attempts remain in the invocation, outside the selected product.
    for ref in session.ledger["calculations"]:
        calculation = json_data(session.resources[ref["resource"]])
        keys = [ref["resource"], *(item["resource"] for item in calculation["files"])]
        if selected.keys() & set(keys):
            selected.update(dict.fromkeys(keys))
    for key in selected:
        data = session.material(key)
        if key.startswith("drafts/"):
            key = "materials/" + artifact_name(key[7:])
            if key in session.resources and session.resources[key] != data:
                raise ValueError("Conflicting frozen report material.")
            pending[key] = data
        refs.append({"resource": key, **binding(data)})
    document.update(evidence=refs, qualification="required_separately",
                    request={key[7:]: binding(data) for key, data in session.resources.items()
                             if key.startswith("inputs/") and key != "inputs/inputs.json"})
    encoded = json_text(document).encode()
    read_scoped_check(encoded, session.subject, require_roles=True)
    published = []
    for key, data in pending.items():
        if key not in session.resources:
            published.append(session.store(key, data))
    ref = session.store("report.json", encoded)
    session.commit_output([*published, ref], report=ref)
    return {**ref, "report": document}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--subject", action="append", default=[], metavar="NAME=FILE",
                        help="Explicitly named claim, derivation, code or model material.")
    parser.add_argument("--principle")
    parser.add_argument("--model")
    parser.add_argument("--source")
    parser.add_argument("--reference", action="append", default=[], metavar="NAME=FILE")
    args = parser.parse_args(argv)
    subjects = {}
    for entry in args.subject:
        label, filename = entry.split('=', 1)
        if label in subjects:
            raise ValueError('Duplicate check subject name.')
        raw = Path(filename).read_bytes()
        subjects[label] = (reference_name(filename, raw, prefix='subject'), raw)
    for field, filename in (("principle", args.principle), ("model", args.model), ("source", args.source)):
        if filename:
            if field + '_binding' in subjects:
                raise ValueError('Duplicate check subject name.')
            subjects[field + "_binding"] = (field + (".md" if field == "source" else ".json"), Path(filename).read_bytes())
    refs = []
    for entry in args.reference:
        name, filename = entry.split("=", 1)
        refs.append((name, Path(filename).read_bytes()))
    prepare_check_task(args.output, brief=Path(args.brief).read_text(), subjects=subjects, references=refs)


if __name__ == "__main__":
    main()
