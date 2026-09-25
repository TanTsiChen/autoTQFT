"""Complete finite abelian source -> N/F -> verification -> scoped source orbit.

The public owner retains the source, generation receipt and closed-object
proof. IDENTITY.json is written last, not an attempt checkpoint.
Reopening validates recorded joins and the finite orbit without rerunning
construction or algebra. It does not authenticate the archive or mint a DB.
"""

import argparse
import hashlib
from itertools import combinations, product
from pathlib import Path

from autotqft.completion import cyclic_near_group as COMPLETION
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.identity.cyclic_near_group import canonical_source_orbit
from autotqft.identity import selected_partition as PARTITION
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import cyclic_near_group as SOURCE_PARENT
from autotqft.verification import receipt as RECEIPT


_ENTRIES = {"source.json", "spec.json", "generation.json", "verification", "IDENTITY.json"}


def _identity(source_raw, spec_raw, generation, execution):
    source = COMPLETION.validate_generation(source_raw, spec_raw, generation)
    receipt = execution.receipt
    subject = REFERENCE.build("closed-presentation-sha256-" + hashlib.sha256(spec_raw).hexdigest(),
        "spec@v3", spec_raw)
    if (receipt["body"]["subject"] != subject or
            execution.artifact_bytes(subject["artifact_id"]) != spec_raw or
            receipt["body"]["proposition_profile"] != "fusion-category-validity@v1" or
            receipt["body"]["outcome"] != "PROVED"):
        raise ValueError("complete cyclic presentation has no matching positive fusion proof")
    return dict(source=REFERENCE.build(source["artifact_id"], source["schema"], source_raw),
        construction=REFERENCE.build(("abelian-generation-sha256-"
            if source["schema"] == COMPLETION.ABELIAN_SOURCE_SCHEMA else "cyclic-generation-sha256-") + hashlib.sha256(
            CI.canonical_bytes(generation)).hexdigest(), generation["schema"],
            CI.canonical_bytes(generation)),
        subject=subject, verification_receipt_id=receipt["receipt_id"],
        source_orbit=canonical_source_orbit(source))


