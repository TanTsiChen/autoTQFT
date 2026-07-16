#!/usr/bin/env python3
"""End-to-end based-ring slice runner (prototype).

fixture -> content-addressed artifact -> exact verifier -> claim + run record
-> replay (re-verify the stored artifact) -> dossier.

Usage:
  python3 prototype/run_slice.py prototype/fixtures/toric_code.json [more.json ...]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_based_ring as V          # noqa: E402
from store import Store, digest        # noqa: E402

STORE_ROOT = Path(__file__).resolve().parent / ".store"
COMPLETED = {V.PROVED, V.DISPROVED}


def run_fixture(store, fixture_path):
    spec = json.loads(Path(fixture_path).read_text(encoding="utf-8"))

    subject = store.put_artifact(spec)          # immutable content-addressed input
    result = V.check(spec)                       # the exact verifier
    evidence = store.put_artifact(result)        # evidence artifact (verdict + detail)

    run = {
        "schema": "ExecutionRunRecord@proto",
        "run_kind": "exact_verification",
        "method_ref": V.CHECKER,
        "input_ref": subject,
        "output_ref": evidence,
        "final_run_status": "COMPLETED" if result["outcome"] in COMPLETED else result["outcome"],
    }
    run_id = store.append_record(run)

    claim = {
        "schema": "ScientificClaim@proto",
        "claim_class": "PREDICATE_EVALUATION",
        "proposition": V.PROFILE + " membership",
        "subject_ref": subject,
        "scope": "CONCRETE_PRESENTATION",
        "quantifier": "GROUND",
        "outcome_scheme": "EXACT_SCIENTIFIC_OUTCOME@v1",
        "outcome": result["outcome"],
        "epistemic_class": "RELEASED_EXACT_ENGINE",
        "assurance": "EXACT_CERTIFIED (exact, replayable; not Lean)",
        "method_ref": V.CHECKER,
        "run_ref": run_id,
        "evidence_ref": evidence,
    }
    claim_id = store.append_record(claim)

    # replay: re-run the verifier on the STORED artifact, confirm identical evidence
    replay = V.check(store.get_artifact(subject))
    replay_ok = digest(replay) == evidence

    return {
        "fixture": Path(fixture_path).name,
        "outcome": result["outcome"],
        "predicate": result["predicate"],
        "detail": result["detail"],
        "subject": subject,
        "claim_id": claim_id,
        "replay_ok": replay_ok,
    }


def dossier(store):
    lines = ["# Based-ring slice dossier (generated from the record log)", ""]
    for r in store.records():
        if r.get("schema") == "ScientificClaim@proto":
            lines.append(
                "- **%s**  `%s`  (%s)  subject `%s`  claim `%s`"
                % (r["outcome"], r["proposition"], r["assurance"],
                   r["subject_ref"][:19] + "...", r["record_id"][:19] + "...")
            )
    return "\n".join(lines) + "\n"


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    store = Store(STORE_ROOT)
    all_ok = True
    for fx in argv:
        r = run_fixture(store, fx)
        ok = r["replay_ok"]
        all_ok = all_ok and ok
        where = (" @ predicate=" + r["predicate"]) if r["predicate"] else ""
        print("%-26s -> %-16s%s  replay=%s" % (r["fixture"], r["outcome"], where, "OK" if ok else "FAIL"))
        print("    detail : %s" % r["detail"])
        print("    subject: %s" % r["subject"])
        print("    claim  : %s" % r["claim_id"])
    print()
    print(dossier(store))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
