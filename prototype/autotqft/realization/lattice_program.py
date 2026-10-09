"""Lattice proposal tools for DSH; no numerical planning or verdict authority.

The worker selects this program alone. Tools access a frozen input catalogue,
editable text drafts and immutable submitted revisions, never arbitrary paths.
Research tools retrieve public sources and run explicitly confined diagnostics.
They carry no independent-check or numerical-evidence authority.
"""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import time

import jsonschema

from autotqft.backends import confined
from autotqft.lattice.expressions import load, loads
from autotqft.lattice.model import interpret
from autotqft.lattice.render import render
from autotqft.realization.lattice_task import (
    JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, artifact_name, binding, json_text, read_proposal_check,
    read_task, research_policy, text_page, reference_name)
from autotqft.realization.proposal import prepare_proposal
from autotqft.realization import lattice_research
from autotqft.realization import construction_research
from importlib.resources import files as package_files
from autotqft.search.programs import AUTHORITY


def verb(properties=None, required=()):
    """Validate RPC arguments as well as the model-facing tool projection."""
    def decorate(function):
        schema = {"type": "object", "properties": properties or {},
                  "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import WorkerRefused
            # A null or empty-string argument is "not supplied": a model that fills
            # every advertised field sends them for optional parameters.
            params = {key: value for key, value in params.items() if value not in (None, "")}
            errors = list(jsonschema.Draft202012Validator(schema).iter_errors(params))
            if errors:
                raise WorkerRefused("invalid_request", errors[0].message[:300])
            try:
                return {"authority": AUTHORITY, **function(params, worker.lattice_session)}
            except BaseException as exc:
                # A failed publication may leave files for diagnosis, but those
                # uncommitted bytes must not enter the agent's resource catalogue.
                worker.lattice_session.discard_unregistered_resources()
                if isinstance(exc, (ValueError, KeyError)):
                    raise WorkerRefused("invalid_request", str(exc)) from exc
                if isinstance(exc, OSError):
                    raise WorkerRefused("implementation_failure", type(exc).__name__) from exc
                raise
        call.__doc__ = function.__doc__
        call.parameters = schema
        return call
    return decorate


def check_invocation_root(run_root, *, context, extra_outputs=()):
    """Keep recovery outputs outside the immutable source invocation."""
    source = Path(context).resolve()
    for target in (run_root, *extra_outputs):
        destination = Path(target).resolve()
        if destination == source or source in destination.parents or destination in source.parents:
            raise ValueError("A resumed lattice invocation needs a separate output root.")


class Session(lattice_research.ResearchRecords):
    """One proposal invocation over fixed inputs and checked retained work."""

    def __init__(self, run_root, task_root, *, context=None):
        if run_root is None or not task_root:
            raise ValueError("A fresh run root and prepared lattice task are required.")
        manifest, inputs, raw_manifest = read_task(task_root)
        retained = None
        drafts = {}
        if context is not None:
            from autotqft.realization.study_handoff import reopen_lattice_run
            from autotqft.realization.resource_read import read_file
            context = Path(context).resolve()
            check_invocation_root(run_root, context=context)
            checked = reopen_lattice_run(context, checkpoint=True)
            if checked["input_binding"] != binding(raw_manifest):
                raise ValueError("Lattice continuation must preserve its original task.")
            retained = checked['worker_ledger']
            # Drafts remain editable, untrusted input. Read them separately from
            # the checkpoint's accepted units, before creating the new root.
            directory = context / 'lattice/drafts'
            if directory.is_symlink():
                raise ValueError('Lattice continuation cannot import linked directories.')
            if directory.exists():
                for path in sorted(directory.iterdir()):
                    name = artifact_name(path.name)
                    drafts[name] = read_file(context / 'lattice', 'drafts/' + name)
        Path(run_root).mkdir(parents=True, exist_ok=True)
        super().__init__(Path(run_root) / "lattice")
        for name, raw in {**inputs, "inputs.json": raw_manifest}.items():
            self._store("inputs/" + name, raw)
        self.manifest = manifest
        self.research_policy = research_policy(manifest, inputs)
        self.principles = construction_research.read_history(manifest, self.resources)
        self.ledger = {"input_binding": binding(raw_manifest),
                       "revisions": [], "responses": [], "research": [], "resources": []}
        self.last_retrieval = 0.0
        self.drafts = {}
        self.predecessor = None
        parents = [e["name"] for e in manifest["files"] if e["kind"] == "predecessor"]
        if len(parents) > 1:
            raise ValueError("A feedback task has one explicitly bound predecessor.")
        if parents:
            parent = json.loads(inputs[parents[0]])
            for ref in parent["files"].values():
                if ref["name"] not in inputs or binding(inputs[ref["name"]]) != {k: ref[k] for k in ("sha256", "byte_count")}:
                    raise ValueError("Predecessor input bytes do not match.")
            record = json.loads(inputs[parent["files"]["record.json"]["name"]])
            for key, field in (("model.json", "model_binding"), ("source.md", "source_binding")):
                if record[field] != binding(inputs[parent["files"][key]["name"]]):
                    raise ValueError("Predecessor model/source binding does not match.")
            if parent["category_binding"] != binding(inputs["category.json"]):
                raise ValueError("A continuation must retain its predecessor's target input.")
            kinds = {e["name"]: e["kind"] for e in manifest["files"]}
            required = parent.get("required_feedback")
            if (not isinstance(required, list) or not required or
                    any(not isinstance(n, str) or n not in kinds for n in required) or
                    len(set(required)) != len(required)):
                raise ValueError("A continuation needs distinct available required feedback.")
            feedback_kinds = {kinds[n] for n in required}
            if feedback_kinds == {"proposal_check"}:
                for name in required:
                    read_proposal_check(inputs[name], record)
                stage = "proposal_checks"
            elif feedback_kinds in ({"blind_feedback", "target_aware_analysis"}, {"numerical_evidence", "target_aware_analysis"}):
                stage = "numerical_comparison"
            else:
                raise ValueError("A feedback continuation needs both original and target-aware analyses.")
            self.predecessor = {**record, "revision": "previous", "origin": parent["origin"],
                                "input_resource": "inputs/" + parents[0],
                                "source_resource": "inputs/" + parent["files"]["source.md"]["name"],
                                "feedback_stage": stage,
                                "required_feedback": ["inputs/" + n for n in parent["required_feedback"]]}
            if 'physical_conditions_binding' in record:
                name = parent['files']['physical_conditions.json']['name']
                if binding(inputs[name]) != record['physical_conditions_binding']:
                    raise ValueError('Predecessor physical-condition binding does not match.')
                self.predecessor['physical_conditions_resource'] = 'inputs/' + name
        self.previous_errors = []
        if retained is not None:
            # The existing reader checks every registered record and dependency.
            # Preserve their resource names: the resumed transcript refers to them.
            self.ledger = deepcopy(retained["lattice_proposal"])
            self.previous_errors = deepcopy(retained["errors"])
            for key, raw in checked['files'].items():
                self._store(key, raw)
            for name, raw in drafts.items():
                target = self.root / 'drafts' / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(raw)
                self.drafts[name] = raw
            for reference in self.ledger["research"]:
                key = reference["resource"]
                if json.loads(self.resources[key])["operation"] == "construction_principle":
                    self.principles.append(construction_research.view(key, self.resources))

    def register_resources(self, names):
        """Commit a completed unit's full bytes in their original catalogue order.

        Unregistered partial writes stay outside the checkpoint. Bind immutable
        payloads once, at publication, rather than rehashing them on every read.
        """
        self.ledger['resources'].extend(
            construction_research.reference(name, self.resources) for name in names)

    def record_research(self, operation, result, files):
        recorded = super().record_research(operation, result, files)
        self.ledger['resources'].extend(deepcopy(recorded['files'] + [self.ledger['research'][-1]]))
        return recorded

    def discard_unregistered_resources(self):
        registered = {ref['resource'] for ref in self.ledger['resources']}
        self.resources = {key: raw for key, raw in self.resources.items()
                          if key.startswith('inputs/') or key in registered}

    def _draft(self, name):
        artifact_name(name)
        if name not in self.drafts:
            raise ValueError("Unknown draft: " + name)
        return self.drafts[name]

    def _document(self, reference):
        """Use exact registered bytes or a draft; never resolve a filesystem path."""
        if reference in self.resources:
            return self.resources[reference]
        return self._draft(reference.removeprefix("drafts/"))

    def _revision(self, revision):
        if revision == "previous" and self.predecessor is not None:
            return self.predecessor
        for item in self.ledger["revisions"]:
            if item["revision"] == revision:
                return item
        raise ValueError("Unknown revision in this session.")

    def pace_retrieval(self):
        """arXiv's serial-request spacing; no agent-controlled provider config."""
        remaining = 3.1 - (time.monotonic() - self.last_retrieval)
        if remaining > 0:
            time.sleep(remaining)
        self.last_retrieval = time.monotonic()


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}


