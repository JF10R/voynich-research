// Necessary and sufficient conditions for a fixed function to match an aligned letter stream.
// Several symbols may map to the same letter. No language model and no floating-point comparison.
#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
struct Pair {
    int a,b;
};
using Test = vector<Pair>;

struct Group {
    Test left, right;
    bool ok(const char* s) const {
        for(auto p:left){
            if(s[p.a]!=s[p.b]){
                for(auto q:right)if(s[q.a]!=s[q.b])return false;
                return true;
            }
        }
        return true;
    }
};

struct Mask {
    int id, width;
    vector<Group> must;
    void read(){
        int size;
        cin >> id >> width >> size;
        if(!cin || width<1 || size<0)throw runtime_error("invalid constraints");
        must.resize(size);
        for(auto& g:must){
            int n;
            cin >> n;
            if(!cin || n<1 || n>width)throw runtime_error("invalid test count");
            g.left.resize(n);
            g.right.resize(n);
            for(auto* tests:{&g.left,&g.right})for(auto& p:*tests){
                cin >> p.a >> p.b;
                if(!cin || p.a<0 || p.b<0 || p.a>=width || p.b>=width || p.a==p.b)
                    throw runtime_error("invalid comparison");
            }
        }
    }
    bool ok(const char* s) const {
        for(auto& g:must)if(!g.ok(s))return false;
        return true;
    }
    void check(int doc,const string& s) const {
        int n=int(s.size())-width+1;
        if(n<=0)return;
        int count=0,first=-1,last=-1;
        if(must.empty()){
            count=n;first=0;last=n-1;
        }else{
            auto u=must.front().left.front(), v=must.front().right.front();
            const char* data=s.data();
            // Only skip a start if both alternatives of the first group fail.
            for(int i=0;i<n;++i){
                const char* t=data+i;
                if(t[u.a]!=t[u.b] && t[v.a]!=t[v.b])continue;
                if(!ok(t))continue;
                if(count==0)first=i;
                last=i;
                ++count;
            }
        }
        cout << id << ' ' << doc << ' ' << n << ' ' << count << ' '
             << first << ' ' << last << '\n';
    }
};

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if(!(cin>>n) || n<1)return 1;
    vector<Mask> masks(n);
    for(auto& m:masks)m.read();
    string s;
    int id;
    while(cin>>id>>s){
        for(auto& m:masks)m.check(id,s);
        cout.flush();
    }
}
