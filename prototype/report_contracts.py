"""report_contracts: the audit-report@v1 contract -- structural validator (authoritative).

Audit agents (claims-audit, docs-consistency) emit REPORTS, never verdicts: the contract
hard-codes `verdict_scope: "advisory"` (docs/PROJECT_CONSTITUTION.md -- LLMs propose,
critique and explain; they never issue scientific verdicts).  Validation here is
STRUCTURAL: a report is well-formed evidence, not established truth; every finding must
carry its claim, what was observed, and replayable evidence.

CLI: python3 report_contracts.py validate <file...>
"""
import json
import sys

SEVERITIES = ("info", "warn", "discrepancy")
AUDITS = ("claims-audit", "docs-consistency")


def _req(cond, msg):
    if not cond:
        raise ValueError("audit-report@v1: " + msg)


def validate_audit_report(doc):
    _req(isinstance(doc, dict), "document must be a JSON object")
    _req(doc.get("schema") == "audit-report@v1",
         "schema must be 'audit-report@v1', got %r" % doc.get("schema"))
    _req(doc.get("audit") in AUDITS,
         "audit must be one of %s, got %r" % (AUDITS, doc.get("audit")))
    _req(doc.get("verdict_scope") == "advisory",
         "verdict_scope must be the literal 'advisory' (audits never adjudicate)")
    _req(isinstance(doc.get("summary"), str) and doc["summary"].strip(),
         "summary must be a non-empty string")
    f = doc.get("findings")
    _req(isinstance(f, list), "findings must be a list (empty = clean audit)")
    for i, x in enumerate(f):
        _req(isinstance(x, dict), "finding %d must be an object" % i)
        _req(x.get("severity") in SEVERITIES,
             "finding %d severity must be one of %s" % (i, SEVERITIES))
        for k in ("claim", "observed", "evidence"):
            _req(isinstance(x.get(k), str) and x[k].strip(),
                 "finding %d needs non-empty %r" % (i, k))
    prov = doc.get("provenance")
    _req(isinstance(prov, dict) and isinstance(prov.get("trail"), str)
         and prov["trail"].strip(), "provenance.trail must be a non-empty string "
         "(what was checked, how)")
    return doc


def main(argv):
    if len(argv) < 3 or argv[1] != "validate":
        print(__doc__)
        return 2
    bad = 0
    for path in argv[2:]:
        try:
            validate_audit_report(json.load(open(path)))
            print("VALID    %s" % path)
        except (ValueError, OSError) as e:
            print("INVALID  %s -- %s" % (path, e))
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
