// 실제에 가까운 빛과 재질을 판(G-buffer)에서 바로 셈한다.
// gcc -O3 -march=native -ffast-math -shared -fPIC real.c -o reallight.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static inline float cl(float a,float lo,float hi){return a<lo?lo:a>hi?hi:a;}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float sst(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static inline uint32_t h3(int x,int y,int z){uint32_t h=(uint32_t)x*0x8da6b343u^(uint32_t)y*0xd8163841u^(uint32_t)z*0xcb1ab31fu;h^=h>>13;h*=0x5bd1e995u;h^=h>>15;return h;}
static inline float hf(int x,int y,int z){return (h3(x,y,z)&0xffffff)*(1.f/16777215.f);}
// 부드러운 값 잡음, 0~1
static float vn(float x,float y,float z){
    float fx=floorf(x),fy=floorf(y),fz=floorf(z); int X=(int)fx,Y=(int)fy,Z=(int)fz; x-=fx;y-=fy;z-=fz;
    x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
    float a=mixf(mixf(hf(X,Y,Z),hf(X+1,Y,Z),x),mixf(hf(X,Y+1,Z),hf(X+1,Y+1,Z),x),y);
    float b=mixf(mixf(hf(X,Y,Z+1),hf(X+1,Y,Z+1),x),mixf(hf(X,Y+1,Z+1),hf(X+1,Y+1,Z+1),x),y);
    return mixf(a,b,z);
}
static inline float fb(float x,float y,float z){return .55f*vn(x,y,z)+.30f*vn(x*2.1f+7,y*2.1f+3,z*2.1f+5)+.15f*vn(x*4.3f+1,y*4.3f+9,z*4.3f+2);}

// 재질: 거칠기, 정면 반사, 금속, 속살 비침, 울퉁불퉁함
enum {RESIN,STONE,WOOD,LEAF,WATER,GLASS,SNOW,TILE,STRAW,GOLD,BRONZE,GRASS,SOIL,PAVE,SKIN,CLOTH,GLOW,GLAZE,BEAD,HAIR,IRON,PLASTER,GRANITE,FUR,NK};
static const float MAT[NK][5]={
    {.46f,.045f,0,.10f,.10f},{.86f,.035f,0,0,.42f},{.62f,.040f,0,0,.30f},{.66f,.035f,0,.42f,.60f},{.07f,.060f,0,0,.0f},{.06f,.090f,0,0,.0f},
    {.80f,.030f,0,.45f,.18f},{.50f,.050f,0,0,.20f},{.88f,.030f,0,.10f,.75f},{.24f,.0f,1.f,0,.10f},{.40f,.0f,.85f,0,.22f},
    {.85f,.030f,0,.25f,.85f},{.94f,.025f,0,0,.55f},{.80f,.035f,0,0,.30f},{.52f,.030f,0,.55f,.04f},{.90f,.025f,0,.16f,.22f},
    {.50f,.040f,0,0,0},{.24f,.055f,0,.05f,.05f},{.08f,.080f,0,0,0},{.42f,.050f,0,.05f,.35f},{.48f,.0f,.70f,0,.35f},{.88f,.030f,0,.05f,.16f},{.74f,.040f,0,.04f,.16f},{.84f,.030f,0,.18f,.34f}};

static inline void envmap(const float*d,float rough,float*o){                    // 둘레 풍경: 하늘, 땅, 왼쪽 위의 밝은 창
    float t=sst(-.25f-.5f*rough,.45f+.5f*rough,d[2]);
    float up=cl(d[2],0,1);
    float sky[3]={mixf(1.02f,.56f,up),mixf(1.0f,.72f,up),mixf(.95f,.98f,up)}, gr[3]={.25f,.215f,.165f};
    for(int c=0;c<3;c++)o[c]=mixf(gr[c],sky[c]*.92f,t);
    float k=d[0]*-.60f+d[1]*-.36f+d[2]*.714f, w=sst(.90f-.25f*rough,.97f+.03f*rough,k)*(1-.75f*rough);
    float k2=d[0]*.78f+d[1]*-.42f+d[2]*.46f, w2=sst(.93f-.2f*rough,.985f,k2)*(1-.75f*rough);
    o[0]+=w*2.6f+w2*.7f;o[1]+=w*2.4f+w2*.75f;o[2]+=w*2.1f+w2*.85f;
}

