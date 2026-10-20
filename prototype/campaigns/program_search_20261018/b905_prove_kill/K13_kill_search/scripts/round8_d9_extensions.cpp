// Complete sign-image screen for extensions retaining a hyperplane of K20
// and the existing rank-five lattice image.  Necessary conditions only.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

using Rows = std::array<uint64_t, 20>;
struct Generator { uint64_t mask; Rows delta, polar; };

std::vector<uint64_t> basis(Rows a) {
    std::array<uint64_t, 40> piv{};
    std::vector<uint64_t> out;
    for (auto x : a) {
        while (x) {
            int i = 63-__builtin_clzll(x);
            if (!piv[i]) { piv[i] = x; out.push_back(x); break; }
            x ^= piv[i];
        }
    }
    return out;
}

bool polar_vanishes_on_hyperplane(const Rows& p, uint64_t u) {
    int pivot = __builtin_ctzll(u);
    for (int j = 0; j < 20; ++j) {
        if (j == pivot) continue;
        uint64_t row = p[j] ^ (((u >> j)&1) ? p[pivot] : 0);
        if (row != 0 && row != u) return false;
    }
    return true;
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream input(argv[1]);
    int n; input >> n;
    if (!input || n < 0 || n > 24) return 3;
    std::vector<Generator> gens(n);
    for (auto& g : gens) {
        input >> g.mask;
        for (auto& x : g.delta) input >> x;
        for (auto& x : g.polar) input >> x;
    }
    if (!input) return 4;
    Rows delta{}, polar{};
    uint64_t mask = 0, total = uint64_t(1) << n;
    uint64_t large_delta = 0, polar_reject = 0, universal = 0, accepted = 0;
    for (uint64_t step = 0; step < total; ++step) {
        if (step) {
            int k = __builtin_ctzll(step);
            mask ^= gens[k].mask;
            for (int j = 0; j < 20; ++j) {
                delta[j] ^= gens[k].delta[j];
                polar[j] ^= gens[k].polar[j];
            }
        }
        uint64_t row = 0, u = 0;
        bool bad = false;
        for (int j = 0; j < 20; ++j) if (delta[j]) {
            if (!row) row = delta[j];
            if (row != delta[j]) { bad = true; break; }
            u |= uint64_t(1) << j;
        }
        if (bad) { ++large_delta; continue; }
        std::vector<uint64_t> hyperplanes;
        if (u) {
            if (polar_vanishes_on_hyperplane(polar, u)) hyperplanes.push_back(u);
        } else {
            auto p_basis = basis(polar);
            if (p_basis.empty()) {
                ++universal;
                hyperplanes.push_back(0); // 0 means every hyperplane.
            } else if (p_basis.size() <= 2) {
                for (unsigned i = 1; i < (1u << p_basis.size()); ++i) {
                    uint64_t v = 0;
                    for (unsigned j = 0; j < p_basis.size(); ++j)
                        if ((i >> j)&1u) v ^= p_basis[j];
                    if (polar_vanishes_on_hyperplane(polar, v)) hyperplanes.push_back(v);
                }
            }
        }
        if (hyperplanes.empty()) { ++polar_reject; continue; }
        ++accepted;
        std::cout << "{\"quotient_word\":" << (step^(step>>1))
                  << ",\"sign_mask\":" << mask << ",\"hyperplanes\":[";
        for (unsigned j = 0; j < hyperplanes.size(); ++j) {
            if (j) std::cout << ',';
            std::cout << hyperplanes[j];
        }
        std::cout << "]}\n";
    }
    std::cerr << "{\"quotient_cases\":" << total
              << ",\"fixed_kernel_rank_rejections\":" << large_delta
              << ",\"mixed_polar_rejections\":" << polar_reject
              << ",\"accepted\":" << accepted
              << ",\"universal_hyperplane_cases\":" << universal << "}\n";
}