@verb({"offset": {"type": "integer", "minimum": 0},
       "count": {"type": "integer", "minimum": 1, "maximum": 50}})
def describe(params, session):
    """Page the read-only catalogue: count is 1 through 50 (default 25).

    Offset starts at 0; follow next_offset for every remaining page. Use recall
    for principles and read for their dependencies.
    """
    kinds = {"inputs/" + e["name"]: e["kind"] for e in session.manifest["files"]}
    resources = list(session.resources.items())
    offset = params.get("offset", 0)
    if offset > len(resources):
        raise ValueError("Offset exceeds resource count.")
    end = min(len(resources), offset + params.get("count", 25))
    return {
        "role": "lattice_proposer", "coordinate": "lattice",
        "resources": [{"resource": key, "kind": kinds.get(key, "research_material" if key.startswith("research/") else "proposal_record"),
                       **binding(raw)} for key, raw in resources[offset:end]],
        "total_resources": len(resources), "offset": offset,
        "next_offset": end if end < len(resources) else None,
        "drafts": sorted(session.drafts),
        "predecessor": deepcopy(session.predecessor),
        "research_policy": deepcopy(session.research_policy),
        "construction_research": {"total_principles": len(session.principles),
            "current_feedback": construction_research.current_feedback(session.principles, session.resources),
            "lookup": "Use recall to search or list every version; read a selected principle at offset 0 for its current dependency identifiers."},
        "response_guidance": {
            "available_feedback_resources": [key for key in session.resources
                if kinds.get(key) in {"blind_feedback", "numerical_evidence", "target_aware_analysis", "proposal_check"}
                or (key.startswith("revisions/") and key.endswith("/record.json"))],
            "previous": {"revision": "previous", "feedback_resources":
                         deepcopy(session.predecessor["required_feedback"])} if session.predecessor else None,
            "usage": "Use these exact resource identifiers in respond. Initially select a submitted candidate with continue on its revision and cite its record. In feedback, address previous and every required check or both analyses. Use research to investigate before choosing a model continuation or revision; reason carries your intent and optional principle.check_request selects independent questions. For revise, submit a direct successor with predecessor=previous, then explicitly select successor_revision for fresh checks. Checks must match their subject; construction checks belong to principle. For stop, specify stop_kind (pause, abandon_candidate or complete_episode) and explain the cause."},
        "feedback": deepcopy({key: value for key, value in session.ledger.items() if key != 'resources'}),
        "capabilities": ["read prepared research inputs", "write drafts and freeze research notes",
                         "check and render physical definitions", "freeze proposals",
                         "evaluate selected exact physical Hamiltonian columns",
                         "inspect ordered fusion channels and exact F/R blocks from the public category input",
                         "record proposer responses",
                         "retain, revise, withdraw and reuse construction principles",
                         "request scoped independent construction checks before selection or after candidate feedback",
                         "choose a fresh research continuation or an explicit research stop",
                         "recall all matching retained principles with their scoped feedback",
                         "run confined Python proposal diagnostics"] +
                        (["search and fetch public arXiv sources"]
                         if session.research_policy["literature_access"] == "enabled" else []),
        "diagnostic_execution": confined.execution_capability(),
        "limits": ["No arbitrary filesystem or network access; retrieval is arXiv-only",
                   "Research policy controls new retrieval, not supplied sources or pretrained knowledge",
                   "No numerical planning, solver or phase/admission verdict",
                   "Scratch calculations are not independent checks or qualified numerical evidence",
                   "Definition checks do not establish source fidelity or Hermiticity"],
    }


