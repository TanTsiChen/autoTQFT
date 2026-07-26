"""The status view must not promote L0 run records to exhaustion certificates."""
import importlib.util
import os


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE = os.path.join(ROOT, "scripts", "dashboard.py")


def main():
    spec = importlib.util.spec_from_file_location(
        "autotqft_dashboard", MODULE)
    dashboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dashboard)
    rows = dashboard.collect_rings()["ranks"]
    assert rows
    for row in rows:
        assert "certificate" not in row
        assert isinstance(row["complete_run_record"], bool)
        assert isinstance(row["released_exhaustion_certificate"], bool)
        if row["released_exhaustion_certificate"]:
            assert row["complete_run_record"]
            assert row["assurance"] == "REPLAYED_EXHAUSTION_CERTIFICATE"
    # The committed ranks 1--7 are historical deterministic run records only.
    assert not any(
        row["released_exhaustion_certificate"]
        for row in rows if 1 <= row["rank"] <= 7)
    print("dashboard_semantics_test: L0 assurance labels stay fail-closed")


if __name__ == "__main__":
    main()
