"""Read one original archive member; retain a bounded cost-probe input only."""
import argparse
import hashlib
import json
from pathlib import Path
import tarfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("archive", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
selected = "data/rank11-qualified-cup-columns-v1.json"
with tarfile.open(args.archive, "r|*") as archive:
    for entry in archive:
        if entry.name.removeprefix("./") != selected:
            continue
        with archive.extractfile(entry) as stream:
            raw = stream.read()
        break
    else:
        raise ValueError("selected retained input is absent")
if hashlib.sha256(raw).hexdigest() != "0890a0643cca24064d59ed018c5bdcc92652165ad467c9d1dc913a3cec870771":
    raise ValueError("original selected input differs from the retained manifest")
data = json.loads(raw)
values, seen = [], set()
for key, value in sorted(data["F"].items()):
    token = json.dumps(value)
    if token not in seen:
        seen.add(token)
        values.append((key, value))
# Eight evenly spaced distinct values are a cost sample, never a coherence test.
chosen = [values[i * (len(values)-1) // 7] for i in range(8)]
result = {"field": data["field"], "source": selected,
          "source_bytes": len(raw), "distinct_selected_F_values": len(values),
          "values": chosen, "complete_category_claim": False}
args.output.write_text(json.dumps(result), encoding="utf-8")
print(json.dumps({"original_bytes": len(raw), "selected_values": len(chosen),
                  "distinct_available": len(values), "probe_bytes": args.output.stat().st_size}))
