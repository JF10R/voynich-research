// Smith-Waterman with affine gap costs. Input integer sign IDs only.
#include <algorithm>
#include <array>
#include <cassert>
using std::max;

static int best(int n, const int* a, const int* b) {
    assert(n>0 && n<256);
    std::array<int,256> row{}, down{};
    std::fill(down.begin(),down.end(),-100000);
    int result=0;
    for(int i=0;i<n;i++){
        int diagonal=0,right=-100000;
        for(int j=1;j<=n;j++){
            int old=row[j];
            down[j]=max(down[j]-2,old-6);
            right=max(right-2,row[j-1]-6);
            row[j]=max(0,max(diagonal+(a[i]==b[j-1]?5:-1),max(right,down[j])));
            result=max(result,row[j]);
            diagonal=old;
        }
    }
    return result;
}

extern "C" {
void matrix(int m, int n, const int* seq, int* out){
    for(int i=0;i<m;i++)for(int j=i+1;j<m;j++)
        out[i*m+j]=out[j*m+i]=best(n,seq+i*n,seq+j*n);
}
void several(int m, int n, const int* x, const int* y, int* out){
    for(int i=0;i<m;i++) out[i]=best(n,x,y+i*n);
}
}
