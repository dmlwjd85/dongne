// 깊이판으로 물체가 보이는 자리를 센다. gcc -O3 -march=native -ffast-math -shared -fPIC fast.c -o fast.so
#include <math.h>
#include <stdint.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
void raster(const float*v,const int32_t*t,int n,uint8_t id,float*z,uint8_t*m,int w,int h){
  for(int i=0;i<n;i++){
    const float*a=v+3*t[3*i],*b=v+3*t[3*i+1],*c=v+3*t[3*i+2];
    float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabsf(d)<1e-9f)continue;
    int x0=(int)mx(0,floorf(mn(a[0],mn(b[0],c[0])))),x1=(int)mn(w-1,ceilf(mx(a[0],mx(b[0],c[0]))));
    int y0=(int)mx(0,floorf(mn(a[1],mn(b[1],c[1])))),y1=(int)mn(h-1,ceilf(mx(a[1],mx(b[1],c[1]))));
    float q=1/d;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
      float px=x+.5f,py=y+.5f;
      float u=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))*q, s=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))*q;
      if(u<-1e-4f||s<-1e-4f||u+s>1.0001f)continue;
      float e=a[2]+u*(b[2]-a[2])+s*(c[2]-a[2]); int k=y*w+x;
      if(e>z[k]){z[k]=e;m[k]=id;}
    }
  }
}
