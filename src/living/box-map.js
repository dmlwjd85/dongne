// 깊은 상자 판: 가운데 지도를 나무 상자 바닥으로 내려 앉힌다.
// 그림 파일은 그대로 두고, 판을 한 장으로 합칠 때(city.js) 지도만 조금 줄여 벽 안쪽에 다시 그린다.
// 지도 위의 모든 자리(확대 중심·구역 테두리·지명·배와 자동차)는 sinkRegions가 같은 식으로 옮기므로
// 새 도시도 REGIONS만 있으면 따로 할 일이 없다. 한 번 그려 두는 그림이라 움직일 때 드는 값은 없다.

import { drop } from './canvas-care';

/** 시안의 깊이를 1로 볼 때의 값. 사용자 요청으로 시안의 절반만 들어간다 (2026-12-24) */
export const BOX_DEPTH = .5;

// 원래 판 그림에서 지도가 차지하는 네모 (2048 좌표: 왼쪽 위 · 오른쪽 위 · 오른쪽 아래 · 왼쪽 아래)
const CLASSIC = [[673,350],[1701,543],[1518,1624],[382,1397]];
// scripts/pt-board.mjs 가 지도를 오려 넣는 네모를 판 좌표로 옮긴 값
const ATLAS = [[637,319.4],[1724.8,527.6],[1520.6,1642.2],[346.4,1387.6]];
// 시안(깊이 1)을 그린 시점: 보는 점, 바닥이 줄어드는 비율, 비스듬히 내려앉는 거리
const EYE = [998,824], FAR = 1650, DEEP = 300, DROP = 120;

/** 명소 그림이 상자 바닥에서 솟은 높이 (판 좌표). 구역에 lift가 있으면 그 값 */
const LIFT = 16;

const mix = (a,b,t) => [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];
function cross(a,b,c,d) {
  const u=[b[0]-a[0],b[1]-a[1]],v=[d[0]-c[0],d[1]-c[1]];
  const t=((c[0]-a[0])*v[1]-(c[1]-a[1])*v[0])/(u[0]*v[1]-u[1]*v[0]);
  return mix(a,b,t);
}

/** 상자 입구(rim), 바닥(floor)과 지도 → 바닥 변환 {k,x,y}. tiles는 36칸 넓은 칸(wideButtons) */
export function boxGeometry(tiles,illustrated,depth=BOX_DEPTH) {
  const q=i=>tiles[i].q;
  const top=[q(17)[3],q(10)[2]],right=[q(8)[0],q(1)[3]],bottom=[q(35)[1],q(28)[0]],left=[q(19)[1],q(26)[2]];
  const open=[cross(...left,...top),cross(...top,...right),cross(...right,...bottom),cross(...bottom,...left)];
  const mid=[0,1].map(j=>open.reduce((a,p)=>a+p[j],0)/4);
  const rim=open.map(p=>mix(mid,p,.985));
  // 입구를 깊이만큼 멀리 옮긴 네모에 지도를 비율 그대로 맞춘다
  const f=FAR/(FAR+DEEP*depth);
  const goal=rim.map(([x,y])=>[EYE[0]+(x-EYE[0])*f,EYE[1]+(y-EYE[1])*f+DROP*depth]);
  const map=illustrated?ATLAS:CLASSIC;
  const avg=list=>[0,1].map(j=>list.reduce((a,p)=>a+p[j],0)/4);
  const A=avg(map),B=avg(goal);
  let up=0,down=0;
  map.forEach((p,i)=>{for(const j of [0,1]){up+=(p[j]-A[j])*(goal[i][j]-B[j]);down+=(p[j]-A[j])**2}});
  const k=up/down,sink={k,x:B[0]-A[0]*k,y:B[1]-A[1]*k};
  return {rim,sink,map,floor:map.map(p=>sinkPoint(sink,p))};
}

export const sinkPoint = ({k,x,y},[a,b]) => [a*k+x,b*k+y];
const near = n => Math.round(n*10)/10;

/** 바닥 밖으로 나간 점을 가장 가까운 가장자리로 당긴다 (floor는 시계 방향 네 꼭짓점) */
function within(p,floor) {
  floor?.forEach((a,i)=>{
    const b=floor[(i+1)%4],u=[b[0]-a[0],b[1]-a[1]],len=Math.hypot(...u);
    const out=((p[0]-a[0])*u[1]-(p[1]-a[1])*u[0])/len+3; // 점선 굵기의 절반만큼 안쪽
    if(out>0)p=[p[0]-u[1]/len*out,p[1]+u[0]/len*out];
  });
  return p;
}

