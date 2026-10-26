"""Small full consumer and wrong-parent admission controls for the experiment."""
import importlib.util
from pathlib import Path
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as JSON, files as FILES
from autotqft.verification.category_test import matrix_c2

source = Path(__file__).with_name("two_channel_consumer.py")
spec = importlib.util.spec_from_file_location("two_channel_consumer", source)
consumer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(consumer)
with tempfile.TemporaryDirectory(prefix="theory-574-small-") as root:
    root = Path(root)
    full = matrix_c2()
    nf = dict(full, R={})
    nf_path, candidate_path = root / "nf.json", root / "candidates.json"
    FILES.write_bytes_new(nf_path, JSON.canonical_bytes(nf))
    FILES.write_bytes_new(candidate_path, JSON.canonical_bytes(
        dict(candidates=[full["R"]], generator="x")))
    consumer.main(nf_path, candidate_path, root / "complete")
    # A positive proof with different actual F is not permission to reuse NF.
    changed = dict(nf, F={key: {"rat": [-1, 1]} for key in nf["F"]})
    wrong = root / "other-nf.json"
    FILES.write_bytes_new(wrong, JSON.canonical_bytes(changed))
    with patch.object(consumer, "verify_record", side_effect=AssertionError("native called")) as native:
        try:
            consumer.main(wrong, candidate_path, root / "wrong-parent",
                          fusion_parent=root / "complete/NF/CATEGORY.json")
        except AssertionError:
            assert not native.called
        else:
            raise AssertionError("unmatched NF parent accepted")
    print("SMALL_WHOLE_CONSUMER_AND_WRONG_PARENT_PASS", flush=True)
