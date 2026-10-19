// Necessary Baby-centralizer bound on the complete K4 mixed-image covering.
// This is a probe, not a claim of a complete Baby Monster rank theorem.
#define main inherited_evaluator_main
#include "<work>/b905-kill/K13/results/round4_conway/direct_values/evaluate.cpp"
#undef main
#include <functional>

int main() {
  std::ifstream model("../K4/results/model.txt");assert(model.good());
  Quadratic q;
  for(int i=0;i<24;++i)for(int j=0;j<24;++j) {
    int x;model>>x;
    if(i==j&&((x/2)&1))q.diag|=1u<<i;
    if(x&1){q.polar[i]|=1u<<j;if(j<i)q.lower[i]|=1u<<j;}
  }
  std::vector<Mat> signs(2048),perms(1024),seq(2048);
  for(auto &a:signs)for(U &x:a)model>>x;
  for(auto &a:perms)for(U &x:a)model>>x;
  for(int i=0;i<2048;++i)seq[i]=equations(signs[i]);
  std::array<U,8> points{1318,1319,1336,1337,2304,2305,2334,2335};
  auto fixes=[&](const Mat &eq,U v){for(U row:eq)if(parity(row&v))return false;return true;};
  auto quotient=[&](Mat eq,U v){
    int p=top(v);U pivot=eq[p];
    for(int j=0;j<24;++j)if((v>>j)&1)eq[j]^=pivot;
    eq[p]=act(v,q.polar);
    return eq;
  };
  std::vector<std::array<Mat,8>> signq(2048);
  std::vector<U> signmask(2048);
  for(int i=0;i<2048;++i)for(int j=0;j<8;++j) {
    signq[i][j]=quotient(seq[i],points[j]);
    if(fixes(seq[i],points[j]))signmask[i]|=1u<<j;
  }
  struct Graph{Mat eq;std::array<Mat,8> quotient;U mask=0;};
  std::unordered_map<int,Graph> graphs;
  auto graph=[&](int si,int pi)->const Graph& {
    int key=si+2048*pi;
    auto it=graphs.find(key);if(it!=graphs.end())return it->second;
    Mat a;for(int i=0;i<24;++i)a[i]=act(signs[si][i],perms[pi]);
    Graph g;g.eq=equations(a);
    for(int j=0;j<8;++j){g.quotient[j]=quotient(g.eq,points[j]);if(fixes(g.eq,points[j]))g.mask|=1u<<j;}
    return graphs.emplace(key,g).first->second;
  };
  std::ifstream in("../K4/results/parameters.txt");assert(in.good());
  std::map<int,uint64_t> hist;
  uint64_t count=0,checked=0;int maximum=0;
  int id,b,u;
  std::ofstream records("results/baby_probe_extremizers.jsonl");
  while(in>>id>>b>>u) {
    std::vector<int> us(u),ss(b),ps(b);U mask=255;
    for(int &v:us){in>>v;mask&=signmask[v];}
    for(int i=0;i<b;++i){in>>ss[i]>>ps[i];mask&=graph(ss[i],ps[i]).mask;}
    ++count;
    for(int j=0;j<8;++j)if((mask>>j)&1) {
      Mat piv{};
      for(int v:us)add_equations(piv,signq[v][j]);
      for(int i=0;i<b;++i)add_equations(piv,graph(ss[i],ps[i]).quotient[j]);
      auto fixed=nullspace(piv);auto p=witt(fixed,q);
      int bound=b+u+p.w; // Quotient by the singular line removes one index.
      ++checked;++hist[bound];maximum=std::max(maximum,bound);
      if(bound>=15)records<<"{\"record\":"<<count<<",\"point\":"<<points[j]
        <<",\"rank\":"<<b+u<<",\"fixed_prequotient_dimension\":"<<p.dim
        <<",\"prequotient_witt\":"<<p.w<<",\"bound\":"<<bound<<"}\n";
    }
  }
  std::array<int,2048> allowed{};
  std::ifstream al("../K4/results/octad_signs.txt");for(int &x:allowed)al>>x;
  uint64_t pure_count=0,pure_compatible=0;int pure_maximum=0;
  std::map<int,uint64_t> pure_hist;
  Vec generators;
  std::function<void(int,U,const Vec&,U)> dfs;
  dfs=[&](int last,U pivots,const Vec &space,U mask) {
    ++pure_count;
    for(int j=0;j<8;++j)if((mask>>j)&1) {
      Mat piv{},perp{};perp[0]=act(points[j],q.polar);add_equations(piv,perp);
      for(U x:generators)add_equations(piv,signq[x][j]);
      auto p=witt(nullspace(piv),q);int bound=generators.size()+p.w;
      ++pure_compatible;++pure_hist[bound];pure_maximum=std::max(pure_maximum,bound);
    }
    for(int k=last+1;k<11;++k) {
      Vec reps{1u<<k};
      for(int j=0;j<k;++j)if(!(pivots&(1u<<j))) {
        size_t n=reps.size();for(size_t t=0;t<n;++t)reps.push_back(reps[t]^(1u<<j));
      }
      for(U v:reps) {
        bool good=true;for(U s:space)if(!allowed[v^s]){good=false;break;}
        if(!good)continue;
        Vec next=space;for(U s:space)next.push_back(v^s);
        generators.push_back(v);dfs(k,pivots|(1u<<k),next,mask&signmask[v]);generators.pop_back();
      }
    }
  };
  dfs(-1,0,Vec{0},255);
  std::ofstream out("results/baby_probe.json");
  out<<"{\"scope\":\"Mixed and pure-octad necessary bounds; dodecad reduction and Sylow coverage are proved in the report\",\"K4_parameters\":"
    <<count<<",\"compatible_point_parameters\":"<<checked<<",\"maximum\":"<<maximum<<",\"histogram\":{";
  bool first=true;for(auto [k,v]:hist){if(!first)out<<',';first=false;out<<'"'<<k<<"\":"<<v;}
  out<<"},\"pure_octad_spaces\":"<<pure_count<<",\"pure_compatible_points\":"<<pure_compatible
     <<",\"pure_maximum\":"<<pure_maximum<<",\"pure_histogram\":{";
  first=true;for(auto [k,v]:pure_hist){if(!first)out<<',';first=false;out<<'"'<<k<<"\":"<<v;}
  out<<"}}\n";
  std::cout<<"Mixed Baby quotient probe: "<<checked<<" compatible point parameters, maximum "<<maximum<<'\n';
  std::cout<<"Pure-octad Baby quotient probe: "<<pure_compatible<<" compatible point parameters, maximum "<<pure_maximum<<'\n';
}
