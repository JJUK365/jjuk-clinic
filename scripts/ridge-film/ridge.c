// 산과 대나무 능선: 세 겹(산, 가운데 능선, 앞 능선)을 저마다 바람에 흔들어 겹치고, 겹 사이에 옅은 안개를 넣는다. 화면은 16비트로 쌓는다
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libridge.so ridge.c -lm
#include <stdint.h>
#include <stddef.h>
typedef uint16_t u16;typedef const float*F;
enum{B=128};
static inline void lin(F g,int gw,int step,int y,int xs,int n,float*o){float v=(float)y/step;int iy=(int)v;float fy=v-iy;F a=g+(size_t)iy*gw,b=a+gw;
  for(int i=0;i<n;i++){int x=xs+i,ix=x/step;float fx=(float)(x-ix*step)/step;o[i]=(a[ix]*(1-fx)+a[ix+1]*fx)*(1-fy)+(b[ix]*(1-fx)+b[ix+1]*fx)*fy;}}
// 두 배 크기 판에서 가져온다. ch 3 또는 4(앞의 세 값은 불투명도를 곱해 둔 색)
static inline void grab(const uint8_t*s,int sw,int sh,int ch,int y,int xs,int n,const float*dx,const float*dy,float mx,float my,float r[4][B]){
  for(int i=0;i<n;i++){float sx=(xs+i+.5f-dx[i]+mx)*2-.5f,sy=(y+.5f-dy[i]+my)*2-.5f;
    sx=sx<0?0:sx>sw-1.01f?sw-1.01f:sx;sy=sy<0?0:sy>sh-1.01f?sh-1.01f:sy;int jx=(int)sx,jy=(int)sy;float ax=sx-jx,ay=sy-jy;const uint8_t*p=s+((size_t)jy*sw+jx)*ch,*q=p+(size_t)sw*ch;
    float w0=(1-ax)*(1-ay),w1=ax*(1-ay),w2=(1-ax)*ay,w3=ax*ay;for(int c=0;c<ch;c++)r[c][i]=p[c]*w0+p[c+ch]*w1+q[c]*w2+q[c+ch]*w3;}}
// D: 겹마다 변위 x,y (6장), GN: 겹마다 밝기(3장), M: 겹 위에 끼는 안개의 짙기(3장), MC: 안개 색(3장), VG: 가장자리 밝기
void ridge16(const uint8_t*bg,const uint8_t*md,const uint8_t*nr,int sw,int sh,u16*dst,int w,int h,F D,F GN,F M,F MC,F VG,int gw,int gh,int step,float mx,float my){
  size_t N=(size_t)gw*gh;
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++){u16*d=dst+(size_t)y*w*3;
    for(int xs=0;xs<w;xs+=B){int n=w-xs<B?w-xs:B;float dx[B],dy[B],g[B],f[3][B],mc[3][B],R[4][B],Q[4][B],P[4][B],o[3][B],vg[B];
      for(int k=0;k<3;k++)lin(M+N*k,gw,step,y,xs,n,f[k]);
      for(int k=0;k<3;k++)lin(MC+N*k,gw,step,y,xs,n,mc[k]);
      lin(VG,gw,step,y,xs,n,vg);
      lin(D+N*4,gw,step,y,xs,n,dx);lin(D+N*5,gw,step,y,xs,n,dy);grab(nr,sw,sh,4,y,xs,n,dx,dy,mx,my,R);lin(GN+N*2,gw,step,y,xs,n,g);
      float lo=255;for(int i=0;i<n;i++){lo=R[3][i]<lo?R[3][i]:lo;for(int c=0;c<3;c++)R[c][i]*=g[i];}
      if(lo<254.5f){
        lin(D+N*2,gw,step,y,xs,n,dx);lin(D+N*3,gw,step,y,xs,n,dy);grab(md,sw,sh,4,y,xs,n,dx,dy,mx,my,Q);lin(GN+N,gw,step,y,xs,n,g);
        float l2=255;for(int i=0;i<n;i++){l2=Q[3][i]<l2?Q[3][i]:l2;for(int c=0;c<3;c++)Q[c][i]*=g[i];}
        if(l2<254.5f){lin(D,gw,step,y,xs,n,dx);lin(D+N,gw,step,y,xs,n,dy);grab(bg,sw,sh,3,y,xs,n,dx,dy,mx,my,P);lin(GN,gw,step,y,xs,n,g);
          for(int c=0;c<3;c++)for(int i=0;i<n;i++){float t=P[c][i]*g[i];t+=(mc[c][i]-t)*f[0][i];o[c][i]=t*(1-Q[3][i]*(1.f/255))+Q[c][i];}}
        else for(int c=0;c<3;c++)for(int i=0;i<n;i++)o[c][i]=Q[c][i];
        for(int c=0;c<3;c++)for(int i=0;i<n;i++){float t=o[c][i];t+=(mc[c][i]-t)*f[1][i];o[c][i]=t*(1-R[3][i]*(1.f/255))+R[c][i];}}
      else for(int c=0;c<3;c++)for(int i=0;i<n;i++)o[c][i]=R[c][i];
      for(int c=0;c<3;c++)for(int i=0;i<n;i++){float t=o[c][i];t=(t+(mc[c][i]-t)*f[2][i])*vg[i]*257.f;d[(xs+i)*3+2-c]=(u16)(t<0?0:t>65535?65535:t);}}}
}
