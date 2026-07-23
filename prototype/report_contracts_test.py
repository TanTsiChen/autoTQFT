"""report_contracts_test: the audit-report contract accepts its reference and says no.

Positive: a well-formed claims-audit report (and the empty-findings clean audit).
Negative: one mutation per structural rule (wrong schema, unknown audit, non-advisory
scope, empty summary, bad severity, finding missing evidence, missing trail).
"""
import copy
import sys

from report_contracts import validate_audit_report

BASE = {
    "schema": "audit-report@v1",
    "audit": "claims-audit",
    "verdict_scope": "advisory",
    "summary": "counts in ROADMAP match artifacts; one stale phase cell",
    "findings": [
        {"severity": "discrepancy",
         "claim": "STATUS.md says 110 modular rows",
         "observed": "union ledger accounts 110+454/564",
         "evidence": "python3 prototype/coverage_audit.py (union.modular_rows set)"},
    ],
    "provenance": {"trail": "cross-checked ROADMAP/STATUS counts against coverage "
                            "audit output and kb object counts"},
}


def main():
    validate_audit_report(BASE)
    clean = dict(BASE, findings=[])
    validate_audit_report(clean)
    print("positive: reference report + clean (empty findings) VALID")

    def mutate(fn, desc):
        doc = copy.deepcopy(BASE)
        fn(doc)
        try:
            validate_audit_report(doc)
        except ValueError:
            return True
        print("FAIL: mutation not rejected:", desc)
        return False

    muts = [
        (lambda d: d.update(schema="audit-report@v2"), "wrong schema version"),
        (lambda d: d.update(audit="vibes-audit"), "unknown audit name"),
        (lambda d: d.update(verdict_scope="binding"), "non-advisory scope"),
        (lambda d: d.update(summary="  "), "empty summary"),
        (lambda d: d["findings"][0].update(severity="fatal"), "unknown severity"),
        (lambda d: d["findings"][0].pop("evidence"), "finding without evidence"),
        (lambda d: d["provenance"].pop("trail"), "missing provenance trail"),
    ]
    ok = all(mutate(fn, desc) for fn, desc in muts)
    print("negative: %d/%d mutations rejected" % (len(muts), len(muts)))
    print("REPORT CONTRACT TESTS", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
