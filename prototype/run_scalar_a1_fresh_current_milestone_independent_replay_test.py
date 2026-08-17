"""Command-boundary controls for the fresh/current replay runner."""

import os
import tempfile

import run_scalar_a1_fresh_current_milestone_independent_replay as RUNNER


def _rejects(action, label):
    try:
        action()
    except RUNNER.ScalarA1FreshCurrentMilestoneReplayRunnerRejected:
        return
    raise AssertionError(label + " was accepted")


def main():
    command = RUNNER.build_command(
        julia="/runtime/julia", julia_project="/runtime/project",
        archive_directory="/archive", package_id="package-id",
        output_path="/receipt.json")
    assert command == [
        "/runtime/julia", "--project=/runtime/project",
        "--startup-file=no", "--history-file=no",
        "--compiled-modules=no", "--pkgimages=no", RUNNER._DRIVER,
        "/archive", "package-id", "/receipt.json"]
    _rejects(
        lambda: RUNNER.build_command(
            julia="", julia_project="/runtime/project",
            archive_directory="/archive", package_id="package-id",
            output_path="/receipt.json"),
        "empty Julia executable")
    _rejects(
        lambda: RUNNER.build_command(
            julia="/runtime/julia", julia_project="/runtime/project",
            archive_directory="/archive", package_id="",
            output_path="/receipt.json"),
        "empty package ID")
    with tempfile.TemporaryDirectory() as directory:
        output = os.path.join(directory, "receipt.json")
        assert RUNNER._prepare_output_path(output) == os.path.abspath(output)
        with open(output, "xb") as handle:
            handle.write(b"existing")
        _rejects(
            lambda: RUNNER._prepare_output_path(output),
            "existing replay receipt output")
        missing_parent = os.path.join(directory, "missing", "receipt.json")
        _rejects(
            lambda: RUNNER._prepare_output_path(missing_parent),
            "missing replay receipt parent")
        real_parent = os.path.join(directory, "real-parent")
        linked_parent = os.path.join(directory, "linked-parent")
        os.mkdir(real_parent)
        os.symlink(real_parent, linked_parent)
        _rejects(
            lambda: RUNNER._prepare_output_path(
                os.path.join(linked_parent, "receipt.json")),
            "symbolic-link replay receipt parent")
    print(
        "run_scalar_a1_fresh_current_milestone_independent_replay_test: "
        "isolated Julia command, exact archive/package/output arguments, "
        "and absent real output-path fail closure passed")


if __name__ == "__main__":
    main()
