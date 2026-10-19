// Enumerate every subspace of D all of whose nonzero words have weight 8/16.
// The remaining subspaces are counted with Gaussian binomials and certified
// by the dodecad-plane lemma checked in audit_signs.py.
#define main mixed_evaluator_main
#include "evaluate.cpp"
#undef main
#include <functional>
int main() {
  std::ifstream in("results/model.txt");Quadratic q;
  for(int i=0;i<24;++i)for(int j=0;j<24;++j){int x;in>>x;
    if(i==j&&((x/2)&1))q.diag|=1u<<i;
    if(x&1){q.polar[i]|=1u<<j;if(j<i)q.lower[i]|=1u<<j;}}
  std::vector<Mat> seq(2048);
  for(auto &a:seq){for(U &x:a)in>>x;a=equations(a);}
  std::array<int,2048> allowed{};
  std::ifstream al("results/octad_signs.txt");for(int &x:allowed)al>>x;
  std::map<int,uint64_t> ranks,hist;
  std::map<std::array<int,8>,uint64_t> profiles;
  std::ofstream maxout("results/pure_sign_maximizers.jsonl");
  Vec generators;
  std::function<void(int,U,const Vec&,const Mat&)> dfs;
  dfs=[&](int last,U pivots,const Vec &space,const Mat &eq){
    Vec fixed=nullspace(eq);Profile p=witt(fixed,q);int r=generators.size(),f=1+r+p.w;
    ++ranks[r];++hist[f];++profiles[{r,p.dim,2*p.h,p.rad,p.defect,p.arf,p.w,f}];
    if(f>=15){maxout<<"{\"U\":[";for(int i=0;i<r;++i){if(i)maxout<<',';maxout<<generators[i];}
      maxout<<"],\"rank\":"<<r<<",\"w\":"<<p.w<<",\"bound\":"<<f<<"}\n";}
    for(int k=last+1;k<11;++k){Vec reps{1u<<k};
      for(int j=0;j<k;++j)if(!(pivots&(1u<<j))){size_t n=reps.size();for(size_t t=0;t<n;++t)reps.push_back(reps[t]^(1u<<j));}
      for(U v:reps){bool good=true;for(U s:space)if(!allowed[v^s]){good=false;break;}
        if(!good)continue;
        Mat next=eq;add_equations(next,seq[v]);Vec newspace=space;
        for(U s:space)newspace.push_back(v^s);
        generators.push_back(v);dfs(k,pivots|(1u<<k),newspace,next);generators.pop_back();
      }
    }
  };
  dfs(-1,0,Vec{0},Mat{});
  std::ofstream out("results/pure_octad_scan.json");
  out<<"{\"scope\":\"All subspaces of D with no dodecad word\",\"rank_counts\":{";
  bool first=true;for(auto [k,v]:ranks){if(!first)out<<',';first=false;out<<'"'<<k<<"\":"<<v;}
  out<<"},\"exact_bound_histogram\":{";first=true;
  for(auto [k,v]:hist){if(!first)out<<',';first=false;out<<'"'<<k<<"\":"<<v;}
  out<<"}}\n";
  std::ofstream prof("results/pure_octad_profiles.csv");
  prof<<"rank,dimension,polar_rank,radical_dimension,radical_nonsingular,arf,w,bound,count\n";
  for(const auto &[k,v]:profiles){for(int x:k)prof<<x<<',';prof<<v<<'\n';}
  for(auto [k,v]:ranks)std::cout<<k<<": "<<v<<'\n';
}
