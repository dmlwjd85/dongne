// 깊이판으로 물체가 보이는 자리를 센다. gcc -O3 -march=native -ffast-math -shared -fPIC fast.c -o fast.so
#include <math.h>
#include <stdint.h>
#include <stddef.h>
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
// 깊이판에 물체 번호와 삼각형 번호, 그 안의 자리를 함께 남긴다. dots.py가 부품과 색, 면의 방향을 되찾을 때 쓴다.
void gbuf(const float*v,const int32_t*t,int n,int32_t id,int32_t base,float*z,int32_t*o,int32_t*f,float*bu,float*bs,int w,int h){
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
      if(e>z[k]){z[k]=e;o[k]=id;f[k]=base+i;bu[k]=u;bs[k]=s;}
    }
  }
}
// k×k 화소를 도트 하나로 줄인다. 가장 많이 보이는 부품의 화소만 평균해 색이 이웃과 섞이지 않게 한다.
void vote(const int64_t*key,const float*a,int ch,int k,int W,int H,int64_t*okey,float*oa,float*cover){
  int n=k*k,F=W*k;
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    int64_t best=-1;int most=0;
    for(int i=0;i<n;i++){
      int64_t q=key[(y*k+i/k)*(size_t)F+x*k+i%k];int c=0;
      for(int j=0;j<n;j++)c+=key[(y*k+j/k)*(size_t)F+x*k+j%k]==q;
      if(c>most||(c==most&&q>best&&best<0)){most=c;best=q;}
    }
    float*o=oa+(size_t)(y*W+x)*ch;for(int c=0;c<ch;c++)o[c]=0;
    for(int i=0;i<n;i++){
      size_t p=(y*k+i/k)*(size_t)F+x*k+i%k;
      if(key[p]==best)for(int c=0;c<ch;c++)o[c]+=a[p*ch+c];
    }
    for(int c=0;c<ch;c++)o[c]/=most;
    okey[y*W+x]=best;cover[y*W+x]=(float)most/n;
  }
}

// 판에서 바로 빛을 셈한다. 해 그림자는 화면의 깊이를 따라 해 쪽으로 걸어가며 찾고, 구석 그늘은 둘레의 높이를 견주어 찾는다.
// key 화소마다 물체(-1 빈 곳), z 눈에 가까운 정도, n 방향(세 값), P 한 눈금의 화소, sun 해 방향(판 위 좌표), se·ce 눈높이의 사인·코사인
// out 화소마다 [해, 구석, 반짝임]
void light(const long long *key, const float *z, const float *n, int w, int h, float P, const float *sun, float se, float ce, float *out){
    const float dirs[8][2]={{1,0},{.707f,.707f},{0,1},{-.707f,.707f},{-1,0},{-.707f,-.707f},{0,-1},{.707f,-.707f}};
    const float rad[5]={.10f,.24f,.50f,.95f,1.7f};
    float eye[3]={0,-ce,se}, hv[3], hl=0;
    for(int c=0;c<3;c++){hv[c]=sun[c]+eye[c]; hl+=hv[c]*hv[c];}
    hl=1/sqrtf(hl); for(int c=0;c<3;c++)hv[c]*=hl;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        long i=(long)y*w+x; float *o=out+3*i;
        if(key[i]<0){o[0]=o[1]=1;o[2]=0;continue;}
        float N[3]={n[3*i],n[3*i+1],n[3*i+2]};
        if(N[1]*eye[1]+N[2]*eye[2]<0){N[0]=-N[0];N[1]=-N[1];N[2]=-N[2];}      // 보이는 면은 늘 눈을 본다
        float nl=N[0]*sun[0]+N[1]*sun[1]+N[2]*sun[2];
        unsigned r=(unsigned)(x*73856093u^y*19349663u); r^=r>>13; r*=1274126177u; r^=r>>16;
        float j1=(r&1023)/1023.f-.5f, j2=((r>>10)&1023)/1023.f-.5f, j3=((r>>20)&1023)/1023.f;
        float lit=0;
        if(nl>0){
            float s0=sun[0]+j1*.13f, s1=sun[1]+j2*.13f, s2=sun[2];
            float sx=s0*P, sy=-(s1*se+s2*ce)*P, sz=-s1*ce+s2*se;
            lit=1;
            float t=.05f+.05f*j3;
            for(int k=0;k<44;k++){
                int px=(int)(x+sx*t+.5f), py=(int)(y+sy*t+.5f);
                if(px<0||py<0||px>=w||py>=h)break;
                long q=(long)py*w+px;
                float g=z[q]-(z[i]+sz*t);
                if(key[q]>=0 && g>.05f+.03f*t && g<2.4f+.5f*t){lit=0;break;}
                t*=1.115f; t+=.012f;
                if(t>8.f)break;
            }
        }
        float occ=0,wt=0; float a=j3*.785f, ca=cosf(a), sa=sinf(a);
        for(int d=0;d<8;d++)for(int k=0;k<5;k++){
            float ux=dirs[d][0]*ca-dirs[d][1]*sa, uy=dirs[d][0]*sa+dirs[d][1]*ca;
            float R=rad[k];
            int px=(int)(x+ux*R*P+.5f), py=(int)(y+uy*R*P+.5f);
            wt+=1;
            if(px<0||py<0||px>=w||py>=h)continue;
            long q=(long)py*w+px;
            if(key[q]<0)continue;
            float dz=z[q]-z[i];
            // 화면 차이를 판 위 방향으로 되돌린다: 가로 x, 화면 위 = (y*se+z*ce), 눈쪽 = (-y*ce+z*se)
            float up=-uy*R;
            float v0=ux*R, v1=up*se-dz*ce, v2=up*ce+dz*se;
            float L=sqrtf(v0*v0+v1*v1+v2*v2)+1e-4f;
            float c=(v0*N[0]+v1*N[1]+v2*N[2])/L-.12f;
            if(c>0)occ+=c*1.9f/(1+L*L*.22f);
        }
        o[0]=lit*(nl>0?nl:0);
        o[1]=1-occ/wt; if(o[1]<0)o[1]=0;
        float s=N[0]*hv[0]+N[1]*hv[1]+N[2]*hv[2];
        o[2]=(s>0&&lit>0)?powf(s,46.f)*lit:0;
    }
}