def inspect_retained_result(output_root):
    """Read complete N/F and its original source/proof joins without algebra.

    This is the finite-abelian fusion-only read boundary, not a scalar braided result
    adapter. The identity is the recorded finite source orbit, not a general
    GL classification. No R, unitary metric, pivotal/ribbon or physical
    interpretation is supplied. Original references bind original raw bytes;
    the retained root remains necessary to reopen the full evidence.
    """
    root = Path(output_root)
    if root.is_symlink() or not root.is_dir() or {p.name for p in root.iterdir()} != _ENTRIES:
        raise ValueError("cyclic result is incomplete or has unbound entries")
    source_raw = FILES.read_regular(root / "source.json")
    spec_raw = FILES.read_regular(root / "spec.json")
    generation_raw = FILES.read_regular(root / "generation.json")
    generation = CI.loads_exact_json(generation_raw.decode("utf-8"))
    if CI.canonical_bytes(generation) != generation_raw:
        raise ValueError("recorded cyclic generation is not canonical")
    execution = CLOSED.reopen_closed_execution(root / "verification")
    identity = _identity(source_raw, spec_raw, generation, execution)
    if FILES.read_regular(root / "IDENTITY.json") != CI.canonical_bytes(identity):
        raise ValueError("recorded cyclic identity differs from the complete source/proof join")
    spec = CI.loads_canonical_document(spec_raw)
    normal = identity["source_orbit"]["canonical_tuple"]
    n = normal["order"]
    orders = list(normal.get("group_orders", [n]))
    coordinates = [list(reversed(x)) for x in product(*(range(q) for q in reversed(orders)))]
    data = dict(cyclic_orders=orders, label_coordinates={"g%d" % i: x for i, x in enumerate(coordinates)})
    structures = []
    try:
        # This is a proposed constructor-label map, qualified against all N.
        # An unavailable map does not invalidate the retained category.
        check = SOURCE_PARENT.check_cyclic_fusion_structure(spec_raw, identity["subject"], data, "rho")
    except ValueError:
        pass
    else:
        structures.append(dict(kind="finite_abelian_group", role="invertible_objects",
            data=data, sources=[identity["subject"]], checks=[check]))
    return dict(identity=identity, source_raw=source_raw,
        complete_spec_raw=spec_raw, generation_raw=generation_raw,
        complete_presentation_reference=identity["subject"],
        verification_receipt=execution.receipt, completeness="complete_N_F",
        presentation_summary=dict(schema=spec["schema"], indexing=spec["indexing"],
            completeness="complete_N_F", rank=len(spec["labels"]), labels=spec["labels"],
            unit=spec["unit"], stored_coordinate_counts={key: len(spec[key]) for key in ("N", "F", "R")}),
        presentation_conventions=dict(
            N="Rows [a,b,c,multiplicity]; omitted triples have zero multiplicity.",
            F=("Keys a|b|c|d|e|f|alpha|beta|gamma|delta; "
               "L_(e,alpha,beta) = sum F[(e,alpha,beta),(f,gamma,delta)] Rtree_(f,gamma,delta). "
               "One-based indices have bounds N_ab^e, N_ec^d, N_bc^f, N_af^d, respectively; "
               "source-row/target-column entries in the stored gauge."
               if spec["indexing"] == "multiplicity@v2" else
               "Keys a|b|c|d|e|f expand the left fusion tree (a*b->e,e*c->d) "
               "in the right fusion tree (b*c->f,a*f->d), in the stored gauge."),
            unit_normalization="Strict-unit F coordinates are implicit identity blocks; "
                               "all admissible nonunit coordinates, including zero entries, are stored.",
            R="Not supplied or checked by this fusion-only profile; not a proof of nonexistence of braiding.",
            exact_values="Preserve exact rat or indexed algebraic-root objects, including root order/index. "
                         "No decimal replacement or gauge conversion is performed."),
        construction_context=dict(subject=identity["subject"], structures=structures, relations=[],
            recorded_construction=dict(availability="retained", references={
                "source": identity["source"], "generation": identity["construction"]}),
            scope=("Checked cyclic invertible-object coordinates only when the supplied label map applies. "
                   if len(orders) == 1 else
                   "Checked finite abelian invertible-object coordinates only when the supplied label map applies. ") +
                  "Source coordinates, a grading, a tensor action and microscopic symmetry are distinct. "
                  "No construction relation or physical interpretation is asserted."))


def reopen(output_root):
    """Validate recorded evidence; never execute a solver or constructor."""
    return inspect_retained_result(output_root)["identity"]