/** 지도 구역 좌표를 상자 바닥으로 옮긴다. 구역의 테두리는 벽을 타고 오르지 않게 바닥(floor) 안에 둔다. 오려 낸 명소 그림(box)은 바닥에서 솟은 만큼(lift) 위에 있다 */
export function sinkRegions(regions,sink,floor) {
  const at=(p,up=0)=>{const [a,b]=sinkPoint(sink,p);return [near(a),near(b-up)]};
  return Object.fromEntries(Object.entries(regions).map(([key,reg])=>{
    const r={...reg};
    const lift=reg.img && reg.box ? near((reg.lift ?? LIFT)*sink.k) : 0;
    r.lift=lift;
    if(reg.c)r.c=at(reg.c,lift);
    if(reg.r)r.r=near(reg.r*sink.k);
    if(reg.box){const [x,y,w,h]=reg.box;r.box=[...at([x,y],lift),near(w*sink.k),near(h*sink.k)]}
    if(reg.img && reg.box){const [x,y,w,h]=r.box;r.c=[x+w/2,y+h/2]} // 확대 중심은 늘 명소 그림의 한가운데
    if(reg.zone && floor)r.wild=reg.zone.replace(/(-?[\d.]+),(-?[\d.]+)/g,(_,a,b)=>sinkPoint(sink,[+a,+b]).map(near).join(','));
    if(reg.zone)r.zone=reg.zone.replace(/(-?[\d.]+),(-?[\d.]+)/g,(_,a,b)=>within(sinkPoint(sink,[+a,+b]),floor).map(near).join(','));
    if(reg.amb){
      const amb={...reg.amb};
      for(const way of ['a','b','fish'])if(amb[way])amb[way]=at(amb[way]);
      if(amb.pts)amb.pts=amb.pts.map(p=>at(p,lift));
      r.amb=amb;
    }
    return [key,r];
  }));
}

// 네모가 점들을 둘러싼 도형(볼록 껍질)에 닿는가. 네모의 두 축과 도형의 변마다 갈라지는 틈이 있는지 본다
export function touches({l,t,r,b},points) {
  const box=[[l,t],[r,t],[r,b],[l,b]],room=12; // 테두리 선의 굵기까지
  const axes=[[1,0],[0,1]];
  for(const p of points)for(const q of points){
    const x=p[1]-q[1],y=q[0]-p[0],n=Math.hypot(x,y);
    if(n>1)axes.push([x/n,y/n]);
  }
  return axes.every(([x,y])=>{
    const span=list=>{const d=list.map(p=>p[0]*x+p[1]*y);return [Math.min(...d),Math.max(...d)]};
    const [a,c]=span(box),[d,e]=span(points);
    return a<=e+room && d<=c+room;
  });
}

// ---------------------------------------------------------------- 차지하는 네모 (판 좌표 {l,t,r,b})
const spans=new Map();
/** 구역선(SVG 길)이 들어가는 네모. 해안선은 점이 수천 개라 한 번 센 것을 적어 둔다 */
export function spanOf(path='') {
  let span=spans.get(path);
  if(span)return span;
  span={l:Infinity,t:Infinity,r:-Infinity,b:-Infinity};
  for(const [,x,y] of path.matchAll(/(-?[\d.]+),(-?[\d.]+)/g)){
    span.l=Math.min(span.l,x);span.r=Math.max(span.r,x);span.t=Math.min(span.t,y);span.b=Math.max(span.b,y);
  }
  if(spans.size>200)spans.clear();
  spans.set(path,span);
  return span;
}
export const joinSpans = list => list.reduce((a,s)=>({l:Math.min(a.l,s.l),t:Math.min(a.t,s.t),r:Math.max(a.r,s.r),b:Math.max(a.b,s.b)}),
  {l:Infinity,t:Infinity,r:-Infinity,b:-Infinity});
/** 두 네모가 겹치는가 */
export const overlaps = (a,b) => a.l<b.r && a.r>b.l && a.t<b.b && a.b>b.t;
/** 점들을 감싸는 네모를 사방으로 grow만큼 넓힌 것 */
export const around = (points,grow=0) => joinSpans(points.map(([x,y])=>({l:x-grow,t:y-grow,r:x+grow,b:y+grow})));

