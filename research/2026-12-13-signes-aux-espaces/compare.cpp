// Exact counts over all placements. Only integer operations and in-range 16-bit partial sums.
// A packet break is removed once. No change is inferred across that break.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
struct Layout {
    int id{}, n{}, eligible{};
    vector<int> which;
    bool subtract{};
    vector<int> gates;
    void parse() {
        int k, m;
        cin >> id >> k >> m;
        if(k<1 || m<1) throw runtime_error("layout too small");
        vector<int> marked, gap;
        for(int i=0;i<k;++i){
            int u;
            cin >> u;
            if(u<1 || u>32000 || n>32000-u) throw runtime_error("layout overflow");
            if(i) gap.push_back(n-1);
            for(int j=0;j+1<u;++j)marked.push_back(n+j);
            n+=u;
        }
        eligible=int(marked.size());
        subtract=gap.size()<marked.size();
        which=subtract?gap:marked;
        gates.resize(m);
        for(int& limit:gates){
            cin >> limit;
            if(limit<0 || limit>eligible)throw runtime_error("bad gate");
        }
    }
};

void compute(const Layout& l, int book, const vector<uint8_t>& change, const vector<int>& prefix){
    int available=int(change.size())+1;
    if(l.n>available)return;
    const int sz=available-l.n+1;
    vector<int> histogram(l.eligible+1), separate(l.eligible+1);
    int min_all=l.n, max_all=-1, best=-1, min_sep=l.n, best_sep=-1;
    int unbroken=l.n;
    // Inner loop sees short contiguous slices of the same book.
    constexpr int TILE=4096;
    vector<uint16_t> sum(TILE);
    for(int start=0;start<sz;start+=TILE){
        int len=min(TILE,sz-start);
        fill(sum.begin(),sum.begin()+len,0);
        for(int off:l.which){
            const auto* v=change.data()+start+off;
            for(int i=0;i<len;++i)sum[i]+=v[i];
        }
        for(int i=0;i<len;++i){
            int pos=start+i;
            int full=prefix[pos+l.n-1]-prefix[pos];
            int j=l.subtract?(full-sum[i]):sum[i];
            unbroken=min(unbroken,full);
            if(j<0 || j>l.eligible)throw runtime_error("bad count");
            ++histogram[j];
            if(j<min_all){min_all=j; best=pos;}
            max_all=max(max_all,j);
            if(pos%l.n==0){
                ++separate[j];
                if(j<min_sep){min_sep=j;best_sep=pos;}
            }
        }
    }
    partial_sum(histogram.begin(),histogram.end(),histogram.begin());
    partial_sum(separate.begin(),separate.end(),separate.begin());
    if(histogram.back()!=sz || separate.back()!=available/l.n) throw runtime_error("placement count");
    cout << l.id << ' ' << book << ' ' << sz << ' ' << min_all << ' ' << best << ' ' << max_all
         << ' ' << available/l.n << ' ' << min_sep << ' ' << best_sep << ' ' << unbroken;
    for(int gate:l.gates) cout << ' ' << histogram[gate] << ' ' << separate[gate];
    cout << '\n';
}

int main(){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if(!(cin>>n) || n<1)return 1;
    vector<Layout> layouts(n);
    for(auto& l:layouts)l.parse();
    int id;
    string s;
    const string vowels="aeiou";
    while(cin>>id>>s){
        vector<uint8_t> transitions(s.size()-1);
        vector<int> prefix(s.size());
        for(size_t i=0;i+1<s.size();++i){
            transitions[i]=(vowels.find(s[i])!=string::npos)!=(vowels.find(s[i+1])!=string::npos);
            prefix[i+1]=prefix[i]+transitions[i];
        }
        for(auto& l:layouts)compute(l,id,transitions,prefix);
        cout.flush();
    }
}