def _selected_cyclic_partition(selected_subjects, source_parents, *, reports, environment):
    members = {}
    for member in selected_subjects:
        if type(member) is not dict or set(member) != {"subject", "parent_receipt"}:
            raise ValueError("cyclic partition selection needs exact subject and parent references")
        for ref in member.values():
            REFERENCE.validate(ref)
        key = member["subject"]["artifact_id"]
        if key in members:
            raise ValueError("cyclic partition repeats a selected presentation")
        members[key] = CI.copy_exact(member)
    inputs = {}
    for source_raw, execution in source_parents:
        if not isinstance(execution, CLOSED.ClosedObjectExecution):
            raise ValueError("cyclic partition needs complete resolved parent evidence")
        receipt = execution.receipt
        key = receipt["body"]["subject"]["artifact_id"]
        if key in inputs or members.get(key) != dict(subject=receipt["body"]["subject"],
                parent_receipt=RECEIPT.document_reference(receipt)):
            raise ValueError("cyclic partition changed its selected complete parent")
        source = CI.loads_canonical_document(source_raw)
        if source.get("schema") != SOURCE_PARENT.SOURCE_SCHEMA:
            raise ValueError("selected theorem partition requires its qualified cyclic source domain")
        orbit = canonical_source_orbit(source)
        inputs[key] = source_raw, execution, orbit
    if len(members) < 2 or set(inputs) != set(members):
        raise ValueError("cyclic partition requires the entire selected multi-parent denominator")
    if len({row[2]["canonical_tuple"]["order"] for row in inputs.values()}) != 1:
        raise ValueError("cyclic theorem partition requires one cyclic order")
    recorded = {}
    if reports is not None:
        for report in reports:
            key = report["subject"]["artifact_id"]
            if key in recorded or key not in members:
                raise ValueError("cyclic partition repeats or adds a source-parent premise")
            recorded[key] = report
        if set(recorded) != set(members):
            raise ValueError("cyclic partition lost a source-parent premise")
    premises, groups = {}, {}
    for key, (source_raw, execution, orbit) in sorted(inputs.items()):
        premises[key] = (SOURCE_PARENT.replay_source_parent(source_raw, execution, environment=environment)
            if reports is None else SOURCE_PARENT.validate_recorded_source_parent(
                source_raw, execution, recorded[key]))
        # Corollary 5 applies only after the entire source/Cuntz/F/metric
        # correspondence above, not merely because a source has an orbit key.
        groups.setdefault(CI.canonical_json(orbit["canonical_tuple"]), []).append(key)
    classes = sorted(tuple(group) for group in groups.values())
    edges = [(group[0], key, "EQUIVALENT") for group in classes for key in group[1:]]
    edges.extend((left[0], right[0], "DISTINCT") for left, right in combinations(classes, 2))
    planned = PARTITION.check(members, edges, classes)
    return dict(selected_subjects=[members[key] for key in sorted(members)],
        source_parent_premises=[premises[key] for key in sorted(members)],
        mathematical_ruleset="complex-linear-fusion-equivalence@v1",
        assurance_profile="evans-gannon-corollary5-complete-unitary-parents@v1",
        plan=planned, pair_facts=sorted(edges), selected_scope_only=True)


def selected_cyclic_partition(selected_subjects, source_parents, *, environment=None):
    """Fresh complete source/Cuntz/F/metric checks followed by a finite partition.

    The full selection is fixed separately from inputs, before native work.
    No saved premise may bypass a fresh check. Retain the returned reports and
    their original source/parent evidence; this view introduces no second
    category identity, generic archive, braiding or domain-exhaustion claim.
    scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
    """
    return _selected_cyclic_partition(selected_subjects, source_parents,
        reports=None, environment=environment)


def read_selected_cyclic_partition(selected_subjects, source_parents, reports):
    """Reopen original complete premises and recompute only finite graph/orbit data.

    Recorded evidence is checked, not authenticated or upgraded to fresh
    verification. No constructor, solver or current-code lookup is executed.
    """
    if reports is None:
        raise ValueError("recorded cyclic partition requires its original premise reports")
    return _selected_cyclic_partition(selected_subjects, source_parents,
        reports=reports, environment=None)


def _publish_identity(root, identity):
    FILES.fsync_directory(root)
    FILES.write_bytes_new(root / "IDENTITY.json", CI.canonical_bytes(identity))
    FILES.fsync_directory(root)
    FILES.fsync_directory(root.parent)
    return reopen(root)


def retain_completed(construction_root, verification_root, output_root):
    """Join complete immutable inputs into fresh evidence; never resume algebra.

    The generation record, full spec and positive proof must match exactly.
    Original components are preserved without requiring today's source/runtime.
    """
    construction = Path(construction_root)
    if construction.is_symlink() or not construction.is_dir():
        raise ValueError("cyclic construction is not one directory")
    inputs = {name: FILES.read_regular(construction / name)
              for name in ("source.json", "spec.json", "generation.json")}
    generation = CI.loads_canonical_document(inputs["generation.json"])
    execution = CLOSED.reopen_closed_execution(verification_root)
    identity = _identity(inputs["source.json"], inputs["spec.json"], generation, execution)
    _, resolved = FILES.resolve_output_path(output_root, COMPLETION.PROTOTYPE.parent, "cyclic result")
    root = Path(resolved)
    root.mkdir(parents=False, exist_ok=False)
    for name, raw in inputs.items():
        FILES.write_bytes_new(root / name, raw)
    CLOSED.persist_closed_execution(execution, root / "verification")
    return _publish_identity(root, identity)


