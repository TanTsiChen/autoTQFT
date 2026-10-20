// Complete plane-orbit enumeration in a small dual module.
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
int main(int argc,char**argv){
    assert(argc==2);std::ifstream in(argv[1]);int n,ng;in>>n>>ng;assert(n<=13);
    uint32_t limit=1u<<n;std::vector<std::vector<uint32_t>> table(ng,std::vector<uint32_t>(limit));
    for(auto&t:table){std::vector<uint32_t> rows(n);for(auto&x:rows)in>>x;
        for(uint32_t x=0;x<limit;++x)for(int j=0;j<n;++j)t[x]|=uint32_t(__builtin_parity(x&rows[j]))<<j;}
    auto key=[n](uint32_t x,uint32_t y){uint32_t z=x^y;uint32_t a=std::min(x,std::min(y,z));uint32_t b=std::max(x,std::max(y,z))^a;return (b<<n)|a;};
    std::vector<uint64_t> seen((uint64_t(1)<<(2*n))/64+1);std::vector<uint32_t> queue;
    uint64_t total=0;bool first=true;std::cout<<"[";
    for(uint32_t b=1;b<limit;++b)for(uint32_t a=1;a<b;++a){
        if((a^b)<b)continue;uint32_t initial=(b<<n)|a;
        if((seen[initial>>6]>>(initial&63))&1)continue;
        seen[initial>>6]|=uint64_t(1)<<(initial&63);queue.clear();queue.push_back(initial);
        for(size_t i=0;i<queue.size();++i){uint32_t k=queue[i],x=k&(limit-1),y=k>>n;
            for(const auto&t:table){uint32_t v=key(t[x],t[y]);
                if(!((seen[v>>6]>>(v&63))&1)){seen[v>>6]|=uint64_t(1)<<(v&63);queue.push_back(v);}}
        }
        if(!first)std::cout<<",\n";first=false;
        std::cout<<"{\"dual_basis\":["<<a<<","<<b<<"],\"orbit_size\":"<<queue.size()<<"}";
        total+=queue.size();
    }
    assert(total==uint64_t(limit-1)*(limit-2)/6);std::cout<<"]\n";
}
