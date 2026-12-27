"""Freeze explicit realization-role inputs; category export uses public readers.

This is a local selection of checked research material, not a category or phase
admission format. The operator selects originals; the agent reads their bytes.
Independent-context check tasks bind a principle or model/source pair and do
not require category data or import another role's complete history.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from autotqft.realization.category_input import read_category_input, read_category_snapshot
from autotqft.lattice.expressions import loads
from autotqft.lattice import materials
from autotqft.lattice.checks import read_scoped_check
from autotqft.realization.research_question import TARGET_FIELDS
from autotqft.realization.resource_read import JSON_SELECTION, JSON_SELECTIONS, JSON_KEYS, text_page


KINDS = {"category", "target", "brief", "reference", "physical_interpretation", "topological_qualification",
         "blind_feedback", "numerical_evidence", "target_aware_analysis", "proposal_check", "predecessor",
         "construction_history", "construction_check", "research_policy", "research_preference", "check_subject",
         "research_catalogue"}
RESEARCH_PREFERENCES = ("microscopic", "exact", "neutral")
TASK_SETTINGS = {'research_policy', 'research_preference'}
TARGET_KINDS = {'category', 'target', 'physical_interpretation', 'topological_qualification'}
STANDING_CONTEXT = TARGET_KINDS | {'research_catalogue'} | TASK_SETTINGS
SYMBOLIC_ARCHIVE_KINDS = {"physical", "symbolic_spec", "symbolic_subject", "brief", "kernel", "tool_history", "reference", "target_context"}
_REPO = Path(__file__).resolve().parents[3]
REFERENCES = {
    "authoring.md": "docs/design/lattice-model-authoring-template.md",
    "physical-conditions.md": "docs/design/lattice-physical-conditions.md",
    "model-contract.md": "docs/design/lattice-model-contract-draft.md",
    "model-schema.json": "harness/contracts/lattice-model.v2.schema.json",
    "operator-algebra.md": "docs/design/examples/operator-algebra-research-guide.md",
    "exact-algebraic.txt": "prototype/autotqft/backends/exact_algebraic.py",
}


def target_name(inputs):
    """The proposal binds exactly one original subject, regardless of prediction source."""
    return 'category.json' if 'category.json' in inputs else 'target.json'


def selected_target(kinds):
    """Use the same subject rule for a prepared task and its retained owner input."""
    originals = {name: kind for name, kind in kinds.items() if kind in {'category', 'target'}}
    if originals == {'category.json': 'category'}:
        return 'category.json'
    if originals != {'target.json': 'target'}:
        raise ValueError('Select exactly one original category or physical target.')
    if 'category.json' in kinds or 'topological_qualification' in kinds.values():
        raise ValueError('A supplied hypothesis cannot stand in for a verified category.')
    return 'target.json'


def supplied_target(raw):
    """A physical hypothesis supplies only the quantities it actually predicts."""
    from autotqft.evidence.exact_json import loads_source_json
    return validate_target(loads_source_json(raw, allow_float=True))


def validate_target(value):
    if (not isinstance(value, dict) or value.keys() != TARGET_FIELDS
            or any(not isinstance(value[k], str) or not value[k].strip() for k in ('target', 'source'))
            or not isinstance(value['physical_scope'], dict)
            or not isinstance(value['physical_scope'].get('type'), str)
            or not value['physical_scope']['type'].strip()
            or not isinstance(value['predictions'], dict)):
        raise ValueError('Supply a named target, source, physical_scope with type, and predictions.')
    return value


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
    raw = materials.data(raw)
    return {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}


def resource_description(key, raw, inputs, default_kind):
    """Use the manifest binding checked at task intake for immutable inputs."""
    if key in inputs:
        entry = inputs[key]
        return {"resource": key, **{name: entry[name] for name in ("kind", "sha256", "byte_count")}}
    return {"resource": key, "kind": default_kind, **binding(raw)}


def reference_name(resource, raw, *, prefix):
    """Preserve an original research payload as text, PDF or opaque binary.

    The caller retains the original resource name and byte binding in its
    index. This does not decode arrays, extract text or give data code authority.
    """
    raw = materials.data(raw)
    suffix = Path(resource).suffix.lower()
    if suffix == ".pdf" and not raw.startswith(b"%PDF-"):
        suffix = ".bin"
    if suffix not in {".pdf", ".bin"}:
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            suffix = ".bin"
        else:
            suffix = suffix if suffix in {".json", ".md", ".txt"} else ".txt"
    return artifact_name(prefix + "-" + binding(raw)["sha256"] + suffix,
                         allow_pdf=True, allow_binary=True)


def read_research_feedback(resources):
    """Resolve selected check feedback without a principle or invocation history."""
    key = 'inputs/research-feedback.json'
    if key not in resources:
        return None
    guide = json.loads(resources[key])
    for ref in [*guide['reports'], *guide['materials']]:
        if binding(resources[ref['resource']]) != {k: ref[k] for k in ('sha256', 'byte_count')}:
            raise ValueError('Missing or changed research feedback material.')
    return {'resource': key, **guide}


def candidate_check_subjects(record, read):
    """Select a candidate's microscopic question, without its category context.

    Arbitrary material checks still select their own subjects. This selection
    is shared only by automatic whole-candidate checks and keeps omission
    distinct from explicitly unrestricted physical conditions.
    """
    names = [('model_binding', 'model.json'), ('source_binding', 'source.md')]
    if 'physical_conditions_binding' in record:
        names.append(('physical_conditions_binding', 'physical_conditions.json'))
    return {key: (name, read(name, record[key])) for key, name in names}


def read_proposal_check(raw, subject):
    """Read original scoped evidence binding this model and source.

    Check subject names are labels, not a second physical contract. Additional
    subjects (for example physical conditions) and every row's complete scope
    remain unchanged; matching inputs does not establish conformance or a phase.
    """
    from autotqft.lattice.checks import binds_inputs
    report = json.loads(raw)
    if not binds_inputs(report, [subject[key] for key in ('model_binding', 'source_binding')]):
        raise ValueError('Check must bind this model/source and carry no phase assessment.')
    return read_scoped_check(raw, report['subject'])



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


def research_preference(manifest, files):
    """Read the destination task's soft preference, independently of permissions.

    Historical material remains a reference. Absence adds no output preference;
    the research brief can still express the actual scientific question.
    """
    names = [e["name"] for e in manifest["files"] if e["kind"] == "research_preference"]
    if len(names) > 1:
        raise ValueError("A task has at most one active research preference.")
    value = files[names[0]].decode("utf-8").strip() if names else "neutral"
    if value not in RESEARCH_PREFERENCES:
        raise ValueError("Select microscopic, exact or neutral research preference.")
    return value


def read_task(root, *, role="lattice_proposer"):
    """Reopen every bound input; no symlinks, omitted bytes or extra readers."""
    root = Path(root).resolve(strict=True)
    manifest_path = root / "inputs.json"
    if manifest_path.is_symlink():
        raise ValueError("Task manifest must be a regular file.")
    raw_manifest = materials.read(root, "inputs.json")
    manifest = loads(raw_manifest.decode("utf-8"))
    if (not isinstance(manifest, dict) or set(manifest) != {"role", "files"} or
            manifest["role"] != role or role not in {"lattice_proposer", "target_comparison", "proposal_check", "symbolic_research"} or
            not isinstance(manifest["files"], list)):
        raise ValueError("Expected inputs for the selected research role.")
    files = materials.Files()
    names = set()
    for entry in manifest["files"]:
        if (not isinstance(entry, dict) or set(entry) != {"name", "kind", "sha256", "byte_count"} or
                type(entry["byte_count"]) is not int or not isinstance(entry["kind"], str)):
            raise ValueError("Invalid input binding.")
        name = artifact_name(entry["name"], allow_pdf=entry["kind"] == "reference", allow_binary=entry["kind"] == "reference")
        folded = name.casefold()
        if (folded in names or entry["kind"] not in (SYMBOLIC_ARCHIVE_KINDS if role == "symbolic_research" else KINDS) or
                folded == "inputs.json"):
            raise ValueError("Invalid or duplicate task input.")
        selected = materials.select(root, name, entry)
        raw = selected.raw
        if not name.endswith((".pdf", ".bin")):
            raw.decode("utf-8")
        files.add(name, selected)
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
    else:
        if kinds.get("brief.md") != "brief":
            raise ValueError("A research brief is required.")
        if selected_target(kinds) == 'target.json':
            supplied_target(files['target.json'])
    for name, kind in kinds.items():
        if kind == 'topological_qualification':
            from autotqft.realization.tqft_qualification import read_bound_result
            read_bound_result(files[name], json.loads(files['category.json']))
    research_policy(manifest, files)
    research_preference(manifest, files)
    return manifest, files, raw_manifest


def freeze_task(output, *, role, files, material_root=None):
    """Retain new typed inputs or select checked Materials for one role.

    New bytes freeze mutable inputs into a durable owner; a Material references
    an existing immutable original. Independent export is an explicit operation.
    """
    if role not in {"lattice_proposer", "target_comparison", "proposal_check"}:
        raise ValueError("Unknown research role.")
    for name, (kind, value) in files.items():
        raw = materials.data(value)
        artifact_name(name, allow_pdf=kind == "reference", allow_binary=kind == "reference")
        if kind not in KINDS or name == "inputs.json":
            raise ValueError("Invalid task resource.")
        if not name.endswith((".pdf", ".bin")):
            raw.decode("utf-8")
    manifest = {"role": role, "files": [
        {"name": name, "kind": kind, **binding(raw)}
        for name, (kind, raw) in files.items()]}
    research_policy(manifest, {name: materials.data(raw) for name, (_, raw) in files.items()})
    research_preference(manifest, {name: materials.data(raw) for name, (_, raw) in files.items()})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    owner = Path(material_root) if material_root is not None else output.with_name(output.name + '-materials')
    for name, (_, value) in files.items():
        materials.retain(output, name, value, owner=owner)
    (output / "inputs.json").write_text(json_text(manifest), encoding="utf-8")
    read_task(output, role=role)
    return manifest


def task_context(manifest, inputs):
    """Select standing context from an already checked destination task.

    An empty selection means no current optional context, not historical
    permissions. These files never enter the blind numerical question.
    """
    return {e['name']: (e['kind'], inputs.selected(e['name']))
            for e in manifest['files'] if e['kind'] in STANDING_CONTEXT}


def inherited_context(context, *, current=None):
    """Carry a selected candidate's context without reactivating old feedback.

    Standing scientific intent keeps its role. Other original bytes use the
    existing content-derived historical names, so successive reports cannot
    overwrite each other. The original proposal binds their identity; no
    producing invocation or additional history registry is needed. When a
    current task supplies standing context (including an empty selection),
    historical optional context remains reference material. An unchanged
    candidate retains its exact category; a new interpretation must bind it.
    """
    if current is not None:
        original = target_name(context)
        raw_target = materials.data(context[original][1])
        category = None
        for name, (kind, raw) in current.items():
            if kind not in STANDING_CONTEXT:
                raise ValueError('Current context contains only standing lattice research inputs.')
            if kind in {'category', 'target'} and (name != original or materials.data(raw) != raw_target):
                raise ValueError('Current research context cannot change the candidate category or target.')
            if kind == 'topological_qualification' and original != 'category.json':
                raise ValueError('A computed result requires the original category.')
            if original == 'category.json' and kind in {'physical_interpretation', 'topological_qualification'}:
                from autotqft.realization.tqft_qualification import read_bound_result
                if category is None:
                    category = json.loads(raw_target)
                read_bound_result(materials.data(raw), category, note=kind == 'physical_interpretation')
    standing = {name for name, (kind, _) in context.items() if kind in STANDING_CONTEXT}
    if 'construction-context.json' in context:
        standing.add('construction-context.json')
        standing.update(row['resource'] for row in json.loads(context['construction-context.json'][1])['resources'])
    files = {}
    for name in context:
        kind, raw = context.selected(name) if isinstance(context, materials.Files) else context[name]
        if name not in standing or (current is not None and kind in STANDING_CONTEXT - {'category', 'target'}):
            name, kind = reference_name(name, raw, prefix='history'), 'reference'
        files[name] = (kind, raw)
    for name, (kind, raw) in (current or {}).items():
        if name in files and (files[name][0], materials.data(files[name][1])) != (kind, materials.data(raw)):
            raise ValueError('Current task context conflicts with retained scientific material.')
        files[name] = (kind, raw)
    return files


def comparison_materials(context):
    """Select original target files from the resolved current research context.

    Ordinary Host comparison and explicit remote preparation share this selection.
    Returned names are logical input names, not local locator filenames. Preserve
    the values' original bytes when staging them for a separate file owner. This
    neither deploys files nor grants access; physical inputs and numerical reports
    are supplied separately. Unselected history and research policy stay outside
    this target bundle.
    """
    names = {name for name, (kind, _) in context.items()
             if kind in TARGET_KINDS}
    if 'construction-context.json' in context:
        names.add('construction-context.json')
        index = json.loads(materials.data(context['construction-context.json'][1]))
        names.update(row['resource'] for row in index['resources'])
    missing = names - context.keys()
    if missing:
        raise ValueError('Missing selected comparison material: ' + ', '.join(sorted(missing)))
    return {name: (context.selected(name) if isinstance(context, materials.Files)
                   else context[name])[1] for name in context if name in names}


def candidate_context(manifest, inputs):
    """Select standing task context, not an invocation's accumulated history.

    Category-construction members are explicitly named by their existing input
    index. Their filenames alone do not assign meaning or proof authority.
    """
    names = {e['name'] for e in manifest['files'] if e['kind'] in STANDING_CONTEXT |
             {'brief', 'proposal_check', 'blind_feedback', 'numerical_evidence', 'target_aware_analysis'}}
    # Original context may have historical names now. Resolve the bindings of
    # the selected predecessor rather than guessing which filenames to keep.
    by_binding = {(e['sha256'], e['byte_count']): e['name'] for e in manifest['files']}
    for entry in manifest['files']:
        if entry['kind'] == 'predecessor':
            parent = json.loads(inputs[entry['name']])
            proposal = json.loads(inputs[parent['files']['proposal.json']['name']])
            for ref in proposal.get('research_context', []):
                name = by_binding.get((ref['sha256'], ref['byte_count']))
                if name is None:
                    raise ValueError('Missing original candidate research context: ' + ref['resource'])
                names.add(name)
    if 'construction-context.json' in inputs:
        index = json.loads(inputs['construction-context.json'])
        names.add('construction-context.json')
        names.update(row['resource'] for row in index['resources'])
    # Keep the selected independent reports and their explicitly indexed
    # evidence. A repaired successor must not lose the counterexample that
    # motivated it; unrelated drafts/attempt history need not be reopened.
    if 'check-evidence.json' in inputs:
        names.add('check-evidence.json')
        index = json.loads(inputs['check-evidence.json'])
        names.update(row['resource'].removeprefix('inputs/') for row in index['resources'].values())
    feedback = read_research_feedback({'inputs/' + name: raw for name, raw in inputs.items()})
    if feedback:
        names.add('research-feedback.json')
        names.update(ref['resource'].removeprefix('inputs/')
                     for ref in [*feedback['reports'], *feedback['materials']])
    if 'handoff.json' in inputs and 'comparison.json' in inputs:
        names.add('handoff.json')
        index_name = 'comparison-quantities-' + binding(inputs['comparison.json'])['sha256'] + '.json'
        if index_name in inputs:
            names.add(index_name)
            names.update(ref['resource'].removeprefix('inputs/')
                         for ref in json.loads(inputs[index_name])['resources'].values())
    if 'numerical-feedback.json' in inputs:
        names.add('numerical-feedback.json')
        index = json.loads(inputs['numerical-feedback.json'])
        references = [index[key] for key in ('model','question','assessment','comparison')]
        if 'physical_conditions' in index:
            references.append(index['physical_conditions'])
        references.extend(row for group in ('observations','comparisons') for row in index[group].values())
        names.update(row['resource'].removeprefix('inputs/') for row in references)
    return {e['name']: (e['kind'], inputs[e['name']]) for e in manifest['files'] if e['name'] in names}


def add_tqft_arguments(parser):
    """Use the same explicit selections for retained categories and category-run handoffs."""
    parser.add_argument("--qualify", action="store_true", help="Derive category-level TQFT data from the original proof.")
    parser.add_argument("--qualification-seconds", type=float, help="Optional native allowance for --qualify.")
    parser.add_argument("--tqft-report", action="append", dest="tqft_reports", default=[],
                        help="Reuse a theory Worker's original tqft/NNNN.json. Repeat for a selected spin report.")
    parser.add_argument("--spin-extension-root", help="Complete retained braided proof of a selected modular extension.")
    parser.add_argument("--spin-selection", help="JSON file with fermion (extension label) and embedding (parent to extension).")
    parser.add_argument("--spin-extension-properties", help="Optional original property record of the extension.")
    parser.add_argument("--spin-seconds", type=float, help="Optional native allowance for the selected torus refinement.")


def prepare_lattice_task(output, *, category_root=None, target=None, brief, interpretation=None,
                         interpretation_profile=None, resources=(), literature_access=None,
                         allow_uninterpreted=False, interpretation_witness=None,
                         interpretation_seconds=None, preference=None, category_properties=None,
                         qualify=False, qualification_seconds=None, tqft_reports=(),
                         spin_extension_root=None, spin_selection=None, spin_extension_properties=None,
                         spin_seconds=None):
    """Freeze a verified category or a supplied physical hypothesis and its research context.

    Each resource is (flat name, kind, path or bytes); PDF and opaque .bin
    references may contain non-UTF-8 bytes. Feedback is supplied by its
    owning stage; snapshot integrity does not qualify that stage's science
    or assert that its original execution was target blind.
    """
    resources = tuple(resources)
    if any(kind == "topological_qualification" for _, kind, _ in resources):
        raise ValueError("Computed TQFT results come from --qualify or an original --tqft-report, not supplied JSON.")
    if interpretation is not None and interpretation_profile is not None:
        raise ValueError("Select a supplied interpretation or an implemented profile, not both.")
    if type(qualify) is not bool or qualification_seconds is not None and not qualify:
        raise ValueError('Qualification is an explicit operation; its allowance needs qualify=True.')
    if (spin_extension_root is None) != (spin_selection is None) or (
            spin_extension_root is None and (spin_extension_properties is not None or spin_seconds is not None)):
        raise ValueError("Select both a spin extension root and a fermion/embedding file.")
    if spin_extension_root is not None and Path(output).resolve().is_relative_to(Path(spin_extension_root).resolve()):
        raise ValueError("Task output must be outside the original extension proof.")
    if (category_root is None) == (target is None):
        raise ValueError('Select either a retained category or a physical target.')
    source = Path(category_root if target is None else target).resolve(strict=True)
    files = {"brief.md": ("brief", Path(brief).read_bytes())}
    if not files["brief.md"][1].decode("utf-8").strip():
        raise ValueError("A nonempty research brief is required.")
    selected = [(name, "reference", _REPO / path) for name, path in REFERENCES.items()]
    if literature_access is not None:
        selected.append(("research-policy.json", "research_policy",
                         json_text({"literature_access": literature_access}).encode()))
    if preference is not None:
        if preference not in RESEARCH_PREFERENCES:
            raise ValueError("Select microscopic, exact or neutral research preference.")
        selected.append(("research-preference.txt", "research_preference", (preference + "\n").encode()))
    if interpretation is not None:
        selected.append(("interpretation.json", "physical_interpretation", interpretation))

    def freeze():
        selected.extend(resources)
        for name, kind, path in selected:
            artifact_name(name, allow_pdf=kind == "reference", allow_binary=kind == "reference")
            if (name.casefold() in {n.casefold() for n in files} or name.casefold() in {"inputs.json", "category.json"} or
                    kind not in KINDS - {"category", "target", "brief"}):
                raise ValueError("Invalid or duplicate resource: " + name)
            raw = path if isinstance(path, (bytes, materials.Material)) else Path(path).read_bytes()
            files[name] = (kind, raw)
        if Path(output).resolve().is_relative_to(source):
            raise ValueError("Task output must be outside retained category evidence.")
        return freeze_task(Path(output).absolute(), role="lattice_proposer", files=files)

    if target is not None or source.is_file():
        if (qualify or spin_extension_root is not None or tqft_reports or category_properties is not None
                or interpretation_profile is not None or interpretation_witness is not None
                or interpretation_seconds is not None):
            raise ValueError('Category operations require a retained category input.')
        raw = source.read_bytes()
        supplied_target(raw)
        files['target.json'] = ('target', raw)
        return freeze()

    from autotqft.verification.tqft import GENERAL_PROFILE, MATRIX_PROFILE
    native_profile = interpretation_profile in (GENERAL_PROFILE, MATRIX_PROFILE)
    if ((interpretation_witness is not None or interpretation_seconds is not None) and
            not native_profile):
        raise ValueError("Witness and native seconds require the general or supplied matrix interpretation profile.")
    from autotqft.evidence.category_properties import PropertyRecord
    properties = (PropertyRecord.load(category_properties if isinstance(category_properties, bytes)
                  else Path(category_properties).read_bytes()) if category_properties is not None else None)
    if qualify or spin_extension_root is not None or interpretation_profile == GENERAL_PROFILE:
        from autotqft.evidence import tqft
        category, retained_bytes, checked = read_category_snapshot(category_root, properties=properties)
    else:
        category, retained_bytes = read_category_input(category_root, properties=properties)
    context = category.get("construction_context")
    # The public category reader owns original member roles and bytes. Task
    # preparation does not infer a proof layout from a receipt/result format.
    references = dict(category["retained_members"])
    if properties is not None:
        references["category_properties"] = properties.reference
    if references:
        readable = []
        for role, ref in references.items():
            raw = retained_bytes[ref["artifact_id"]]
            name = "retained-" + role + ".json"
            selected.append((name, "reference", raw))
            readable.append({"role": role, "reference": ref, "resource": name})
        selected.append(("construction-context.json", "reference", json_text({
            "subject": context["subject"], "category_resource": "category.json",
            "resources": readable,
            "scope": "Original retained members and explicitly selected property evidence listed here are readable task resources. Typed views remain in category.json; the property supplement preserves its own original checks and witnesses. Other nested references, including implementation provenance, are not advertised as readable; this index grants no scientific authority.",
        }).encode("utf-8")))
    def progress(event):
        print(json_text(event), file=sys.stderr, flush=True)

    qualified = None
    if interpretation_profile == GENERAL_PROFILE:
        from autotqft.evidence.exact_json import loads_source_json
        from autotqft.realization.tqft_interpretation import InterpretationUnavailable
        from autotqft.verification.tqft import direct_observables, general_gram
        gram = None
        if interpretation_witness is not None:
            raw = interpretation_witness if isinstance(interpretation_witness, bytes) else Path(interpretation_witness).read_bytes()
            gram = general_gram(loads_source_json(raw), category["construction_context"]["subject"])
        if (qualification_seconds is not None and interpretation_seconds is not None
                and qualification_seconds != interpretation_seconds):
            raise ValueError("One interpretation calculation uses one time allowance.")
        seconds = interpretation_seconds if interpretation_seconds is not None else qualification_seconds
        qualified = tqft.qualify_checked(checked, properties=properties, gram=gram,
                                        seconds=seconds, progress=progress)
        if qualified["physical"]["status"] != "interpreted" and not allow_uninterpreted:
            raise InterpretationUnavailable(direct_observables(qualified))
        qualify = True
    elif interpretation_profile is not None:
        from autotqft.realization.tqft_interpretation import InterpretationUnavailable, interpret_category_input
        from autotqft.evidence.exact_json import loads_source_json
        raw = None if interpretation_witness is None else (
            interpretation_witness if isinstance(interpretation_witness, bytes) else Path(interpretation_witness).read_bytes())
        options = ({"witness": loads_source_json(raw, allow_float=True) if raw is not None else None,
                    "seconds": interpretation_seconds, "progress": progress} if native_profile else {})
        interpreted = interpret_category_input(category, profile=interpretation_profile,
                                               properties=properties, **options)
        if interpreted["status"] != "interpreted" and not allow_uninterpreted:
            raise InterpretationUnavailable(interpreted)
        if raw is not None and "supplied_witness" not in interpreted:
            selected.append(("interpretation-witness.json", "reference", raw))
        selected.append(("interpretation.json", "topological_qualification", json_text(interpreted).encode()))
    if tqft_reports:
        from autotqft.realization.tqft_qualification import worker_report
        for path in tqft_reports:
            resource = worker_report(path, category)
            if ((qualify and resource[0] == "qualification.json") or
                    (spin_extension_root is not None and resource[0] == "spin.json") or
                    any(item[0] == resource[0] for item in selected)):
                raise ValueError("Select one original or freshly derived report per TQFT scope.")
            selected.append(resource)
    if spin_extension_root is not None:
        from autotqft.evidence import exact_json
        selection = exact_json.loads_source_json(Path(spin_selection).read_bytes())
        if not isinstance(selection, dict) or set(selection) != {"fermion", "embedding"}:
            raise ValueError("A spin selection contains exactly fermion and embedding.")
        extension_properties = (None if spin_extension_properties is None else
                                PropertyRecord.load(Path(spin_extension_properties).read_bytes()))
    if qualify:
        if qualified is None:
            qualified = tqft.qualify_checked(checked, properties=properties, seconds=qualification_seconds, progress=progress)
        selected.append(('qualification.json', 'topological_qualification', json_text(qualified).encode()))
    if spin_extension_root is not None:
        spin = tqft.qualify_spin_checked(
            checked, tqft.read_qualification_input(spin_extension_root), **selection,
            extension_properties=extension_properties, seconds=spin_seconds, progress=progress)
        selected.append(("spin.json", "topological_qualification", json_text(spin).encode()))
    files["category.json"] = ("category", json_text(category).encode("utf-8"))
    return freeze()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subject = parser.add_mutually_exclusive_group(required=True)
    subject.add_argument("--category-root")
    subject.add_argument("--target", help="JSON physical hypothesis with its source, scope and predictions.")
    parser.add_argument("--category-properties", help="Original optional property supplement for this category and selected structures.")
    add_tqft_arguments(parser)
    parser.add_argument("--brief", required=True)
    parser.add_argument("--interpretation", help="Research note; use --qualify or --tqft-report for computed predictions.")
    parser.add_argument("--interpretation-profile", help="Use unitary-braided@v1 for general bosonic or fermionic N/F/R.")
    parser.add_argument("--interpretation-witness", help="Presentation-bound exact Gram blocks. The supplied matrix profile also requires twists.")
    parser.add_argument("--interpretation-seconds", type=float, help="Explicit native interpretation wall time; not a scientific rejection threshold.")
    parser.add_argument("--allow-uninterpreted", action="store_true", help="Keep an unsupported profile as explicit nonprediction data and allow construction research.")
    parser.add_argument("--literature-access", choices=("enabled", "disabled"))
    parser.add_argument("--preference", choices=RESEARCH_PREFERENCES,
                        help="Soft lattice research preference; does not restrict models, tools or numerical methods.")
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
        manifest = prepare_lattice_task(args.output, category_root=args.category_root, target=args.target,
                                       brief=args.brief, interpretation=args.interpretation,
                                       interpretation_profile=args.interpretation_profile,
                                       interpretation_witness=args.interpretation_witness,
                                       interpretation_seconds=args.interpretation_seconds,
                                       allow_uninterpreted=args.allow_uninterpreted,
                                       resources=resources, literature_access=args.literature_access,
                                       preference=args.preference,
                                       category_properties=args.category_properties,
                                       qualify=args.qualify, qualification_seconds=args.qualification_seconds,
                                       tqft_reports=args.tqft_reports, spin_extension_root=args.spin_extension_root,
                                       spin_selection=args.spin_selection, spin_seconds=args.spin_seconds,
                                       spin_extension_properties=args.spin_extension_properties)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    print(json_text(manifest), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
