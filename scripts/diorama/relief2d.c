// 그림 지도의 땅: 그림자, 비스듬히 본 높이, 단계 색.   gcc -O3 -march=native -ffast-math -shared -fPIC relief2d.c -o relief2d.so -lm
#include <math.h>
#include <string.h>
// z: 높이(화소). 해는 (sx,sy)쪽(화면 좌표, 아래가 +)에서 비춘다. out: 0 빛, 1 틈 그늘. q_: 한 눈금의 화소 수
void lit(const float*z,int w,int h,float sx,float sy,float sz,int n,int q_,float*out){
  float L=sqrtf(sx*sx+sy*sy+sz*sz);sx/=L;sy/=L;sz/=L;float m=sqrtf(sx*sx+sy*sy),ux=sx/m,uy=sy/m,t=sz/m;
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    long i=(long)y*w+x;int a=x?x-1:0,b=x<w-1?x+1:x,c=y?y-1:0,d=y<h-1?y+1:y;
    float gx=(z[(long)y*w+b]-z[(long)y*w+a])/(b-a),gy=(z[(long)d*w+x]-z[(long)c*w+x])/(d-c),q=1/sqrtf(gx*gx+gy*gy+1);
    float nl=(-gx*sx-gy*sy+sz)*q,sh=1;
    if(nl>0)for(int k=2;k<n;k+=1+k/8){int X=x+(int)(ux*k),Y=y+(int)(uy*k);if(X<0||Y<0||X>=w||Y>=h)break;float o=z[(long)Y*w+X]-(z[i]+t*k);if(o>0){float s=1-o*.55f;if(s<sh){sh=s;if(s<=0){sh=0;break;}}}}
    out[i*2]=nl>0?nl*sh:0;
    float oc=0;int cnt=0;for(int r=3*q_;r<=12*q_;r+=9*q_)for(int g=0;g<8;g++){float an=g*.785398f;int X=x+(int)(r*cosf(an)),Y=y+(int)(r*sinf(an));if(X<0||Y<0||X>=w||Y>=h)continue;float e=(z[(long)Y*w+X]-z[i])/r;oc+=e>0?(e>1?1:e):0;cnt++;}
    out[i*2+1]=1-.75f*oc/(cnt?cnt:1);
  }
}
// 앞(아래)에서 뒤로 가며 높이만큼 위로 올려 그린다. 앞산이 뒷산을 가린다. src: 채널 c개
void lean(const float*z,const float*src,int c,int w,int h,float k,float*dst,short*row){
  for(int x=0;x<w;x++){int top=h;
    for(int y=h-1;y>=0;y--){int t=(int)floorf(y-z[(long)y*w+x]*k+.5f);if(t<0)t=0;
      for(int r=top-1;r>=t;r--){memcpy(dst+((long)r*w+x)*c,src+((long)y*w+x)*c,4*c);row[(long)r*w+x]=y;}
      if(t<top)top=t;}
    for(int r=top-1;r>=0;r--){memcpy(dst+((long)r*w+x)*c,src+x*c,4*c);row[(long)r*w+x]=0;}}
}
