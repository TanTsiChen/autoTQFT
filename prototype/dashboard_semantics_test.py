"""The status view must report only a validated released L0 canon."""
import importlib.util
import os


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE = os.path.join(ROOT, "scripts", "dashboard.py")


def main():
    spec = importlib.util.spec_from_file_location(
        "autotqft_dashboard", MODULE)
    dashboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dashboard)
    state = dashboard.collect_rings()
    assert state["status"] == "OK"
    assert state["canon_schema"] == "category-l0-canon@v1"
    assert state["total"] == 115
    rows = state["ranks"]
    assert rows
    for row in rows:
        assert "certificate" not in row
        assert isinstance(row["complete_run_record"], bool)
        assert isinstance(row["released_exhaustion_certificate"], bool)
        if row["released_exhaustion_certificate"]:
            assert row["complete_run_record"]
            assert row["assurance"] == "REPLAYED_EXHAUSTION"
    assert [row["rank"] for row in rows] == list(range(1, 8))
    assert all(row["released_exhaustion_certificate"] for row in rows)
    print(
        "dashboard_semantics_test: released L0 assurance is manifest-bound "
        "and fail-closed")


if __name__ == "__main__":
    main()
