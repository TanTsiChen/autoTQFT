"""Complete supplied cyclic source -> N/F -> verification -> scoped identity.

The public owner retains the source, generation receipt and closed-object
proof. IDENTITY.json is written last, not an attempt checkpoint.
Reopening validates recorded joins and the finite orbit without rerunning
construction or algebra. It does not authenticate the archive or mint a DB.
"""

import argparse
import hashlib
from pathlib import Path

from autotqft.completion import cyclic_near_group as COMPLETION
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.identity.cyclic_near_group import canonical_source_orbit
from autotqft.verification import closed_object as CLOSED
from autotqft.verification import cyclic_near_group as SOURCE_PARENT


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
        construction=REFERENCE.build("cyclic-generation-sha256-" + hashlib.sha256(
            CI.canonical_bytes(generation)).hexdigest(), COMPLETION.GENERATION_SCHEMA,
            CI.canonical_bytes(generation)),
        subject=subject, verification_receipt_id=receipt["receipt_id"],
        source_orbit=canonical_source_orbit(source))


def reopen(output_root):
    """Validate complete recorded evidence; never execute a solver or constructor."""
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
    return identity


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
    """Accept only a complete positive endpoint; retain failures as incomplete roots."""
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
        subject, spec_raw, "fusion_category", environment=environment), root / "verification")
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
    else:
        result = reopen(args.output)
    print(CI.canonical_json(result))


if __name__ == "__main__":
    main()
