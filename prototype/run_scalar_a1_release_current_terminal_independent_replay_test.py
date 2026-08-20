"""Command-boundary controls for the current independent replay runner."""

import os

import run_scalar_a1_release_current_terminal_independent_replay as RUNNER


def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid current replay command accepted: " + label)


def main():
    command = RUNNER.build_command(
        julia="julia-exact",
        julia_project="project-exact",
        archive_directory="archive-exact",
        manifest_id="closed-artifact-closure-manifest-sha256-" + "0" * 64,
        output_path="receipt-exact")
    assert command == [
        "julia-exact",
        "--project=project-exact",
        "--startup-file=no",
        "--history-file=no",
        "--compiled-modules=no",
        "--pkgimages=no",
        RUNNER._DRIVER,
        "archive-exact",
        "closed-artifact-closure-manifest-sha256-" + "0" * 64,
        "receipt-exact",
    ]
    assert os.path.isfile(RUNNER._DRIVER)
    for field in (
            "julia", "julia_project", "archive_directory", "manifest_id",
            "output_path"):
        values = {
            "julia": "julia-exact",
            "julia_project": "project-exact",
            "archive_directory": "archive-exact",
            "manifest_id":
                "closed-artifact-closure-manifest-sha256-" + "0" * 64,
            "output_path": "receipt-exact",
        }
        values[field] = ""
        _rejects(
            lambda selected=values: RUNNER.build_command(**selected),
            "empty " + field)
    print(
        "run_scalar_a1_release_current_terminal_independent_replay_test: "
        "fresh Julia process flags, explicit archive/manifest/output binding, "
        "and empty-input denials passed")


if __name__ == "__main__":
    main()
