// 표고에서 물길을 찾는다. 웅덩이를 메우며 바다에서 거슬러 오르고(우선순위 채움), 물이 모이는 넓이를 센다.
#include <stdlib.h>
#include <string.h>
typedef struct{float h;int i;}N;
static N*H;static long n;
static void push(float h,int i){long k=n++;while(k){long p=(k-1)/2;if(H[p].h<=h)break;H[k]=H[p];k=p;}H[k].h=h;H[k].i=i;}
static N pop(){N r=H[0],l=H[--n];long k=0;for(;;){long c=2*k+1;if(c>=n)break;if(c+1<n&&H[c+1].h<H[c].h)c++;if(H[c].h>=l.h)break;H[k]=H[c];k=c;}H[k]=l;return r;}
void flow(const float*z,const unsigned char*land,int w,int h,float*acc){
  long T=(long)w*h;H=malloc(sizeof(N)*T);n=0;int*ord=malloc(4*T);int*par=malloc(4*T);unsigned char*s=calloc(T,1);long m=0;
  for(long i=0;i<T;i++){acc[i]=1;par[i]=-1;int x=i%w,y=i/w;if(!land[i]||!x||!y||x==w-1||y==h-1){push(land[i]?z[i]:-50,i);s[i]=1;}}
  while(n){N q=pop();ord[m++]=q.i;int x=q.i%w,y=q.i/w;
    for(int dy=-1;dy<2;dy++)for(int dx=-1;dx<2;dx++){int a=x+dx,b=y+dy;if((!dx&&!dy)||a<0||b<0||a>=w||b>=h)continue;long j=(long)b*w+a;if(s[j])continue;s[j]=1;par[j]=q.i;float e=z[j];if(e<=q.h)e=q.h+1e-3f;push(e,j);}}
  for(long k=m-1;k>=0;k--){int i=ord[k];if(par[i]>=0&&land[i])acc[par[i]]+=acc[i];}
  free(H);free(ord);free(par);free(s);
}
