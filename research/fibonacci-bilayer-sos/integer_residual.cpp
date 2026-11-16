// Exact residual of a dyadic triangular Gram. Both computational paths
// perform identical signed Gaussian-integer dot products.
#include <algorithm>
#include <cstdint>
#include <vector>
#include <thread>
#include <atomic>

using wide=__int128_t;
struct gaussian { int64_t re, im; };
static wide mag(wide a) { return a<0 ? -a : a; }
static constexpr int workers=5;

extern "C" double exact_residual(int n, const gaussian* target, const gaussian* lower) {
    if(n<1 || n>12000) return -1;
    wide maximum=0;
    for(size_t k=0;k<size_t(n)*n;++k){
        maximum=std::max(maximum,std::max(mag(lower[k].re),mag(lower[k].im)));
    }
    // For the wide branch all row accumulators fit: 4 n² 2^92 + 2 n 2^63 < 2^124.
    if(maximum >= (wide(1)<<46)) return -1;
    const bool fast=maximum < (wide(1)<<30);
    // Each length-four chunk of one real-real dot fits signed int64.
    std::atomic<int> next{0};
    std::vector<std::vector<wide>> sums(workers,std::vector<wide>(n));
    auto scan=[&](int worker){
        for(int i=next.fetch_add(1);i<n;i=next.fetch_add(1)){
            const gaussian* a=lower+size_t(i)*n;
            for(int j=0;j<=i;++j){
                const gaussian* b=lower+size_t(j)*n;
                wide re=target[size_t(i)*n+j].re,im=target[size_t(i)*n+j].im;
                int k=0;
                if(fast){
                    for(;k+3<=j;k+=4){
                        int64_t rr=0,ii=0,ir=0,ri=0;
                        for(int t=0;t<4;++t){
                            rr+=a[k+t].re*b[k+t].re; ii+=a[k+t].im*b[k+t].im;
                            ir+=a[k+t].im*b[k+t].re; ri+=a[k+t].re*b[k+t].im;
                        }
                        re-=wide(rr)+ii;im-=wide(ir)-ri;
                    }
                }
                for(;k<=j;++k){
                    re-=wide(a[k].re)*b[k].re+wide(a[k].im)*b[k].im;
                    im-=wide(a[k].im)*b[k].re-wide(a[k].re)*b[k].im;
                }
                wide err=mag(re)+mag(im);
                sums[worker][i]+=err;
                if(i!=j) sums[worker][j]+=err;
            }
        }
    };
    std::vector<std::thread> pool;
    for(int w=1;w<workers;++w) pool.emplace_back(scan,w);
    scan(0);
    for(auto& t:pool) t.join();
    wide worst=0;
    for(int i=0;i<n;++i){
        wide s=0;for(int w=0;w<workers;++w) s+=sums[w][i];
        worst=std::max(worst,s);
    }
    return worst <= (wide(1)<<52) ? static_cast<double>(worst) : -1;
}