// ---------------------------------------------------------------- 색
/** 두 배 지도와 뒷벽 산은 원래 색 한 벌만 두고, 계절과 빈 땅의 색은 쓸 때 입힌다. 빈 땅은 높낮이와 집이 보이게 바랜 색으로만 둔다 */
export const TONES={gray:[['gray',1],['contrast',.97],['bright',1.02]],spring:[['sat',1.08],['bright',1.04]],summer:[['sat',1.16],['contrast',1.05]],
  autumn:[['sepia',.26],['sat',1.22],['hue',-12]],winter:[['sat',.55],['bright',1.12],['contrast',.93],['hue',6]]};
const FILTER={gray:'grayscale',sepia:'sepia',sat:'saturate',hue:'hue-rotate',bright:'brightness',contrast:'contrast'};
function toneMatrix(steps) {
  let M=[[1,0,0,0],[0,1,0,0],[0,0,1,0]];
  const then=(A,k=0)=>{M=A.map(r=>[0,1,2,3].map(j=>r[0]*M[0][j]+r[1]*M[1][j]+r[2]*M[2][j]+(j===3?k:0)))};
  for(const [kind,v] of steps){
    if(kind==='bright')then([[v,0,0],[0,v,0],[0,0,v]]);
    else if(kind==='contrast')then([[v,0,0],[0,v,0],[0,0,v]],(1-v)*127.5);
    else if(kind==='sat')then([[.213+.787*v,.715-.715*v,.072-.072*v],[.213-.213*v,.715+.285*v,.072-.072*v],[.213-.213*v,.715-.715*v,.072+.928*v]]);
    else if(kind==='gray'){const g=1-v;then([[.2126+.7874*g,.7152-.7152*g,.0722-.0722*g],[.2126-.2126*g,.7152+.2848*g,.0722-.0722*g],[.2126-.2126*g,.7152-.7152*g,.0722+.9278*g]])}
    else if(kind==='sepia'){const g=1-v;then([[.393+.607*g,.769-.769*g,.189-.189*g],[.349-.349*g,.686+.314*g,.168-.168*g],[.272-.272*g,.534-.534*g,.131+.869*g]])}
    else if(kind==='hue'){const a=v*Math.PI/180,c=Math.cos(a),n=Math.sin(a);then([[.213+c*.787-n*.213,.715-c*.715-n*.715,.072-c*.072+n*.928],[.213-c*.213+n*.143,.715+c*.285+n*.140,.072-c*.072-n*.283],[.213-c*.213-n*.787,.715-c*.715+n*.715,.072+c*.928+n*.072]])}
  }
  return M;
}
// 크롬은 그림을 그리며 바로 색을 입힌다. 이 기능이 없는 사파리에서만 화소를 직접 셈한다
export const tints=()=>'filter' in ((globalThis.CanvasRenderingContext2D ?? globalThis.OffscreenCanvasRenderingContext2D)?.prototype ?? {});
const filterOf=steps=>steps.map(([kind,v])=>FILTER[kind]+'('+v+(kind==='hue'?'deg':'')+')').join(' ');
/**
 * 색을 입히며 바로 그린다. 색 입힌 그림을 따로 만들어 두지 않아 그래픽 메모리가 들지 않는다.
 * 이 방법을 못 쓰는 브라우저에서는 그리지 않고 false를 돌려준다
 */
export function tint(c,tone,draw) {
  const steps=TONES[tone];
  if(steps && !tints())return false;
  if(steps)c.filter=filterOf(steps);
  draw(c);
  if(steps)c.filter='none';
  return true;
}
/** 그림에 색을 입힌 새 캔버스. tone이 없으면 그림을 그대로 돌려준다 */
export function toned(image,tone,make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h})) {
  const steps=TONES[tone];
  if(!steps)return image;
  const w=image.naturalWidth || image.width,h=image.naturalHeight || image.height,canvas=make(w,h);
  const fast=tints();
  const c=canvas.getContext('2d',{willReadFrequently:!fast});
  if(fast)c.filter=filterOf(steps);
  c.drawImage(image,0,0);
  if(fast){c.filter='none';return canvas}
  const data=c.getImageData(0,0,w,h),d=data.data,[[a,b,e,f],[g,i,j,k],[l,m,n,o]]=toneMatrix(steps);
  for(let p=0;p<d.length;p+=4){
    if(!d[p+3])continue;
    const x=d[p],y=d[p+1],z=d[p+2];
    d[p]=a*x+b*y+e*z+f;d[p+1]=g*x+i*y+j*z+k;d[p+2]=l*x+m*y+n*z+o;
  }
  c.putImageData(data,0,0);
  return canvas;
}

