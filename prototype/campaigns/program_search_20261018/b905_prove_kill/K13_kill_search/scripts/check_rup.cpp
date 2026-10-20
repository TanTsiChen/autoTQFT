// Streaming, solver-free RUP verification.  Deletions are ignored soundly:
// every accepted addition is implied by the original CNF.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

struct Checker {
    int n;
    vector<vector<int>> clauses, watch;
    vector<int> units, assignment;
    bool empty = false;
    explicit Checker(int variables) : n(variables), watch(2*n+2), assignment(n+1) {}
    static int index(int literal) { return 2*abs(literal)+(literal<0); }
    int value(int literal) const { return assignment[abs(literal)]*(literal>0?1:-1); }
    void add(vector<int> clause) {
        sort(clause.begin(), clause.end());
        clause.erase(unique(clause.begin(),clause.end()),clause.end());
        for(int x:clause) {
            if(abs(x)<1 || abs(x)>n) throw runtime_error("literal out of range");
            if(binary_search(clause.begin(),clause.end(),-x)) return;
        }
        if(clause.empty()) empty=true;
        else if(clause.size()==1) units.push_back(clause[0]);
        else {
            int id=clauses.size();
            watch[index(clause[0])].push_back(id);
            watch[index(clause[1])].push_back(id);
            clauses.push_back(std::move(clause));
        }
    }
    bool rup(const vector<int>& clause) {
        if(empty) return true;
        vector<int> queue;
        auto push=[&](int lit) {
            int v=value(lit);
            if(v<0) return false;
            if(!v) { assignment[abs(lit)]=(lit>0?1:-1); queue.push_back(lit); }
            return true;
        };
        bool conflict=false;
        for(int lit:units) if(!push(lit)) { conflict=true; break; }
        if(!conflict) for(int lit:clause) if(!push(-lit)) { conflict=true; break; }
        for(size_t head=0; !conflict && head<queue.size(); ++head) {
            int false_literal=-queue[head];
            auto& bucket=watch[index(false_literal)];
            size_t cursor=0;
            while(!conflict && cursor<bucket.size()) {
                auto& row=clauses[bucket[cursor]];
                if(row[1]==false_literal) swap(row[0],row[1]);
                if(row[0]!=false_literal) throw runtime_error("bad watch");
                if(value(row[1])>0) { ++cursor; continue; }
                size_t k=2;
                while(k<row.size() && value(row[k])<0) ++k;
                if(k<row.size()) {
                    int id=bucket[cursor];
                    swap(row[0],row[k]);
                    bucket[cursor]=bucket.back(); bucket.pop_back();
                    watch[index(row[0])].push_back(id);
                } else {
                    if(!push(row[1])) conflict=true;
                    ++cursor;
                }
            }
        }
        for(int lit:queue) assignment[abs(lit)]=0;
        return conflict;
    }
};

vector<int> parse(const string& line) {
    istringstream input(line);
    vector<int> result;
    int x;
    bool terminated=false;
    while(input>>x) {
        if(x==0) { terminated=true; break; }
        result.push_back(x);
    }
    if(!terminated || (input>>x)) throw runtime_error("malformed clause");
    return result;
}

int main(int argc,char** argv) {
    try {
        if(argc!=3) throw runtime_error("usage: check_rup CNF PROOF");
        ifstream cnf(argv[1]), proof(argv[2]);
        if(!cnf || !proof) throw runtime_error("input unavailable");
        string line, kind;
        int n=-1, expected=-1;
        while(getline(cnf,line)) {
            if(line.empty() || line[0]=='c') continue;
            if(line[0]!='p') throw runtime_error("missing DIMACS header");
            istringstream head(line); head>>kind>>kind>>n>>expected;
            if(kind!="cnf" || n<0 || expected<0) throw runtime_error("bad header");
            break;
        }
        if(n<0) throw runtime_error("empty CNF");
        Checker check(n);
        int count=0;
        while(getline(cnf,line)) if(!line.empty() && line[0]!='c') { check.add(parse(line)); ++count; }
        if(count!=expected) throw runtime_error("clause count mismatch");
        long long additions=0, deletions=0, number=0;
        bool ended=false;
        while(getline(proof,line)) {
            ++number;
            if(line.empty()) continue;
            if(line[0]=='d') { ++deletions; continue; }
            auto clause=parse(line);
            for(int lit:clause) if(abs(lit)<1 || abs(lit)>n) throw runtime_error("proof literal out of range");
            if(!check.rup(clause)) throw runtime_error("not RUP at line "+to_string(number));
            check.add(clause); ++additions;
            if(clause.empty()) ended=true;
        }
        if(!ended) throw runtime_error("no verified empty clause");
        cout << "{\"rup_additions_verified\":" << additions
             << ",\"deletion_lines_ignored\":" << deletions
             << ",\"empty_clause_verified\":true,\"verifier\":\"independent C++ watched-literal unit propagation\"}\n";
    } catch(const exception& e) { cerr<<e.what()<<'\n'; return 1; }
}