@verb({"kind": {"type": "string", "enum": ["fusion", "F", "R"]},
       "labels": {"type": "array", "items": TEXT, "minItems": 2, "maxItems": 4}}, ("kind", "labels"))
def category_data(params, session):
    """Read fusion(a,b), the whole ordered F(a,b,c,d) block, or R(a,b,c) in the stored gauge."""
    from autotqft.realization.category_input import presentation_slice
    raw = session.resources["inputs/category.json"]
    return {"resource": "inputs/category.json", **binding(raw),
            **presentation_slice(json.loads(raw), params["kind"], params["labels"])}


@verb({"query": {"type": "string"}, "kind": {"type": "string", "enum": ["principles", "programs"]},
       "offset": {"type": "integer", "minimum": 0},
       "count": {"type": "integer", "minimum": 1, "maximum": 20}})
def recall(params, session):
    """Search retained principles or exact programs: kind defaults to principles; empty query lists all.

    Offset starts at 0; follow next_offset for every remaining page.
    All case-insensitive whitespace terms must occur across that version's
    claims, reason, notes or required checks. Catalogue order, no relevance or
    truth ranking. Program hits link complete claims/checks without repeating
    their text in each match. Read those records and checks before selecting a research
    question, citing a source or recording reuse. Pagination never omits a tail.
    """
    kind, query = params.get("kind", "principles"), params.get("query", "")
    if kind == "programs":
        version = (len(session.resources), len(session.principles))
        if getattr(session, "_program_index_version", None) != version:
            session._program_index = construction_research.program_index(session.principles, session.resources)
            session._program_index_version = version
        matches = construction_research.recall_programs(session._program_index, query)
    else:
        matches = construction_research.recall(session.principles, session.resources, query)
    offset = params.get("offset", 0)
    if offset > len(matches):
        raise ValueError("Offset exceeds matching principle count.")
    end = min(len(matches), offset + params.get("count", 5))
    return {"query": query, "kind": kind, "total_principles": len(session.principles),
            "total_matches": len(matches), "offset": offset,
            "next_offset": end if end < len(matches) else None,
            "matches": matches[offset:end],
            "scope": "Lexical retrieval over explicitly retained research only. Programs group exact code and preserve all attempts; linked claims/checks are exact references for read, not summarized verdicts. Neither execution status nor a retrieval hit establishes correctness, applicability or tool qualification."}


