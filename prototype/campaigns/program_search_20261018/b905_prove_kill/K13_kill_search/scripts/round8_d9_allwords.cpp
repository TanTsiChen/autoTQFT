// Independent direct ambient-square check, enumerating all 2^25 elements.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream input(argv[1]);
    std::array<std::array<int64_t, 40>, 20> vectors{};
    std::array<uint64_t, 32> masks{};
    for (auto& v : vectors) for (auto& x : v) input >> x;
    for (auto& mask : masks) input >> mask;
    if (!input) return 3;
    std::array<int64_t, 40> word{};
    std::array<uint64_t, 32> residues{};
    uint64_t previous = 0, checked = 0;
    for (uint64_t i = 0; i < (1u << 20); ++i) {
        uint64_t gray = i ^ (i >> 1);
        if (i) {
            int k = __builtin_ctzll(gray ^ previous);
            int sign = (gray >> k)&1u ? 1 : -1;
            for (int j = 0; j < 40; ++j) word[j] += sign*vectors[k][j];
        }
        previous = gray;
        for (auto mask : masks) {
            int64_t sum = 4*__builtin_popcountll(mask);
            for (int j = 0; j < 40; ++j)
                if (!((mask >> j)&1u)) sum += word[j]*word[j];
            ++residues[sum % 32];
            ++checked;
        }
    }
    std::cout << "{\"elements_enumerated\":" << checked
              << ",\"nonidentity_involutions\":" << checked-1
              << ",\"type_numerator_mod_32_histogram\":[";
    for (unsigned i = 0; i < residues.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << residues[i];
    }
    std::cout << "]}\n";
    return residues[0] == checked ? 0 : 1;
}
