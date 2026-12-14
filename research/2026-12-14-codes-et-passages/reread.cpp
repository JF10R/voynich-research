// A second reader for the letter-only experiment. No bit masks, no parsing
// of primary queries, no cached source counts. Framed UTF-8 files with one
// ASCII line per document. Offsets here start from zero.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <map>
#include <stdexcept>
#include <utility>
#include <vector>
using namespace std;

int main(int argc,char **argv) {
    if (argc!=4) return 2;
    using link_t=pair<int,int>;
    using Key=vector<link_t>;
    map<Key,vector<int>> patterns;
    ifstream queries(argv[1]);
    int id,a,b;
    while (queries>>id) {
        Key q;
        while (queries>>a && a>=0) {
            if (!(queries>>b) || a>=b || b>=64) throw runtime_error("input column");
            q.emplace_back(a,b);
        }
        if(q.size()<8 || a!=-1) throw runtime_error("query");
        sort(q.begin(),q.end(),[](link_t x,link_t y){
            int i=x.second-x.first,j=y.second-y.first;
            return i!=j?i<j:x.first<y.first;
        });
        patterns[q].push_back(id);
    }
    if(!queries.eof() || patterns.empty()) throw runtime_error("query file");
    vector<vector<pair<Key,vector<int>>>> index(64);
    for(const auto &p:patterns) {
        auto uv=p.first[0];
        index[uv.second-uv.first].push_back(p);
    }
    ifstream sources(argv[2]);
    ofstream g(argv[3]);
    string s;
    int doc=0;
    int64_t units=0;
    vector<int> positions;
    for(;getline(sources,s);++doc){
        int n=int(s.size());
        if(n<96) continue;
        units+=n-95;
        for(int d=1;d<64;++d){
            if(index[d].empty()) continue;
            positions.clear();
            for(int j=0;j<n-d;++j)
                if(s[j]==s[j+d]) positions.push_back(j);
            for(const auto &p:index[d]){
                const auto &q=p.first;
                int begin=q[0].first;
                auto it=lower_bound(positions.begin(),positions.end(),begin);
                auto stop=upper_bound(it,positions.end(),begin+n-96);
                for(;it!=stop;++it){
                    int pos=(*it)-begin;
                    auto c=s.c_str()+pos;
                    if(c[q[1].first]!=c[q[1].second]) continue;
                    size_t k=2;
                    while(k<q.size() && c[q[k].first]==c[q[k].second]) ++k;
                    if(k==q.size()) for(int j:p.second) g<<j<<' '<<doc<<' '<<pos<<'\n';
                }
            }
        }
    }
    if(!sources.eof() || !g) throw runtime_error("source file or output");
    cerr<<doc<<" documents "<<units<<" offsets "<<patterns.size()<<" distinct training patterns\n";
}
