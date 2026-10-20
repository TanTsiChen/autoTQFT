// Independent binary-counter replay. Columns are reduced in the small
// output space; support coordinates use a separate low-pivot reduction.
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <vector>

int main(int argc,char**argv){
    assert(argc==2);std::ifstream in(argv[1]);int d,r,w;in>>d>>r>>w;
    assert(d<31&&r<32&&w<32);
    std::vector<std::vector<uint32_t>> basis(d,std::vector<uint32_t>(r));
    for(auto&v:basis)for(auto&x:v)in>>x;
    std::vector<std::vector<std::vector<uint32_t>>> tables;
    for(int start=0;start<d;start+=8){
        int count=std::min(8,d-start);
        std::vector<std::vector<uint32_t>> table(1<<count,std::vector<uint32_t>(r));
        for(int x=1;x<(1<<count);++x){
            for(int j=0;j<count;++j)if(x&(1<<j))
                for(int k=0;k<r;++k)table[x][k]^=basis[start+j][k];
        }
        tables.push_back(table);
    }
    std::map<uint64_t,uint64_t> supports;std::vector<uint64_t> histogram(w+1);
    for(uint32_t x=1;x<(1u<<d);++x){
        std::vector<uint32_t> rows(r);
        for(int chunk=0;chunk<(int)tables.size();++chunk){
            int mask=(1<<std::min(8,d-8*chunk))-1;
            const auto&v=tables[chunk][(x>>(8*chunk))&mask];
            for(int j=0;j<r;++j)rows[j]^=v[j];
        }
        uint32_t piv[32]={};int rank=0;
        for(int col=0;col<w;++col){
            uint32_t v=0;for(int j=0;j<r;++j)v|=((rows[j]>>col)&1)<<j;
            while(v){int j=__builtin_ctz(v);if(piv[j])v^=piv[j];else{piv[j]=v;++rank;break;}}
        }
        ++histogram[rank];
        if(rank<=2){
            uint32_t rb[32]={};std::vector<uint32_t> out;
            for(uint32_t v:rows)while(v){int j=__builtin_ctz(v);if(rb[j])v^=rb[j];else{rb[j]=v;break;}}
            for(int j=w-1;j>=0;--j)if(rb[j]){
                for(int k=j+1;k<w;++k)if(rb[k]&&((rb[j]>>k)&1))rb[j]^=rb[k];
                out.push_back(rb[j]);
            }
            // A binary plane has exactly three nonzero vectors. The two
            // smallest give its canonical high-pivot representation.
            uint32_t a=out[0],b=0;
            if(rank==2){uint32_t u=out[0],v=out[1],t=u^v;a=std::min(u,std::min(v,t));b=std::max(u,std::max(v,t))^a;}
            ++supports[uint64_t(a)|(uint64_t(b)<<w)];
        }
    }
    std::cout<<"{\"histogram\":[";
    for(int i=0;i<=w;++i)std::cout<<(i?",":"")<<histogram[i];
    std::cout<<"],\"supports\":[";bool first=true;
    for(auto [key,count]:supports){if(!first)std::cout<<",";first=false;std::cout<<"["<<(key&((uint64_t(1)<<w)-1))<<","<<(key>>w)<<","<<count<<"]";}
    std::cout<<"]}\n";
}