@verb({"title": TEXT, "note": {**TEXT, "description": "Name of an existing Markdown draft, e.g. derivation.md; not note text or a resource path."},
       "claims": {"type": "array", "minItems": 1, "items": {
           "type": "object", "properties": {"id": TEXT, "statement": TEXT,
               "assumptions": {"type": "array", "items": TEXT}, "scope": TEXT},
           "required": ["id", "statement", "assumptions", "scope"], "additionalProperties": False}},
       "decision": {"type": "string", "enum": ["propose", "revise", "retain", "withdraw", "reuse"]},
       "reason": TEXT, "predecessor": TEXT,
       "sources": {"type": "array", "items": TEXT, "uniqueItems": True},
       "check_request": {"type": "object", "properties": {
           "question": TEXT,
           "resources": {"type": "array", "items": TEXT, "uniqueItems": True}},
           "required": ["question", "resources"], "additionalProperties": False,
           "description": "Optional independent research check before selecting a model. Supply a precise question and immutable text resource identifiers, including raw UTF-8 sources; binary sources need retained text extractions. The principle and its note are included automatically. No checker qualification or phase authority."},
       "feedback": {"type": "array", "items": {"type": "object", "properties": {
           "resource": TEXT, "response": TEXT}, "required": ["resource", "response"],
           "additionalProperties": False}}},
      ("title", "note", "claims", "decision", "reason", "sources", "feedback"))
