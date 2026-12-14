// Find all starts satisfying the equalities in an anonymised 64-position prefix.
// No suffix contents enter the matching rule. A document must have room for 96.
// Little endian uint32_t input. No information other than offset and equality used.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <vector>

using namespace std;
constexpr int K=64, N=96;
struct Edge {
    int pos,dist,rank;
};
struct Candidate {
    int doc=-1,which=-1,place=-1,position=-1,twin=-1;
};
struct Request {
    int name;
    int level;
    vector<Edge> edges;
    uint64_t total=0;
    Candidate first;
    void add(Candidate hit) {
        if (!total) first=hit;
        ++total;
    }
};
vector<Request> parse(const string &file) {
    ifstream f(file);
    if (!f) throw runtime_error("queries");
    vector<Request> out;
    int i,level;
    while(f>>i>>level){
        map<int,int> last;
        Request r;
        r.name=i;
        r.level=level;
        if(level<0 || level>1) throw runtime_error("level");
        for(int j=0;j<K;++j){
            int u=-1;
            if(!(f>>u) || u<0) throw runtime_error("prefix");
            if(!u) continue;
            auto it=last.find(u);
            if(it!=last.end()){
                int gap=j-it->second;
                r.edges.push_back({it->second,gap,0});
            }
            last[u]=j;
        }
        if(r.edges.empty()) throw runtime_error("no edges");
        out.push_back(r);
    }
    return out;
}
using Vec=vector<uint32_t>;
Vec read_arr(ifstream &file,int sz){
    Vec v(sz);
    if(sz && !file.read(reinterpret_cast<char*>(v.data()),4*sz))
        throw runtime_error("data");
    return v;
}
Vec bounds(Vec lens,int length){
    if(lens.empty()) return {};
    uint32_t offset=0;
    for(auto &v:lens){
        if(v==0) throw runtime_error("zero-length");
        auto next=offset+v;
        v=offset;
        offset=next;
    }
    if(offset!=uint32_t(length)) throw runtime_error("lengths");
    lens.push_back(offset);
    return lens;
}
// Return offset of the same 64-word tokenization in the alternative layout.
// Lower-case input is the same letter stream, so identical cuts prove identical
// normalized words. Test membership without comparing any word after position 64.
Vec twins(const Vec &x,const Vec &y){
    if(y.size()<=N || x.size()<=N) return {};
    int n=int(x.size())-1,m=int(y.size())-1;
    Vec out(n+1,0);
    int j=0;
    for(int i=0;i<=n-N;++i){
        while(j<=m-N && y[j]<x[i]) ++j;
        if(j<=m-N && std::equal(x.begin()+i,x.begin()+i+K+1,y.begin()+j))
            out[i]=j+1;
    }
    return out;
}
template<typename T>
void scan(vector<Request> &requests,int doc,int ver,const vector<T> &text,
          const Vec &cut,const Vec &same){
    int n=int(text.size()),mode=ver?1:0;
    if(n<N) return;
    array<bool,K> need{};
    for(const auto &r:requests)
        if(r.level==mode) for(auto e:r.edges) need[e.dist]=true;
    array<vector<uint64_t>,K> bits;
    array<int,K> counts{};
    for(int d=1;d<K;++d) if(need[d]){
        auto &v=bits[d];
        v.resize(n/64+3,0);
        for(int i=0;i<n-d;++i) if(text[i]==text[i+d]){
            v[i>>6]|=uint64_t(1)<<(i&63);
            ++counts[d];
        }
    }
    for(auto &r:requests) if(r.level==mode){
        auto &edges=r.edges;
        for(auto &e:edges) e.rank=counts[e.dist];
        sort(edges.begin(),edges.end(),[](Edge x,Edge y){return x.rank<y.rank;});
        if(!edges.front().rank) continue;
        for(int k=0,s=0;s<=n-N;++k,s+=64){
            uint64_t possible=UINT64_MAX;
            for(auto e:edges){
                const auto &v=bits[e.dist];
                uint64_t w=v[k]>>e.pos;
                if(e.pos) w|=v[k+1]<<(64-e.pos);
                possible&=w;
                if(!possible) break;
            }
            while(possible){
                int i=s+__builtin_ctzll(possible);
                if(i>n-N) break;
                possible&=possible-1;
                int alt=same.empty()?-1:int(same[i])-1;
                if(ver==2 && alt>=0) continue;
                r.add({doc,ver,i,ver?int(cut[i]):i,alt});
            }
        }
    }
}

int main(int argc,char **argv){
    if(argc!=4) return 2;
    uint32_t one=1;
    if(*reinterpret_cast<uint8_t*>(&one)!=1) throw runtime_error("need little endian");
    auto requests=parse(argv[2]);
    ifstream file(argv[1],ios::binary);
    if(!file) throw runtime_error("bank");
    uint64_t places[3]={};
    int doc=0;
    for(;file.peek()!=EOF;++doc){
        auto h=read_arr(file,4);
        if(h[0]!=uint32_t(doc) || h[3]>10000000 || h[1]>h[3] || h[2]>h[3]) throw runtime_error("header");
        vector<char> letters(h[3]);
        if(!file.read(letters.data(),letters.size())) throw runtime_error("letters");
        auto a=read_arr(file,h[1]), b=read_arr(file,h[2]);
        auto x=bounds(read_arr(file,h[1]),h[3]), y=bounds(read_arr(file,h[2]),h[3]);
        auto sameX=twins(x,y),sameY=twins(y,x);
        places[0]+=max(0,int(h[3])-N+1);
        places[1]+=max(0,int(h[1])-N+1);
        places[2]+=max(0,int(h[2])-N+1)-count_if(sameY.begin(),sameY.end(),[](auto z){return z!=0;});
        scan(requests,doc,0,letters,{},{});
        scan(requests,doc,1,a,x,sameX);
        scan(requests,doc,2,b,y,sameY);
    }
    ofstream g(argv[3]);
    g<<"id,count,doc,layout,offset,letter,twin\n";
    for(const auto &q:requests){
        auto h=q.first;
        g<<q.name<<','<<q.total<<','<<h.doc<<','<<h.which<<','<<h.place<<','<<h.position<<','<<h.twin<<'\n';
    }
    if(!g) throw runtime_error("output");
    cout<<"docs "<<doc<<" letters "<<places[0]<<" words "<<places[1]+places[2]
        <<" queries "<<requests.size()<<endl;
}
