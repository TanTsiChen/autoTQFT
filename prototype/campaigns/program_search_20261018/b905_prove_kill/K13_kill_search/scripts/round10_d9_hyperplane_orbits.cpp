// Exhaustive orbits of nonzero covectors of the 24-dimensional sign space.
// Each nonzero covector is one hyperplane.  The queue is bounded by 64 MiB.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
int main(int argc,char** argv) {
    assert(argc==2);
    std::ifstream input(argv[1]);
    int n,ng; input>>n>>ng; assert(n==24 && ng==4);
    std::vector<std::array<uint32_t,24>> rows(ng);
    for(auto& g:rows) for(auto& row:g) input>>row;
    std::vector<std::array<std::array<uint32_t,256>,3>> lookup(ng);
    for(int g=0;g<ng;++g) for(int part=0;part<3;++part) for(int x=0;x<256;++x) {
        uint32_t v=uint32_t(x)<<(8*part),image=0;
        for(int j=0;j<n;++j) image|=uint32_t(__builtin_parity(rows[g][j]&v))<<j;
        lookup[g][part][x]=image;
    }
    const uint32_t limit=1U<<n;
    std::vector<uint64_t> visited(limit/64,0);
    std::vector<uint32_t> queue;
    std::cout<<"[";
    bool first=true;
    uint64_t total=0;
    for(uint32_t representative=1;representative<limit;++representative) {
        if((visited[representative>>6]>>(representative&63))&1) continue;
        queue.clear(); queue.push_back(representative);
        visited[representative>>6]|=1ULL<<(representative&63);
        for(size_t cursor=0;cursor<queue.size();++cursor) {
            uint32_t x=queue[cursor];
            for(int g=0;g<ng;++g) {
                uint32_t y=lookup[g][0][x&255]^lookup[g][1][(x>>8)&255]^lookup[g][2][x>>16];
                assert(y>0 && y<limit);
                if(!((visited[y>>6]>>(y&63))&1)) {
                    visited[y>>6]|=1ULL<<(y&63);
                    queue.push_back(y);
                }
            }
        }
        if(!first) std::cout<<",\n";
        first=false;
        std::cout<<"{\"representative\":"<<representative<<",\"orbit_size\":"<<queue.size()<<"}"<<std::flush;
        total+=queue.size();
    }
    assert(total==limit-1);
    std::cout<<"]\n";
}
