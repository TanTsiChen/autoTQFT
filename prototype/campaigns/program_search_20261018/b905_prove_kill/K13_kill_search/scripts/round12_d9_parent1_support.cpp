#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <set>
#include <vector>

// Cover only the four-spaces not already bounded by six high coefficients.
// Such a space has >=7 high points. Their span has dimension three or four.
int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::ifstream input(argv[1]);
    std::array<int,4096> f{};
    for (auto &x : f) if (!(input >> x)) return 3;
    std::vector<int> high;
    for (int x=1; x<4096; ++x) if (f[x]>27) high.push_back(x);
    std::set<std::array<int,7>> planes;
    long long four_count=0, extension_count=0;
    int best=-10000;
    std::array<int,4> witness{};
    auto score = [&](int a, int b, int c, int d, long long &count) {
        const std::array<int,8> plane={0,a,b,a^b,c,c^a,c^b,c^a^b};
        if (std::find(plane.begin(),plane.end(),d)!=plane.end()) return;
        int value=-f[0];
        for (int x : plane) value+=f[x]+f[x^d];
        ++count;
        if (value>best) { best=value; witness={a,b,c,d}; }
    };
    const int n=high.size();
    for (int i=0;i<n;++i) for(int j=i+1;j<n;++j) for(int k=j+1;k<n;++k) {
        const int a=high[i],b=high[j],c=high[k];
        if(c==(a^b)) continue;
        std::array<int,7> plane={a,b,a^b,c,c^a,c^b,c^a^b};
        bool all_high=true;
        for(int x:plane) if(f[x]<=27) all_high=false;
        if(all_high) { std::sort(plane.begin(),plane.end()); planes.insert(plane); }
        for(int l=k+1;l<n;++l) score(a,b,c,high[l],four_count);
    }
    for(const auto &plane:planes) {
        const int a=plane[0],b=plane[1];
        int c=0;
        for(int x:plane) if(x!=a && x!=b && x!=(a^b)) { c=x; break; }
        for(int d=1;d<4096;++d) score(a,b,c,d,extension_count);
    }
    std::cout << "{\"high_points\":" << high.size()
              << ",\"all_high_three_spaces\":" << planes.size()
              << ",\"tested_high_four_bases\":" << four_count
              << ",\"tested_extensions\":" << extension_count
              << ",\"maximum_nonconstant_sum\":" << best
              << ",\"maximizing_basis\":[";
    for(int i=0;i<4;++i) std::cout << (i?",":"") << witness[i];
    std::cout << "]}\n";
}