def principle(params, session):
    """Freeze a construction hypothesis or its revision; never certify truth or install code.

    note is a Markdown draft containing derivation, limitations and testable
    questions. Sources and predecessor use immutable read identifiers. Respond
    to every required check of that exact predecessor, including nonresults.
    A reuse records applicability to the new instance; it is not a proof.
    check_request asks for a separate context to check this exact version.
    Include the definitions/data needed for that question in resources; the
    whole category/history is not forwarded automatically. Without a selected
    candidate response, the research driver can check and return fresh feedback.
    """
    note = session._draft(params["note"])
    if not params["note"].endswith(".md") or not note.decode().strip():
        raise ValueError("A construction principle needs a nonempty Markdown research note.")
    ids = [claim["id"] for claim in params["claims"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Construction claim identifiers must be distinct within a version.")
    previous = params.get("predecessor")
    if (params["decision"] == "propose") != (previous is None):
        raise ValueError("An initial principle uses propose; continuation decisions require a predecessor.")
    parent = None
    if previous is not None:
        parent = next((p for p in session.principles if p["resource"] == previous), None)
        if parent is None:
            raise ValueError("Select a construction principle from recall, not a model revision.")
    feedback = params["feedback"]
    provided = [f["resource"] for f in feedback]
    if (len(set(provided)) != len(provided) or
            not set(parent["required_feedback"] if parent else []).issubset(provided)):
        raise ValueError("Respond once to every required construction check.")
    kinds = {"inputs/" + e["name"]: e["kind"] for e in session.manifest["files"]}
    responses = []
    for entry in feedback:
        key = entry["resource"]
        if previous is None or kinds.get(key) != "construction_check":
            raise ValueError("Only supplied construction checks can be independent feedback.")
        from autotqft.realization.lattice_task import read_scoped_check
        read_scoped_check(session.resources[key], {"principle_binding": binding(session.resources[previous])})
        responses.append({**construction_research.reference(key, session.resources), "response": entry["response"]})
    sources = [construction_research.reference(key, session.resources) for key in params["sources"]]
    result = {k: deepcopy(params[k]) for k in ("title", "claims", "decision", "reason")}
    if "check_request" in params:
        request = params["check_request"]
        references = []
        for key in request["resources"]:
            ref = construction_research.reference(key, session.resources)
            reference_name(key, session.resources[key], prefix="material")
            references.append(ref)
        result["check_request"] = {"question": request["question"], "resources": references}
    result.update(sources=sources, feedback=responses, input_binding=deepcopy(session.ledger["input_binding"]),
                  predecessor=construction_research.reference(previous, session.resources) if previous else None,
                  scientific_assessment="not_independently_established", phase_assessment="not_assessed")
    recorded = session.record_research("construction_principle", result, {"principle.md": note})
    current = construction_research.view(recorded["resource"], session.resources)
    session.principles.append(current)
    return {**recorded, "read_view": current}


@verb({"decision": {"type": "string", "enum": ["continue", "pause", "complete_episode"]},
       "reason": {**TEXT, "description": "Your research assessment and, for continue, the intended next work. No prescribed scientific route."},
       "sources": {"type": "array", "minItems": 1, "uniqueItems": True, "items": TEXT}},
      ("decision", "reason", "sources"))
def research_decision(params, session):
    """Choose further research or stop before selecting a candidate; retain the reason and immutable sources.

    Continue requests a fresh lattice proposer context with the same task and
    complete recorded history, within the caller's allocation. No principle,
    new check or model is required. A requested check is delivered first.
    Pause and complete_episode stop routing without a scientific verdict.
    The latest research decision applies; a later model respond selects the
    existing candidate route instead. End the session to deliver a handoff.
    """
    if session.predecessor:
        raise ValueError("Candidate feedback requires respond on previous: use decision=research and cite its required feedback, or stop with a stop_kind.")
    if session.ledger["responses"]:
        raise ValueError("A model response has already selected the candidate route in this session.")
    sources = [construction_research.reference(key, session.resources) for key in params["sources"]]
    return session.record_research("research_decision", {
        "decision": params["decision"], "reason": params["reason"], "sources": sources,
        "input_binding": deepcopy(session.ledger["input_binding"]),
        "decision_authority": "proposer_research_decision_not_a_scientific_verdict"}, {})


@verb({"resource": TEXT, "offset": {"type": "integer", "minimum": 0},
       "characters": {"type": "integer", "minimum": 1,
                      "description": "Characters requested; each page contains at most 8000. Follow next_offset for the complete value."},
       "keys_only": JSON_KEYS, "json_path": JSON_SELECTION, "json_paths": JSON_SELECTIONS,
       **lattice_research.PDF_VIEW_PARAMETERS}, ("resource",))
def read(params, session):
    """Read retained text/JSON, or render an original PDF using pdf_page and optional dpi.

    The original byte binding and complete selected-value pagination remain.
    A principle's first page still maps every historical dependency and check.
    Selection is navigation, not a summary or evidence of omitted fields.
    """
    key = params["resource"]
    if key.startswith("drafts/"):
        raw = session._draft(key[len("drafts/"):])
    else:
        if key not in session.resources:
            raise ValueError("Unknown resource; use describe for available identifiers.")
        raw = session.resources[key]
    if key.endswith(".pdf"):
        return {"resource": key, **lattice_research.pdf_page(raw, params)}
    if "pdf_page" in params or "dpi" in params:
        raise ValueError("PDF viewing options require an original PDF resource.")
    page = text_page(raw, params, default_characters=8000, max_characters=8000)
    principle = next((item for item in session.principles if item["resource"] == key), None)
    return {"resource": key, **page,
            **({"construction_principle": deepcopy(principle)} if principle is not None and params.get("offset", 0) == 0 else {})}


@verb({"name": {**TEXT, "description": "Flat .json, .md or .txt filename. Python source uses .txt."},
       "text": {"type": "string"},
       "freeze": {"type": "boolean", "description": "Also retain these exact bytes as immutable research material, without submitting a proposal or running a calculation."}}, ("name", "text"))
def write(params, session):
    """Write a draft; optionally freeze a note, including a stop before any proposal."""
    name = artifact_name(params["name"])
    if any(n != name and n.casefold() == name.casefold() for n in session.drafts):
        raise ValueError("Case aliases are not distinct draft files.")
    raw = params["text"].encode("utf-8")
    directory = session.root / "drafts"
    directory.mkdir(exist_ok=True)
    path = directory / name
    # The agent cannot create links through this tool. Reject substituted paths
    # too; filesystem permissions still belong to the deployment, not this API.
    if directory.is_symlink() or path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError("Draft path is not a private regular file.")
    path.write_bytes(raw)
    session.drafts[name] = raw
    result = {"resource": "drafts/" + name, **binding(raw)}
    if params.get("freeze", False):
        result["retained"] = session.record_research("research_note", {"status": "recorded"}, {name: raw})
    return result


@verb({"query": {**TEXT, "maxLength": 2000,
                  "description": "arXiv query, e.g. ti:\"topological order\" AND all:lattice; supports AND, OR and field prefixes."},
       "start": {"type": "integer", "minimum": 0},
       "count": {"type": "integer", "minimum": 1, "maximum": 25}}, ("query",))
def search(params, session):
    """Search public arXiv metadata; freeze the actual paginated response and sources."""
    if session.research_policy["literature_access"] == "disabled":
        return session.record_research("literature_search", {"status": "unavailable",
            "reason": "literature_disabled_by_task_policy", "request": deepcopy(params)}, {})
    session.pace_retrieval()
    result, files = lattice_research.search_arxiv(params["query"], params.get("start", 0), params.get("count", 8))
    return session.record_research("literature_search", result, files)


@verb({"arxiv_id": TEXT, "representation": {"type": "string", "enum": ["html", "pdf", "abs"]}}, ("arxiv_id",))
def fetch(params, session):
    """Fetch an arXiv article by ID. Retain original bytes and available extracted text; abs is metadata only."""
    if session.research_policy["literature_access"] == "disabled":
        return session.record_research("literature_fetch", {"status": "unavailable",
            "reason": "literature_disabled_by_task_policy", "request": deepcopy(params)}, {})
    session.pace_retrieval()
    result, files = lattice_research.fetch_arxiv(params["arxiv_id"], params.get("representation", "html"))
    return session.record_research("literature_fetch", result, files)


@verb({"code": {**TEXT, "description": "Python draft name, drafts/NAME or an exact immutable resource ID. Retained programs can be reused with new explicit inputs in confinement."},
       "inputs": {"type": "array", "maxItems": 16,
                  "items": {"type": "object", "properties": {"name": TEXT, "resource": TEXT},
                            "required": ["name", "resource"], "additionalProperties": False},
                  "description": "Copied inputs: each name is a flat .json/.txt/.md/.pdf/.bin filename, resource is a catalogue ID or drafts/NAME. Binary references retain their original bytes; code reads these names in its working directory."},
       "outputs": {"type": "array", "maxItems": 8, "uniqueItems": True, "items": TEXT,
                   "description": "Flat text/data files the code may write under os.environ['RESEARCH_OUTPUT']. No other writes are allowed."},
       "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}, ("code",))
def calculate(params, session):
    """Run confined Python with NumPy/SymPy when installed. No network, child processes or host files; retain diagnostic outputs and nonresults."""
    code = session._document(params["code"])
    supplied = {}
    refs = []
    for item in params.get("inputs", []):
        name, key = item["name"], item["resource"]
        artifact_name(name, allow_pdf=True, allow_binary=True)
        if name.casefold() in {n.casefold() for n in supplied}:
            raise ValueError("Diagnostic input filenames must be distinct, including case aliases.")
        raw = session._draft(key[7:]) if key.startswith("drafts/") else session.resources.get(key)
        if raw is None:
            raise ValueError("Unknown diagnostic input resource.")
        supplied[name] = raw
        refs.append({"name": name, "resource": key, **binding(raw)})
    outputs = params.get("outputs", [])
    for name in outputs:
        artifact_name(name)
    result, files = confined.isolated_python(code, supplied, outputs, seconds=params.get("seconds", 30))
    result.update(code_binding=binding(code), input_bindings=refs)
    return session.record_research("proposal_calculation", result, files)


def algebra_request(params, session, operation):
    """Execute a source-bound, confined finite algebra query; no model verdict."""
    raw = session._draft(params["problem"])
    code = ("import json, os, runpy\nfrom pathlib import Path\n"
            "scalars = runpy.run_path('scalars.py')\n"
            "kernel = runpy.run_path('algebra.py')\n"
            "try:\n"
            "    problem = scalars['load']('problem.json')\n"
            "    result = kernel['evaluate'](problem, scalars['constant'], " + repr(operation) + ")\n"
            "except kernel['BudgetExceeded'] as exc:\n"
            "    result = {'status':'resource_limit','reason':str(exc)}\n"
            "except kernel['Unresolved'] as exc:\n"
            "    result = {'status':'unresolved','reason':str(exc)}\n"
            "except (ValueError, KeyError, TypeError, RecursionError) as exc:\n"
            "    result = {'status':'unsupported_or_invalid','reason':str(exc)}\n"
            "result['phase_assessment'] = 'not_assessed'\n"
            "Path(os.environ['RESEARCH_OUTPUT'], 'result.json').write_text(json.dumps(result, sort_keys=True, indent=1)+'\\n')\n").encode()
    result, files = confined.isolated_python(code, {
        "problem.json": raw, "algebra.py": package_files("autotqft.backends").joinpath("operator_algebra.py").read_bytes(),
        "scalars.py": package_files("autotqft.lattice").joinpath("expressions.py").read_bytes()}, ["result.json"],
        seconds=params.get("seconds", 30))
    if result["status"] == "completed" and "output-result.json" in files:
        result["algebra"] = json.loads(files["output-result.json"])
    return session.record_research("operator_algebra_" + operation, result, files)


@verb({"problem": {**TEXT, "description": "Name of a JSON draft defining finite spaces, ordered sites and named operators. Returns ordinary tensor expressions with complete parity strings and explicit basis matrices. No relations or unknowns."},
       "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}, ("problem",))
def algebra_expand(params, session):
    """Expand operators in an explicit tensor basis, including graded-to-ungraded conversion. No locality, equivalence of phases or free-particle inference."""
    return algebra_request(params, session, "expand")


@verb({"problem": {**TEXT, "description": "Name of a JSON draft defining finite spaces, ordered sites, operators and left/right relations. See the supplied algebra guide."},
       "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}, ("problem",))
def algebra_check(params, session):
    """Check specified finite operator equalities and return complete residuals. Optional research tool; a failed relation is not a phase or candidate verdict."""
    return algebra_request(params, session, "check")


@verb({"problem": {**TEXT, "description": "Name of a JSON draft defining one unknown operator in an explicit basis with real coefficients, and linear left/right relations. See the supplied algebra guide."},
       "seconds": {"type": "integer", "minimum": 1, "maximum": 60}}, ("problem",))
def algebra_solve(params, session):
    """Solve exact linear operator constraints in the supplied span; return all distinct operator directions and residual scope. Neither integrability nor a phase classification is inferred."""
    return algebra_request(params, session, "solve")


@verb(lattice_research.PHYSICAL_ACTION_PARAMETERS, ("model", "states"))
def action(params, session):
    """Evaluate full exact H|ket> with the existing interpreter in confinement.

    Read output-action.json in returned files for ordered factors and complete
    sparse columns with exact SymPy expression amplitudes. The response contains
    counts only. No basis enumeration, projection, eigensolve or phase verdict.
    """
    raw = session._document(params["model"])
    states = params["states"]
    if isinstance(states, str):
        states = session._document(states)
    result, files = lattice_research.physical_action(raw, states,
                                                   seconds=params.get("seconds", 30))
    result["model_resource"] = params["model"]
    if isinstance(params["states"], str):
        result["states_resource"] = params["states"]
    return session.record_research("model_action", result, files)


@verb({"model": {**TEXT, "description": "Model draft name, drafts/NAME, or an exact registered resource ID, including a calculation output."},
       "resolved": {"type": "boolean"}}, ("model",))
def check(params, session):
    """Interpret and render a v2 document; return definition errors without a scientific verdict."""
    raw = session._document(params["model"])
    try:
        with tempfile.TemporaryDirectory(prefix="autotqft-model-check-") as root:
            path = Path(root) / "model.json"
            path.write_bytes(raw)
            document = load(path)
        if not isinstance(document, dict) or document.get("format") != "lattice-model@v2":
            raise ValueError("This program authors lattice-model@v2.")
        model = interpret(document)
        return {"status": "definition_valid", "model_binding": binding(raw),
                "readable_definition": render(model, resolved=params.get("resolved", False)),
                "full_dimension": model.dimension,
                "source_fidelity": "not_checked", "physical_constraints": "not_checked"}
    except ValueError as exc:
        return {"status": "definition_invalid", "model_binding": binding(raw), "reason": str(exc)}


@verb({"model": {**TEXT, "description": "Model draft name, drafts/NAME, or an exact registered resource ID, including a calculation output."},
       "source": {**TEXT, "description": "Source draft name, drafts/NAME, or an exact registered resource ID. Reusing the described predecessor source_resource requires predecessor=previous."},
       "assembly_notes": {"type": "array", "minItems": 1, "items": TEXT},
       "physical_conditions": {**TEXT, "description": "Optional JSON draft/resource with explicit physical charges or filling alongside H. Omission means unspecified; charges: [] declares no restriction. Numerical input resolves exact targets for the selected size."},
       "predecessor": {**TEXT, "description": "Only for a revision: the revision id it replaces (rNNNN) or previous. Omit it for an initial submission; there is no placeholder value."},
       "change_reason": {**TEXT, "description": "Only with predecessor: what changed and why."}},
      ("model", "source", "assembly_notes"))
def propose(params, session):
    """Freeze formula/model/notes and return their exact read identifiers.

    read_resources are tool identifiers; artifact is an archive-relative path.
    Invalid definitions and their feedback remain retained.
    """
    if (session.predecessor and params["source"] == session.predecessor["source_resource"]
            and params.get("predecessor") != "previous"):
        raise ValueError("Reusing the supplied predecessor source requires predecessor=previous.")
    model_bytes = session._document(params["model"])
    source_bytes = session._document(params["source"])
    condition_bytes = (session._document(params['physical_conditions'])
                       if 'physical_conditions' in params else None)
    if not source_bytes.decode("utf-8").strip():
        raise ValueError("A nonempty source formula is required before submission.")
    predecessor = params.get("predecessor")
    if predecessor is not None:
        session._revision(predecessor)
        if not params.get("change_reason", "").strip():
            raise ValueError("A revision must explain the change to its predecessor.")
    ordinal = len(session.ledger["revisions"]) + 1
    revision = "r%04d" % ordinal
    prefix = "revisions/" + revision + "/"
    session._store(prefix + "model.json", model_bytes)
    session._store(prefix + "source.md", source_bytes)
    # Inputs belong to the attempted question even when parsing/interpretation
    # fails. Drafts can change; retained revision inputs cannot.
    payloads = ['model.json', 'source.md']
    if condition_bytes is not None:
        session._store(prefix + 'physical_conditions.json', condition_bytes)
        payloads.append('physical_conditions.json')
    try:
        conditions = None
        if condition_bytes is not None:
            conditions = loads(condition_bytes.decode('utf-8'))
            if not isinstance(conditions, dict):
                raise ValueError('Physical conditions must be an explicit structured declaration.')
        proposal = prepare_proposal(session.root / prefix / "model.json",
                                    session.root / prefix / "source.md", method="dsh_tool_authored",
                                    assembly_notes=params["assembly_notes"], physical_conditions=conditions)
        if proposal["model"]["format"] != "lattice-model@v2":
            raise ValueError("This program authors lattice-model@v2.")
        # The task owns the complete target once; revisions bind that exact input.
        del proposal["category_input"]
        proposal["category_resource"] = construction_research.reference("inputs/category.json", session.resources)
        proposal["research_input_binding"] = deepcopy(session.ledger["input_binding"])
        session._store(prefix + "proposal.json", json_text(proposal).encode("utf-8"))
        session._store(prefix + "model.md", proposal["model"]["readable_definition"].encode("utf-8"))
        status, reason = "definition_valid_proposal", None
    except ValueError as exc:
        status, reason = "definition_invalid", str(exc)
    record = {"revision": revision, "ordinal": ordinal, "status": status,
              "predecessor": predecessor, "change_reason": params.get("change_reason"),
              "model_binding": binding(model_bytes), "source_binding": binding(source_bytes),
              "assembly_notes": params["assembly_notes"], "reason": reason,
              "artifact": "lattice/" + prefix + "record.json",
              "source_fidelity": "requires_separate_conformance_or_review",
              "physical_constraints": "not_checked", "phase_assessment": "not_assessed"}
    if condition_bytes is not None:
        record['physical_conditions_binding'] = binding(condition_bytes)
    if predecessor == "previous":
        record["predecessor_origin"] = deepcopy(session.predecessor["origin"])
    if session.ledger["research"]:
        record["research"] = deepcopy(session.ledger["research"])
    session._store(prefix + "record.json", json_text(record).encode("utf-8"))
    session.ledger["revisions"].append(deepcopy(record))
    if status == 'definition_valid_proposal':
        payloads += ['proposal.json', 'model.md']
    session.register_resources([prefix + name for name in payloads + ['record.json']])
    names = [prefix + name for name in ['record.json', *payloads]]
    return {**record, "read_resources": [construction_research.reference(name, session.resources)
            for name in names if name in session.resources]}


@verb({"revision": TEXT, "decision": {"type": "string", "enum": ["revise", "continue", "research", "stop"]},
       "successor_revision": {**TEXT, "description": "For revise on previous, explicitly select a submitted direct successor for fresh independent checks."},
       "stop_kind": {"type": "string", "enum": ["pause", "abandon_candidate", "complete_episode"],
                     "description": "Required only for stop. Research disposition, not a scientific verdict; explain the cause in reason."},
       "numerical_research": {"type": "object", "description": "Optional next physical question for continue or revise. Use the existing research packet: question, resources (flat names with kind=reference and text), and target_answers=not_supplied. Do not include category answers, target-aware interpretation or solver settings. Numerical research owns parameter points, sizes, methods and precision.",
                              "properties": {"question": TEXT, "resources": {"type": "object"},
                                             "target_answers": {"type": "string", "enum": ["not_supplied"]}},
                              "required": ["question", "resources", "target_answers"], "additionalProperties": False},
       "reason": TEXT, "feedback_resources": {"type": "array", "minItems": 1,
                                              "uniqueItems": True, "items": TEXT}},
      ("revision", "decision", "reason", "feedback_resources"))
def respond(params, session):
    """Record a lattice proposer decision with frozen feedback; classify every stop without judging phase validity."""
    subject = session._revision(params["revision"])
    research = None
    if "numerical_research" in params:
        if params["decision"] not in {"continue", "revise"}:
            raise ValueError("A numerical research question accompanies continue or revise, not research or stop.")
        from autotqft.realization.study_handoff import numerical_research
        research = numerical_research(params["numerical_research"])
        research["selection_context"] = "target_aware_lattice_proposer"
    if params["decision"] == "research" and params["revision"] != "previous":
        raise ValueError("Research after feedback must bind previous; use research_decision before candidate selection.")
    successor = None
    if "successor_revision" in params:
        successor = session._revision(params["successor_revision"])
        if (params["revision"] != "previous" or params["decision"] != "revise" or
                successor.get("predecessor") != "previous" or
                successor.get("predecessor_origin") != subject.get("origin") or
                successor["status"] != "definition_valid_proposal"):
            raise ValueError("Select a definition-valid direct successor only when revising previous.")
    if params["revision"] == "previous" and not set(session.predecessor["required_feedback"]) <= set(params["feedback_resources"]):
        if session.predecessor["feedback_stage"] == "numerical_comparison":
            raise ValueError("A feedback response must cite both frozen numerical and target-aware analyses.")
        raise ValueError("A feedback response must cite every required frozen proposal check.")
    kinds = {"inputs/" + e["name"]: e["kind"] for e in session.manifest["files"]}
    references = []
    for key in params["feedback_resources"]:
        if (key not in session.resources or
                (kinds.get(key) not in {"blind_feedback", "numerical_evidence", "target_aware_analysis", "proposal_check"} and
                 not (key.startswith("revisions/") and key.endswith("/record.json")))):
            raise ValueError("Response must reference available frozen feedback records; use describe.response_guidance for current identifiers.")
        if kinds.get(key) == "proposal_check":
            read_proposal_check(session.resources[key], subject)
        references.append({"resource": key, **binding(session.resources[key])})
    if params["decision"] == "stop" and "stop_kind" not in params:
        raise ValueError("Specify stop_kind (pause, abandon_candidate or complete_episode) when decision is stop; explain the cause in reason.")
    # A model that fills every advertised field sends a stop_kind with a
    # non-stop decision; the decision governs and the qualifier is recorded as
    # ignored rather than turning a continue into a refusal.
    ignored = ["stop_kind"] if params["decision"] != "stop" and "stop_kind" in params else []
    record = {"revision": params["revision"], "decision": params["decision"],
              "reason": params["reason"], "feedback": references,
              **({"stop_kind": params["stop_kind"]} if params["decision"] == "stop" else {}),
              **({"ignored_inputs": ignored} if ignored else {}),
              **({"numerical_research": research} if research is not None else {}),
              "subject": {"model_binding": subject["model_binding"], "source_binding": subject["source_binding"],
                          **({"origin": subject["origin"]} if "origin" in subject else {})},
              "decision_authority": "proposer_research_decision_not_a_scientific_verdict"}
    if successor is not None:
        record["successor"] = {k: deepcopy(successor[k]) for k in ("revision", "model_binding", "source_binding")}
    key = "responses/%04d.json" % (len(session.ledger["responses"]) + 1)
    session._store(key, json_text(record).encode("utf-8"))
    session.ledger["responses"].append({"resource": key, **record})
    session.register_resources([key])
    return {"resource": key, **record}
