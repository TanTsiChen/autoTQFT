// Independent enumeration of every elementary subgroup of UT(5,2).
// A subgroup is extended only by the least element of a new coset, greater
// than its last greedy generator.  This gives a unique predecessor.
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <vector>

constexpr int N = 1024;
std::array<std::array<uint16_t, N>, N> product;
std::array<std::bitset<N>, N> commuting;
std::array<uint64_t, 11> counts{};
std::array<std::array<unsigned, 5>, N> matrices;

void visit(const std::vector<int>& elements, std::bitset<N> candidates,
           int last, unsigned rank) {
    ++counts[rank];
    for (int x = last + 1; x < N; ++x) {
        if (!candidates[x]) continue;
        bool least = true;
        std::vector<int> coset;
        coset.reserve(elements.size());
        for (int a : elements) {
            int b = product[x][a];
            if (b < x) { least = false; break; }
            coset.push_back(b);
        }
        if (!least) continue;
        std::vector<int> child = elements;
        child.insert(child.end(), coset.begin(), coset.end());
        auto next = candidates & commuting[x];
        for (int a : child) next.reset(a);
        visit(child, next, x, rank + 1);
    }
}

int main() {
    for (unsigned code = 0; code < N; ++code) {
        unsigned k = 0;
        for (unsigned i = 0; i < 5; ++i) {
            matrices[code][i] = 1u << i;
            for (unsigned j = i+1; j < 5; ++j, ++k)
                matrices[code][i] |= ((code >> k) & 1u) << j;
        }
    }
    for (int a = 0; a < N; ++a) for (int b = 0; b < N; ++b) {
        unsigned code = 0, k = 0;
        for (unsigned i = 0; i < 5; ++i) {
            unsigned row = 0;
            for (unsigned j = i; j < 5; ++j)
                if ((matrices[a][i] >> j) & 1u) row ^= matrices[b][j];
            for (unsigned j = i+1; j < 5; ++j, ++k)
                code |= ((row >> j) & 1u) << k;
        }
        product[a][b] = code;
    }
    std::bitset<N> involutions;
    for (int a = 1; a < N; ++a) if (product[a][a] == 0) involutions.set(a);
    for (int a = 0; a < N; ++a) for (int b = 0; b < N; ++b)
        if (product[a][b] == product[b][a]) commuting[a].set(b);
    visit({0}, involutions, 0, 0);
    std::cout << "{\"group_order\":1024,\"involutions\":" << involutions.count()
              << ",\"elementary_subgroups_by_rank\":[";
    for (unsigned i = 0; i < counts.size(); ++i) {
        if (i) std::cout << ',';
        std::cout << counts[i];
    }
    std::cout << "]}\n";
}