// out은 sRGB 색. pos는 빚은 자리(기울이기 전)로 되돌리는 3×3 행렬, cx·cy는 판의 원점 화소
void render(const int64_t*key,const float*z,const float*n,const float*tint,const uint8_t*kind,const float*emis,int w,int h,float P,float cx,float cy,
            const float*sun,float se,float ce,const float*inv,int rays,float expo,float*out){
    long N=(long)w*h; float*pw=malloc(N*3*4),*hg=calloc(N,4),*al=malloc(N*3*4),*nn=malloc(N*3*4),*L0=calloc(N*5,4),*L1=calloc(N*5,4); float*rg=malloc(N*4);
    float eye[3]={0,-ce,se};
    // 1. 자리, 결, 바탕색
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        long i=(long)y*w+x; if(key[i]<0)continue; int m=kind[i]<NK?kind[i]:0;
        float u=(x-cx)/P, v=-(y-cy)/P, d=z[i], a=v*se-d*ce, b=v*ce+d*se; float q[3]={u,a,b};
        float*p=pw+3*i; p[0]=u;p[1]=a;p[2]=b;
        float X=inv[0]*q[0]+inv[1]*q[1]+inv[2]*q[2], Y=inv[3]*q[0]+inv[4]*q[1]+inv[5]*q[2], Z=b;
        const float*t=tint+3*i; float r=t[0],g=t[1],c=t[2],H=0,ro=MAT[m][0]; const float*nv=n+3*i;
        float big=fb(X*1.3f+3,Y*1.3f,Z*1.3f), mid=vn(X*6.f,Y*6.f,Z*6.f), fin=vn(X*17.f,Y*17.f,Z*17.f), gra=vn(X*34.f,Y*34.f,Z*34.f);
        float k=1;
        switch(m){
        case STONE:{                                                          // 거친 바위: 희고 검은 알갱이, 빗물 자국, 이끼
            float sp=gra-.5f, st=fb(X*2.6f,Y*2.6f,Z*.55f); k=.90f+.26f*(big-.5f)+.20f*(mid-.5f)+.34f*sp; k*=1-.22f*sst(.55f,.80f,st);
            H=.034f*mid+.018f*fin+.010f*gra; float mo=sst(.56f,.74f,fb(X*1.9f+9,Y*1.9f,Z*1.9f+4))*cl(nv[2]*1.1f-.15f,0,1)*.42f; r=mixf(r*k,.115f,mo);g=mixf(g*k,.150f,mo);c=mixf(c*k,.050f,mo);k=1;break;}
        case GRANITE:{                                                        // 곱게 다듬은 돌: 잔 알갱이와 빗물 자국
            float sp=gra-.5f,st=fb(X*2.4f,Y*2.4f,Z*.5f);k=.94f+.18f*(big-.5f)+.10f*(mid-.5f)+.20f*sp;k*=1-.16f*sst(.56f,.82f,st);H=.020f*fin+.010f*gra;break;}
        case PLASTER: k=.95f+.10f*(big-.5f)+.07f*(fin-.5f);H=.012f*mid+.008f*fin;break;
        case WOOD:{                                                           // 나뭇결
            float ax=fabsf(nv[2])>.6f?X:Z, cr=fabsf(nv[2])>.6f?Y:X+Y; float gr=vn(cr*22.f+1.5f*vn(ax*1.5f,cr*3.f,1),ax*1.6f,3.f), g2=vn(cr*46.f,ax*2.6f,8.f);
            k=.88f+.34f*(gr-.5f)+.20f*(g2-.5f)+.14f*(big-.5f);H=.016f*gr+.008f*g2;break;}
        case LEAF:{                                                           // 잎: 뭉치마다 다른 초록, 잔 잎의 요철
            float a1=vn(X*11.f,Y*11.f,Z*11.f), a2=vn(X*23.f+5,Y*23.f,Z*23.f); k=.72f+.46f*a1+.24f*(a2-.5f); float hue=(big-.5f)*.55f+(a1-.5f)*.25f; r*=1+hue*.9f;c*=1-hue*.6f;H=.085f*a1+.040f*a2;break;}
        case TILE: k=.90f+.30f*(big-.5f)+.22f*(mid-.5f)+.16f*(gra-.5f);H=.010f*mid+.006f*gra;break;
        case STRAW:{ float s1=vn(X*30.f,Y*5.f,Z*5.f),s2=vn(X*46.f+3,Y*8.f,Z*8.f);k=.74f+.34f*s1+.24f*(s2-.5f)+.16f*(big-.5f);H=.040f*s1+.018f*s2;break;}
        case GRASS:{                                                          // 풀밭: 잔디 결과 얼룩
            float s1=vn(X*26.f+2.f*vn(X*3,Y*3,2),Y*11.f,1.f),s2=vn(X*44.f,Y*20.f,5.f),pa=fb(X*.75f+2,Y*.75f,0); k=.70f+.42f*s1+.26f*(s2-.5f)+.30f*(pa-.5f); float hue=(pa-.45f)*.9f+(mid-.5f)*.35f; r*=1+hue*.8f;c*=1-hue*.5f;H=.050f*s1+.026f*s2;break;}
        case SOIL:{ float pe=vn(X*13.f,Y*13.f,2.f); float s=sst(.70f,.80f,pe); k=.88f+.22f*(big-.5f)+.24f*(gra-.5f)+.12f*(fin-.5f)+.16f*s;H=.012f*fin+.010f*gra+.022f*s;break;}
        case PAVE: k=.92f+.20f*(big-.5f)+.16f*(mid-.5f)+.18f*(gra-.5f);H=.010f*mid+.008f*gra;break;
        case FUR: k=.90f+.12f*(big-.5f)+.16f*(fin-.5f)+.18f*(gra-.5f);H=.022f*fin+.012f*gra;break;
        case CLOTH: k=.96f+.10f*(mid-.5f)+.10f*(gra-.5f);H=.006f*gra+.008f*mid;break;
        case SNOW: k=.98f+.06f*(mid-.5f);H=.012f*mid;break;
        case GOLD: k=.94f+.12f*(mid-.5f);H=.006f*mid+.002f*gra;ro+=.10f*(mid-.5f);break;
        case BRONZE:{ float pa=sst(.50f,.74f,fb(X*2.2f,Y*2.2f,Z*1.1f)); r=mixf(r,.16f,pa*.55f);g=mixf(g,.27f,pa*.55f);c=mixf(c,.215f,pa*.55f);k=.90f+.22f*(mid-.5f)+.10f*(gra-.5f);H=.010f*mid+.006f*gra;ro+=.22f*pa;break;}
        case IRON:{ float pa=sst(.52f,.76f,fb(X*2.4f,Y*2.4f,Z*1.3f)); r=mixf(r,.21f,pa*.35f);g=mixf(g,.115f,pa*.35f);c=mixf(c,.070f,pa*.35f);k=.90f+.24f*(mid-.5f)+.16f*(gra-.5f);H=.012f*mid+.008f*gra;ro+=.15f*pa;break;}
        case HAIR: k=.92f+.20f*(fin-.5f);H=.006f*fin;break;
        case GLAZE: k=.95f+.12f*(big-.5f);H=.006f*mid;break;
        case RESIN: k=.95f+.13f*(big-.5f)+.07f*(fin-.5f);H=.005f*mid+.003f*gra;break;
        case WATER: k=.86f+.30f*fb(X*2.2f+1,Y*3.8f,1.f);break;
        default:break;}
        al[3*i]=cl(r*k,0,1);al[3*i+1]=cl(g*k,0,1);al[3*i+2]=cl(c*k,0,1);hg[i]=H*MAT[m][4]*2.f;rg[i]=cl(ro,.05f,1);
    }
    // 2. 결을 따라 면의 방향을 살짝 흔든다
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        long i=(long)y*w+x; float*o=nn+3*i; if(key[i]<0)continue; const float*p0=n+3*i; float a[3]={p0[0],p0[1],p0[2]};
        if(a[1]*eye[1]+a[2]*eye[2]<0){a[0]=-a[0];a[1]=-a[1];a[2]=-a[2];}
        int m=kind[i]<NK?kind[i]:0; long l=i-(x>0),r=i+(x<w-1),u=i-(y>0?w:0),d=i+(y<h-1?w:0);
        if(m==WATER){                                                         // 잔물결
            float X=pw[3*i],Y=pw[3*i+1],e=.05f; float s=1.f;
            #define WV(X,Y) (.50f*vn((X)*2.0f,(Y)*3.6f,1.f)+.30f*vn((X)*4.6f+3,(Y)*8.2f,4.f)+.20f*vn((X)*10.f,(Y)*17.f,7.f))
            float b=WV(X,Y),bx=WV(X+e,Y)-b,by=WV(X,Y+e)-b; a[0]-=bx/e*.17f*s;a[1]-=by/e*.17f*s;
        } else if(key[l]>=0&&key[r]>=0&&key[u]>=0&&key[d]>=0&&key[l]>>14==key[r]>>14&&key[u]>>14==key[d]>>14&&kind[l]==m&&kind[r]==m&&kind[u]==m&&kind[d]==m){
            float S[3],T[3]; for(int c=0;c<3;c++){S[c]=(pw[3*r+c]-pw[3*l+c]);T[c]=(pw[3*d+c]-pw[3*u+c]);}
            float hs=hg[r]-hg[l],ht=hg[d]-hg[u];
            float R1[3]={T[1]*a[2]-T[2]*a[1],T[2]*a[0]-T[0]*a[2],T[0]*a[1]-T[1]*a[0]},R2[3]={a[1]*S[2]-a[2]*S[1],a[2]*S[0]-a[0]*S[2],a[0]*S[1]-a[1]*S[0]};
            float de=S[0]*R1[0]+S[1]*R1[1]+S[2]*R1[2],ad=fabsf(de)+1e-7f,sg=de<0?-1:1;
            float g[3]; float gl=0; for(int c=0;c<3;c++){g[c]=sg*(hs*R1[c]+ht*R2[c])/ad;gl+=g[c]*g[c];}
            gl=sqrtf(gl);float lim=gl>.9f?.9f/gl:1; for(int c=0;c<3;c++)a[c]-=g[c]*lim;
        }
        float q=1/sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]+1e-9f);o[0]=a[0]*q;o[1]=a[1]*q;o[2]=a[2]*q;
    }
    // 3. 해가 드는 자리(부드러운 그림자). 바둑판의 반만 셈하고 나머지는 이웃에서 채운다
    for(int y=0;y<h;y++)for(int x=(y&1);x<w;x+=2){
        long i=(long)y*w+x; if(key[i]<0)continue; const float*a=n+3*i; float nl=a[0]*sun[0]+a[1]*sun[1]+a[2]*sun[2]; if(a[1]*eye[1]+a[2]*eye[2]<0)nl=-nl;
        if(nl<-.35f){L0[5*i]=0;continue;}
        uint32_t s=h3(x,y,17); float acc=0;
        for(int q=0;q<rays;q++){
            float an=6.2832f*((s&1023)/1023.f+q*.618034f), rr=.105f*sqrtf(((s>>10)&1023)/1023.f*.6f+.4f*(q+.5f)/rays), j3=((s>>20)&1023)/1023.f; s=s*1664525u+1013904223u;
            float s0=sun[0]+rr*cosf(an),s1=sun[1]+rr*sinf(an),s2=sun[2]; float sx=s0*P,sy=-(s1*se+s2*ce)*P,sz=-s1*ce+s2*se,t=.030f+.030f*j3; int lit=1;
            for(int k=0;k<46;k++){
                int px=(int)(x+sx*t+.5f),py=(int)(y+sy*t+.5f); if(px<0||py<0||px>=w||py>=h)break; long g=(long)py*w+px; float f=z[g]-(z[i]+sz*t);
                if(key[g]>=0&&f>.030f+.03f*t&&f<2.2f+.5f*t){lit=0;break;}
                t*=1.115f;t+=.010f;if(t>8.f)break;}
            acc+=lit;}
        L0[5*i]=acc/rays;
    }
    #define HALF(FROM,TO) for(int y=0;y<h;y++)for(int x=!(y&1);x<w;x+=2){ long i=(long)y*w+x; if(key[i]<0)continue; const float*a=n+3*i; float W=0,s[5]={0,0,0,0,0}; \
        long nb[4]={x>0?i-1:-1,x<w-1?i+1:-1,y>0?i-w:-1,y<h-1?i+w:-1}; for(int q=0;q<4;q++){ long g=nb[q]; if(g<0||key[g]<0)continue; const float*b=n+3*g; float k=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; k=(k>0?k*k*k*k:0)+1e-3f; if(key[g]!=key[i])k*=.05f; W+=k; for(int c=FROM;c<TO;c++)s[c]+=k*L0[5*g+c]; } \
        for(int c=FROM;c<TO;c++)L0[5*i+c]=W>0?s[c]/W:(c==1?1.f:0.f); }
    HALF(0,1)
    // 4. 구석 그늘과, 둘레 물체에 되비친 빛
    static const float RD[4]={.07f,.20f,.52f,1.25f};
    const float SC[3]={3.05f,2.72f,2.22f};
    for(int y=0;y<h;y++)for(int x=(y&1);x<w;x+=2){
        long i=(long)y*w+x; if(key[i]<0)continue; const float*a=nn+3*i; uint32_t s=h3(x,y,91); float ang=(s&1023)/1023.f*.7854f,jr=.75f+.5f*((s>>12)&1023)/1023.f; float occ=0,wt=0,gi[3]={0,0,0};
        for(int d=0;d<8;d++){ float ca=cosf(ang+d*.7854f),sa=sinf(ang+d*.7854f);
            for(int k=0;k<4;k++){ float R=RD[k]*jr; int px=(int)(x+ca*R*P+.5f),py=(int)(y+sa*R*P+.5f); wt+=1; if(px<0||py<0||px>=w||py>=h)continue; long g=(long)py*w+px; if(key[g]<0)continue;
                float dz=z[g]-z[i],up=-sa*R,v0=ca*R,v1=up*se-dz*ce,v2=up*ce+dz*se,L=sqrtf(v0*v0+v1*v1+v2*v2)+1e-4f,c=(v0*a[0]+v1*a[1]+v2*a[2])/L-.10f; if(c<=0)continue;
                float f=c*1.9f/(1+L*L*.30f); occ+=f; const float*b=nn+3*g; float nl=cl(b[0]*sun[0]+b[1]*sun[1]+b[2]*sun[2],0,1)*L0[5*g]+.16f; float fc=cl(-(v0*b[0]+v1*b[1]+v2*b[2])/L+.25f,0,1); f*=nl*fc; for(int c2=0;c2<3;c2++)gi[c2]+=f*al[3*g+c2];}}
        L0[5*i+1]=cl(1-occ/wt*1.0f,0,1); for(int c=0;c<3;c++)L0[5*i+2+c]=gi[c]/wt*1.15f;
    }
    HALF(1,5)
    // 5. 알갱이를 고르게 편다(가장자리는 지킨다)
    for(int it=0;it<3;it++){ int st=1<<it; float*A=it%2?L1:L0,*B=it%2?L0:L1; float sz=(.02f+.030f*st);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){ long i=(long)y*w+x; if(key[i]<0)continue; const float*a=n+3*i; float s[5]={0,0,0,0,0},W=0;
            for(int v=-2;v<=2;v++)for(int u=-2;u<=2;u++){ if((u&1)&&(v&1))continue; int px=x+u*st,py=y+v*st; if(px<0||py<0||px>=w||py>=h)continue; long g=(long)py*w+px; if(key[g]<0)continue;
                const float*b=n+3*g; float dn=a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; if(dn<.5f)continue; float pd=(pw[3*g]-pw[3*i])*a[0]+(pw[3*g+1]-pw[3*i+1])*a[1]+(pw[3*g+2]-pw[3*i+2])*a[2]; pd=fabsf(pd)/sz; if(pd>1)continue;
                float q=(1-pd)*dn*dn*dn*dn/(1+.35f*(u*u+v*v)); W+=q; for(int c=0;c<5;c++)s[c]+=q*A[5*g+c];}
            for(int c=0;c<5;c++)B[5*i+c]=W>0?s[c]/W:A[5*i+c];}}
    // 6. 빛을 모은다
    float hv[3],hl=0;for(int c=0;c<3;c++){hv[c]=sun[c]+eye[c];hl+=hv[c]*hv[c];}hl=1/sqrtf(hl);for(int c=0;c<3;c++)hv[c]*=hl;
    for(long i=0;i<N;i++){ float*o=out+3*i; if(key[i]<0){o[0]=o[1]=o[2]=0;continue;} int m=kind[i]<NK?kind[i]:0; const float*a=nn+3*i,*A=al+3*i,*L=L1+5*i; const float*M=MAT[m];
        float nl=a[0]*sun[0]+a[1]*sun[1]+a[2]*sun[2],ne=cl(a[1]*eye[1]+a[2]*eye[2],.02f,1),nh=cl(a[0]*hv[0]+a[1]*hv[1]+a[2]*hv[2],0,1);
        float vis=L[0],ao=L[1],sss=M[3],wr=.28f*sss,nd=cl((nl+wr)/(1+wr),0,1),ro=rg[i],rr=ro*ro,r2=rr*rr;
        float ao2=ao*ao*(.55f+.45f*ao),up=.5f+.5f*a[2]; float amb[3]={mixf(.30f,.62f,up),mixf(.27f,.70f,up),mixf(.225f,.86f,up)};
        float Fr=powf(1-ne,5.f),f0=M[1]; float de=nh*nh*(r2-1)+1,D=r2/(3.14159f*de*de+1e-6f),kk=(ro+1)*(ro+1)/8,G=1/((ne*(1-kk)+kk)*(cl(nl,.02f,1)*(1-kk)+kk)+1e-4f),sp=cl(D*G*.25f,0,9)*cl(nl,0,1)*vis;
        float re=2*(a[1]*eye[1]+a[2]*eye[2]);float Rv[3]={a[0]*re,a[1]*re-eye[1],a[2]*re-eye[2]},ev[3];envmap(Rv,ro,ev); float so=cl(ao*1.25f-.10f,0,1); so*=so;
        for(int c=0;c<3;c++){
            float alb=A[c],F0=mixf(f0,alb,M[2]),F=F0+(cl(1-ro,F0,1)-F0)*Fr; float sc=c==0?1+.35f*sss:c==2?1-.30f*sss:1;
            float dif=alb*(1-M[2])*(SC[c]*.318f*3.14159f*.335f*nd*vis*mixf(1,sc,1-cl(nl,0,1))+amb[c]*.78f*ao2*(1+.25f*sss)+L[2+c]*.95f);
            float s2=F*sp*SC[c]*.9f+F*ev[c]*so*(m==WATER||m==GLASS||M[2]>0?1.0f:.75f*(1-.55f*ro))+(M[2]>0?alb*M[2]*(.10f+.22f*ao2):0);
            float e=dif+s2+(m==GLOW||emis[i]>0?alb*(.55f+1.05f*emis[i]):0); e*=expo;
            float q=e*(2.51f*e+.03f)/(e*(2.43f*e+.59f)+.14f); q=cl(q,0,1); o[c]=q<=.0031308f?12.92f*q:1.055f*powf(q,1/2.4f)-.055f;}
    }
    free(pw);free(hg);free(al);free(nn);free(L0);free(L1);free(rg);
}
