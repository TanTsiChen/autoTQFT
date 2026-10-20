// Exhaust a binary matrix space, retaining every support of rank at most two.
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>
#include <cassert>

int main(int argc, char** argv) {
    assert(argc == 2);
    std::ifstream in(argv[1]);
    int dimension, rows, width;
    in >> dimension >> rows >> width;
    assert(dimension < 31 && width < 32);
    std::vector<std::vector<uint32_t>> basis(dimension, std::vector<uint32_t>(rows));
    for (auto& v : basis) for (auto& x : v) in >> x;
    std::vector<uint32_t> current(rows);
    std::map<uint64_t, uint64_t> counts;
    std::vector<uint64_t> histogram(width+1);
    for (uint32_t n=1; n<(1u<<dimension); ++n) {
        int change=__builtin_ctz(n);
        for(int i=0;i<rows;++i) current[i]^=basis[change][i];
        uint32_t pivots[32]={}; int rank=0;
        for(uint32_t x:current) {
            while(x) {
                int p=31-__builtin_clz(x);
                if(pivots[p]) x^=pivots[p];
                else {pivots[p]=x; ++rank; break;}
            }
        }
        ++histogram[rank];
        if(rank<=2) {
            uint32_t a=0,b=0;
            for(int i=0;i<width;++i) if(pivots[i]) {
                uint32_t x=pivots[i];
                if(!a) a=x;
                else {if(x&(1u<<(31-__builtin_clz(a))))x^=a;b=x;}
            }
            ++counts[uint64_t(a)|(uint64_t(b)<<width)];
        }
    }
    std::cout << "{\"histogram\":[";
    for(int i=0;i<=width;++i)std::cout<<(i?",":"")<<histogram[i];
    std::cout << "],\"supports\":[";
    bool first=true;
    for(auto [key,count]:counts) {
        if(!first)std::cout<<",";first=false;
        std::cout<<"["<<(key&((uint64_t(1)<<width)-1))<<","<<(key>>width)<<","<<count<<"]";
    }
    std::cout<<"]}\n";
}
