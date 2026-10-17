"""Update only the five assigned verdicts after successful round-3 audits."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    verification = json.loads((ROOT / "results/round3_verification.json").read_text())
    assert verification["all_checks_passed"] and verification["inputs_unchanged"]
    files = {"A1^24": "A1_24_uniform_exclusion.json", "A3^8": "A3_8_round3_pencils.json",
             "D4^6": "D4_6_component_exclusion.json", "D6^4": "D6_4_round3_pencils.json",
             "D8^3": "D8_3_uniform_exclusion.json"}
    path = ROOT / "results/verdicts.json"
    data = json.loads(path.read_text())
    for row in data["lattices"]:
        name = row["lattice"]
        if name not in files:
            continue
        certificate = json.loads((ROOT / "results" / files[name]).read_text())
        assert certificate["verdict"] == "EXCLUDED"
        row.update({"verdict": "EXCLUDED", "rank16_excluded": True,
                    "anomaly_free_rank_upper_bound": 15, "provenance": "K5 round 3 proof",
                    "certificate": "results/"+files[name]})
        if name in ("A1^24", "D4^6"):
            row["exact_anomaly_free_rank"] = 15
        data["restricted_results"][name] = {"full_case_excluded": True, "full_group_rank_upper_bound": 15,
                                            "certificate": "results/"+files[name]}
    data.update({"round3_full_exclusions": list(files), "KILL": False,
                 "B905_fully_resolved_at_c24": False,
                 "open_Niemeier_cases": sum(r["verdict"] == "OPEN" for r in data["lattices"]),
                 "new_full_exclusions": sum(r["verdict"] == "EXCLUDED" for r in data["lattices"])-data["inherited_full_exclusions"]})
    path.write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"round3_full_exclusions": list(files), "open_Niemeier_cases": data["open_Niemeier_cases"]}))


if __name__ == "__main__":
    main()