// ---------------------------------------------------------------- 그리기
const line = (c,list) => list.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));
function fill(c,list,style) { c.beginPath();line(c,list);c.closePath();c.fillStyle=style;c.fill() }

// 원래 상자의 색. 고장별 색은 city-skin.js의 box
const WOOD = {
  apron:'#ead0a2',floor:'#1b0e08',wall:[[126,68,38],[98,50,27],[52,25,13]],band:[20,86,82],trim:[236,184,96],
  motif:[[238,190,96],[196,66,52]],seam:'rgb(18 7 2 / .55)',rim:['#5a2f14','#f3cf80','#fff3c8'],
};

/**
 * 벽 한 면. a·b는 입구 쪽, d·e는 바닥 쪽 모서리. 액자 안쪽처럼 두 번 꺾이며 내려간다.
 * 선 면(riser)은 위가 밝고 아래로 어두워지고, 누운 턱(ledge)은 빛을 받아 밝고 안쪽에 윗단의 그늘이 진다.
 * light는 그 벽이 빛을 받는 정도다. 왼쪽 위에서 빛이 드니 위·왼쪽 벽은 그늘, 오른쪽 벽은 볕이다.
 */
const STEPS=[ // [시작, 끝, 누운 턱인가, 위 밝기, 아래 밝기]
  [0,.30,0,1.06,.84],[.30,.41,1,1.62,1.34],
  [.41,.66,0,1.02,.70],[.66,.77,1,1.46,1.16],
  [.77,.97,0,.82,.44],[.97,1.02,0,.30,.22],
];
function wall(c,a,b,d,e,light,seed,skin) {
  const at=(u,v)=>mix(mix(a,b,u),mix(e,d,u),v);
  const strip=(v0,v1,u0=0,u1=1)=>[at(u0,v0),at(u1,v0),at(u1,v1),at(u0,v1)];
  const tone=(r,g,bl,m=1)=>`rgb(${[r,g,bl].map(n=>Math.round(Math.max(0,Math.min(255,n*light*m)))).join(' ')})`;
  const shade=(rgb,v0,v1,m0,m1)=>{ // 벽 면에 수직으로 흐르는 빛
    const p=at(.5,v0),q=at(.5,v1),len=Math.hypot(b[0]-a[0],b[1]-a[1]);
    const nx=(a[1]-b[1])/len,ny=(b[0]-a[0])/len,far=(q[0]-p[0])*nx+(q[1]-p[1])*ny;
    const g=c.createLinearGradient(p[0],p[1],p[0]+nx*far,p[1]+ny*far);
    g.addColorStop(0,tone(...rgb,m0));g.addColorStop(1,tone(...rgb,m1));
    return g;
  };
  c.save();
  c.beginPath();line(c,[a,b,at(1,1.03),at(0,1.03)]);c.closePath();c.clip();
  const wood=skin.wall[0],rich=mix3(skin.wall[0],skin.trim,.42);
  for(const [v0,v1,flat,m0,m1] of STEPS)fill(c,strip(v0,v1+.004),shade(v0===0?skin.band:flat?rich:wood,v0,v1,m0,m1));
  // 나뭇결: 선 면에는 어두운 결, 턱에는 밝은 결
  let n=seed;
  const rand=()=>(n=(n*16807)%2147483647)/2147483647;
  c.lineWidth=.9;
  for(let i=0;i<90;i++){
    const flat=rand()<.4,[v0,v1]=flat?(rand()<.5?[.31,.40]:[.67,.76]):(rand()<.55?[.43,.65]:[.79,.96]);
    const u=rand(),v=v0+rand()*(v1-v0),w=.03+rand()*.13;
    c.strokeStyle=rand()<.55?'rgb(24 9 2 / .30)':'rgb(255 214 150 / .20)';
    c.beginPath();c.moveTo(...at(u,v));c.lineTo(...at(Math.min(1,u+w),v+.006));c.stroke();
  }
  // 턱마다 앞모서리의 반짝임과 바로 아래 그늘
  const rule=(v,ink,w)=>{c.strokeStyle=ink;c.lineWidth=w;c.beginPath();c.moveTo(...at(0,v));c.lineTo(...at(1,v));c.stroke()};
  for(const v of [.30,.66]){rule(v+.012,'rgb(20 7 2 / .55)',1.6)}
  for(const v of [.41,.77]){rule(v-.012,'rgb(255 240 200 / .62)',1.3);rule(v+.014,'rgb(16 5 1 / .62)',1.8)}
  rule(.975,'rgb(8 3 1 / .8)',2.2);
  // 단청 띠: 맨 윗단에 마름모
  const step=1/18;
  for(let i=0;i<18;i++){
    const u=(i+.5)*step;
    fill(c,[at(u,.05),at(u+step*.3,.15),at(u,.25),at(u-step*.3,.15)],tone(...skin.motif[0]));
    fill(c,[at(u,.10),at(u+step*.15,.15),at(u,.20),at(u-step*.15,.15)],tone(...skin.motif[1]));
  }
  c.restore();
}
const mix3=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);

