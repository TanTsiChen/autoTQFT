// Exact fixed-space and restricted-Witt evaluation. Independent of mmgroup.
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <unordered_map>
#include <vector>
using U = uint32_t;
using Mat = std::array<U,24>;
using Vec = std::vector<U>;
int parity(U x) { return __builtin_parity(x); }
int top(U x) { return 31-__builtin_clz(x); }
U act(U x,const Mat &a) {
  U y=0;
  while(x) { int k=__builtin_ctz(x); y^=a[k]; x&=x-1; }
  return y;
}
struct Quadratic {
  Mat lower{}, polar{};
  U diag=0;
  int q(U v) const {
    int ans=parity(v&diag); U x=v;
    while(x) {int k=__builtin_ctz(x);ans^=parity(v&lower[k]);x&=x-1;}
    return ans;
  }
  int b(U v,U w) const {return parity(act(v,polar)&w);}
};
struct Profile {int dim,h,rad,defect,arf,w;};
Profile witt(Vec work,const Quadratic &q) {
  int dim=work.size(),h=0,rad=0,defect=0,arf=0;
  while(!work.empty()) {
    U u=work.back();work.pop_back();
    size_t j=0;while(j<work.size()&&!q.b(u,work[j]))++j;
    if(j==work.size()){++rad;defect|=q.q(u);continue;}
    U v=work[j];work.erase(work.begin()+j);++h;arf^=q.q(u)&q.q(v);
    for(U &x:work){int a=q.b(x,v),b=q.b(x,u);if(a)x^=u;if(b)x^=v;}
  }
  assert(dim==2*h+rad);
  return {dim,h,rad,defect,arf,h+rad-(defect?1:arf)};
}
void add_equations(Mat &piv,const Mat &eq) {
  for(U x:eq)while(x){int k=top(x);if(piv[k])x^=piv[k];else{piv[k]=x;break;}}
}
Vec nullspace(const Mat &piv) {
  Vec out;
  for(int i=0;i<24;++i)if(!piv[i]) {
    U v=1u<<i;
    for(int j=0;j<24;++j)if(piv[j]&&parity(v&piv[j]))v^=1u<<j;
    for(U r:piv)assert(!parity(r&v));
    out.push_back(v);
  }
  return out;
}
Mat equations(const Mat &a) {
  Mat eq{};
  for(int i=0;i<24;++i){U x=a[i]^(1u<<i);while(x){int j=__builtin_ctz(x);eq[j]^=1u<<i;x&=x-1;}}
  return eq;
}
int main() {
  std::ifstream model("results/model.txt");assert(model.good());
  Quadratic q;
  for(int i=0;i<24;++i)for(int j=0;j<24;++j) {
    int x;model>>x;
    if(i==j&&((x/2)&1))q.diag|=1u<<i;
    if(x&1){q.polar[i]|=1u<<j;if(j<i)q.lower[i]|=1u<<j;}
  }
  std::vector<Mat> signs(2048),perms(1024),seq(2048);
  for(auto &a:signs)for(U &x:a)model>>x;
  for(auto &a:perms)for(U &x:a)model>>x;
  assert(model.good());
  for(int i=0;i<2048;++i)seq[i]=equations(signs[i]);
  std::unordered_map<int,Mat> graphs;
  auto graph=[&](int si,int pi)->const Mat& {
    int key=si+2048*pi;
    auto it=graphs.find(key);if(it!=graphs.end())return it->second;
    Mat a;for(int i=0;i<24;++i)a[i]=act(signs[si][i],perms[pi]);
    return graphs.emplace(key,equations(a)).first->second;
  };
  std::ifstream in("results/parameters.txt");assert(in.good());
  std::ofstream maxout("results/mixed_maximizers.jsonl");
  std::map<int,uint64_t> hist,dimhist,rankhist;
  std::map<std::array<int,7>,uint64_t> profiles;
  uint64_t count=0,maxcount=0;int maximum=-1;
  auto start=std::chrono::steady_clock::now();
  int id,b,u;
  while(in>>id>>b>>u) {
    Mat piv{};std::vector<int> us(u),ss(b),ps(b);
    for(int &v:us){in>>v;add_equations(piv,seq[v]);}
    for(int i=0;i<b;++i){in>>ss[i]>>ps[i];add_equations(piv,graph(ss[i],ps[i]));}
    Vec fixed=nullspace(piv);Profile p=witt(fixed,q);
    int value=1+b+u+p.w,dimvalue=1+b+u+p.dim;
    ++hist[value];++dimhist[dimvalue];++rankhist[b+u];
    ++profiles[{b+u,p.dim,2*p.h,p.rad,p.defect,p.arf,p.w}];++count;
    if(value>maximum){maximum=value;maxcount=0;}
    if(value==maximum)++maxcount;
    // Keep all possible extremizers (and any counterexample), without assuming 15.
    if(value>=15) {
      maxout<<"{\"record\":"<<count<<",\"B_class\":"<<id<<",\"rank\":"<<b+u
       <<",\"U\":[";
      for(int i=0;i<u;++i){if(i)maxout<<',';maxout<<us[i];}
      maxout<<"],\"graphs\":[";
      for(int i=0;i<b;++i){if(i)maxout<<',';maxout<<'['<<ss[i]<<','<<ps[i]<<']';}
      maxout<<"],\"fixed_basis\":[";
      for(size_t i=0;i<fixed.size();++i){if(i)maxout<<',';maxout<<fixed[i];}
      maxout<<"],\"dimension\":"<<p.dim<<",\"polar_rank\":"<<2*p.h
       <<",\"radical_dimension\":"<<p.rad<<",\"radical_nonsingular\":"<<p.defect
       <<",\"arf\":"<<p.arf<<",\"w\":"<<p.w<<",\"bound\":"<<value<<"}\n";
    }
    if(count%200000==0)std::cerr<<count<<" exact Witt computations; max="<<maximum<<'\n';
  }
  auto secs=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  std::ofstream out("results/mixed_scan.json");
  out<<"{\n\"scope\":\"All mixed elementary images, unfused B,U,cocycle covering\",\n"
     <<"\"parameters\":"<<count<<",\n\"maximum\":"<<maximum<<",\n\"maximizer_parameters\":"<<maxcount<<",\n";
  auto dump=[&](const char* name,const auto &h){out<<'"'<<name<<"\":{";bool first=true;
    for(auto [k,v]:h){if(!first)out<<',';first=false;out<<'"'<<k<<"\":"<<v;}out<<"},\n";};
  dump("exact_bound_histogram",hist);dump("dimension_bound_histogram",dimhist);dump("rank_histogram",rankhist);
  out<<"\"seconds\":"<<secs<<",\n\"cached_graph_matrices\":"<<graphs.size()<<"\n}\n";
  std::ofstream prof("results/mixed_profiles.csv");
  prof<<"rank,dimension,polar_rank,radical_dimension,radical_nonsingular,arf,w,count\n";
  for(const auto &[k,v]:profiles){for(int x:k)prof<<x<<',';prof<<v<<'\n';}
  std::cout<<"Completed "<<count<<"; maximum "<<maximum<<"; "<<maxcount<<" extremizing parameters; "<<secs<<"s\n";
  return 0;
}
