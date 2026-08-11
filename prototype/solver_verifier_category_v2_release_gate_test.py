"""One fresh-process focused gate for the complete ADR-0042 candidate chain.

Each constituent adversarial test remains independently executable.  Running
them in dependency order here permits immutable in-process compiler caches to
be reused; no validator result, closure resolution, or fresh replay is
skipped.  The final scalar/A1 scientific vertical remains a separate process.
"""

import atlas_runtime_contract_v11_test as runtime_v11
import atlas_runtime_contract_v12_test as runtime_v12
import atlas_validator_component_effective_sealed_source_test as effective_sealed
import atlas_validator_component_effective_v24_test as effective_v24
import atlas_validator_component_effective_v25_test as effective_v25
import identity_domain_registry_artifact_v17_test as identities_v17
import identity_domain_registry_artifact_v18_test as identities_v18
import solver_verifier_category_v2_release_candidate_test as release
import solver_verifier_category_v2_release_profile_registry_test as release_profiles
import solver_verifier_category_v2_release_qualification_adapter_test as qualification_adapter
import solver_verifier_category_v2_release_qualification_candidate_test as qualification
import solver_verifier_category_v2_release_qualification_profile_registry_test as qualification_profiles
import solver_verifier_category_v2_release_scalar_a1_adapter_test as release_adapter
import solver_verifier_cr1_native_n_context_envelope_test as native_n_envelope


def main():
    gates = (
        identities_v17,
        release,
        release_profiles,
        native_n_envelope,
        effective_sealed,
        effective_v24,
        runtime_v11,
        release_adapter,
        identities_v18,
        qualification,
        qualification_profiles,
        effective_v25,
        runtime_v12,
        qualification_adapter,
    )
    for gate in gates:
        gate.main()
    print(
        "solver_verifier_category_v2_release_gate_test: complete focused "
        "ADR-0042 v17/v18, admitted-N envelope, sealed predecessor, "
        "80/83-profile, component, Runtime, adapter, qualification, "
        "collision, fresh-replay, and no-authority chain passed in one "
        "fresh process")


if __name__ == "__main__":
    main()
