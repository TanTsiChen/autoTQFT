"""One-process milestone suite for the ADR 0038 successor runtime slice.

The individual tests remain directly runnable.  This suite shares only their
already completed static registry validation; every scientific support and
admission instance and E3 fixture is still built and validated by its owning
test.
"""

import importlib


def main():
    for module_name in (
            "identity_domain_registry_artifact_v9_test",
            "identity_domain_registry_artifact_v10_test",
            "atlas_record_engine_test",
            "atlas_runtime_contract_v1_test",
            "atlas_support_record_v1_test",
            "atlas_successor_admission_v1_test"):
        module = importlib.import_module(module_name)
        module.main()
    print(
        "atlas_successor_runtime_candidate_test: v9/v10 identity, common "
        "record engine, RuntimeContract, support, assurance, and admission "
        "milestone controls passed")


if __name__ == "__main__":
    main()
