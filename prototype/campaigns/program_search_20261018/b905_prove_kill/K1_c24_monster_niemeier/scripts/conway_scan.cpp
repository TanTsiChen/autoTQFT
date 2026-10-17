// Exhaust the finite parameter set prepared by prepare_conway_scan.py.
// Integer binary elimination; q(v)=parity(low12(v) & high12(v)).
#include <array>
#include <vector>
#include <fstream>
#include <iostream>
#include <map>
#include <cstdint>
#include <algorithm>
using U=uint32_t;
using Mat=std::array<U,24>;
int parity(U x){return __builtin_parity(x);}
int q(U x){return parity((x&4095)&(x>>12));}
int polar(U x,U y){return parity(((x&4095)&(y>>12))^((y&4095)&(x>>12)));}
struct Lin {
 Mat p{};int rank=0;
 void add(U v){while(v){int k=31-__builtin_clz(v);if(p[k])v^=p[k];else{p[k]=v;rank++;return;}}}
 std::vector<U> kernel()const{
  std::vector<U> v;
  for(int i=0;i<24;i++)if(!p[i]){
   U x=U(1)<<i;
   for(int j=0;j<24;j++)if(p[j]&&parity(x&p[j]))x^=U(1)<<j;
   v.push_back(x);
  }
  return v;
 }
};
U apply(U v,const Mat&m){U a=0;while(v){int k=__builtin_ctz(v);v&=v-1;a^=m[k];}return a;}
Mat multiply(const Mat&a,const Mat&b){Mat c;for(int i=0;i<24;i++)c[i]=apply(a[i],b);return c;}
Lin equations(const Mat&m){Lin e;for(int j=0;j<24;j++){U row=0;for(int i=0;i<24;i++)row|=U(((m[i]>>j)&1)^(i==j))<<i;e.add(row);}return e;}
void merge(Lin &a,const Lin&b){for(U v:b.p)if(v)a.add(v);}
int witt(std::vector<U> v){
 int pairs=0,arf=0;
 while(true){int a=-1,b=-1;
  for(int i=0;i<int(v.size())&&a<0;i++)for(int j=i+1;j<int(v.size());j++)if(polar(v[i],v[j])){a=i;b=j;break;}
  if(a<0)break;
  U x=v[a],y=v[b];arf^=q(x)&q(y);pairs++;
  std::vector<U> rest;
  for(int i=0;i<int(v.size());i++)if(i!=a&&i!=b)rest.push_back(v[i]^(polar(v[i],y)?x:0)^(polar(v[i],x)?y:0));
  v=rest;
 }
 bool defect=false;for(U x:v)if(q(x))defect=true;
 return pairs+int(v.size())-(defect?1:arf);
}
int main(int argc,char**argv){
 if(argc!=3){std::cerr<<"usage: conway_scan input.txt results.json\n";return 2;}
 std::ifstream in(argv[1]);int nd,np,nc;in>>nd>>np>>nc;
 std::vector<Mat> y(nd),p(np);std::vector<Lin> yeq(nd);std::vector<U> pn(np);
 for(int a=0;a<nd;a++){for(U &x:y[a])in>>x;yeq[a]=equations(y[a]);}
 for(int a=0;a<np;a++){in>>pn[a];for(U&x:p[a])in>>x;}
 std::ofstream candidates(std::string(argv[2])+".candidates.jsonl");
 uint64_t checked=0,dangerous=0;int maxbound=15; // proven sign-only family
 std::map<int,uint64_t> hist;std::map<int,uint64_t> candidatesByB;
 for(int ci=0;ci<nc;ci++){
  int id,ri,b,u,h;in>>id>>ri>>b>>u>>h;
  if(id!=ci||h>30||!in){std::cerr<<"bad input\n";return 3;}
  std::vector<int> ub(u),pb(b);for(int&v:ub)in>>v;for(int&v:pb)in>>v;
  std::vector<std::vector<int>> coc(h,std::vector<int>(b));for(auto&v:coc)for(int&x:v)in>>x;
  Lin ueq;for(int a:ub)merge(ueq,yeq[a]);
  std::vector<int> signs(b,0);U prev=0;
  for(U seq=0;seq<(U(1)<<h);seq++){
   U gray=seq^(seq>>1);
   if(seq){int bit=__builtin_ctz(gray^prev);for(int j=0;j<b;j++)signs[j]^=coc[bit][j];}prev=gray;
   Lin eq=ueq;
   for(int j=0;j<b;j++)merge(eq,equations(multiply(y[signs[j]],p[pb[j]])));
   int dimension=24-eq.rank,dimensionBound=1+b+u+dimension;
   int bound=dimensionBound;
   if(dimensionBound>=16){
    auto fx=eq.kernel();bound=1+b+u+witt(fx);
    if(bound>=16){
     dangerous++;candidatesByB[ri]++;
     // Save every potentially dangerous parameter, not just a sample.
     candidates<<"{\"case\":"<<ci<<",\"mask\":"<<gray<<",\"rank_A\":"<<b+u<<",\"fixed_dimension\":"<<dimension<<",\"bound\":"<<bound<<",\"fixed_basis\":[";
     for(size_t j=0;j<fx.size();j++)candidates<<(j?",":"")<<fx[j];candidates<<"]}\n";
    }
   }
   maxbound=std::max(maxbound,bound);hist[bound]++;checked++;
  }
  if((ci+1)%5000==0)std::cout<<"cases "<<ci+1<<"/"<<nc<<", graphs "<<checked<<", bound "<<maxbound<<", candidates "<<dangerous<<std::endl;
 }
 std::ofstream out(argv[2]);
 out<<"{\n\"scope\":\"All mixed elementary Conway images, parametrised with repetitions by B,U and cocycles; no lifting claim\",\n";
 out<<"\"cases\":"<<nc<<",\"graphs_checked\":"<<checked<<",\"maximum_bound\":"<<maxbound<<",\"candidate_parameters\":"<<dangerous<<",\n\"bound_histogram\":{";
 bool first=true;for(auto x:hist){if(!first)out<<",";first=false;out<<"\""<<x.first<<"\":"<<x.second;}out<<"},\n\"candidate_counts_by_B_representative\":{";
 first=true;for(auto x:candidatesByB){if(!first)out<<",";first=false;out<<"\""<<x.first<<"\":"<<x.second;}out<<"},\n\"histogram_note\":\"For dimension bounds <=15 no Witt computation is needed; higher bounds use the exact Witt index.\"\n}\n";
 std::cout<<"COMPLETE: "<<checked<<" graphs; maximum bound "<<maxbound<<"; candidates "<<dangerous<<".\n";
}
