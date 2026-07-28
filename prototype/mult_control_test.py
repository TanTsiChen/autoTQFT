"""Reproduce the independently constructed braided Rep(A4) control."""

import json
import os

import db_schema
import mult_control


HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURE = os.path.join(HERE, "fixtures", "mult_control_a4.spec.json")


def main():
    generated = mult_control.build()
    validated = db_schema.validate_spec_v2(generated)
    with open(FIXTURE) as handle:
        committed = json.load(handle)
    assert validated == committed

    multiplicities = {
        (a, b, c): n
        for a, b, c, n in committed["N"]}
    assert multiplicities[("3", "3", "3")] == 2
    expected_r_entries = sum(
        n * n
        for (a, b, _), n in multiplicities.items()
        if a != committed["unit"] and b != committed["unit"])
    assert expected_r_entries == 15
    assert len(committed["R"]) == expected_r_entries
    assert {
        key: value
        for key, value in committed["R"].items()
        if key.startswith("3|3|3|")
    } == {
        "3|3|3|1|1": {"rat": [0, 1]},
        "3|3|3|1|2": {"rat": [1, 1]},
        "3|3|3|2|1": {"rat": [1, 1]},
        "3|3|3|2|2": {"rat": [0, 1]},
    }
    assert not committed["unrecognised"]
    print(
        "mult_control_test: exact committed Rep(A4) F/R control "
        "reproduced (123 F, 15 R, N^33_3=2)")


if __name__ == "__main__":
    main()
