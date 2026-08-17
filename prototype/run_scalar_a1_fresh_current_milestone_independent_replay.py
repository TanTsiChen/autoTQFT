"""Run and bind the independent fresh/current package replay."""

import argparse
import os
import subprocess


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl",
    "scalar_a1_fresh_current_milestone_independent_replay.jl")


class ScalarA1FreshCurrentMilestoneReplayRunnerRejected(ValueError):
    """The isolated fresh/current package replay did not complete exactly."""


def _prepare_output_path(output_path):
    if not isinstance(output_path, str) or not output_path.strip():
        raise ScalarA1FreshCurrentMilestoneReplayRunnerRejected(
            "fresh/current receipt output path is empty")
    output_path = os.path.abspath(output_path)
    parent = os.path.dirname(output_path)
    if (
            not os.path.isdir(parent) or os.path.islink(parent) or
            os.path.lexists(output_path)):
        raise ScalarA1FreshCurrentMilestoneReplayRunnerRejected(
            "fresh/current receipt output must be absent under one real "
            "existing directory")
    return output_path


def build_command(
        *, julia, julia_project, archive_directory, package_id,
        output_path):
    values = {
        "Julia executable": julia,
        "Julia project": julia_project,
        "archive directory": archive_directory,
        "package ID": package_id,
        "receipt output": output_path,
    }
    if any(not isinstance(value, str) or not value.strip()
           for value in values.values()):
        raise ScalarA1FreshCurrentMilestoneReplayRunnerRejected(
            "fresh/current replay command has an empty exact input")
    return [
        julia,
        "--project=" + julia_project,
        "--startup-file=no",
        "--history-file=no",
        "--compiled-modules=no",
        "--pkgimages=no",
        _DRIVER,
        archive_directory,
        package_id,
        output_path,
    ]


def run(
        *, archive_directory, package_id, output_path,
        julia=None, julia_project=None):
    import scalar_a1_fresh_current_milestone_independent_replay \
        as REPLAY
    import scalar_a1_fresh_current_milestone_package as PACKAGE

    output_path = _prepare_output_path(output_path)
    if julia is None:
        julia = os.environ.get("JULIA_BIN", "").strip()
    if julia_project is None:
        julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    package, _raw = PACKAGE.load_package_document(
        archive_directory, package_id)
    command = build_command(
        julia=julia, julia_project=julia_project,
        archive_directory=archive_directory, package_id=package_id,
        output_path=output_path)
    completed = subprocess.run(
        command, cwd=_REPO, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode != 0:
        raise ScalarA1FreshCurrentMilestoneReplayRunnerRejected(
            "independent fresh/current replay failed without a scientific "
            "verdict: " + completed.stderr)
    try:
        with open(output_path, "rb") as handle:
            receipt_raw = handle.read()
    except OSError as exc:
        raise ScalarA1FreshCurrentMilestoneReplayRunnerRejected(
            "independent fresh/current replay emitted no exact receipt") \
            from exc
    receipt = REPLAY.loads_receipt(
        receipt_raw, package_document=package)
    print(
        "run_scalar_a1_fresh_current_milestone_independent_replay: " +
        receipt["receipt_id"] + " package=" + package_id,
        flush=True)
    return {
        "package": package,
        "receipt": receipt,
        "stdout": completed.stdout,
        "package_independent_replay_complete": True,
        "fresh_end_to_end_milestone_complete": False,
        "scientific_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def main():
    parser = argparse.ArgumentParser(
        description=(
            "independently replay one archived fresh/current scalar/A1 "
            "milestone package"))
    parser.add_argument("--archive-directory", required=True)
    parser.add_argument("--package-id", required=True)
    parser.add_argument("--output", required=True)
    arguments = parser.parse_args()
    run(
        archive_directory=arguments.archive_directory,
        package_id=arguments.package_id, output_path=arguments.output)


if __name__ == "__main__":
    main()
