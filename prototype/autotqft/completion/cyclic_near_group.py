"""Complete a supplied exact finite abelian n'=n source through one Cuntz kernel.

The native constructor checks every source equation and emits every N/F
coordinate. This boundary supplies no category verdict or source-orbit identity.
"""

import hashlib
import os
from pathlib import Path
import subprocess

from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.evidence import exact_json as CI
from autotqft.verification.environment import scrub_source_blind


PROTOTYPE = Path(__file__).resolve().parents[2]
SOURCE_SCHEMA = "cyclic-near-group-exact-invariants@v1-candidate"
GENERATION_SCHEMA = "cyclic-near-group-cuntz-generation@v2-candidate"
ABELIAN_SOURCE_SCHEMA = "abelian-near-group-exact-invariants@v1-candidate"
ABELIAN_GENERATION_SCHEMA = "abelian-near-group-cuntz-generation@v1-candidate"


def validate_generation(source_raw, spec_raw, generation):
    """Check recorded complete source/construction bindings, not fresh algebra."""
    source = CI.loads_exact_json(source_raw.decode("utf-8"))
    spec = CI.loads_exact_json(spec_raw.decode("utf-8"))
    if (CI.canonical_bytes(source) != source_raw or
            source["schema"] not in {SOURCE_SCHEMA, ABELIAN_SOURCE_SCHEMA} or
            generation["schema"] != (ABELIAN_GENERATION_SCHEMA
                if source["schema"] == ABELIAN_SOURCE_SCHEMA else GENERATION_SCHEMA) or
            generation["source_kind"] != "exact_invariant_artifact" or
            generation["coefficient_arithmetic"] not in {"qqbar", "relative_field"} or
            generation["categorical_profile"] != "fusion_category" or
            generation["exact_invariant_artifact_id"] != source["artifact_id"] or
            generation["exact_invariant_byte_count"] != len(source_raw) or
            generation["exact_invariant_sha256"] != hashlib.sha256(source_raw).hexdigest() or
            generation["spec_byte_count"] != len(spec_raw) or
            generation["spec_sha256"] != hashlib.sha256(spec_raw).hexdigest() or
            generation["fusion_nonzero_row_count"] != len(spec["N"]) or
            generation["F_coordinate_count"] != len(spec["F"]) or
            generation["R_coordinate_count"] != 0 or spec["R"] or
            any(generation[field] is not True for field in (
                "persisted_exact_invariant_replayed", "complete_Cuntz_invariant_replay",
                "complete_Cuntz_endomorphism_replay", "complete_fusion_path_construction",
                "complete_F_coordinate_emission")) or
            any(generation[field] is not False for field in (
                "general_matrix_pentagon_verifier_executed", "unknown_coordinates_selected",
                "general_solver_invoked", "braiding_constructed", "scientific_authority",
                "execution_authority", "category_identity_authority", "novelty_authority",
                "release_authority", "standalone_authority"))):
        raise ValueError("cyclic source/construction binding changed")
    return source


def complete(source_path, output_path, *, coefficient_arithmetic="relative_field",
             coefficient_home_raw=None, environment=None):
    """Construct with optional untrusted exact coordinates, never saved solver state.

    The native owner checks the proposed field, every source image and every
    source equation. The coordinate format is shared with exact verification;
    it changes neither the source contract nor the complete N/F obligation.
    """
    if coefficient_arithmetic not in {"qqbar", "relative_field"}:
        raise ValueError("unsupported exact coefficient arithmetic")
    arguments = [source_path, output_path, coefficient_arithmetic]
    input_options = {"stdin": subprocess.DEVNULL}
    if coefficient_home_raw is not None:
        if coefficient_arithmetic != "relative_field" or not isinstance(coefficient_home_raw, bytes):
            raise ValueError("coefficient coordinates require exact bytes and relative-field arithmetic")
        CI.loads_canonical_document(coefficient_home_raw)
        arguments.append("--coefficient-coordinates-stdin")
        input_options = {"input": coefficient_home_raw}
    environment = scrub_source_blind(os.environ if environment is None else environment)
    runtime = JuliaProcessRuntime.from_environment(environment)
    completed = subprocess.run(runtime.command(
        PROTOTYPE / "jl" / "cyclic_near_group_cuntz_category_generate.jl",
        *arguments),
        cwd=PROTOTYPE.parent, env=environment, **input_options,
        stdout=subprocess.PIPE, stderr=None, check=False)
    if completed.returncode != 0:
        raise RuntimeError("cyclic constructor did not return; no category verdict follows")
    generation = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    validate_generation(Path(source_path).read_bytes(), Path(output_path).read_bytes(), generation)
    return generation
