"""Complete five-field exact finite abelian G+|G| source JSON through one Cuntz kernel.

The native constructor checks every source equation and emits every N/F
coordinate. This boundary supplies no category verdict or source-orbit identity.
"""

import argparse
import os
from pathlib import Path
import subprocess

from autotqft.backends.julia_process import JuliaProcessRuntime
from autotqft.evidence import exact_json as CI, files as FILES
from autotqft.verification.environment import scrub_source_blind


PROTOTYPE = Path(__file__).resolve().parents[2]


def complete(source_path, output_path, *, coefficient_arithmetic="relative_field",
             coefficient_home_raw=None, environment=None):
    """Construct with optional untrusted exact coordinates, never saved solver state.

    The native owner checks the proposed field, every source image and every
    source equation. The coordinate format is shared with exact verification;
    it changes neither the source contract nor the complete N/F obligation.
    Source JSON supplies group_orders, pairing, a, b and c; whitespace and
    annotations are inert. Historical artifact conversion belongs to readers,
    not this constructor. No canonical text or artifact ID is required.
    Return the written, unverified spec bytes. The ordinary verifier binds the
    selected source and complete presentation; no generation receipt is needed.
    """
    if coefficient_arithmetic not in {"qqbar", "relative_field"}:
        raise ValueError("unsupported exact coefficient arithmetic")
    source_path, output_path = Path(source_path).absolute(), Path(output_path).absolute()
    arguments = [source_path, output_path, coefficient_arithmetic]
    input_options = {"stdin": subprocess.DEVNULL}
    if coefficient_home_raw is not None:
        if coefficient_arithmetic != "relative_field" or not isinstance(coefficient_home_raw, bytes):
            raise ValueError("coefficient coordinates require exact bytes and relative-field arithmetic")
        if type(CI.loads_source_json(coefficient_home_raw)) is not dict:
            raise ValueError("coefficient coordinates require an exact JSON object")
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
        raise RuntimeError("cyclic constructor did not return; no category verdict follows "
                           f"(returncode={completed.returncode})")
    return FILES.read_regular(output_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("--arithmetic", choices=("qqbar", "relative_field"), default="relative_field")
    parser.add_argument("--coefficient-coordinates", type=Path)
    args = parser.parse_args()
    complete(args.source, args.output, coefficient_arithmetic=args.arithmetic,
             coefficient_home_raw=(None if args.coefficient_coordinates is None else
                                   FILES.read_regular(args.coefficient_coordinates)))


if __name__ == "__main__":
    main()
