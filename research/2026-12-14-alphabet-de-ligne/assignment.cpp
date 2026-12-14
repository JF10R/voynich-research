// One small, offline process. Read pairs of nonnegative count matrices.
// Integer certificates for the all-moved relaxation, heuristic assignments for calibration.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <cstdint>
using namespace std;
using V=vector<long long>;
using M=vector<V>;
using P=vector<int>;
const long long DROP=-1000000000000LL;

struct Matching {
    V a,b;
    P perm;
    long long weight=0;
    Matching(const M& w) {
        int n=(int)w.size();
        V u(n+1),v(n+1),m(n+1);
        P p(n+1),way(n+1),visited(n+1);
        for(int i=1;i<=n;i++){
            p[0]=i;
            fill(m.begin(),m.end(),-10*DROP);
            fill(visited.begin(),visited.end(),0);
            int j=0;
            do{
                visited[j]=1;
                int h=p[j],t=0;
                long long d=-10*DROP;
                for(int k=1;k<=n;k++) if(!visited[k]){
                    auto x=-w[h-1][k-1]-u[h]-v[k];
                    if(x<m[k]){m[k]=x;way[k]=j;}
                    if(m[k]<d){d=m[k];t=k;}
                }
                for(int k=0;k<=n;k++){
                    if(visited[k]){u[p[k]]+=d;v[k]-=d;}
                    else m[k]-=d;
                }
                j=t;
            }while(p[j]);
            do{int t=way[j];p[j]=p[t];j=t;}while(j);
        }
        perm.resize(n); a.resize(n);b.resize(n);
        for(int j=1;j<=n;j++){
            perm[p[j]-1]=j-1;
            a[j-1]=-u[j];b[j-1]=-v[j];
            weight+=w[p[j]-1][j-1];
        }
        assert(weight==v[0]);
        for(int i=0;i<n;i++) for(int j=0;j<n;j++) assert(a[i]+b[j]>=w[i][j]);
    }
};

template <typename T> void emit(const T& data) {
    cout<<"[";
    for(int i=0;i<(int)data.size();i++) cout<<(i?",":"")<<data[i];
    cout<<"]";
}
void dual(const Matching& m) {
    cout<<"[";emit(m.perm);cout<<",";emit(m.a);cout<<",";emit(m.b);cout<<"]";
}
void proof(const M& a,const M& b,bool cert) {
    int n=a.size();
    M w(n,V(n,DROP)),aux(n-1,V(n-1));
    if(cert)cout<<",\"local\":[";
    int count=0;
    for(int i=0;i<n;i++)for(int k=0;k<n;k++)if(i!=k){
        for(int j=0;j<n;j++)if(j!=i)for(int h=0;h<n;h++)if(h!=k){
            aux[j-(j>i)][h-(h>k)]= j==h ? DROP : a[i][j]*b[k][h]+a[j][i]*b[h][k];
        }
        Matching m(aux);
        if(cert){if(count++)cout<<",";dual(m);}
        w[i][k]=m.weight+2*a[i][i]*b[k][k];
    }
    if(cert)cout<<"]";
    Matching outer(w);
    if(cert){cout<<",\"outer\":";dual(outer);}
    cout<<",\"upper\":"<<outer.weight/2;
}

long long score(const M& a,const M& b,const P& p) {
    long long ans=0;
    int n=p.size();
    for(int i=0;i<n;i++)for(int j=0;j<n;j++) ans+=a[i][j]*b[p[i]][p[j]];
    return ans;
}

long long change(const M& a,const M& b,const P& p,int i,int j){
    int u=p[i],v=p[j],n=p.size();
    long long cost=(a[i][i]-a[j][j])*(b[v][v]-b[u][u])+(a[i][j]-a[j][i])*(b[v][u]-b[u][v]);
    for(int t=0;t<n;t++) if(t!=i && t!=j){
        int k=p[t];
        cost+=(a[i][t]-a[j][t])*(b[v][k]-b[u][k]);
        cost+=(a[t][i]-a[t][j])*(b[k][v]-b[k][u]);
    }
    return cost;
}
M prepare(M v) {
    // Square root bigram overlap. No labels or text model.
    for(auto& r:v)for(auto& x:r)x=llround(sqrt(double(x))*1000.);
    return v;
}
M profiles(const M& a) {
    int n=a.size();M out(n,V(2*n));
    for(int i=0;i<n;i++){
        for(int j=0;j<n;j++){out[i][j]=a[i][j];out[i][j+n]=a[j][i];}
        sort(out[i].begin(),out[i].begin()+n);
        sort(out[i].begin()+n,out[i].end());
    }
    return out;
}
long long overlap(const V& a,const V& b){return inner_product(a.begin(),a.end(),b.begin(),0LL);}
P reader(const M& raw,const M& raw2,bool moved,unsigned seed){
    M a=prepare(raw),b=prepare(raw2);
    M x=profiles(a),y=profiles(b);
    int n=a.size();
    M weights(n,V(n));
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)weights[i][j]=moved&&i==j?DROP:overlap(x[i],y[j]);
    P base=Matching(weights).perm, best=base;
    mt19937 r(seed);
    long long value=score(a,b,base);
    for(int h=0;h<18;h++){
        P p=(h%2?best:base);
        for(int z=0;z<(h?2+h%11:0);z++){
            int i=r()%n,j=r()%n;
            if(i==j || (moved&&(p[i]==j||p[j]==i)))continue;
            swap(p[i],p[j]);
        }
        long long current=score(a,b,p);
        while(true) {
            long long add=0;int l=-1,k=-1;
            for(int i=0;i<n;i++) for(int j=0;j<i;j++) {
                if(moved&&(p[j]==i||p[i]==j))continue;
                auto d=change(a,b,p,i,j);
                if(d>add) {l=i;k=j;add=d;}
            }
            if(!add)break;
            swap(p[l],p[k]);
            current+=add;
        }
        assert(current==score(a,b,p));
        if(current>value) {best=p;value=current;}
    }
    return best;
}
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    int n,mode,seed;
    while(cin>>n>>mode>>seed){
        assert(3<=n&&n<=48&&mode>=1&&mode<8);
        M a(n,V(n)),b(n,V(n));
        for(M* z:{&a,&b}){
            long long total=0;
            for(auto& r:*z)for(auto& x:r){cin>>x;assert(cin&&x>=0);total+=x;}
            assert(total<=50000);
        }
        P id(n);iota(id.begin(),id.end(),0);
        cout<<"{\"identity\":"<<score(a,b,id);
        if(mode&1)proof(a,b,mode&4);
        if(mode&2){
            cout<<",\"free\":";emit(reader(a,b,false,seed));
            cout<<",\"moved\":";emit(reader(a,b,true,seed));
        }
        cout<<"}"<<endl;
    }
}
