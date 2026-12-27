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
from autotqft.lattice import materials
from autotqft.lattice.expressions import load, loads
from autotqft.lattice.model import interpret
from autotqft.lattice.render import render
from autotqft.realization.lattice_task import (
    JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, artifact_name, binding, json_text, read_proposal_check,
    read_task, target_name, research_policy, research_preference, text_page, reference_name)
from autotqft.realization.proposal import prepare_proposal
from autotqft.realization import lattice_research
from autotqft.realization import construction_research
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


class Session(lattice_research.ResearchRecords):
    """One proposal invocation over fixed inputs and checked retained work."""

    def __init__(self, run_root, task_root, *, context=None, products=None):
        if run_root is None or not task_root:
            raise ValueError("A fresh run root and prepared lattice task are required.")
        manifest, inputs, raw_manifest = read_task(task_root)
        retained = None
        drafts = {}
        if context is not None:
            from autotqft.realization.research_invocation import check_invocation_root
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
        super().__init__(Path(run_root) / "lattice",
                         products=materials.product_root(run_root, 'lattice', products))
        for name in inputs:
            self._store("inputs/" + name, inputs.selected(name))
        self._store("inputs/inputs.json", raw_manifest)
        self.manifest = manifest
        from autotqft.realization.tqft_qualification import PredictionSources
        self.inputs = {"inputs/" + e["name"]: e for e in manifest["files"]}
        self.predictions = PredictionSources({k: e["kind"] for k, e in self.inputs.items()}, self.resources)
        # The index is an optional lookup, not a prerequisite to research.
        # Original task bytes are already bound; parse a catalogue only on use.
        self.catalogues = {'inputs/'+entry['name']: None
                           for entry in manifest['files'] if entry['kind'] == 'research_catalogue'}
        self.research_policy = research_policy(manifest, inputs)
        self.research_preference = research_preference(manifest, inputs)
        self.principles = construction_research.read_history(manifest, self.resources)
        self.ledger = {"input_binding": binding(raw_manifest),
                       "revisions": [], "responses": [], "research": [], "resources": [], "decision": None}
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
            if parent["category_binding"] != binding(inputs[target_name(inputs)]):
                raise ValueError("A continuation must retain its predecessor's target input.")
            kinds = {e["name"]: e["kind"] for e in manifest["files"]}
            required = parent.get("required_feedback")
            if (not isinstance(required, list) or
                    any(not isinstance(n, str) or n not in kinds for n in required) or
                    len(set(required)) != len(required)):
                raise ValueError("A continuation needs distinct available required feedback.")
            feedback_kinds = {kinds[n] for n in required}
            if not required:
                stage = "research"
            elif feedback_kinds == {"proposal_check"}:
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
                self._store(key, materials.select(context / 'lattice', key, binding(raw)))
            for name, raw in drafts.items():
                target = self.root / 'drafts' / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(raw)
                self.drafts[name] = raw
            for reference in self.ledger["research"]:
                key = reference["resource"]
                if json.loads(self.resources[key])["operation"] == "construction_principle":
                    self.principles.append(construction_research.view(key, self.resources))

    def commit_output(self, references, **completed):
        """Commit semantic state and its ordered resources in one ledger update.

        Stage the update before changing the dictionary shared with Worker.
        Uncommitted files stay in the original invocation for diagnosis.
        """
        completed['resources'] = [*self.ledger['resources'], *references]
        self.ledger.update(completed)

    def record_research(self, operation, result, files):
        """Publish research and any selected decision with their exact outputs."""
        prefix = "research/%04d/" % (len(self.ledger["research"]) + 1)
        refs = []
        for name, raw in files.items():
            key = prefix + name
            self._store(key, raw)
            refs.append({"resource": key, **binding(raw)})
        record = {"operation": operation, **result, "files": refs,
                  "research_authority": "research_material_not_independent_check_or_phase_evidence"}
        key = prefix + "record.json"
        self._store(key, json_text(record).encode("utf-8"))
        ref = {"resource": key, **binding(self.resources[key])}
        completed = {'research': [*self.ledger['research'], ref]}
        if operation == 'lattice_decision':
            completed['decision'] = ref
        self.commit_output([*refs, ref], **completed)
        return {"resource": key, **record}

    def discard_unregistered_resources(self):
        registered = {ref['resource'] for ref in self.ledger['resources']}
        for key in list(self.resources):
            if not key.startswith('inputs/') and key not in registered:
                del self.resources[key]
                self.resources.originals.pop(key, None)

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

    def candidates(self):
        """Exact record identifiers for selecting work; no implicit latest candidate."""
        result = {'revisions/' + row['revision'] + '/record.json': row
                  for row in self.ledger['revisions']}
        if self.predecessor is not None:
            parent = json.loads(self.resources[self.predecessor['input_resource']])
            result['inputs/' + parent['files']['record.json']['name']] = self.predecessor
        return result

    def required_sources(self):
        from autotqft.realization.lattice_task import read_research_feedback
        required = list(self.predecessor['required_feedback']) if self.predecessor else []
        feedback = read_research_feedback(self.resources)
        if feedback:
            required.extend(ref['resource'] for ref in feedback['reports'])
        current = construction_research.current_feedback(self.principles, self.resources)
        if current:
            required.extend(row['check'] for row in current['requests'])
        return list(dict.fromkeys(required))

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
    """Page available read-only resources: count is 1 through 50 (default 25).

    Offset starts at 0; follow next_offset when more entries are needed. Use recall
    for principles and read for their dependencies. Research feedback is a bound
    resource locator; read its selected JSON fields rather than expanding every
    historical material on each resource page.
    """
    from autotqft.realization.lattice_task import read_research_feedback, resource_description
    resources = list(session.resources.items())
    feedback = read_research_feedback(session.resources)
    if feedback is not None:
        key = feedback['resource']
        feedback = {'resource': key, **binding(session.resources[key]),
                    'report_count': len(feedback['reports']), 'material_count': len(feedback['materials'])}
    offset = params.get("offset", 0)
    if offset > len(resources):
        raise ValueError("Offset exceeds resource count.")
    end = min(len(resources), offset + params.get("count", 25))
    return {
        "role": "lattice_proposer", "coordinate": "lattice",
        "tqft_predictions": session.predictions.index(),
        "supplied_target": deepcopy(session.predictions.supplied),
        "resources": [resource_description(key, raw, session.inputs,
                         "research_material" if key.startswith("research/") else "proposal_record")
                      for key, raw in resources[offset:end]],
        "total_resources": len(resources), "offset": offset,
        "next_offset": end if end < len(resources) else None,
        "drafts": sorted(session.drafts),
        "predecessor": deepcopy(session.predecessor),
        "research_policy": deepcopy(session.research_policy),
        "research_preference": session.research_preference,
        "research_catalogues": [{"resource": name, **binding(session.resources[name])}
                                for name in session.catalogues],
        "research_feedback": feedback,
        "construction_research": {"total_principles": len(session.principles),
            "current_feedback": construction_research.current_feedback(session.principles, session.resources),
            "lookup": "Use recall to search or list every version; read a selected principle at offset 0 for its current dependency identifiers."},
        "decision_guidance": {
            "candidates": {key: {field: row[field] for field in ('revision', 'status', 'model_binding', 'source_binding')}
                           for key, row in session.candidates().items()},
            "required_sources": session.required_sources(),
            "usage": "Use decide once to deliver your next action. Select the intended candidate by its exact record resource. Cite required feedback. Research and stop need no model; checks explicitly select named subject materials and a question. No principle record is required. A study selects a mechanically valid candidate; independent source checks and numerical evidence retain separate authority."},
        "feedback": deepcopy({key: value for key, value in session.ledger.items() if key != 'resources'}),
        "capabilities": ["read prepared research inputs", "write drafts and freeze research notes",
                         "check and render physical definitions", "freeze proposals",
                         "evaluate selected exact physical Hamiltonian columns",
                         "inspect ordered fusion channels and exact F/R blocks from the public category input",
                         "deliver an explicit lattice research decision",
                         "retain, revise, withdraw and reuse construction principles",
                         "request scoped independent construction checks before selection or after candidate feedback",
                         "choose a fresh research continuation or an explicit research stop",
                         "recall all matching retained principles with their scoped feedback",
                         "search supplied research catalogues across literature, proposals and unsuccessful work",
                         "run confined Python proposal diagnostics"] +
                        (["search and fetch public arXiv sources"]
                         if session.research_policy["literature_access"] == "enabled" else []),
        "diagnostic_execution": confined.execution_capability(),
        "pdf_dependencies": lattice_research.pdf_dependencies(),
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
    if "inputs/category.json" not in session.inputs:
        raise ValueError("A supplied physical target has no category presentation.")
    raw = session.resources["inputs/category.json"]
    return {"resource": "inputs/category.json", **binding(raw),
            **presentation_slice(json.loads(raw), params["kind"], params["labels"])}


@verb({"resource": TEXT, "query": {"type": "string"},
       "kind": {"type": "string", "enum": ["model", "research", "evidence", "assessment"]},
       "origin": TEXT, "aspect": TEXT, "status": TEXT,
       "offset": {"type": "integer", "minimum": 0},
       "count": {"type": "integer", "minimum": 1, "maximum": 20}}, ("resource",))
def catalogue(params, session):
    """Search a supplied research catalogue; empty query lists every selected record.

    Read each hit's json_path in the same resource for its complete original
    description and limitations. Follow next_offset for remaining hits. Unknown
    orders and unsuccessful research remain visible. Origins, model relationships,
    novelty and phase judgments are separate; no hit is an admission decision.
    The supplied snapshot and its coverage are explicit, not global knowledge.
    """
    from autotqft.lattice.catalogue import read_snapshot, search
    key = params['resource']
    if key not in session.catalogues:
        raise ValueError('Select a supplied research_catalogue resource from describe.')
    if session.catalogues[key] is None:
        # A failed lookup reports its error without disabling other research.
        session.catalogues[key] = read_snapshot(json.loads(session.resources[key]))
    return {'resource': key, **binding(session.resources[key]),
            **search(session.catalogues[key], **{name: value for name, value in params.items() if name != 'resource'})}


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
    Use decide(action="check") to select an exact version, question and
    permitted material. Retaining a principle does not request execution.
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
    result.update(sources=sources, feedback=responses, input_binding=deepcopy(session.ledger["input_binding"]),
                  predecessor=construction_research.reference(previous, session.resources) if previous else None,
                  scientific_assessment="not_independently_established", phase_assessment="not_assessed")
    recorded = session.record_research("construction_principle", result, {"principle.md": note})
    current = construction_research.view(recorded["resource"], session.resources)
    session.principles.append(current)
    return {**recorded, "read_view": current}


@verb({"action": {"type": "string", "enum": ["research", "check", "study", "stop"]},
       "reason": {**TEXT, "description": "Assess what the evidence answers at the selected scope, then justify the work or stop. Evaluate further-work recommendations independently; distinguish a remaining requirement from a new stronger question. Auxiliary completion, realization and continuing search are distinct; retain useful finite order evidence with incomplete identity."},
       "sources": {"type": "array", "minItems": 1, "uniqueItems": True, "items": TEXT},
       "candidate": {**TEXT, "description": "Exact candidate record resource from describe or propose. Select the intended candidate directly, including a newly submitted revision."},
       "checks": {"type": "array", "minItems": 1, "items": {"type": "object", "properties": {
           "subjects": {"type": "object", "minProperties": 1, "additionalProperties": TEXT,
                        "description": "Explicit names mapped to immutable material resources: claims, derivations, code or a model/source pair. No principle record is required."}, "question": TEXT,
           "resources": {"type": "array", "items": TEXT, "uniqueItems": True}},
           "required": ["subjects", "question", "resources"], "additionalProperties": False}},
       "numerical_research": {"type": "object", "properties": {"question": TEXT,
           "resources": {"type": "object",
               "description": "Optional inline reference text keyed by a flat .md, .txt or .json filename; use {} when none is needed. Values are {kind: reference, text: ...}, not resource paths.",
               "additionalProperties": {"type": "object", "properties": {
                   "kind": {"type": "string", "enum": ["reference"]}, "text": TEXT},
                   "required": ["kind", "text"], "additionalProperties": False}},
           "target_answers": {"type": "string", "enum": ["not_supplied"]}},
           "required": ["question", "resources", "target_answers"], "additionalProperties": False,
           "description": "Optional physical question and general references for a selected study. Explain the physical uncertainty to resolve; explicit geometry, growth or retained-state refinement is supported when required by that question. Distinguish required scope from suggested tactics; numerics chooses solver settings and allocations. Exclude target answers."},
       "stop_kind": {"type": "string", "enum": ["pause", "abandon_candidate", "complete_episode"]}},
      ("action", "reason", "sources"))
def decide(params, session):
    """Deliver one next action and end this turn: research, explicit check, numerical study or scoped stop."""
    from autotqft.lattice.research import decide as decision
    candidates = session.candidates()
    selected = params.get('candidate')
    if selected is not None:
        if selected not in candidates:
            raise ValueError("Select an exact candidate record from describe or propose.")
        if params['action'] == 'study' and candidates[selected]['status'] != 'definition_valid_proposal':
            raise ValueError("A study needs a mechanically valid candidate.")
    ref = lambda key: construction_research.reference(key, session.resources)
    checks = []
    for request in params.get('checks', []):
        for key in [*request['subjects'].values(), *request['resources']]:
            reference_name(key, session.resources[key], prefix='material')
        checks.append({'subjects': {name: ref(key) for name, key in request['subjects'].items()}, 'question': request['question'],
                       'resources': [ref(key) for key in request['resources']]})
    research = None
    if 'numerical_research' in params:
        from autotqft.realization.study_handoff import numerical_research
        research = numerical_research(params['numerical_research'])
        research['selection_context'] = 'target_aware_lattice_proposer'
    result = decision(action=params['action'], reason=params['reason'],
        sources=[ref(key) for key in params['sources']],
        candidate=ref(selected) if selected is not None else None, checks=checks,
        numerical_research=research, stop_kind=params.get('stop_kind'), required_sources=session.required_sources())
    result['input_binding'] = deepcopy(session.ledger['input_binding'])
    recorded = session.record_research('lattice_decision', result, {})
    return {**recorded, 'status': 'decision_recorded'}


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
    if params['code'] in session.resources:
        files['code.txt'] = session.resources.selected(params['code'])
    for item in params.get('inputs', []):
        if item['resource'] in session.resources:
            files['input-' + item['name']] = session.resources.selected(item['resource'])
    return session.record_research("proposal_calculation", result, files)


def algebra_request(params, session, operation):
    result, files = lattice_research.algebra(session._document(params['problem']), operation,
                                            seconds=params.get('seconds', 30))
    if params['problem'] in session.resources:
        files['input-problem.json'] = session.resources.selected(params['problem'])
    return session.record_research('operator_algebra_' + operation, result, files)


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
    if params['model'] in session.resources:
        files['input-model.json'] = session.resources.selected(params['model'])
    if isinstance(params["states"], str):
        result["states_resource"] = params["states"]
        if params['states'] in session.resources:
            files['input-states.json'] = session.resources.selected(params['states'])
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
       "physical_conditions": {**TEXT, "description": "Optional JSON draft/resource declaring physical charge or filling conditions for this H. Use charges: [] explicitly for no restriction. Omission means unspecified, not inferred from an N parameter or initial state. Conditions are retained declarations; numerical input interprets them at the chosen size."},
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
    session._store(prefix + "model.json", session.resources.selected(params['model'])
                   if params['model'] in session.resources else model_bytes)
    session._store(prefix + "source.md", session.resources.selected(params['source'])
                   if params['source'] in session.resources else source_bytes)
    # Inputs belong to the attempted question even when interpretation fails.
    payloads = ['model.json', 'source.md']
    if condition_bytes is not None:
        session._store(prefix + 'physical_conditions.json', session.resources.selected(params['physical_conditions'])
                       if params['physical_conditions'] in session.resources else condition_bytes)
        payloads.append('physical_conditions.json')
    try:
        conditions = None
        if condition_bytes is not None:
            conditions = loads(condition_bytes.decode('utf-8'))
            if not isinstance(conditions, dict):
                raise ValueError('Physical conditions must be an explicit structured declaration.')
        proposal = prepare_proposal(session.resources.selected(prefix + "model.json").path,
                                    session.resources.selected(prefix + "source.md").path, method="dsh_tool_authored",
                                    assembly_notes=params["assembly_notes"], physical_conditions=conditions)
        if proposal["model"]["format"] != "lattice-model@v2":
            raise ValueError("This program authors lattice-model@v2.")
        # The task owns the complete target once; revisions bind that exact input.
        del proposal["category_input"]
        subject = target_name({e['name'] for e in session.manifest['files']})
        proposal["category_resource"] = construction_research.reference("inputs/" + subject, session.resources)
        from autotqft.realization.lattice_task import candidate_context
        context = candidate_context(session.manifest, {
            e['name']: session.resources['inputs/' + e['name']] for e in session.manifest['files']})
        proposal["research_context"] = [
            {"kind": kind, **construction_research.reference("inputs/" + name, session.resources)}
            for name, (kind, _raw) in context.items() if name != subject]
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
    if status == 'definition_valid_proposal':
        record['proposal_binding'] = binding(session.resources[prefix + 'proposal.json'])
    if predecessor == "previous":
        record["predecessor_origin"] = deepcopy(session.predecessor["origin"])
    if session.ledger["research"]:
        record["research"] = deepcopy(session.ledger["research"])
    session._store(prefix + "record.json", json_text(record).encode("utf-8"))
    if status == 'definition_valid_proposal':
        payloads += ['proposal.json', 'model.md']
    session.commit_output(
        [construction_research.reference(prefix + name, session.resources)
         for name in payloads + ['record.json']],
        revisions=[*session.ledger['revisions'], deepcopy(record)])
    names = [prefix + name for name in ['record.json', *payloads]]
    return {**record, "read_resources": [construction_research.reference(name, session.resources)
            for name in names if name in session.resources]}