/** 명소 그림 조각: 지금 판(계절·흑백)에서 그 모양대로 오려 내므로 색이 늘 바닥과 같다 */
function cutout(make,reg,image,draw,sink,S=1.5) {
  const [x,y,w,h]=reg.box;
  const canvas=make(Math.ceil(w*S)+2,Math.ceil(h*S)+2),c=canvas.getContext('2d');
  c.scale(S,S);
  c.save();
  c.translate(-x,-y-reg.lift);
  c.transform(sink.k,0,0,sink.k,sink.x,sink.y);
  c.imageSmoothingEnabled=S<2;
  draw(c);
  c.restore();
  // 지도는 여러 조각으로 그려진다. 다 그린 뒤에 명소 모양으로 한 번만 오린다 (먼저 오리면 다음 조각이 앞 조각을 지운다)
  c.globalCompositeOperation='destination-in';
  c.drawImage(image,0,0,w,h);
  const side=make(canvas.width,canvas.height),s=side.getContext('2d');
  s.drawImage(canvas,0,0);
  s.globalCompositeOperation='source-atop';
  s.fillStyle='rgb(58 40 34 / .62)';
  s.fillRect(0,0,side.width,side.height);
  return {canvas,side,x,y,w:canvas.width/S,h:canvas.height/S};
}

/**
 * 상자를 그린다. colour(c)·gray(c)는 지도 원본(2048 좌표)을 그리는 함수.
 * cutouts: 오려 둔 조각을 다시 쓰는 곳(부른 쪽이 계절마다 비운다)
 * zones: 아직 주인 없는 구역의 길(흑백으로 덮을 곳), grayKeys: 그 구역 번호, images: 구역 번호 → 명소 그림
 * ridge: 뒷벽 앞으로 솟은 산과 집을 그리는 함수 (c, 흑백인가). 솟은 땅이 벽에 잘리지 않는다
 * fine: 다가가 멈춘 화면에서 한 눈금에 찍을 화소 수. 주면 지도의 도트를 뭉개지 않고 그대로 키운다
 * soft: fine을 주었어도 지도를 줄여 그리는 화면인가. 점을 건너뛰면 바다에 네모 무늬가 생기므로 부드럽게 줄인다
 * area: 이 네모 안만 쓸 때 준다. 네모에 닿지 않는 것은 건너뛸 뿐이고, 네모 안의 모습은 전부 그린 것과 같다
 */
