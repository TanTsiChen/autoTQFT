"""Run and bind the independent Julia replay to one current observation."""

import argparse
import os
import subprocess

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl", "scalar_a1_release_current_terminal_independent_replay.jl")


class ScalarA1ReleaseCurrentTerminalReplayRunnerRejected(ValueError):
    """The isolated current terminal replay did not complete exactly."""


def build_command(
        *, julia, julia_project, archive_directory, manifest_id,
        output_path):
    values = {
        "Julia executable": julia,
        "Julia project": julia_project,
        "archive directory": archive_directory,
        "manifest ID": manifest_id,
        "receipt output": output_path,
    }
    if any(not isinstance(value, str) or not value.strip()
           for value in values.values()):
        raise ScalarA1ReleaseCurrentTerminalReplayRunnerRejected(
            "current terminal replay command has an empty exact input")
    return [
        julia,
        "--project=" + julia_project,
        "--startup-file=no",
        "--history-file=no",
        "--compiled-modules=no",
        "--pkgimages=no",
        _DRIVER,
        archive_directory,
        manifest_id,
        output_path,
    ]


def run(
        *, archive_directory, observation_path, output_path,
        julia=None, julia_project=None):
    import scalar_a1_release_current_downstream_occurrence_observation \
        as observation_module
    import scalar_a1_release_current_terminal_independent_replay \
        as replay_module

    if julia is None:
        julia = os.environ.get("JULIA_BIN", "").strip()
    if julia_project is None:
        julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    observation, _raw = observation_module.load_observation(observation_path)
    facts = observation_module.validate_observation(observation)
    command = build_command(
        julia=julia, julia_project=julia_project,
        archive_directory=archive_directory,
        manifest_id=facts["manifest_id"], output_path=output_path)
    completed = subprocess.run(
        command, cwd=_REPO, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode != 0:
        raise ScalarA1ReleaseCurrentTerminalReplayRunnerRejected(
            "independent current terminal replay failed without a scientific "
            "verdict: " + completed.stderr)
    try:
        with open(output_path, "rb") as handle:
            receipt_raw = handle.read()
    except OSError as exc:
        raise ScalarA1ReleaseCurrentTerminalReplayRunnerRejected(
            "independent current terminal replay emitted no exact receipt") \
            from exc
    receipt = replay_module.loads_receipt(
        receipt_raw, observation_facts=facts)
    print(
        "run_scalar_a1_release_current_terminal_independent_replay: " +
        receipt["receipt_id"] + " manifest=" + facts["manifest_id"],
        flush=True)
    return {
        "observation_facts": facts,
        "receipt": receipt,
        "stdout": completed.stdout,
        "independent_current_terminal_replay_complete": True,
        "fresh_end_to_end_milestone_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def main():
    parser = argparse.ArgumentParser(
        description=(
            "independently replay one archived current scalar/A1 terminal "
            "closure and bind its receipt to the observation"))
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--observation", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    run(
        archive_directory=arguments.archive_directory,
        observation_path=arguments.observation,
        output_path=arguments.output)


if __name__ == "__main__":
    main()
