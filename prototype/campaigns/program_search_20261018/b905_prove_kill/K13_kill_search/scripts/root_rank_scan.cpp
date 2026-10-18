// Exact Gray-code enumeration of a saved binary root-phase kernel.
// Each phase map is evaluated by direct 32-bit Gaussian elimination.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
int main() {
    unsigned b, d, threshold;
    if (!(std::cin >> b >> d >> threshold) || b > 32 || d >= 63) return 2;
    std::vector<uint32_t> signs(b - 1), a(b - 1);
    for (auto &x : signs) std::cin >> x;
    std::vector<std::vector<uint32_t>> kernel(d, std::vector<uint32_t>(b - 1));
    for (auto &row : kernel) for (auto &x : row) std::cin >> x;
    uint64_t total = uint64_t(1) << d;
    unsigned best = 32;
    uint64_t bestword = 0;
    std::array<uint64_t, 33> histogram{};
    for (uint64_t word = 0; word < total; ++word) {
        if (word) {
            const auto &delta = kernel[__builtin_ctzll(word)];
            for (unsigned i = 0; i + 1 < b; ++i) a[i] ^= delta[i];
        }
        std::array<uint32_t, 32> pivots{};
        unsigned rank = 0;
        auto insert = [&](uint32_t x) {
            while (x) {
                unsigned j = 31 - __builtin_clz(x);
                if (!pivots[j]) { pivots[j] = x; ++rank; return; }
                x ^= pivots[j];
            }
        };
        insert(UINT32_MAX);
        for (unsigned i = 0; i + 1 < b; ++i) {
            insert(a[i]);
            insert(~signs[i] & ~a[i]);
        }
        for (unsigned i = 0; i + 1 < b; ++i)
            for (unsigned j = 0; j < i; ++j)
                insert((signs[i] & a[j]) ^ (signs[j] & a[i]));
        histogram[rank]++;
        if (rank < best) { best = rank; bestword = word ^ (word >> 1); }
        if (best < threshold) {
            std::cout << "FAIL " << best << ' ' << bestword << ' ' << word + 1 << '\n';
            return 0;
        }
    }
    std::cout << "PASS " << best << ' ' << bestword << ' ' << total << '\n';
    for (unsigned i = 0; i <= 32; ++i) if (histogram[i]) std::cout << i << ' ' << histogram[i] << '\n';
}