export function paintBox(c,{geometry,regions={},images=new Map(),cutouts=new Map(),colour,gray,zones='',grayKeys=new Set(),skin=WOOD,fine=0,soft=!fine,ridge,area,
  make=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),path=d=>new Path2D(d)}) {
  const {rim,floor,sink,map}=geometry;
  const shape=list=>{c.beginPath();line(c,list);c.closePath()};
  const seen=span=>!area || overlaps(span,area);
  c.save();
  // 넓은 칸 아래로 비어져 나오는 옛 지도 가장자리를 상자 테두리로 덮는다
  const mid=mix(map[0],map[2],.5);
  if(!fine)fill(c,map.map(p=>mix(mid,p,1.008)),skin.apron); // 덧그리는 자세한 지도는 둘레의 칸을 덮지 않는다
  fill(c,rim,skin.apron);
  shape(rim);c.clip();
  c.fillStyle=skin.floor;c.fillRect(0,0,2048,2048);
  // ① 바닥 지도
  c.save();
  shape(floor);c.clip();
  c.save();c.imageSmoothingEnabled=soft;c.transform(sink.k,0,0,sink.k,sink.x,sink.y);colour(c);c.restore();
  if(gray && zones){
    c.save();c.clip(path(zones),'evenodd');
    c.imageSmoothingEnabled=soft;c.transform(sink.k,0,0,sink.k,sink.x,sink.y);gray(c);c.restore();
  }
  // 벽이 바닥에 드리우는 그늘: 왼쪽 위에서 빛이 들어 위·왼쪽 벽 그늘이 길다
  for(const [i,size,dark] of [[0,74,.62],[3,62,.55],[1,30,.42],[2,20,.3]]){
    const a=floor[i],b=floor[(i+1)%4],o=mix(floor[(i+2)%4],floor[(i+3)%4],.5),m=mix(a,b,.5);
    const len=Math.hypot(b[0]-a[0],b[1]-a[1]);
    let nx=(a[1]-b[1])/len,ny=(b[0]-a[0])/len;
    if((o[0]-m[0])*nx+(o[1]-m[1])*ny<0){nx=-nx;ny=-ny}
    const g=c.createLinearGradient(m[0],m[1],m[0]+nx*size,m[1]+ny*size);
    g.addColorStop(0,`rgb(10 12 30 / ${dark})`);g.addColorStop(.35,`rgb(10 12 30 / ${dark*.55})`);g.addColorStop(1,'rgb(10 12 30 / 0)');
    fill(c,[a,b,[b[0]+nx*size,b[1]+ny*size],[a[0]+nx*size,a[1]+ny*size]],g);
  }
  c.restore();
  // ② 네 벽
  const light=[1.02,.96,1.1,.80];
  [0,1,2,3].forEach(i=>{
    const j=(i+1)%4,a=rim[i],b=rim[j],d=floor[j],e=floor[i];
    // 바닥이 테두리 밑으로 들어가 보이지 않는 벽(앞쪽)은 건너뛴다
    if((b[0]-a[0])*(e[1]-a[1])-(b[1]-a[1])*(e[0]-a[0])<=0)return;
    if(seen(around([a,b,d,e],12)))wall(c,a,b,d,e,light[i],i*7919+11,skin);
  });
  // ③ 뒷벽 앞으로 솟은 산과 집
  if(ridge){
    const wild=[...grayKeys].map(k=>regions[k]?.wild || '').filter(d=>d && seen(spanOf(d))).join('');
    c.save();c.transform(sink.k,0,0,sink.k,sink.x,sink.y);ridge(c,false);c.restore();
    if(gray && wild){
      c.save();c.clip(path(wild),'evenodd');
      c.transform(sink.k,0,0,sink.k,sink.x,sink.y);ridge(c,true);c.restore();
    }
  }
  // ④ 바닥에서 솟은 명소: 그림자 → 옆면 → 윗면
  const pieces=Object.entries(regions).filter(([key,r])=>r.lift>0 && images.get(key) &&
      seen({l:r.box[0]-20,t:r.box[1]-20,r:r.box[0]+r.box[2]+r.lift+20,b:r.box[1]+r.box[3]+r.lift*2.4+20}))
    .sort(([,a],[,b])=>a.box[1]+a.box[3]-b.box[1]-b.box[3])
    .map(([key,reg])=>{
      const dull=!!gray && grayKeys.has(key),id=key+(dull?'-gray':'');
      if(!cutouts.has(id)){
        const other=dull?key:key+'-gray',old=cutouts.get(other);
        if(old){cutouts.delete(other);drop(old.canvas);drop(old.side)}
        cutouts.set(id,cutout(make,reg,images.get(key),dull?gray:colour,sink,fine || undefined));
      }
      return {reg,...cutouts.get(id)};
    });
  for(const p of pieces){
    c.save();
    // 그림은 화면 밖에 그리고 그림자만 제자리에 떨어뜨린다
    c.shadowColor='rgb(8 12 30 / .6)';c.shadowBlur=9*(c.getTransform?.().a ?? 1);
    const z=c.getTransform?.().a ?? 1,away=4096;
    c.shadowOffsetX=(away+p.reg.lift*.85)*z;c.shadowOffsetY=p.reg.lift*1.35*z;
    c.drawImage(p.canvas,p.x-away,p.y,p.w,p.h);
    c.restore();
  }
  for(const p of pieces){
    for(let up=0;up<p.reg.lift;up+=1.5)c.drawImage(p.side,p.x,p.y+p.reg.lift-up,p.w,p.h);
    c.drawImage(p.canvas,p.x,p.y,p.w,p.h);
  }
  c.restore();
  c.save();
  c.lineJoin='round';
  for(const [w,ink] of [[9,skin.rim[0]],[5.5,skin.rim[1]],[1.8,skin.rim[2]]]){
    shape(rim);c.lineWidth=w;c.strokeStyle=ink;c.stroke();
  }
  c.restore();
}
