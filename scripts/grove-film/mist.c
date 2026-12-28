// 안개 장면: 층마다 깊이에 맞춰 안개를 섞는다. 옅은 그러데이션이 끊겨 보이지 않도록 화면은 16비트로 쌓는다.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o libmist.so mist.c -lm
#include <stdint.h>
#include <math.h>
#include <stddef.h>
typedef uint16_t u16;
static inline float g1(const float*g,int gw,float fx,int iy,float fy,int ix){const float*a=g+iy*gw+ix,*b=a+gw;return (a[0]*(1-fx)+a[1]*fx)*(1-fy)+(b[0]*(1-fx)+b[1]*fx)*fy;}
static inline void g3(const float*g,int gw,float fx,int iy,float fy,int ix,float*o){const float*a=g+(iy*gw+ix)*3,*b=a+gw*3;
  for(int c=0;c<3;c++)o[c]=(a[c]*(1-fx)+a[c+3]*fx)*(1-fy)+(b[c]*(1-fx)+b[c+3]*fx)*fy;}
// 배경: 변위 → 빛 흔들림 → 안개
void bg16(const uint8_t*src,int sw,int sh,u16*dst,int w,int h,const float*gx,const float*gy,const float*gl,const float*gh,const float*gm,int gw,int step,float x0,float y0){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++){float v=(float)y/step;int iy=(int)v;float fy=v-iy;u16*d=dst+(size_t)y*w*3;
    for(int x=0;x<w;x++){float u=(float)x/step;int ix=(int)u;float fx=u-ix;
      float sx=(x+.5f-g1(gx,gw,fx,iy,fy,ix)+x0)*2-.5f,sy=(y+.5f-g1(gy,gw,fx,iy,fy,ix)+y0)*2-.5f;
      if(sx<0)sx=0;if(sx>sw-1.01f)sx=sw-1.01f;if(sy<0)sy=0;if(sy>sh-1.01f)sy=sh-1.01f;
      int jx=(int)sx,jy=(int)sy;float ax=sx-jx,ay=sy-jy;const uint8_t*p=src+((size_t)jy*sw+jx)*3,*q=p+(size_t)sw*3;
      float l=g1(gl,gw,fx,iy,fy,ix),k=g1(gh,gw,fx,iy,fy,ix),m[3];g3(gm,gw,fx,iy,fy,ix,m);
      for(int c=0;c<3;c++){float t=((p[c]*(1-ax)+p[c+3]*ax)*(1-ay)+(q[c]*(1-ax)+q[c+3]*ax)*ay)*l;t+=(m[c]-t)*k;d[x*3+c]=(u16)(t<0?0:t>255?65280:t*256);}}}
}
// 줄기: 줄마다 옆으로 shift, 안개는 hs*H 만큼. wr 이 1인 줄은 뒤 숲과 똑같이 잠긴다(화면 안에서 시작하는 줄기 끝)
void sprite16(const uint8_t*s,int sw,int sh,int sy0,float sx0,const float*shift,u16*dst,int w,int h,const float*gh,const float*gb,const float*gm,int gw,int step,float hs,const float*wr){
  #pragma omp parallel for schedule(static)
  for(int r=0;r<sh;r++){int y=sy0+r;if(y<0||y>=h)continue;const uint8_t*p=s+(size_t)r*sw*4;u16*d=dst+(size_t)y*w*3;
    float v=(float)y/step;int iy=(int)v;float fy=v-iy;
    float off=(.5f-shift[r])*2-.5f-sx0;int xa=(int)ceilf(-off/2),xb=(int)floorf((sw-1.01f-off)/2);if(xa<0)xa=0;if(xb>w-1)xb=w-1;if(off+2*xa<0)xa++;
    for(int x=xa;x<=xb;x++){float u=off+2*x;int i=(int)u;float a=u-i;const uint8_t*q=p+i*4;float al=(q[3]*(1-a)+q[7]*a)/255.f;if(al<=.002f)continue;
      float t=(float)x/step;int ix=(int)t;float fx=t-ix;float k=g1(gh,gw,fx,iy,fy,ix)*hs*(1-wr[r])+g1(gb,gw,fx,iy,fy,ix)*wr[r],m[3];if(k>.95f)k=.95f;if(k<0)k=0;g3(gm,gw,fx,iy,fy,ix,m);
      for(int c=0;c<3;c++){float e=q[c]*(1-a)+q[c+4]*a;e=e*(1-k)+m[c]*al*k;float o=e*256+d[x*3+c]*(1-al);d[x*3+c]=(u16)(o>65280?65280:o);}}}
}
// 맨 앞 옅은 안개와 가장자리 어둡기, 16비트 RGB로 내보내기
void finish16(u16*d,int w,int h,const float*gh,const float*gm,const float*gv,int gw,int step){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++){float v=(float)y/step;int iy=(int)v;float fy=v-iy;u16*p=d+(size_t)y*w*3;
    for(int x=0;x<w;x++){float u=(float)x/step;int ix=(int)u;float fx=u-ix;float k=g1(gh,gw,fx,iy,fy,ix),e=g1(gv,gw,fx,iy,fy,ix)*1.00392f,m[3];g3(gm,gw,fx,iy,fy,ix,m);
      for(int c=0;c<3;c++){float t=p[x*3+c];t=(t+(m[c]*256-t)*k)*e;p[x*3+c]=(u16)(t<0?0:t>65535?65535:t);}}}
}