def run(source_path, output_root, *, coefficient_arithmetic="relative_field", environment=None):
    """Construct and prove through the qualified complete source/F theorem.

    Construction remains untrusted. The canonical verifier separately checks
    every source premise and the entire emitted presentation; a failed binding
    stays unresolved instead of falling back to a large generic pentagon solve.
    """
    source_raw = FILES.read_regular(Path(source_path))
    # Refuse malformed/noncanonical sources before creating an output directory.
    source = CI.loads_exact_json(source_raw.decode("utf-8"))
    if CI.canonical_bytes(source) != source_raw:
        raise ValueError("cyclic source is not canonical exact JSON")
    canonical_source_orbit(source)  # Domain check only, not source-equation acceptance.
    _, resolved = FILES.resolve_output_path(output_root, COMPLETION.PROTOTYPE.parent, "cyclic result")
    root = Path(resolved)
    root.mkdir(parents=False, exist_ok=False)
    FILES.write_bytes_new(root / "source.json", source_raw)
    generation = COMPLETION.complete(root / "source.json", root / "spec.json",
        coefficient_arithmetic=coefficient_arithmetic, environment=environment)
    FILES.write_bytes_new(root / "generation.json", CI.canonical_bytes(generation))
    spec_raw = FILES.read_regular(root / "spec.json")
    subject = REFERENCE.build("closed-presentation-sha256-" + hashlib.sha256(spec_raw).hexdigest(),
        "spec@v3", spec_raw)
    execution = CLOSED.persist_closed_execution(CLOSED.execute_closed_presentation(
        subject, spec_raw, "fusion_category", environment=environment,
        near_group_source_raw=source_raw), root / "verification")
    identity = _identity(source_raw, spec_raw, generation, execution)
    return _publish_identity(root, identity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("source")
    run_parser.add_argument("output")
    run_parser.add_argument("--arithmetic", choices=("qqbar", "relative_field"), default="relative_field")
    retain_parser = commands.add_parser("retain")
    retain_parser.add_argument("construction")
    retain_parser.add_argument("verification")
    retain_parser.add_argument("output")
    commands.add_parser("reopen").add_argument("output")
    commands.add_parser("inspect").add_argument("output")
    check_parser = commands.add_parser("check-source-parent")
    check_parser.add_argument("source")
    check_parser.add_argument("verification")
    args = parser.parse_args()
    if args.command == "run":
        result = run(args.source, args.output, coefficient_arithmetic=args.arithmetic)
    elif args.command == "retain":
        result = retain_completed(args.construction, args.verification, args.output)
    elif args.command == "check-source-parent":
        result = SOURCE_PARENT.replay_source_parent(FILES.read_regular(Path(args.source)),
            CLOSED.reopen_closed_execution(args.verification))
    elif args.command == "inspect":
        inspected = inspect_retained_result(args.output)
        result = {key: value for key, value in inspected.items()
                  if key not in {"source_raw", "complete_spec_raw", "generation_raw"}}
        result.update(source=CI.loads_canonical_document(inspected["source_raw"]),
            complete_presentation=CI.loads_canonical_document(inspected["complete_spec_raw"]),
            generation=CI.loads_canonical_document(inspected["generation_raw"]),
            scope="Recorded complete fusion N/F and finite source orbit only; no braiding, "
                  "unitary/pivotal/ribbon structure, physical interpretation or general GL classification. "
                  "Keep the original retained root; this view is not a portable evidence archive.")
    else:
        result = reopen(args.output)
    print(CI.canonical_json(result))


if __name__ == "__main__":
    main()
